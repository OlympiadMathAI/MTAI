from copy import deepcopy
from importlib.util import find_spec
from types import SimpleNamespace
import unittest

from scripts import sample_finite_rewards as sampling


class TinyTokenizer:
    eos_token_id = 99

    def decode(self, tokens, skip_special_tokens):
        return {1: "[[2,3],[3,2]]", 2: "[[2,3]]", 3: "[[3,2],[2,3]]",
                4: "[6,1,1]", 5: "[]"}[tokens[0]]


class SamplingTests(unittest.TestCase):
    def setUp(self):
        self.cases = [{"kind": "pairs", "params": [6, 2, 2]},
                      {"kind": "minimum", "params": [4]}]
        self.prompts = [[5, 7], [8]]
        self.tok = TinyTokenizer()
        # One complete list, six repairable misses, then an equivalent list.
        self.ids = [[1, 99]] + [[2, 99]] * 6 + [[3, 99]] + [[4, 99]] * 8
        self.rows = sampling.build_rows(self.cases, self.prompts, self.ids, self.tok)

    def test_one_group_per_prompt_with_no_repair_credit(self):
        self.assertEqual([a["reward"] for a in self.rows[0]["attempts"]], [1] + [0] * 6 + [1])
        self.assertEqual([a["reward"] for a in self.rows[1]["attempts"]], [1] * 8)
        counts = sampling.summarize(self.rows)
        self.assertEqual((counts["all_correct"], counts["mixed"], counts["all_wrong"]), (1, 1, 0))
        self.assertEqual(counts["any_correct"], 2)
        self.assertEqual(counts["rewards"], 10)
        self.assertEqual(counts["distinct_texts"], 4)
        self.assertEqual(sampling.summarize(self.rows, 1)["mixed"], 0)
        self.assertEqual(sampling.summarize(self.rows, 4)["mixed_finished"], 1)

    def test_mixed_only_due_to_cap_is_flagged(self):
        ids = [[1] * sampling.finite.LIMIT] + [[1, 99]] * 7 + [[5, 99]] * 8
        rows = sampling.build_rows(self.cases, self.prompts, ids, self.tok)
        result = sampling.summarize(rows)
        self.assertEqual(result["capped"], 1)
        self.assertEqual(result["mixed"], 1)
        self.assertEqual(result["mixed_finished"], 0)
        self.assertEqual(result["all_wrong"], 1)
        self.assertEqual(result["any_correct"], 1)
        self.assertEqual(sampling.summarize(rows, 1)["any_correct"], 0)

    def test_corrupted_resumes_fail(self):
        sampling.validate_saved(self.rows, self.cases, self.prompts, self.tok)
        for mutation in (
            lambda rows: rows[1]["attempts"].pop(),
            lambda rows: rows[0]["attempts"][1].update(reward=1),
            lambda rows: rows[0]["attempts"][0].update(text="[]"),
            lambda rows: rows[0]["attempts"][0].update(tokens=[1, 99, 2]),
            lambda rows: rows[0].update(input_ids=[7]),
            lambda rows: rows[1].update(messages=[]),
            lambda rows: rows.reverse(),
        ):
            changed = deepcopy(self.rows)
            mutation(changed)
            with self.assertRaises(ValueError):
                sampling.validate_saved(changed, self.cases, self.prompts, self.tok)

    def test_missing_attempts_and_premature_stops_fail(self):
        with self.assertRaises(ValueError):
            sampling.build_rows(self.cases, self.prompts, self.ids[:-1], self.tok)
        for ids in ([], [1], [1] * sampling.finite.LIMIT + [99]):
            with self.assertRaises(ValueError):
                sampling.score_attempt(self.cases[0], ids, self.tok)
        for count in (0, sampling.ATTEMPTS + 1):
            with self.assertRaises(ValueError):
                sampling.summarize(self.rows, count)


@unittest.skipUnless(all(find_spec(name) for name in ("torch", "transformers", "peft")),
                     "Run with the local inference environment to check cached sampling")
class CacheTests(unittest.TestCase):
    def test_random_tiny_qwen_matches_unbatched_uncached_sampling(self):
        """No pretrained weights, network or GPU required."""
        import torch
        from peft import LoraConfig, get_peft_model
        from transformers import Qwen2Config, Qwen2ForCausalLM

        class Tokenizer:
            eos_token_id = 39
            pad_token_id = 0

            def get_vocab(self):
                symbols = list("0123456789") + ["[", "]", ",", "[[", "]]", "],[", "[]"]
                return {symbol: i for i, symbol in enumerate(symbols, 1)}

            def pad(self, mapping, **kwargs):
                prompts = mapping["input_ids"]
                width = max(map(len, prompts))
                ids = torch.tensor([[0] * (width - len(p)) + p for p in prompts])
                return SimpleNamespace(input_ids=ids, attention_mask=(ids != 0).long())

        self.addCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(341)
            config = Qwen2Config(vocab_size=48, hidden_size=32, num_attention_heads=4,
                                 num_key_value_heads=2, num_hidden_layers=2, intermediate_size=64,
                                 max_position_embeddings=256, pad_token_id=0, eos_token_id=39, bos_token_id=38)
            adapter = LoraConfig(task_type="CAUSAL_LM", r=2, target_modules=["q_proj", "v_proj"],
                                 init_lora_weights=False)
            model = get_peft_model(Qwen2ForCausalLM(config), adapter).eval()
        prompts = [[33, 34], [25, 26, 27, 28, 29], [21, 22, 23], [17, 18, 19, 20]]
        kinds = ["pairs", "iterate", "minimum", "steps"]
        tok = Tokenizer()
        start = 8
        grouped = sampling.sample_tokens(model, tok, prompts, kinds, start)
        self.assertEqual(grouped, sampling.sample_tokens(model, tok, prompts, kinds, start))
        self.assertEqual(grouped, sampling.sample_tokens(model, tok, prompts, kinds, start, compact=True))
        self.assertEqual(len(grouped), len(prompts) * sampling.ATTEMPTS)
        self.assertGreater(len(set(map(tuple, grouped))), len(prompts))
        allowed = sampling.finite.array_constraint(tok, 0, kinds)
        with torch.inference_mode():
            for j, attempt in enumerate(grouped):
                i = j // sampling.ATTEMPTS
                ids = []
                rng = torch.Generator().manual_seed(sampling.SEED + start * sampling.ATTEMPTS + j)
                for _ in range(sampling.finite.LIMIT):
                    inputs = torch.tensor([prompts[i] + ids])
                    logits = model(input_ids=inputs, use_cache=False).logits[0, -1]
                    choices = allowed(i, torch.tensor(ids, dtype=torch.long))
                    probs = (logits[choices] / sampling.TEMPERATURE).softmax(0)
                    ids.append(choices[torch.multinomial(probs, 1, generator=rng).item()])
                    if ids[-1] == tok.eos_token_id:
                        break
                self.assertEqual(ids, attempt)
