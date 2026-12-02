import hashlib
import io
import json
import os
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from mtai.__main__ import main
from mtai.pipeline import SolveConfig, run_solve
from mtai.providers import (MAX_REPAIR_DIAGNOSTIC_CHARS, ProviderError, generate_qwen,
                            qwen_messages, repair_messages_for_budget)


class ProofRepairTests(unittest.TestCase):
    def config(self, directory, **overrides):
        options = dict(problem="Show a natural number is less than its successor.",
                       statement="∀ n : Nat, n + 1 > n", solution="Use the order on naturals.",
                       proof="by intro n; rfl", proof_repair_attempts=2,
                       output_root=Path(directory), offline=True)
        options.update(overrides)
        return SolveConfig(**options)

    def test_rejection_repair_success_preserves_statement_attempts_and_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            qwen = Mock(return_value="by intro n; omega")
            ideas = Mock(side_effect=AssertionError("No API call is authorized by proof repair"))
            lean = Mock(side_effect=[{"status": "rejected", "diagnostics": "rfl failed"},
                                     {"status": "verified", "assumptions": []}])
            config = self.config(directory)
            result = run_solve(config, qwen_generator=qwen, idea_generator=ideas, verifier=lean)
            self.assertEqual(result["status"], "formal_statement_verified")
            self.assertFalse(result["original_problem_verified"])
            self.assertEqual(result["proof_repair"]["attempts_used"], 1)
            self.assertEqual(result["proof_repair"]["stop_reason"], "verified")
            self.assertIsNone(result["qwen"]["proof_generation"])
            self.assertIsNotNone(result["qwen"]["proof_repair"])
            self.assertEqual(qwen.call_args.kwargs["previous_proof"], config.proof)
            self.assertEqual(qwen.call_args.kwargs["diagnostics"], "rfl failed")
            self.assertTrue(all(call.args[0] == config.statement for call in lean.call_args_list))
            self.assertEqual(qwen.call_args.kwargs["statement"], config.statement)
            self.assertNotIn("solution", qwen.call_args.kwargs)
            expected_hash = hashlib.sha256(config.statement.encode()).hexdigest()
            self.assertEqual(result["statement_sha256"], expected_hash)
            run = Path(result["run_dir"])
            for number, proof in ((1, config.proof), (2, "by intro n; omega")):
                attempt = run / "proof-attempts" / f"attempt-{number:03d}"
                self.assertEqual((attempt / "proof.raw.txt").read_text(), proof)
                self.assertEqual(json.loads((attempt / "result.json").read_text())["statement_sha256"], expected_hash)
            self.assertEqual((run / "proof.lean.txt").read_text(), "by intro n; omega")
            self.assertEqual(json.loads((run / "result.json").read_text()), result)
            ideas.assert_not_called()

    def test_maximum_budget_is_additional_and_never_retries_gemini(self):
        with tempfile.TemporaryDirectory() as directory:
            qwen = Mock(side_effect=["by exact a", "by exact b", "by exact c"])
            lean = Mock(return_value={"status": "rejected", "diagnostics": "Unknown constant"})
            result = run_solve(self.config(directory, proof_repair_attempts=3),
                               qwen_generator=qwen, verifier=lean)
            self.assertEqual(qwen.call_count, 3)
            self.assertEqual(lean.call_count, 4)
            self.assertEqual(len(result["proof_attempts"]), 4)
            self.assertEqual(result["proof_repair"]["stop_reason"], "budget_exhausted")
            self.assertEqual(result["status"], "verification_failed")

    def test_initial_success_does_not_claim_a_model_repair_was_used(self):
        with tempfile.TemporaryDirectory() as directory:
            qwen = Mock()
            result = run_solve(self.config(directory), qwen_generator=qwen,
                               verifier=Mock(return_value={"status": "verified"}))
            qwen.assert_not_called()
            self.assertEqual(result["proof_repair"]["attempts_used"], 0)
            self.assertIsNone(result["qwen"]["proof_repair"])

    def test_repeated_extracted_proposal_stops_before_second_compiler_call(self):
        with tempfile.TemporaryDirectory() as directory:
            qwen = Mock(return_value="```lean\nby intro n; rfl\n```")
            lean = Mock(return_value={"status": "rejected", "diagnostics": "rfl failed"})
            result = run_solve(self.config(directory), qwen_generator=qwen, verifier=lean)
            lean.assert_called_once()
            qwen.assert_called_once()
            self.assertEqual(result["proof_repair"]["stop_reason"], "repeated_proposal")
            self.assertEqual(result["proof_attempts"][-1]["status"], "repeated_proposal")

    def test_invalid_output_can_be_repaired_and_is_never_sent_to_compiler(self):
        for bad in ("Here is a proof:\n```lean\nby trivial\n```", "", None):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as directory:
                qwen = Mock(side_effect=[bad, "by intro n; omega"])
                lean = Mock(return_value={"status": "verified"})
                result = run_solve(self.config(directory, proof=None), qwen_generator=qwen, verifier=lean)
                lean.assert_called_once()
                self.assertEqual(result["proof_attempts"][0]["status"], "invalid_output")
                self.assertEqual(result["proof_repair"]["stop_reason"], "verified")

    def test_external_errors_and_timeout_do_not_trigger_repair(self):
        for status in ("unavailable", "timeout", "error", "unexpected_status"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                qwen = Mock()
                lean = Mock(return_value={"status": status, "diagnostics": "Setup or runtime failure"})
                result = run_solve(self.config(directory), qwen_generator=qwen, verifier=lean)
                qwen.assert_not_called()
                self.assertEqual(result["proof_repair"]["stop_reason"], status)
                self.assertNotEqual(result["status"], "formal_statement_verified")

    def test_verifier_exception_is_retained_without_exception_secret(self):
        with tempfile.TemporaryDirectory() as directory:
            qwen = Mock()
            result = run_solve(self.config(directory), qwen_generator=qwen,
                               verifier=Mock(side_effect=RuntimeError("secret in exception")))
            qwen.assert_not_called()
            self.assertEqual(result["proof_attempts"][0]["status"], "error")
            self.assertNotIn("secret in exception", json.dumps(result))

    def test_generation_failure_preserves_previous_attempt_and_failure_record(self):
        with tempfile.TemporaryDirectory() as directory:
            qwen = Mock(side_effect=RuntimeError("secret URL"))
            result = run_solve(self.config(directory), qwen_generator=qwen,
                               verifier=Mock(return_value={"status": "rejected", "diagnostics": "bad proof"}))
            self.assertEqual(result["status"], "error")
            self.assertEqual(result["error"]["stage"], "proof_repair")
            self.assertEqual(result["proof_attempts"][-1]["status"], "generation_error")
            run = Path(result["run_dir"])
            self.assertTrue((run / "proof-attempts/attempt-001/proof.raw.txt").is_file())
            self.assertEqual(json.loads((run / "proof-attempts/attempt-002/result.json").read_text())["status"],
                             "generation_error")
            self.assertNotIn("secret URL", json.dumps(result))

    def test_feedback_is_bounded_and_redacted_before_qwen(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"GEMINI_API_KEY": "secret-test-key"}):
            qwen = Mock(return_value="by intro n; omega")
            diagnostics = "secret-test-key " + "x" * 20000
            lean = Mock(side_effect=[{"status": "rejected", "diagnostics": diagnostics}, {"status": "verified"}])
            result = run_solve(self.config(directory), qwen_generator=qwen, verifier=lean)
            feedback = qwen.call_args.kwargs["diagnostics"]
            self.assertLessEqual(len(feedback), MAX_REPAIR_DIAGNOSTIC_CHARS)
            self.assertNotIn("secret-test-key", feedback)
            self.assertNotIn("secret-test-key", json.dumps(result))
            messages = qwen_messages("P", statement="True", previous_proof="by trivial", diagnostics=diagnostics)
            self.assertLess(len(messages[-1]["content"]), 7000)
            self.assertIn("untrusted attempt data", messages[-1]["content"])

    def test_bad_budget_or_missing_statement_fails_before_artifact_creation(self):
        for values in ({"proof_repair_attempts": -1}, {"proof_repair_attempts": 4},
                       {"proof_repair_attempts": True}, {"proof_repair_attempts": 1.5},
                       {"statement": None, "proof": None}):
            with self.subTest(values=values), tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / "runs"
                with self.assertRaises(ValueError):
                    run_solve(self.config(root, **values))
                self.assertFalse(root.exists())

    def test_cli_passes_explicit_budget_and_default_stays_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            statement = Path(directory) / "statement.txt"
            statement.write_text("True")
            with patch("mtai.__main__.run_solve", return_value={"status": "unverified"}) as run:
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["solve", "--problem", "P", "--statement-file", str(statement),
                                           "--proof-repair-attempts", "2"]), 0)
                self.assertEqual(run.call_args.args[0].proof_repair_attempts, 2)
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["solve", "--problem", "P"]), 0)
                self.assertEqual(run.call_args.args[0].proof_repair_attempts, 0)

    def test_long_repair_feedback_is_token_compacted_without_changing_statement(self):
        class Tokenizer:
            def apply_chat_template(self, messages, **kwargs):
                self.last_messages = messages
                return list(range(sum(len(item["content"]) for item in messages) + 10))

        tokenizer = Tokenizer()
        statement = "\n  ∀ n : Nat, n + 1 > n\n"
        messages = repair_messages_for_budget(tokenizer, 4096, max_new_tokens=1024,
                    statement=statement, previous_proof="by intro n\n" + "omega\n" * 4000,
                    diagnostics="unknown tactic" * 4000)
        tokens = tokenizer.apply_chat_template(messages)
        self.assertLessEqual(len(tokens) + 1024, 4096)
        self.assertIn("Proposition (preserve exactly):\n" + statement, messages[-1]["content"])
        self.assertIn('"previous_proof_truncated": true', messages[-1]["content"])
        self.assertIn('"diagnostics_truncated": true', messages[-1]["content"])
        direct = qwen_messages("P", statement=statement, solution="SHOULD_NOT_REAPPEAR" * 10000,
                               previous_proof="by omega", diagnostics="Failed")
        self.assertNotIn("SHOULD_NOT_REAPPEAR", direct[-1]["content"])

    def test_overlong_immutable_statement_fails_instead_of_truncating_it(self):
        class Tokenizer:
            def apply_chat_template(self, messages, **kwargs):
                return list(range(sum(len(item["content"]) for item in messages)))

        with self.assertRaisesRegex(ProviderError, "theorem was not shortened"):
            repair_messages_for_budget(Tokenizer(), 4096, max_new_tokens=1024,
                                       statement="p" * 4000, previous_proof="by omega", diagnostics="bad")

    def test_repair_provider_uses_one_existing_loader_call_with_budget_callback(self):
        class Tokenizer:
            def apply_chat_template(self, messages, **kwargs):
                return [1] * sum(len(item["content"]) for item in messages)

        def generate(args, problem, *, message_builder):
            messages = message_builder(Tokenizer(), 4096)
            self.assertLessEqual(sum(len(item["content"]) for item in messages) + args.max_new_tokens, 4096)
            self.assertIn("Exact unchanged theorem", messages[-1]["content"])
            return "by omega"

        with patch("solve_local.generate", side_effect=generate) as loader:
            result = generate_qwen("P", adapter=Path("adapter"), offline=True,
                                   statement="Exact unchanged theorem", previous_proof="bad" * 10000,
                                   diagnostics="error" * 10000, solution="Omit this" * 10000)
        self.assertEqual(result, "by omega")
        loader.assert_called_once()


@unittest.skipUnless(os.environ.get("MTAI_RUN_LEAN_INTEGRATION") == "1",
                     "Set MTAI_RUN_LEAN_INTEGRATION=1 with pinned Lean installed")
class RealLeanRepairTests(unittest.TestCase):
    def test_actual_kernel_rejects_initial_proof_then_accepts_repair(self):
        with tempfile.TemporaryDirectory() as directory:
            generator = Mock(return_value="by intro n; omega")
            result = run_solve(SolveConfig(problem="Prove a natural is below its successor.",
                               statement="∀ n : Nat, n + 1 > n", solution="Use arithmetic.",
                               proof="by intro n; rfl", proof_repair_attempts=2,
                               output_root=Path(directory), offline=True, timeout_seconds=120), qwen_generator=generator)
            self.assertEqual([item["status"] for item in result["proof_attempts"]], ["rejected", "verified"])
            self.assertEqual(result["status"], "formal_statement_verified")
            self.assertFalse(result["original_problem_verified"])
            generator.assert_called_once()


if __name__ == "__main__":
    unittest.main()
