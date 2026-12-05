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

## Training experiments

The first experiment selected 500 examples: 405 reached optimizer training,
45 were used for Soup's internal validation, and 50 stayed externally held out.
[Run 002](training-run-002.md) completed 10,125 optimizer-training questions.
[Report 002](evaluations/report-002.md) measured an overall regression: 61/160
complete solutions, versus 87/160 for base and 84/160 for Run 001. The next
experiment should investigate data quality, repetitive output, and training
settings on a separate validation set before another large run. More examples
alone are not an established improvement. The datasets below remain candidates
for future controlled experiments.

[Pilot 003](evaluations/report-003.md) completed this smaller comparison. Its
development gain did not carry over to the locked test: the chosen adapter had
27/32 complete solutions versus 28/32 for the base. It was not promoted.
[Pilot 004](training-pilot-004.md) has 350 reviewed examples for complete
case coverage, bounds and counting, with new development and locked-test sets.
Its free-T4 training and separate test are complete. [Report 004](evaluations/report-004.md)
selected step 14 on development, then measured 26/32 complete test solutions
versus 23/32 for base; on 13 harder test questions it scored 8/13 versus 7/13.
The different harder development subset was weaker under the primary rubric.
Keep the checkpoint experimental while testing broader fresh questions; no
checkpoint reselection or default-model change followed this small comparison.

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
   questions, including Reports 001 and 002; inspect potential paraphrase overlap.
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
   a new comparison under its own report number. Once Report 002 failures guide
   tuning, lock a fresh test set for an unbiased next comparison.

## Later formal-math work

The [Report 002 comparison](evaluations/report-002.md) is complete; it measures
English solutions without Lean. The [bounded repair loop](lean-verifier.md#bounded-proof-repair)
is implemented with an immutable theorem and retained attempts. Its effect on
model-generated formal proofs remains unmeasured.

The [six-case Qwen-to-Lean demonstration](formal-demo.md) passed its controlled
wiring checks, but Qwen returned prose/LaTeX rather than Lean in every proof
stage: 0/5 true propositions were verified. The false control remained rejected.
Producing valid Lean syntax is an immediate limitation; fixtures are not model
accuracy evidence.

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
