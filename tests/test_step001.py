"""Offline contracts for Step 001. No ML dependencies or access to private problems."""
from copy import deepcopy
from pathlib import Path
import json
import unittest

from mtai.proof_data import TOPICS, fingerprints
from mtai.step001 import (LIMIT, audit_collation, compile_pairs, load_examples, problems, screen,
                          strip_terminator, validate)
from scripts.step001_candidates import package


class Tokenizer:
    """One-character tokens suffice for checking the boundary and failure paths."""
    pad_token_id = 0
    eos_token_id = 1
    eos_token = "\x01"
    all_special_ids = (0, 1)

    def encode(self, text, *, add_special_tokens):
        assert not add_special_tokens
        return list(map(ord, text))

    def apply_chat_template(self, chat, *, add_generation_prompt, tokenize, return_dict=False):
        assert add_generation_prompt and not return_dict
        text = "".join(m["role"] + "\n" + m["content"] + "\n" for m in chat) + "assistant\n"
        return self.encode(text, add_special_tokens=False) if tokenize else text


class Matrix(list):
    def tolist(self):
        return list(self)


class StepTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = load_examples(Path(__file__).resolve().parents[1] / "examples/step001.jsonl")

    def test_symmetric_group(self):
        self.assertEqual(len(self.groups), 8)
        self.assertEqual(len({g["technique"] for g in self.groups}), 8)
        pairs = compile_pairs(self.groups, Tokenizer())
        self.assertEqual(len(pairs), 16)
        for topic in TOPICS:
            self.assertEqual(sum(g["topic"] == topic for g in self.groups), 2)
        for i, g in enumerate(self.groups):
            first, second = pairs[i * 2:i * 2 + 2]
            self.assertEqual(first["chosen"], second["rejected"])
            self.assertEqual(second["chosen"], first["rejected"])
            for row, q in zip((first, second), problems(g), strict=True):
                self.assertEqual(set(row), {"prompt", "chosen", "rejected"})
                self.assertIn(q, row["prompt"])
                self.assertTrue(row["prompt"].endswith("assistant\n" + g["prefix"] + "\n\n"))
                self.assertNotIn(g["reason_a"], row["prompt"])
                self.assertNotIn(g["reason_b"], row["prompt"])

    def test_bad_input(self):
        g = self.groups[0]
        for updates in ({"condition_b": g["condition_a"]}, {"template": "No slot here"},
                        {"step_a": g["step_b"]}, {"prefix": "Text <|im_end|>"},
                        {"prefix": "Text\n\nassistant"}, {"reason_a": " "},
                        {"id": "bad/id"}, {"topic": "irrelevant"}, {"label": "A"}):
            with self.subTest(updates=updates), self.assertRaises(ValueError):
                validate([{**g, **updates}])
        with self.assertRaises(ValueError):
            validate([g, dict(g, id="new-id")])

    def test_exclusions_block_entire_group(self):
        g = self.groups[0]
        q = problems(g)[1]
        for historic in (q, q.upper(), q + " State all equality cases."):
            blocked = screen([g], {fingerprints(historic)[0]: historic})
            self.assertEqual(set(blocked), {g["id"]})
        with self.assertRaises(ValueError):
            screen([g], {"incorrect": q})

    def test_twins_allowed_only_inside_group(self):
        g = self.groups[0]
        h = {fingerprints("An unrelated problem.")[0]: "An unrelated problem."}
        self.assertFalse(screen([g], h))
        other = dict(g, id="other", template=g["template"] + " Include an example.")
        self.assertEqual(set(screen([g, other], h)), {g["id"], "other"})

    def test_collection_keeps_answers_private(self):
        history = {fingerprints("An unrelated problem.")[0]: "An unrelated problem."}
        candidates, demos = self.groups[:-1], self.groups[-1:]
        outputs = package(candidates, demos, history)
        self.assertEqual(outputs, package(candidates[::-1], demos, history))
        raw, private, info = outputs
        mapping = json.loads(private)
        questions = [json.loads(line) for line in raw.splitlines()]
        self.assertEqual(info["statements"], len(candidates) * 2)
        self.assertEqual(set(mapping), {r["id"] for r in questions})
        for row in questions:
            self.assertEqual(set(row), {"id", "problem"})
            self.assertRegex(row["id"], "^[a-f0-9]{64}$")
            link = mapping[row["id"]]
            g = next(g for g in candidates if g["id"] == link["group"])
            self.assertEqual(row["problem"], problems(g)["ab".index(link["side"])])

    def test_teaching_and_history_quarantine(self):
        g, demo = self.groups[:2]
        old = problems(g)[0]
        h = {fingerprints(old)[0]: old}
        with self.assertRaisesRegex(ValueError, "quarantine"):
            package([g], [demo], h)
        with self.assertRaisesRegex(ValueError, "technique"):
            package([dict(g, technique=demo["technique"])], [demo], h)
        with self.assertRaisesRegex(ValueError, "No proposals"):
            package([], [demo], h)

    def test_overflow(self):
        with self.assertRaisesRegex(ValueError, "truncate"):
            compile_pairs([dict(self.groups[0], step_b="x" * LIMIT)], Tokenizer())

    def test_boundary_merge(self):
        class Merged(Tokenizer):
            def encode(self, text, *, add_special_tokens):
                return super().encode(text.replace("\n\nS", "?"), add_special_tokens=False)

        with self.assertRaisesRegex(ValueError, "boundary"):
            compile_pairs([dict(self.groups[0], step_a="Some deduction.")], Merged())

    def test_single_eos_and_exact_branches_required(self):
        expected = dict(prompt_ids=[2, 3], chosen_ids=[5], rejected_ids=[7, 8])
        row = dict(prompt_ids=[2, 3], chosen_ids=[5, 1], rejected_ids=[7, 8, 1])
        self.assertEqual(strip_terminator(expected, row, 1), expected)
        for update in ({"chosen_ids": [5]}, {"rejected_ids": [7, 1]},
                       {"prompt_ids": [3]}, {"rejected_ids": [7, 8, 1, 1]}):
            with self.subTest(update=update), self.assertRaises(ValueError):
                strip_terminator(expected, {**row, **update}, 1)

    def test_physical_masks(self):
        rows = [dict(prompt_ids=[3, 4], chosen_ids=[5], rejected_ids=[7, 8])]
        batch = dict(input_ids=Matrix([[3, 4, 5, 0], [3, 4, 7, 8]]),
                     attention_mask=Matrix([[1, 1, 1, 0], [1, 1, 1, 1]]),
                     completion_mask=Matrix([[0, 0, 1, 0], [0, 0, 1, 1]]))
        audit_collation(rows, batch, 0)
        for key, i, j in (("input_ids", 0, 2), ("input_ids", 1, 3), ("attention_mask", 0, 3),
                          ("completion_mask", 0, 1), ("completion_mask", 0, 3),
                          ("completion_mask", 1, 2)):
            broken = deepcopy(batch)
            broken[key][i][j] ^= 1
            with self.subTest(key=key, i=i, j=j), self.assertRaises(ValueError):
                audit_collation(rows, broken, 0)
