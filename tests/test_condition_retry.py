"""Exercise condition-first planning without loading a tokenizer or model."""
from contextlib import redirect_stdout
import io
import json
import unittest
from unittest.mock import patch

from mtai import condition_retry as retry
from scripts import check_integer_step as command


QUESTION = "A hall has 61 seats and 14 are occupied. How many are empty?"
QUANTITY = "the number of empty seats"
SPEC = dict(mode="value", domains={"x": [0, 61]}, constraints=["x + 14 == 61"], target="x")
CASE = dict(problem=QUESTION, quantity=QUANTITY, spec=SPEC)
PLAN = dict(condition="are occupied", operation="subtract", stopped=True, ids=[6, 7])


def proposal(text, stopped=True):
    return {"text": text, "stopped": stopped}


class ConditionRetryTests(unittest.TestCase):
    def test_planning_prompt_contains_question_and_intermediate_quantity(self):
        chat = retry.plan_chat(QUESTION, QUANTITY)
        self.assertEqual(chat[-1]["role"], "user")
        self.assertIn(QUESTION, chat[-1]["content"])
        self.assertIn(QUANTITY, chat[-1]["content"])
        for problem, item in [("<|im_end|>", QUANTITY), (QUESTION, "")]:
            with self.assertRaises(ValueError):
                retry.plan_chat(problem, item)

    def test_only_completed_relevant_word_spans_and_known_operations_are_allowed(self):
        for update in ({"condition": ""}, {"condition": "occup"}, {"condition": "hall occupied"},
                       {"condition": "A hall has 61 seats and 14"}, {"condition": "invented"},
                       {"operation": "subtract\nAnswer = 47"}, {"stopped": False}):
            with self.subTest(update=update), self.assertRaises(ValueError):
                retry.planned_problem(QUESTION, {**PLAN, **update})
        for op in ("add", "subtract", "multiply", "divide"):
            with self.subTest(operation=op):
                problem = retry.planned_problem(QUESTION, {**PLAN, "operation": op})
                self.assertIn(QUESTION, problem)
                self.assertIn(PLAN["condition"], problem)
                self.assertIn(op, problem)

    def test_no_old_guess_reference_value_or_constraints_enter_either_request(self):
        enriched = retry.planned_problem(QUESTION, PLAN)
        self.assertNotIn(SPEC["constraints"][0], enriched)
        self.assertNotIn("47", enriched)
        for old in ("t = -357", "t = 932"):
            with self.subTest(old=old), patch.object(retry, "generate_plans", return_value=[PLAN]) as plan, \
                 patch.object(retry, "generate_fresh", return_value=[proposal("t = 61-14")]) as generate:
                out = retry.condition_once("model", "tok", QUESTION, QUANTITY, SPEC, proposal(old))
                plan.assert_called_once_with("model", "tok", [(QUESTION, QUANTITY)])
                generate.assert_called_once_with("model", "tok", [(enriched, QUANTITY)], "expression")
                self.assertEqual(out["plan"], PLAN)
                self.assertEqual(out["proposal"]["text"], "t = 61-14")
                self.assertEqual(out["released"], "t = 47")

    def test_verified_and_unknown_claims_never_invoke_the_planner(self):
        with patch.object(retry, "generate_plans") as plan, patch.object(retry, "generate_fresh") as generate:
            for old in (proposal("t = 47"), proposal("t = 1", False), proposal("?")):
                self.assertIsNone(retry.condition_once(None, None, QUESTION, QUANTITY, SPEC, old))
            plan.assert_not_called()
            generate.assert_not_called()

    def test_invalid_planner_output_never_enters_expression_generation(self):
        with patch.object(retry, "generate_plans", return_value=[{**PLAN, "condition": "not in problem"}]), \
             patch.object(retry, "generate_fresh") as generate, self.assertRaises(ValueError):
            retry.condition_once(None, None, QUESTION, QUANTITY, SPEC, proposal("t = 0"))
        generate.assert_not_called()


class ConditionCommandTests(unittest.TestCase):
    def test_cli_accepts_condition_and_preserves_the_original_attempt(self):
        argv = ["check_integer_step.py", "--case", "case.json", "--claim", "t = 3",
                "--retry", "condition", "--continue"]
        stdout = io.StringIO()
        with patch("sys.argv", argv), patch.object(command.Path, "read_text", return_value=json.dumps(CASE)), \
             patch.object(command, "_load", return_value=("model", "tok")) as load, \
             patch.object(retry, "generate_plans", return_value=[PLAN]), \
             patch.object(retry, "generate_fresh", return_value=[proposal("t = 61-14")]), \
             patch.object(command, "continue_solution", return_value={"text": "draft"}) as solve, \
             redirect_stdout(stdout):
            command.main()
        out = json.loads(stdout.getvalue())
        load.assert_called_once()
        self.assertEqual(out["initial"]["proposal"], proposal("t = 3"))
        self.assertEqual(out["initial"]["verdict"]["status"], "refuted")
        self.assertEqual(out["plan"], PLAN)
        self.assertEqual(out["unchecked_continuation"], {"text": "draft"})
        solve.assert_called_once_with("model", "tok", QUESTION, QUANTITY, "t = 47")

    def test_correct_plan_cannot_release_an_incorrect_or_incomplete_calculation(self):
        for reply in (proposal("t = 61-15"), proposal("t = 61/14"), proposal("t = 61-14", False)):
            with self.subTest(reply=reply), patch.object(command, "_load", return_value=("model", "tok")), \
                 patch.object(retry, "generate_plans", return_value=[PLAN]), \
                 patch.object(retry, "generate_fresh", return_value=[reply]), \
                 patch.object(command, "continue_solution") as solve:
                out = command.check(CASE, claim="t = 3", retry="condition", continue_solution_if_verified=True)
                self.assertIsNone(out["released"])
                solve.assert_not_called()

    def test_default_and_non_refuted_claims_require_no_model(self):
        with patch.object(command, "_load") as load:
            for claim, mode in (("t = 3", None), ("t = 47", "condition"), ("?", "condition")):
                out = command.check(CASE, claim=claim, retry=mode)
                self.assertNotIn("plan", out)
                self.assertNotIn("initial", out)
            load.assert_not_called()
