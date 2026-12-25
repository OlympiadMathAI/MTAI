"""Regression and fault-injection tests for the number theory certificates."""

import json
import unittest
from collections import Counter
from unittest.mock import patch

from mtai import proof002_number as bank


class NumberTheoryBankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = list(bank.rows())
        cls.sample = {row["family"]: row for row in cls.examples}

    def test_inventory_and_round_trip(self):
        rows = self.examples
        self.assertEqual(Counter(r["level"] for r in rows), {2: 180, 3: 240, 4: 180, 5: 120})
        self.assertEqual(
            Counter(r["level"] for r in self.sample.values()), dict.fromkeys(range(2, 6), 4)
        )
        for key in ("id", "problem"):
            self.assertEqual(len({r[key] for r in rows}), len(rows))
        for row in json.loads(json.dumps(rows)):
            with self.subTest(uid=row["id"]):
                self.assertEqual(row["topic"], "number_theory")
                self.assertTrue(row["id"].startswith("N2"))
                self.assertRegex(row["problem"].lower(), r"\b(prove|show)\b")
                self.assertGreaterEqual(len(row["steps"]), 4)
                self.assertTrue(bank.validate(row))

    def test_returns_fresh_values(self):
        row = next(bank.rows())
        row["steps"].clear()
        row["params"].clear()
        self.assertEqual(next(bank.rows()), self.examples[0])

    def test_invalid_schema_and_labels(self):
        row = self.examples[0]
        for bad in (None, [], {}, {**row, "id": []}, {**row, "id": "N2invalid"},
                    {**row, "id": self.examples[1]["id"]}, {**row, "level": 2.0},
                    {**row, "steps": tuple(row["steps"])}, {**row, "params": []},
                    {**row, "topic": "algebra"}, {**row, "unexpected": 0}):
            with self.assertRaises(ValueError):
                bank.validate(bad)

    def test_mutations_in_every_family(self):
        for family, row in self.sample.items():
            params = row["params"]
            key = next(iter(params))
            with self.subTest(family=family):
                for mutation in (
                    {"params": {**params, key: float(params[key])}},
                    {"params": {**params, key: 0}},
                    {"params": {**params, key: True}},
                    {"params": {**params, key: params[key] + 1}},
                    {"problem": row["problem"].replace(" ", "  ", 1)},
                    {"family": family + "_other"},
                    {"level": 2 if row["level"] != 2 else 3},
                    {"steps": row["steps"][:-1]},
                    {"steps": row["steps"][::-1]},
                ):
                    with self.assertRaises(ValueError):
                        bank.validate({**row, **mutation})
                for i in range(len(row["steps"])):
                    steps = row["steps"].copy()
                    steps[i] += " Therefore 2 = 3."
                    with self.assertRaises(ValueError):
                        bank.validate({**row, "steps": steps})

    def test_wrong_intermediate_arithmetic_fails_before_rendering(self):
        # These exercise the independent checks even when there is no row
        # against which to compare a rendered question or solution.
        with patch.object(bank, "_divisors", return_value=[1, 45]):
            with self.assertRaises(ValueError):
                bank._gap(45)
        with patch.object(bank, "_cycle", return_value=[1, 1, 0]):
            with self.assertRaises(ValueError):
                bank._recurrence(1, 1, 7, 1, 50)
        with patch.object(bank, "_quadratic_solutions", return_value=[]):
            with self.assertRaises(ValueError):
                bank._descent(5, 2, 3, 2)
        with patch.object(bank, "_seeds", return_value=(2, [-11, 4], [(2, 2)])):
            with self.assertRaises(ValueError):
                bank._vieta(3, 4)
        with patch.object(bank, "_local_sum", return_value=([1], 2)):
            with self.assertRaises(ValueError):
                bank._weighted_gcd(2, 3, 1, 2)

    def test_boundary_cases(self):
        # The complementary factor may equal the first, a partial block may
        # be empty, and a double root must occur just once in the seed set.
        _, steps = bank._fractions(2, 5)
        self.assertIn("(5, 5)", steps[-1])
        _, steps = bank._recurrence(1, 1, 3, 1, 15)
        self.assertIn("offsets below 0", steps[-1])
        self.assertEqual(bank._seeds(3, 5), (2, [-15, 0], [(2, 3)]))
        self.assertEqual(bank._seeds(3, 4)[-1], [(2, 2), (2, 4)])


if __name__ == "__main__":
    unittest.main()
