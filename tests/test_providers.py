import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from mtai.providers import ProviderError, generate_ideas, generate_qwen, qwen_messages


class ProviderTests(unittest.TestCase):
    def fake_google(self):
        client = Mock()
        manager = Mock()
        manager.__enter__ = Mock(return_value=client)
        manager.__exit__ = Mock(return_value=False)
        genai = ModuleType("google.genai")
        genai.Client = Mock(return_value=manager)
        genai.types = SimpleNamespace(HttpOptions=lambda **kwargs: kwargs,
                                      HttpRetryOptions=lambda **kwargs: kwargs,
                                      GenerateContentConfig=lambda **kwargs: kwargs)
        google = ModuleType("google")
        google.genai = genai
        dotenv = ModuleType("dotenv")
        dotenv.load_dotenv = Mock()
        return {"google": google, "google.genai": genai, "dotenv": dotenv}, client, genai

    def test_gemini_uses_explicit_model_single_attempt_and_budget(self):
        modules, client, genai = self.fake_google()
        client.models.generate_content.return_value = SimpleNamespace(text="  Try parity.  ")
        with patch.dict(sys.modules, modules), patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}, clear=True):
            self.assertEqual(generate_ideas("Problem", model="chosen-model", max_tokens=300), "Try parity.")
        call = client.models.generate_content.call_args.kwargs
        self.assertEqual(call["model"], "chosen-model")
        self.assertEqual(call["contents"], "Problem")
        self.assertEqual(call["config"]["max_output_tokens"], 300)
        self.assertEqual(genai.Client.call_args.kwargs["http_options"]["retry_options"], {"attempts": 1})
        client.models.generate_content.assert_called_once()

    def test_gemini_does_not_guess_a_model_or_construct_client_without_one(self):
        modules, _, genai = self.fake_google()
        with patch.dict(sys.modules, modules), patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}, clear=True):
            with self.assertRaisesRegex(ProviderError, "GEMINI_MODEL"):
                generate_ideas("Problem", model=None)
        genai.Client.assert_not_called()

    def test_gemini_exception_details_are_suppressed(self):
        modules, client, _ = self.fake_google()
        client.models.generate_content.side_effect = RuntimeError("URL contains test-key")
        with patch.dict(sys.modules, modules), patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}, clear=True):
            with self.assertRaises(ProviderError) as captured:
                generate_ideas("P", model="chosen")
        self.assertNotIn("test-key", str(captured.exception))
        self.assertTrue(captured.exception.__suppress_context__)

    def test_qwen_formal_prompt_keeps_exact_statement_and_uses_std(self):
        statement = "∀ n : Nat, n + 0 = n"
        messages = qwen_messages("P", statement=statement, solution="Maybe induction")
        self.assertIn(statement, messages[-1]["content"])
        self.assertIn("Std, not Mathlib", messages[0]["content"])
        self.assertNotIn("<<<BEGIN_SOLUTION>>>", messages[0]["content"])

    def test_qwen_routes_custom_prompt_through_existing_pinned_loader(self):
        from pathlib import Path
        with patch("solve_local.generate", return_value="by rfl") as generate:
            result = generate_qwen("P", adapter=Path("adapter"), offline=True, statement="1 = 1")
        self.assertEqual(result, "by rfl")
        self.assertTrue(generate.call_args.args[0].offline)
        self.assertEqual(generate.call_args.args[0].adapter, Path("adapter"))
        self.assertIn("1 = 1", generate.call_args.kwargs["messages"][-1]["content"])


if __name__ == "__main__":
    unittest.main()
