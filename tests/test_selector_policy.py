"""A correct choice depends on the problem and expression, never their position."""

import unittest

from mtai.selector_policy import choice, messages, reward
from scripts.run_selector_rl import chat, validate_keys


class SelectorPolicyTests(unittest.TestCase):
    def fixture(self):
        rows = []
        for variant in ("before", "after"):
            for label, a, b in (("A", "3+6", "3+5"), ("B", "3+5", "3+6")):
                rows.append(dict(id=str(len(rows)), pair="example", problem="Add three and six.",
                                 variant=variant, label=label, a=a, b=b, answer=9, terms=[3, 6],
                                 op="+", distractor=5))
        return rows

    def test_exact_completed_response(self):
        self.assertEqual(choice(" A\n", True), "A")
        self.assertEqual(reward(" B ", "B", True), 1.0)
        for text in ("a", "A.", "A then B", "", "Answer: A", "B"):
            self.assertEqual(reward(text, "A", True), 0.0)
        self.assertEqual(reward("A", "A", False), 0.0)
        with self.assertRaises(ValueError):
            reward("A", "unknown", True)
        with self.assertRaises(TypeError):
            reward("A", "A", 1)

    def test_input_hides_key_and_balances_examples(self):
        row = self.fixture()[0]
        transcript = chat(row)
        self.assertEqual(transcript, chat(dict(row, label="B", id="changed", answer=10)))
        self.assertEqual(sorted(m["content"] for m in transcript if m["role"] == "assistant"),
                         ["A", "A", "B", "B"])
        self.assertIn("A: 3+6\nB: 3+5", transcript[-1]["content"])
        for a, b in (("8+1", "8+1"), ("4/0", "3+6"), ("bad", "1+3"), ("1+2", "3")):
            with self.assertRaises(ValueError):
                messages("Example", a, b)

    def test_check_key_and_balance(self):
        rows = self.fixture()
        validate_keys(rows, 4)
        for change in (dict(label="B"), dict(a="9"), dict(variant="after"),
                       dict(id="1"), dict(b="6+3")):
            with self.assertRaises(ValueError):
                validate_keys([dict(rows[0], **change)] + rows[1:], 4)
