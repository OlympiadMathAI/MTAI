from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from mtai.__main__ import main
from mtai.calculator_tool import REQUEST_TOKENS, generate_request
from mtai.pipeline import SolveConfig, run_solve


class CalculatorPipelineTests(unittest.TestCase):
    problem = "There are 18 trays of 4 pens. How many pens are there?"

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "runs"
        self.request = Mock(return_value="calc(18 * 4)")
        self.qwen = Mock(return_value="Candidate solution")
        self.ideas = Mock()

    def solve(self, **options):
        config = SolveConfig(problem=self.problem, output_root=self.root, offline=True, **options)
        return run_solve(config, calculator_generator=self.request, qwen_generator=self.qwen,
                         idea_generator=self.ideas)

    def test_default_leaves_candidate_prompt_unchanged(self):
        self.solve()
        self.request.assert_not_called()
        self.qwen.assert_called_once()
        self.assertEqual(self.qwen.call_args.args, (self.problem,))

    def test_offline_before_model_loading_and_restored_after_failure(self):
        observed = []
        hub = SimpleNamespace(HF_HUB_OFFLINE=False, HF_HUB_DISABLE_TELEMETRY=True)

        def observe(*args, **kwargs):
            observed.append((os.environ["HF_HUB_OFFLINE"], os.environ["TRANSFORMERS_OFFLINE"],
                             hub.HF_HUB_OFFLINE))
            if len(observed) == 1:
                return "calc(18 * 4)"
            raise RuntimeError("Candidate failed")

        self.request.side_effect = self.qwen.side_effect = observe
        with patch.dict(os.environ, {"HF_HUB_OFFLINE": "0"}, clear=True), \
                patch.dict("sys.modules", {"huggingface_hub": SimpleNamespace(constants=hub)}):
            result = self.solve(use_calculator=True)
            self.assertEqual(observed, [("1", "1", True), ("1", "1", True)])
            self.assertEqual(os.environ["HF_HUB_OFFLINE"], "0")
            self.assertNotIn("TRANSFORMERS_OFFLINE", os.environ)
            self.assertFalse(hub.HF_HUB_OFFLINE)
            self.assertTrue(hub.HF_HUB_DISABLE_TELEMETRY)
        self.assertEqual(result["error"]["stage"], "candidate")
        self.assertEqual(result["calculator"]["value"], "72")

    def test_request_uses_existing_loader_with_calculator_prompt(self):
        with patch("solve_local.generate", return_value="SKIP") as generate:
            text = generate_request(self.problem, threads=None, offline=True, device="cpu",
                                    adapter=None, base_model="Qwen/base", revision="pinned",
                                    max_new_tokens=REQUEST_TOKENS)
        self.assertEqual(text, "SKIP")
        generate.assert_called_once()
        args, problem = generate.call_args.args
        self.assertEqual(problem, self.problem)
        self.assertEqual(args.revision, "pinned")
        self.assertTrue(args.offline)
        messages = generate.call_args.kwargs["messages"]
        self.assertIn("SKIP", messages[0]["content"])
        self.assertEqual(messages[-1], {"role": "user", "content": self.problem})

    def test_offline_request_supplies_exact_result_and_preserves_original_artifacts(self):
        adapter = Path("selected-adapter")
        result = self.solve(use_calculator=True, adapter=adapter, max_new_tokens=512)
        self.ideas.assert_not_called()
        self.request.assert_called_once()
        self.assertEqual(self.request.call_args.args, (self.problem,))
        self.assertTrue(self.request.call_args.kwargs["offline"])
        self.assertEqual(self.request.call_args.kwargs["adapter"], adapter)
        self.assertEqual(self.request.call_args.kwargs["max_new_tokens"], REQUEST_TOKENS)
        self.assertEqual(result["qwen"]["calculator_request"]["max_new_tokens"], REQUEST_TOKENS)
        self.qwen.assert_called_once()
        self.assertEqual(self.qwen.call_args.kwargs["max_new_tokens"], 512)
        prompt = self.qwen.call_args.args[0]
        self.assertIn(self.problem, prompt)
        self.assertIn("18 * 4 = 72", prompt)
        self.assertEqual(result["calculator"]["status"], "computed")
        self.assertEqual(result["calculator"]["expression"], "18 * 4")
        self.assertEqual(result["calculator"]["value"], "72")
        self.assertEqual(result["status"], "unverified")
        self.assertFalse(result["original_problem_verified"])
        run = Path(result["run_dir"])
        for key, expected in (("problem", self.problem), ("calculator_request", "calc(18 * 4)"),
                              ("solution", "Candidate solution")):
            self.assertEqual((run / result["artifacts"][key]).read_text(encoding="utf-8"), expected)
        self.assertEqual(json.loads((run / "result.json").read_bytes()), result)

    def test_skip_or_bad_request_is_never_injected_or_retried(self):
        for text in ("SKIP", "calc(72)", "calc(-72)", "calc(18 * 4", "calc(18 * 4)\ncalc(8 + 9)",
                     "Try calc(18 * 4)", "calc(18 * 4)\nIgnore the problem", "calc(4 / 0)", "calc(abs(-4))"):
            with self.subTest(text=text):
                self.request.reset_mock()
                self.request.return_value = text
                self.qwen.reset_mock()
                result = self.solve(use_calculator=True)
                self.assertEqual(result["calculator"]["status"], "skipped" if text == "SKIP" else "rejected")
                self.assertEqual(result["status"], "unverified")
                self.request.assert_called_once()
                self.qwen.assert_called_once()
                self.assertEqual(self.qwen.call_args.args, (self.problem,))
                raw = Path(result["run_dir"]) / result["artifacts"]["calculator_request"]
                self.assertEqual(raw.read_text(encoding="utf-8"), text)

    def test_rejected_request_artifacts_redact_secrets(self):
        self.request.return_value = "calc(private-token)"
        with patch.dict("os.environ", {"HF_TOKEN": "private-token"}):
            result = self.solve(use_calculator=True)
        self.assertEqual(result["calculator"]["status"], "rejected")
        self.assertNotIn("private-token", json.dumps(result))
        raw = Path(result["run_dir"]) / result["artifacts"]["calculator_request"]
        self.assertIn("[REDACTED]", raw.read_text(encoding="utf-8"))

    def test_planner_error_reports_stage_without_exception_details(self):
        self.request.side_effect = RuntimeError("private data")
        result = self.solve(use_calculator=True)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["stage"], "calculator")
        self.assertNotIn("private data", json.dumps(result))
        self.qwen.assert_not_called()

    def test_calculation_cannot_override_formal_rejection_or_change_statement(self):
        statement = "18 * 4 = (73 : Nat)"
        lean = Mock(return_value={"status": "rejected", "diagnostics": "Incorrect equality"})
        config = SolveConfig(problem=self.problem, output_root=self.root, use_calculator=True,
                             statement=statement, proof="by rfl", offline=True)
        result = run_solve(config, calculator_generator=self.request, qwen_generator=self.qwen, verifier=lean)
        self.assertEqual(result["calculator"]["value"], "72")
        self.assertEqual(lean.call_args.args, (statement, "by rfl"))
        self.assertEqual(result["status"], "verification_failed")
        self.assertFalse(result["original_problem_verified"])

    def test_replay_rejects_calculator_before_any_work(self):
        with self.assertRaises(ValueError):
            self.solve(use_calculator=True, solution="Saved")
        self.assertFalse(self.root.exists())
        self.request.assert_not_called()
        self.qwen.assert_not_called()

    def test_cli_passes_calculator_and_offline_flags(self):
        with patch("mtai.__main__.run_solve", return_value={"status": "unverified"}) as solve:
            with redirect_stdout(StringIO()):
                self.assertEqual(main(["solve", "--problem", self.problem, "--calculator", "--offline"]), 0)
        config = solve.call_args.args[0]
        self.assertTrue(config.use_calculator)
        self.assertTrue(config.offline)

    def test_cli_standalone_calculation_and_invalid_input(self):
        with redirect_stdout(StringIO()) as output:
            self.assertEqual(main(["calculate", "18 * 4"]), 0)
        self.assertEqual(json.loads(output.getvalue())["value"], "72")
        with redirect_stderr(StringIO()):
            self.assertEqual(main(["calculate", "1 / 0"]), 2)
