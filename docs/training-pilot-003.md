# Pilot 003: controlled training and checkpoint validation

**Status: development and locked-test reviews complete.**
[Report 003](evaluations/report-003.md) found 27/32 complete solutions for the
selected `lr1e-4-step12` checkpoint versus 28/32 for base on the separate locked
test; both gave 29/32 correct final answers. The development gain of 16/24 versus
14/24 complete solutions was not confirmed. No checkpoint was reselected from
the test scores and the adapter was not promoted.

Private Kaggle saved
version [378311799](https://www.kaggle.com/code/farrukhkhayitboev/mtai-pilot-003-controlled-training?scriptVersionId=378311799)
completed on the free T4 x2 option using only device 0. Both arms completed their
18 optimizer steps. The observed hosted runtime was 5,162.4 seconds.

[Report 002](evaluations/report-002.md) found that Run 002 completed 61/160
solutions, compared with 87/160 for the original Qwen. Pilot 003 tests a smaller,
reviewed dataset with two learning rates and retains intermediate checkpoints.
It does not continue the Run 002 adapter or replace an existing model.

## Prespecified comparison

Both arms start independently from `Qwen/Qwen2.5-Math-1.5B-Instruct`, revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. The only planned difference between
the two training arms is the peak learning rate.

| Setting | Value |
|---|---|
| Learning rates | 0.0001 and 0.00003 |
| Training data target | 160 reviewed NuminaMath-1.5 conversations |
| Optimizer examples per arm | 144 after Soup's 10% internal validation split |
| Training | Soup 0.78.0; one epoch; 18 optimizer steps |
| LoRA | Rank 16, alpha 32, dropout 0.05; attention projections |
| Batch size / accumulation | 1 / 8 |
| Seed | 42 for both arms |
| Training representation | NF4 base weights; FP16 computation; complete chats up to 2,048 tokens |
| Checkpoints | Steps 6, 12, and 18 per arm |
| Development comparison | Original base plus all six checkpoints; 24 questions each, 168 responses |
| Generation | Same question-only prompt, FP16 weights, greedy decoding, 1,536 new tokens |
| Hardware | One device from Kaggle's free T4 x2 option |

The frozen counts match this table. Primary review checked 240 training candidates,
accepted 169 and selected 160; rejected candidates and individual rationales are
retained locally. Second review covered 40 candidates, including 10 rejected items
excluded from the final selection. All retained training chats fit within 523
tokens, so no target is truncated. The 24 development references and 32 locked-test
references were also checked. These are assistant reviews, not human or Lean
certification; the tractable subset is not representative of all math.

The development set contains 11 level-2, six level-3, four level-4 and three level-5
questions. The frozen data-manifest SHA256 is
`9746a082895f3cd2002fd59e8c737c76f0af8ee6a4d7f9b2e6266dccc56c6cd4`.
The uploaded seven-file ZIP is 121,334 bytes, SHA256
`5bbbe3eb48fd32ebb15393b9d5f7d11ece8d3e55e8e5eee699e5bbd6c6b8a63b`.

## Separation of data and evaluation

Training examples are a reviewed subset of the pinned NuminaMath-1.5 pool already
available locally. Reusing these rows is intentional because both pilot arms start
from the original Qwen base. The two arms receive identical rows and ordering.
Soup reserves 16 training-side examples for token-loss validation. The separate
24 development questions never enter either the optimizer or that internal split.

Development questions come from the pinned MATH-500 source, with known prior
training and evaluation questions excluded by normalized question hash. A further
32 questions are frozen locally as a locked test. The test's questions and answers
are absent from the uploaded training bundle. Exact exclusions do not establish
freedom from semantic duplicates or unknown pretraining overlap.

This is a different suite from Reports 001 and 002. Its scores must not be compared
directly with their headline percentages. The test remained unused until the
development selection was frozen; it is now used only for the separate comparison.

## Checks before and during execution

The private bundle pins source, data, model revision, settings and checksums.
The runtime refuses duplicate outputs or a non-T4 GPU. Before optimization, it
checks the actual collated labels for every training/internal-validation row:
system and user tokens are masked, assistant content is supervised, and the
assistant ending token contributes to loss. It checks complete token sequences,
finite gradients, expected steps and matching initialization/data between arms.

Each checkpoint retains its adapter and Trainer state. Optimizer state is omitted
for this short pilot, so these are evaluation snapshots, not exact-resume backups.
Fresh FP16 evaluation processes keep the generation representation the same for
the base and every checkpoint. Full prompts, responses, endings and artifact
identities are retained. Gemini, Lean and execution of model-written code are off.

## Selection rule and interpretation

Automatic final-answer matching is only a preliminary screen. Unrecognized or
ambiguous answers require review; a matching answer does not prove its derivation.
All 168 development responses received full mathematical review with model identity
hidden, grading final answers and complete solutions separately. Independent second
review agreed on all 59 checked responses. Report 003 records the scores, review
coverage and rubric sensitivity using Report 002's distinction between a correct
answer and a valid solution.

The prespecified selection order is:

1. Highest number of complete, mathematically valid development solutions.
2. If tied, highest number of correct final answers.
3. If still tied, retain the base if present; otherwise prefer the lower learning
   rate, then the earlier checkpoint.

The runtime makes no automatic model promotion. If no checkpoint beats the base
under this rule, retain the base and record the negative result. Before making an
improvement claim, evaluate the selected candidate and base once on the fresh
locked test, with identical inference settings and independent response review.

The selected step-12 checkpoint ties step 18 at learning rate 0.0001 and wins on
the earlier-checkpoint rule. Selection is frozen in the local archive; its SHA-256
is `c0afad4e7316e4f1f29d3be35e3b9530fbd1f0ba71be63ebd5ebe9fb43214ccf`.

This small experiment compares learning rates and training stages under one fixed
data selection. It cannot isolate the individual effects of cleaning, dataset
size and distribution relative to Run 002, establish an optimal learning rate,
or demonstrate broad olympiad or formal-proof ability.

## Files and running the notebook

- Preparation: `scripts/prepare_pilot003_data.py` and local review evidence.
- Hosted runtime: `scripts/run_kaggle_pilot003.py` and
  `scripts/capture_pilot003_training.py`.
- Builder: `scripts/build_pilot003_notebook.py`.
- Notebook: `notebooks/train_soup_kaggle_pilot003.ipynb`.
- Private data and launch evidence: `outputs/pilot003-kaggle-20261205/`.
- Local training/development data: `data/pilot-003-20261205/`.
- Separate locked test: `data/evaluation/pilot-003-locked-20261205/`.

Build only after the reviewed data is finalized:

```sh
python scripts/build_pilot003_notebook.py
```

Import the notebook into Kaggle, attach the matching private dataset, enable
Internet and the free T4 accelerator, then use **Save Version → Save & Run All**
once. Download `MTAI/mtai-pilot003-result.zip` into
`D:\MTAI\math-core-solver` after completion. Preserve partial outputs if the run
fails; do not silently restart or treat a partial adapter as complete.

The result archive retains both arms, checkpoints, validation responses, logs and
provenance. Raw data, model weights and private execution logs remain outside Git.

Local preflight passed 12 focused tests, 121 independent data/source/bundle checks,
and actual Soup formatting / pinned TRL collator checks on all 160 training-side
rows. Local tokenization used Transformers 5.24; the hosted runtime pins 5.20.2
and rechecks the actual labels before optimization. Packaging tests exercised
notebook startup with simulated Jupyter arguments, without loading models.
The completed result subsequently passed 2,051 integrity and execution checks.
Those checks establish execution and artifact consistency; mathematical results
and their limits are documented separately in [Report 003](evaluations/report-003.md).

## Locked-test follow-up

The frozen selection was evaluated once against base on 32 previously locked
questions, using the same FP16, greedy, seed-42, 1,536-token inference settings.
[Private saved run 378344763](https://www.kaggle.com/code/farrukhkhayitboev/mtai-pilot-003-locked-test?scriptVersionId=378344763)
completed on the free T4 in 1,400 seconds. All 64 full responses received blinded
assistant mathematical review, with 28 second reviews agreeing on both grades.
The archive passed 701 integrity and execution checks. These are assistant grades,
not human certification or Lean verification.

The selected candidate completed 27/32 solutions versus 28/32 for base, with
29/32 correct final answers each. On the 12 harder level-4/5 questions, it completed
8/12 versus 9/12 and answered 9/12 versus 10/12 correctly. The development gain
was not confirmed; this small selected test does not establish general performance.
The frozen selection and original model default remain unchanged.

The workflow uses `scripts/build_pilot003_test_notebook.py`,
`scripts/run_kaggle_pilot003_test.py`, and
`notebooks/evaluate_pilot003_test_kaggle.ipynb`. Building requires the exact frozen
selection hash and selected checkpoint. Ten focused tests and 84 independent
source/bundle checks passed before launch. Private inputs include only the
selected checkpoint, locked questions/references and a minimal selection receipt.
