# Project status

**Current focus: prepare a broader evaluation of Pilot 004 step 14 against the
original Qwen base before more training or a default-model change.** The candidate
inventory is complete. Reference review, the final suite, and GPU execution are
still pending; no broader evaluation job has been launched.

## What has been completed

| Work | Result | Evidence |
|---|---|---|
| Independent local solver | Soup LoRA fine-tuning of `Qwen/Qwen2.5-Math-1.5B-Instruct`; local inference works without Gemini. | [Training guide](training.md) |
| First experiment | 500 selected problems: 405 optimizer examples, 45 internal validation, 50 held out. An eight-question diagnostic scored 3/8 complete solutions versus 2/8 for base. | [Report 001](evaluations/report-001.md) |
| Larger training run | 10,125 optimizer examples and 1,266 steps on free Kaggle T4 compute. On the 160-question comparison, Run 002 scored 61/160 complete solutions, Run 001 84/160, and base 87/160. The larger run regressed overall. | [Run 002](training-run-002.md), [Report 002](evaluations/report-002.md) |
| Controlled Pilot 003 | Two learning rates, 144 optimizer examples per arm, and development checkpoint selection. The selected step 12 scored 27/32 complete solutions versus 28/32 for base on its separate test. It was not promoted. | [Report 003](evaluations/report-003.md) |
| Targeted Pilot 004 | 350 reviewed conversations: 315 optimizer examples and 35 internal validation; 40 training steps. Step 14 was selected before testing and scored 26/32 complete solutions versus 23/32 for base. | [Report 004](evaluations/report-004.md) |
| Three-component workflow | Optional Gemini ideas, local Qwen generation, and Lean 4 checking through one CLI, with separate saved evidence. | [Architecture](architecture.md) |
| Formal proof checking | Pinned Lean 4.36.0/Std verifier and bounded proof repair are implemented. Five true controlled fixtures passed and the false control was rejected; actual Qwen proposals verified 0/5 true statements. | [Formal demonstration](formal-demo.md), [verifier guide](lean-verifier.md) |
| Result preservation | Training and evaluation exports, frozen selections, full responses, grades, and checksums are retained locally. Public reports publish aggregate outcomes and evidence hashes. | [Evaluation index](evaluations/README.md) |

The training experiments start independently from the original pinned base;
their example counts must not be added together as cumulative training of one
adapter. Report scores use different question sets; compare models within each
report. Natural-language solutions were reviewed by assistants, not certified
by a human panel or Lean.

## The model under evaluation

- **Base:** `Qwen/Qwen2.5-Math-1.5B-Instruct`, approximately 1.5 billion parameters.
- **Pinned revision:** `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`.
- **Candidate:** Pilot 004 `lr1e-4-step14`, a rank-16 Soup LoRA adapter trained
  from the original base, not continued from Run 002 or Pilot 003.
- **Latest separate test:** 26/32 complete solutions and 27/32 correct answers,
  versus 23/32 on both metrics for base. On 13 level-4/5 questions: 8/13 complete
  solutions versus 7/13 for base.
- **Default:** the existing local `outputs/math-soup/` adapter is unchanged.
  Publishing the experiment on `main` does not promote its weights.

Pilot 004's harder development subset was weaker than base under the primary
rubric, even though its separate test improved. These small, different subsets
do not establish a broad harder-math gain. Gemini and Lean are separate
components; neither is part of the saved Qwen adapter.

## What we are trying next

1. Review the remaining **192 candidate questions and reference solutions**.
   Of these, **92** carry dataset difficulty labels 4 or 5. This is an inventory,
   not a finalized test: none has yet been accepted through this new review.
2. Freeze all accepted questions, references, exclusions, grading rules and
   inference settings before generating new model answers.
3. Compare the **unchanged Pilot 004 step 14** with the **same original base**
   on every accepted question, using only free Kaggle T4 compute. Save outputs
   locally and review full reasoning with model identities hidden.
4. Publish a separate broader-evaluation report. Use it to decide whether the
   candidate warrants promotion or another controlled training experiment.

The current pool has no geometry or counting questions, so those topics need
additional reviewed data. Further training, automatic formalization, Mathlib
integration, and measured model-generated proof repair remain future work.
See the [broader evaluation plan](evaluations/broader-evaluation-plan.md) for the
inventory and the [roadmap](ROADMAP.md) for longer-term work.

## Where the evidence lives

Start with the [evaluation index](evaluations/README.md) for all four numbered
reports and their public summaries. The latest results are in
[Report 004](evaluations/report-004.md) and its
[aggregate manifest](evaluations/report-004-results.json).

Private questions, complete generations, review records, adapters, datasets,
result archives and exact completion times remain under
`D:\MTAI\math-core-solver`, primarily in `reports/`, `outputs/`, and `data/`.
Public status pages omit run completion dates. No weights, credentials or
private evaluation contents are included in Git.
