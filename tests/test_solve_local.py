import io
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from pathlib import Path
import tempfile
import unittest
from types import ModuleType, SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

import solve_local


class LocalSolverOutputTests(unittest.TestCase):
    def test_unstructured_output_requires_explicit_raw_mode(self):
        generated = "Let a = 2m and b = 2n.\nThe remaining argument is incomplete."
        for raw_mode in (False, True):
            with self.subTest(raw_mode=raw_mode), tempfile.TemporaryDirectory() as directory:
                output_path = Path(directory) / "response.txt"
                argv = ["solve_local.py", "--problem", "Prove the claim.",
                        "--raw-output", str(output_path)]
                if raw_mode:
                    argv.append("--raw")
                stdout, stderr = io.StringIO(), io.StringIO()
                with patch("sys.argv", argv), patch.object(solve_local, "generate", return_value=generated):
                    with redirect_stdout(stdout), redirect_stderr(stderr):
                        status = solve_local.main()
                self.assertEqual(output_path.read_text(encoding="utf-8"), generated)
                if raw_mode:
                    self.assertEqual(status, 0)
                    self.assertIn("Raw model output (unverified; may be incomplete)", stdout.getvalue())
                    self.assertIn(generated, stdout.getvalue())
                    self.assertEqual(stderr.getvalue(), "")
                else:
                    self.assertEqual(status, 1)
                    self.assertIn("solution start marker", stderr.getvalue())
                    self.assertEqual(stdout.getvalue(), "")


class MessageBuilderTests(unittest.TestCase):
    def mocked_dependencies(self, prompt_length=20):
        class Inputs(dict):
            def to(self, device):
                return self

        inputs = Inputs(input_ids=SimpleNamespace(shape=(1, prompt_length)))
        tokenizer = Mock()
        tokenizer.chat_template = "template"
        tokenizer.apply_chat_template.return_value = inputs
        tokenizer.decode.return_value = "proof"
        model = Mock()
        model.config.max_position_embeddings = 1024
        model.to.return_value = model
        model.generate.return_value = MagicMock()
        torch = ModuleType("torch")
        torch.float32 = "float32"
        torch.inference_mode = nullcontext
        transformers = ModuleType("transformers")
        transformers.AutoTokenizer = SimpleNamespace(from_pretrained=Mock(return_value=tokenizer))
        transformers.AutoModelForCausalLM = SimpleNamespace(from_pretrained=Mock(return_value=model))
        peft = ModuleType("peft")
        peft.PeftConfig, peft.PeftModel = Mock(), Mock()
        args = SimpleNamespace(adapter=None, base_model="Qwen/base", revision="pinned", device="cpu",
                               offline=True, max_new_tokens=32)
        return {"torch": torch, "transformers": transformers, "peft": peft}, tokenizer, model, args

    def test_callback_uses_loaded_tokenizer_and_context_with_one_model_load(self):
        modules, tokenizer, model, args = self.mocked_dependencies()
        messages = [{"role": "user", "content": "Exact theorem"}]
        builder = Mock(return_value=messages)
        with patch.dict("sys.modules", modules):
            self.assertEqual(solve_local.generate(args, "P", message_builder=builder), "proof")
        builder.assert_called_once_with(tokenizer, 1024)
        self.assertEqual(tokenizer.apply_chat_template.call_args.args[0], messages)
        modules["transformers"].AutoModelForCausalLM.from_pretrained.assert_called_once()
        model.generate.assert_called_once()

    def test_bad_callback_shape_cannot_fall_back_to_another_prompt(self):
        for messages in (None, [], [{"role": "user", "content": None}]):
            with self.subTest(messages=messages):
                modules, _, model, args = self.mocked_dependencies()
                with patch.dict("sys.modules", modules), self.assertRaisesRegex(ValueError, "message builder"):
                    solve_local.generate(args, "P", message_builder=lambda *args: messages)
                model.generate.assert_not_called()

    def test_callback_still_obeys_final_model_context_guard(self):
        modules, _, model, args = self.mocked_dependencies(prompt_length=1000)
        with patch.dict("sys.modules", modules), self.assertRaisesRegex(ValueError, "exceeds"):
            solve_local.generate(args, "P", message_builder=lambda *args: [{"role": "user", "content": "P"}])
        model.generate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
