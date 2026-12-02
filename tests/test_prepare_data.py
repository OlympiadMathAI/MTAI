import contextlib
import io
import itertools
import json
from pathlib import Path
import tempfile
import unittest

from prepare_data import (
    build_parser,
    collect_examples,
    load_exclusions,
    normalize_problem,
    problem_id,
    read_jsonl,
    run,
    split_examples,
    write_outputs,
)


def example(problem="Prove that x + 0 = x.", **changes):
    return {
        "problem": problem,
        "solution": "Zero is the additive identity, so the equality follows.",
        "problem_is_valid": "Yes",
        "solution_is_valid": "Yes",
        "question_type": "proof",
        "source": "olympiads",
        **changes,
    }


class PrepareDataTests(unittest.TestCase):
    def test_duplicate_questions_cannot_cross_splits(self):
        rows = [example("  Prove x + 0 = x.  "), example("Prove\nx + 0 = x.")]
        rows += [example(f"Prove statement {number}.") for number in range(20)]
        accepted, counts = collect_examples(rows)
        self.assertEqual(len(accepted), 21)
        self.assertEqual(counts["rejected"]["duplicate_problem"], 1)
        train, validation = split_examples(accepted, seed=18)
        self.assertFalse({row["id"] for row in train} & {row["id"] for row in validation})
        self.assertEqual((train, validation), split_examples(accepted, seed=18))
        self.assertEqual(set(train[0]), {"problem", "solution", "id", "source"})
        self.assertEqual(normalize_problem(" Ａ\n  + x "), "A + x")
        self.assertNotEqual(problem_id("A = 1"), problem_id("a = 1"))

    def test_filters_reject_invalid_nontext_and_image_data(self):
        rows = [
            example(),
            example("Incomplete", solution_is_valid="Incomplete"),
            example("Bad problem", problem_is_valid="No"),
            example("Empty solution", solution="  "),
            example("Null solution", solution=None),
            example("Image ![diagram](https://example.invalid/image.png)"),
            example("HTML image", solution='<img src="diagram.png">'),
            example("TeX image", solution=r"See \includegraphics{figure}"),
            example("Wrong type", question_type="math-word-problem"),
            example("Wrong source", source="other"),
        ]
        accepted, counts = collect_examples(rows, proof_only=True, sources={"olympiads"})
        self.assertEqual(len(accepted), 1)
        self.assertEqual(counts["scanned"], 10)
        self.assertEqual(counts["rejected"]["image_reference"], 3)
        self.assertEqual(sum(counts["rejected"].values()), 9)

    def test_missing_flags_allowed_only_for_custom_inputs(self):
        custom = {"problem": "Find 1 + 1.", "solution": "2"}
        self.assertEqual(collect_examples([custom])[0], [])
        accepted, _ = collect_examples([custom], require_validity=False)
        self.assertEqual(accepted[0]["source"], "custom")
        bad = {**custom, "solution_is_valid": "No"}
        self.assertEqual(collect_examples([bad], require_validity=False)[0], [])

    def test_bounded_scanning_does_not_consume_an_extra_row(self):
        rows = iter([example("same")] * 10)
        accepted, counts = collect_examples(rows, max_scanned=3)
        self.assertEqual(counts["scanned"], 3)
        self.assertEqual(len(accepted), 1)
        self.assertEqual(len(list(rows)), 7)
        stream = (example(str(index)) for index in itertools.count())
        accepted, counts = collect_examples(stream, max_samples=4, max_scanned=10)
        self.assertEqual(counts["scanned"], 4)
        self.assertEqual(len(accepted), 4)

    def test_split_rejects_duplicates_and_impossible_sizes(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            split_examples([example("same"), example(" same ")])
        with self.assertRaisesRegex(ValueError, "At least two"):
            split_examples([example()])
        with self.assertRaises(ValueError):
            split_examples([example("first"), example("second")], 1)

    def test_exclusion_and_full_offline_pipeline(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.jsonl"
            exclusion = root / "benchmark.jsonl"
            source.write_text(
                "\n".join(json.dumps(example(f"Problem {index}.")) for index in range(12)),
                encoding="utf-8",
            )
            exclusion.write_text(json.dumps({"question": "  Problem 0.\n"}), encoding="utf-8")
            self.assertEqual(load_exclusions([exclusion]), {problem_id("Problem 0.")})
            args = build_parser().parse_args([
                "--input-jsonl", str(source), "--exclude-jsonl", str(exclusion),
                "--output-dir", str(root / "output"), "--max-samples", "10",
            ])
            with contextlib.redirect_stdout(io.StringIO()):
                manifest = run(args)
            train = list(read_jsonl(root / "output/train.jsonl"))
            validation = list(read_jsonl(root / "output/validation.jsonl"))
            self.assertEqual((len(train), len(validation)), (9, 1))
            self.assertNotIn(problem_id("Problem 0."), {row["id"] for row in train + validation})
            self.assertEqual(manifest["counts"]["rejected"]["excluded_problem"], 1)
            self.assertEqual(manifest["origin"]["kind"], "local_jsonl")
            self.assertEqual(len(manifest["origin"]["sha256"]), 64)
            self.assertEqual(json.loads((root / "output/manifest.json").read_text()), manifest)
            original = (root / "output/train.jsonl").read_bytes()
            with self.assertRaisesRegex(ValueError, "absent or empty"):
                write_outputs(root / "output", [], [], {})
            self.assertEqual((root / "output/train.jsonl").read_bytes(), original)

    def test_malformed_jsonl_reports_line(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.jsonl"
            path.write_text('{}\n{bad}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"bad.jsonl:2: invalid JSON"):
                list(read_jsonl(path))


if __name__ == "__main__":
    unittest.main()
