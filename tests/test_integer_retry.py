import unittest
from importlib.util import find_spec
from types import SimpleNamespace
from unittest.mock import Mock, patch

from mtai.integer_retry import retry_chat, retry_hint, retry_once, revise
from mtai.integer_step import BUDGET, START, proposal_chat


class RetryMessageTests(unittest.TestCase):
    def test_direction_uses_the_relevant_evidence_only(self):
        for claim, observed, expected in [
            (-999999999, -7, "too low"), (-2, -7, "too high"),
            (0, 1, "too low"), (999999999, 0, "too high"),
        ]:
            # A feasible row count is unrelated to a substitution result.
            verdict = dict(status="refuted", basis="counterexample", claim=claim,
                           observed=observed, feasible=100, witness={"x": 5342})
            self.assertEqual(retry_hint(verdict, "blind"), "not right")
            self.assertEqual(retry_hint(verdict, "feedback"), expected)
        for claim, expected in [(0, "too low"), (90, "too high")]:
            verdict = dict(status="refuted", basis="exhaustive count", claim=claim,
                           feasible=42, checked=100)
            self.assertEqual(retry_hint(verdict, "blind"), "not right")
            self.assertEqual(retry_hint(verdict, "feedback"), expected)

    def test_retries_share_history_and_only_change_the_hint(self):
        original = proposal_chat("Find the area.", "the base")
        messages = []
        for hint in ("not right", "too low", "too high"):
            chat = retry_chat("Find the area.", "the base", -27, hint)
            self.assertEqual(chat[:-2], original)
            self.assertEqual(chat[-2], {"role": "assistant", "content": "t = -27"})
            self.assertEqual(chat[-1]["role"], "user")
            request = chat[-1]["content"]
            self.assertNotRegex(request, r"\d")
            self.assertEqual(request.count(hint), 1)
            messages.append(request.replace(hint, "[hint]"))
        self.assertEqual(len(set(messages)), 1)

    def test_reject_untrusted_hints_or_malformed_previous_values(self):
        for value, hint in [(2, "too low, try 348"), (True, "too high"),
                            ("1", "not right"), (-1000000000, "too low")]:
            with self.subTest(value=value, hint=hint), self.assertRaises(ValueError):
                retry_chat("question", "a length", value, hint)

    def test_only_concrete_refutations_allow_a_retry(self):
        valid = dict(status="refuted", basis="counterexample", claim=1, observed=2)
        for change in [dict(basis="other"), dict(status="verified"), dict(status="unknown"),
                       dict(claim=True), dict(claim=1000000000), dict(observed=1),
                       dict(observed=None), dict(observed=2.0), dict(basis="exhaustive count")]:
            for mode in ("blind", "feedback"):
                with self.subTest(change=change, mode=mode), self.assertRaises(ValueError):
                    retry_hint(dict(valid, **change), mode)
        with self.assertRaises(ValueError):
            retry_hint(valid, "reveal")


class CheckedRetryTests(unittest.TestCase):
    spec = dict(domains={"x": [-10, 10]}, constraints=["x + 7 == 0"], mode="value", target="x")

    @patch("mtai.integer_retry.revise")
    def test_initial_verified_or_unknown_never_invokes_decoder(self, generate):
        for claim, stopped in [("t = -7", True), ("t = 4", False), ("t = 2.7", True)]:
            initial = dict(text=claim, stopped=stopped)
            self.assertIsNone(retry_once(None, None, "Q", "value", self.spec, initial, "feedback"))
        inconsistent = dict(self.spec, constraints=["x == 18"])
        initial = dict(text="t = 3", stopped=True)
        self.assertIsNone(retry_once(None, None, "Q", "value", inconsistent, initial, "blind"))
        generate.assert_not_called()

    def test_single_attempt_is_rechecked_even_when_unchanged_or_truncated(self):
        initial = dict(text="t = 1", stopped=True)
        for text, stopped, expected in [("t = 1", True, "refuted"), ("t = -6", True, "refuted"),
                                        ("t = -7", False, "unknown"), ("t = -7", True, "verified")]:
            with self.subTest(text=text, stopped=stopped), patch("mtai.integer_retry.revise") as generate:
                generate.return_value = [dict(text=text, stopped=stopped)]
                out = retry_once("model", "tok", "Q", "value", self.spec, initial, "feedback")
                generate.assert_called_once_with("model", "tok", [("Q", "value", 1, "too high")])
                self.assertEqual(out["verdict"]["status"], expected)
                self.assertEqual(out["released"], "t = -7" if expected == "verified" else None)

    def test_each_mode_starts_from_the_same_rejected_count(self):
        spec = dict(domains={"x": [1, 8]}, constraints=["x % 2 == 0"], mode="count", target=None)
        initial = dict(text="t = 0", stopped=True)
        for mode, hint in [("blind", "not right"), ("feedback", "too low")]:
            with patch("mtai.integer_retry.revise") as generate:
                generate.return_value = [dict(text="t = 4", stopped=True)]
                out = retry_once("base", "tok", "Q", "count", spec, initial, mode)
                generate.assert_called_once_with("base", "tok", [("Q", "count", 0, hint)])
                self.assertEqual((out["hint"], out["mode"], out["released"]), (hint, mode, "t = 4"))


@unittest.skipUnless(find_spec("torch"), "Retry decoder tests require PyTorch")
class RetryDecoderTests(unittest.TestCase):
    def test_greedy_left_padding_and_independent_stops(self):
        import torch

        tok = SimpleNamespace(
            pad_token_id=0, eos_token_id=1,
            apply_chat_template=Mock(side_effect=[[2], [3, 4]]),
            encode=lambda text, *, add_special_tokens: list(map(ord, text)),
            decode=lambda ids, *, skip_special_tokens: "".join(chr(x) for x in ids if x > 1))
        prefix = list(map(ord, START))
        width = 2 + len(prefix)

        def generate(*, input_ids, attention_mask, prefix_allowed_tokens_fn, **params):
            self.assertFalse(torch.is_grad_enabled())
            self.assertFalse(params["do_sample"])
            self.assertEqual((params["num_beams"], params["max_new_tokens"]), (1, BUDGET))
            self.assertEqual(input_ids.tolist(), [[0, 2, *prefix], [3, 4, *prefix]])
            self.assertEqual(attention_mask.tolist(), [[0] + [1]*(width-1), [1]*width])
            self.assertIn(ord("-"), prefix_allowed_tokens_fn(0, input_ids[0]))
            tail = torch.tensor([[ord("5"), 1, 0], [ord("-"), ord("1"), ord("2")]])
            return torch.cat([input_ids, tail], dim=1)

        model = SimpleNamespace(training=False, generate=generate,
                                config=SimpleNamespace(max_position_embeddings=width + BUDGET),
                                get_input_embeddings=lambda: SimpleNamespace(weight=torch.empty(1)))
        requests = [("A", "length", 8, "too high"), ("B", "sum", -20, "too low")]
        self.assertEqual(revise(model, tok, requests), [
            dict(text="t = 5", ids=[ord("5"), 1], stopped=True),
            dict(text="t = -12", ids=list(map(ord, "-12")), stopped=False)])
        for call, args in zip(tok.apply_chat_template.call_args_list, requests):
            self.assertEqual(call.args[0], retry_chat(*args))
