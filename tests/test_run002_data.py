import unittest

from prepare_data import problem_id
from scripts.prepare_run002_data import candidate_pools, select_complete


def row(number, source="one", solution="small"):
    return {"problem": f"Question {number}", "solution": solution, "source": source,
            "question_type": "proof", "problem_is_valid": "Yes", "solution_is_valid": "Yes"}


class TestRun002Selection(unittest.TestCase):
    def test_invalid_rows_duplicates_and_evaluation_are_excluded(self):
        rows = [row(1), row(1), row(2), row(3), row(4), row(5)]
        rows[3]["solution_is_valid"] = "No"
        rows[4]["problem"] += " ![diagram]"
        rows[5]["solution"] = ""
        pools, counts = candidate_pools(rows, {problem_id("Question 2")}, per_source_pool=10)
        self.assertEqual([x["problem"] for x in pools["one"]], ["Question 1"])
        self.assertEqual(counts["rejected"], {"duplicate_problem": 1, "excluded_problem": 1,
                                            "solution_is_valid": 1, "image_reference": 1,
                                            "empty_or_invalid_text": 1})

    def test_seeded_reservoir_selection_is_independent_of_row_order(self):
        rows = [row(i, "one" if i % 2 else "two") for i in range(100)]
        first, _ = candidate_pools(rows, set(), per_source_pool=5)
        second, _ = candidate_pools(reversed(rows), set(), per_source_pool=5)
        self.assertEqual(first, second)
        self.assertEqual({name: len(pool) for name, pool in first.items()}, {"one": 5, "two": 5})

    def test_external_context_and_corrupt_footnote_candidates_are_filtered(self):
        examples = [row(1, solution="By Theorem 10.32 the result follows."),
                    row(2, solution="The result is 3^3[^1]."),
                    row(3, solution="Consider the following diagram."), row(4)]
        pools, counts = candidate_pools(examples, set(), per_source_pool=10)
        self.assertEqual([item["problem"] for item in pools["one"]], ["Question 4"])
        self.assertEqual(counts["rejected"], {"external_numbered_reference": 1,
                                            "footnote_reference": 1, "diagram_reference": 1})

    def test_disallowed_sources_and_meta_solutions_never_enter_pool(self):
        examples = [row(1, "blocked"), row(2, solution="None"),
                    row(3, solution="Translate the text above into English."), row(4)]
        pools, counts = candidate_pools(examples, set(), allowed_sources={"one"})
        self.assertEqual([item["problem"] for item in pools["one"]], ["Question 4"])
        self.assertEqual(counts["rejected"], {"excluded_source": 1, "meta_or_missing_solution": 2})

    def test_prompt_translation_numbered_diagram_and_section_references_are_filtered(self):
        examples = [row(1), row(2, solution="Use Figure 8 for the construction."),
                    row(3, solution="As shown in the figure, the result follows."), row(4), row(5)]
        examples[0]["problem"] += " Translate the text above into English."
        examples[3]["problem"] += " Use the notation of Section 3.3."
        pools, counts = candidate_pools(examples, set())
        self.assertEqual([item["problem"] for item in pools["one"]], ["Question 5"])
        self.assertEqual(counts["rejected"], {"meta_or_missing_solution": 1,
                                            "diagram_reference": 2, "external_numbered_reference": 1})

    def test_full_conversation_length_and_source_cap_apply_before_split(self):
        class Tokenizer:
            def apply_chat_template(self, messages, **kwargs):
                self.assertions = kwargs
                self.messages = messages
                return [1] * (50 if "long" in messages[-1]["content"] else 20)
        tokenizer = Tokenizer()
        pools = {"one": [row(1, solution="long"), row(2), row(3)],
                 "two": [row(4, "two"), row(5, "two")]}
        selected, counts = select_complete(pools, tokenizer, target=2, max_length=32, max_per_source=1)
        self.assertEqual({x["source"] for x in selected}, {"one", "two"})
        self.assertEqual(counts["length_filter_rejected"], {"overlength": 1})
        self.assertTrue(all(x["token_count"] == 20 for x in selected))
        self.assertEqual(tokenizer.assertions, {"tokenize": True, "add_generation_prompt": False, "return_dict": False})
        self.assertEqual([x["role"] for x in tokenizer.messages], ["system", "user", "assistant"])
        self.assertNotIn("Question 1", [x["problem"] for x in selected])

    def test_insufficient_complete_pool_fails_instead_of_shortening_target(self):
        class Tokenizer:
            def apply_chat_template(self, *args, **kwargs):
                return list(range(100))
        with self.assertRaisesRegex(ValueError, "need 2"):
            select_complete({"one": [row(1)]}, Tokenizer(), target=2, max_length=32)

    def test_mapping_tokenizer_shape_is_not_miscounted_as_two_tokens(self):
        class Tokenizer:
            def apply_chat_template(self, *args, **kwargs):
                return {"input_ids": list(range(100)), "attention_mask": [1] * 100}
        with self.assertRaisesRegex(ValueError, "flat token ID list"):
            select_complete({"one": [row(1)]}, Tokenizer(), target=1)


if __name__ == "__main__":
    unittest.main()
