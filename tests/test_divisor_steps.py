import unittest

from mtai.divisor_steps import grade, reference


class DivisorSteps(unittest.TestCase):
    def test_reference_and_square_root(self):
        self.assertEqual(reference(16, 3), [[1, 2, 4, 8, 15], [1, 3, 5, 9], [1, 3, 4]])
        for start, steps in ((1, 2), (True, 2), (10, 2.0), (10, 1), (10, 4), (10, 3)):
            with self.subTest(start=start, steps=steps), self.assertRaises(ValueError):
                reference(start, steps)
        with self.assertRaises(ValueError):
            grade(10, 2, "other", "[]", eos=True)
        with self.assertRaises(TypeError):
            grade(10, 2, "direct", "[8,7]", eos=1)

    def test_full_direct_and_explicit(self):
        direct = grade(10, 2, "direct", "[8,7]", eos=True)
        self.assertEqual(direct, dict(lists=None, addition=None, sums=[True, True],
                                      correct_length=True, exact_sums=1, reward=1, points=2))
        explicit = grade(10, 2, "explicit", "[[5,1,2,8], [4,1,2,7]]", eos=True)
        self.assertEqual(explicit, dict(direct, lists=[True, True], addition=[True, True], points=4))

    def test_duplicates_and_accidentally_correct_sums(self):
        result = grade(10, 2, "explicit", "[[1,1,1,5,8],[7]]", eos=True)
        self.assertEqual(result, dict(lists=[False, False], addition=[True, False],
                                      sums=[True, True], correct_length=True, exact_sums=1,
                                      reward=0, points=0))
        zero = grade(10, 2, "explicit", "[[0,8,8],[1,2,4,7]]", eos=True)
        self.assertEqual(zero["addition"], [False, True])
        self.assertEqual(zero["points"], 0)

    def test_checks_follow_true_chain_after_an_error_without_restarting_points(self):
        result = grade(10, 2, "explicit", "[[1,2,5,9],[1,2,4,7]]", eos=True)
        self.assertEqual(result, dict(lists=[True, True], addition=[False, True],
                                      sums=[False, True], correct_length=True, exact_sums=0,
                                      reward=0, points=1))
        direct = grade(10, 2, "direct", "[9,7]", eos=True)
        self.assertEqual(direct["points"], 0)
        self.assertEqual(direct["sums"], [False, True])
        three = grade(16, 3, "explicit", "[[1,2,4,8,15],[1,3,5,9],[1,3,5]]", eos=True)
        self.assertEqual(three["points"], 5)
        self.assertEqual(three["reward"], 0)

    def test_length_errors_retain_diagnostics_only(self):
        for arm, text, sums in (
            ("direct", "[8]", [True, False]),
            ("direct", "[8,7,1]", [True, True]),
            ("explicit", "[[1,2,5,8]]", [True, False]),
            ("explicit", "[[1,2,5,8],[1,2,4,7],[1,1]]", [True, True]),
        ):
            with self.subTest(text=text):
                result = grade(10, 2, arm, text, eos=True)
                self.assertEqual(result["sums"], sums)
                for key in ("correct_length", "exact_sums", "points", "reward"):
                    self.assertFalse(result[key])

    def test_capped_or_malformed_outputs_earn_nothing(self):
        for arm, good, invalid in (
            ("direct", "[8,7]", ["[8,true]", "[8,7.0]", "[8,7] trailing", "[8,-0]",
                                "$[8,7]$", "[[8],[7]]", "[8,7", "[8,NaN]", "{}"]),
            ("explicit", "[[1,2,5,8],[1,2,4,7]]",
             ["[[true,2,5,8],[1,2,4,7]]", "[[1,2,5,8],[]]", "[8,7]", "[[8],null]"]),
        ):
            rejected = grade(10, 2, arm, good, eos=False)
            flags = [False, False] if arm == "explicit" else None
            self.assertEqual(rejected, dict(lists=flags, addition=flags, sums=[False, False],
                                            correct_length=False, exact_sums=0, reward=0, points=0))
            for text in invalid:
                with self.subTest(text=text):
                    self.assertEqual(grade(10, 2, arm, text, eos=True), rejected)
