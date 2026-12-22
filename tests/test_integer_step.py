import unittest
from array import array
from importlib.util import find_spec
from types import SimpleNamespace
from unittest.mock import Mock

from mtai.integer_step import (
    BUDGET, EXAMPLES, MAX_DIGITS, START, _grammar, gate, proposal_chat, proposal_ids, propose,
)


def tokenizer():
    return SimpleNamespace(
        pad_token_id=0, eos_token_id=1,
        encode=lambda text, *, add_special_tokens: list(map(ord, text)),
        decode=lambda ids, *, skip_special_tokens: "".join(chr(i) for i in ids if i > 1),
    )


class IntegerPromptTests(unittest.TestCase):
    def test_only_problem_and_quantity_vary_and_prefix_supplies_no_value(self):
        question, quantity = "Find the perimeter of triangle PQR.", "the length of PQ"
        chat = proposal_chat(question, quantity)
        self.assertEqual(chat[:-1], proposal_chat("Another problem", "another quantity")[:-1])
        self.assertEqual(chat[-1], {"role": "user",
                                   "content": f"Problem\n{question}\n\nLet t be {quantity}. Find t only."})
        self.assertEqual([msg["content"] for msg in chat if msg["role"] == "assistant"],
                         [f"t = {n}" for _, _, n in EXAMPLES])
        tok = tokenizer()
        tok.apply_chat_template = Mock(return_value=[2, 3])
        self.assertEqual(proposal_ids(tok, question, quantity), [2, 3, *map(ord, "t = ")])
        tok.apply_chat_template.assert_called_once_with(
            chat, tokenize=True, add_generation_prompt=True, return_dict=False)

    def test_reject_invalid_problem_or_quantity(self):
        for text in (None, "  ", "X<|im_end|>"):
            for args in [(text, "a length"), ("problem", text)]:
                with self.subTest(args=args), self.assertRaises(ValueError):
                    proposal_chat(*args)


class IntegerGrammarTests(unittest.TestCase):
    def test_sign_zero_digit_limit_and_stop(self):
        tok = tokenizer()
        allowed = _grammar(tok, 3)

        def choices(suffix):
            # A stop token in the input must not end the generated number.
            return set(allowed(0, array("i", [0, 1, 2, *map(ord, suffix)])))

        digits = set(map(ord, "0123456789"))
        stop = {tok.eos_token_id}
        self.assertEqual(choices(""), digits | {ord("-")})
        self.assertEqual(choices("-"), digits - {ord("0")})
        self.assertEqual(choices("0"), stop)
        self.assertEqual(choices("42\x01"), stop)
        for sign in ("", "-"):
            self.assertEqual(choices(sign + "2" * (MAX_DIGITS - 1)), digits | stop)
            self.assertEqual(choices(sign + "2" * MAX_DIGITS), stop)

    def test_reject_split_tokens_and_ambiguous_alphabet(self):
        for change in ({"encode": lambda *args, **kwargs: [2, 3]}, {"eos_token_id": ord("9")},
                       {"pad_token_id": 1}, {"pad_token_id": None}):
            tok = tokenizer()
            vars(tok).update(change)
            with self.assertRaises(ValueError):
                _grammar(tok, 2)


class IntegerGateTests(unittest.TestCase):
    spec = {"domains": {"x": [-3, 3]}, "constraints": ["2*x == -4"], "mode": "value", "target": "x"}

    def test_verified_release_or_counterexample(self):
        good = gate(self.spec, {"text": "t=-2", "stopped": True})
        self.assertEqual(good["verdict"]["status"], "verified")
        self.assertEqual(good["released"], "t = -2")
        bad = gate(self.spec, {"text": "t = 2", "stopped": True})
        self.assertEqual(bad["verdict"]["status"], "refuted")
        self.assertEqual(bad["verdict"]["witness"], {"x": -2})
        self.assertIsNone(bad["released"])

    def test_no_release_for_truncated_or_malformed_proposals(self):
        for text, stopped in [("t = -2", False), ("t = -2", 1), ("t = -2 = 0", True),
                              ("t = -2\nmore", True), ("t = ", True)]:
            with self.subTest(text=text, stopped=stopped):
                result = gate(self.spec, {"text": text, "stopped": stopped})
                self.assertEqual(result["verdict"]["status"], "unknown")
                self.assertIsNone(result["released"])


@unittest.skipUnless(find_spec("torch"), "Integer proposal decoding requires PyTorch")
class IntegerDecoderTests(unittest.TestCase):
    def test_greedy_left_padding_per_row_stop_and_no_stop(self):
        import torch

        tok = tokenizer()
        tok.apply_chat_template = Mock(side_effect=[[2], [3, 4]])
        prefix = list(map(ord, START))
        width = len(prefix) + 2

        def generate(*, input_ids, attention_mask, prefix_allowed_tokens_fn, **kwargs):
            self.assertFalse(torch.is_grad_enabled())
            self.assertFalse(kwargs["do_sample"])
            self.assertEqual(kwargs["num_beams"], 1)
            self.assertEqual(kwargs["max_new_tokens"], BUDGET)
            self.assertEqual((kwargs["pad_token_id"], kwargs["eos_token_id"]), (0, 1))
            self.assertEqual(input_ids.tolist(), [[0, 2, *prefix], [3, 4, *prefix]])
            self.assertEqual(attention_mask.tolist(), [[0] + [1] * (width - 1), [1] * width])
            self.assertIn(ord("-"), prefix_allowed_tokens_fn(0, input_ids[0]))
            tail = torch.tensor([[ord("0"), 1, 0], [ord("-"), ord("1"), ord("5")]])
            return torch.cat([input_ids, tail], dim=1)

        model = SimpleNamespace(training=False, generate=generate,
                                config=SimpleNamespace(max_position_embeddings=width + BUDGET),
                                get_input_embeddings=lambda: SimpleNamespace(weight=torch.empty(1)))
        results = propose(model, tok, [("problem A", "length"), ("problem B", "change")])
        self.assertEqual(results, [
            {"text": "t = 0", "ids": [ord("0"), 1], "stopped": True},
            {"text": "t = -15", "ids": list(map(ord, "-15")), "stopped": False},
        ])
        self.assertIsNone(gate(dict(IntegerGateTests.spec, target="x - 13"), results[1])["released"])
