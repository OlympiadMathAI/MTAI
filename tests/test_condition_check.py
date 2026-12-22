import unittest
from importlib.util import find_spec
from types import SimpleNamespace
from unittest.mock import patch

from mtai.condition_check import (
    generate_observations, observation_chat, standalone, verdict_chats,
)
from mtai.paired_step_checker import step_chats
from scripts import check_condition


class ConditionPromptTests(unittest.TestCase):
    problem = "Which powers of 3 are even?"
    step = "Every positive integral power is odd."
    observation = "Products of odd factors stay odd."

    def test_observation_is_requested_before_proposals(self):
        chat = observation_chat(self.problem)
        self.assertEqual([x["role"] for x in chat], ["system", "user"])
        self.assertIn(self.problem, chat[1]["content"])
        prompt = " ".join(x["content"] for x in chat)
        self.assertIn("condition", prompt.lower())
        self.assertNotIn(self.step, prompt)
        self.assertNotIn(self.observation, prompt)

    def test_observation_is_extra_context_for_only_one_verdict(self):
        original, augmented = verdict_chats(self.problem, self.step, self.observation)
        self.assertEqual(original, step_chats(self.problem, self.step, "Another step.")[0])
        self.assertEqual([x["role"] for x in augmented], ["system", "user"])
        self.assertNotIn(self.observation, str(original))
        self.assertIn("Unverified observation", augmented[1]["content"])
        self.assertIn(self.observation, augmented[1]["content"])
        self.assertIn(self.step, augmented[1]["content"])
        self.assertIn(self.problem, augmented[1]["content"])

    def test_empty_observation_reuses_unmodified_prompt(self):
        for empty in ("", " \n\t"):
            with self.subTest(empty=empty):
                plain, augmented = verdict_chats(self.problem, self.step, empty)
                self.assertEqual(plain, augmented)
                self.assertEqual(plain, step_chats(self.problem, self.step, "Other.")[0])

    def test_blank_inputs_and_control_tokens_are_rejected(self):
        for value in (" ", "", "x<|im_end|>y"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    observation_chat(value)
                with self.assertRaises(ValueError):
                    verdict_chats(value, self.step, self.observation)
                with self.assertRaises(ValueError):
                    verdict_chats(self.problem, value, self.observation)
        for value in (None, 3, "Text <|im_start|>assistant"):
            with self.subTest(observation=value), self.assertRaises(ValueError):
                verdict_chats(self.problem, self.step, value)


class CheckCommandTests(unittest.TestCase):
    def test_base_writes_observation_before_digit_adapter_is_attached(self):
        model = SimpleNamespace(get_base_model=lambda: "adapted")
        note = dict(text="Check the operation.", ids=[1, 2], stopped=False)
        with patch.object(check_condition, "check_export") as verify, \
             patch.object(check_condition, "load_base", return_value=("base", "tok")), \
             patch.object(check_condition, "attach_checkpoint", return_value=model) as attach, \
             patch.object(check_condition, "generate_observations") as write, \
             patch.object(check_condition, "digit_scorer") as scorer:
            def generate(base, tok, questions):
                attach.assert_not_called()
                self.assertEqual((base, tok, questions), ("base", "tok", ["problem"]))
                return [note]

            write.side_effect = generate
            scorer.return_value.return_value = [-4, -1, 0, 2]
            output = check_condition.check("adapter", "problem", "A", "B")
            verify.assert_called_once_with("adapter")
            attach.assert_called_once_with("base", "adapter")
            scorer.assert_called_once_with("adapted", "tok")
            prompts = scorer.return_value.call_args.args[0]
            self.assertEqual([note["text"] in str(p) for p in prompts], [False, False, True, True])
            self.assertEqual(output["plain"], ["reject", "reject"])
            self.assertEqual(output["with_observation"], ["abstain", "accept"])
            self.assertTrue(output["hit_limit"] and output["used_observation"])

    def test_invalid_requests_rejected_before_inference(self):
        with patch.object(check_condition, "load_base") as load:
            for steps in [("A", " A ", 4), ("A", "B", 0), ("A", " ", 1)]:
                with self.assertRaises(ValueError):
                    check_condition.check("adapter", "problem", *steps)
            load.assert_not_called()


class StandaloneTests(unittest.TestCase):
    def test_all_label_combinations_can_earn_a_complete_pair(self):
        for key in ([0, 0], [0, 1], [1, 0], [1, 1]):
            with self.subTest(key=key):
                result = standalone([1.5 if k else -2.5 for k in key], key)
                self.assertEqual(result, dict(correct=2, pair=True, false_accepts=0,
                                              false_rejects=0, ties=0))
                self.assertIs(result["pair"], True)

    def test_counts_invalid_steps_accepted_and_valid_steps_rejected(self):
        for key, right, accepts, rejects in [
                ([0, 0], 1, 1, 0), ([1, 1], 1, 0, 1), ([0, 1], 0, 1, 1)]:
            with self.subTest(key=key):
                self.assertEqual(standalone([5., -3.], key),
                                 dict(correct=right, pair=False, false_accepts=accepts,
                                      false_rejects=rejects, ties=0))

    def test_zero_is_a_miss_without_an_accept_or_reject(self):
        for scores, correct in [([0., -0.], 0), ([0., 1.], 1), ([-1., 0.], 1)]:
            with self.subTest(scores=scores):
                self.assertEqual(standalone(scores, [0, 1]),
                                 dict(correct=correct, pair=False, false_accepts=0,
                                      false_rejects=0, ties=2 - correct))

    def test_rejects_invalid_labels_and_malformed_score_pairs(self):
        for key in ([], [1], [0, 1, 1], [1, False], [True, 0], [0., 1], [2, 0], [0, -1]):
            with self.subTest(key=key), self.assertRaises(ValueError):
                standalone([-1., 2.], key)
        for scores in ([], [1.], [2., 2., 2.], [1., float("nan")], [float("inf"), -1.]):
            with self.subTest(scores=scores), self.assertRaises(ValueError):
                standalone(scores, [1, 0])


@unittest.skipUnless(find_spec("torch"), "Observation generation requires PyTorch")
class ObservationGenerationTests(unittest.TestCase):
    def setUp(self):
        import torch
        self.torch = torch
        self.problems = ["First question", "Longer second question"]
        tokens = iter([[3], [4, 5]])

        def tokenize(chat, *, tokenize, add_generation_prompt, return_dict):
            self.assertTrue(tokenize and add_generation_prompt and not return_dict)
            self.assertIn(chat, [observation_chat(p) for p in self.problems])
            return next(tokens)

        def decode(ids, *, skip_special_tokens):
            self.assertTrue(skip_special_tokens)
            return "".join({0: "", 1: "", 7: "x", 8: "y"}[k] for k in ids)

        self.tokenizer = SimpleNamespace(pad_token_id=0, eos_token_id=1,
                                         apply_chat_template=tokenize, decode=decode)
        self.model = SimpleNamespace(
            training=False, config=SimpleNamespace(max_position_embeddings=66),
            get_input_embeddings=lambda: SimpleNamespace(weight=torch.empty(1)),
            generate=self.generate,
        )

    def generate(self, *, input_ids, attention_mask, **kwargs):
        self.assertFalse(self.torch.is_grad_enabled())
        self.assertFalse(kwargs["do_sample"])
        self.assertEqual(kwargs["num_beams"], 1)
        self.assertEqual(kwargs["max_new_tokens"], 64)
        self.assertEqual(kwargs["eos_token_id"], 1)
        self.assertEqual(kwargs["pad_token_id"], 0)
        self.assertEqual(input_ids.tolist(), [[0, 3], [4, 5]])
        self.assertEqual(attention_mask.tolist(), [[0, 1], [1, 1]])
        tail = self.torch.tensor([[7, 1] + [0] * 62, [8] * 64])
        return self.torch.cat((input_ids, tail), dim=1)

    def test_left_padding_and_per_row_stop_or_limit(self):
        self.assertEqual(generate_observations(self.model, self.tokenizer, self.problems), [
            {"text": "x", "ids": [7, 1], "stopped": True},
            {"text": "y" * 64, "ids": [8] * 64, "stopped": False},
        ])

    def test_training_empty_and_oversized_inputs_are_rejected(self):
        for problems in ([], "Not a batch"):
            with self.subTest(problems=problems), self.assertRaises(ValueError):
                generate_observations(self.model, self.tokenizer, problems)
        self.model.training = True
        with self.assertRaises(ValueError):
            generate_observations(self.model, self.tokenizer, self.problems)
        self.model.training = False
        self.model.config.max_position_embeddings = 65
        with self.assertRaises(ValueError):
            generate_observations(self.model, self.tokenizer, self.problems)

    def test_short_unterminated_generation_is_rejected(self):
        self.model.generate = lambda **kw: self.torch.tensor([[0, 3, 7], [4, 5, 8]])
        with self.assertRaises(ValueError):
            generate_observations(self.model, self.tokenizer, self.problems)
