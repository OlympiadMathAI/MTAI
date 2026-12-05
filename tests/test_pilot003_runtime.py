import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from prepare_data import problem_id
from scripts.capture_pilot003_training import audit_labels, checkpoint_steps
from scripts.run_kaggle_pilot003 import DATA_NAMES, MODEL, REVISION, restore_data, sha256, validate_data


class PilotMasks(unittest.TestCase):
    def setUp(self):
        self.ids = [1, 2, 3] + list(range(4, 12)) + [99]
        self.labels = [-100, -100] + self.ids[2:]

    def check(self, labels):
        return audit_labels(self.ids, labels, [1, 2], 99, [1, 2, 3])

    def test_whole_response_and_eos_supervised(self):
        self.assertEqual(self.check(self.labels)["supervised_tokens"], 10)

    def test_prompt_loss_rejected(self):
        labels = list(self.labels)
        labels[0] = self.ids[0]
        with self.assertRaisesRegex(ValueError, "prompt"):
            self.check(labels)

    def test_masked_eos_rejected(self):
        labels = list(self.labels)
        labels[-1] = -100
        with self.assertRaisesRegex(ValueError, "EOS"):
            self.check(labels)

    def test_partly_masked_solution_rejected(self):
        labels = list(self.labels)
        labels[5] = -100
        with self.assertRaisesRegex(ValueError, "partially masked"):
            self.check(labels)

    def test_fractional_final_batch_and_frozen_thirds(self):
        self.assertEqual(checkpoint_steps(144), [6, 12, 18])
        self.assertEqual(checkpoint_steps(145), [7, 13, 19])
        with self.assertRaises(ValueError):
            checkpoint_steps(10000)


class PilotInputs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = self.root / "data"
        self.data.mkdir()
        self.training = [{"id": problem_id(f"Compute {i}+1."), "problem": f"Compute {i}+1.",
                          "solution": f"The answer is {i+1}.", "token_count": 140} for i in range(160)]
        self.questions = [{"id": f"dev{i}", "problem": f"Compute {i}+1000.", "type": "exact_answer",
                           "problem_sha256": problem_id(f"Compute {i}+1000.")} for i in range(24)]
        self.refs = [{"id": q["id"], "answer": str(i+1000), "solution": "Addition gives the stated integer."}
                     for i, q in enumerate(self.questions)]
        self.reviews = [{"id": r["id"], "status": "accepted", "rationale": "Checked the integer sum.",
                         "problem_sha256": hashlib.sha256(r["problem"].encode()).hexdigest(),
                         "solution_sha256": hashlib.sha256(r["solution"].encode()).hexdigest()} for r in self.training]
        self.manifest = {"status": "reviewed_and_frozen", "tokenizer": {"model": MODEL, "revision": REVISION,
                         "max_length": 2048}, "optimizer_ids": [r["id"] for r in self.training[:144]],
                         "internal_validation_ids": [r["id"] for r in self.training[144:]]}
        self.write("train.jsonl", self.training)
        self.write("validation.jsonl", [{"problem": q["problem"], "solution": self.refs[i]["solution"]}
                                         for i, q in enumerate(self.questions)])
        self.write("dev-questions.jsonl", self.questions)
        self.write("dev-references.jsonl", self.refs)
        self.write("training-review.jsonl", self.reviews)
        (self.data / "manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")
        (self.data / "exclusions.sha256.txt").write_text("", encoding="ascii")

    def write(self, name, values):
        (self.data / name).write_text("".join(json.dumps(v) + "\n" for v in values), encoding="utf-8")

    def test_reviewed_data_and_zip_roundtrip(self):
        self.assertEqual(validate_data(self.data)["checkpoint_steps"], [6, 12, 18])
        z = self.root / "mtai-pilot003-data.zip"
        with zipfile.ZipFile(z, "w") as archive:
            for name in DATA_NAMES:
                archive.write(self.data / name, name)
        expected = {name: sha256(self.data / name) for name in DATA_NAMES}
        restored = self.root / "restored"
        restore_data(self.root, restored, expected, sha256(z))
        self.assertEqual(validate_data(restored)["optimizer_train"], 144)
        with self.assertRaises(FileExistsError):
            restore_data(self.root, restored, expected, sha256(z))

    def test_missing_review_blocks_training(self):
        self.write("training-review.jsonl", self.reviews[:-1])
        with self.assertRaisesRegex(ValueError, "review"):
            validate_data(self.data)

    def test_edited_solution_invalidates_review(self):
        self.training[0]["solution"] = "The answer is wrong."
        self.write("train.jsonl", self.training)
        with self.assertRaisesRegex(ValueError, "exact problem/solution"):
            validate_data(self.data)

    def test_answer_field_must_never_enter_prompt_file(self):
        self.questions[0]["answer"] = "1000"
        self.write("dev-questions.jsonl", self.questions)
        with self.assertRaisesRegex(ValueError, "reference fields"):
            validate_data(self.data)

    def test_locked_test_file_not_accepted(self):
        expected = {name: sha256(self.data / name) for name in DATA_NAMES}
        expected["locked-test.jsonl"] = "a" * 64
        with self.assertRaisesRegex(ValueError, "locked test"):
            restore_data(self.root, self.root / "restore", expected, "b" * 64)

    def test_training_development_overlap_rejected(self):
        self.questions[0]["problem"] = self.training[0]["problem"]
        self.questions[0]["problem_sha256"] = self.training[0]["id"]
        self.write("dev-questions.jsonl", self.questions)
        with self.assertRaisesRegex(ValueError, "overlap"):
            validate_data(self.data)

    def test_nonrational_answer_requires_different_explicit_protocol(self):
        self.refs[0]["answer"] = r"\sqrt{2}"
        self.write("dev-references.jsonl", self.refs)
        with self.assertRaisesRegex(ValueError, "rational"):
            validate_data(self.data)


if __name__ == "__main__":
    unittest.main()
