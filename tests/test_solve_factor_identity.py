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
            with patch.object(cli, "verify", return_value={"step": 64}), \
                    patch.object(cli, "load_checkpoint", return_value=(None, None)), \
                    patch.object(cli, "batch", return_value=[dict(raw="F 5 2 5 1 201", eos=True)]):
                result = cli.solve(ROW, Path(tmp), output, calculator=True)
                self.assertEqual(result["source"], "model")
                self.assertTrue(result["model"]["valid"])
                self.assertTrue((output / "result.json").is_file())
                with self.assertRaises(ValueError):
                    cli.solve(ROW, Path(tmp), output)
