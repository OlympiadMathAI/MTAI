import json
from pathlib import Path
import tempfile
import unittest

from train import encode_example, prepare_examples, read_training_splits


class CharacterTokenizer:
    """A transparent template for testing exact prompt/completion boundaries."""

    def apply_chat_template(self, messages, tokenize, add_generation_prompt):
        text = "".join(f"<{message['role']}>{message['content']}</end>" for message in messages)
        if add_generation_prompt:
            text += "<assistant>"
        return [ord(character) for character in text]


class TrainingDataTests(unittest.TestCase):
    def test_only_assistant_completion_is_supervised(self):
        from solver_prompt import BEGIN_MARKER, END_MARKER, format_messages

        tokenizer = CharacterTokenizer()
        row = {"problem": "Prove n+n=2n.", "solution": "By distributivity, n+n=(1+1)n=2n."}
        example = encode_example(row, tokenizer, 10000)
        prompt = tokenizer.apply_chat_template(format_messages(row["problem"]), True, True)
        self.assertEqual(example["labels"][:len(prompt)], [-100] * len(prompt))
        supervised = "".join(chr(token) for token in example["labels"] if token != -100)
        self.assertIn(row["solution"], supervised)
        self.assertIn(BEGIN_MARKER, supervised)
        self.assertIn(END_MARKER, supervised)
        self.assertNotIn(row["problem"], supervised)

    def test_long_solution_is_dropped_not_cut(self):
        row = {"problem": "Show 1=1", "solution": "A complete proof. " * 20}
        encoded = encode_example(row, CharacterTokenizer(), 10000)
        self.assertIsNone(encode_example(row, CharacterTokenizer(), len(encoded["input_ids"]) - 1))
        examples, dropped = prepare_examples([row], CharacterTokenizer(), 10)
        self.assertEqual((examples, dropped), ([], 1))

    def test_template_mismatch_fails_instead_of_masking_answer(self):
        class BadTokenizer(CharacterTokenizer):
            def apply_chat_template(self, messages, tokenize, add_generation_prompt):
                ids = super().apply_chat_template(messages, tokenize, add_generation_prompt)
                return ids + [0] if add_generation_prompt else ids

        with self.assertRaisesRegex(ValueError, "cannot safely mask"):
            encode_example({"problem": "P", "solution": "S"}, BadTokenizer(), 10000)

    def test_normalized_question_overlap_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for filename, question in (("train.jsonl", "Show  x = 1"), ("validation.jsonl", "Show x = 1")):
                (root / filename).write_text(json.dumps({"problem": question, "solution": "Proof"}) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate question"):
                read_training_splits(root)

    def test_empty_validation_split_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "train.jsonl").write_text(json.dumps({"problem": "P", "solution": "S"}), encoding="utf-8")
            (root / "validation.jsonl").write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no examples"):
                read_training_splits(root)


if __name__ == "__main__":
    unittest.main()
