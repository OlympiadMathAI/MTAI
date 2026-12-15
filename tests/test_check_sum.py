from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import unittest

from mtai.__main__ import main
from mtai.arithmetic import check_sum


class CheckSumTests(unittest.TestCase):
    def test_compute_signed_running_totals_exactly(self):
        n = 2**60
        result = check_sum([n, 1, -n, -1])
        self.assertEqual(result["status"], "computed")
        self.assertEqual(result["running_totals"], [n + 1, 1, 0])
        self.assertEqual(result["sum"], 0)
        for field in ("first_error", "addition_correct", "final_correct"):
            self.assertIsNone(result[field])

    def test_check_only_the_final_total(self):
        for total, matches in ((0, True), (1, False)):
            with self.subTest(total=total):
                result = check_sum([-2, 2], total=total)
                self.assertEqual(result["status"], "match" if matches else "mismatch")
                self.assertIs(result["final_correct"], matches)
                self.assertIsNone(result["addition_correct"])
                self.assertIsNone(result["first_error"])

    def test_correct_final_does_not_hide_a_wrong_step(self):
        result = check_sum([1, 2, 5], totals=[4, 8])
        self.assertEqual(result["status"], "mismatch")
        self.assertEqual(result["first_error"], 1)
        self.assertIs(result["final_correct"], True)
        self.assertEqual(result["addition_correct"], [False, False])

    def test_later_addition_can_be_correct_after_an_error(self):
        result = check_sum([1, 2, 5, -3], totals=[3, 9, 6])
        self.assertEqual(result["running_totals"], [3, 8, 5])
        self.assertEqual(result["status"], "mismatch")
        self.assertEqual(result["first_error"], 2)
        self.assertIs(result["final_correct"], False)
        self.assertEqual(result["addition_correct"], [True, False, True])

    def test_reject_invalid_inputs(self):
        for terms in ([], [1], [1, False], [1, 2.0]):
            with self.subTest(terms=terms), self.assertRaises(ValueError):
                check_sum(terms)
        for claim in ({"total": True}, {"total": 8.0}, {"totals": []}, {"totals": [3]},
                      {"totals": [1, 3, 8]}, {"totals": [3, True]}, {"totals": [3.0, 8]},
                      {"total": 8, "totals": [3, 8]}):
            with self.subTest(claim=claim), self.assertRaises(ValueError):
                check_sum([1, 2, 5], **claim)

    def test_cli_json_and_exit_codes(self):
        args = ["check-sum", "--terms", "1", "2", "5"]
        for claim, expected, status in (
            ([], 0, "computed"),
            (["--totals", "3", "8"], 0, "match"),
            (["--total", "9"], 1, "mismatch"),
            (["--totals", "4", "8"], 1, "mismatch"),
        ):
            with self.subTest(claim=claim), redirect_stdout(StringIO()) as output:
                self.assertEqual(main(args + claim), expected)
                result = json.loads(output.getvalue())
                self.assertEqual(result["status"], status)
                self.assertEqual(result["sum"], 8)
        with redirect_stderr(StringIO()):
            self.assertEqual(main(args + ["--totals", "3"]), 2)
