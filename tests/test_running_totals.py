from array import array
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import sample_addition_format as formats
from scripts import sample_divisor_skills as skills
from scripts import sample_running_totals as study


class Tokenizer:
    eos_token_id = 0

    def get_vocab(self):
        return {**{c: ord(c) for c in "0123456789[],"}, "[[": 100, "]]": 101, "],[": 102, "[]": 103}

    def decode(self, tokens, skip_special_tokens):
        return "".join(map(chr, tokens))

    def apply_chat_template(self, messages, **kwargs):
        return list(map(ord, json.dumps(messages)))


def encode(text):
    return [*map(ord, text), Tokenizer.eos_token_id]


class RunningTotalsTests(unittest.TestCase):
    def setUp(self):
        self.tok = Tokenizer()
        self.cases = [{"kind": "iterate", "params": [n, 1]} for n in (10, 16)]

    def test_task_and_output_length_bounds(self):
        study.validate_cases(self.cases)
        with self.assertRaises(ValueError):
            study.validate_cases([{"kind": "iterate", "params": [4, 1]}])
        for sizes in ([], [0], [True], [2.0], [study.sampler.finite.LIMIT // 2]):
            with self.subTest(sizes=sizes), self.assertRaises(ValueError):
                study.constraint(self.tok, 0, sizes)

    def test_same_addends_and_no_reference_totals_in_prompt(self):
        case = self.cases[1]
        direct = study.messages(case, "direct")
        running = study.messages(case, "running")
        self.assertEqual(direct, skills.messages(case, "sum"))
        self.assertEqual(direct[0], running[0])
        self.assertNotEqual(direct[1], running[1])
        for chat in (direct, running):
            self.assertEqual([m["role"] for m in chat], ["system", "user"])
            self.assertIn("1 + 2 + 4 + 8", chat[1]["content"])
            self.assertNotRegex(chat[1]["content"], r"\b(7|15|16)\b")

    def test_final_answer_and_intermediate_checks_are_independent(self):
        case = self.cases[1]  # 1 + 2 + 4 + 8
        direct = study.grade(case, "direct", "[15]", eos=True)
        self.assertEqual(direct, dict(correct_length=True, reward=1, strict=1,
                                      step_correct=None, addition_correct=None))
        for text, steps, additions in (
            ("[3,7,15]", [True, True, True], [True, True, True]),
            ("[2,6,14]", [False, False, False], [False, True, True]),
            ("[3,8,15]", [True, False, True], [True, False, False]),
        ):
            with self.subTest(text=text):
                result = study.grade(case, "running", text, eos=True)
                self.assertEqual(result, dict(correct_length=True, reward=int(steps[-1]),
                                              strict=int(all(steps)), step_correct=steps,
                                              addition_correct=additions))

    def test_invalid_output_or_missing_stop_cannot_earn_credit(self):
        for mode, correct, flags, invalid in (
            ("direct", "[8]", None, ("8", "[8,8]", "[8.0]", "[-0]", "[true]")),
            ("running", "[3,8]", [False, False],
             ("[8]", "[1,3,8]", "[-0,8]", "[true,8]", "[3.0,8]", "[[3],8]")),
        ):
            expected = dict(correct_length=False, reward=0, strict=0,
                            step_correct=flags, addition_correct=flags)
            self.assertEqual(study.grade(self.cases[0], mode, correct, eos=False), expected)
            for text in (*invalid, "[]", correct[:-1], correct + " extra"):
                with self.subTest(mode=mode, text=text):
                    self.assertEqual(study.grade(self.cases[0], mode, text, eos=True), expected)

    def test_direct_grammar_matches_prior_and_running_requires_exact_length(self):
        allowed = study.constraint(self.tok, 2, [1, 2])
        prior = formats.constraint(self.tok, 2, ["single"])
        for text in ("", "[", "[0", "[1", "[10", "[10]", "[" + "1" * 77):
            prefix = array("q", [0, 0, *map(ord, text)])
            self.assertEqual(allowed(0, prefix), prior(0, prefix))
        digits = "0123456789"
        for text, choices in (("", "["), ("[", digits), ("[1", digits + ","), ("[0", ","),
                              ("[0,", digits), ("[0,0", "]"), ("[0,10", digits + "]")):
            with self.subTest(text=text):
                prefix = array("q", [0, 0, *map(ord, text)])
                self.assertCountEqual(allowed(1, prefix), list(map(ord, choices)))
        self.assertEqual(allowed(1, array("q", [0, 0, *map(ord, "[0,0]")])), [0])

    def test_reserve_each_remaining_entry_and_stop(self):
        limit = study.sampler.finite.LIMIT
        for size in (2, 4, 6):
            allowed = study.constraint(self.tok, 0, [size])
            prefix = array("q", map(ord, "[" + "1" * (limit - 2 * size - 2)))
            self.assertIn(ord("1"), allowed(0, prefix))
            prefix.append(ord("1"))
            for _ in range(size - 1):
                self.assertEqual(allowed(0, prefix), [ord(",")])
                prefix.append(ord(","))
                self.assertIn(ord("1"), allowed(0, prefix))
                prefix.append(ord("1"))
            self.assertEqual(allowed(0, prefix), [ord("]")])
            prefix.append(ord("]"))
            self.assertEqual(allowed(0, prefix), [self.tok.eos_token_id])
            self.assertEqual(len(prefix) + 1, limit)

    def test_invalid_batch_cannot_be_saved(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "batch.json"
            for invalid in (encode("[8]"), encode("[03,8]"), encode("[3,8]")[:-1]):
                with self.subTest(invalid=invalid), patch.object(
                        study.sampler, "sample_tokens", return_value=[invalid] * 8):
                    with self.assertRaises(ValueError):
                        study.run_batch(None, self.tok, self.cases[:1], "base-running", 0, path)
                    self.assertFalse(path.exists())

    def test_matched_batches_resume_and_reject_altered_grades(self):
        arms = ("base-direct", "base-running", "pilot-direct", "pilot-running")
        self.assertCountEqual(study.ARMS, arms)
        with TemporaryDirectory() as tmp:
            for arm in arms:
                mode = arm.split("-")[1]
                running = mode == "running"
                chats = [study.messages(c, mode) for c in self.cases]
                prompts = [self.tok.apply_chat_template(c) for c in chats]
                good = ("[3,8]", "[3,7,15]") if running else ("[8]", "[15]")
                answers = [encode(text) for text in good for _ in range(8)]
                path = Path(tmp) / (arm + ".json")
                args = (None, self.tok, self.cases, arm, 8, path)
                with self.subTest(arm=arm), patch.object(study.sampler, "sample_tokens",
                                                        return_value=answers) as sample:
                    rows = study.run_batch(*args)
                    self.assertEqual(sample.call_args.args[2:], (prompts, [2, 3] if running else [1, 1], 8))
                    self.assertIs(sample.call_args.kwargs["constraint"], study.constraint)
                    self.assertTrue(sample.call_args.kwargs["compact"])
                    for i, row in enumerate(rows):
                        self.assertEqual((row["arm"], row["messages"], row["input_ids"]),
                                         (arm, chats[i], prompts[i]))
                        self.assertEqual([a["strict"] for a in row["attempts"]], [1] * 8)
                    self.assertEqual(study.run_batch(*args), rows)
                    rows[0]["attempts"][0]["strict"] = 0
                    path.write_text(json.dumps(rows), encoding="utf8")
                    with self.assertRaises(ValueError):
                        study.run_batch(*args)
                    sample.assert_called_once()
