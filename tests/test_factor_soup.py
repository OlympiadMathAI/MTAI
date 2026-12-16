"""Unit checks for the private-to-Soup answer-only SFT boundary."""

from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from scripts import factor_soup as sft


class Tokenizer:
    eos_token_id = 99

    def __init__(self):
        self.full = [1, 99, 2, 99, 3, 4, 5, 6, 99, 7]

    def apply_chat_template(self, messages, *, tokenize, add_generation_prompt, return_dict):
        if len(messages) == 3:
            return self.full
        return self.full[:6 if add_generation_prompt else 4]

    def decode(self, tokens, **kwargs):
        return "answer" if tokens == [5, 6] else "bad"


def batch(**updates):
    arrays = dict(input_ids=[[1, 2, 3], [1, 2, 0]], labels=[[-100, 2, 3], [-100, 2, -100]],
                  attention_mask=[[1, 1, 1], [1, 1, 0]])
    return {k: Mock(tolist=Mock(return_value=v)) for k, v in {**arrays, **updates}.items()}


class FactorSoupTests(unittest.TestCase):
    def setUp(self):
        self.tok = Tokenizer()
        self.row = {"prompt": [{"role": "system", "content": "Task"}, {"role": "user", "content": "Q"}],
                    "answer": "answer"}
        self.chat = sft._chats([self.row]*128)[0]["messages"]
        self.source = dict(input_ids=self.tok.full, attention_mask=[1]*10,
                           labels=[-100]*4 + self.tok.full[4:])

    def test_exact_answer_and_terminator(self):
        self.assertEqual(self.chat[:-1], self.row["prompt"])
        self.assertEqual(self.chat[-1], dict(role="assistant", content="answer"))
        result = sft._exact_feature(self.tok, self.chat, self.source)
        self.assertEqual(result["input_ids"], self.tok.full)
        self.assertEqual(result["labels"], [-100]*6 + [5, 6, 99, -100])
        self.assertEqual(result["assistant_masks"], [0]*6 + [1, 1, 1, 0])

    def test_rejects_bad_split_or_chats(self):
        for rows in ([self.row]*127, [dict(self.row, answer=" ")]*128,
                     [dict(self.row, prompt=self.row["prompt"][1:])]*128):
            with self.assertRaises(ValueError):
                sft._chats(rows)

    def test_rejects_truncation_missing_labels_or_prompt_leakage(self):
        for change in (dict(input_ids=self.tok.full[:-1]), dict(attention_mask=[1]*9 + [0]),
                       dict(labels=[1]+self.source["labels"][1:]),
                       dict(labels=[-100]*6+[5, 6, -100, -100]),
                       dict(labels=[-100]*7+[6, 99, -100])):
            with self.assertRaises(ValueError):
                sft._exact_feature(self.tok, self.chat, {**self.source, **change})
        for full in ([1, 99, 2, 99, 3, 4, 5, 6, 7], [1, 99, 2, 99, 3, 4, 99, 6, 99],
                     [1, 99, 2, 99, 3, 4, 6, 5, 99], self.tok.full + [7]*1015):
            self.tok.full = full
            with self.assertRaises(ValueError):
                sft._exact_feature(self.tok, self.chat, dict(input_ids=full, attention_mask=[1]*len(full),
                                                            labels=[-100]*4+full[4:]))

    def test_collator_padding_cannot_add_loss(self):
        features = [dict(input_ids=[1, 2, 3], labels=[-100, 2, 3], attention_mask=[1]*3),
                    dict(input_ids=[1, 2], labels=[-100, 2], attention_mask=[1]*2)]
        sft._audit_batch(features, batch(), 0)
        for changes in (dict(labels=[[-100, 2, 3], [-100, 2, 0]]),
                        dict(attention_mask=[[1]*3, [1]*3]),
                        dict(input_ids=[[1, 2, 3], [1, 2, 99]])):
            with self.assertRaises(ValueError):
                sft._audit_batch(features, batch(**changes), 0)

    def test_loss_and_actual_update_count(self):
        logs = [{"step": i, "loss": 1/i} for i in range(1, 33)] + [{"train_loss": .127}]
        state = SimpleNamespace(epoch=2., global_step=32, log_history=logs)
        stats = sft._metrics(state, 32)
        self.assertEqual((stats["optimizer_steps"], stats["training_loss"]), (32, .127))
        self.assertEqual(len(stats["step_losses"]), 32)
        with self.assertRaises(RuntimeError):
            sft._metrics(state, 31)
        logs[3]["loss"] = float("nan")
        with self.assertRaises(RuntimeError):
            sft._metrics(state, 32)
        logs.pop(3)
        with self.assertRaises(RuntimeError):
            sft._metrics(state, 32)


if __name__ == "__main__":
    unittest.main()
