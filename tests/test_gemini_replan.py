import io
import json
import os
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from mtai.__main__ import main
from mtai.pipeline import SolveConfig, run_solve


class GeminiReplanTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "runs"
        self.options = dict(problem="Show a natural number is below its successor.",
                            statement="∀ n : Nat, n + 1 > n", output_root=self.root,
                            use_gemini=True, gemini_model="test-model", gemini_max_tokens=120,
                            gemini_replans=1, proof_repair_attempts=1)
        self.ideas = Mock(side_effect=["Try reflexivity", "Try arithmetic"])
        self.qwen = Mock(side_effect=["draft one", "by intro n; rfl", "by intro n; exact n",
                                      "draft two", "by intro n; omega"])
        self.lean = Mock(return_value={"status": "rejected", "diagnostics": "type mismatch"})

    def solve(self, **changes):
        return run_solve(SolveConfig(**{**self.options, **changes}),
                         idea_generator=self.ideas, qwen_generator=self.qwen, verifier=self.lean)

    def test_local_repair_then_new_plan_keeps_the_goal_and_private_evidence(self):
        diagnostic = "type mismatch in private.lean at private_goal with test-secret"
        self.lean.side_effect = [{"status": "rejected", "diagnostics": diagnostic},
                                 {"status": "rejected", "diagnostics": diagnostic},
                                 {"status": "verified"}]
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test-secret"}):
            result = self.solve(gemini_replans=3)
        self.assertEqual(result["status"], "formal_statement_verified")
        self.assertFalse(result["original_problem_verified"])
        self.assertEqual(result["gemini"]["replans_used"], 1)
        self.assertEqual(result["proof_repair"]["stop_reason"], "verified")
        self.assertEqual(self.ideas.call_count, 2)
        initial, followup = self.ideas.call_args_list
        self.assertEqual(initial.args, (self.options["problem"],))
        self.assertEqual(followup.kwargs, {"model": "test-model", "max_tokens": 120})
        self.assertIn(self.options["problem"], followup.args[0])
        self.assertIn("Try reflexivity", followup.args[0])
        self.assertIn("wrong type", followup.args[0])
        for private in ("private.lean", "private_goal", "test-secret", self.options["statement"],
                        "draft one", "by intro n"):
            self.assertNotIn(private, followup.args[0])
        first, proof, repair, fresh, final = [c.kwargs for c in self.qwen.call_args_list]
        self.assertEqual(first["ideas"], "Try reflexivity")
        self.assertEqual(proof["solution"], "draft one")
        self.assertEqual(repair["previous_proof"], "by intro n; rfl")
        self.assertIn("private_goal", repair["diagnostics"])
        self.assertNotIn("test-secret", repair["diagnostics"])
        self.assertEqual(fresh["ideas"], "Try arithmetic")
        self.assertEqual(final["solution"], "draft two")
        self.assertNotIn("previous_proof", final)
        self.assertEqual([c.args[0] for c in self.lean.call_args_list], [self.options["statement"]] * 3)
        attempts = result["proof_attempts"]
        self.assertEqual([(a["plan_index"], a["repair_index"]) for a in attempts],
                         [(0, 0), (0, 1), (1, 0)])
        self.assertEqual(len({a["attempt_id"] for a in attempts}), 3)
        run = Path(result["run_dir"])
        self.assertEqual(json.loads((run / "result.json").read_text(encoding="utf-8")), result)
        self.assertNotIn("test-secret", json.dumps(result))
        self.assertEqual((run / result["artifacts"]["solution"]).read_text(encoding="utf-8"), "draft two")
        for attempt in attempts:
            saved = run / attempt["artifacts"]["directory"] / "result.json"
            self.assertEqual(json.loads(saved.read_text(encoding="utf-8")), attempt)

    def test_early_success_and_infrastructure_failures_end_the_loop(self):
        for status in ("verified", "timeout", "unavailable", "error"):
            with self.subTest(status=status):
                self.ideas = Mock(return_value="idea")
                self.qwen = Mock(side_effect=["draft", "by intro n; omega"])
                self.lean = Mock(return_value={"status": status})
                result = self.solve()
                self.ideas.assert_called_once()
                self.assertEqual(self.qwen.call_count, 2)
                self.assertEqual(result["status"] == "formal_statement_verified", status == "verified")
                self.assertEqual(result["proof_repair"]["stop_reason"], status)

    def test_duplicate_skips_compilation_even_across_plans(self):
        self.qwen.side_effect = ["draft", "by rfl", "```lean\nby rfl\n```", "new draft", "by rfl"]
        result = self.solve(proof_repair_attempts=3)
        self.lean.assert_called_once()
        self.assertEqual(self.ideas.call_count, 2)
        self.assertEqual([a["status"] for a in result["proof_attempts"]],
                         ["rejected", "repeated_proposal", "repeated_proposal"])
        self.assertEqual(result["status"], "verification_failed")

    def test_each_plan_has_a_bounded_local_budget(self):
        self.ideas.side_effect = [f"idea {i}" for i in range(4)]
        self.qwen.side_effect = lambda problem, **kw: f"by exact proof{self.qwen.call_count}"
        result = self.solve(gemini_replans=3, proof_repair_attempts=3)
        self.assertEqual(self.ideas.call_count, 4)
        self.assertEqual(self.lean.call_count, 16)
        self.assertEqual(self.qwen.call_count, 20)
        self.assertEqual(result["status"], "verification_failed")
        self.assertEqual(result["proof_repair"]["stop_reason"], "budget_exhausted")

    def test_invalid_proof_can_trigger_replanning_without_local_repair(self):
        self.qwen.side_effect = ["draft", "", "fresh", "by intro n; omega"]
        self.lean.return_value = {"status": "verified"}
        result = self.solve(proof_repair_attempts=0)
        self.lean.assert_called_once()
        self.assertEqual([a["status"] for a in result["proof_attempts"]], ["invalid_output", "verified"])

    def test_repeated_idea_stops_before_regenerating_the_same_draft(self):
        self.ideas.side_effect = ["One idea", "One idea"]
        result = self.solve(proof_repair_attempts=0)
        self.assertEqual(result["proof_repair"]["stop_reason"], "repeated_idea")
        self.assertEqual(result["status"], "verification_failed")
        self.assertEqual(self.qwen.call_count, 2)

    def test_replan_error_keeps_evidence_and_hides_provider_exception(self):
        self.ideas.side_effect = ["idea", RuntimeError("private endpoint")]
        result = self.solve(proof_repair_attempts=0)
        self.assertEqual(result["status"], "error")
        self.assertNotIn("private endpoint", json.dumps(result))
        self.assertEqual(result["proof_attempts"][0]["status"], "rejected")
        self.assertEqual(self.qwen.call_count, 2)
        self.lean.assert_called_once()

    def test_invalid_configuration_fails_before_side_effects(self):
        for changes in ({"gemini_replans": -1}, {"gemini_replans": 4}, {"gemini_replans": True},
                        {"gemini_replans": 1.5}, {"statement": None}, {"use_gemini": False},
                        {"offline": True}, {"statement": "∀ n : Nat, _"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.solve(**changes)
        self.assertFalse(self.root.exists())
        self.ideas.assert_not_called()
        self.qwen.assert_not_called()

    def test_replan_keeps_supplied_proof_and_calculator_context_local(self):
        self.ideas.side_effect = ["x" * 3000 + "omitted", "Fresh plan"]
        self.lean.side_effect = [{"status": "rejected", "diagnostics": "unsolved goals\nprivate"},
                                 {"status": "verified"}]
        self.qwen.side_effect = ["initial draft", "second draft", "by intro n; omega"]
        calculator = Mock(return_value="calc(437+586)")
        config = SolveConfig(**{**self.options, "use_calculator": True, "proof_repair_attempts": 0,
                                "proof": "by intro n; rfl"})
        result = run_solve(config, idea_generator=self.ideas, qwen_generator=self.qwen,
                           verifier=self.lean, calculator_generator=calculator)
        self.assertEqual(result["status"], "formal_statement_verified")
        self.assertEqual([a["source"] for a in result["proof_attempts"]], ["supplied", "qwen"])
        calculator.assert_called_once()
        for call in self.qwen.call_args_list[:2]:
            self.assertIn("1023", call.args[0])
        request = self.ideas.call_args_list[1].args[0]
        for item in ("omitted", "437+586", "1023", "by intro", "private", "initial draft"):
            self.assertNotIn(item, request)
        self.assertIn("goals open", request)
        folder = Path(result["run_dir"])
        self.assertEqual([p["attempt_ids"] for p in result["plans"]], [["attempt-001"], ["attempt-002"]])
        for plan, draft in zip(result["plans"], ["initial draft", "second draft"]):
            saved = folder / plan["artifacts"]["solution.txt"]
            self.assertEqual(saved.read_text(encoding="utf-8"), draft)

    def test_cli_replanning_requires_an_explicit_budget(self):
        statement = self.root.parent / "statement.txt"
        statement.write_text("True", encoding="utf-8")
        with patch("mtai.__main__.run_solve", return_value={"status": "unverified"}) as run, \
                redirect_stdout(io.StringIO()):
            args = ["solve", "--problem", "P", "--gemini", "--statement-file", str(statement)]
            main(args)
            self.assertEqual(run.call_args.args[0].gemini_replans, 0)
            main(args + ["--gemini-replans", "2"])
            self.assertEqual(run.call_args.args[0].gemini_replans, 2)

    @unittest.skipUnless(os.environ.get("MTAI_RUN_LEAN_INTEGRATION") == "1",
                         "Set MTAI_RUN_LEAN_INTEGRATION=1 with pinned Lean installed")
    def test_real_lean_accepts_only_the_last_scripted_proof(self):
        self.lean = None
        result = self.solve(timeout_seconds=120)
        self.assertEqual([a["status"] for a in result["proof_attempts"]], ["rejected", "rejected", "verified"])
        self.assertEqual(result["status"], "formal_statement_verified")
        self.assertFalse(result["original_problem_verified"])
        self.assertEqual(self.ideas.call_count, 2)
        self.assertEqual(self.qwen.call_count, 5)
