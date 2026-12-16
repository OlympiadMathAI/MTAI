from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import evaluate_calculator as baseline
from scripts import evaluate_calculator_budget as budget
from scripts.evaluate_calculator_budget import compare_prefix
from scripts.evaluate_local import digest, save_json


class FakeTokenizer:
    eos_token_id = 0
    # Different token IDs can decode to the same text.
    alphabet = ("<eos>", "a", "b", "a")

    def __len__(self):
        return len(self.alphabet)

    def decode(self, tokens, *, skip_special_tokens):
        return "".join(self.alphabet[t] for t in tokens if not skip_special_tokens or t != 0)


def row(tokens):
    return {
        "id": "case",
        "messages": [{"role": "user", "content": "Find the total."}],
        "input_ids": [1, 2],
        "tokens": tokens,
        "raw": FakeTokenizer().decode(tokens, skip_special_tokens=True),
        "eos": tokens[-1:] == [0],
    }


class CalculatorBudgetTests(unittest.TestCase):
    def test_discards_continuation_and_later_eos(self):
        original = row([1] * 192)
        extended = row([1] * 192 + [2, 0])
        result = compare_prefix(original, extended, FakeTokenizer())
        self.assertEqual(result["id"], "case")
        self.assertIs(result["match"], True)
        self.assertIsNone(result["first_difference"])
        self.assertEqual(result["short"], row([1] * 192))
        self.assertEqual(extended, row([1] * 192 + [2, 0]))

    def test_preserves_eos_at_or_before_cap(self):
        for length in (1, 15, 192):
            tokens = [1] * (length - 1) + [0]
            with self.subTest(length=length):
                result = compare_prefix(row(tokens), row(tokens), FakeTokenizer())
                self.assertTrue(result["match"])
                self.assertIsNone(result["first_difference"])
                self.assertEqual(result["short"], row(tokens))

    def test_reports_first_token_drift_and_retains_new_prefix(self):
        for position in (1, 37, 192):
            prefix = [1] * 191 + [2]
            prefix[position - 1] = 3
            with self.subTest(position=position):
                result = compare_prefix(row([1] * 192), row(prefix + [0]), FakeTokenizer())
                self.assertFalse(result["match"])
                self.assertEqual(result["first_difference"], position)
                self.assertEqual(result["short"], row(prefix))

    def test_early_stop_in_either_run_counts_as_drift(self):
        for old, new in (([1, 0], [1, 2, 0]), ([1, 2, 0], [1, 0])):
            with self.subTest(old=old):
                result = compare_prefix(row(old), row(new), FakeTokenizer())
                self.assertFalse(result["match"])
                self.assertEqual(result["first_difference"], 2)
                self.assertEqual(result["short"], row(new))

    def test_mismatched_prompt_is_invalid(self):
        for field, value in (("id", "other"), ("messages", []), ("input_ids", [2, 1])):
            with self.subTest(field=field), self.assertRaises(ValueError):
                compare_prefix(row([1, 0]), {**row([1, 0]), field: value}, FakeTokenizer())

    def test_revalidates_both_records_before_comparing(self):
        for invalid in (row([]), row([1]), row([1, 0, 2, 0]),
                        {**row([1, 0]), "raw": "edited"}, {**row([1, 0]), "eos": False},
                        {**row([1, 0]), "eos": 1}):
            for index in (0, 1):
                pair = [row([1, 0]), row([1, 0])]
                pair[index] = invalid
                with self.subTest(index=index, invalid=invalid), self.assertRaises(ValueError):
                    compare_prefix(*pair, FakeTokenizer())

    def test_rejects_invalid_token_ids_even_beyond_short_cap(self):
        for token in (True, -1, len(FakeTokenizer()), 1.0):
            extended = row([1] * 193 + [0])
            extended["tokens"][192] = token
            with self.subTest(token=token), self.assertRaises(ValueError):
                compare_prefix(row([1] * 192), extended, FakeTokenizer())

    def test_enforces_distinct_completion_limits(self):
        result = compare_prefix(row([1] * 192), row([1] * 768), FakeTokenizer())
        self.assertTrue(result["match"])
        self.assertFalse(result["short"]["eos"])
        with self.assertRaises(ValueError):
            compare_prefix(row([1] * 192 + [0]), row([1] * 192 + [0]), FakeTokenizer())
        for tokens in ([1] * 192, [1] * 767, [1] * 768 + [0]):
            with self.subTest(length=len(tokens)), self.assertRaises(ValueError):
                compare_prefix(row([1] * 192), row(tokens), FakeTokenizer())


class PrepareBudgetTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.previous, self.adapter = root / "previous", root / "adapter"
        self.audit, self.output = root / "audit.json", root / "output"
        self.run = self.previous / "run"
        self.run.mkdir(parents=True)
        self.adapter.mkdir()
        weights = self.adapter / "adapter_model.safetensors"
        config = self.adapter / "adapter_config.json"
        weights.write_bytes(b"synthetic weights")
        save_json(config, {})
        receipt = {"adapter_sha256": digest(weights), "config_sha256": digest(config)}
        save_json(self.adapter / "pilot-checkpoint.json", receipt)

        cases, controls = self.previous / "cases.json", self.previous / "controls.json"
        save_json(cases, [{"id": "case", "problem": "Find 4 + 2."}])
        save_json(controls, [{"id": "control", "problem": "Prove that twice n is even."}])
        save_json(self.run / "manifest.json", {
            "suite": digest(cases), "controls": digest(controls), "checkpoint": receipt,
            "batch": baseline.BATCH, "answer_tokens": 192, "generation": "CPU FP32 greedy",
            "source": {p: digest(budget.ROOT / p) for p in baseline.SOURCES},
            "packages": {p: "test" for p in ("torch", "transformers", "peft")},
        })
        problems, other = baseline.read_problems(cases, controls)
        requests = {"case": "calc(4+2)", "control": "SKIP"}
        hashes = {}
        for arm in ("request", "direct", "assisted"):
            items = problems + other if arm == "request" else problems
            chats = baseline.prompts(arm, items, requests)
            rows = [{"id": key, "messages": chat, "raw": requests[key] if arm == "request" else "a"}
                    for (key, _), chat in zip(items, chats, strict=True)]
            path = self.run / f"{arm}-000.json"
            save_json(path, rows)
            hashes[path.name] = digest(path)
        save_json(self.audit, {"manifest_sha256": digest(self.run / "manifest.json"),
                               "batches_sha256": hashes})

    def prepare(self, version="test"):
        with patch.object(budget, "version", return_value=version):
            return budget.prepare(self.previous, self.audit, self.adapter, self.output)

    def test_resume_preserves_results_and_selects_only_answer_batches(self):
        manifest, batches = self.prepare()
        self.assertEqual(budget.read(self.output / "manifest.json"), manifest)
        self.assertEqual((manifest["short_tokens"], manifest["answer_tokens"]), (192, 768))
        self.assertIs(manifest["training"], False)
        self.assertEqual(manifest["prior_batches"], budget.read(self.audit)["batches_sha256"])
        self.assertEqual(set(batches), {"direct-000.json", "assisted-000.json"})
        self.assertIn("4+2 = 6", str(batches["assisted-000.json"]))
        partial = self.output / "direct-000.json"
        save_json(partial, [row([1, 0])])
        self.assertEqual(self.prepare(), (manifest, batches))
        self.assertEqual(budget.read(partial), [row([1, 0])])

    def test_rejects_changed_inputs_before_starting(self):
        for path in (self.previous / "cases.json", self.previous / "controls.json",
                     self.adapter / "adapter_model.safetensors", self.adapter / "adapter_config.json",
                     self.run / "manifest.json", self.run / "request-000.json",
                     self.run / "direct-000.json", self.run / "assisted-000.json"):
            saved = path.read_bytes()
            with self.subTest(file=path.name), self.assertRaises(ValueError):
                path.write_bytes(saved + b" ")
                self.prepare()
            path.write_bytes(saved)
        with self.assertRaises(ValueError):
            self.prepare(version="changed")
        self.assertFalse(self.output.exists())

    def test_recomputes_assisted_prompt_even_if_audit_hash_matches(self):
        path = self.run / "request-000.json"
        rows = budget.read(path)
        rows[0]["raw"] = "SKIP"
        save_json(path, rows)
        evidence = budget.read(self.audit)
        evidence["batches_sha256"][path.name] = digest(path)
        save_json(self.audit, evidence)
        with self.assertRaisesRegex(ValueError, "prompt mismatch"):
            self.prepare()

    def test_resume_requires_matching_manifest_in_nonempty_directory(self):
        manifest, _ = self.prepare()
        path = self.output / "manifest.json"
        path.unlink()
        save_json(self.output / "progress.json", {"tokens": 32})
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertFalse(path.exists())
        manifest["answer_tokens"] = 384
        save_json(path, manifest)
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertEqual(budget.read(path), manifest)
