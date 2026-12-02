import unittest

from solver_prompt import BEGIN_MARKER, END_MARKER, extract_solution, format_messages


class SolverPromptTests(unittest.TestCase):
    def test_training_and_inference_have_identical_prefix(self):
        self.assertEqual(format_messages("  Prove x = x.  "), format_messages("Prove x = x.", "By reflexivity.")[:-1])

    def test_missing_end_is_never_presented_as_complete(self):
        with self.assertRaisesRegex(ValueError, "did not finish"):
            extract_solution(BEGIN_MARKER + "Partial solution")

    def test_extract_handles_earlier_stray_end(self):
        self.assertEqual(extract_solution(END_MARKER + BEGIN_MARKER + "Proof." + END_MARKER), "Proof.")

    def test_empty_inputs_and_outputs_rejected(self):
        for call in (lambda: format_messages(" "), lambda: format_messages("p", ""),
                     lambda: extract_solution(BEGIN_MARKER + END_MARKER)):
            with self.assertRaises(ValueError):
                call()


if __name__ == "__main__":
    unittest.main()
