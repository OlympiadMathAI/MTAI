from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts import solve_factor_identity as cli
from scripts.run_factor_proof import check, identity_study


ROW = dict(id="example", p=25, q=5, r=10, s=199, alternate=False)


class IdentityInferenceTests(TestCase):
    def test_studies_are_isolated(self):
        study = identity_study()
        self.assertEqual((study.schedule, study.steps, study.limit), ("identity", 64, 24))
        self.assertEqual(study.counts, dict(train=256, valid=32, test=64, probe=32))
        check([ROW], 1, study)
        with self.assertRaises(ValueError):
            check([ROW], 1)
        with self.assertRaises(ValueError):
            check([dict(ROW, answer="injected")], 1, study)

    def test_constant_repair_never_changes_model_credit(self):
        raw = "F 5 2 5 1 199"
        direct = cli.check_identity(ROW, raw, True)
        assisted = cli.check_identity(ROW, raw, True, calculator=True)
        self.assertEqual(direct["model"], assisted["model"])
        self.assertFalse(assisted["model"]["valid"])
        self.assertIsNone(direct["identity"])
        self.assertEqual(assisted["identity"], "(5x - 2)(5y - 1) = 201")
        self.assertEqual(assisted["source"], "calculator_correction")
        self.assertEqual(assisted["calculator"]["expression"], "199+2*1")

    def test_no_assistance_for_invalid_coefficients_or_bad_format(self):
        with patch.object(cli, "handle_request") as calculator:
            for raw, eos in [("F 5 2 5 1 201", False), ("F 5 1 5 2 201", True), ("201", True)]:
                self.assertIsNone(cli.check_identity(ROW, raw, eos, calculator=True)["identity"])
            calculator.assert_not_called()

    def test_bad_calculator_result_rejected(self):
        with patch.object(cli, "handle_request", return_value=dict(status="computed", value="199")):
            with self.assertRaises(ValueError):
                cli.check_identity(ROW, "F 5 2 5 1 199", True, calculator=True)

    def test_local_inference_keeps_a_verified_answer(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp) / "run"
            with patch.object(cli, "verify", return_value=dict(
                    step=64, adapter_sha256=cli.WEIGHT_SHA, config_sha256=cli.CONFIG_SHA)), \
                    patch.object(cli, "load_checkpoint", return_value=(None, None)), \
                    patch.object(cli, "batch", return_value=[dict(raw="F 5 2 5 1 201", eos=True)]):
                result = cli.solve(ROW, Path(tmp), output, calculator=True)
                self.assertEqual(result["source"], "model")
                self.assertTrue(result["model"]["valid"])
                self.assertTrue((output / "result.json").is_file())
                with self.assertRaises(ValueError):
                    cli.solve(ROW, Path(tmp), output)

    def test_normalization_records_both_prompts_and_preserves_the_model_error(self):
        row = dict(ROW, alternate=True)
        receipt = dict(step=24, adapter_sha256=cli.RL_WEIGHTS, config_sha256=cli.RL_CONFIG)
        with TemporaryDirectory() as tmp, patch.object(cli, "verify", return_value=receipt), \
                patch.object(cli, "load_checkpoint", return_value=(None, None)), \
                patch.object(cli, "batch", return_value=[dict(raw="F 5 2 5 1 199", eos=True)]) as batch:
            result = cli.solve(row, Path(tmp), Path(tmp) / "out", calculator=True, normalize_input=True)
            self.assertEqual(result["original_prompt"], cli.messages(row)[-1]["content"])
            self.assertEqual(result["prompt"], cli.messages(ROW)[-1]["content"])
            self.assertTrue(result["rewritten"])
            self.assertEqual(batch.call_args.args[4], [cli.messages(ROW)])
            self.assertFalse(result["model"]["valid"])
            self.assertEqual(result["source"], "calculator_correction")

    def test_adapter_and_configuration_must_both_match_the_step(self):
        with TemporaryDirectory() as tmp:
            for step, weights, config in ((14, cli.SHA, cli.CONFIG),
                                          (64, cli.WEIGHT_SHA, cli.CONFIG_SHA),
                                          (24, cli.RL_WEIGHTS, cli.RL_CONFIG),
                                          (24, cli.PAIRED_RL_WEIGHTS, cli.PAIRED_RL_CONFIG),
                                          (32, cli.FORMAT_WEIGHTS, cli.FORMAT_CONFIG)):
                for w, c in (("unrelated", config), (weights, "unrelated")):
                    receipt = dict(step=step, adapter_sha256=w, config_sha256=c)
                    with self.subTest(step=step, weights=w), \
                            patch.object(cli, "verify", return_value=receipt), \
                            patch.object(cli, "load_checkpoint") as load:
                        with self.assertRaisesRegex(ValueError, f"step {step}"):
                            cli.solve(ROW, Path(tmp), Path(tmp) / "test")
                        load.assert_not_called()

    def test_both_reinforcement_models_can_load_at_step_24(self):
        self.assertNotEqual(cli.RL_WEIGHTS, cli.PAIRED_RL_WEIGHTS)
        for weights, cfg in ((cli.RL_WEIGHTS, cli.RL_CONFIG), (cli.PAIRED_RL_WEIGHTS, cli.PAIRED_RL_CONFIG)):
            receipt = dict(step=24, adapter_sha256=weights, config_sha256=cfg)
            with TemporaryDirectory() as tmp, patch.object(cli, "verify", return_value=receipt), \
                    patch.object(cli, "load_checkpoint", return_value=(None, None)), \
                    patch.object(cli, "batch", return_value=[dict(raw="F 5 2 5 1 201", eos=True)]):
                result = cli.solve(ROW, Path(tmp), Path(tmp) / "out")
                self.assertEqual(result["adapter"], receipt)


