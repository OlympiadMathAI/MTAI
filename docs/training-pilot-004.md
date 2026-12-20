# Pilot 004: cases, bounds and counting

**Status: training, development selection and separate test review are complete.**
The separate formal-workflow demonstration is complete.

The saved Kaggle run is version **378506970** of
[MTAI Pilot 004 - Targeted Training](https://www.kaggle.com/code/farrukhkhayitboev/mtai-pilot-004-targeted-training?scriptVersionId=378506970)
(accessible to its owner). All 40 training steps and 128 development responses
passed the execution audit. [Report 004](evaluations/report-004.md) selects step 14
with 27/32 complete solutions and 28/32 correct answers, versus 26/32 and 27/32 for
base. All checkpoints tied. The harder development subset was weaker under the
primary rubric. Selection was frozen before opening the locked test. The
[private test run](https://www.kaggle.com/code/farrukhkhayitboev/mtai-pilot-004-locked-test?scriptVersionId=378537508)
then found **26/32 complete solutions and 27/32 correct answers** for step 14,
versus **23/32 for both metrics** for base. On 13 harder test questions, complete
solutions were 8/13 versus 7/13. This small comparison supports improvement on
this suite; no checkpoint was reselected and the model default remains unchanged.
Pilot 003's development improvement did not carry over to its separate test.
The selected adapter tied the base on final answers and completed one fewer
solution. Pilot 004 investigates a more focused set of supervised examples.

## Question and planned comparison

Can a small, reviewed dataset emphasizing complete case coverage, numerical
bounds and counting improve complete solutions on new questions?

This is an experiment, not an expected improvement. It starts from the original
`Qwen/Qwen2.5-Math-1.5B-Instruct`, revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. It does not continue an earlier adapter.
All earlier models, datasets, reports and frozen experiment artifacts are retained.

| Setting | Plan |
|---|---|
| Training-side examples | 350 individually reviewed conversations |
| Actual Soup split | 315 optimizer examples; 35 internal validation examples |
| Frozen coverage | 100 cases, 100 bounds, 100 counting, 50 general math |
| Framework | Soup 0.78.0; LoRA rank 16, alpha 32, dropout 0.05 |
| Training | One epoch; learning rate 0.0001; batch 1; accumulation 8; seed 42 |
| Representation | NF4 base during training, FP16 computation; complete chats up to 2,048 tokens |
| Checkpoints | Steps 14, 27 and 40 from the audited 315-example effective split |
| Development comparison | Base and all three checkpoints, 32 questions each |
| Generation | Identical question-only prompt; FP16; greedy; 1,536 new tokens |
| Locked test | 32 separate questions, held locally until a development decision is frozen |
| Compute | Only Kaggle's free T4, using device 0 |

The learning rate matches the arm selected in Pilot 003. The data composition
and number of training examples change, so this is not an isolated causal test
of any one data-quality intervention. Model promotion is never automatic.

## Data review and separation

Candidates come from the locally cached, pinned
[NuminaMath-1.5 source](https://huggingface.co/datasets/project-numina/NuminaMath-1.5/tree/1b05109f9e5c1ad06c0663519502416c30b300f8).
Each accepted example needs a mathematical rationale tied to the exact problem
and solution bytes. A keyword or an answer match cannot establish correctness.
Ambiguous statements, incorrect bounds or arithmetic, omitted required cases,
missing visual context and unsupported claimed code outputs are grounds for
rejection. Review must cover the entire solution. These are assistant reviews,
not human or Lean certification.

Known earlier training, validation and evaluation questions are excluded from
the new training pool. All MATH-500 questions are excluded from training as a
separate precaution. New development and test candidates come from the remaining
MATH-500 pool after earlier exposures are excluded. Exact and conservative lexical
checks reduce overlap; they cannot rule out semantic duplicates or pretraining
overlap. Review decisions, exclusions, source identities and token lengths remain
in the local evidence archive.

The initial 540 candidates received full review: 392 were mathematically
accepted, but only 167 also matched their assigned category. The remaining
accepted rows were not silently relabeled. Another 650 candidates received full
review using stricter question and solution criteria. Across both pools, 788 of
1,190 candidates were mathematically accepted in primary review. Selection also
required the assigned category to be confirmed and any secondary review to agree.
The final 350 include 45 independently second-reviewed examples, with at least
ten in each category. Rejections and category mismatches remain in the evidence
archive. The short solution filter limits the curriculum's difficulty and coverage.

The selected sources are 188 `cn_k12`, 73 `cn_contest`, 65 `orca_math` and
24 `amc_aime` rows. These source labels do not establish equal difficulty or
independent authorship. The optimizer/internal-validation category splits are
90/10 cases, 90/10 bounds, 90/10 counting and 45/5 general math.

The MATH-500 pool available when Pilot 004 was prepared had uneven topic
coverage, including few geometry and counting questions. These splits are not a
balanced survey of all math topics. Development has eight Algebra, two Counting & Probability,
one Geometry, five Intermediate Algebra, seven Number Theory, four Prealgebra
and five Precalculus questions. Eleven are labeled level 4 or 5.

After excluding both Pilot 004 splits, the [broader evaluation inventory](evaluations/broader-evaluation-plan.md)
has 192 unreviewed candidates and no geometry or counting questions. That next
suite is separate from the frozen preparation described here.

The final data and reviewed evaluation references are frozen. The test is stored
separately and must not enter the
training upload, optimizer, internal validation split or development prompts.
Pilot 003's test is historical evidence and is not reused to select checkpoints.

## Prepared artifacts and verification

The [preparation manifest](training-pilot-004-manifest.json) publishes counts,
source identities and artifact hashes without completion dates or test contents.
All 350 full conversations passed a local check using the installed Soup 0.78.0
formatter and the unchanged pinned TRL 0.29.1 collator: prompt tokens are masked,
assistant answers and EOS are supervised, padding is masked, and no example is
truncated. No model was loaded for this check. Local Transformers differs from
the hosted pin, so the training observer checks the actual formatted data again
before optimization.

The ready notebook is
[`notebooks/train_soup_kaggle_pilot004.ipynb`](../notebooks/train_soup_kaggle_pilot004.ipynb).
The local upload files are:

- `D:\MTAI\math-core-solver\notebooks\train_soup_kaggle_pilot004.ipynb`
- `D:\MTAI\math-core-solver\outputs\pilot004-kaggle-20261205\mtai-pilot004-data.zip`

The prepared files were submitted once as a saved run; do not launch a duplicate
while that version is active. To reproduce the workflow later, import the
notebook into a private Kaggle notebook and attach that ZIP as a
private dataset. Enable Internet, choose the free T4 accelerator, and use
**Save Version → Save & Run All** once. The bundle has seven data files and
excludes locked-test questions and answers. The notebook embeds ten source files
and contains no model weights or API keys. Save the resulting
`mtai-pilot004-result.zip` under the local repository before reviewing development
responses. Preparation and software checks do not establish training success or
an accuracy improvement.

## Decision rule

After the development run, reviewers inspect full responses with model identities
hidden and grade final answers and complete solutions separately. Select by:

1. Most complete, valid solutions.
2. Most correct final answers.
3. Prefer the base, then the earlier checkpoint if still tied.

Freeze that decision before running any locked-test generation. If a checkpoint
is selected, compare it with the base once on the separate test using identical
inference settings. A small subset cannot establish broad olympiad accuracy.
Keep the model default unchanged unless later evidence supports a deliberate
promotion. Rejected proposals and failed runs remain part of the record.

## Formal-workflow demonstration

A separate small demonstration exercises Qwen-generated explanations and proof
proposals against explicit, reviewed Lean statements. Gemini ideas are optional;
the free demonstration does not require an API key. The existing restricted
Lean 4 checker verifies the supplied statement only. It cannot certify that an
English problem was translated correctly.

Controlled proof fixtures test the plumbing and rejection paths. They must be
reported separately from actual Qwen generations. A false-statement negative
control must remain rejected. No controlled fixture result counts as model
accuracy, and the demonstration is excluded from the training and evaluation sets.

The completed demonstration verified all five true controlled fixtures, but
**0/5 actual Qwen proof proposals**. Qwen returned prose/LaTeX rather than Lean;
the checker rejected those proposals and the false control. This identifies a
formal-output limitation that the natural-language curriculum does not directly
address. See the [retained demonstration results](formal-demo.md).

[Pilot 003 results](evaluations/report-003.md) · [Architecture](architecture.md)
· [Lean verifier](lean-verifier.md) · [Formal demonstration](formal-demo.md)
