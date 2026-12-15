import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from mtai.providers import qwen_messages
from scripts.evaluate_calculator import prompts, read_problems, record


class EvaluateCalculatorTests(unittest.TestCase):
    def test_only_problem_text_enters_generation(self):
        with tempfile.TemporaryDirectory() as directory:
            suite, controls = Path(directory) / "suite.json", Path(directory) / "controls.json"
            row = {"id": "a", "problem": "Find the total.", "terms": [654, 832], "answer": 1486}
            suite.write_text(json.dumps([row]))
            controls.write_text(json.dumps([{"id": "b", "problem": "Prove this."}]))
            items, other = read_problems(suite, controls)
            self.assertEqual(items, [("a", row["problem"])])
            self.assertEqual(other, [("b", "Prove this.")])
            for arm in ("request", "direct", "assisted"):
                chats = prompts(arm, items, {"a": "calc(55+23)"})
                for number in ("654", "832", "1486"):
                    self.assertNotIn(number, str(chats))
                self.assertEqual("55+23 = 78" in str(chats), arm == "assisted")
            controls.write_text(json.dumps([row]))
            with self.assertRaises(ValueError):
                read_problems(suite, controls)

    def test_rejected_and_skipped_requests_keep_baseline_prompt(self):
        items = [("1", "Find the total."), ("2", "Count these.")]
        assisted = prompts("assisted", items, {"1": "SKIP", "2": "calc(1/0)"})
        self.assertEqual(assisted, [qwen_messages(q) for _, q in items])
        self.assertEqual(assisted, prompts("direct", items, {}))
        with self.assertRaises(KeyError):
            prompts("assisted", items, {})

    def test_keep_stopped_and_capped_answers_separate(self):
        tok = Mock(eos_token_id=99)
        tok.decode.return_value = "text"

        def replay(tokens):
            return record(tok, "case", [], [100], tokens, 3)

        self.assertTrue(replay([1, 99])["eos"])
        self.assertFalse(replay([1, 2, 3])["eos"])
        for invalid in ([], [1, 2], [1, 99, 3], [1, 2, 3, 99]):
            with self.subTest(tokens=invalid), self.assertRaises(ValueError):
                replay(invalid)
