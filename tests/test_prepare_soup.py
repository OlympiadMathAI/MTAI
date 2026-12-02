import json
from collections import UserDict
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from prepare_data import file_sha256
from prepare_soup import (
    SOUP_VERSION, build_parser, convert_rows, finalize_adapter,
    require_distinct_empty_outputs, run, soup_config,
)
from solver_prompt import format_messages


class CharacterTokenizer:
    def apply_chat_template(self, messages, tokenize, add_generation_prompt, return_dict=False):
        return list("".join(f"<{m['role']}>{m['content']}</end>" for m in messages))


class ModernCharacterTokenizer(CharacterTokenizer):
    def apply_chat_template(self, messages, tokenize, add_generation_prompt, return_dict=True):
        tokens = super().apply_chat_template(messages, tokenize, add_generation_prompt, return_dict=False)
        return UserDict({"input_ids": tokens, "attention_mask": [1] * len(tokens)}) if return_dict else tokens


class SoupPreparationTests(unittest.TestCase):
    def test_complete_solution_at_limit_retained_over_limit_dropped(self):
        row = {"problem": "Show x+x=2x.", "solution": "Apply distributivity: x+x=(1+1)x=2x."}
        tokenizer = CharacterTokenizer()
        length = len(tokenizer.apply_chat_template(format_messages(row["problem"], row["solution"]), True, False))
        chats, retained, dropped = convert_rows([row], tokenizer, length)
        self.assertEqual(chats, [{"messages": format_messages(row["problem"], row["solution"])}])
        self.assertEqual((retained, dropped), ([row], 0))
        self.assertEqual(convert_rows([row], tokenizer, length - 1), ([], [], 1))

    def test_modern_tokenizer_default_mapping_counts_actual_tokens(self):
        row = {"problem": "Show x+x=2x.", "solution": "Apply distributivity: x+x=(1+1)x=2x."}
        tokenizer = ModernCharacterTokenizer()
        encoded = tokenizer.apply_chat_template(format_messages(row["problem"], row["solution"]), True, False)
        self.assertEqual(len(encoded), 2)
        length = len(encoded["input_ids"])
        self.assertGreater(length, 2)
        chats, retained, dropped = convert_rows([row], tokenizer, length)
        self.assertEqual(chats, [{"messages": format_messages(row["problem"], row["solution"])}])
        self.assertEqual((retained, dropped), ([row], 0))
        self.assertEqual(convert_rows([row], tokenizer, length - 1), ([], [], 1))

    def test_config_never_uses_original_heldout_split(self):
        config = soup_config(Path("base"), Path("data/soup"), Path("outputs/soup"), max_length=2048, quantization="none")
        self.assertEqual(Path(config["data"]["train"]).name, "train.jsonl")
        self.assertEqual(config["data"]["val_split"], 0.1)
        self.assertNotIn("validation.jsonl", json.dumps(config))
        self.assertTrue(config["data"]["train_on_responses_only"])

    def test_existing_model_output_is_rejected_before_loading(self):
        for output_is_file in (False, True):
            with self.subTest(output_is_file=output_is_file), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                prepared, model = root / "prepared", root / "model"
                if output_is_file:
                    retained = model
                else:
                    model.mkdir()
                    retained = model / "adapter_model.safetensors"
                retained.write_bytes(b"retained model fixture")
                args = build_parser().parse_args([
                    "--output-dir", str(prepared), "--model-output", str(model),
                ])
                with patch("prepare_soup.load_pinned_model") as load_model:
                    with self.assertRaisesRegex(ValueError, "absent or empty"):
                        run(args)
                load_model.assert_not_called()
                self.assertFalse(prepared.exists())
                self.assertEqual(retained.read_bytes(), b"retained model fixture")

    def test_overlapping_output_directories_are_rejected_before_loading(self):
        for prepared_name, model_name in (
            ("output", "output"),
            ("output", "output/model"),
            ("output/prepared", "output"),
            ("output", "other/../output"),
        ):
            with self.subTest(prepared=prepared_name, model=model_name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                prepared, model = root / prepared_name, root / model_name
                args = build_parser().parse_args([
                    "--output-dir", str(prepared), "--model-output", str(model),
                ])
                with patch("prepare_soup.load_pinned_model") as load_model:
                    with self.assertRaisesRegex(ValueError, "non-overlapping"):
                        run(args)
                load_model.assert_not_called()
                self.assertEqual(list(root.iterdir()), [])

    def test_distinct_empty_or_new_output_directories_are_allowed(self):
        for prepared_exists, model_exists in ((False, False), (True, False), (False, True), (True, True)):
            with self.subTest(prepared_exists=prepared_exists, model_exists=model_exists), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                prepared, model = root / "prepared", root / "model"
                if prepared_exists:
                    prepared.mkdir()
                if model_exists:
                    model.mkdir()
                require_distinct_empty_outputs(prepared, model)
                self.assertEqual(prepared.exists(), prepared_exists)
                self.assertEqual(model.exists(), model_exists)

    def create_artifacts(self, root):
        prepared, adapter, snapshot = root / "prepared", root / "adapter", root / "snapshot"
        prepared.mkdir()
        adapter.mkdir()
        snapshot.mkdir()
        (prepared / "soup.yaml").write_text("base: test\n", encoding="utf-8")
        manifest = {
            "training_output": str(adapter),
            "base": {"model": "Qwen/Qwen2.5-Math-1.5B-Instruct", "model_revision": "a" * 40, "local_snapshot": str(snapshot)},
            "trainer": {"package": "soup-cli", "version": SOUP_VERSION, "backend": "transformers", "task": "sft"},
            "generated_files": {"soup.yaml": file_sha256(prepared / "soup.yaml")},
        }
        (prepared / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        (adapter / "adapter_config.json").write_text(json.dumps({"base_model_name_or_path": str(snapshot), "revision": None}), encoding="utf-8")
        (adapter / "adapter_model.safetensors").write_bytes(b"unchanged weights fixture")
        return prepared, adapter

    def test_finalize_pins_hub_identity_without_changing_weights(self):
        with tempfile.TemporaryDirectory() as directory:
            prepared, adapter = self.create_artifacts(Path(directory))
            before = file_sha256(adapter / "adapter_model.safetensors")
            finalize_adapter(adapter, prepared)
            config = json.loads((adapter / "adapter_config.json").read_text())
            self.assertEqual(config["base_model_name_or_path"], "Qwen/Qwen2.5-Math-1.5B-Instruct")
            self.assertEqual(config["revision"], "a" * 40)
            self.assertEqual(file_sha256(adapter / "adapter_model.safetensors"), before)
            finalize_adapter(adapter, prepared)  # Safe to repeat.

    def test_finalize_refuses_unrelated_adapter(self):
        with tempfile.TemporaryDirectory() as directory:
            prepared, adapter = self.create_artifacts(Path(directory))
            config = {"base_model_name_or_path": "another/model"}
            (adapter / "adapter_config.json").write_text(json.dumps(config))
            with self.assertRaisesRegex(ValueError, "does not match"):
                finalize_adapter(adapter, prepared)
            self.assertEqual(json.loads((adapter / "adapter_config.json").read_text()), config)

    def test_finalize_refuses_modified_preparation(self):
        with tempfile.TemporaryDirectory() as directory:
            prepared, adapter = self.create_artifacts(Path(directory))
            (prepared / "soup.yaml").write_text("base: changed\n")
            with self.assertRaisesRegex(ValueError, "changed after"):
                finalize_adapter(adapter, prepared)


if __name__ == "__main__":
    unittest.main()
