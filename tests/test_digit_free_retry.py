"""Check digit-free planning, prompt parity and release decisions with simulated outputs."""
from contextlib import redirect_stdout
import io
import json
from types import SimpleNamespace
from unittest import TestCase, mock

from mtai import condition_retry as control, words_retry as words
from scripts import check_integer_step as command


PROBLEM = "A shelf holds 30 books. Give away 8 books. How many remain?"
QUANTITY = "the number left on the shelf"
SPEC = dict(mode="value", domains={"x": [0, 30]}, constraints=["x + 8 == 30"], target="x")
CASE = dict(problem=PROBLEM, quantity=QUANTITY, spec=SPEC)
PLAN = dict(condition="Give away", operation="subtract", stopped=True)


class Tokenizer:
    eos_token_id = 1
    pad_token_id = 0

    def encode(self, text, add_special_tokens=False):
        return [9] if text == control.SEPARATOR else list(map(ord, text))

    def apply_chat_template(self, messages, **kwargs):
        return self.encode(json.dumps(messages))


def paths(tree, prefix=()):
    for token, item in tree.items():
        if token is None:
            yield prefix, item
        else:
            yield from paths(item, prefix + (token,))


def proposal(text, stopped=True):
    return dict(text="t = " + text, stopped=stopped)


class WordsGrammarTests(TestCase):
    def test_only_complete_digit_free_paths_remain_in_original_order(self):
        tok = Tokenizer()
        q = "Buy 4 red boxes. Add x7 and ٥ more. Save ² or 9-day labels."
        original = list(paths(control._plan_grammar(tok, q)))
        kept = list(paths(words._plan_grammar(tok, q)))
        self.assertEqual(kept, [(ids, item) for ids, item in original
                                if not any(char.isdigit() for char in item[0])])
        self.assertEqual({op for _, (_, op) in kept}, set(control.OPERATIONS))
        spans = {phrase for _, (phrase, _) in kept}
        self.assertIn("red boxes", spans)
        self.assertTrue(spans.isdisjoint({"x", "day", "Buy red", "and more", "boxes Add"}))
        self.assertEqual(original, list(paths(control._plan_grammar(tok, q))))

    def test_no_numeric_fallback(self):
        with self.assertRaisesRegex(ValueError, "without digits"):
            words._plan_grammar(Tokenizer(), "12 ٣ ² A9 1-day")
        for phrase in ("30 books", "Give away 8", "books Give", "invented"):
            with self.subTest(phrase=phrase), self.assertRaises(ValueError):
                words.planned_problem(PROBLEM, dict(PLAN, condition=phrase))
        self.assertEqual(words.planned_problem(PROBLEM, PLAN), control.planned_problem(PROBLEM, PLAN))

    def test_simulated_batch_has_identical_prompts_and_distinct_legal_choices(self):
        try:
            import torch
        except ImportError:
            self.skipTest("Requires the inference environment")
        tok = Tokenizer()
        requests = [("Gain 7.", "the profit"), ("Lose 45.", "the loss")]
        suffixes = [tok.encode(s) + [9] + tok.encode("add") + [1] for s in ("Gain", "Lose")]
        batches = []

        def simulate(input_ids, attention_mask, prefix_allowed_tokens_fn, **kwargs):
            batches.append((input_ids.tolist(), attention_mask.tolist(), kwargs))
            for i, suffix in enumerate(suffixes):
                prefix = input_ids[i].tolist()
                start = prefix_allowed_tokens_fn(i, input_ids[i])
                digit = ord("7" if i == 0 else "4")
                self.assertEqual(digit in start, len(batches) == 1)
                self.assertNotIn(suffixes[1-i][0], start)
                for j, token in enumerate(suffix):
                    self.assertIn(token, prefix_allowed_tokens_fn(i, torch.tensor(prefix + suffix[:j])))
            return torch.cat((input_ids, torch.tensor(suffixes)), dim=1)

        model = SimpleNamespace(training=False, config=SimpleNamespace(max_position_embeddings=4096),
                                get_input_embeddings=lambda: SimpleNamespace(weight=torch.empty(1)),
                                generate=simulate)
        expected = control.generate_plans(model, tok, requests)
        self.assertEqual(words.generate_plans(model, tok, requests), expected)
        self.assertEqual(batches[0], batches[1])


class WordsCommandTests(TestCase):
    def test_cli_hides_old_number_and_preserves_full_problem(self):
        argv = ["check_integer_step.py", "--case", "demo.json", "--claim", "t = 974", "--retry", "words"]
        stdout = io.StringIO()
        with mock.patch("sys.argv", argv), mock.patch.object(command.Path, "read_text", return_value=json.dumps(CASE)), \
             mock.patch.object(command, "_load", return_value=("model", "tok")), \
             mock.patch.object(words, "generate_plans", return_value=[PLAN]) as plan, \
             mock.patch.object(words, "generate_fresh", return_value=[proposal("30-8")]) as calculate, \
             redirect_stdout(stdout):
            command.main()
        plan.assert_called_once_with("model", "tok", [(PROBLEM, QUANTITY)])
        calculate.assert_called_once_with("model", "tok", [(control.planned_problem(PROBLEM, PLAN), QUANTITY)],
                                          "expression")
        out = json.loads(stdout.getvalue())
        self.assertEqual(out["mode"], "words")
        self.assertEqual(out["initial"]["proposal"], proposal("974"))
        self.assertEqual(out["released"], "t = 22")

    def test_only_refutations_can_trigger_a_plan(self):
        with mock.patch.object(command, "_load") as load, mock.patch.object(words, "generate_plans") as plan:
            for claim in ("t = 22", "unknown"):
                self.assertNotIn("plan", command.check(CASE, claim=claim, retry="words"))
            for initial in (proposal("22"), proposal("2", False)):
                self.assertIsNone(words.words_once(None, None, PROBLEM, QUANTITY, SPEC, initial))
            load.assert_not_called()
            plan.assert_not_called()

    def test_reject_bad_quote_before_calculation_and_block_bad_calculations(self):
        args = (None, None, PROBLEM, QUANTITY, SPEC, proposal("974"))
        with mock.patch.object(words, "generate_plans", return_value=[dict(PLAN, condition="8 books")]), \
             mock.patch.object(words, "generate_fresh") as calculate:
            with self.assertRaisesRegex(ValueError, "without digits"):
                words.words_once(*args)
            calculate.assert_not_called()
        for invalid in (proposal("30+8"), proposal("30-8", False), proposal("30/8")):
            with mock.patch.object(words, "generate_plans", return_value=[PLAN]), \
                 mock.patch.object(words, "generate_fresh", return_value=[invalid]):
                self.assertIsNone(words.words_once(*args)["released"])
