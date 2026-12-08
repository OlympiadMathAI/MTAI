"""Broader-suite integrity and frozen candidate checks without model execution."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_kaggle_report005 as runtime


class BroaderEvaluationTests(unittest.TestCase):
    def setUp(self):
        parent = ROOT / ".cache/tmp/report005-tests"
        parent.mkdir(parents=True, exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(dir=parent)
        self.root = Path(self.temporary.name).resolve()
        assert self.root.is_relative_to(parent.resolve())
        self.addCleanup(self.temporary.cleanup)

    def write_json(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value) + "\n", encoding="utf-8")

    def fixture(self):
        for name in (*runtime.SOURCE_FILES, *runtime.DATA_FILES):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"test fixture")
        self.write_json(runtime.ADAPTER_REL + "/adapter_config.json", {
            "base_model_name_or_path": runtime.MODEL, "revision": runtime.REVISION,
            "peft_type": "LORA", "r": 16, "lora_alpha": 32})
        identity = {"model": runtime.MODEL, "revision": runtime.REVISION, "step": 14,
            "adapter_sha256": runtime.sha256(self.root / runtime.ADAPTER_REL / "adapter_model.safetensors"),
            "config_sha256": runtime.sha256(self.root / runtime.ADAPTER_REL / "adapter_config.json")}
        for name, key in (("SELECTED_ADAPTER_SHA256", "adapter_sha256"), ("SELECTED_CONFIG_SHA256", "config_sha256")):
            replacement = patch.object(runtime, name, identity[key])
            replacement.start()
            self.addCleanup(replacement.stop)
        self.write_json(runtime.ADAPTER_REL + "/pilot-checkpoint.json", identity)
        selection = {"selected_variant": "lr1e-4-step14", "checkpoint_identity": identity}
        self.write_json(runtime.RECEIPT, {"experiment": "pilot-004", "status": "frozen", **selection,
            "development_selection_sha256": runtime.DEVELOPMENT_SELECTION_SHA256})
        self.questions = [{"id": f"case-{i}", "problem": f"What is {i}+1?", "type": "exact_answer", "topic": "Algebra",
            "difficulty": 1, "source_id": f"fixture-{i}", "problem_sha256": hashlib.sha256(f"What is {i}+1?".encode()).hexdigest()} for i in (1, 2, 3)]
        self.references = [{"id": f"case-{i}", "answer": str(i+1), "solution": f"Adding one gives {i+1}.",
            "reference_status": "assistant_reviewed_not_formally_verified"} for i in (1, 2, 3)]
        self.suite = {"report": "005", "status": "frozen_before_report005_generation", "counts": {"questions": 3},
            "review": {"unresolved": 0}, "development_selection_sha256": runtime.DEVELOPMENT_SELECTION_SHA256}
        self.request = {"experiment": "pilot-004", "report": "005", "phase": "broader_evaluation",
            "variants": ["base", "candidate"], "questions": 3, "expected_generations": 6,
            "model": runtime.MODEL, "revision": runtime.REVISION,
            "baseline_runtime": dict(runtime.BASELINE_RUNTIME),
            "development_selection_sha256": runtime.DEVELOPMENT_SELECTION_SHA256, "selection": selection,
            "generation": {"dtype": "float16", "seed": 42, "max_new_tokens": 1536, "do_sample": False, "num_beams": 1}}
        self.rebind()

    def rebind(self):
        self.suite["files"] = {}
        for name, rows in (("questions.jsonl", self.questions), ("references.jsonl", self.references)):
            path = self.root / runtime.SUITE_REL / name
            path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            self.suite["files"][name] = {"sha256": runtime.sha256(path), "bytes": path.stat().st_size, "rows": len(rows)}
        self.write_json(runtime.SUITE_REL + "/manifest.json", self.suite)
        self.request.update(suite_manifest_sha256=runtime.sha256(self.root / runtime.SUITE_REL / "manifest.json"),
            source_files={name: runtime.sha256(self.root/name) for name in runtime.SOURCE_FILES},
            data_files={name: runtime.sha256(self.root/name) for name in runtime.DATA_FILES})

    def test_dynamic_reviewed_count_and_prompt_separation(self):
        self.fixture()
        questions, refs = runtime.validate_inputs(self.root, self.request)
        self.assertEqual(len(questions), 3)
        self.assertEqual(len(refs), 3)
        from mtai.evaluation import model_messages
        first = model_messages(questions[0])
        refs[questions[0]["id"]]["solution"] = "SECRET REFERENCE SENTINEL"
        self.assertEqual(first, model_messages(questions[0]))
        self.assertNotIn("SECRET REFERENCE SENTINEL", str(first))

    def test_answer_bearing_question_rejected_even_with_updated_hashes(self):
        self.fixture()
        self.questions[0]["answer"] = "2"
        self.rebind()
        with self.assertRaisesRegex(ValueError, "Question-only"):
            runtime.validate_inputs(self.root, self.request)

    def test_duplicate_references_rejected_even_with_updated_hashes(self):
        self.fixture()
        self.references[1] = copy.deepcopy(self.references[0])
        self.rebind()
        with self.assertRaisesRegex(ValueError, "distinct and aligned"):
            runtime.validate_inputs(self.root, self.request)

    def test_unresolved_reference_review_cannot_launch(self):
        self.fixture()
        self.suite["review"]["unresolved"] = 1
        self.rebind()
        with self.assertRaisesRegex(ValueError, "resolved reference review"):
            runtime.validate_inputs(self.root, self.request)

    def test_changed_file_without_rebinding_is_rejected(self):
        self.fixture()
        (self.root / runtime.SUITE_REL / "references.jsonl").write_text("{}\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Changed input"):
            runtime.validate_inputs(self.root, self.request)

    def test_count_and_generation_drift_rejected(self):
        self.fixture()
        for count in (0, 193, True):
            with self.subTest(count=count), self.assertRaisesRegex(ValueError, "count"):
                runtime.validate_inputs(self.root, {**self.request, "questions": count})
        altered = copy.deepcopy(self.request)
        altered["generation"]["max_new_tokens"] = 2048
        with self.assertRaisesRegex(ValueError, "generation settings"):
            runtime.validate_inputs(self.root, altered)

    def test_later_checkpoint_cannot_replace_step14(self):
        self.fixture()
        receipt = json.loads((self.root / runtime.RECEIPT).read_text())
        receipt["selected_variant"] = "lr1e-4-step27"
        receipt["checkpoint_identity"]["step"] = 27
        with self.assertRaisesRegex(ValueError, "step-14"):
            runtime.validate_selection(receipt)
        receipt["selected_variant"] = "lr1e-4-step14"
        receipt["checkpoint_identity"]["step"] = 14
        receipt["checkpoint_identity"]["adapter_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "unchanged"):
            runtime.validate_selection(receipt)

    def test_generation_configuration_matches_report004(self):
        def settings(name):
            tree = ast.parse((ROOT / "scripts" / name).read_text(encoding="utf-8"))
            worker = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "evaluate_worker")
            value = next(n.value for n in ast.walk(worker) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "settings" for t in n.targets))
            return ast.dump(value, include_attributes=False)
        self.assertEqual(settings("run_kaggle_report005.py"), settings("run_kaggle_pilot004_test.py"))

    def test_runtime_drift_fails_before_generation(self):
        runtime.validate_runtime({**runtime.BASELINE_RUNTIME, "gpu": "Tesla T4"})
        for changed in ({"torch": "2.12.0+cu130"}, {"cuda": "13.1"}, {"gpu": "A100"}):
            with self.subTest(changed=changed), self.assertRaisesRegex(RuntimeError, "differs from Report 004"):
                runtime.validate_runtime({**runtime.BASELINE_RUNTIME, "gpu": "Tesla T4", **changed})


if __name__ == "__main__":
    unittest.main()
