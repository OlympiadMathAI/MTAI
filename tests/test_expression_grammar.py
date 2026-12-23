import unittest
from types import SimpleNamespace
from unittest.mock import patch

from mtai.fresh_retry import LIMIT, _expression_grammar, generate_fresh


class ArithmeticCharacters:
    eos_token_id = 1
    pad_token_id = 0

    def encode(self, symbol, add_special_tokens=False):
        return [ord(symbol)]

    def decode(self, ids, skip_special_tokens):
        return "".join(chr(i) for i in ids if i > self.eos_token_id)


class Sequence(list):
    def __getitem__(self, key):
        result = super().__getitem__(key)
        return Sequence(result) if isinstance(key, slice) else result

    def tolist(self):
        return list(self)


class ExpressionGrammarTests(unittest.TestCase):
    def setUp(self):
        self.allowed = _expression_grammar(ArithmeticCharacters(), 2)

    def next_tokens(self, prefix):
        return self.allowed(0, Sequence([0, 99] + list(map(ord, prefix))))

    def test_accepts_compound_and_negative_values(self):
        for expression in ("(9-4)*3", "-2+5", "5/2*2", "0-(1+8)", "(-15)/3"):
            for i, symbol in enumerate(expression):
                self.assertIn(ord(symbol), self.next_tokens(expression[:i]))
            self.assertIn(1, self.next_tokens(expression))
            self.assertEqual(self.next_tokens(expression + chr(1)), [1])

    def test_cannot_finish_with_literal_or_incomplete_operation(self):
        for prefix in ("", "-", "5", "-57", "(-7)", "(2+5", "2+3*", "3+("):
            self.assertNotIn(1, self.next_tokens(prefix))
        for prefix, invalid in (("0", "1"), ("123456789", "9"), ("(1)", "2"),
                                ("1+", "*"), ("1+2", ")"), ("(", ")")):
            self.assertNotIn(ord(invalid), self.next_tokens(prefix))

    def test_ambiguous_tokenizer_rejected(self):
        tokenizer = ArithmeticCharacters()
        tokenizer.eos_token_id = ord("+")
        with self.assertRaises(ValueError):
            _expression_grammar(tokenizer, 0)

    def test_each_response_keeps_its_own_stop_and_token_receipt(self):
        try:
            import torch
        except ImportError:
            self.skipTest("Requires the inference environment")

        def generate(input_ids, attention_mask, prefix_allowed_tokens_fn, **options):
            self.assertFalse(torch.is_grad_enabled())
            self.assertFalse(options["do_sample"])
            self.assertEqual(options["max_new_tokens"], LIMIT)
            self.assertEqual(input_ids.tolist(), [[0, 12], [34, 56]])
            self.assertEqual(attention_mask.tolist(), [[0, 1], [1, 1]])
            self.assertIn(ord("("), prefix_allowed_tokens_fn(0, input_ids[0]))
            tail = torch.tensor([[50, 43, 51, 1, 0], [49, 48, 45, 50, 48]])
            return torch.cat((input_ids, tail), dim=1)

        model = SimpleNamespace(training=False, generate=generate,
                                config=SimpleNamespace(max_position_embeddings=LIMIT + 2),
                                get_input_embeddings=lambda: SimpleNamespace(weight=torch.empty(1)))
        with patch("mtai.fresh_retry.fresh_ids", side_effect=[[12], [34, 56]]):
            replies = generate_fresh(model, ArithmeticCharacters(), [("A", "x"), ("B", "y")], "expression")
        self.assertEqual(replies, [
            {"text": "t = 2+3", "ids": [50, 43, 51, 1], "stopped": True},
            {"text": "t = 10-20", "ids": [49, 48, 45, 50, 48], "stopped": False},
        ])
