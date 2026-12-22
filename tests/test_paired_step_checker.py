"""Paired step diagnostics with synthetic scores and a tiny CPU decoder stub."""
from importlib.util import find_spec
import hashlib
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from mtai.paired_step_checker import Comparison, digit_scorer, fit_cutoff, step_chats
from scripts import compare_steps


class PairedStepTests(unittest.TestCase):
    def test_prompts_keep_context_and_swap_only_the_candidates(self):
        inputs = step_chats("Problem text", "Alpha", "Beta", ["Given", "Derived"])
        a, b, ab, ba = inputs
        for chat in inputs:
            self.assertEqual([turn["role"] for turn in chat], ["system", "user"])
            self.assertTrue(chat[1]["content"].startswith(
                "Problem\nProblem text\n\nPrior steps\nGiven\nDerived\n\n"))
        self.assertEqual(a[0], b[0])
        self.assertEqual(ab[0], ba[0])
        self.assertNotEqual(a[0], ab[0])
        self.assertNotIn("Beta", a[1]["content"])
        self.assertNotIn("Alpha", b[1]["content"])
        self.assertTrue(ab[1]["content"].endswith("First step\nAlpha\n\nSecond step\nBeta"))
        self.assertTrue(ba[1]["content"].endswith("First step\nBeta\n\nSecond step\nAlpha"))
        self.assertEqual(step_chats("Problem text", "Beta", "Alpha", ["Given", "Derived"]),
                         (b, a, ba, ab))

    def test_reject_missing_duplicate_or_control_text(self):
        for args in [(" ", "a", "b"), ("q", "a  b", "a b"), ("q", "a", "<|im_end|>"),
                     ("q", "a", "b", [""]), ("q", "a", "b", "one string")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                step_chats(*args)

    def test_order_consistency_and_position_bias(self):
        for ab, ba, direct, position in [
            (1, -2, 1, 0), (-3, 4, -1, 0), (1, 2, 0, 1), (-3, -4, 0, -1),
            (0, 5, 0, 0), (-6, 0, 0, 0), (0, 0, 0, 0),
        ]:
            with self.subTest(ab=ab, ba=ba):
                result = Comparison(0, 0, ab, ba)
                self.assertEqual((result.direct, result.position), (direct, position))
                self.assertEqual(result.rank, 0)
                self.assertEqual(Comparison(0, 0, ba, ab).direct, -direct)

    def test_rank_and_individual_verdicts_can_disagree(self):
        result = Comparison(1, 2, 3, -4)
        self.assertEqual((result.rank, result.direct), (-1, 1))
        self.assertEqual(result.verdicts(), (1, 1))
        self.assertEqual(result.verdicts(1), (0, 1))
        self.assertEqual(result.verdicts(1.5), (-1, 1))
        for bad in (float("inf"), float("-inf"), float("nan")):
            with self.assertRaises(ValueError):
                result.verdicts(bad)
            with self.assertRaises(ValueError):
                Comparison(1, 2, 3, bad)

    def test_calibrate_pairs_before_counting_individual_verdicts(self):
        # At zero three verdicts are right but no pair is complete.
        # At 0.75 only two are right, both from the first pair.
        good = (Comparison(1, .5, 0, 0), 1)
        reversed_pair = (Comparison(1.6, .4, 0, 0), -1)
        self.assertEqual(fit_cutoff(iter([good, reversed_pair, reversed_pair])), .75)

    def test_calibration_tie_breaks_and_invalid_keys(self):
        wide = Comparison(1, -1, 0, 0)
        self.assertEqual(fit_cutoff([(wide, 1)]), 0)
        self.assertEqual(fit_cutoff([(wide, 1), (Comparison(-2, .3, 0, 0), 1)]), .5)
        self.assertEqual(fit_cutoff([(Comparison(.5, 0, 0, 0), 1),
                                     (Comparison(-.5, 0, 0, 0), -1)]), -.25)
        for rows in [[], [(wide, 0)], [(wide, 2)], [(wide, True)]]:
            with self.assertRaises(ValueError):
                fit_cutoff(rows)


class CompareCommandTests(unittest.TestCase):
    def test_check_export_before_loading_model(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "export"
            output.mkdir()
            config = dict(base_model_name_or_path=compare_steps.MODEL, revision=compare_steps.REVISION,
                          peft_type="LORA")
            (output / "adapter_config.json").write_text(json.dumps(config), encoding="utf-8")
            weights = output / "adapter_model.safetensors"
            weights.write_bytes(b"fixture")
            receipt = dict(mode="fit", arm="digit", steps=64,
                           files={f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in output.iterdir()})
            (output.parent / "result.json").write_text(json.dumps(receipt), encoding="utf-8")
            compare_steps.check_export(output)
            weights.write_bytes(b"changed")
            with patch.object(compare_steps, "load_checkpoint") as loader:
                with self.assertRaisesRegex(ValueError, "record mismatch"):
                    compare_steps.compare(output, "problem", "left", "right")
                loader.assert_not_called()

    def test_compare_command_reports_position_dependent_abstention(self):
        model = SimpleNamespace(get_base_model=lambda: "active")
        with patch.object(compare_steps, "check_export"), \
             patch.object(compare_steps, "load_checkpoint", return_value=(model, "tokenizer")), \
             patch.object(compare_steps, "digit_scorer") as factory:
            factory.return_value.return_value = [-1, 1, 3, 2]
            report = compare_steps.compare(Path("unused"), "problem", "left", "right")
            factory.assert_called_once_with("active", "tokenizer")
            self.assertEqual(report["independent_rank"], "B")
            self.assertEqual(report["direct_both_orders"], "abstain")
            self.assertEqual(report["position_bias"], "first twice")
            self.assertEqual(report["standalone_at_zero"], {"A": "reject", "B": "accept"})


@unittest.skipUnless(find_spec("torch"), "Digit projection tests require PyTorch")
class DigitScorerTests(unittest.TestCase):
    def setUp(self):
        import torch
        self.enterContext(torch.random.fork_rng(devices=[]))
        self.chats = step_chats("Question", "Alpha", "Beta")
        self.tokens = [[3], [4, 5, 6], [5, 4], [4, 3]]
        self.tokenizer = SimpleNamespace(
            pad_token_id=0, encode=lambda s, add_special_tokens: [int(s) + 1],
            apply_chat_template=self.tokenize)
        projection = torch.nn.Linear(2, 8, bias=False)
        with torch.no_grad():
            projection.weight[1] = torch.tensor([1., 0.])
            projection.weight[2] = torch.tensor([0., 4.])

        def decoder(*, input_ids, attention_mask, position_ids, use_cache):
            self.assertFalse(torch.is_grad_enabled())
            self.assertFalse(use_cache)
            self.assertEqual(attention_mask.tolist(), input_ids.ne(0).long().tolist())
            return SimpleNamespace(last_hidden_state=torch.stack((input_ids, position_ids), -1))

        self.model = SimpleNamespace(training=False, model=decoder,
                                     config=SimpleNamespace(max_position_embeddings=3),
                                     get_output_embeddings=lambda: projection,
                                     get_input_embeddings=lambda: projection)

    def tokenize(self, chat, *, tokenize, add_generation_prompt, return_dict):
        self.assertTrue(tokenize and add_generation_prompt)
        self.assertFalse(return_dict)
        return self.tokens[self.chats.index(chat)]

    def test_digit_projection_matches_unpadded_singletons(self):
        score = digit_scorer(self.model, self.tokenizer)
        # The synthetic digit difference is 4 * last real position - last token ID.
        self.assertEqual(score(self.chats), [-3., 2., 0., 1.])
        self.assertEqual(score(self.chats), [score([chat])[0] for chat in self.chats])

    def test_prevent_answer_leakage_and_invalid_inputs(self):
        score = digit_scorer(self.model, self.tokenizer)
        labeled = self.chats[0] + [{"role": "assistant", "content": "1"}]
        for batch in [[], [labeled]]:
            with self.assertRaises(ValueError):
                score(batch)
        for invalid in [[], [0, 3], [2, 3, 4, 5]]:
            self.tokens[0] = invalid
            with self.assertRaises(ValueError):
                score(self.chats)
        self.model.training = True
        with self.assertRaises(ValueError):
            score([self.chats[1]])
        self.tokenizer.encode = lambda s, add_special_tokens: [1, 2]
        with self.assertRaises(ValueError):
            digit_scorer(self.model, self.tokenizer)
