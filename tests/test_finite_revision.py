from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import evaluate_finite_revision as experiment
from scripts.replay_pair_repair import repair_pairs, replay


class RevisionTests(unittest.TestCase):
    def test_draft_only_run_has_no_revision_or_feedback(self):
        cases = [{"kind": "pairs", "params": [6, 2, 2]}]
        draft = {"text": "[[2,3]]", "messages": experiment.messages(cases[0]),
                 "eos": True, "tokens": [1, 99]}
        with patch.object(experiment, "generate_batch", return_value=[draft]) as generate:
            rows = experiment.run_batch(None, None, cases, True, drafts_only=True)
        generate.assert_called_once_with(None, None, [draft["messages"]], ["pairs"], True)
        self.assertEqual(set(rows[0]), {"case", "draft"})
        self.assertEqual(experiment.summarize(rows, drafts_only=True),
                         {"cases": 1, "draft": {"pass": 0, "fail": 1, "unknown": 0}})
        with self.assertRaisesRegex(ValueError, "conditions"):
            experiment.validate_batch(rows, cases, type("Tok", (), {"eos_token_id": 99}))
        self.assertEqual(replay(cases[0], draft)["status"], "repaired")

    def test_empty_reference_is_distinct_from_abstention(self):
        task = {"kind": "pairs", "params": [21, 4, 4]}
        for text, expected in (("[]", "kept"), ("[[3,7]]", "repaired"), ("", "abstained")):
            result = {"text": text, "eos": bool(text)}
            result["check"] = experiment.score(task, result)
            repaired = replay(task, result)
            self.assertEqual(repaired["status"], expected)
            if expected != "abstained":
                self.assertEqual(repaired["answer"], [])

    def test_resume_requires_original_manifest(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            manifest = {"limit": 80}
            experiment.prepare_output(path, manifest)
            experiment.prepare_output(path, manifest)
            with self.assertRaisesRegex(ValueError, "settings changed"):
                experiment.prepare_output(path, {"limit": 81})
            orphan = path / "orphan"
            orphan.mkdir()
            (orphan / "base-000.json").write_text("[]", encoding="utf8")
            with self.assertRaisesRegex(ValueError, "without a manifest"):
                experiment.prepare_output(orphan, manifest)
            self.assertFalse((orphan / "manifest.json").exists())

    def test_saved_batches_are_rechecked(self):
        class Tokenizer:
            eos_token_id = 99

            def decode(self, ids, skip_special_tokens):
                return "[8,7]" if ids == [1] else "[]"

        case = {"kind": "iterate", "params": [10, 2]}
        result = {"text": "[8,7]", "tokens": [1, 99], "eos": True}
        result["check"] = experiment.score(case, result)
        row = {"case": case, "draft": dict(result, messages=experiment.messages(case))}
        for arm, feedback in (("generic", experiment.GENERIC), ("guided", result["check"]["feedback"])):
            row[arm] = dict(result, messages=experiment.messages(case, result["text"], feedback))
        experiment.validate_batch([row], [case], Tokenizer())
        for arm, field, value in (
            ("draft", "eos", False), ("draft", "tokens", [1, 99, 99]),
            ("generic", "text", "[]"), ("guided", "messages", row["generic"]["messages"]),
            ("guided", "check", {"verdict": "fail"}), ("guided", "tokens", [2, 99]),
        ):
            with self.subTest(arm=arm, field=field), self.assertRaises(ValueError):
                changed = deepcopy(row)
                changed[arm][field] = value
                experiment.validate_batch([changed], [case], Tokenizer())

    def test_constrained_budget_includes_compact_delimiters_and_stop(self):
        # [[2,3],[3,2]] takes nine grammar tokens plus EOS.
        cases = [{"kind": "pairs", "params": [6, 2, 2]}]
        with patch.object(experiment, "LIMIT", 10):
            experiment.validate_suite(cases, True)
        with patch.object(experiment, "LIMIT", 9):
            with self.assertRaisesRegex(ValueError, "token budget"):
                experiment.validate_suite(cases, True)
            experiment.validate_suite(cases, False)

    def test_repair_respects_asymmetric_bounds_and_gaps(self):
        case = {"kind": "pairs", "params": [42, 3, 6]}
        # (2,21) violates x, (14,3) violates y but its reverse works.
        self.assertEqual(repair_pairs((42, 3, 6), [[2, 21], [14, 3], [3, 14], [6, 6]]),
                         [[3, 14]])
        for text, status in (
            ("[[14,3]]", "abstained"),
            ("[[14,3],[7,6]]", "repaired"),
            ("[[3,14],[6,7],[7,6]]", "kept"),
            ("missing", "abstained"),
        ):
            draft = {"text": text, "eos": True}
            draft["check"] = experiment.score(case, draft)
            result = replay(case, draft)
            self.assertEqual(result["status"], status)
            self.assertEqual("answer" in result, status != "abstained")

    def test_each_revision_gets_only_the_original_draft(self):
        cases = [{"kind": "iterate", "params": [10, 2]}, {"kind": "minimum", "params": [8]}]
        outputs = iter([["[8,7,1]", "[24,3,1]"], ["[8,7,1]", "[8,7]", "[24,3,1]", "[30,1,1,1]"]])

        def generate(_model, _tokenizer, chats, kinds, constrained):
            self.assertTrue(constrained)
            self.assertEqual(len(chats), len(kinds))
            return [{"text": text, "messages": chat, "tokens": [1], "eos": True}
                    for text, chat in zip(next(outputs), chats, strict=True)]

        with patch.object(experiment, "generate_batch", generate):
            rows = experiment.run_batch(None, None, cases, True)
        for row in rows:
            draft = row["draft"]
            generic, guided = (row[arm]["messages"] for arm in ("generic", "guided"))
            self.assertEqual(generic[:-1], guided[:-1])
            self.assertEqual(generic[:-1], draft["messages"] + [
                {"role": "assistant", "content": draft["text"]}])
            self.assertEqual(generic[-1]["content"], experiment.GENERIC + " " + experiment.REVISION)
            self.assertEqual(guided[-1]["content"], draft["check"]["feedback"] + " " + experiment.REVISION)
        counts = experiment.summarize(rows)
        self.assertEqual(counts["guided"]["fixed"], 1)
        self.assertEqual(counts["generic"]["spoiled"], 1)

    def test_cap_prevents_partial_credit_even_if_prefix_is_valid(self):
        result = experiment.score({"kind": "iterate", "params": [10, 2]},
                                  {"text": "[8,7]", "eos": False})
        self.assertEqual(result["verdict"], "unknown")

    def test_grammar_allows_incorrect_numbers_and_variable_lengths(self):
        class Tokenizer:
            eos_token_id = 99
            vocab = {s: i for i, s in enumerate(list("0123456789") +
                                               ["[", "]", ",", "[[", "]]", "],[", "[]"])}

            def get_vocab(self):
                return self.vocab

        class Prefix(list):
            def tolist(self):
                return list(self)

            def __getitem__(self, key):
                return Prefix(super().__getitem__(key))

        allowed = experiment.array_constraint(Tokenizer(), 1, ["iterate", "pairs"])
        for index, pieces in (
            (0, ["[", "0", "]"]),
            (0, ["[", "1", "3", ",", "5", ",", "6", "]"]),
            (1, ["[[", "1", ",", "1", "],[", "1", ",", "1", "]]"]),
            (1, ["[]"]),
        ):
            prefix = Prefix([123])
            for piece in pieces:
                self.assertIn(Tokenizer.vocab[piece], allowed(index, prefix))
                prefix.append(Tokenizer.vocab[piece])
            self.assertEqual(allowed(index, prefix), [Tokenizer.eos_token_id])
