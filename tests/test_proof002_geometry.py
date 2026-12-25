"""Certificate, shape diversity and tampering checks for Proof 002 geometry."""

import json
import re
import unittest
from collections import Counter
from fractions import Fraction
from math import gcd
from unittest.mock import patch

from mtai import proof002_geometry as geometry


class GeometryBankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = list(geometry.rows())
        cls.examples = {r["family"]: r for r in cls.bank}

    def test_inventory_and_json(self):
        self.assertEqual(Counter(r["level"] for r in self.bank), {2: 192, 3: 280, 4: 192, 5: 128})
        self.assertEqual(Counter(r["level"] for r in self.examples.values()), {2: 4, 3: 5, 4: 4, 5: 4})
        for key in ("id", "problem"):
            self.assertEqual(len({r[key] for r in self.bank}), len(self.bank))
        self.assertEqual(self.bank, list(geometry.rows()))
        restored = json.loads(json.dumps(self.bank, sort_keys=True, allow_nan=False))
        for row in restored:
            with self.subTest(row=row["id"]):
                self.assertTrue(geometry.validate(row))
                self.assertEqual(row["topic"], "geometry")
                self.assertTrue(row["id"].startswith("G2"))
                self.assertRegex(row["problem"], re.compile(r"\b(proof|prove|show|establish|demonstrate)\b", re.I))
                self.assertGreaterEqual(len(row["steps"]), 4)
                self.assertTrue(all(step.strip() for step in row["steps"]))

    def test_shapes_are_not_scaled_copies(self):
        primitive = {"altitude", "trapezoid", "bisector-chord", "tangent-cut", "gap-circle"}
        seen = set()
        for row in self.bank:
            f, p = row["family"], row["params"]
            if f in primitive:
                self.assertEqual(gcd(p["p"], p["q"]), 1)
                shape = Fraction(p["p"], p["q"])
            elif "c" in p:
                self.assertEqual(gcd(p["a"], p["b"], p["c"]), 1)
                self.assertLess(p["c"], p["a"]+p["b"])
                shape = (Fraction(p["a"], p["c"]), Fraction(p["b"], p["c"]))
            elif f == "simson":
                m, n = p["m"], p["n"]
                shape = Fraction(2*m*n, m*m-2*n*n)
            else:
                # Other families already fix one length or one part of every ratio.
                shape = tuple(sorted(p.items()))
            self.assertNotIn((f, shape), seen)
            seen.add((f, shape))

    def test_text_and_label_mutations(self):
        for f, row in self.examples.items():
            with self.subTest(family=f):
                for key, value in (
                    ("problem", row["problem"]+" Assume tangency."),
                    ("topic", "algebra"), ("level", row["level"]+1), ("level", float(row["level"])),
                    ("family", "unknown"), ("id", "G2-fake"), ("extra", True),
                    ("steps", row["steps"][1:]), ("steps", row["steps"][::-1]),
                ):
                    with self.assertRaises(ValueError):
                        geometry.validate({**row, key: value})
                for i in range(len(row["steps"])):
                    altered = list(row["steps"])
                    altered[i] += " Equality is impossible."
                    with self.assertRaises(ValueError):
                        geometry.validate({**row, "steps": altered})

    def test_parameter_mutations(self):
        for f, row in self.examples.items():
            p = row["params"]
            with self.subTest(family=f):
                for invalid in ([], None, {}, {**p, "unknown": 3}):
                    with self.assertRaises(ValueError):
                        geometry.validate({**row, "params": invalid})
                for key, n in p.items():
                    for value in (0, -1, 10**20, str(n), float(n), True, None, []):
                        with self.assertRaises(ValueError):
                            geometry.validate({**row, "params": {**p, key: value}})
        for invalid in (None, [], {}, {"family": []}):
            with self.assertRaises(ValueError):
                geometry.validate(invalid)

    def test_certificates_run_even_with_original_text(self):
        # The rendered steps do not depend on this center helper. Substituting
        # a false geometric witness must still invalidate the unmodified row.
        with patch.object(geometry, "_center", return_value=geometry._Point(1, 1)):
            for family in ("secants", "simson", "minimum-perimeter"):
                with self.subTest(family=family), self.assertRaises(ValueError):
                    geometry.validate(self.examples[family])
        with patch.object(geometry, "_area", return_value=1):
            for family in ("band", "crossed", "central", "orthic"):
                with self.subTest(family=family), self.assertRaises(ValueError):
                    geometry.validate(self.examples[family])

    def test_order_and_boundary_cases(self):
        signs = {"reflection": set(), "tangent-cut": set()}
        for row in self.bank:
            family, params = row["family"], row["params"]
            if family not in signs:
                continue
            p, q = params["p"], params["q"]
            signs[family].add((p > q)-(p < q))
            if family == "reflection":
                optimum = min(3, Fraction(q+5*p, q+p))
                self.assertIn(f"OP = {optimum}.", row["steps"][-1])
            else:
                length = Fraction(p**3, abs(p*p-q*q))
                self.assertIn("T,C,A" if p > q else "T,A,C", row["steps"][-2])
                self.assertTrue(row["steps"][-1].endswith(f"= {length}."))
        self.assertEqual(signs, {"reflection": {-1, 0, 1}, "tangent-cut": {-1, 1}})


if __name__ == "__main__":
    unittest.main()
