import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import sample_divisor_steps as study


class ArrayTokenizer:
    symbols = list("0123456789") + ["[", "]", ",", "[[", "]]", "],[", "[]"]
    eos_token_id = 99

    def get_vocab(self):
        return {value: i for i, value in enumerate(self.symbols)}

    def decode(self, tokens, skip_special_tokens):
        return "".join(self.symbols[i] for i in tokens)

    def encode_answer(self, text):
        tokens = re.findall(r"\[\[|\]\]|\],\[|\[\]|.", text)
        return [self.get_vocab()[t] for t in tokens] + [self.eos_token_id]

    def apply_chat_template(self, messages, **kwargs):
        return [len(m["content"]) for m in messages]


class SamplingTests(unittest.TestCase):
    def setUp(self):
        self.cases = [{"kind": "iterate", "params": [10, 2]}]
        self.tok = ArrayTokenizer()
        self.good = self.tok.encode_answer("[[1,2,5,8],[1,2,4,7]]")

    def test_inputs_and_token_budget(self):
        study.validate_cases(self.cases)
        for cases in ([], self.cases * 2, [{"kind": "pairs", "params": [6, 2, 2]}],
                      [{"kind": "iterate", "params": [6, 2]}]):
            with self.assertRaises(ValueError):
                study.validate_cases(cases)
        with patch.object(study.sampler.finite, "LIMIT", len(self.good)):
            study.validate_cases(self.cases)
        with patch.object(study.sampler.finite, "LIMIT", len(self.good) - 1):
            with self.assertRaises(ValueError):
                study.validate_cases(self.cases)

    def test_strict_and_sum_only_scores_differ(self):
        wrong_list = self.tok.encode_answer("[[8],[1,2,4,7]]")
        ids = [self.good] + [wrong_list] * 7
        rows = study.build_rows(self.cases, "explicit", [[1]], ids, self.tok)
        result = study.summarize(rows)
        self.assertEqual((result["exact_sums"], result["rewards"]), (8, 1))
        self.assertEqual((result["mixed_sums"], result["mixed"]), (0, 1))
        self.assertEqual((result["first_list"], result["first_verified"]), (1, 1))
        self.assertEqual(result["varying_points"], 1)

    def test_stop_and_grammar(self):
        for bad in ("[8,7]", "[[01,2]]", "[[1],[,2]]", "[[1,2,]]", "[[1]]1"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                study.build_rows(self.cases, "explicit", [[1]],
                                 [self.tok.encode_answer(bad)] * 8, self.tok)
        for bad in (self.good[:-1], self.good + [99], [99], []):
            with self.assertRaises(ValueError):
                study.build_rows(self.cases, "explicit", [[1]], [bad] * 8, self.tok)
        truncated = [self.tok.get_vocab()["[["]] + [1] * (study.sampler.finite.LIMIT - 1)
        ids = [truncated] + [self.good] * 7
        result = study.summarize(study.build_rows(self.cases, "explicit", [[1]], ids, self.tok))
        self.assertEqual((result["capped"], result["varying_points"],
                          result["varying_points_finished"]), (1, 1, 0))

    def test_matched_seeds_and_resume(self):
        with TemporaryDirectory() as tmp:
            for arm, ids in (("direct", self.tok.encode_answer("[8,7]")), ("explicit", self.good)):
                path = Path(tmp) / (arm + ".json")
                args = (None, self.tok, self.cases, arm, 8, path)
                with patch.object(study.sampler, "sample_tokens", return_value=[ids] * 8) as sample:
                    rows = study.run_batch(*args)
                    self.assertEqual(sample.call_args.args[-1], 8)
                    self.assertEqual(study.run_batch(*args), rows)
                    sample.assert_called_once()
                    rows[0]["attempts"][0]["points"] = 0
                    path.write_text(json.dumps(rows), encoding="utf8")
                    with self.assertRaises(ValueError):
                        study.run_batch(*args)
