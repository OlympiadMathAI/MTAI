# Project status

**Current focus: follow the running Report 005 comparison of unchanged Pilot 004
step 14 against the original Qwen base.** The 173-question suite is frozen and
saved private Kaggle version 1 is running on free T4 compute. Pinned dependencies
were verified, base weights loaded, and generation has successfully started.
Full results and blind review remain pending. No new training or default-model change is involved.

## What has been completed

| Work | Result | Evidence |
|---|---|---|
| Independent local solver | Soup LoRA fine-tuning of `Qwen/Qwen2.5-Math-1.5B-Instruct`; local inference works without Gemini. | [Training guide](training.md) |
| First experiment | 500 selected problems: 405 optimizer examples, 45 internal validation, 50 held out. An eight-question diagnostic scored 3/8 complete solutions versus 2/8 for base. | [Report 001](evaluations/report-001.md) |
| Larger training run | 10,125 optimizer examples and 1,266 steps on free Kaggle T4 compute. On the 160-question comparison, Run 002 scored 61/160 complete solutions, Run 001 84/160, and base 87/160. The larger run regressed overall. | [Run 002](training-run-002.md), [Report 002](evaluations/report-002.md) |
| Controlled Pilot 003 | Two learning rates, 144 optimizer examples per arm, and development checkpoint selection. The selected step 12 scored 27/32 complete solutions versus 28/32 for base on its separate test. It was not promoted. | [Report 003](evaluations/report-003.md) |
| Targeted Pilot 004 | 350 reviewed conversations: 315 optimizer examples and 35 internal validation; 40 training steps. Step 14 was selected before testing and scored 26/32 complete solutions versus 23/32 for base. | [Report 004](evaluations/report-004.md) |
| Report 005 preparation | 192 primary reference reviews, 121 independent secondary reviews and 19 adjudications; 173 unchanged references accepted, including 78 labeled level 4/5. Suite and protocol frozen; results pending. | [Report 005](evaluations/report-005.md), [preparation manifest](evaluations/report-005-preparation.json) |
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

1. Follow the [saved private Kaggle run](https://www.kaggle.com/code/farrukhkhayitboev/mtai-report-005-broader-evaluation?scriptVersionId=379746862),
   version 1, using free T4 device 0. Both variants are scheduled to answer all
   **173 frozen questions**, producing **346 planned responses** under the same
   pinned inference protocol. Do not start a duplicate run.
2. Save and audit the outputs, then review every full response with model
   identities hidden. Score final answers and complete reasoning separately.
3. Publish the results in separate [Report 005](evaluations/report-005.md).
   Use the evidence to decide whether the
   candidate warrants promotion or another controlled training experiment.

The 19 reference exclusions include source typos, domain ambiguities and proof
gaps even when the final answer is correct. This was strict filtering of unchanged
sources, not a finding of 19 wrong answers. Assistant review is not certification.
The accepted suite has no Geometry or Counting & Probability dataset labels,
so those categories need additional reviewed data. Further training, automatic formalization, Mathlib
integration, and measured model-generated proof repair remain future work.
See the [broader evaluation plan](evaluations/broader-evaluation-plan.md) for the
frozen protocol and the [roadmap](ROADMAP.md) for longer-term work.

## Where the evidence lives

Start with the [evaluation index](evaluations/README.md) for four completed
reports and the running Report 005. The latest completed results are in
[Report 004](evaluations/report-004.md) and its
[aggregate manifest](evaluations/report-004-results.json).

Private questions, complete generations, review records, adapters, datasets,
result archives and exact completion times remain under
`D:\MTAI\math-core-solver`, primarily in `reports/`, `outputs/`, and `data/`.
Public status pages omit run completion dates. No weights, credentials or
private evaluation contents are included in Git.
