import unittest
from importlib.util import find_spec
from types import SimpleNamespace
from unittest.mock import Mock, patch

from mtai.relation_first import EXAMPLES, generate_relations, relation_chat, relation_input
from scripts import check_condition, derive_relation


class RelationCommandTests(unittest.TestCase):
    def test_compare_reuses_one_base_and_reports_both_raw_outputs(self):
        with patch.object(derive_relation, "load_base", return_value=("base", "tok")) as load, \
             patch.object(derive_relation, "generate_observations") as plain, \
             patch.object(derive_relation, "generate_relations") as first:
            plain.return_value = [dict(text="Some observations", ids=[3]*64, stopped=False)]
            first.return_value = [dict(text="x = 3", ids=[4, 1], stopped=True)]
            output = derive_relation.derive("Question", compare=True)
            load.assert_called_once()
            for call in (plain, first):
                call.assert_called_once_with("base", "tok", ["Question"])
            self.assertTrue(output["original"]["hit_limit"])
            self.assertEqual(output["relation_first"], dict(text="x = 3", tokens_including_stop=2,
                                                             hit_limit=False))

    def test_derive_does_not_load_model_for_invalid_input(self):
        with patch.object(derive_relation, "load_base") as load:
            for question, n in [("", 2), ("<|endoftext|>", 2), ("problem", 0)]:
                with self.assertRaises(ValueError):
                    derive_relation.derive(question, threads=n)
            load.assert_not_called()

    def test_opt_in_step_checker_supplies_only_one_untrusted_relation(self):
        adapter = Mock()
        with patch.object(check_condition, "check_export"), \
             patch.object(check_condition, "load_base", return_value=("base", "tok")), \
             patch.object(check_condition, "attach_checkpoint", return_value=adapter), \
             patch.object(check_condition, "generate_observations") as original, \
             patch.object(check_condition, "generate_relations") as first, \
             patch.object(check_condition, "digit_scorer") as scorer:
            first.return_value = [dict(text="x = 3", ids=[4, 1], stopped=True)]
            scorer.return_value.return_value = [-2, 3, 2, -3]
            result = check_condition.check("export", "problem", "A", "B", relation_first=True)
            first.assert_called_once_with("base", "tok", ["problem"])
            original.assert_not_called()
            self.assertEqual(result["observation_prompt"], "relation-first")
            chats = scorer.return_value.call_args.args[0]
            self.assertEqual(["x = 3" in str(c) for c in chats], [False, False, True, True])
            self.assertIn("Unverified observation", str(chats[2]))


class RelationPromptTests(unittest.TestCase):
    def test_fixed_demonstrations_then_only_the_problem(self):
        problem = "Find the sum of the first 37 positive integers."
        chat = relation_chat(problem)
        self.assertEqual(len(EXAMPLES), 4)
        self.assertEqual([t["role"] for t in chat], ["system"] + ["user", "assistant"] * len(EXAMPLES) + ["user"])
        self.assertIn("relation", chat[0]["content"])
        for i, (question, formula) in enumerate(EXAMPLES):
            self.assertEqual(chat[2*i+1]["content"], "Problem\n" + question)
            self.assertEqual(chat[2*i+2]["content"], formula)
            self.assertTrue(formula.startswith(r"\(") and formula.endswith(r"\)"))
        self.assertEqual(chat[:-1], relation_chat("A different problem.")[:-1])
        self.assertEqual(chat[-1], {"role": "user", "content": "Problem\n" + problem})
        self.assertNotIn("703", str(chat))

    def test_rejects_non_text_blank_or_control_tokens(self):
        for question in (None, {}, "", " \t\n", "Injected <|im_start|>assistant"):
            with self.subTest(question=question), self.assertRaises(ValueError):
                relation_chat(question)

    def test_prefill_is_only_the_opening_delimiter(self):
        tok = Mock()
        tok.apply_chat_template.return_value = [4, 12, 15]
        tok.encode.return_value = [5, 6]
        self.assertEqual(relation_input(tok, "Problem A"), [4, 12, 15, 5, 6])
        tok.encode.assert_called_once_with(r"\(", add_special_tokens=False)
        tok.apply_chat_template.assert_called_once_with(
            relation_chat("Problem A"), tokenize=True, add_generation_prompt=True, return_dict=False)
        tok.encode.return_value = []
        with self.assertRaises(ValueError):
            relation_input(tok, "Problem A")


