from array import array
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import sample_addition_format as study
from scripts import sample_divisor_skills as skills


class Tokenizer:
    eos_token_id = 0

    def get_vocab(self):
        return {**{c: ord(c) for c in "0123456789[],"}, "[[": 100, "]]": 101, "],[": 102, "[]": 103}

    def decode(self, tokens, skip_special_tokens):
        symbols = {v: k for k, v in self.get_vocab().items()}
        return "".join(symbols[t] for t in tokens)

    def apply_chat_template(self, messages, **kwargs):
        return list(map(ord, json.dumps(messages)))


def encode(text):
    return ([103] if text == "[]" else list(map(ord, text))) + [0]


class AdditionFormatTests(unittest.TestCase):
    def setUp(self):
        self.tok = Tokenizer()
        self.cases = [{"kind": "iterate", "params": [n, 1]} for n in (10, 16)]

    def test_checkpoint_state_rejects_missing_disabled_or_merged_adapters(self):
        status = SimpleNamespace(enabled=True, merged_adapters=[], active_adapters=["default"],
                                 num_adapter_layers=1)
        weights = [("model.weight", None)]
        model = SimpleNamespace(training=False, dtype="torch.float32", named_parameters=lambda: weights,
                                get_model_status=lambda: status)
        receipt = {"revision": "original"}
        with TemporaryDirectory() as tmp:
            output = Path(tmp)
            study.record_state(model, "base", receipt, output)
            with self.assertRaises(RuntimeError):
                study.record_state(model, "pilot", receipt, output)
            weights.append(("model.lora_A.default.weight", None))
            with self.assertRaises(RuntimeError):
                study.record_state(model, "base", receipt, output)
            for change in ({"enabled": False}, {"merged_adapters": ["default"]},
                           {"active_adapters": []}, {"num_adapter_layers": 0}):
                with self.subTest(change=change), patch.multiple(status, **change):
                    with self.assertRaises(RuntimeError):
                        study.record_state(model, "pilot", receipt, output)
            path = output / "pilot-state.json"
            self.assertFalse(path.exists())
            study.record_state(model, "pilot", receipt, output)
            original = path.read_bytes()
            self.assertTrue(json.loads(original)["adapter_enabled"])
            with self.assertRaises(ValueError):
                study.record_state(model, "pilot", {"revision": "different"}, output)
            self.assertEqual(path.read_bytes(), original)

    def test_single_allows_one_unsigned_integer_and_ignores_prompt(self):
        allowed = study.constraint(self.tok, 2, ["array", "single"])
        ordinary = study.sampler.finite.array_constraint(self.tok, 2, ["iterate"])
        for text in ("", "[", "[0", "[1", "[10", "[10]", "[" + "1" * 77):
            prefix = array("q", [0, 0, *map(ord, text)])
            self.assertEqual(allowed(0, prefix), ordinary(0, prefix))
        for text, choices in (("", "["), ("[", "0123456789"), ("[0", "]"),
                              ("[1", "0123456789]"), ("[10", "0123456789]")):
            with self.subTest(prefix=text):
                prefix = array("q", [0, 0, *map(ord, text)])
                self.assertCountEqual(allowed(1, prefix), list(map(ord, choices)))
        self.assertEqual(allowed(1, array("q", [0, 0, *map(ord, "[10]")])), [0])

    def test_single_reserves_space_for_close_and_stop(self):
        allowed = study.constraint(self.tok, 0, ["single"])
        prefix = array("q", map(ord, "[" + "1" * 76))
        self.assertIn(ord("1"), allowed(0, prefix))
        prefix.append(ord("1"))
        self.assertEqual(allowed(0, prefix), [ord("]")])
        prefix.append(ord("]"))
        self.assertEqual(allowed(0, prefix), [self.tok.eos_token_id])

    def test_every_arm_uses_the_same_prompts_seed_offset_and_grades(self):
        arms = ("base-array", "base-single", "pilot-array", "pilot-single")
        self.assertCountEqual(study.ARMS, arms)
        chats = [skills.messages(c, "sum") for c in self.cases]
        prompts = [self.tok.apply_chat_template(c) for c in chats]
        answers = [encode("[8]"), encode("[15]")] * 8
        with TemporaryDirectory() as tmp:
            for arm in arms:
                path = Path(tmp) / (arm + ".json")
                args = (None, self.tok, self.cases, arm, 8, path)
                with self.subTest(arm=arm), patch.object(study.sampler, "sample_tokens",
                                                        return_value=answers) as sample:
                    rows = study.run_batch(*args)
                    self.assertEqual(sample.call_args.args[2:], (prompts, [arm.split("-")[1]] * 2, 8))
                    self.assertIs(sample.call_args.kwargs["constraint"], study.constraint)
                    for i, row in enumerate(rows):
                        self.assertEqual(row["arm"], arm)
                        self.assertEqual(row["messages"], chats[i])
                        self.assertEqual(row["input_ids"], prompts[i])
                        self.assertEqual([a["reward"] for a in row["attempts"]], [1 - i, i] * 4)
                        self.assertTrue(all(a["correct_length"] for a in row["attempts"]))
                    self.assertEqual(study.run_batch(*args), rows)
                    rows[0]["attempts"][0]["reward"] = 0
                    path.write_text(json.dumps(rows), encoding="utf8")
                    with self.assertRaises(ValueError):
                        study.run_batch(*args)
                    sample.assert_called_once()

    def test_array_failures_cannot_be_replayed_as_single(self):
        capped = list(map(ord, "[" + "1" * 79))
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "batch.json"
            for invalid in (encode("[]"), encode("[1,2,5]"), capped):
                with self.subTest(tokens=invalid), patch.object(
                        study.sampler, "sample_tokens", return_value=[invalid] * 8):
                    with self.assertRaises(ValueError):
                        study.run_batch(None, self.tok, self.cases[:1], "pilot-single", 0, path)
                    self.assertFalse(path.exists())
            answers = [encode("[]"), encode("[1,2,5]"), capped] + [encode("[8]")] * 5
            with patch.object(study.sampler, "sample_tokens", return_value=answers):
                rows = study.run_batch(None, self.tok, self.cases[:1], "pilot-array", 0, path)
            attempts = rows[0]["attempts"]
            self.assertEqual([a["reward"] for a in attempts], [0] * 3 + [1] * 5)
            self.assertFalse(attempts[2]["eos"])
            rows[0]["arm"] = "pilot-single"
            path.write_text(json.dumps(rows), encoding="utf8")
            with self.assertRaises(ValueError):
                study.run_batch(None, self.tok, self.cases[:1], "pilot-single", 0, path)
