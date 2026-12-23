"""Verify that supplying a phrase leaves operation selection to the model."""
from types import SimpleNamespace
from unittest import TestCase, mock

from mtai import hint_retry as hints


class Tokenizer:
    eos_token_id = 1
    pad_token_id = 0

    def encode(self, text, add_special_tokens=False):
        if text == hints.SEPARATOR:
            return [7]
        return list(map(ord, text))


def leaves(tree):
    for key, child in tree.items():
        if key is None:
            yield child
        else:
            yield from leaves(child)


class HintTokenTests(TestCase):
    def test_only_the_supplied_phrase_with_every_operation_survives(self):
        tok = Tokenizer()
        problem = "Find the closest item on the left of 9."
        tree = hints._plan_grammar(tok, problem, "the left")
        self.assertEqual(set(leaves(tree)), {("the left", op) for op in hints.OPERATIONS})
        with self.assertRaisesRegex(ValueError, "budget"):
            hints._plan_grammar(tok, problem, "the closest item")

    def test_planner_keeps_the_full_prompt_and_separates_batch_hints(self):
        try:
            import torch
        except ImportError:
            self.skipTest("Requires the inference environment")
        tok = Tokenizer()
        req = [("Look right from 12.", "the location"), ("Look left from 4.", "the location")]
        quotes = ["right", "left"]
        ops = ["divide", "add"]
        paths = [tok.encode(quote) + [7] + tok.encode(op) + [1] for quote, op in zip(quotes, ops)]

        def simulate(input_ids, attention_mask, prefix_allowed_tokens_fn, **kw):
            self.assertEqual(input_ids.tolist(), [[0, 3], [3, 4]])
            self.assertEqual(attention_mask.tolist(), [[0, 1], [1, 1]])
            self.assertFalse(kw["do_sample"])
            self.assertFalse(torch.is_grad_enabled())
            self.assertEqual(kw["max_new_tokens"], hints.PLAN_LIMIT)
            for i, path in enumerate(paths):
                for j, token in enumerate(path):
                    prefix = torch.tensor(input_ids[i].tolist() + path[:j])
                    allowed = prefix_allowed_tokens_fn(i, prefix)
                    self.assertIn(token, allowed)
                    if j < len(quotes[i]):
                        self.assertEqual(allowed, [token])
                    if j == len(quotes[i]) + 1:
                        self.assertEqual(set(allowed), {ord(op[0]) for op in hints.OPERATIONS})
            tail = torch.tensor([path + [0] * (len(paths[0]) - len(path)) for path in paths])
            return torch.cat((input_ids, tail), dim=1)

        model = SimpleNamespace(training=False, generate=simulate,
                                config=SimpleNamespace(max_position_embeddings=64),
                                get_input_embeddings=lambda: SimpleNamespace(weight=torch.empty(1)))
        with mock.patch.object(hints, "plan_ids", side_effect=[[3], [3, 4]]) as prompt:
            with self.assertRaises(ValueError):
                hints.generate_plans(model, tok, req, quotes[:1])
            result = hints.generate_plans(model, tok, req, quotes)
        self.assertEqual(prompt.call_args_list, [mock.call(tok, *item) for item in req])
        for i, plan in enumerate(result):
            self.assertEqual(plan, dict(condition=quotes[i], operation=ops[i], ids=paths[i], stopped=True))
