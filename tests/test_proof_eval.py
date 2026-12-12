"""Proof-only bundles, prompt isolation and retained records without inference."""
import ast
from contextlib import nullcontext
import copy
import hashlib
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import build_proof_eval_notebook as builder
from scripts import run_kaggle_one_hint as hint
from scripts import run_kaggle_proof_eval as runtime


class ProofEvaluationTests(unittest.TestCase):
    def setUp(self):
        parent = ROOT / ".cache/tmp/proof-eval-tests"
        parent.mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=parent)
        self.root = Path(temporary.name).resolve()
        self.assertTrue(self.root.is_relative_to(parent.resolve()))
        self.addCleanup(temporary.cleanup)
        self.suite_dir, self.adapter = self.root / "suite", self.root / "adapter"
        self.suite_dir.mkdir()
        self.adapter.mkdir()
        (self.adapter / "adapter_model.safetensors").write_bytes(b"synthetic test bytes, not model weights")
        self.write_json(self.adapter / "adapter_config.json", {"base_model_name_or_path": runtime.MODEL,
                        "revision": runtime.REVISION, "peft_type": "LORA", "r": 16, "lora_alpha": 32})
        self.identity = {"model": runtime.MODEL, "revision": runtime.REVISION, "step": 14,
                         "adapter_sha256": runtime.sha256(self.adapter / "adapter_model.safetensors"),
                         "config_sha256": runtime.sha256(self.adapter / "adapter_config.json")}
        for name, key in (("SELECTED_ADAPTER_SHA256", "adapter_sha256"), ("SELECTED_CONFIG_SHA256", "config_sha256")):
            self.patch(runtime.common, name, self.identity[key])
        self.write_json(self.adapter / "pilot-checkpoint.json", self.identity)
        self.selection = self.root / "development-selection.json"
        self.selected = {"experiment": "pilot-004", "status": "frozen", "selected_variant": "lr1e-4-step14", "checkpoint_identity": self.identity}
        self.write_json(self.selection, self.selected)
        self.patch(runtime, "DEVELOPMENT_SELECTION_SHA256", runtime.sha256(self.selection))
        self.receipt = {**self.selected, "development_selection_sha256": runtime.DEVELOPMENT_SELECTION_SHA256}
        self.questions = [{"id": f"proof-{i}", "problem": f"Prove that {i} is an integer.", "type": "proof",
                           "topic": "Number Theory", "difficulty": "olympiad" if i == 1 else 5,
                           "problem_sha256": hashlib.sha256(f"Prove that {i} is an integer.".encode()).hexdigest(),
                           "source_id": f"fixture-{i}"} for i in (1, 2)]
        self.references = [{"id": q["id"], "solution": "PRIVATE_REFERENCE_SENTINEL",
                            "reference_status": "assistant_reviewed_not_formally_verified",
                            "review_rationale": "PRIVATE_REVIEW_SENTINEL", "source_id": q["source_id"]} for q in self.questions]
        self.manifest = {"suite_id": "synthetic-proof-dev", "phase": runtime.PHASE, "split": "development",
                         "status": "frozen_before_generation", "counts": {"questions": 2}, "review": {"unresolved": 0},
                         "development_selection_sha256": runtime.DEVELOPMENT_SELECTION_SHA256,
                         "protocol": {"generation": dict(runtime.GENERATION), "grading": "complete_proof_only"},
                         "reserved_test_manifest_sha256": "a" * 64}
        self.rebind()

    def patch(self, target, name, value):
        replacement = patch.object(target, name, value)
        replacement.start()
        self.addCleanup(replacement.stop)

    @staticmethod
    def write_json(path, value):
        path.write_text(json.dumps(value) + "\n", encoding="utf-8")

    def rebind(self):
        self.manifest["files"] = {}
        for name, rows in (("questions.jsonl", self.questions), ("references.jsonl", self.references)):
            path = self.suite_dir / name
            path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            self.manifest["files"][name] = {"sha256": runtime.sha256(path), "bytes": path.stat().st_size, "rows": len(rows)}
        self.write_json(self.suite_dir / "manifest.json", self.manifest)
        self.suite_hash = runtime.sha256(self.suite_dir / "manifest.json")

    def validate(self):
        return runtime.validate_suite(self.suite_dir, self.suite_hash, with_references=True)

    def bundle(self):
        output = self.root / "bundle"
        result = builder.build(self.suite_dir, output, self.suite_hash, self.adapter, self.selection)
        return output, result, runtime.read_json(output / runtime.REQUEST_NAME)

    def test_dynamic_count_and_question_only_messages(self):
        _, questions = self.validate()
        self.assertEqual(len(questions), 2)
        messages = runtime.proof_messages(questions[0])
        self.references[0]["solution"] = "ANOTHER_PRIVATE_SENTINEL"
        self.assertEqual(messages, runtime.proof_messages(questions[0]))
        self.assertEqual([m["role"] for m in messages], ["system", "user"])
        self.assertEqual(messages[-1]["content"], questions[0]["problem"])
        self.assertNotIn("PRIVATE", json.dumps(messages))

    def hinted_bundle(self):
        for number in (3, 4):
            problem = f"Prove that {number} is an integer."
            case = {**self.questions[0], "id": f"proof-{number}", "problem": problem,
                    "problem_sha256": hashlib.sha256(problem.encode()).hexdigest(), "source_id": f"fixture-{number}"}
            self.questions.append(case)
            self.references.append({**self.references[0], "id": case["id"], "source_id": case["source_id"]})
        self.manifest["counts"]["questions"] = 4
        self.rebind()
        output, _, baseline = self.bundle()
        stage = output / "staged-inputs"
        script = stage / hint.ENTRYPOINT
        script.write_bytes((ROOT / hint.ENTRYPOINT).read_bytes())
        rows, cases = [], []
        for question in self.questions:
            messages = runtime.proof_messages(question)
            messages[1]["content"] += "\n\nHint: Use the definition of an integer."
            rows.append({"id": question["id"], "messages": messages})
            cases.append({"id": question["id"], "hinted_messages_sha256": runtime.object_hash(messages)})
        request = {**baseline, "suite_id": hint.SUITE, "phase": "one_hint_development",
                   "original_manifest_sha256": self.suite_hash, "cases": cases,
                   "source_files": {**baseline["source_files"], hint.ENTRYPOINT: runtime.sha256(script)}}
        self.write_hinted_rows(stage, request, rows)
        return stage, request, rows

    @staticmethod
    def write_hinted_rows(stage, request, rows):
        path = stage / hint.PROMPTS
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        request["source_files"][hint.PROMPTS] = runtime.sha256(path)

    def test_hinted_case_identity_order_and_count_must_match(self):
        stage, request, rows = self.hinted_bundle()
        self.assertEqual(hint.validate_inputs(stage, request), rows)
        wrong_id = {**rows[0], "id": "held-out-case"}
        for changed in (rows[:-1], rows + [wrong_id], [rows[0], *rows[:-1]],
                        [rows[1], rows[0], *rows[2:]], [wrong_id, *rows[1:]]):
            with self.subTest(ids=[r["id"] for r in changed]):
                self.write_hinted_rows(stage, request, changed)
                with self.assertRaises(ValueError):
                    hint.validate_inputs(stage, request)

    def test_hinted_messages_preserve_problem_system_prompt_and_exact_hint(self):
        stage, request, rows = self.hinted_bundle()
        original = self.questions[0]["problem"]
        for content, rehash in ((original, True), (original + "\n\nHint: ", True),
                                ("A different problem\n\nHint: Try induction.", True),
                                (original + "\n\nHint: Use another idea.", False)):
            with self.subTest(content=content):
                changed, altered = copy.deepcopy(rows), copy.deepcopy(request)
                changed[0]["messages"][1]["content"] = content
                if rehash:
                    altered["cases"][0]["hinted_messages_sha256"] = runtime.object_hash(changed[0]["messages"])
                self.write_hinted_rows(stage, altered, changed)
                with self.assertRaisesRegex(ValueError, "original problem, system prompt or frozen hint"):
                    hint.validate_inputs(stage, altered)
        changed = copy.deepcopy(rows)
        changed[0]["messages"][0]["content"] = "A different system prompt"
        request["cases"][0]["hinted_messages_sha256"] = runtime.object_hash(changed[0]["messages"])
        self.write_hinted_rows(stage, request, changed)
        with self.assertRaisesRegex(ValueError, "original problem, system prompt or frozen hint"):
            hint.validate_inputs(stage, request)

    def test_hinted_request_rejects_comparison_identity_drift(self):
        stage, request, _ = self.hinted_bundle()
        for key, value in (("original_manifest_sha256", "0" * 64), ("revision", "0" * 40),
                           ("selection", {}), ("generation", {**runtime.GENERATION, "num_beams": 2})):
            with self.subTest(field=key), self.assertRaises(ValueError):
                hint.validate_inputs(stage, {**request, key: value})

    def test_answer_hint_and_solution_fields_rejected_even_when_rehashed(self):
        original = copy.deepcopy(self.questions[0])
        for field in ("answer", "hint", "solution", "reference_solution", "messages"):
            with self.subTest(field=field):
                self.questions[0] = {**original, field: "secret"}
                self.rebind()
                with self.assertRaisesRegex(ValueError, "Question-only"):
                    self.validate()
        self.questions[0] = {**original, "type": "exact_answer"}
        self.rebind()
        with self.assertRaisesRegex(ValueError, "Question-only"):
            self.validate()

    def test_reference_schema_review_status_and_coverage(self):
        original = copy.deepcopy(self.references)
        for modification in (lambda: self.references[0].update(answer="1"),
                             lambda: self.references[0].update(reference_status="unreviewed"),
                             lambda: self.references.__setitem__(1, copy.deepcopy(self.references[0]))):
            self.references = copy.deepcopy(original)
            modification()
            self.rebind()
            with self.assertRaises(ValueError):
                self.validate()

    def test_changed_source_and_unresolved_suite_fail_closed(self):
        (self.suite_dir / "questions.jsonl").write_text('{}\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "bytes changed"):
            self.validate()
        self.rebind()
        self.manifest["review"]["unresolved"] = 1
        self.rebind()
        with self.assertRaisesRegex(ValueError, "unresolved"):
            self.validate()

    def test_reserved_test_cannot_replace_development_or_enter_file_allowlist(self):
        self.manifest["split"] = "locked_test"
        self.rebind()
        with self.assertRaisesRegex(ValueError, "development"):
            self.validate()
        self.manifest["split"] = "development"
        self.rebind()
        self.manifest["files"]["locked-test.jsonl"] = dict(self.manifest["files"]["questions.jsonl"])
        self.write_json(self.suite_dir / "manifest.json", self.manifest)
        self.suite_hash = runtime.sha256(self.suite_dir / "manifest.json")
        with self.assertRaisesRegex(ValueError, "allowlist"):
            self.validate()

    def test_token_budget_boundary_never_truncates_or_expands_model_context(self):
        runtime.check_token_budget([1] * 2048)
        for tokens, context in (([1] * 2049, 4096), ([1] * 2048, 4095), ([1] * 2049, 32768), ([True], 4096), ([], 4096)):
            with self.subTest(context=context, length=len(tokens)), self.assertRaises(ValueError):
                runtime.check_token_budget(tokens, context)
        self.manifest["protocol"]["generation"]["max_new_tokens"] = 1536
        self.rebind()
        with self.assertRaisesRegex(ValueError, "generation"):
            self.validate()

    def test_strict_json_duplicate_keys_and_blank_rows(self):
        for value in ('{"a":1,"a":2}', '{"nested":{"a":1,"a":2}}', '{"a":NaN}'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                runtime.parse_json(value)
        path = self.root / "blank.jsonl"
        path.write_text('{}\n\n{}\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "blank row"):
            runtime.read_jsonl(path)

    def test_bundle_omits_reference_and_reserved_content_and_preserves_source_hashes(self):
        (self.suite_dir / "reserved-test.jsonl").write_text('PRIVATE_RESERVED_SENTINEL', encoding="utf-8")
        output, result, request = self.bundle()
        self.assertEqual((result["questions"], result["generations"]), (2, 4))
        self.assertFalse(result["references_uploaded"])
        with zipfile.ZipFile(output / runtime.DATA_ARCHIVE) as archive:
            self.assertEqual(set(archive.namelist()), set(runtime.DATA_FILES))
            contents = b"\n".join(archive.read(name) for name in archive.namelist())
            self.assertNotIn(b"PRIVATE_REFERENCE_SENTINEL", contents)
            self.assertNotIn(b"PRIVATE_REVIEW_SENTINEL", contents)
            self.assertNotIn(b"PRIVATE_RESERVED_SENTINEL", contents)
        with zipfile.ZipFile(output / "proof-eval-source.zip") as archive:
            self.assertEqual(set(archive.namelist()), set(runtime.SOURCE_FILES))
            for name in archive.namelist():
                self.assertEqual(hashlib.sha256(archive.read(name)).hexdigest(), request["source_files"][name])
        notebook = runtime.read_json(output / "evaluate_proof_eval_kaggle.ipynb")
        cell = notebook["cells"][1]
        self.assertIsNone(cell["execution_count"])
        self.assertEqual(cell["outputs"], [])
        ast.parse("".join(cell["source"]))
        self.assertNotIn("PRIVATE_REFERENCE_SENTINEL", json.dumps(notebook))
        with self.assertRaises(FileExistsError):
            builder.build(self.suite_dir, output, self.suite_hash, self.adapter, self.selection)
        stage = output / "staged-inputs"
        (stage / "solver_prompt.py").write_text("changed", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Changed"):
            runtime.validate_inputs(stage, request)

    def test_restore_rejects_extra_archive_member_and_reference_runtime_file(self):
        output, _, request = self.bundle()
        incoming = self.root / "incoming"
        incoming.mkdir()
        with zipfile.ZipFile(output / runtime.DATA_ARCHIVE) as archive:
            data = {name: archive.read(name) for name in archive.namelist()}
        data["inputs/proof-eval/references.jsonl"] = b"private"
        archive_path = incoming / runtime.DATA_ARCHIVE
        archive_path.write_bytes(builder.zip_payloads(data))
        changed = {**request, "data_zip_sha256": runtime.sha256(archive_path)}
        with self.assertRaisesRegex(ValueError, "ZIP member"):
            runtime.restore_data(incoming, self.root / "restore", changed)
        stage = output / "staged-inputs"
        (stage / runtime.SUITE_REL / "references.jsonl").write_text('private', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "remain local"):
            runtime.validate_inputs(stage, request)

    def test_zip_and_expanded_restore_match_and_preserve_existing_inputs(self):
        output, _, request = self.bundle()
        intact, expanded = self.root / "intact", self.root / "expanded"
        intact.mkdir()
        expanded.mkdir()
        (intact / runtime.DATA_ARCHIVE).write_bytes((output / runtime.DATA_ARCHIVE).read_bytes())
        with zipfile.ZipFile(output / runtime.DATA_ARCHIVE) as archive:
            for name in archive.namelist():
                path = expanded / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(archive.read(name))
        for source, suffix in ((intact, "zip"), (expanded, "expanded")):
            target = self.root / ("restored-" + suffix)
            runtime.restore_data(source, target, request)
            self.assertEqual({p.relative_to(target).as_posix(): runtime.sha256(p) for p in target.rglob("*") if p.is_file()}, request["data_files"])
            with self.assertRaisesRegex(ValueError, "existing"):
                runtime.restore_data(source, target, request)
        (expanded / "references.jsonl").write_text("private", encoding="utf-8")
        target = self.root / "rejected-expanded"
        with self.assertRaisesRegex(ValueError, "expanded data member"):
            runtime.restore_data(expanded, target, request)
        self.assertFalse(target.exists())

    def test_bootstrap_executes_with_clean_jupyter_arguments_and_checks_source(self):
        output, _, _ = self.bundle()
        code = (output / "proof-eval-kaggle.py").read_text(encoding="utf-8")
        project = self.root / "hosted-project"
        code = code.replace('Path("/kaggle/working")', f'Path({str(self.root)!r})').replace(
            'Path("/kaggle/working/MTAI/math-core-solver")', f'Path({str(project)!r})')
        prior_cwd, prior_argv = Path.cwd(), sys.argv
        try:
            sys.argv = ["ipykernel_launcher", "-f", "connection.json"]
            expected = sys.argv
            def observe(path, run_name):
                self.assertEqual(sys.argv, [str(project / "scripts/run_kaggle_proof_eval.py")])
                self.assertEqual(run_name, "__main__")
                self.assertTrue((project / runtime.REQUEST_NAME).is_file())
            with patch.object(runpy, "run_path", side_effect=observe):
                exec(compile(code, "bootstrap-test", "exec"), {})
            self.assertIs(sys.argv, expected)
            with patch.object(runpy, "run_path", side_effect=RuntimeError("injected")):
                with self.assertRaisesRegex(RuntimeError, "injected"):
                    exec(compile(code, "bootstrap-test", "exec"), {})
            self.assertIs(sys.argv, expected)
            (project / "solver_prompt.py").write_text("changed", encoding="utf-8")
            with patch.object(runpy, "run_path") as launch:
                with self.assertRaisesRegex(FileExistsError, "Different source"):
                    exec(compile(code, "bootstrap-test", "exec"), {})
                launch.assert_not_called()
        finally:
            os.chdir(prior_cwd)
            sys.argv = prior_argv

    def test_adapter_and_runtime_drift_are_rejected(self):
        runtime.validate_adapter(self.adapter, self.receipt)
        (self.adapter / "adapter_model.safetensors").write_bytes(b"different")
        with self.assertRaisesRegex(ValueError, "adapter bytes"):
            runtime.validate_adapter(self.adapter, self.receipt)
        changed = copy.deepcopy(self.receipt)
        changed["selected_variant"] = "lr1e-4-step27"
        with self.assertRaises(ValueError):
            runtime.validate_adapter(self.adapter, changed)
        with self.assertRaises(RuntimeError):
            runtime.common.validate_runtime({"torch": "2.12.0", "cuda": "13.0", "gpu": "Tesla T4"})

    def test_request_cannot_enable_training_grading_or_change_protocol_identity(self):
        output, _, request = self.bundle()
        stage = output / "staged-inputs"
        for field, value in (("training", True), ("automatic_promotion", True), ("development_selection_sha256", "0" * 64),
                             ("assessment", {**runtime.ASSESSMENT, "exact_answer_credit": True}),
                             ("generation", {**runtime.GENERATION, "do_sample": 0})):
            with self.subTest(field=field), self.assertRaises(ValueError):
                runtime.validate_inputs(stage, {**request, field: value})

    def test_worker_retains_full_tokens_and_hash_chains_without_automatic_grades(self):
        output, _, request = self.bundle()
        stage = output / "staged-inputs"
        base_path = stage / ".cache/snapshots" / runtime.REVISION
        base_path.mkdir(parents=True)
        self.patch(runtime, "ROOT", stage)
        self.patch(runtime.common, "configure_environment", lambda: None)
        class Tensor:
            def __init__(self, rows): self.rows = rows
            def __getitem__(self, key):
                row, column = key
                return SimpleNamespace(tolist=lambda: self.rows[row][column])
        prompts = []
        def tokenize(messages, **kwargs):
            prompts.append(messages)
            return [10, 20, 30]
        tokenizer = SimpleNamespace(eos_token_id=2, pad_token_id=None, apply_chat_template=tokenize,
                                    decode=lambda tokens, **kwargs: "Synthetic retained response.")
        model = SimpleNamespace(config=SimpleNamespace(max_position_embeddings=4096, use_cache=False), eval=lambda: None,
                                generate=lambda input_ids, **kwargs: Tensor([input_ids.rows[0] + [40, 50, 2]]))
        torch = SimpleNamespace(__version__=runtime.BASELINE_RUNTIME["torch"], version=SimpleNamespace(cuda=runtime.BASELINE_RUNTIME["cuda"]),
                                cuda=SimpleNamespace(get_device_name=lambda index: "Tesla T4"), float16="fp16", set_num_threads=lambda n: None,
                                tensor=lambda rows, **kwargs: Tensor(rows), ones_like=lambda inputs: inputs, inference_mode=nullcontext)
        transformers = SimpleNamespace(AutoModelForCausalLM=SimpleNamespace(from_pretrained=lambda *a, **k: model),
                                       AutoTokenizer=SimpleNamespace(from_pretrained=lambda *a, **k: tokenizer),
                                       GenerationConfig=SimpleNamespace, set_seed=lambda seed: None)
        peft = SimpleNamespace(PeftModel=SimpleNamespace(from_pretrained=lambda model, *a, **k: model))
        with patch.dict(sys.modules, {"torch": torch, "transformers": transformers, "peft": peft}), patch("importlib.metadata.version", side_effect=lambda name: runtime.PINS[name]):
            messages = [runtime.proof_messages(self.questions[0])]
            for expected in ([], [{"input_tokens": 2, "input_token_sha256": runtime.object_hash([10, 20, 30])}],
                             [{"input_tokens": 3, "input_token_sha256": runtime.object_hash([10, 20, 31])}]):
                with self.subTest(expected=expected), self.assertRaisesRegex(ValueError, "frozen comparison"):
                    runtime.generate_responses(request, "candidate", base_path, self.questions[:1], messages, expected)
            for variant in ("base", "candidate"):
                runtime.evaluate_worker(request, variant, base_path)
                directory = runtime.paths(request)[0] / variant
                previous = runtime.object_hash(runtime.read_json(directory / "run-manifest.json"))
                records = runtime.read_jsonl(directory / "generations.jsonl")
                self.assertEqual(len(records), 2)
                for record in records:
                    self.assertEqual(record["previous_sha256"], previous)
                    previous = record.pop("record_sha256")
                    self.assertEqual(runtime.object_hash(record), previous)
                    self.assertEqual(record["input_ids"], [10, 20, 30])
                    self.assertEqual(record["generated_ids"], [40, 50, 2])
                    self.assertNotIn("automatic_answer", record)
                    self.assertEqual(record["assessment"], runtime.ASSESSMENT)
                    self.assertEqual(record["end_condition"], "eos")
                summary = runtime.read_json(directory / "summary.json")
                self.assertEqual(summary["final_record_sha256"], previous)
                self.assertEqual(summary["denominator"], 2)
            from scripts import run_kaggle_steps as steps
            step_request = {**request, "suite_id": steps.SUITE, "phase": steps.PHASE}
            model.generate = lambda input_ids, generation_config, **kwargs: Tensor(
                [input_ids.rows[0] + [40] * generation_config.max_new_tokens])
            runtime.generate_responses(step_request, "candidate", base_path, self.questions[:1], messages,
                                       output_tokens=steps.OUTPUT_TOKENS, assessment=steps.ASSESSMENT)
            directory = runtime.paths(step_request)[0] / "candidate"
            row, = runtime.read_jsonl(directory / "generations.jsonl")
            manifest = runtime.read_json(directory / "run-manifest.json")
            self.assertEqual(manifest["generation"], steps.GENERATION)
            self.assertEqual(manifest["settings"]["max_new_tokens"], 256)
            self.assertEqual(row["assessment"], steps.ASSESSMENT)
            self.assertEqual((row["generated_tokens"], row["end_condition"]), (256, "token_limit"))
        self.assertTrue(prompts)
        self.assertNotIn("PRIVATE", json.dumps(prompts))


if __name__ == "__main__":
    unittest.main()
