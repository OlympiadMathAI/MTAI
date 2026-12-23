"""Offline checks for reusing weights without reusing prompts or generated text."""

from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

import solve_local


def options(**changes):
    args = dict(adapter=None, base_model="Qwen/base", revision="pinned", device="cpu",
                offline=True, max_new_tokens=32)
    return SimpleNamespace(**{**args, **changes})


class ModelSessionTests(unittest.TestCase):
    def test_different_prompts_and_token_budgets_share_only_the_weights(self):
        tokenizer = Mock()
        tokenizer.apply_chat_template.return_value.to.return_value = {
            "input_ids": SimpleNamespace(shape=(1, 20))
        }
        tokenizer.decode.side_effect = ["candidate", "proof"]
        model = Mock()
        model.config.max_position_embeddings = 128
        model.generate.return_value = MagicMock()
        torch = SimpleNamespace(inference_mode=nullcontext)
        messages = [{"role": "user", "content": "Prove the claim"}]
        with patch.dict("sys.modules", torch=torch), solve_local.model_session(), \
                patch.object(solve_local, "_load_model", return_value=(model, tokenizer, "cpu")) as load:
            self.assertEqual(solve_local.generate(options(), "P"), "candidate")
            builder = Mock(return_value=messages)
            self.assertEqual(solve_local.generate(options(max_new_tokens=64), "P",
                                                  message_builder=builder), "proof")
            with self.assertRaisesRegex(ValueError, "exceeds"):
                solve_local.generate(options(max_new_tokens=120), "P")
        load.assert_called_once()
        builder.assert_called_once_with(tokenizer, 128)
        self.assertEqual(tokenizer.apply_chat_template.call_args_list[1].args[0], messages)
        self.assertEqual([c.kwargs["max_new_tokens"] for c in model.generate.call_args_list], [32, 64])

    def test_each_model_option_invalidates_the_cache(self):
        for key, value in dict(adapter=Path("new"), base_model="different", revision="later",
                               device="cuda", offline=False).items():
            with self.subTest(key=key), solve_local.model_session(), \
                    patch.object(solve_local, "_load_model", side_effect=[object(), object()]) as load:
                first = solve_local._session_model(options())
                changed = solve_local._session_model(options(**{key: value}))
                self.assertIsNot(first, changed)
                self.assertIs(solve_local._session_model(options(**{key: value})), changed)
                self.assertEqual(load.call_count, 2)

    def test_nested_solves_restore_outer_session_and_do_not_retain_weights(self):
        with patch.object(solve_local, "_load_model", side_effect=lambda _: object()) as load:
            with solve_local.model_session():
                outer = solve_local._session_model(options())
                with self.assertRaises(RuntimeError), solve_local.model_session():
                    self.assertIsNot(solve_local._session_model(options()), outer)
                    raise RuntimeError("generation failed")
                self.assertIs(solve_local._session_model(options()), outer)
            with solve_local.model_session():
                self.assertIsNot(solve_local._session_model(options()), outer)
            self.assertIsNot(solve_local._session_model(options()), solve_local._session_model(options()))
            self.assertEqual(load.call_count, 5)

    def test_failed_load_is_never_cached(self):
        with solve_local.model_session(), patch.object(
            solve_local, "_load_model", side_effect=[ValueError("missing weights"), "loaded"]
        ) as load:
            with self.assertRaises(ValueError):
                solve_local._session_model(options())
            self.assertEqual(solve_local._session_model(options()), "loaded")
            self.assertEqual(load.call_count, 2)
