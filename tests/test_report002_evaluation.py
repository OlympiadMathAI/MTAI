import contextlib
import importlib.util
import json
from pathlib import Path
import tempfile
import types
import unittest
from unittest.mock import patch

from mtai.evaluation import (VARIANTS, adapter_identity, automatic_answer, grade_summary,
    initialize_run, last_boxed_answer, load_suite, model_messages, object_hash,
    save_json, sha256, validate_records)

ROOT = Path(__file__).resolve().parents[1]


def script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


runner = script("evaluate_report002")
grader = script("grade_report002")


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.suite = self.root / "suite"
        self.suite.mkdir()
        self.questions = [
            {"id": "q1", "problem": "Compute two plus two.", "topic": "algebra", "difficulty": 3,
             "type": "exact_answer", "source_id": "test1"},
            {"id": "p1", "problem": "Prove n+0=n for natural n.", "topic": "algebra", "difficulty": "proof",
             "type": "proof", "source_id": "test2"}]
        self.references = {
            "q1": {"id": "q1", "answer": "4", "solution": "SECRET_REFERENCE: two and two make four.", "scoring_rubric": "Check arithmetic."},
            "p1": {"id": "p1", "answer": None, "solution": "SECRET_PROOF_REFERENCE: additive identity.", "scoring_rubric": "Justify identity."}}
        for name, rows in (("questions.jsonl", self.questions), ("references.jsonl", list(self.references.values()))):
            (self.suite / name).write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        self.suite_manifest = {"schema_version": 1, "suite_id": "test", "files": {
            name: {"sha256": sha256(self.suite / name), "bytes": (self.suite / name).stat().st_size, "rows": 2}
            for name in ("questions.jsonl", "references.jsonl")}}
        save_json(self.suite / "manifest.json", self.suite_manifest)
        self.manifest = {"suite_manifest_sha256": sha256(self.suite / "manifest.json"),
            "suite_files": {name: value["sha256"] for name, value in self.suite_manifest["files"].items()},
            "case_ids": [q["id"] for q in self.questions], "variants": list(VARIANTS),
            "max_new_tokens": 100, "prompt_sha256": {q["id"]: object_hash(model_messages(q)) for q in self.questions}}

    def record(self, case="q1", variant="base", previous=None, **changes):
        item = {"case_id": case, "variant": variant, "status": "generated", "response": "\\boxed{4}",
                "generated_tokens": 5, "input_token_sha256": "a" * 64, "end_condition": "eos",
                "prompt_sha256": self.manifest["prompt_sha256"][case],
                "previous_sha256": previous or object_hash(self.manifest)}
        item.update(changes)
        item["record_sha256"] = object_hash(item)
        return item

    def test_suite_hashes_and_question_only_prompt_block_reference_leakage(self):
        _, questions, refs = load_suite(self.suite)
        self.assertEqual(refs, {})
        messages = model_messages({**questions[0], "answer": "SECRET", "solution": "SECRET"})
        self.assertNotIn("SECRET", json.dumps(messages))
        self.assertEqual(messages[-1]["content"], self.questions[0]["problem"])
        with (self.suite / "questions.jsonl").open("a") as stream:
            stream.write("{}\n")
        with self.assertRaisesRegex(ValueError, "checksum"):
            load_suite(self.suite)

    def test_answer_fields_cannot_be_inserted_into_question_file_even_with_updated_manifest(self):
        self.questions[0]["answer"] = "4"
        path = self.suite / "questions.jsonl"
        path.write_text("".join(json.dumps(q) + "\n" for q in self.questions))
        self.suite_manifest["files"][path.name].update(sha256=sha256(path), bytes=path.stat().st_size)
        save_json(self.suite / "manifest.json", self.suite_manifest)
        with self.assertRaisesRegex(ValueError, "allowed question"):
            load_suite(self.suite)

    def test_resume_rejects_changed_settings_and_retained_bytes(self):
        run = self.root / "run"
        initialize_run(run, self.manifest, self.suite)
        initialize_run(run, self.manifest, self.suite)
        with self.assertRaisesRegex(ValueError, "settings"):
            initialize_run(run, {**self.manifest, "max_new_tokens": 200}, self.suite)
        (run / "questions.jsonl").write_text("changed")
        with self.assertRaisesRegex(ValueError, "question copy"):
            initialize_run(run, self.manifest, self.suite)

    def test_record_chain_unknown_variants_duplicates_and_input_mismatch_are_rejected(self):
        first = self.record()
        second = self.record(variant="run001", previous=first["record_sha256"])
        self.assertEqual(len(validate_records([first, second], self.manifest)), 2)
        for bad in ({**first, "response": "tampered"}, self.record(variant="unexpected")):
            with self.assertRaises(ValueError):
                validate_records([bad], self.manifest)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate_records([first, first], self.manifest)
        bad = self.record(variant="run001", previous=first["record_sha256"], input_token_sha256="b" * 64)
        with self.assertRaisesRegex(ValueError, "different input tokens"):
            validate_records([first, bad], self.manifest)

    def test_conservative_answer_matching_never_equates_matching_answer_with_proof(self):
        ref = {"answer": "\\frac{1}{2}"}
        self.assertEqual(automatic_answer(self.record(response="\\boxed{0.5}"), ref)["status"], "match")
        self.assertEqual(automatic_answer(self.record(response="\\boxed{0.6}"), ref)["status"], "mismatch")
        self.assertEqual(automatic_answer(self.record(response="\\boxed{x+x}"), {"answer": "2x"})["status"], "review_required")
        self.assertEqual(automatic_answer(self.record(end_condition="token_limit"), {"answer": "4"})["status"], "review_required")
        self.assertIsNone(last_boxed_answer("\\boxed{4} then \\boxed{5}"))
        self.assertIsNone(last_boxed_answer("\\boxed{4} but the final answer is 5"))
        self.assertEqual(automatic_answer(self.record(), {"answer": None})["status"], "not_applicable")
        self.assertEqual(automatic_answer(self.record(response="\\boxed{1 2}"), {"answer": "12"})["status"], "review_required")
        self.assertEqual(automatic_answer(self.record(response="\\boxed{\\text{a b}}"), {"answer": "\\text{ab}"})["status"], "review_required")
        self.assertEqual(automatic_answer(self.record(response="\\boxed{\\frac {1}{ 2 }}"), ref)["status"], "match")

    def test_full_denominators_and_pending_grades(self):
        summary = grade_summary(self.questions, [self.record()], self.references)
        for variant in VARIANTS:
            metrics = summary["variants"][variant]
            self.assertEqual(metrics["denominator"], 2)
            self.assertEqual(metrics["answer_denominator"], 1)
            self.assertEqual(metrics["proof_denominator"], 1)
            self.assertIsNone(metrics["complete_solution_accuracy"])
            self.assertEqual(metrics["complete_solution_correct"], 0)
        self.assertEqual(summary["status"], "grading_pending")
        self.assertEqual(summary["variants"]["base"]["automatic_final_answer"]["match"], 1)

    def test_manual_proof_and_answer_grades_remain_separate(self):
        answer, proof = self.record(), self.record(case="p1")
        grades = {("q1", "base"): {"answer": "correct", "solution": "incorrect", "proof": "not_applicable", "rationale": "Correct answer, invalid derivation."},
                  ("p1", "base"): {"answer": None, "solution": "correct", "proof": "valid", "rationale": "Complete proof."}}
        metrics = grade_summary(self.questions, [answer, proof], self.references, grades)["variants"]["base"]
        self.assertEqual(metrics["answer_accuracy"], 1)
        self.assertEqual(metrics["complete_solution_accuracy"], 0.5)
        self.assertEqual(metrics["proof_accuracy"], 1)
        grades[("p1", "base")]["answer"] = "correct"
        with self.assertRaisesRegex(ValueError, "proof cases require null"):
            grade_summary(self.questions, [answer, proof], self.references, grades)

    def test_failed_generations_count_as_failures_not_missing_or_success(self):
        records = []
        for question in self.questions:
            for variant in VARIANTS:
                records.append({"case_id": question["id"], "variant": variant, "status": "error"})
        summary = grade_summary(self.questions, records, self.references)
        self.assertEqual(summary["status"], "graded")
        self.assertEqual(summary["variants"]["base"]["generation_errors"], 2)
        self.assertEqual(summary["variants"]["base"]["complete_solution_accuracy"], 0)

    def test_adapter_metadata_pins_base_and_disallows_unsafe_disable(self):
        directory = self.root / "adapter"
        directory.mkdir()
        config = {"base_model_name_or_path": "model", "revision": "revision", "peft_type": "LORA", "bias": "none"}
        save_json(directory / "adapter_config.json", config)
        save_json(directory / "training_manifest.json", {"model": "model", "model_revision": "revision"})
        (directory / "adapter_model.safetensors").write_bytes(b"weights")
        self.assertIn("files", adapter_identity(directory, "model", "revision"))
        with self.assertRaisesRegex(ValueError, "pinned"):
            adapter_identity(directory, "model", "other")
        config["modules_to_save"] = ["lm_head"]
        save_json(directory / "adapter_config.json", config)
        with self.assertRaisesRegex(ValueError, "disabled-adapter"):
            adapter_identity(directory, "model", "revision")

    def test_blinded_packet_maps_once_and_rejects_edited_response(self):
        run = self.root / "run"
        initialize_run(run, self.manifest, self.suite)
        record = self.record()
        (run / "generations.jsonl").write_text(json.dumps(record) + "\n")
        packet = self.root / "review"
        grader.export_review(self.suite, run, packet)
        row = json.loads((packet / "review.jsonl").read_text())
        self.assertNotIn("variant", row)
        self.assertEqual(grader.load_manual(packet, run, self.questions, [record], self.references), {})
        row["grade"] = {"answer": "correct", "solution": "correct", "proof": "not_applicable", "rationale": "Arithmetic checked."}
        (packet / "review.jsonl").write_text(json.dumps(row) + "\n")
        self.assertIn(("q1", "base"), grader.load_manual(packet, run, self.questions, [record], self.references))
        row["response"] = "changed"
        (packet / "review.jsonl").write_text(json.dumps(row) + "\n")
        with self.assertRaisesRegex(ValueError, "Only the grade"):
            grader.load_manual(packet, run, self.questions, [record], self.references)

    def test_three_variants_share_one_base_and_question_only_inputs_and_resume(self):
        adapters = []
        for name in ("run001", "run002"):
            directory = self.root / name
            directory.mkdir()
            save_json(directory / "adapter_config.json", {
                "base_model_name_or_path": runner.MODEL, "revision": runner.REVISION,
                "peft_type": "LORA", "bias": "none"})
            save_json(directory / "training_manifest.json", {"model": runner.MODEL, "model_revision": runner.REVISION})
            (directory / "adapter_model.safetensors").write_bytes(name.encode())
            adapters.append(directory)
        calls = {"base_loads": 0, "prompts": [], "variants": []}

        class Tokens:
            def __init__(self, values): self.values = values
            def tolist(self): return self.values

        class Batch(dict):
            def to(self, device): return self

        class Tokenizer:
            chat_template, eos_token_id, pad_token_id = "fixed template", 9, 0
            def apply_chat_template(self, messages, **kwargs):
                calls["prompts"].append(messages)
                return Batch(input_ids=[Tokens([ord(c) for c in messages[-1]["content"]])])
            def decode(self, ids, **kwargs): return "\\boxed{4}"

        class Output:
            def __getitem__(self, item): return Tokens([4, 9])

        class Model:
            def __init__(self):
                self.active, self.enabled = "run001", True
                self.config = types.SimpleNamespace(max_position_embeddings=4096)
                self.generation_config = types.SimpleNamespace(to_dict=lambda: {"do_sample": False})
            def to(self, device): return self
            def eval(self): return self
            def load_adapter(self, directory, **kwargs): pass
            def set_adapter(self, name): self.active = name
            def get_model_status(self):
                return types.SimpleNamespace(enabled=self.enabled, active_adapters=[self.active], merged_adapters=[])
            @contextlib.contextmanager
            def disable_adapter(self):
                self.enabled = False
                try: yield
                finally: self.enabled = True
            def generate(self, **kwargs):
                calls["variants"].append("base" if not self.enabled else self.active)
                self.assertions = kwargs
                return Output()

        model = Model()
        def load_base(*args, **kwargs):
            calls["base_loads"] += 1
            return model
        torch = types.SimpleNamespace(set_num_threads=lambda n: None, manual_seed=lambda n: None,
            float32="float32", float16="float16", inference_mode=contextlib.nullcontext)
        transformers = types.SimpleNamespace(
            AutoTokenizer=types.SimpleNamespace(from_pretrained=lambda *a, **kw: Tokenizer()),
            AutoModelForCausalLM=types.SimpleNamespace(from_pretrained=load_base))
        peft = types.SimpleNamespace(PeftModel=types.SimpleNamespace(from_pretrained=lambda base, *a, **kw: base))
        args = types.SimpleNamespace(suite=self.suite, output=self.root / "model-run", run001=adapters[0], run002=adapters[1],
            max_new_tokens=64, threads=1, device="cpu", allow_download=False, check_only=False)
        with patch.dict("sys.modules", {"torch": torch, "transformers": transformers, "peft": peft}), \
             patch.object(runner.importlib.metadata, "version", return_value="test"):
            runner.run(args)
            runner.run(args)
        self.assertEqual(calls["base_loads"], 1)
        self.assertEqual(calls["variants"], ["base", "run001", "run002", "run001", "run002", "base"])
        self.assertEqual(len(calls["prompts"]), 2)
        self.assertNotIn("SECRET", json.dumps(calls["prompts"]))
        retained = [json.loads(line) for line in (args.output / "generations.jsonl").read_text().splitlines()]
        for case in ("q1", "p1"):
            self.assertEqual(len({r["input_token_sha256"] for r in retained if r["case_id"] == case}), 1)
        complete = json.loads((args.output / "generation-complete.json").read_text())
        self.assertEqual(complete["recorded"], 6)
        self.assertEqual(complete["errors"], 0)


if __name__ == "__main__":
    unittest.main()
