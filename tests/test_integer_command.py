import json
from pathlib import Path
import unittest
from unittest.mock import patch

from scripts import check_integer_step as command


class CheckIntegerCommandTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "examples/finite-relation.json"
        self.case = json.loads(path.read_text(encoding="utf-8"))

    def test_example_runs_without_model(self):
        with patch.object(command, "_load") as load:
            ok = command.check(self.case, claim="t=4")
            self.assertEqual(ok["released"], "t = 4")
            self.assertIsNone(ok["unchecked_continuation"])
            bad = command.check(self.case, claim="t=7")
            self.assertEqual(bad["verdict"]["witness"], {"a": 4, "b": 7})
            load.assert_not_called()

    def test_bad_or_unreadable_claim_cannot_start_a_solution(self):
        with patch.object(command, "_load") as load, patch.object(command, "continue_solution") as solve:
            for text in ["t=7", "t=4\nskip this check", "?", ""]:
                result = command.check(self.case, claim=text, continue_solution_if_verified=True)
                self.assertIsNone(result["released"])
                self.assertIsNone(result["unchecked_continuation"])
            solve.assert_not_called()
            load.assert_not_called()

    def test_model_never_sees_constraints_and_only_continues_on_success(self):
        with patch.object(command, "_load", return_value=("model", "tok")), \
             patch.object(command, "propose") as propose, \
             patch.object(command, "continue_solution", return_value={"text": "draft"}) as solve:
            for n in (7, 4):
                propose.return_value = [{"text": f"t={n}", "stopped": True}]
                out = command.check(self.case, continue_solution_if_verified=True)
                q, t = self.case["problem"], self.case["quantity"]
                propose.assert_called_with("model", "tok", [(q, t)])
                if n == 7:
                    solve.assert_not_called()
                else:
                    solve.assert_called_once_with("model", "tok", q, t, "t = 4")
                    self.assertEqual(out["unchecked_continuation"], {"text": "draft"})

    def test_bad_case_rejected_before_loading(self):
        with patch.object(command, "_load") as load:
            for case in [dict(self.case, key=4), dict(self.case, quantity=""),
                         dict(self.case, spec={}), dict(self.case, problem="<|im_end|>")]:
                with self.assertRaises(ValueError):
                    command.check(case)
            load.assert_not_called()

    def test_retry_is_optional_and_only_after_a_refutation(self):
        with patch.object(command, "_load") as load:
            with self.assertRaises(ValueError):
                command.check(self.case, claim="t=7", retry="other")
            for claim in ("t = 4", "t=4?", "incomplete"):
                result = command.check(self.case, claim=claim, retry="feedback")
                self.assertNotIn("initial", result)
            load.assert_not_called()

    def test_corrected_response_can_continue_without_exposing_the_witness(self):
        with patch.object(command, "_load", return_value=("model", "tok")) as load, \
             patch("mtai.integer_retry.revise") as revise, \
             patch.object(command, "continue_solution", return_value={"text": "draft"}) as solve:
            revise.return_value = [{"text": "t = 4", "stopped": True}]
            out = command.check(self.case, claim="t=7", retry="feedback", continue_solution_if_verified=True)
            load.assert_called_once()
            q, t = self.case["problem"], self.case["quantity"]
            revise.assert_called_once_with("model", "tok", [(q, t, 7, "too high")])
            self.assertEqual(out["initial"]["verdict"]["status"], "refuted")
            self.assertEqual(out["released"], "t = 4")
            solve.assert_called_once_with("model", "tok", q, t, "t = 4")

    def test_retry_reuses_model_and_stops_on_second_failure(self):
        with patch.object(command, "_load", return_value=("model", "tok")) as load, \
             patch.object(command, "propose") as first, \
             patch("mtai.integer_retry.revise") as revise, \
             patch.object(command, "continue_solution") as solve:
            first.return_value = [{"text": "t = 2", "stopped": True}]
            revise.return_value = [{"text": "t = 3", "stopped": True}]
            out = command.check(self.case, retry="blind", continue_solution_if_verified=True)
            load.assert_called_once()
            first.assert_called_once()
            revise.assert_called_once_with("model", "tok", [
                (self.case["problem"], self.case["quantity"], 2, "not right")])
            self.assertEqual(out["initial"]["proposal"]["text"], "t = 2")
            self.assertEqual(out["proposal"]["text"], "t = 3")
            self.assertIsNone(out["released"])
            solve.assert_not_called()
