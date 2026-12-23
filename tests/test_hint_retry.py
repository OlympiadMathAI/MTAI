"""Check the boundary between a supplied hint and an independently verified calculation."""
from contextlib import redirect_stdout
import io
import json
from unittest import TestCase, mock

from mtai import condition_retry as control, hint_retry as hints
from scripts import check_integer_step as command


PROBLEM = "A hall has 36 seats. Of these, 11 are already occupied. Can a group of 20 fit?"
QUANTITY = "the number of free seats"
SPEC = dict(mode="value", domains={"x": [0, 36]}, constraints=["x + 11 == 36"], target="x")
CASE = dict(problem=PROBLEM, quantity=QUANTITY, spec=SPEC)
HINT = "already occupied"
PLAN = dict(condition=HINT, operation="subtract", stopped=True)


def proposal(value, stopped=True):
    return dict(text="t = " + value, stopped=stopped)


class SuppliedHintTests(TestCase):
    def test_only_short_complete_qualitative_quotes_are_allowed(self):
        self.assertEqual(hints.validate_hint(PROBLEM, HINT), HINT)
        extra = " Take two seats. Do we subtract them? Check the available seats in the main hall."
        for phrase in (None, "", "  ", "are occupied", "already occup", "11 are", "subtract",
                       "two seats", "the available seats in the main hall", "x + 11 == 36"):
            with self.subTest(phrase=phrase), self.assertRaises(ValueError):
                hints.validate_hint(PROBLEM + extra, phrase)

    def test_hint_is_required_and_exclusive_to_assisted_mode(self):
        with mock.patch.object(command, "_load") as load:
            for mode, hint in (("hint", None), ("hint", ""), ("hint", "not in the problem"),
                               (None, HINT), ("words", HINT), ("expression", HINT)):
                with self.subTest(mode=mode, hint=hint), self.assertRaises(ValueError):
                    command.check(CASE, claim="t = 913", retry=mode, hint=hint)
            load.assert_not_called()

    def test_cli_marks_assistance_and_hides_the_previous_answer_and_spec(self):
        argv = ["check_integer_step.py", "--case", "example.json", "--claim", "t = 913",
                "--retry", "hint", "--hint", HINT]
        stdout = io.StringIO()
        with mock.patch("sys.argv", argv), mock.patch.object(command.Path, "read_text", return_value=json.dumps(CASE)), \
             mock.patch.object(command, "_load", return_value=("model", "tok")), \
             mock.patch.object(hints, "generate_plans", return_value=[PLAN]) as plan, \
             mock.patch.object(hints, "generate_fresh", return_value=[proposal("36-11")]) as calculate, \
             redirect_stdout(stdout):
            command.main()
        plan.assert_called_once_with("model", "tok", [(PROBLEM, QUANTITY)], [HINT])
        calculate.assert_called_once_with("model", "tok", [(control.planned_problem(PROBLEM, PLAN), QUANTITY)],
                                          "expression")
        result = json.loads(stdout.getvalue())
        self.assertIs(result["assisted"], True)
        self.assertEqual(result["mode"], "hint")
        self.assertEqual(result["initial"]["proposal"], proposal("913"))
        self.assertEqual(result["plan"], PLAN)
        self.assertEqual(result["proposal"], proposal("36-11"))
        self.assertEqual(result["released"], "t = 25")

    def test_verified_or_unknown_proposals_never_trigger_assistance(self):
        with mock.patch.object(command, "_load") as load, mock.patch.object(hints, "generate_plans") as plan:
            for claim in ("t = 25", "unknown"):
                result = command.check(CASE, claim=claim, retry="hint", hint=HINT)
                self.assertNotIn("plan", result)
            for initial in (proposal("25"), proposal("2", False)):
                self.assertIsNone(hints.hint_once(None, None, PROBLEM, QUANTITY, SPEC, initial, hint=HINT))
            load.assert_not_called()
            plan.assert_not_called()

    def test_different_valid_source_phrase_cannot_replace_the_hint(self):
        other = dict(PLAN, condition="hall has")
        with mock.patch.object(hints, "generate_plans", return_value=[other]), \
             mock.patch.object(hints, "generate_fresh") as calculate:
            with self.assertRaises(ValueError):
                hints.hint_once(None, None, PROBLEM, QUANTITY, SPEC, proposal("913"), hint=HINT)
            calculate.assert_not_called()

    def test_hint_does_not_authorize_wrong_incomplete_or_fractional_answers(self):
        for invalid in (proposal("36+11"), proposal("36-11", False), proposal("36/11")):
            with self.subTest(proposal=invalid), \
                 mock.patch.object(hints, "generate_plans", return_value=[PLAN]), \
                 mock.patch.object(hints, "generate_fresh", return_value=[invalid]):
                result = hints.hint_once(None, None, PROBLEM, QUANTITY, SPEC, proposal("913"), hint=HINT)
                self.assertIs(result["assisted"], True)
                self.assertIsNone(result["released"])
