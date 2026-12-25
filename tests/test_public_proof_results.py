"""Offline checks for the public Proof 001 and Proof 002 summaries."""

import unittest

from scripts.check_proof_results import load, proof001, proof002, recount


class PublicProofResultsTest(unittest.TestCase):
    def test_published_results(self):
        first = proof001(load("001-dev"), load("001-locked"))
        second = proof002(load("002-dev"))
        self.assertIn("step 20 on 100 problems | base 2, adapter 3", first)
        self.assertIn("wins 2, losses 1 | one-sided p=1/2 | no promotion", first)
        self.assertIn("step 140 on 100 problems | base 25, adapter 1", second)
        self.assertIn("wins 0, losses 24 | stop before locked", second)

    def test_impossible_pair_and_inconsistent_margin(self):
        report = load("001-locked")["report"]
        report["algebra/2"]["complete"]["wins"] += 1
        with self.assertRaisesRegex(ValueError, "Impossible paired"):
            recount(report, 100)
        report = load("001-locked")["report"]
        report["level/5"]["complete"]["candidate"] += 1
        with self.assertRaisesRegex(ValueError, "Totals disagree"):
            recount(report, 100)
        with self.assertRaisesRegex(ValueError, "panel size"):
            recount(load("001-locked")["report"], 99)

    def test_wrong_selection_or_missing_checkpoint(self):
        dev = load("002-dev")
        dev["step"] = 280
        with self.assertRaisesRegex(ValueError, "Selected checkpoint"):
            proof002(dev)
        del dev["reports"]["140"]
        with self.assertRaisesRegex(ValueError, "schedule"):
            proof002(dev)

    def test_wrong_probability_or_decision(self):
        for field, value in (("paired_p", "1/4"), ("p_value", 0.25), ("eligible", True)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                proof001(load("001-dev"), {**load("001-locked"), field: value})
        dev = load("002-dev")
        dev["proceed"] = True
        with self.assertRaisesRegex(ValueError, "development decision"):
            proof002(dev)
