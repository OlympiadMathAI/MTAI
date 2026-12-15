import unittest

from mtai.finite_checks import check, reference


class FiniteCheckTests(unittest.TestCase):
    def test_iteration_checks_every_value_and_exact_length(self):
        self.assertEqual(reference("iterate", (10, 2)), [8, 7])
        self.assertEqual(check("iterate", (10, 2), "[8,7]")["verdict"], "pass")
        for text in ("[8]", "[8,7,1]", "[10,8,7]", "[9,7]"):
            with self.subTest(text=text):
                result = check("iterate", (10, 2), text)
                self.assertEqual(result["verdict"], "fail")
                self.assertTrue(result["feedback"])

    def test_square_root_is_counted_once_and_iteration_stops_at_zero(self):
        self.assertEqual(reference("iterate", (9, 4)), [4, 3, 1, 0])
        with self.assertRaises(ValueError):
            reference("iterate", (9, 5))

    def test_pair_order_is_free_but_multiplicity_and_bounds_matter(self):
        params = (36, 3, 4)
        complete = "[[9,4],[6,6],[4,9],[3,12]]"
        self.assertEqual(check("pairs", params, complete)["verdict"], "pass")
        for text in (
            "[[9,4],[6,6],[4,9]]",
            "[[9,4],[6,6],[4,9],[3,12],[6,6]]",
            "[[9,4],[6,6],[4,9],[3,12],[12,3]]",
            "[[9,4],[6,6],[4,9],[3,11]]",
        ):
            with self.subTest(text=text):
                self.assertEqual(check("pairs", params, text)["verdict"], "fail")

    def test_minimum_requires_a_valid_factorization_and_global_minimality(self):
        self.assertEqual(reference("minimum", (8,)), [24, 3, 1])
        self.assertEqual(check("minimum", (8,), "[24,3,1]")["verdict"], "pass")
        # Both 24 and 30 have eight divisors. Only 24 is minimal.
        result = check("minimum", (8,), "[30,1,1,1]")
        self.assertEqual(result["verdict"], "fail")
        self.assertNotIn("24", result["feedback"])
        for text in ("[24,1,3]", "[24,3,1,0]", "[8,3]"):
            with self.subTest(text=text):
                self.assertEqual(check("minimum", (8,), text)["verdict"], "fail")

    def test_non_integer_or_ambiguous_responses_get_no_credit(self):
        for text in ("[true]", "[1.0]", '["1"]', "[1] [1]", "I think [1]", "[1+0]"):
            with self.subTest(text=text):
                self.assertEqual(check("iterate", (3, 1), text)["verdict"], "unknown")
        self.assertEqual(check("pairs", (1, 1, 1), "[[true,1]]")["verdict"], "unknown")
        self.assertEqual(check("minimum", (2,), "[2,true]")["verdict"], "unknown")

    def test_single_markdown_fence_preserves_certificate(self):
        result = check("iterate", (10, 2), "```json\n[8,7]\n```")
        self.assertEqual(result["verdict"], "pass")
        self.assertEqual(result["parsed"], [8, 7])
