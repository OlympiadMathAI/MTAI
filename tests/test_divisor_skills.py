import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import sample_divisor_skills as study


def case(n, steps=1):
    return {"kind": "iterate", "params": [n, steps]}


class FlatTokenizer:
    eos_token_id = 0

    def get_vocab(self):
        symbols = {c: ord(c) for c in "0123456789[],"}
        symbols.update({"[[": 100, "]]": 101, "],[": 102, "[]": 103})
        return symbols

    def decode(self, tokens, skip_special_tokens):
        return "".join(map(chr, tokens))

    def apply_chat_template(self, messages, **kwargs):
        return [len(m["content"]) for m in messages]


class DivisorSkillsTests(unittest.TestCase):
    def test_validate_one_step_composites_and_budget(self):
        study.validate_cases([case(n) for n in (4, 6, 8, 9, 10, 16)])
        for cases in ([], [case(10)] * 2, [case(2)], [case(5)], [case(10, 2)],
                      [case(10, True)], [case(10.0)], [{"kind": "pairs", "params": [10, 1]}]):
            with self.subTest(cases=cases), self.assertRaises(ValueError):
                study.validate_cases(cases)
        required = len("[1,2,5]") + 1  # Include the stop token.
        with patch.object(study.sampler.finite, "LIMIT", required):
            study.validate_cases([case(10)])
        with patch.object(study.sampler.finite, "LIMIT", required - 1):
            with self.assertRaises(ValueError):
                study.validate_cases([case(10)])

    def test_independent_prompts(self):
        for arm in ("list", "sum"):
            chat = study.messages(case(16), arm)
            self.assertEqual([m["role"] for m in chat], ["system", "user"])
            text = " ".join(m["content"] for m in chat)
            numbers = list(map(int, re.findall(r"\d+", text)))
            if arm == "list":
                self.assertEqual(set(numbers), {16})
            else:
                self.assertCountEqual(numbers, [1, 2, 4, 8])

    def test_distinguish_right_length_from_right_answer(self):
        for n, arm, text, length, reward in (
            (10, "list", "[5,1,2]", True, 1),
            (9, "list", "[1,3]", True, 1),
            (9, "list", "[1,3,3]", False, 0),
            (10, "list", "[1,1,5]", True, 0),
            (10, "list", "[1,2,10]", True, 0),
            (10, "list", "[1,2,5,8]", False, 0),
            (10, "sum", "[8]", True, 1),
            (10, "sum", "[10]", True, 0),
            (10, "sum", "[1,2,5,8]", False, 0),
        ):
            with self.subTest(arm=arm, text=text):
                self.assertEqual(study.grade(case(n), arm, text, eos=True),
                                 {"correct_length": length, "reward": reward})

    def test_invalid_or_truncated_answers(self):
        rejected = {"correct_length": False, "reward": 0}
        for arm, good, invalid in (
            ("list", "[1,2,5]", ["[true,2,5]", "[1,2,-5]", "[-0,2,5]", "[1,2,5.0]"]),
            ("sum", "[8]", ["[true]", "[-8]", "[-0]", "[8.0]", "8", "[[8]]"]),
        ):
            self.assertEqual(study.grade(case(10), arm, good, eos=False), rejected)
            for text in invalid + ["[]", good[:-1], good + " more"]:
                with self.subTest(arm=arm, text=text):
                    self.assertEqual(study.grade(case(10), arm, text, eos=True), rejected)

    def test_invalid_samples_are_never_saved(self):
        tok = FlatTokenizer()
        good = list(map(ord, "[8]")) + [tok.eos_token_id]
        leading_zero = list(map(ord, "[08]")) + [tok.eos_token_id]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            for ids in ([good] * 7, [good[:-1]] * 8, [good + [0]] * 8, [leading_zero] * 8):
                with patch.object(study.sampler, "sample_tokens", return_value=ids):
                    with self.assertRaises(ValueError):
                        study.run_batch(None, tok, [case(10)], "sum", 0, path)
                    self.assertFalse(path.exists())

    def test_paired_seeds_caps_and_saved_grades(self):
        tok = FlatTokenizer()
        capped = [ord("[")] + [ord("1")] * (study.sampler.finite.LIMIT - 1)
        with TemporaryDirectory() as tmp:
            for arm, text in (("list", "[5,2,1]"), ("sum", "[8]")):
                good = list(map(ord, text)) + [tok.eos_token_id]
                path = Path(tmp) / (arm + ".json")
                args = (None, tok, [case(10)], arm, 8, path)
                samples = [good] * 7 + [capped]
                with patch.object(study.sampler, "sample_tokens", return_value=samples) as draw:
                    rows = study.run_batch(*args)
                    self.assertEqual(draw.call_args.args[-2:], (["iterate"], 8))
                    totals = study.summarize(rows)
                    self.assertEqual((totals["attempts"], totals["correct_length"],
                                      totals["rewards"]), (8, 7, 7))
                    self.assertEqual((totals["mixed"], totals["mixed_finished"],
                                      totals["capped"]), (1, 0, 1))
                    self.assertEqual(study.run_batch(*args), rows)
                    rows[0]["attempts"][0]["reward"] = 0
                    path.write_text(json.dumps(rows), encoding="utf8")
                    with self.assertRaises(ValueError):
                        study.run_batch(*args)
                    draw.assert_called_once()