class MirrorRetryTests(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.row = dict(id="test", p=35, q=15, r=14, s=199, alternate=True)
        receipt = dict(step=24, adapter_sha256=cli.PAIRED_RL_WEIGHTS, config_sha256=cli.PAIRED_RL_CONFIG)
        self.enterContext(patch.object(cli, "verify", return_value=receipt))
        self.enterContext(patch.object(cli, "load_checkpoint", return_value=(None, None)))
        self.batch = self.enterContext(patch.object(cli, "batch"))

    def test_bound_filter_uses_original_coordinates_after_a_corrected_retry(self):
        self.batch.side_effect = [[dict(raw="F 5 1 7 3 309", eos=True)],
                                  [dict(raw="F 7 3 5 2 306", eos=True)]]
        output = self.root / "out"
        row = dict(self.row, s=306)
        answer = cli.solve(row, self.root, output, mirror_retry=True, calculator=True,
                           solution_bounds=(1, 2))
        proof = answer["exact_completion"]
        self.assertIsNone(answer["identity"])
        self.assertFalse(answer["model"]["valid"])
        self.assertEqual(proof["identity_attempt"], "mirror")
        self.assertEqual(proof["identity_source"], "calculator_correction")
        self.assertEqual(proof["certificate"], "F 5 2 7 3 312")
        self.assertEqual(proof["solutions"], [[2, 6]])
        self.assertEqual((output / "proof.md").read_text(encoding="utf-8"), proof["proof"])
        self.assertEqual(json.loads((output / "result.json").read_bytes()), answer)

    def test_exact_completion_is_opt_in_and_requires_a_verified_answer(self):
        self.batch.return_value = [dict(raw="F 5 2 7 3 312", eos=True)]
        row = dict(self.row, s=306)
        primary = cli.solve(row, self.root, self.root / "a", solution_bounds=(1, 1))
        self.assertEqual(primary["exact_completion"]["solutions"], [[2, 6], [16, 1]])
        self.assertEqual(primary["exact_completion"]["identity_attempt"], "primary")
        self.assertEqual(primary["exact_completion"]["identity_source"], "model")
        self.assertNotIn("exact_completion", cli.solve(row, self.root, self.root / "b"))
        self.assertFalse((self.root / "b" / "proof.md").exists())
        self.batch.return_value = [dict(raw="F 5 2 7 3 312", eos=False)]
        failed = cli.solve(row, self.root, self.root / "c", solution_bounds=(1, 1))
        self.assertIsNone(failed["exact_completion"])
        self.assertFalse((self.root / "c" / "proof.md").exists())

    def test_reject_bad_bounds_before_inference(self):
        for bounds in ((), (1,), (1, 2, 3), (True, 2), (-1, 3), (1, 1000)):
            with self.subTest(bounds=bounds), self.assertRaises(ValueError):
                cli.solve(self.row, self.root, self.root / "out", solution_bounds=bounds)
        self.batch.assert_not_called()

    def test_lean_checks_original_equation_and_preserves_all_grades(self):
        self.batch.side_effect = [[dict(raw="invalid", eos=True)], [dict(raw="F 7 3 5 2 306", eos=True)]]
        output = self.root / "lean-demo"
        with patch("mtai.lean_verifier.verify_proof", return_value={"status": "verified"}) as check, \
                redirect_stdout(StringIO()):
            code = cli.main(["--equation", "35", "15", "14", "306", "--alternate", "--normalize",
                             "--mirror-retry", "--calculator", "--positive-solutions", "1", "2", "--lean",
                             "--adapter", str(self.root), "--output", str(output)])
        self.assertEqual(code, 0)
        self.assertEqual(check.call_args.args[0], "∀ x y : Nat, (1 ≤ x ∧ 2 ≤ y ∧ 35*x*y = 306 + 15*x + 14*y) ↔ "
                                                 "(x,y) ∈ ([(2,6)] : List (Nat × Nat))")
        record = json.loads((output / "result.json").read_bytes())
        self.assertEqual(record["lean"]["status"], "verified")
        self.assertFalse(record["model"]["valid"])
        self.assertFalse(record["mirror_retry"]["model"]["valid"])
        self.assertEqual(record["exact_completion"]["identity_source"], "calculator_correction")

    def test_missing_or_rejected_formal_check_fails_closed(self):
        base = ["--equation", "35", "15", "14", "306", "--lean", "--adapter", str(self.root)]
        with patch("mtai.lean_verifier.verify_proof", return_value={"status": "rejected"}) as check, \
                redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(cli.main(base + ["--output", str(self.root / "no-bounds")]), 1)
            self.batch.assert_not_called()
            for status, raw in (("skipped", "invalid"), ("rejected", "F 5 2 7 3 312")):
                output = self.root / status
                self.batch.return_value = [dict(raw=raw, eos=True)]
                self.assertEqual(cli.main(base + ["--output", str(output), "--positive-solutions", "1", "1"]), 1)
                result = json.loads((output / "result.json").read_bytes())
                self.assertEqual(result["lean"]["status"], status)
            check.assert_called_once()

    def test_retry_maps_both_factors_back_and_preserves_failed_first_answer(self):
        first = "F 5 1 7 3 205"
        second = "F 7 3 5 2 205"
        self.batch.side_effect = [[dict(raw=raw, eos=True)] for raw in (first, second)]
        result = cli.solve(self.row, self.root, self.root / "out", mirror_retry=True)
        self.assertEqual(result["raw"], first)
        self.assertEqual(result["model"]["reason"], "coefficients")
        self.assertIsNone(result["source"])
        self.assertIsNone(result["identity"])
        retry = result["mirror_retry"]
        self.assertEqual(retry["status"], "verified")
        self.assertEqual(retry["raw"], second)
        self.assertEqual(retry["source"], "model")
        self.assertEqual(retry["identity"], "(7x - 3)(5y - 2) = 205")
        self.assertEqual(retry["mapped_identity"], "(5x - 2)(7y - 3) = 205")
        self.assertEqual(self.batch.call_args.args[0].name, "mirror-completion.json")
        self.assertEqual(self.batch.call_args.args[4], [cli.messages(dict(self.row, q=14, r=15))])

    def test_cli_retries_normalized_form_and_separates_calculator_credit(self):
        self.batch.side_effect = [[dict(raw="invalid", eos=True)], [dict(raw="F 7 3 5 2 199", eos=True)]]
        output = self.root / "out"
        with redirect_stdout(StringIO()) as log:
            code = cli.main(["--equation", "35", "15", "14", "199", "--alternate", "--normalize",
                             "--mirror-retry", "--calculator", "--adapter", str(self.root),
                             "--output", str(output)])
        self.assertEqual(code, 0)
        self.assertIn("The calculator corrected the retry constant", log.getvalue())
        self.assertIn("(5x - 2)(7y - 3) = 205", log.getvalue())
        result = json.loads((output / "result.json").read_bytes())
        self.assertIsNone(result["calculator"])
        retry = result["mirror_retry"]
        self.assertEqual(retry["prompt"], "Factor 35*x*y - 14*x - 15*y = 199.")
        self.assertEqual(retry["model"]["reason"], "product")
        self.assertEqual(retry["calculator"]["expression"], "199+3*2")
        self.assertEqual(retry["source"], "calculator_correction")
        self.assertEqual(retry["mapped_identity"], "(5x - 2)(7y - 3) = 205")

    def test_no_duplicate_generation_without_a_reason_to_retry(self):
        for i, (row, first, enable, status) in enumerate([
                (ROW, "invalid", False, None),
                (ROW, "F 5 2 5 1 201", True, "primary_verified"),
                (ROW, "F 5 2 5 1 199", True, "primary_verified"),
                (dict(ROW, r=5), "invalid", True, "symmetric")]):
            with self.subTest(i=i):
                self.batch.side_effect = [[dict(raw=first, eos=True)]]
                result = cli.solve(row, self.root, self.root / str(i), calculator=True, mirror_retry=enable)
                if enable:
                    self.assertEqual(result["mirror_retry"], {"status": status})
                else:
                    self.assertNotIn("mirror_retry", result)

    def test_invalid_retry_is_never_credited_or_repeated(self):
        for i, (raw, eos, calculator) in enumerate([
                ("F 7 3 5 2 205", False, True), ("bad", True, True),
                ("F 5 2 7 3 205", True, True), ("F 7 3 5 2 199", True, False)]):
            with self.subTest(i=i):
                self.batch.side_effect = [[dict(raw="invalid", eos=True)], [dict(raw=raw, eos=eos)]]
                result = cli.solve(self.row, self.root, self.root / str(i), calculator=calculator,
                                   mirror_retry=True)
                retry = result["mirror_retry"]
                self.assertEqual(retry["status"], "failed")
                self.assertIsNone(retry["source"])
                self.assertIsNone(retry["calculator"])
                self.assertIsNone(retry["mapped_identity"])
