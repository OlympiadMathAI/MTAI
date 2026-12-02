# MTAI roadmap

MTAI is an experimental math workflow. Work is organized around reproducible
evidence: preserve a baseline, make one change, and evaluate the new result.

## Existing baseline

- Soup fine-tuning and local inference for
  `Qwen/Qwen2.5-Math-1.5B-Instruct`, including a saved rank-16 LoRA adapter.
- Free Kaggle and Colab training notebooks, data preparation, export tooling,
  and an offline integration check.
- A fixed first diagnostic, preserved as [Report 001](evaluations/report-001.md).
  It scored 3/8 complete solutions for the adapter and 2/8 for the base. Both
  scored 0/2 on the proof questions.

## Three-part workflow

The first integration joins optional Gemini ideas, local Qwen generation, and
Lean 4 proof checking. Its acceptance criteria are concrete:

- One local CLI can run the stages and retain their separate artifacts.
- Qwen remains usable without a Gemini key.
- A supplied formal theorem and proof can be checked without loading a model.
- Correct example proofs pass; wrong proofs, placeholders, unsupported source,
  and unavailable or timed-out checks never receive a verified status.
- Documentation distinguishes the proved formal statement from the original
  natural-language problem.

See [architecture](architecture.md) and the [verifier guide](lean-verifier.md).
Integration tests measure the software contract; they are not a benchmark of
Qwen's ability to write Lean proofs.

## Next training experiment: 10,000+ retained questions

The first experiment selected 500 examples: 405 reached optimizer training,
45 were used for Soup's internal validation, and 50 stayed externally held out.
The next target is **at least 10,000 distinct optimizer-training questions after
all filtering and validation splits**.

| Candidate dataset | Published scale | Intended use |
|---|---|---|
| [NuminaMath-1.5](https://huggingface.co/datasets/project-numina/NuminaMath-1.5) | 896,215 problem/solution rows | First choice; already supported by the preparation pipeline. |
| [OpenMathInstruct-2](https://huggingface.co/datasets/nvidia/OpenMathInstruct-2) | About 14 million solution pairs over roughly 600,000 questions | Complementary exact-answer and competition practice after field conversion and quality checks. |
| [OpenR1-Math-220k](https://huggingface.co/datasets/open-r1/OpenR1-Math-220k) | 225,129 problem records, with multiple traces | Later experiment; questions overlap NuminaMath and long traces need careful selection. |

Published row counts are not counts of unique usable training questions.
NuminaMath and OpenR1 declare Apache-2.0; OpenMathInstruct-2 declares CC-BY-4.0.
Pin dataset revisions and retain applicable attribution and provenance before
preparing or distributing artifacts.

1. Select a topic- and source-balanced candidate pool, initially around 15,000
   to 20,000 examples, with an explicit scan budget.
2. Deduplicate questions before splitting. Exclude all saved evaluation
   questions, including Report 001; inspect potential paraphrase overlap.
3. Review a sample of solutions independently. Validity labels alone do not
   guarantee a correct proof.
4. Keep complete examples that fit the saved tokenizer's budget. The current
   training limit is 2,048 tokens and the model context is 4,096; do not cut off
   proof endings to reach a desired count.
5. Count retained optimizer examples after both validation splits. Before
   length filtering, two 90/10 splits retain about 81%, so 10,000 selected rows
   alone would yield about 8,100 optimizer examples.
6. Measure throughput on a small run before scheduling the larger free-GPU
   experiment. Quota, retained token count, and checkpoint recovery determine
   feasibility. No paid compute is part of this plan.
7. Save to new data and model directories, retain the first adapter, and publish
   a new comparison as Report 002.

## Later formal-math work

The [Report 002 protocol](evaluations/report-002.md) now freezes a 160-question
three-model comparison. The [bounded repair loop](lean-verifier.md#bounded-proof-repair)
is implemented with an immutable theorem and retained attempts. These are
evaluation and software capabilities; model improvement remains unmeasured.

- Build a separate suite of reviewed Lean statements covering progressively
  harder arithmetic, algebra, and proof tasks.
- Measure formalization correctness separately from proof success. Record
  rejected, timed-out, and unsupported attempts in the denominator.
- Evaluate a pinned mathlib integration before expanding beyond the initial
  standard-library checker.
- Measure the implemented bounded proof repair against a fixed formal suite
  before choosing dedicated formal-proof training data.

No date or accuracy target is promised for these research steps. More data and
more components must demonstrate their value in held-out evaluation.
