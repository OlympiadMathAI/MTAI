import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from mtai import lean_verifier as verifier


class LeanVerifierTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work_dir = Path(self.temp.name)
        self.version = subprocess.CompletedProcess([], 0, "Lean (version 4.36.0, x86_64, Release)\n", "")

    def check(self, proof="by rfl", statement="(2 : Nat) + 2 = 4", **kwargs):
        return verifier.verify_proof(statement, proof, work_dir=self.work_dir,
                                     lean_command=["lean-test"], **kwargs)

    def test_compiler_success_requires_exact_theorem_audit(self):
        outputs = [
            ("'MTAI.candidate' does not depend on any axioms\n", "verified"),
            ("'MTAI.candidate' depends on axioms: [propext, Classical.choice, Quot.sound]\n", "verified"),
            ("'other' does not depend on any axioms\n", "rejected"),
            ("", "rejected"),
            ("'MTAI.candidate' depends on axioms: [sorryAx]\n", "rejected"),
            ("'MTAI.candidate' depends on axioms: [evil]\n", "rejected"),
            ("'MTAI.candidate' depends on axioms: [Lean.ofReduceBool]\n", "rejected"),
            ("'MTAI.candidate' does not depend on any axioms\n" * 2, "rejected"),
        ]
        for output, expected in outputs:
            with self.subTest(output=output), patch.object(verifier.subprocess, "run", side_effect=[
                self.version, subprocess.CompletedProcess([], 0, output, "")
            ]):
                result = self.check()
                self.assertEqual(result["status"], expected)
                self.assertEqual(result["scope"], "supplied_formal_statement_only")

    def test_compiler_error_cannot_be_overridden_by_audit_text(self):
        with patch.object(verifier.subprocess, "run", side_effect=[
            self.version, subprocess.CompletedProcess([], 1,
                "'MTAI.candidate' does not depend on any axioms\n", "error: type mismatch")
        ]):
            result = self.check()
        self.assertEqual(result["status"], "rejected")
        self.assertIn("type mismatch", result["diagnostics"])

    def test_unsupported_proofs_are_rejected_before_execution(self):
        proofs = [
            "by sorry", "by admit", "by exact sorryAx _ false",
            "by native_decide", "by decide +native", "by bv_decide", "by run_tac pure ()", "by run_elab pure ()",
            "by exact Lean.ofReduceBool _ _", "by exact «sorryAx» _ false",
            "by rfl\naxiom injected : False", "by rfl\n#eval 1 + 1",
            "by rfl\nset_option maxHeartbeats 0", "by rfl\nend MTAI",
            "by exact (by_elab pure ())", "by exact IO.println \"hello\"",
            "by rfl)\n#print axioms MTAI.candidate\n(",
            "by rfl /-", "by rfl -/", "by sor\u200bry",
        ]
        with patch.object(verifier.subprocess, "run") as run:
            for proof in proofs:
                with self.subTest(proof=proof):
                    self.assertEqual(self.check(proof)["status"], "rejected")
            run.assert_not_called()

    def test_statement_cannot_inject_commands_or_unbalanced_delimiters(self):
        with patch.object(verifier.subprocess, "run") as run:
            for statement in ["True) := by trivial\naxiom bad : False\n(", "True)", "True\n#eval 42", "sorry"]:
                with self.subTest(statement=statement):
                    self.assertEqual(self.check(statement=statement)["status"], "rejected")
            run.assert_not_called()

    def test_statement_holes_cannot_be_filled_by_the_proof(self):
        with patch.object(verifier.subprocess, "run") as run:
            for statement in ["_", "False ∨ _", "?statement", "∀ n : _, n = n"]:
                with self.subTest(statement=statement):
                    result = self.check(proof="by exact True.intro", statement=statement)
                    self.assertEqual(result["status"], "rejected")
                    self.assertIn("explicit", result["diagnostics"])
            run.assert_not_called()
        source = verifier.render_source("∀ n : Nat, n = n", "by intro n; exact Eq.refl _")
        self.assertLess(source.index("def MTAI.statement : Prop"), source.index("theorem MTAI.candidate : MTAI.statement"))

    def test_comments_do_not_change_source_boundary(self):
        source = verifier.render_source("∀ n : Nat, n + 0 = n -- proof follows", "by\n  /- outer /- nested -/ -/\n  intro n\n  rfl -- done")
        self.assertIn("import Std", source)
        self.assertNotIn("--", source)
        self.assertEqual(source.count("#print axioms MTAI.candidate"), 1)
        self.assertEqual(source.count("theorem MTAI.candidate"), 1)

    def test_empty_oversize_and_invalid_timeout_are_rejected(self):
        cases = [dict(statement=""), dict(proof="-- empty"), dict(statement="x" * 32769),
                 dict(timeout_seconds=0), dict(timeout_seconds=-1), dict(timeout_seconds=float("nan")),
                 dict(timeout_seconds=float("inf"))]
        with patch.object(verifier.subprocess, "run") as run:
            for case in cases:
                with self.subTest(case=str(case)[:80]):
                    self.assertEqual(self.check(**case)["status"], "rejected")
            run.assert_not_called()

    def test_wrong_lean_version_is_not_accepted(self):
        with patch.object(verifier.subprocess, "run", return_value=subprocess.CompletedProcess(
            [], 0, "Lean (version 4.35.0, Release)\n", ""
        )) as run:
            result = self.check()
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(run.call_count, 1)

    def test_missing_compiler_is_unavailable(self):
        with patch.object(verifier.subprocess, "run", side_effect=FileNotFoundError):
            self.assertEqual(self.check()["status"], "unavailable")

    def test_timeout_is_distinct_from_a_rejected_proof(self):
        with patch.object(verifier.subprocess, "run", side_effect=[
            self.version, subprocess.TimeoutExpired(["lean-test"], 0.2)
        ]):
            self.assertEqual(self.check(timeout_seconds=0.2)["status"], "timeout")

    def test_call_uses_fixed_source_no_shell_and_clean_import_paths(self):
        with patch.dict(os.environ, {"LEAN_PATH": "untrusted", "LEAN_SYSROOT": "untrusted"}), \
             patch.object(verifier.subprocess, "run", side_effect=[self.version,
                subprocess.CompletedProcess([], 0, "'MTAI.candidate' does not depend on any axioms\n", "")]) as run:
            result = self.check()
        self.assertEqual(result["status"], "verified")
        args, kwargs = run.call_args
        self.assertIn("--memory=1024", args[0])
        self.assertIn("--threads=1", args[0])
        self.assertFalse(kwargs["shell"])
        self.assertNotIn("LEAN_PATH", kwargs["env"])
        self.assertNotIn("LEAN_SYSROOT", kwargs["env"])
        self.assertEqual(Path(result["source_path"]).name, "Candidate.lean")
        self.assertTrue(Path(result["source_path"]).is_file())

    def test_repeated_attempts_preserve_previous_source(self):
        success = subprocess.CompletedProcess([], 0, "'MTAI.candidate' does not depend on any axioms\n", "")
        with patch.object(verifier.subprocess, "run", side_effect=[self.version, success] * 2):
            first, second = self.check(), self.check()
        self.assertNotEqual(first["source_path"], second["source_path"])
        self.assertTrue(Path(first["source_path"]).is_file())


