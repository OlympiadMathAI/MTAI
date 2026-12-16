import os
from pathlib import Path
import tempfile
import unittest

from mtai.identity_lean import render_solution_set
from mtai.lean_verifier import render_source, verify_proof


ROW = dict(id="example", p=35, q=15, r=14, s=306, alternate=False)
FACTORS = "F 5 2 7 3 312"
PAIRS = [[2, 6], [16, 1]]


class IdentityLeanTests(unittest.TestCase):
    def test_checked_equation_and_inclusive_bounds(self):
        statement, proof = render_solution_set(ROW, FACTORS, 2, 1, list(reversed(PAIRS)))
        self.assertEqual(statement, "∀ x y : Nat, (2 ≤ x ∧ 1 ≤ y ∧ 35*x*y = 306 + 15*x + 14*y) ↔ "
                                    "(x,y) ∈ ([(2,6), (16,1)] : List (Nat × Nat))")
        self.assertIn("decide +kernel", render_source(statement, proof))
        self.assertNotIn("native_decide", proof)

    def test_bad_inputs_rejected_before_rendering(self):
        for bad in (None, [None], [[1]], [[1, 0]], [[1, 313]], [[True, 1]], PAIRS * 2, [[1, "x"]]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                render_solution_set(ROW, FACTORS, 1, 1, bad)
        for cert in ("F 5 2 7 3 306", "F 5 2 7 3 312\n#eval 2", None):
            with self.assertRaises(ValueError):
                render_solution_set(ROW, cert, 1, 1, PAIRS)
        for bound in (0, 1000, False, 2.0, "1"):
            with self.assertRaises(ValueError):
                render_solution_set(ROW, FACTORS, 1, bound, PAIRS)
        with self.assertRaises(ValueError):
            render_solution_set(dict(ROW, q=14, r=15), FACTORS, 1, 1, PAIRS)


@unittest.skipUnless(os.getenv("MTAI_RUN_LEAN_INTEGRATION") == "1", "Needs the pinned Lean 4 compiler")
class IdentityKernelTests(unittest.TestCase):
    def test_complete_incomplete_and_incorrect_lists(self):
        fixtures = [
            (1, 1, PAIRS, "verified"),
            (1, 1, PAIRS[:1], "rejected"),
            (1, 2, PAIRS, "rejected"),
            (1, 2, PAIRS[:1], "verified"),
            (3, 2, [], "verified"),
        ]
        with tempfile.TemporaryDirectory() as root:
            for x, y, pairs, expected in fixtures:
                with self.subTest(bounds=(x, y), pairs=pairs):
                    statement, proof = render_solution_set(ROW, FACTORS, x, y, pairs)
                    result = verify_proof(statement, proof, work_dir=Path(root), timeout_seconds=90)
                    self.assertEqual(result["status"], expected, result["diagnostics"])
                    if expected == "rejected":
                        self.assertNotEqual(result.get("returncode", 0), 0, result["diagnostics"])
