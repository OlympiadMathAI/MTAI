"""Check verifier behavior without downloading a model or touching a GPU."""
from importlib.util import find_spec
import math
from types import SimpleNamespace
import unittest


@unittest.skipUnless(find_spec("torch"), "Step head tests require PyTorch")
class StepHeadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global torch, StepHead, paired_binary_loss
        import torch
        from mtai.step_head import StepHead, paired_binary_loss

    def setUp(self):
        self.enterContext(torch.random.fork_rng(devices=[]))

    def test_initial_logit_matches_digit_difference_with_and_without_bias(self):
        hidden = torch.tensor([[2, 3], [-1, 5]], dtype=torch.float16)
        for biased in (False, True):
            with self.subTest(biased=biased):
                vocab = torch.nn.Linear(2, 3, bias=biased, dtype=torch.float16)
                with torch.no_grad():
                    vocab.weight.copy_(torch.tensor([[0.5, -1], [3, 4], [2, 1]]))
                    if biased:
                        vocab.bias.copy_(torch.tensor([1, -2, 4]))
                logits = vocab(hidden).float()
                head = StepHead.from_digits(vocab, zero=2, one=0)
                with torch.autocast("cpu", dtype=torch.bfloat16):
                    scores = head(hidden)
                torch.testing.assert_close(scores, logits[:, 0] - logits[:, 2])
                restored = StepHead(2, 1)
                restored.load_state_dict(head.state_dict(), strict=True)
                torch.testing.assert_close(restored(hidden), scores)

    def test_masked_tokens_do_not_change_last_prompt_vector(self):
        head = StepHead(2, 1)
        with torch.no_grad():
            head.weight.copy_(torch.tensor([[1, 10]]))
            head.bias.zero_()
        ids = torch.tensor([[99, 99, 6, 4], [6, 4, 18, 19], [99, 2, 3, 5]])
        mask = torch.tensor([[0, 0, 1, 1], [1, 1, 0, 0], [0, 1, 1, 1]])

        def decoder(*, input_ids, attention_mask, position_ids, use_cache):
            self.assertFalse(use_cache)
            torch.testing.assert_close(input_ids, ids)
            torch.testing.assert_close(attention_mask, mask)
            expected = torch.tensor([[0, 0, 0, 1], [0, 1, 0, 0], [0, 0, 1, 2]])
            torch.testing.assert_close(position_ids, expected)
            hidden = torch.stack((input_ids, position_ids), dim=-1).float()
            return SimpleNamespace(last_hidden_state=hidden)

        torch.testing.assert_close(head.score(decoder, ids, mask), torch.tensor([14., 14., 25.]))

    def test_frozen_head_still_passes_gradients_to_decoder(self):
        vocab = torch.nn.Linear(1, 2, bias=False)
        with torch.no_grad():
            vocab.weight.copy_(torch.tensor([[0.], [1.]]))
        ids = torch.tensor([[2, 3], [2, 1]])
        for trainable in (False, True):
            with self.subTest(trainable=trainable):
                head = StepHead.from_digits(vocab, zero=0, one=1, trainable=trainable)
                scale = torch.nn.Parameter(torch.tensor(1.))

                def decoder(*, input_ids, **kwargs):
                    return SimpleNamespace(last_hidden_state=scale * input_ids.unsqueeze(-1))

                scores = head.score(decoder, ids, torch.ones_like(ids))
                paired_binary_loss(scores, torch.tensor([0, 1])).backward()
                self.assertGreater(scale.grad.item(), 0)
                self.assertIsNone(vocab.weight.grad)
                for parameter in head.parameters():
                    self.assertEqual(parameter.requires_grad, trainable)
                    if trainable:
                        self.assertGreater(parameter.grad.abs().sum().item(), 0)
                    else:
                        self.assertIsNone(parameter.grad)

    def test_rank_and_binary_terms_are_averaged_separately(self):
        scores = torch.tensor([1., -2., 3., 2.])
        labels = torch.tensor([1, 0, 0, 1])
        rank = sum(math.log1p(math.exp(x)) for x in (-3, 1)) / 2
        binary = sum(math.log1p(math.exp(x)) for x in (-1, -2, 3, -2)) / 4
        expected = rank + 0.5 * binary
        self.assertAlmostEqual(paired_binary_loss(scores, labels).item(), expected, places=6)
        swapped = [1, 0, 3, 2]
        self.assertAlmostEqual(paired_binary_loss(scores[swapped], labels[swapped]).item(), expected, places=6)

    def test_bad_inputs_fail_before_decoder(self):
        head = StepHead(2, 1)
        for indices in ((0, 0), (-1, 0), (0, 2)):
            with self.subTest(indices=indices), self.assertRaises(ValueError):
                StepHead.from_digits(torch.nn.Linear(2, 2), *indices)
        for shape in ((2,), (2, 1, 2), (2, 3)):
            with self.subTest(shape=shape), self.assertRaises(ValueError):
                head(torch.zeros(shape))
        ids = torch.ones(2, 2, dtype=torch.long)
        for mask in (torch.tensor([[1, 1], [0, 0]]), torch.tensor([[1, 2], [1, 0]]), ids[:1]):
            with self.subTest(mask=mask), self.assertRaises(ValueError):
                head.score(self.fail, ids, mask)
        with self.assertRaises(ValueError):
            head.score(self.fail, ids[:, :0], ids[:, :0])

    def test_invalid_labels_and_incomplete_pairs_raise(self):
        for labels in ([], [1], [1, 1, 0, 0], [0.5, 0.5], [0, 1, 0], [[0, 1]]):
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                y = torch.tensor(labels)
                paired_binary_loss(torch.zeros_like(y).float(), y)
        with self.assertRaises(ValueError):
            paired_binary_loss(torch.zeros(4), torch.tensor([0, 1]))
