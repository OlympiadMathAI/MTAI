import copy
import unittest

from scripts import run_kaggle_steps as steps
from scripts.evaluate_step_budget import snapshot


class StepEvaluationTests(unittest.TestCase):
    class Tokenizer:
        eos_token_id = 99
        pad_token_id = 0

        def decode(self, tokens, skip_special_tokens):
            return "".join(map(str, (t for t in tokens if t != self.eos_token_id)))

    def test_budget_comparison_uses_identical_prefix_and_removes_padding(self):
        prompts, tokens = self.rows[:2], [[1], [2, 3]]
        completions = [[4, 99, 0, 0], [5, 6, 7, 8]]
        short = snapshot(prompts, tokens, completions, self.Tokenizer(), 2)
        long = snapshot(prompts, tokens, completions, self.Tokenizer(), 4)
        self.assertEqual(short[0]["generated_ids"], [4, 99])
        self.assertEqual(long[0]["generated_tokens"], 2)
        self.assertEqual(long[0]["end_condition"], "eos")
        self.assertEqual(short[1]["end_condition"], "token_limit")
        self.assertEqual(short[1]["response"], "56")
        self.assertEqual(long[1]["response"], "5678")
        self.assertEqual(long[1]["generated_ids"][:2], short[1]["generated_ids"])
        self.assertEqual(long[1]["input_ids"], [2, 3])

    def test_budget_rejects_invalid_stops_or_lost_rows(self):
        for invalid in ([[1, 99, 3]], [[1, 2]], []):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                snapshot(self.rows[:1], [[3]], invalid, self.Tokenizer(), 3)

    def setUp(self):
        self.rows = []
        for index in range(8):
            for condition in ("hinted", "unaided") if index % 2 else ("unaided", "hinted"):
                text = f"Practice task {index}." + ("\n\nHint: Count pairs." if condition == "hinted" else "")
                self.rows.append({"id": f"p{index}-{condition}", "case_id": f"p{index}", "condition": condition,
                                  "messages": [{"role": "system", "content": "One justified step."},
                                               {"role": "user", "content": text}]})

    def test_balanced_pairs_in_either_order(self):
        steps.validate_pairs(self.rows)
        steps.validate_pairs(list(reversed(self.rows)))

    def test_missing_changed_or_answer_bearing_prompts(self):
        for mutator in (
            lambda rows: rows.pop(),
            lambda rows: rows[0].update(expected_answer="private"),
            lambda rows: rows[0].update(condition=rows[1]["condition"]),
            lambda rows: rows[0].update(id=rows[1]["id"]),
            lambda rows: rows[1]["messages"].append({"role": "assistant", "content": "solution"}),
            lambda rows: rows[1]["messages"][0].update(content="Different instructions."),
            lambda rows: rows[1]["messages"][1].update(content="Changed task.\n\nHint: Count pairs."),
            lambda rows: rows[1]["messages"][1].update(content="Practice task 0.\n\nHint: "),
        ):
            rows = copy.deepcopy(self.rows)
            mutator(rows)
            with self.assertRaises(ValueError):
                steps.validate_pairs(rows)

    def test_short_output_budget_and_compatibility(self):
        self.assertEqual(steps.OUTPUT_TOKENS, 256)
        self.assertEqual(steps.proof.GENERATION["max_new_tokens"], 2048)
        steps.proof.check_token_budget([1] * 3840, output_tokens=steps.OUTPUT_TOKENS)
        with self.assertRaises(ValueError):
            steps.proof.check_token_budget([1] * 3841, output_tokens=steps.OUTPUT_TOKENS)
        with self.assertRaises(ValueError):
            steps.proof.check_token_budget([1] * 3840)
