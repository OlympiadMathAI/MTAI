"""Check constrained planning paths and batch isolation with a simulated decoder."""
from types import SimpleNamespace
from unittest import TestCase, mock

from mtai.condition_retry import (
    OPERATIONS, PLAN_LIMIT, SEPARATOR, _follow, _plan_grammar, generate_plans,
)


class Tokenizer:
    eos_token_id = 1
    pad_token_id = 0

    def encode(self, text, add_special_tokens=False):
        return [9] if text == SEPARATOR else list(map(ord, text))


class PlanTokens(TestCase):
    def test_contiguous_phrases_and_operations_only(self):
        tok = Tokenizer()
        tree = _plan_grammar(tok, "New price. Add sales tax.")
        for op in OPERATIONS:
            for phrase in ("New", "New price", "sales tax", "tax"):
                ids = tok.encode(phrase) + [9] + tok.encode(op) + [1]
                self.assertEqual(_follow(tree, ids)[None], (phrase, op))
        for phrase in ("price Add", "New tax", "unseen"):
            with self.assertRaises(KeyError):
                _follow(tree, tok.encode(phrase) + [9])
        with self.assertRaises(ValueError):
            _plan_grammar(tok, "?!")

    def test_each_example_has_its_own_choices_and_stop(self):
        try:
            import torch
        except ImportError:
            self.skipTest("Requires the inference environment")
        tok = Tokenizer()
        a = tok.encode("up") + [9] + tok.encode("add") + [1]
        b = tok.encode("down") + [9] + tok.encode("divide") + [1]

        def generate(input_ids, attention_mask, prefix_allowed_tokens_fn, **kw):
            self.assertFalse(torch.is_grad_enabled())
            self.assertFalse(kw["do_sample"])
            self.assertEqual(kw["max_new_tokens"], PLAN_LIMIT)
            self.assertEqual(attention_mask.tolist(), [[0, 1], [1, 1]])
            for i, path in enumerate((a, b)):
                prefix = input_ids[i].tolist()
                for j, token in enumerate(path):
                    valid = prefix_allowed_tokens_fn(i, torch.tensor(prefix + path[:j]))
                    self.assertIn(token, valid)
                    if j == 0:
                        self.assertEqual(valid, [token])
                self.assertEqual(prefix_allowed_tokens_fn(i, torch.tensor(prefix + path + [0])), [1])
            tail = torch.tensor([a + [0] * (len(b) - len(a)), b])
            return torch.cat((input_ids, tail), dim=1)

        model = SimpleNamespace(training=False, generate=generate,
                                config=SimpleNamespace(max_position_embeddings=PLAN_LIMIT + 2),
                                get_input_embeddings=lambda: SimpleNamespace(weight=torch.empty(1)))
        requests = [("up", "x"), ("down", "y")]
        with mock.patch("mtai.condition_retry.plan_ids", side_effect=[[4], [5, 6]]):
            plans = generate_plans(model, tok, requests)
        self.assertEqual(plans, [
            dict(condition="up", operation="add", stopped=True, ids=a),
            dict(condition="down", operation="divide", stopped=True, ids=b),
        ])
