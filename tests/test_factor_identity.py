"""Mutation and complete coefficient-family checks for primitive product identities."""

from math import gcd
import unittest

from mtai.factor_identity import grade, messages, solution


ROW = dict(id="opaque-id", p=15, q=5, r=6, s=123, alternate=False)
TARGET = "F 5 2 3 1 125"


class FactorIdentityTests(unittest.TestCase):
    def test_prompt_hides_metadata_and_preserves_orientation(self):
        alternate = dict(ROW, alternate=True)
        system, user = messages(ROW)
        self.assertEqual((system["role"], user["role"]), ("system", "user"))
        self.assertEqual(system["content"].count("->"), 1)
        self.assertIn("6*x*y - 4*x - 3*y = 33 -> F 2 1 3 2 35", system["content"])
        self.assertIn("15*x*y - 5*x - 6*y = 123", user["content"])
        self.assertIn("123 + 6*y + 5*x = 15*x*y", messages(alternate)[1]["content"])
        self.assertEqual(messages(ROW), messages(dict(ROW, id="other", answer="invalid", N=123)))
        self.assertNotIn(TARGET, str(messages(ROW)))
        self.assertEqual(solution(ROW), TARGET)
        self.assertEqual(solution(alternate), TARGET)
        self.assertEqual(grade(alternate, TARGET, True), dict(
            valid=True, format_ok=True, coefficients_ok=True, product_ok=True, reason="ok"))

    def test_every_primitive_coefficient_choice(self):
        primitive = [(a,b) for a in range(2,10) for b in range(1,a) if gcd(a,b) == 1]
        for a,b in primitive:
            for c,d in primitive:
                if max(a,c) < 5:
                    continue
                for s in (100, 999-b*d):
                    row = dict(ROW, p=a*c, q=a*d, r=b*c, s=s)
                    text = f"F {a} {b} {c} {d} {s+b*d}"
                    self.assertEqual(solution(row), text)
                    self.assertTrue(grade(row, text, True)["valid"])
                    self.assertEqual(grade(row, text.rsplit(" ",1)[0]+f" {s}", True)["reason"], "product")

    def test_coefficient_and_product_scores_are_independent(self):
        for text in ("F 3 1 5 2 125", "F 5 1 3 1 125", "F 5 2 3 2 125",
                     "F 5 2 4 1 125", "F 6 2 3 1 125", "F 5 5 3 1 125"):
            with self.subTest(text=text):
                self.assertEqual(grade(ROW, text, True), dict(
                    valid=False, format_ok=True, coefficients_ok=False, product_ok=True, reason="coefficients"))
        for n in (123, 124, 126, 1000):
            self.assertEqual(grade(ROW, f"F 5 2 3 1 {n}", True), dict(
                valid=False, format_ok=True, coefficients_ok=True, product_ok=False, reason="product"))
        # Internally consistent with the proposed shifts, but not with the equation.
        self.assertEqual(grade(ROW, "F 5 1 3 1 124", True), dict(
            valid=False, format_ok=True, coefficients_ok=False, product_ok=False, reason="coefficients"))

    def test_strict_completed_decimal_line(self):
        self.assertTrue(grade(ROW, "\tF 5 2\t3 1 125  \r\n", eos=True)["valid"])
        for text in (None, 10, "", "F 5 2 3 1", TARGET+" 1", "answer "+TARGET, TARGET+"\nDone",
                     TARGET+"\n"+TARGET, TARGET+"\n\n", TARGET.replace(" ", "\n", 1),
                     "f 5 2 3 1 125", "F 5 0 3 1 125", "F 5 02 3 1 125", "F +5 2 3 1 125",
                     "F 5 -2 3 1 125", "F 5 2 3 1 0125", "F 5 2 3 1 125.0", "F 5 2 3 1 5**3",
                     "F 5 2 3 1 \u0661\u0662\u0665", "F 5 2 3 1 "+"9"*8000):
            with self.subTest(sample=str(text)[:32]):
                self.assertEqual(grade(ROW, text, True), dict(
                    valid=False, format_ok=False, coefficients_ok=False, product_ok=False, reason="format"))
        self.assertEqual(grade(ROW, TARGET, False), dict(
            valid=False, format_ok=False, coefficients_ok=False, product_ok=False, reason="no_eos"))
        with self.assertRaises(TypeError):
            grade(ROW, TARGET, 1)

    def test_out_of_family_or_malformed_problem(self):
        for edit in (dict(id=""), dict(id=1), dict(alternate=0), dict(s=99), dict(s=998),
                     dict(q=0), dict(r=-1), dict(q=True), dict(p=0), dict(p=1.5),
                     dict(p=12, q=3, r=4),  # primitive but both slopes below five
                     dict(p=18, q=6, r=6),  # nonprimitive first factor
                     dict(p=20, q=10, r=2),  # primitive slope above nine
                     dict(p=10**5000)):
            row = dict(ROW, **edit)
            for fn in (messages, solution, lambda r:grade(r,TARGET,True)):
                with self.assertRaises(ValueError):
                    fn(row)


if __name__ == "__main__":
    unittest.main()
