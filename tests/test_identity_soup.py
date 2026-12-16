"""Synthetic tests for the Identity 005 GRPO boundary. No model or GPU required."""

from contextlib import redirect_stdout
import io
import json
from types import SimpleNamespace
import unittest

from mtai.factor_identity import messages
from scripts import identity_soup as grpo


def examples():
    cases = [dict(id=f"case-{i}", p=10, q=2, r=5, s=100+i, alternate=False) for i in range(96)]
    return [dict(id=c["id"], case=c, messages=messages(c)) for c in cases]


class Tokenizer:
    eos_token_id = 99

    @staticmethod
    def decode(ids, *, skip_special_tokens):
        return {1: f"F 2 1 5 1 {ids[1] + 101}", 2: f"F 2 1 5 2 {ids[1] + 101}",
                3: f"F 2 1 5 1 {ids[1] + 100}", 4: "incorrect"}[ids[0]]


class IdentitySoupTests(unittest.TestCase):
    def setUp(self):
        self.rows = examples()
        self.log, self.samples = io.StringIO(), []
        self.score = grpo._make_reward(self.rows, Tokenizer(), self.log, self.samples)

    def batch(self, step):
        slots = [4*step+i for i in (1, 3, 2, 0) for _ in range(4)]
        ids = [[k % 4 + 1, i, 99] if k % 4 < 3 else [1, i]+[5]*22 for k, i in enumerate(slots)]
        texts = [Tokenizer.decode(seq, skip_special_tokens=True) for seq in ids]
        completions = [[dict(role="assistant", content=t)] if i % 2 else t for i, t in enumerate(texts)]
        return dict(prompts=[self.rows[i]["messages"] for i in slots], completions=completions,
                    completion_ids=ids, slot=slots, trainer_state=SimpleNamespace(global_step=step))

    def test_only_source_prompts_and_slots_reach_trainer(self):
        self.assertEqual(grpo._dataset(self.rows), [
            {"prompt": messages(r["case"]), "slot": i} for i, r in enumerate(self.rows)])
        for changes in ({"id": "case-1"}, {"id": "wrong"}, {"messages": self.rows[1]["messages"]}):
            with self.assertRaises(ValueError):
                grpo._dataset([dict(self.rows[0], **changes)] + self.rows[1:])
        with self.assertRaises(ValueError):
            grpo._dataset(self.rows[:-1])

    def test_exact_completed_identities_only(self):
        with redirect_stdout(io.StringIO()):
            for step in range(24):
                self.assertEqual(self.score(**self.batch(step)), [1., 0., 0., 0.]*4)
        self.assertEqual([json.loads(line) for line in self.log.getvalue().splitlines()], self.samples)
        self.assertEqual(set(self.samples[0]), {"id", "slot", "step", "tokens", "raw", "eos", "reward"})
        self.assertFalse(self.samples[3]["eos"])
        self.assertEqual([s["step"] for s in self.samples], [i//16+1 for i in range(384)])
        self.assertEqual(grpo._summarize(self.samples), dict(samples=384, groups=96, mean_reward=.25,
                                                             mixed_groups=96, eos_count=288))
        with self.assertRaises(ValueError):
            grpo._summarize(self.samples[:-1])

    def test_malformed_outputs_and_group_mismatches_do_not_write(self):
        for key, value in (("slot", -1), ("slot", False), ("slot", 2), ("prompts", []),
                           ("completion_ids", []), ("completion_ids", [1, 99, 5]),
                           ("completion_ids", [1, 1]), ("completion_ids", [1]*24+[99]),
                           ("completions", "F 2 1 5 1 111")):
            data = self.batch(0)
            data[key][0] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                self.score(**data)
        with self.assertRaises(ValueError):
            self.score(**self.batch(1))
        self.assertEqual((self.samples, self.log.getvalue()), ([], ""))

    def test_repeated_prompt_rejected_even_on_later_step(self):
        with redirect_stdout(io.StringIO()):
            self.score(**self.batch(0))
        duplicate = self.batch(0)
        duplicate["trainer_state"].global_step = 1
        with self.assertRaises(ValueError):
            self.score(**duplicate)
        self.assertEqual(len(self.samples), 16)


if __name__ == "__main__":
    unittest.main()
