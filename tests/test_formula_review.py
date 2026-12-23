import unittest

from mtai.formula_review import review_transfer


class FormulaReviewTests(unittest.TestCase):
    def test_swapped_inputs_are_replaced_simultaneously(self):
        result = review_transfer("23-41", {23: 41, 41: 23}, expected=-18, alternate_expected=18)
        self.assertEqual(result, {"status": "matched", "expression": "41-23", "value": "18"})

    def test_whole_tokens_only_and_every_occurrence(self):
        result = review_transfer("121-12+2+2", {12: 42, 2: 8}, expected=113, alternate_expected=95)
        self.assertEqual(result, {"status": "matched", "expression": "121-42+8+8", "value": "95"})

    def test_folded_input_without_matching_literal_is_inconclusive(self):
        result = review_transfer("11+15", {3: 7}, expected=26, alternate_expected=46)
        self.assertEqual(result, {"status": "no_matching_literal"})

    def test_wrong_or_fractional_source_is_not_transferred(self):
        for expression in ("22+11", "22/11+1/2"):
            with self.subTest(expression=expression):
                result = review_transfer(expression, {11: 13}, expected=2, alternate_expected=35)
                self.assertEqual(result, {"status": "source_mismatch"})

    def test_fractional_alternate_is_preserved_exactly(self):
        result = review_transfer("22/11", {11: 13}, expected=2, alternate_expected=1)
        self.assertEqual(result, {"status": "different_value", "expression": "22/13", "value": "22/13"})

    def test_zero_divisor_only_after_substitution(self):
        result = review_transfer("14/(9-7)", {9: 7}, expected=7, alternate_expected=3)
        self.assertEqual(result, {"status": "undefined_after_substitution",
                                  "expression": "14/(7-7)", "value": None})

    def test_invalid_or_incomplete_expression(self):
        for text in (None, "44", "11/0", "11+", "2.5*4", "5^2", "a+11", "11+1\nnext"):
            with self.subTest(text=text):
                result = review_transfer(text, {11: 17}, expected=12, alternate_expected=18)
                self.assertEqual(result, {"status": "invalid_expression"})

    def test_invalid_or_ambiguous_substitutions(self):
        for mapping in ({}, {3: 3}, {3: 9, 5: 9}, {3: 0}, {-1: 7}, {3: 1.5}, {True: 9}, {3: False}):
            with self.subTest(mapping=mapping), self.assertRaises(ValueError):
                review_transfer("3+5", mapping, expected=8, alternate_expected=14)

    def test_targets_must_be_distinct_integers(self):
        for old, new in ((True, 9), (7, False), (7, 7), (7.0, 9), (7, 9.0)):
            with self.subTest(old=old, new=new), self.assertRaises(ValueError):
                review_transfer("3+4", {3: 5}, expected=old, alternate_expected=new)
