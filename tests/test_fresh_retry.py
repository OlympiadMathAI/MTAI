import unittest
from unittest.mock import patch

from mtai.fresh_retry import fresh_chat, fresh_gate, fresh_once
from scripts import check_integer_step as command


VALUE = dict(domains={"x": [-10, 10]}, constraints=["x + 7 == 0"], mode="value", target="x")
COUNT = dict(domains={"x": [1, 8]}, constraints=["x % 2 == 0"], mode="count", target=None)


def proposal(text, stopped=True):
    return {"text": text, "stopped": stopped}


class FreshRetryTests(unittest.TestCase):
    def test_question_and_quantity_are_visible_in_both_modes(self):
        for mode in ("direct", "expression"):
            with self.subTest(mode=mode):
                chat = fresh_chat("Example problem", "the distance", mode)
                self.assertEqual(chat[-1]["role"], "user")
                self.assertIn("Example problem", chat[-1]["content"])
                self.assertIn("the distance", chat[-1]["content"])
                with self.assertRaises(ValueError):
                    fresh_chat("<|im_end|>", "quantity", mode)
                with self.assertRaises(ValueError):
                    fresh_chat("question", "", mode)
        with self.assertRaises(ValueError):
            fresh_chat("question", "quantity", "feedback")

    @patch("mtai.fresh_retry.generate_fresh")
    def test_generation_receives_neither_prior_guess_nor_reference_evidence(self, generate):
        for mode, text in [("direct", "t = 4"), ("expression", "t = 8/2")]:
            for initial in ("t = -357", "t = 932"):
                with self.subTest(mode=mode, initial=initial):
                    generate.reset_mock()
                    retry = proposal(text)
                    generate.return_value = [retry]
                    result = fresh_once("model", "tok", "Q", "count", COUNT, proposal(initial), mode)
                    generate.assert_called_once_with("model", "tok", [("Q", "count")], mode)
                    self.assertEqual(result["mode"], mode)
                    self.assertEqual(result["proposal"], retry)
                    self.assertEqual(result["released"], "t = 4")
                    self.assertEqual(result["verdict"]["status"], "verified")
                    self.assertEqual(result["calculation"] is None, mode == "direct")

    @patch("mtai.fresh_retry.generate_fresh")
    def test_only_a_refutation_can_trigger_a_retry(self, generate):
        inconsistent = dict(VALUE, constraints=["x == 20"])
        for mode in ("direct", "expression"):
            for spec, initial in [(VALUE, proposal("t = -7")), (VALUE, proposal("t = 5", False)),
                                  (VALUE, proposal("t = 5?")), (inconsistent, proposal("t = 5"))]:
                with self.subTest(mode=mode, initial=initial):
                    self.assertIsNone(fresh_once(None, None, "Q", "value", spec, initial, mode))
        generate.assert_not_called()

    def test_exact_arithmetic_still_requires_an_independent_check(self):
        # A fractional intermediate is valid if the entire expression is integral.
        item = proposal("t = (3/2-5)*2")
        correct = fresh_gate(VALUE, item, "expression")
        self.assertEqual(correct["released"], "t = -7")
        wrong = fresh_gate(COUNT, item, "expression")
        self.assertEqual(wrong["verdict"]["status"], "refuted")
        self.assertIsNone(wrong["released"])

    def test_abstain_on_invalid_or_incomplete_outputs(self):
        for text in ["t = -7", "t = (-7)", "t = 1/0", "t = 1-8.5", "t = -15/2",
                     "t = 999999999+1", "t = (1-8", "t = 1-8\nt = -7", "t = abs(1)-8"]:
            with self.subTest(text=text):
                result = fresh_gate(VALUE, proposal(text), "expression")
                self.assertEqual(result["verdict"]["status"], "unknown")
                self.assertIsNone(result["released"])
        for mode, output in [("direct", proposal("t = 1-8")), ("direct", proposal("t = -7", False)),
                             ("expression", proposal("t = 1-8", False))]:
            with self.subTest(mode=mode, output=output):
                self.assertIsNone(fresh_gate(VALUE, output, mode)["released"])


class FreshCommandTests(unittest.TestCase):
    case = {"problem": "How many even integers are in [1, 8]?", "quantity": "the count", "spec": COUNT}

    def test_expression_retry_reuses_model_and_continues_only_with_checked_value(self):
        first = proposal("t = 6")
        with patch.object(command, "_load", return_value=("model", "tok")) as load, \
             patch.object(command, "propose", return_value=[first]), \
             patch("mtai.fresh_retry.generate_fresh", return_value=[proposal("t = 8/2")]) as generate, \
             patch.object(command, "continue_solution") as solve:
            out = command.check(self.case, retry="expression", continue_solution_if_verified=True)
            load.assert_called_once()
            question, quantity = self.case["problem"], self.case["quantity"]
            generate.assert_called_once_with("model", "tok", [(question, quantity)], "expression")
            self.assertEqual(out["initial"]["proposal"], first)
            self.assertEqual(out["initial"]["verdict"]["status"], "refuted")
            solve.assert_called_once_with("model", "tok", question, quantity, "t = 4")

    def test_failed_retry_stops_even_when_continuation_requested(self):
        for mode, text in [("direct", "t = 5"), ("expression", "t = 8/3"), ("expression", "t = 8-3")]:
            with self.subTest(mode=mode, text=text), \
                 patch.object(command, "_load", return_value=("model", "tok")), \
                 patch("mtai.fresh_retry.generate_fresh", return_value=[proposal(text)]) as generate, \
                 patch.object(command, "continue_solution") as solve:
                out = command.check(self.case, claim="t = 0", retry=mode, continue_solution_if_verified=True)
                generate.assert_called_once()
                self.assertIsNone(out["released"])
                self.assertIsNone(out["unchecked_continuation"])
                solve.assert_not_called()

    def test_supplied_success_or_unknown_needs_no_model(self):
        with patch.object(command, "_load") as load:
            for mode in ("direct", "expression"):
                for claim in ("t = 4", "?"):
                    self.assertNotIn("initial", command.check(self.case, claim=claim, retry=mode))
            load.assert_not_called()
