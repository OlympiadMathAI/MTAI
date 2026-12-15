from fractions import Fraction
import unittest

from mtai.calculator import MAX_BITS, MAX_CHARS, MAX_DEPTH, MAX_EXPONENT, calculate


class CalculatorTests(unittest.TestCase):
    def test_precedence_and_associativity(self):
        examples = {
            " 3 + 2 * (5 - 9)\t": "-5",
            "20/5/2": "2",
            "10-4-3": "3",
            "4 - -2 * +3": "10",
            "2^3^2": "512",
            "-2^2": "-4",
            "(-2)^2": "4",
            "-2^-2": "-1/4",
            "2^-2^2": "1/16",
            "(2/3)^-3": "27/8",
            "(1+1)^(6/2)": "8",
            "3*7%5": "1",
            "-8%5": "2",
            "8%-5": "-2",
        }
        for expression, expected in examples.items():
            with self.subTest(expression=expression):
                self.assertEqual(calculate(expression), expected)

    def test_exact_decimals_and_normalized_fractions(self):
        for expression, expected in (
            ("0.1 + 0.2", "3/10"), ("-0.000", "0"), ("5. + .5", "11/2"),
            ("0.125*8", "1"), ("6/-8", "-3/4"), ("1/3 + 1/6", "1/2"),
            ("9007199254740993 + 1", "9007199254740994"),
        ):
            with self.subTest(expression=expression):
                self.assertEqual(calculate(expression), expected)

    def test_small_signed_arithmetic(self):
        for a in range(-5, 6):
            for b in range(-5, 6):
                self.assertEqual(calculate(f"{a}+{b}"), str(a + b))
                self.assertEqual(calculate(f"{a}-{b}"), str(a - b))
                self.assertEqual(calculate(f"{a}*{b}"), str(a * b))
                if b:
                    self.assertEqual(calculate(f"{a}/{b}"), str(Fraction(a, b)))
                    self.assertEqual(calculate(f"{a}%{b}"), str(a % b))

    def test_domain_errors(self):
        for expression in ("1/0", "2/(1-1)", "7%0", "0^-3", "0^0", "4^0.5",
                           "(-2)^(1/3)", "3.2%2", "7%(1/2)"):
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                calculate(expression)

    def test_only_one_complete_arithmetic_expression(self):
        for expression in (None, True, 1, ["1"], "", " \t", ".", "1.2.3", "()",
                           "1 2", "1+2)", "(1+2", "2(3)", "(2)3", "(2)(3)", "+", "1+",
                           "2**4", "3//2", "1e3", "0x1", "1_000", "1,000", "１+２", "1\n",
                           "1\x00+2", "1 # comment", "1;2", "2+3=5", "<calc>1+2</calc>",
                           "12+3 trailing", "sum([1,2])", "abs(-1)", "__import__('math')",
                           "2.real", "1==1", "True+1", "1 or 0"):
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                calculate(expression)

    def test_size_limits_apply_even_to_discarded_intermediates(self):
        largest = str((1 << MAX_BITS) - 1)
        self.assertEqual(calculate(largest), largest)
        self.assertEqual(calculate("1" + " " * (MAX_CHARS - 1)), "1")
        self.assertEqual(calculate("(" * MAX_DEPTH + "2" + ")" * MAX_DEPTH), "2")
        self.assertEqual(calculate(f"2^{MAX_EXPONENT}"), str(2**MAX_EXPONENT))
        for expression in (
            " " * MAX_CHARS + "1", "(" * (MAX_DEPTH + 1) + "1" + ")" * (MAX_DEPTH + 1),
            "-" * (MAX_DEPTH + 1) + "1", "1^" * (MAX_DEPTH + 1) + "1",
            f"1^{MAX_EXPONENT + 1}", f"1^-{MAX_EXPONENT + 1}", "2^2^20",
            str(1 << MAX_BITS), largest + "+1-1", largest + "^2", largest + "^-2",
            "(1/" + largest + ")/2", "0*((" + largest + ")*2)",
        ):
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                calculate(expression)
