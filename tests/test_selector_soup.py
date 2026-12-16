"""Synthetic selector training checks. No model, GPU or downloads required."""

import io
import json
from types import SimpleNamespace
import unittest

from scripts import selector_soup as s


def rows():
    return [dict(id=str(i), label="AB"[i % 2],
                 messages=[dict(role="user", content=f"Question {i}")]) for i in range(384)]


class SelectorSoupTests(unittest.TestCase):
    def test_labels_stay_in_callback(self):
        prompts = rows()
        dataset = s._dataset(prompts)
        self.assertEqual(dataset, [dict(slot=i, prompt=row["messages"]) for i, row in enumerate(prompts)])
        for change in (dict(id="1"), dict(label="B"), dict(messages=[dict(role="assistant")])):
            with self.assertRaises(ValueError):
                s._dataset([dict(prompts[0], **change)] + prompts[1:])

    def test_rewards_and_eos(self):
        log, samples = io.StringIO(), []
        score = s._make_reward(rows(), 0, log, samples)
        chat = [{"role": "assistant", "content": " A\n"}]
        actual = score([chat, "B", "A.", "A"], [[5, 0], [6, 0], [5, 7, 0], [5, 9, 9]], [0]*4)
        self.assertEqual(actual, [1., 0., 0., 0.])
        self.assertEqual(samples, [json.loads(line) for line in log.getvalue().splitlines()])
        self.assertEqual(set(samples[0]), {"id", "slot", "step", "tokens", "raw", "eos", "reward"})
        self.assertFalse(samples[-1]["eos"])
        for ids in ([], [5], [0, 5, 0], [5, 5, 5, 0]):
            with self.assertRaises(ValueError):
                score(["A"], [ids], [0])
        with self.assertRaises(ValueError):
            score(["A"], [[5, 0]], [-1])

    def test_rollout_counts(self):
        samples = [dict(slot=i, step=i//4+1, reward=int(j==0), eos=j!=3)
                   for i in range(384) for j in range(4)]
        self.assertEqual(s._summarize(samples), dict(groups=384, samples=1536,
                         mixed_groups=384, mean_reward=.25, eos_count=1152))
        for bad in (samples[:-1], samples[1:]+samples[:1], samples[4:]+samples[4:8],
                    [dict(samples[0], step=2)] + samples[1:]):
            with self.assertRaises(ValueError):
                s._summarize(bad)

    def test_effective_trainer_config(self):
        args = SimpleNamespace(world_size=1, num_train_epochs=1, max_steps=-1,
            per_device_train_batch_size=4, gradient_accumulation_steps=4, steps_per_generation=4,
            num_generations=4, generation_batch_size=16, num_iterations=1, max_completion_length=96,
            loss_type="dapo", learning_rate=2e-5, beta=0., seed=42, data_seed=42,
            lr_scheduler_type="cosine", warmup_steps=0, use_vllm=False, fp16=True, bf16=False,
            weight_decay=0., remove_unused_columns=False, report_to=[], generation_kwargs=None)
        generation = dict(do_sample=True, max_new_tokens=96, eos_token_id=0)
        model, tokenizer = object(), SimpleNamespace(eos_token_id=0)
        trainer = SimpleNamespace(model=model, args=args, eos_token_id=0, max_completion_length=96,
            generation_config=SimpleNamespace(**generation), generation_kwargs=generation,
            num_generations=4, num_iterations=1, loss_type="dapo", beta=0.)
        s._configure(trainer, model, tokenizer)
        self.assertEqual([args.max_completion_length, trainer.max_completion_length,
                          trainer.generation_config.max_new_tokens, generation["max_new_tokens"]], [3]*4)
        for obj, key, value in ((args, "learning_rate", 1e-5), (args, "generation_batch_size", 4),
                                (trainer, "loss_type", "grpo"), (trainer.generation_config, "do_sample", False)):
            with self.subTest(key=key), self.assertRaises(RuntimeError):
                saved = getattr(obj, key)
                setattr(obj, key, value)
                s._configure(trainer, model, tokenizer)
            setattr(obj, key, saved)


if __name__ == "__main__":
    unittest.main()
