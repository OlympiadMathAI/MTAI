import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from mtai.__main__ import main
from mtai.pipeline import SolveConfig, extract_proof_body, run_solve, run_verify


class PipelineTests(unittest.TestCase):
    def test_default_never_calls_gemini_or_lean_and_labels_candidate_unverified(self):
        with tempfile.TemporaryDirectory() as directory:
            ideas, lean = Mock(), Mock()
            qwen = Mock(return_value="An informal candidate.")
            result = run_solve(SolveConfig(problem="Prove P.", output_root=Path(directory)),
                               idea_generator=ideas, qwen_generator=qwen, verifier=lean)
            self.assertEqual(result["status"], "unverified")
            self.assertFalse(result["original_problem_verified"])
            ideas.assert_not_called()
            lean.assert_not_called()
            self.assertEqual(qwen.call_args.kwargs["adapter"], Path("outputs/math-soup"))
            run = Path(result["run_dir"])
            self.assertEqual((run / "solution.txt").read_text(), "An informal candidate.")
            self.assertEqual(json.loads((run / "result.json").read_text()), result)

    def test_all_three_stages_pass_explicit_inputs_and_scope_verification(self):
        with tempfile.TemporaryDirectory() as directory:
            ideas = Mock(return_value="Use induction.")
            qwen = Mock(side_effect=["Candidate", "```lean\nby rfl\n```"])
            lean = Mock(return_value={"status": "verified", "assumptions": [], "diagnostics": ""})
            result = run_solve(SolveConfig(problem="P", output_root=Path(directory),
                               use_gemini=True, gemini_model="selected-model", statement="1 = 1"),
                               idea_generator=ideas, qwen_generator=qwen, verifier=lean)
            self.assertEqual(result["status"], "formal_statement_verified")
            self.assertFalse(result["original_problem_verified"])
            self.assertEqual(result["verification_scope"], "supplied_formal_statement_only")
            self.assertEqual(qwen.call_args_list[0].kwargs["ideas"], "Use induction.")
            self.assertEqual(qwen.call_args_list[1].kwargs["statement"], "1 = 1")
            self.assertEqual(qwen.call_args_list[1].kwargs["solution"], "Candidate")
            self.assertEqual(lean.call_args.args, ("1 = 1", "by rfl"))

    def test_replay_can_verify_without_any_model(self):
        with tempfile.TemporaryDirectory() as directory:
            models = Mock(side_effect=AssertionError("Model must not run"))
            lean = Mock(return_value={"status": "rejected", "diagnostics": "Type mismatch"})
            result = run_solve(SolveConfig(problem="P", output_root=Path(directory),
                               solution="Saved candidate", statement="1 = 2", proof="by rfl", offline=True),
                               idea_generator=models, qwen_generator=models, verifier=lean)
            self.assertEqual(result["status"], "verification_failed")
            self.assertEqual(result["formal_verification"]["status"], "rejected")
            self.assertEqual(result["candidate"]["provenance"], "unknown")
            self.assertIsNone(result["candidate"]["model"])
            self.assertIsNone(result["qwen"]["candidate_generation"])
            self.assertIsNone(result["qwen"]["proof_generation"])
            models.assert_not_called()

    def test_invalid_combinations_fail_before_creating_run_or_calling_provider(self):
        cases = [{"offline": True, "use_gemini": True}, {"proof": "by rfl"},
                 {"max_new_tokens": 0}, {"timeout_seconds": float("nan")},
                 {"threads": 0}, {"base_model": "Qwen/test"},
                 {"use_gemini": True, "solution": "Saved"}]
        for values in cases:
            with self.subTest(values=values), tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / "runs"
                with self.assertRaises(ValueError):
                    run_solve(SolveConfig(problem="P", output_root=root, **values))
                self.assertFalse(root.exists())

    def test_exception_message_cannot_leak_secrets_and_prior_artifacts_remain(self):
        with tempfile.TemporaryDirectory() as directory:
            qwen = Mock(side_effect=RuntimeError("request secret-token in URL"))
            result = run_solve(SolveConfig(problem="P", output_root=Path(directory)), qwen_generator=qwen)
            run = Path(result["run_dir"])
            self.assertEqual(result["status"], "error")
            self.assertEqual(result["error"]["stage"], "candidate")
            self.assertNotIn("secret-token", (run / "result.json").read_text())
            self.assertEqual((run / "problem.txt").read_text(), "P")

    def test_artifact_redaction_and_unique_run_paths(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {"GEMINI_API_KEY": "secret-value"}):
            config = SolveConfig(problem="secret-value", solution="Saved secret-value", output_root=Path(directory))
            first, second = run_solve(config), run_solve(config)
            self.assertNotEqual(first["run_dir"], second["run_dir"])
            for path in Path(first["run_dir"]).glob("*.txt"):
                self.assertNotIn("secret-value", path.read_text())

    def test_formalization_prose_is_not_silently_discarded(self):
        for text in ("Here is the proof:\n```lean\nby rfl\n```", "```lean\nby rfl\n```\nUnrelated"):
            with self.assertRaises(ValueError):
                extract_proof_body(text)
        self.assertEqual(extract_proof_body("```lean4\nby rfl\n```"), "by rfl")

    def test_local_adapter_manifest_records_base_identity_without_loading_weights(self):
        with tempfile.TemporaryDirectory() as directory:
            adapter = Path(directory) / "adapter"
            adapter.mkdir()
            (adapter / "adapter_config.json").write_text(json.dumps({"base_model_name_or_path": "Qwen/base"}))
            (adapter / "training_manifest.json").write_text(json.dumps({"model_revision": "pinned-commit"}))
            result = run_solve(SolveConfig(problem="P", adapter=adapter,
                                           output_root=Path(directory) / "runs"),
                               qwen_generator=Mock(return_value="Generated"))
            self.assertEqual(result["candidate"]["model"]["base_model"], "Qwen/base")
            self.assertEqual(result["qwen"]["candidate_generation"]["revision"], "pinned-commit")

    def test_saved_candidate_does_not_inherit_formalization_model_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            qwen = Mock(return_value="by rfl")
            lean = Mock(return_value={"status": "verified"})
            result = run_solve(SolveConfig(problem="P", solution="Arbitrary saved text",
                                           statement="1 = 1", output_root=Path(directory)),
                               qwen_generator=qwen, verifier=lean)
            self.assertIsNone(result["candidate"]["model"])
            self.assertEqual(result["candidate"]["provenance"], "unknown")
            self.assertIsNone(result["qwen"]["candidate_generation"])
            self.assertEqual(result["qwen"]["proof_generation"]["adapter"], str(Path("outputs/math-soup")))
            qwen.assert_called_once()

    def test_verify_preserves_missing_tool_as_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_verify("True", "by trivial", output_root=Path(directory),
                                verifier=Mock(return_value={"status": "unavailable", "diagnostics": "Install Lean"}))
            self.assertEqual(result["status"], "unavailable")
            self.assertFalse(result["original_problem_verified"])

    def test_cli_verification_failure_has_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as directory:
            statement, proof = Path(directory) / "statement.txt", Path(directory) / "proof.txt"
            statement.write_text("1 = 2")
            proof.write_text("by rfl")
            with patch("mtai.__main__.run_verify", return_value={"status": "rejected"}) as verify:
                with redirect_stdout(io.StringIO()):
                    status = main(["verify", "--statement-file", str(statement), "--proof-file", str(proof)])
            self.assertEqual(status, 1)
            self.assertEqual(verify.call_args.args, ("1 = 2", "by rfl"))

    def test_cli_offline_and_gemini_fail_without_provider_calls(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main(["solve", "--problem", "P", "--offline", "--gemini"]), 2)

    def test_cli_json_preserves_math_unicode_on_cp1252_console(self):
        with tempfile.TemporaryDirectory() as directory:
            statement, proof = Path(directory) / "statement.txt", Path(directory) / "proof.txt"
            statement.write_text("∀ n : Nat, n = n", encoding="utf-8")
            proof.write_text("by intro n; rfl", encoding="utf-8")
            output = io.BytesIO()
            console = io.TextIOWrapper(output, encoding="cp1252", errors="strict")
            expected = {"status": "verified", "formal_statement": "∀ n : Nat, n = n"}
            with patch("mtai.__main__.run_verify", return_value=expected), redirect_stdout(console):
                status = main(["verify", "--statement-file", str(statement), "--proof-file", str(proof)])
            console.flush()
            self.assertEqual(status, 0)
            self.assertEqual(json.loads(output.getvalue().decode("cp1252")), expected)
            console.detach()


if __name__ == "__main__":
    unittest.main()
