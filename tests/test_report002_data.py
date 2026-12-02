import importlib.util
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("report002_prepare", ROOT / "scripts/prepare_report002.py")
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)


def examples(count=3):
    return [
        {"problem": f"Unique {subject} question {index}", "solution": "A complete reference solution.",
         "answer": "reference_only_value", "unique_id": f"test/{subject}/{index}",
         "subject": subject, "level": 3 + index % 3}
        for subject in prepare.SUBJECTS for index in range(count)
    ]


def proof_case(**changes):
    row = {"id": "proof-one", "problem": "Prove an original assertion.", "topic": "Algebra",
           "type": "proof", "reference_solution": "private_reference_proof",
           "grading_rubric": ["Require a complete argument."]}
    return {**row, **changes}


class Report002DataTests(unittest.TestCase):
    def test_selection_is_seeded_order_independent_and_balanced(self):
        rows = examples(5)
        forward, evidence = prepare.select_math(rows, set(), per_subject=2)
        backward, _ = prepare.select_math(list(reversed(rows)), set(), per_subject=2)
        self.assertEqual(forward, backward)
        self.assertEqual(evidence["selected_by_topic"], dict.fromkeys(prepare.SUBJECTS, 2))

    def test_exclusions_difficulty_and_missing_visual_context_never_enter(self):
        rows = examples(4)
        blocked = rows[0]
        excluded = {prepare.problem_id(blocked["problem"])}
        rows[1] = {**rows[1], "level": 1}
        rows[2] = {**rows[2], "problem": "Use the diagram below [asy]draw(A--B);[/asy]"}
        selected, evidence = prepare.select_math(rows, excluded, per_subject=1)
        identities = {prepare.problem_id(row["problem"]) for row in selected}
        self.assertFalse(identities & excluded)
        self.assertEqual(evidence["filtered_counts"]["known_exact_overlap"], 1)
        self.assertEqual(evidence["filtered_counts"]["difficulty_below_3"], 1)
        self.assertEqual(evidence["filtered_counts"]["image_or_figure_context"], 1)

    def test_insufficient_subject_does_not_relax_target(self):
        rows = examples(1)
        with self.assertRaisesRegex(ValueError, "Insufficient eligible"):
            prepare.select_math(rows, {prepare.problem_id(rows[0]["problem"])}, per_subject=1)

    def test_references_are_separate_and_proof_answer_is_not_required(self):
        questions, references = prepare.separate_cases(examples(1), [proof_case()], set())
        self.assertEqual(len(questions), 8)
        self.assertEqual([row["id"] for row in questions], [row["id"] for row in references])
        for row in questions:
            self.assertFalse({"answer", "solution", "reference_solution", "scoring_rubric"} & set(row))
            self.assertNotIn("private_reference_proof", str(row))
        self.assertIsNone(references[-1]["answer"])
        self.assertEqual(references[-1]["solution"], "private_reference_proof")

    def test_duplicate_or_excluded_proof_questions_are_rejected(self):
        case = proof_case()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            prepare.separate_cases([], [case, {**case, "id": "proof-two"}], set())
        with self.assertRaisesRegex(ValueError, "overlaps"):
            prepare.separate_cases([], [case], {prepare.problem_id(case["problem"])})
        with self.assertRaisesRegex(ValueError, "portable"):
            prepare.separate_cases([], [proof_case(id="../unsafe")], set())

    def test_duplicate_source_identity_and_missing_references_fail(self):
        rows = examples(1)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            prepare.select_math(rows + [rows[0]], set(), per_subject=1)
        rows[0] = {**rows[0], "answer": ""}
        with self.assertRaisesRegex(ValueError, "missing answer"):
            prepare.select_math(rows, set(), per_subject=1)

    def test_changed_proof_source_cannot_inherit_reference_review(self):
        known = prepare.proof_review(prepare.REVIEWED_PROOF_SOURCE_SHA256, [proof_case()])
        changed = prepare.proof_review("a" * 64, [proof_case()])
        self.assertEqual(known["reviewed_case_ids"], ["proof-one"])
        self.assertEqual(changed["reviewed_case_ids"], [])
        self.assertEqual(changed["status"], "review_required_for_changed_source")

    def test_frozen_output_and_changed_cached_source_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            output = root / "frozen"
            output.mkdir()
            retained = output / "questions.jsonl"
            retained.write_text("original", encoding="utf-8")
            with self.assertRaisesRegex(FileExistsError, "frozen"):
                prepare.prepare(output, root / "cache", root / "proofs.json")
            self.assertEqual(retained.read_text(), "original")
            cache = root / "cache"
            cache.mkdir()
            (cache / "test.jsonl").write_text("corrupt", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "differs"):
                prepare.source_files(cache)


if __name__ == "__main__":
    unittest.main()