@unittest.skipUnless(os.environ.get("MTAI_RUN_LEAN_INTEGRATION") == "1", "Set MTAI_RUN_LEAN_INTEGRATION=1 with pinned Lean installed")
class RealLeanIntegrationTests(unittest.TestCase):
    def test_valid_and_invalid_proofs_with_real_kernel(self):
        directory = verifier.REPOSITORY / "outputs" / "lean-integration"
        examples = verifier.REPOSITORY / "lean" / "examples"
        for name, expected in [("add_zero", "verified"), ("add_comm", "verified"), ("false_equality", "rejected")]:
            with self.subTest(example=name):
                result = verifier.verify_proof(
                    (examples / f"{name}.statement").read_text(encoding="utf-8"),
                    (examples / f"{name}.proof").read_text(encoding="utf-8"),
                    work_dir=directory, timeout_seconds=90,
                )
                self.assertEqual(result["status"], expected, result["diagnostics"])

    def test_admission_and_command_escape_never_become_verified(self):
        for proof in ["by sorry", "by native_decide", "by rfl\naxiom escaped : False"]:
            with self.subTest(proof=proof):
                result = verifier.verify_proof("False", proof)
                self.assertEqual(result["status"], "rejected")

    def test_implicit_statement_type_cannot_be_chosen_by_proof(self):
        result = verifier.verify_proof(
            "∀ n, n = n", "by exact fun (n : Nat) => Eq.refl n",
            work_dir=verifier.REPOSITORY / "outputs" / "lean-integration",
            timeout_seconds=90,
        )
        self.assertEqual(result["status"], "rejected", result["diagnostics"])


if __name__ == "__main__":
    unittest.main()
