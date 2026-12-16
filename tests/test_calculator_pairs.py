from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import evaluate_calculator_pairs as pairs
from scripts.evaluate_local import digest, save_json


class CalculatorPairTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.study = Path(directory.name)
        self.output = self.study / "run"
        self.questions = self.study / "questions.json"
        self.rows = [{"id": "a", "problem": "Find 7 + 9."},
                     {"id": "b", "problem": "Ignore 15. Find 7 + 9."}]
        save_json(self.questions, self.rows)
        save_json(self.study / "cases.json", [{**row, "answer": "private-key"} for row in self.rows])
        (self.study / "protocol.md").write_text("test protocol", encoding="utf-8")
        self.adapter = self.study / "adapter"
        self.adapter.mkdir()
        weights = self.adapter / "adapter_model.safetensors"
        weights.write_bytes(b"test")
        config = self.adapter / "adapter_config.json"
        save_json(config, {"base_model_name_or_path": "test-model", "revision": "test-revision"})
        self.receipt = {"model": "test-model", "revision": "test-revision",
                        "adapter_sha256": digest(weights), "config_sha256": digest(config)}
        save_json(self.adapter / "pilot-checkpoint.json", self.receipt)

    def prepare(self, threads=5, version="test"):
        with patch.object(pairs, "version", return_value=version):
            return pairs.prepare(self.study, self.adapter, threads)

    def test_rejects_unpaired_or_nonisolated_questions(self):
        a, b = self.rows
        for invalid in ([], {}, [a], [a, a], [a, None], [a, {"id": "b"}],
                        [a, {**b, "id": " "}], [a, {**b, "problem": 1}],
                        [a, {**b, "answer": 16}], [a, {**b, "variant": "extra"}]):
            with self.subTest(data=invalid), self.assertRaises(ValueError):
                save_json(self.questions, invalid)
                pairs.read_questions(self.questions)

    def test_rejects_invalid_threads_and_wrong_checkpoint_before_run(self):
        with self.assertRaises(ValueError):
            self.prepare(threads=0)
        for field in ("model", "revision", "config_sha256", "adapter_sha256"):
            save_json(self.adapter / "pilot-checkpoint.json", {**self.receipt, field: "changed"})
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "checkpoint"):
                self.prepare()
        self.assertFalse(self.output.exists())

    def test_prepare_resumes_only_unchanged_study(self):
        items, receipt = self.prepare()
        self.assertEqual(items, [(r["id"], r["problem"]) for r in self.rows])
        self.assertEqual(receipt, self.receipt)
        manifest = pairs.read(self.output / "manifest.json")
        self.assertEqual(manifest["references"], digest(self.study / "cases.json"))
        self.assertEqual(manifest["source"]["scripts/evaluate_calculator_pairs.py"],
                         digest(Path(pairs.__file__)))
        self.assertNotIn("private-key", str(manifest))
        self.assertEqual(self.prepare(), (items, receipt))
        for name in ("questions.json", "cases.json", "protocol.md"):
            path = self.study / name
            saved = path.read_bytes()
            path.write_bytes(saved + b" ")
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.prepare()
            path.write_bytes(saved)
        for settings in ({"threads": 4}, {"version": "changed"}):
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                self.prepare(**settings)
        self.assertEqual(pairs.read(self.output / "manifest.json"), manifest)

    def test_will_not_adopt_an_existing_run_without_a_manifest(self):
        self.output.mkdir()
        save_json(self.output / "request-000.json", [])
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertFalse((self.output / "manifest.json").exists())

    def test_all_requests_precede_paired_answers_including_short_last_batch(self):
        items = [(str(i), f"Question {i}") for i in range(10)]
        jobs = list(pairs.plan(items))
        self.assertEqual([(arm, start, limit) for arm, start, _, limit in jobs],
                         [("request", 0, 96), ("request", 8, 96),
                          ("direct", 0, 768), ("assisted", 0, 768),
                          ("direct", 8, 768), ("assisted", 8, 768)])
        for _, start, group, _ in jobs:
            self.assertEqual(group, items[start:start + 8])

    def collect(self, items, requests, interrupt=None):
        def simulate(path, model, tokenizer, group, chats, limit):
            if path.name == interrupt:
                raise InterruptedError
            if path.exists():
                return pairs.read(path)
            planning = path.name.startswith("request")
            rows = [{"id": key, "messages": messages, "eos": True,
                     "raw": requests[key] if planning else "test response"}
                    for (key, _), messages in zip(group, chats, strict=True)]
            save_json(path, rows)
            return rows

        with patch.object(pairs.base, "batch", side_effect=simulate), redirect_stdout(StringIO()):
            pairs.collect(self.output, items, None, None)

    def test_interrupted_run_uses_each_saved_request_only_for_its_question(self):
        items, _ = self.prepare()
        summary = self.output / "summary.json"
        with self.assertRaises(InterruptedError):
            self.collect(items, {"a": "calc(7+9)", "b": "calc(7+9+15)"}, "direct-000.json")
        self.assertFalse(summary.exists())
        self.collect(items, {})
        request, direct, assisted = [pairs.read(self.output / f"{arm}-000.json")
                                     for arm in ("request", "direct", "assisted")]
        for i, (_, problem) in enumerate(items):
            self.assertEqual(request[i]["messages"][-1]["content"], problem)
            self.assertEqual(direct[i]["messages"][-1]["content"], problem)
            self.assertNotIn("private-key", str(assisted[i]))
        self.assertTrue(assisted[0]["messages"][-1]["content"].endswith("7+9 = 16"))
        self.assertTrue(assisted[1]["messages"][-1]["content"].endswith("7+9+15 = 31"))
        expected = {f"{arm}-000.json": digest(self.output / f"{arm}-000.json")
                    for arm in ("request", "direct", "assisted")}
        self.assertEqual(pairs.read(summary), expected)
        self.collect(items, {})
        self.assertEqual(pairs.read(summary), expected)

    def test_skipped_and_rejected_requests_leave_solution_prompts_unchanged(self):
        items, _ = self.prepare()
        self.collect(items, {"a": "SKIP", "b": "not an expression"})
        self.assertEqual(pairs.read(self.output / "direct-000.json"),
                         pairs.read(self.output / "assisted-000.json"))

    def test_completed_run_checks_summary_and_all_files_before_inference(self):
        items, _ = self.prepare()
        self.collect(items, {"a": "SKIP", "b": "SKIP"})
        summary = self.output / "summary.json"
        original = pairs.read(summary)
        path = self.output / "assisted-000.json"
        with patch.object(pairs.base, "batch") as batch:
            for invalid in ({}, {**original, "other.json": "unexpected"}):
                save_json(summary, invalid)
                with self.assertRaisesRegex(ValueError, "hashes"):
                    pairs.collect(self.output, items, None, None)
            save_json(summary, original)
            path.write_bytes(path.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "hashes"):
                pairs.collect(self.output, items, None, None)
            path.unlink()
            with self.assertRaisesRegex(ValueError, "hashes"):
                pairs.collect(self.output, items, None, None)
            batch.assert_not_called()
