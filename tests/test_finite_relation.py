import unittest

from mtai.finite_relation import check_relation


def spec(domains, constraints, target=None):
    return dict(domains=domains, constraints=constraints,
                mode="count" if target is None else "value", target=target)


class FiniteRelationTests(unittest.TestCase):
    def test_signed_value_follows_from_givens_for_every_feasible_pair(self):
        inputs = spec({"x": [-3, 3], "y": [0, 6]},
                      ["x + y == 3", "x % 2 == 1"], "-(x + y) + (x - 1) % 2")
        self.assertEqual(check_relation(inputs, "t = -3")["status"], "verified")

    def test_one_matching_assignment_is_insufficient(self):
        inputs = spec({"x": [-2, 2]}, ["x * x == 4"], "x")
        for claim in (-2, 2):
            with self.subTest(claim=claim):
                result = check_relation(inputs, f"t = {claim}")
                self.assertEqual(result["status"], "refuted")
                self.assertEqual(result["witness"], {"x": -claim})

    def test_count_distinct_assignments_and_report_actual_count(self):
        inputs = spec({"x": [1, 5], "y": [1, 5]}, ["x < y", "x != 3"])
        # Ten increasing pairs, excluding (3, 4) and (3, 5).
        self.assertEqual(check_relation(inputs, "t = 8")["status"], "verified")
        result = check_relation(inputs, "t = 10")
        self.assertEqual(result["status"], "refuted")
        self.assertEqual(result["feasible"], 8)

    def test_inconsistent_givens_cannot_verify_even_a_zero_count(self):
        for target in ("x", None):
            inputs = spec({"x": [0, 3]}, ["x >= 2", "x <= 1"], target)
            self.assertEqual(check_relation(inputs, "t = 0")["status"], "unknown")

    def test_inclusive_limits_and_unconstrained_domains(self):
        inputs = spec({"x": [-10000, 9999], "y": [-2, 2]}, [])
        self.assertEqual(check_relation(inputs, "t = 100000")["status"], "verified")
        signed = spec({"x": [10000, 10000]}, [], "-x * 10000")
        self.assertEqual(check_relation(signed, "t = -100000000")["status"], "verified")

    def test_malformed_claims_never_reach_a_verdict(self):
        inputs = spec({"x": [3, 3]}, [], "x")
        for claim in (None, True, 3, "", "3", "x = 3", "t == 3", "t = 03",
                      "t = 3.0", "t = 1 + 2", "t = 3 because...", "t = 1000000000"):
            with self.subTest(claim=claim):
                self.assertEqual(check_relation(inputs, claim)["status"], "unknown")

    def test_reject_invalid_or_excessive_domains(self):
        for domains in ({}, {"t": [0, 2]}, {"xy": [1, 2]}, {"X": [1, 2]},
                        {"x": [2, 1]}, {"x": [True, 3]}, {"x": [0, 2.0]},
                        {"x": [-10001, 1]}, {"x": [0, 10000], "y": [1, 10]},
                        {c: [0, 0] for c in "abcdef"}):
            with self.subTest(domains=domains), self.assertRaises(ValueError):
                check_relation(spec(domains, []), "t = 1")

    def test_specification_must_be_complete_and_unambiguous(self):
        inputs = spec({"x": [1, 2]}, [], "x")
        for invalid in (dict(inputs, mode="unknown"), dict(inputs, mode="count"),
                        dict(inputs, target=None), dict(inputs, key=1),
                        dict(inputs, constraints=["x > 0"] * 13),
                        {k: v for k, v in inputs.items() if k != "target"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                check_relation(invalid, "t = 1")

    def test_only_integer_arithmetic_and_single_comparisons(self):
        domains = {"x": [1, 4]}
        for target in ("y", "t", "True", "2.5", "x + 10001", "abs(x)", "x ** 2",
                       "x / 2", "x // 2", "x % 0", "x % -2", "x % x", "x == 3"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                check_relation(spec(domains, [], target), "t = 1")
        for condition in ("x", "x = 2", "0 < x < 4", "x > 0 and x < 4", "y > 1"):
            with self.subTest(condition=condition), self.assertRaises(ValueError):
                check_relation(spec(domains, [condition]), "t = 1")