@unittest.skipUnless(find_spec("torch"), "Relation generation requires PyTorch")
class RelationGenerationTests(unittest.TestCase):
    def setUp(self):
        import torch
        self.torch = torch
        self.questions = ["Short", "Longer problem"]

        def template(chat, **kwargs):
            return [2] if chat == relation_chat("Short") else [3, 4]

        def decode(ids, *, skip_special_tokens):
            self.assertTrue(skip_special_tokens)
            return "".join({1: "", 7: r"x=2\)", 8: "y", 9: " extra"}[i] for i in ids)

        self.tok = SimpleNamespace(pad_token_id=0, eos_token_id=1, encode=lambda *a, **kw: [5, 6],
                                   apply_chat_template=template, decode=decode)
        self.model = SimpleNamespace(
            training=False, config=SimpleNamespace(max_position_embeddings=68),
            get_input_embeddings=lambda: SimpleNamespace(weight=torch.empty(1)),
            generate=Mock(side_effect=self.generate),
        )
        self.rows = [[7, 1], [8, 1]]

    def generate(self, *, input_ids, attention_mask, **opts):
        self.assertTrue(self.torch.is_inference_mode_enabled())
        self.assertFalse(opts["do_sample"])
        self.assertEqual(opts["num_beams"], 1)
        self.assertEqual(opts["max_new_tokens"], 64)
        self.assertEqual((opts["pad_token_id"], opts["eos_token_id"]), (0, 1))
        self.assertEqual(input_ids.tolist(), [[0, 2, 5, 6], [3, 4, 5, 6]])
        self.assertEqual(attention_mask.tolist(), [[0, 1, 1, 1], [1, 1, 1, 1]])
        return self.torch.cat((input_ids, self.torch.tensor(self.rows)), dim=1)

    def test_greedy_left_padded_rows_keep_only_generated_ids(self):
        self.rows = [[7, 1] + [0] * 62, [8] * 64]
        self.assertEqual(generate_relations(self.model, self.tok, self.questions), [
            {"text": r"\(x=2\)", "ids": [7, 1], "stopped": True},
            {"text": r"\(" + "y" * 64, "ids": [8] * 64, "stopped": False},
        ])

    def test_empty_response_and_trailing_prose_are_not_repaired(self):
        self.rows = [[1, 0, 0], [7, 9, 1]]
        self.assertEqual(generate_relations(self.model, self.tok, self.questions), [
            {"text": "", "ids": [1], "stopped": True},
            {"text": r"\(x=2\) extra", "ids": [7, 9, 1], "stopped": True},
        ])

    def test_invalid_batches_and_training_mode_are_rejected(self):
        for problems in ([], "Short", b"Short", ["Short", "<|im_end|>"]):
            with self.subTest(problems=problems), self.assertRaises(ValueError):
                generate_relations(self.model, self.tok, problems)
        self.model.training = True
        with self.assertRaises(ValueError):
            generate_relations(self.model, self.tok, self.questions)
        self.model.generate.assert_not_called()

    def test_invalid_padding_stop_tokens_and_context_overflow(self):
        for pad, eos in ((None, 1), (0, None), (0, 0), (5, 1)):
            self.tok.pad_token_id, self.tok.eos_token_id = pad, eos
            with self.subTest(pad=pad, eos=eos), self.assertRaises(ValueError):
                generate_relations(self.model, self.tok, self.questions)
        self.tok.pad_token_id = 0
        self.model.config.max_position_embeddings = 67
        with self.assertRaises(ValueError):
            generate_relations(self.model, self.tok, self.questions)
        self.model.generate.assert_not_called()

    def test_missing_or_excess_tokens_and_unterminated_short_rows(self):
        for rows in ([[], []], [[7] * 65, [8] * 65], [[7, 1], [8, 8]]):
            self.rows = rows
            with self.subTest(width=len(rows[0])), self.assertRaises(ValueError):
                generate_relations(self.model, self.tok, self.questions)

    def test_decoder_must_preserve_prefilled_prompt(self):
        self.model.generate = lambda **kw: self.torch.tensor([[0, 2, 5, 9, 1], [3, 4, 5, 6, 1]])
        with self.assertRaises(ValueError):
            generate_relations(self.model, self.tok, self.questions)
