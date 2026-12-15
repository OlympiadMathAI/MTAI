import unittest
from unittest.mock import patch

from scripts import evaluate_finite_revision as experiment
from scripts.replay_pair_repair import repair_pairs, replay


class RevisionTests(unittest.TestCase):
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
