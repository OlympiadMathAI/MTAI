from itertools import permutations
import unittest

from mtai.quantity_reward import score_request


SUM = dict(op="+", terms=[5, 8, 11], answer=24, distractor=4, group="add3")


class QuantityRewardTests(unittest.TestCase):
    def test_commutative_orders_and_grouping(self):
        for a, b, c in permutations(SUM["terms"]):
            raw = f"  calc( ({a} + {b}) + ({c}) )\n"
            self.assertEqual(score_request(SUM, raw), {
                "computed": True, "operation_correct": True, "terms_correct": True,
                "value_correct": True, "used_distractor": False,
                "selection_correct": True, "reward": 1.0,
            })
        product = dict(op="*", terms=[7, 6], answer=42)
        self.assertEqual(score_request(product, "calc(6 * 7)")["reward"], 1.0)

    def test_subtraction_and_division_preserve_order(self):
        for op, answer in (("-", 16), ("/", 5)):
            case = dict(op=op, terms=[20, 4], answer=answer)
            self.assertEqual(score_request(case, f"calc(20{op}4)")["reward"], 1.0)
            reverse = score_request(case, f"calc(4{op}20)")
            self.assertTrue(reverse["operation_correct"])
            self.assertFalse(reverse["terms_correct"])
            self.assertFalse(reverse["value_correct"])
            self.assertEqual(reverse["reward"], 0.0)

    def test_operator_and_operand_errors_are_distinct(self):
        wrong_op = score_request(SUM, "calc(5*8+11)")
        self.assertFalse(wrong_op["operation_correct"])
        self.assertTrue(wrong_op["terms_correct"])
        wrong_input = score_request(SUM, "calc(5+8+4)")
        self.assertTrue(wrong_input["operation_correct"])
        self.assertTrue(wrong_input["used_distractor"])
        self.assertFalse(wrong_input["terms_correct"])
        self.assertFalse(wrong_input["selection_correct"])
        self.assertEqual(wrong_input["reward"], 0.0)

    def test_numerical_coincidences_and_rewrites_do_not_earn_credit(self):
        expressions = ("24+0", "24*1", "2^3*3", "49%25+0", "8+8+8", "5+8+11+0",
                       "5+8+11+4-4", "5+8+11+4.0-4.0", "5+8+11*1", "5+8+11/1",
                       "+5+8+11", "5+(+8)+11", "5+8-(-11)", "5.0+8+11")
        for expr in expressions:
            with self.subTest(expr=expr):
                result = score_request(SUM, f"calc({expr})")
                self.assertTrue(result["computed"])
                self.assertTrue(result["value_correct"])
                self.assertFalse(result["selection_correct"])
                self.assertEqual(result["reward"], 0.0)
        self.assertTrue(score_request(SUM, "calc(5+8+11+4.0-4.0)")["used_distractor"])

    def test_multiplicity_matters_even_with_a_matching_number_and_set(self):
        case = dict(op="+", terms=[1, 1, 2, 3, 3], answer=10)
        self.assertEqual(score_request(case, "calc(3+1+3+1+2)")["reward"], 1.0)
        result = score_request(case, "calc(1+2+2+2+3)")
        self.assertTrue(result["value_correct"])
        self.assertFalse(result["terms_correct"])
        self.assertEqual(result["reward"], 0.0)

    def test_skips_incomplete_and_rejected_requests(self):
        for raw in (None, "", "SKIP", "24", "calc(24)", "calc(5+8+11", "calc(1/0)",
                    "calc(5+8+11) and done", "calc(5+8+11)\ncalc(24+0)", "calc(x+11)",
                    "calc(5+8+11" + "+0" * 300 + ")"):
            with self.subTest(raw=raw):
                result = score_request(SUM, raw)
                self.assertIs(type(result["reward"]), float)
                self.assertFalse(any(result.values()))
        self.assertFalse(any(score_request(SUM, "calc(5+8+11)", eos=False).values()))
        with self.assertRaises(TypeError):
            score_request(SUM, "calc(5+8+11)", eos=1)

    def test_reject_inconsistent_training_keys(self):
        for case in ({}, dict(SUM, terms=[5, 8, True]), dict(SUM, distractor=8),
                     dict(SUM, answer=25), dict(SUM, answer=24.0), dict(SUM, op="^"),
                     dict(SUM, op="-"), dict(op="/", terms=[8, 3], answer=2),
                     dict(op="/", terms=[8, 0], answer=0)):
            with self.subTest(case=case), self.assertRaises(ValueError):
                score_request(case, "SKIP")
