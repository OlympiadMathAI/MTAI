"""A conceptual hint may help construct a calculation but cannot authorize its result."""
from contextlib import redirect_stdout
import io
import json
from unittest import TestCase, mock

from mtai import concept_retry as concepts, hint_retry
from scripts import check_integer_step as command


PROBLEM = "A shelf has 31 spaces. Only 8 spaces are occupied. Can it fit 19 more books?"
QUANTITY = "the number of empty spaces"
SPEC = dict(mode="value", domains={"x": [0, 31]}, constraints=["x + 8 == 31"], target="x")
CASE = dict(problem=PROBLEM, quantity=QUANTITY, spec=SPEC)
HINT = "spaces are occupied"
CONCEPT = "The occupied and empty spaces partition the shelf."
PLAN = dict(condition=HINT, operation="subtract", stopped=True)


def proposal(value, stopped=True):
    return dict(text="t = " + value, stopped=stopped)


class ConceptRetryTests(TestCase):
    def test_concept_length_boundaries_and_punctuation(self):
        longest = ("The occupied and vacant places partition the entire shelf, so counting the occupied "
                   "places leaves a unique count for those that are still vacant.")
        for sentence in (CONCEPT, longest):
            self.assertEqual(concepts.validate_concept(sentence), sentence)
        for text in (None, "", "Occupied and empty spaces partition the shelf.",
                     longest.replace("entire", "entire wooden"), CONCEPT[:-1], CONCEPT + " " + CONCEPT,
                     CONCEPT.replace(" and ", "\nand "), CONCEPT.replace(" and ", " / ")):
            with self.subTest(text=text), self.assertRaises(ValueError):
                concepts.validate_concept(text)

    def test_explicit_numerical_work_or_instructions_are_rejected(self):
        for text in ("The shelf contains 31 spaces for storing the books.",
                     "The shelf contains eight spaces for storing the books.",
                     "Add the occupied spaces to the empty spaces.",
                     "Divide the length of the shelf by the width.",
                     "The answer is the number of vacant spaces.",
                     "Use the formula t = 31 - 8 for this shelf."):
            with self.subTest(text=text), self.assertRaises(ValueError):
                concepts.validate_concept(text)

    def test_options_are_validated_before_loading_a_model(self):
        with mock.patch.object(command, "_load") as load:
            for mode, hint, text in (("concept", None, CONCEPT), ("concept", "not present", CONCEPT),
                                     ("concept", HINT, None), ("concept", HINT, "Too short."),
                                     ("hint", HINT, CONCEPT), ("words", None, CONCEPT), (None, None, CONCEPT)):
                with self.subTest(mode=mode, hint=hint, text=text), self.assertRaises(ValueError):
                    command.check(CASE, claim="t = 937", retry=mode, hint=hint, concept=text)
            load.assert_not_called()

    def test_cli_adds_only_the_concept_after_planning(self):
        argv = ["check_integer_step.py", "--case", "example.json", "--claim", "t = 937",
                "--retry", "concept", "--hint", HINT, "--concept", CONCEPT]
        stdout = io.StringIO()
        with mock.patch("sys.argv", argv), mock.patch.object(command.Path, "read_text", return_value=json.dumps(CASE)), \
             mock.patch.object(command, "_load", return_value=("model", "tok")), \
             mock.patch.object(concepts, "generate_plans", return_value=[PLAN]) as plan, \
             mock.patch.object(concepts, "generate_fresh", return_value=[proposal("31-8")]) as calculate, \
             redirect_stdout(stdout):
            command.main()
        plan.assert_called_once_with("model", "tok", [(PROBLEM, QUANTITY)], [HINT])
        baseline = hint_retry.planned_problem(PROBLEM, PLAN, HINT)
        enriched = baseline + "\n\nConceptual hint: " + CONCEPT
        self.assertEqual(concepts.planned_problem(PROBLEM, PLAN, HINT, CONCEPT), enriched)
        calculate.assert_called_once_with("model", "tok", [(enriched, QUANTITY)], "expression")
        result = json.loads(stdout.getvalue())
        self.assertIs(result["assisted"], True)
        self.assertEqual(result["mode"], "concept")
        self.assertEqual(result["concept"], CONCEPT)
        self.assertEqual(result["plan"], PLAN)
        self.assertEqual(result["initial"]["proposal"], proposal("937"))
        self.assertEqual(result["proposal"], proposal("31-8"))
        self.assertEqual(result["released"], "t = 23")

    def test_only_refutations_trigger_planning_and_calculation(self):
        with mock.patch.object(concepts, "generate_plans") as plan, \
             mock.patch.object(concepts, "generate_fresh") as calculate:
            for initial in (proposal("23"), proposal("9", False), proposal("?")):
                result = concepts.concept_once(None, None, PROBLEM, QUANTITY, SPEC, initial,
                                               hint=HINT, concept=CONCEPT)
                self.assertIsNone(result)
            plan.assert_not_called()
            calculate.assert_not_called()

    def test_concept_cannot_replace_the_fixed_quote(self):
        changed = dict(PLAN, condition="A shelf")
        with self.assertRaises(ValueError):
            concepts.planned_problem(PROBLEM, changed, HINT, CONCEPT)

    def test_reject_incorrect_fractional_and_incomplete_calculations(self):
        for invalid in (proposal("31+8"), proposal("31/8"), proposal("31-8", False)):
            with self.subTest(proposal=invalid), \
                 mock.patch.object(concepts, "generate_plans", return_value=[PLAN]), \
                 mock.patch.object(concepts, "generate_fresh", return_value=[invalid]):
                result = concepts.concept_once(None, None, PROBLEM, QUANTITY, SPEC, proposal("937"),
                                               hint=HINT, concept=CONCEPT)
                self.assertIs(result["assisted"], True)
                self.assertIsNone(result["released"])
