import json
from math import gcd
import unittest

from mtai.identity_solutions import positive_solutions


ROW = dict(id="example", p=25, q=20, r=20, s=105, alternate=False)
CERTIFICATE = "F 5 4 5 4 121"


def by_substitution(row, min_x, min_y):
    """Search the expanded equation directly, without factoring it."""
    p, q, r, s = (row[key] for key in "pqrs")
    # y >= 1 and px-r > 0 imply s + qx = (px-r)y >= px-r.
    answers = []
    for x in range(min_x, (s+r)//(p-q) + 1):
        y, remainder = divmod(s + q*x, p*x - r)
        if remainder == 0 and y >= min_y:
            answers.append([x, y])
    return answers


class IdentitySolutionsTests(unittest.TestCase):
    def test_square_both_orders_and_substitution(self):
        result = positive_solutions(ROW, CERTIFICATE)
        self.assertEqual(result, json.loads(json.dumps(result)))
        self.assertEqual(result["method"], "exact_divisors")
        self.assertEqual(result["solutions"], [[1, 25], [3, 3], [25, 1]])
        pairs = result["pairs"]
        self.assertEqual([(p["u"], p["v"]) for p in pairs], [(1, 121), (11, 11), (121, 1)])
        self.assertTrue(all(p["accepted"] and p["lhs"] == ROW["s"] for p in pairs))
        self.assertIn(r"25\cdot 3\cdot 3-20\cdot 3-20\cdot 3=105", result["proof"])

    def test_inclusive_bounds_and_empty_set(self):
        result = positive_solutions(ROW, CERTIFICATE, 3, 3)
        self.assertEqual(result["solutions"], [[3, 3]])
        self.assertEqual([p["reasons"] for p in result["pairs"]], [["below_min_x"], [], ["below_min_y"]])
        self.assertIn("$x<3$", result["proof"])
        self.assertIn("$y<3$", result["proof"])
        empty = positive_solutions(ROW, CERTIFICATE, 999, 999)
        self.assertEqual(empty["solutions"], [])
        self.assertIn("no solutions", empty["proof"])

    def test_both_nonintegral_and_partial_coordinates(self):
        row = dict(ROW, p=10, q=5, r=8, s=140, alternate=True)
        result = positive_solutions(row, "F 5 4 2 1 144")
        self.assertEqual(result["solutions"], [[4, 5]])
        pairs = result["pairs"]
        self.assertEqual([p["u"] for p in pairs], [1, 2, 3, 4, 6, 8, 9, 12, 16, 18, 24, 36, 48, 72, 144])
        self.assertEqual((pairs[0]["x"], pairs[0]["y"]), (1, None))
        self.assertEqual(pairs[1]["reasons"], ["nonintegral_x", "nonintegral_y"])
        self.assertEqual((pairs[1]["x_remainder"], pairs[1]["y_remainder"]), (1, 1))
        self.assertIsNone(pairs[1]["lhs"])
        self.assertIn(r"5\nmid (u+4)", result["proof"])
        self.assertIn(r"2\nmid (v+1)", result["proof"])

    def test_requires_correct_canonical_certificate_and_valid_problem(self):
        for line in (None, "", "F 5 4 5 4 105", "F 5 3 5 4 117",
                     CERTIFICATE + "\n", CERTIFICATE + " extra", " " + CERTIFICATE):
            with self.subTest(line=line), self.assertRaises(ValueError):
                positive_solutions(ROW, line)
        with self.assertRaises(ValueError):
            positive_solutions(dict(ROW, p=False), CERTIFICATE)

    def test_integer_bounds_only(self):
        for value in (True, False, 1.0, "1", None, -1, 0, 1000):
            with self.subTest(value=value), self.assertRaises(ValueError):
                positive_solutions(ROW, CERTIFICATE, min_x=value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                positive_solutions(ROW, CERTIFICATE, min_y=value)

    def test_all_primitive_factors_at_both_constant_limits(self):
        factors = [(a, b) for a in range(2, 10) for b in range(1, a) if gcd(a, b) == 1]
        for a, b in factors:
            for c, d in factors:
                if max(a, c) < 5:
                    continue
                for s, low_x, low_y in ((100, 1, 1), (999-b*d, 3, 2)):
                    row = dict(ROW, p=a*c, q=a*d, r=b*c, s=s)
                    line = f"F {a} {b} {c} {d} {s+b*d}"
                    result = positive_solutions(row, line, low_x, low_y)
                    self.assertEqual(result["solutions"], by_substitution(row, low_x, low_y), line)


if __name__ == "__main__":
    unittest.main()
