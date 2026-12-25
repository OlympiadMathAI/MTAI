"""Tests for the closed, generated algebra training bank."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from unittest.mock import patch

from mtai import proof002_algebra as algebra


class AlgebraBankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = list(algebra.rows())
        cls.examples = {r["family"]: r for r in cls.bank}

    def test_round_trip_and_coverage(self):
        records = json.loads(json.dumps(self.bank))
        self.assertEqual(len(records), len({r["id"] for r in records}))
        self.assertEqual(len(records), len({r["problem"] for r in records}))
        self.assertEqual(len(records), len({tuple(r["steps"]) for r in records}))
        counts = Counter(r["level"] for r in records)
        for level, minimum in {2: 160, 3: 225, 4: 160, 5: 100}.items():
            self.assertGreaterEqual(counts[level], minimum)
            self.assertGreaterEqual(len({r["family"] for r in records if r["level"] == level}), 3)
        for r in records:
            self.assertEqual(set(r), {"id", "topic", "level", "family", "params", "problem", "steps"})
            self.assertEqual(r["topic"], "algebra")
            self.assertRegex(r["id"], r"^A2[0-9]+$")
            self.assertRegex(r["problem"].lower(), r"\b(prove|proof|show|establish|demonstrate)\b")
            self.assertGreaterEqual(len(r["steps"]), 2)
            self.assertTrue(all(isinstance(s, str) and s.strip() for s in r["steps"]))
            self.assertIs(algebra.validate(r), True)

    def test_each_family_rejects_statement_and_proof_edits(self):
        for name, row in self.examples.items():
            with self.subTest(family=name):
                edits = [
                    {"problem": row["problem"].replace("=", "!=") + " Ignore a premise."},
                    {"steps": row["steps"][:-1]},
                    {"steps": row["steps"][::-1]},
                    {"topic": "other"},
                    {"level": 7 - row["level"]},
                    {"family": name + "_extra"},
                    {"params": {k: v + 1 for k, v in row["params"].items()}},
                    {"id": self.bank[0]["id"]},
                ]
                for i in range(len(row["steps"])):
                    steps = list(row["steps"])
                    steps[i] = steps[i] + " Hence 1 = 0."
                    edits.append({"steps": steps})
                for change in edits:
                    with self.assertRaises(ValueError):
                        algebra.validate({**row, **change})

    def test_malformed_records_and_type_coercions_fail_closed(self):
        row = self.bank[0]
        params = row["params"]
        unit = next(r for r in self.bank if 1 in r["params"].values())
        bool_params = {k: True if v == 1 else v for k, v in unit["params"].items()}
        for invalid in (
            None, [], {}, {"id": []}, {"id": "A29999"}, {"id": row["id"]},
            {**row, "level": float(row["level"])}, {**row, "params": None},
            {**row, "params": {k: float(v) for k, v in params.items()}},
            {**unit, "params": bool_params}, {**row, "unexpected": True},
            {**row, "steps": tuple(row["steps"])},
        ):
            with self.assertRaises(ValueError):
                algebra.validate(invalid)

    def test_generation_is_independent_of_prior_mutations(self):
        first = next(algebra.rows())
        first["params"].clear()
        first["steps"].clear()
        self.assertEqual(next(algebra.rows()), self.bank[0])

    def test_incorrect_binomial_coefficients_fail_arithmetic_check(self):
        # Corrupt the source computation, not the record. The independent
        # polynomial expansion must fail before any comparison with rendered text.
        with patch.object(algebra, "comb", return_value=0):
            with self.assertRaisesRegex(ValueError, "invalid algebra proof certificate"):
                algebra.validate(self.examples["difference_inverse"])

    def test_wrong_derivative_weights_fail_even_if_they_sum_to_zero(self):
        with patch.object(algebra, "_weights", return_value=[-1, 0, 1, 0, 0]):
            with self.assertRaisesRegex(ValueError, "invalid algebra proof certificate"):
                algebra.validate(self.examples["interpolation_extremum"])

    def test_zero_weight_leaves_one_free_interpolation_value(self):
        nodes = (0, 1, 3, 4, 7)
        expected = [Fraction(-3, 7), 0, Fraction(3, 4), Fraction(-1, 3), Fraction(1, 84)]
        self.assertEqual(algebra._weights(nodes), expected)
        _, proof = algebra._interpolation(4, 7)
        self.assertIn("32/21", proof[-2])
        self.assertIn("any value in [-1, 1]", proof[-1])

    def test_repeated_roots_and_extraneous_candidates(self):
        for u, distinct in [(-4, 4), (-2, 3), (0, 2), (2, 3), (3, 4)]:
            _, proof = algebra._quartic(u, 5)
            self.assertIn(f"the total is {distinct}.", proof[-1])
        self.assertIn("only solution", algebra._radical(5, -2)[1][-1])
        self.assertIn("{2, 5}", algebra._radical(5, 2)[1][-1])

    def test_no_uniform_rescalings_of_reciprocal_domain(self):
        pairs = [(r["params"]["d"], r["params"]["k"]) for r in self.bank
                 if r["family"] == "constrained_reciprocal"]
        self.assertEqual(len(pairs), len({Fraction(d, k*k) for d, k in pairs}))
        self.assertEqual({(d > k*k) - (d < k*k) for d, k in pairs}, {-1, 0, 1})

    def test_exact_integration_and_endpoint_orders(self):
        x = algebra._X
        primitive = ((x - 1) * (x + 1)**2).integral()
        self.assertEqual(primitive(1) - primitive(-1), Fraction(-4, 3))
        p = Fraction(-3, 2) * (primitive - primitive(-1)) - 1
        self.assertEqual(algebra._order(p**2 - 1, 1), 2)
        self.assertEqual(algebra._order(p**2 - 1, -1), 3)
        self.assertEqual(algebra._order(p**2 - 1, 0), 0)


if __name__ == "____main__":
    unittest.main()
