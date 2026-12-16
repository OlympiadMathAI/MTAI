"""Proof mutations plus independent enumeration of the original equation."""

import json
from math import gcd
import unittest

from mtai.factor_proof import grade, messages, solution


ROW = dict(id="opaque-id", p=6, q=2, r=3, s=9, L=1, M=1, alternate=False)
PROOF = "F 2 1 3 1 10\n1 10 -\n2 5 -\n5 2 3 1\n10 1 -"
BOUNDED = dict(ROW, p=2, q=0, r=1, s=15, L=2, M=2)
TARGET = "F 2 1 1 0 15\n1 15 -\n3 5 2 5\n5 3 3 3\n15 1 -"


class FactorProofTests(unittest.TestCase):
    def test_prompt_rearrangement_and_target(self):
        alt = dict(ROW, alternate=True)
        system, question = messages(ROW)
        self.assertEqual((system["role"], question["role"]), ("system", "user"))
        self.assertIn("F 1 0 1 0 4\n1 4 -\n2 2 2 2\n4 1 4 1", system["content"])
        self.assertIn("6*x*y - 2*x - 3*y = 9", question["content"])
        self.assertIn("9 + 3*y + 2*x = 6*x*y", messages(alt)[1]["content"])
        self.assertEqual(messages(ROW), messages(dict(ROW, id="another", label="bogus", answer=8)))
        self.assertEqual(solution(ROW), PROOF)
        self.assertEqual(solution(alt), PROOF)
        self.assertEqual(grade(alt, PROOF, eos=True), dict(valid=True, reason="ok", format_ok=True,
                         factor_ok=True, exhaustive=True, classification_ok=True))
        self.assertTrue(grade(ROW, " \n" + PROOF.replace(" ", "\t").replace("\n", "\r\n") + " ", True)["valid"])

    def test_bounds_apply_to_coordinates_not_factors(self):
        self.assertEqual(solution(BOUNDED), TARGET)
        self.assertTrue(grade(BOUNDED, TARGET, True)["valid"])
        for bounds in (dict(L=1), dict(M=1), dict(L=3), dict(M=4), dict(L=999, M=999)):
            row = dict(BOUNDED, **bounds)
            with self.subTest(bounds=bounds):
                self.assertTrue(grade(row, solution(row), True)["valid"])
                self.assertEqual(grade(row, TARGET, True)["reason"], "classification")
        empty = dict(ROW, M=2)
        self.assertTrue(grade(empty, PROOF.replace("5 2 3 1", "5 2 -"), True)["valid"])

    def test_algebra_and_positivity(self):
        for header in ("F 2 1 3 1 9", "F 2 1 3 0 10", "F 3 1 2 1 10",
                       "F 0 1 3 1 10", "F -2 -1 -3 -1 10", "F 2 2 3 1 10"):
            with self.subTest(header=header):
                result = grade(ROW, header + PROOF[PROOF.index("\n"):], True)
                self.assertTrue(result["format_ok"])
                self.assertFalse(result["factor_ok"])
                self.assertEqual(result["reason"], "factor")

    def test_exact_coverage_is_independent_of_classification(self):
        header, a, b, c, d = PROOF.splitlines()
        for body in ([a,b,d], [a,a,b,c,d], [a,b,b,d], [a,c,b,d], [a,b,c]):
            with self.subTest(body=body):
                result = grade(ROW, "\n".join([header]+body), True)
                self.assertEqual(result["reason"], "coverage")
                self.assertFalse(result["exhaustive"])
                self.assertTrue(result["classification_ok"])
                self.assertFalse(result["valid"])
        for wrong in ("0 10 -", "-1 -10 -", "1 9 -", "2 6 -"):
            result = grade(ROW, PROOF.replace(a, wrong), True)
            self.assertFalse(result["exhaustive"] or result["classification_ok"])

    def test_false_rejections_and_substitutions(self):
        for original, replacement in (("1 15 -", "1 15 1 15"), ("15 1 -", "15 1 8 1"),
                                      ("3 5 2 5", "3 5 3 3"), ("3 5 2 5", "3 5 -"),
                                      ("3 5 2 5", "3 5 0 -2"), ("3 5 2 5", "3 5 3 5")):
            with self.subTest(replacement=replacement):
                result = grade(BOUNDED, TARGET.replace(original, replacement), True)
                self.assertTrue(result["exhaustive"])
                self.assertFalse(result["classification_ok"])
                self.assertEqual(result["reason"], "classification")
        self.assertFalse(grade(ROW, PROOF.replace("1 10 -", "1 10 1 3"), True)["valid"])

    def test_malformed_capped_and_oversized(self):
        for text in (None, 123, "", "F 2 1 3 1 10", PROOF + "\nDone", PROOF + "\n" + PROOF,
                     PROOF.replace("F", "f"), PROOF.replace("1 10 -", "1 10 --"),
                     PROOF.replace("2 5 -", "2 5"), PROOF.replace("3 1", "03 1"),
                     PROOF.replace("1", "\u0661"), PROOF.replace("2", "2**1"),
                     PROOF.replace("-", "1/2"), PROOF.replace("10", "9"*5000),
                     PROOF.replace("10", "9999999"), PROOF.replace("F", "__import__('os')"),
                     PROOF.replace(" ", "\x00"), PROOF.replace("\n", "\n\n")):
            with self.subTest(sample=str(text)[:40]):
                result = grade(ROW, text, True)
                self.assertEqual(result["reason"], "format")
                self.assertFalse(result["format_ok"] or result["valid"])
        self.assertEqual(grade(ROW, PROOF, False)["reason"], "no_eos")
        self.assertFalse(grade(ROW, PROOF, False)["valid"])
        with self.assertRaises(TypeError):
            grade(ROW, PROOF, 1)

    def test_invalid_problem_records(self):
        for edit in (dict(id=1), dict(L=True), dict(alternate=0), dict(p=0), dict(q=6),
                     dict(q=0, r=0), dict(r=1), dict(s=0), dict(p=5, q=0, r=1),
                     dict(p=4, q=0, r=2), dict(p=2, q=0, r=1, s=1), dict(s=101),
                     dict(s=99), dict(s=10**5000)):
            with self.subTest(fields=list(edit)):
                for fn in (messages, solution, lambda r: grade(r, PROOF, True)):
                    with self.assertRaises(ValueError):
                        fn(dict(ROW, **edit))

    def test_all_primitive_scalings_against_brute_force(self):
        factors = [(a,b) for a in range(1,5) for b in range(a) if gcd(a,b) == 1]
        for a,b in factors:
            for c,d in factors:
                if not (b or d):
                    continue
                for n in (11, 24, 49, 97):
                    p, q, r, s = a*c, a*d, b*c, n-b*d
                    low_x, low_y = b, d+1
                    row = dict(ROW, p=p, q=q, r=r, s=s, L=low_x, M=low_y)
                    # ax-b >= x and cy-d >= y, so neither coordinate can exceed n.
                    expected = {(x, y) for x in range(max(1, low_x), n+1) for y in range(low_y, n+1)
                                if p*x*y-q*x-r*y == s}
                    proof = solution(row)
                    header, *body = proof.splitlines()
                    self.assertEqual(header, f"F {a} {b} {c} {d} {n}")
                    actual = [tuple(map(int, line.split()[2:])) for line in body if not line.endswith("-")]
                    self.assertCountEqual(actual, expected)
                    result = grade(row, proof, True)
                    self.assertTrue(json.loads(json.dumps(result))["valid"])


if __name__ == "__main__":
    unittest.main()
