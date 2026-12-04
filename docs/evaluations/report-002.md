# Report 002: three-model harder-math comparison

**Completed December 4, 2026.** The 10,125-example Run 002 adapter performed
worse overall on this frozen suite: **61/160 complete solutions**, compared with
**87/160 for base Qwen** and **84/160 for Run 001**. More training data did not
produce a stronger solver in this experiment. These are assistant-graded results,
not human-certified accuracy or Lean-verified proofs.

## Results

| Metric | Base Qwen | Run 001 · 405 training examples | Run 002 · 10,125 training examples |
|---|---:|---:|---:|
| Correct final answers | 85/140 (60.7%) | 89/140 (63.6%) | 64/140 (45.7%) |
| Complete solutions, including proofs | **87/160 (54.4%)** | **84/160 (52.5%)** | **61/160 (38.1%)** |
| Valid complete English proofs | 11/20 (55%) | 1/20 (5%) | 5/20 (25%) |
| Token-limit endings | 5/160 | 33/160 | 21/160 |
| Missing outputs / generation errors | 0 / 0 | 0 / 0 | 0 / 0 |
| Unassessable final answers | 6/140 | 8/140 | 19/140 |
| Strict solution-marker failures | 160/160 | 160/160 | 21/160 |

A correct final answer can accompany incorrect or incomplete reasoning. The
complete-solution score includes both the 140 answer questions and the 20 proofs.
Formatting is scored independently and does not remove mathematical credit.
The marker check requires `<<<BEGIN_SOLUTION>>>`, a later `<<<END_SOLUTION>>>`,
and nonempty content between them, as implemented in [the output parser](../../solver_prompt.py).
It does not check mathematical notation or correctness.
A response ending at the token limit can still earn credit if its proof or solution
was complete before the repeated or truncated tail.

Run 002 lost 26 complete solutions relative to base (16.25 percentage points)
and 23 relative to Run 001 (14.375 points). On paired questions, it solved seven
that base did not, while base solved 33 that Run 002 did not. Compared with
Run 001, the corresponding counts were eight and 31. Run 002 improved English
proofs from 1/20 to 5/20 relative to Run 001, but base still scored 11/20.
These observations concern this selected suite and inference budget; they do not
identify the cause of the regression.

Both adapters start independently from
**`Qwen/Qwen2.5-Math-1.5B-Instruct`** at revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`.
Run 002 did **not** continue Run 001. See the [training record](../training-run-002.md)
and [machine-readable results](report-002-results.json).
[Report 001](report-001.md) remains unchanged and used different questions and settings.

## Complete solutions by MATH subject

Each cell is out of 20 answer questions; the separate proof set is excluded.

| Subject | Base | Run 001 | Run 002 |
|---|---:|---:|---:|
| Algebra | 15 | 15 | 14 |
| Counting & Probability | 12 | 12 | 7 |
| Geometry | 11 | 11 | 9 |
| Intermediate Algebra | 4 | 5 | 3 |
| Number Theory | 11 | 17 | 8 |
| Prealgebra | 17 | 16 | 13 |
| Precalculus | 6 | 7 | 2 |

For MATH levels 3, 4, and 5 respectively, complete-solution counts were
33/42, 26/47, 17/51 for base; 35/42, 30/47, 18/51 for Run 001; and
26/42, 21/47, 9/51 for Run 002. The counts are descriptive, with small topic samples.

## Execution, review, and retained evidence

The suite was frozen on December 2 before model generations. Private Kaggle saved
version `378097146` completed all 480 attempts on a free T4 in **4 h 3 min 12 s**.
All variants used FP16, greedy decoding, and 1,536 new tokens. The actual runtime
used PyTorch 2.11.0+cu130, Transformers 5.20.2, PEFT 0.21.2, and Accelerate 1.15.0.
Gemini, Lean, proof repair, and execution of code proposed in responses were disabled.
Displayed Python outputs in a response are model-written text, not tool results.

The downloaded archive passed ZIP integrity checks and **3,656 provenance checks**
against the exact launch, source, suite, models, input-token identities, and
480-record hash chain. Both original adapters and all 24 Report 001 artifacts
were preserved.

Three fresh-context assistant reviewers read all 480 full responses with model
labels withheld and supplied individual rationales. A second review covered all
60 proof responses and 24 selected answer responses. Four proof responses received
a third review. Adjudication changed five grade classifications: three missing-diagram
responses became unassessable, one previously incomplete proof received credit,
and one previously credited answer solution became incomplete for an unjustified
parallelogram pairing. The last two changes affected complete-solution credit.
Initial grades, additional opinions, and final decisions are retained separately.

Established standard facts and theorems are allowed. A complete valid argument
already present can receive credit despite redundant erroneous calculations;
those errors are recorded. A wrong contradictory final answer does not receive
complete-solution credit. Missing required minimality, equality, negative-case,
or nonemptiness arguments are not silently supplied by the reviewer.

Local evidence is retained under `reports/report-002-20261204/` (grades, summary,
adjudication and audit) and `outputs/kaggle-report002-20261204/` (original ZIP,
extracted source, suite, logs, raw generations and verification). Exact hashes are
in the [results manifest](report-002-results.json). No raw questions, model weights,
or private cloud logs are published in Git.

## Limitations and discovered defects

- **Missing diagram:** `math500-370853d31f3eb781` says “as shown” without providing
  the semicircle construction. All three attempts are unassessable and receive
  no credit while remaining in the frozen denominators. As a supplementary
  sensitivity calculation only, excluding it gives answer scores 85/139, 89/139,
  64/139 and complete-solution scores 87/159, 84/159, 61/159. The ranking is unchanged.
  The original question and suite bytes were not edited.
- **Reference and wording issues:** the inverse-cotangent item leaves its branch
  convention unspecified. All three responses incorrectly say no solutions under
  either common convention, so this does not change their grades. One volume
  question transposes “volume of the region”; it is assessed as requesting volume,
  with the ambiguity retained. Reference derivations also contain a few harmless
  display errors and omit a cubic-minimality justification. References were treated
  as evidence to check, not infallible grading rules.
- **Rubric sensitivity:** two radical proofs cite established irrationality of
  square roots rather than re-proving it. Both were accepted after independent
  adjudication. Requiring self-contained auxiliary proofs would instead reduce
  base to 86/160 complete solutions and 10/20 proofs, and Run 002 to 60/160 and 4/20;
  Run 001 is unchanged. It would not reverse the observed overall regression.
- **Scope:** this is a selected 140-question MATH-500 subset plus 20 classical
  proofs, not the full standard benchmark or an estimate of all olympiad performance.
  The public source may have appeared in pretraining. Exact-match exclusions do
  not detect every semantic overlap.
- **Grading and generation:** assistant reviewers can share systematic errors,
  and writing style can partly reveal identity despite hidden labels. Scores depend
  on the fixed output budget and prompt. English proof grades are not Lean results.
  Report 001 used different questions, CPU FP32 and a 1,024-token budget.

Keep base and both adapters as comparison artifacts. Before another large run,
investigate data correctness, repetitive output, and training settings through
small controlled experiments and a separate validation set. Exclude this frozen
evaluation suite from training; once its failures guide tuning, a fresh locked
test set is needed for a new unbiased comparison.

## Questions and comparison

| Component | Count | Selection |
|---|---:|---|
| MATH final-answer questions | 140 | 20 from each of seven subjects, levels 3–5 |
| Classical proof questions | 20 | Separately authored wording and reviewed reference arguments |
| Total per model | 160 | Same frozen questions and generation budget |
| Model outputs | 480 | Base Qwen, Run 001 adapter, Run 002 adapter |

The MATH questions come from the official
[PRM800K MATH-500 test split](https://github.com/openai/prm800k/tree/7ecc794703b2877f63226f2477a49b34f9b25163/prm800k/math_splits).
The source commit is `7ecc794703b2877f63226f2477a49b34f9b25163`; the downloaded
file matched its Git LFS SHA-256. The source's MIT license and provenance are
retained locally. This is a selected subset, not the full standard MATH-500 score.

The subjects are Algebra, Counting & Probability, Geometry, Intermediate Algebra,
Number Theory, Prealgebra, and Precalculus. There are 42 level-3, 47 level-4, and
51 level-5 questions. Preparation attempted to exclude diagram-dependent questions,
but one missing-diagram item was found during review; see
[limitations and discovered defects](#limitations-and-discovered-defects). The 20 proof
exercises cover number theory, algebra, inequalities, and combinatorics; their
difficulty is uncalibrated and should be reported separately from the MATH levels.
Their references received independent assistant review, not formal certification.

All 160 questions passed normalized exact-match exclusion against 13,020 IDs
covering the original 500 selected questions, all 12,500 Run 002 selected questions,
Report 001, and recorded data-quality rejections. This does **not** rule out
paraphrases, equivalent questions, or exposure during Qwen pretraining. These are
public, mostly classical mathematics problems.

The local suite is `data/evaluation/report-002-20261202/`. Questions and reference
solutions are separate files. The model-input builder receives only the problem
text. A [public preparation manifest](report-002-manifest.json) records file hashes,
selection, sources, and exclusions without publishing the downloaded problem set.

## Fixed scoring protocol

All three variants use the same pinned
`Qwen/Qwen2.5-Math-1.5B-Instruct` base at revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`, tokenizer, problem prompt, device,
precision, and 1,536-token output budget. Sampling is disabled. The runner loads
the base once and selects the two unmerged adapters by name, disabling adapters
for the base condition. It rotates variant order between questions and records
the exact input-token hashes. Gemini and proof repair are disabled for this
natural-language comparison, so the variants have the same inference budget.

Report the following **separately for each variant**:

- Final-answer correctness out of 140 answer questions.
- Complete-solution correctness out of all 160 questions.
- Complete-proof validity out of the 20 proof questions.
- Missing outputs, generation errors, token-limit endings, formatting failures,
  and unassessable responses.

Automatic extraction checks an unambiguous final boxed answer conservatively.
Exact numeric equivalence can suggest an answer match, but matching an answer
does not validate the reasoning. Ambiguous, symbolic, or truncated outputs need
review. Complete solutions and English proofs require independent grading with
a written rationale; Lean acceptance is never imported as an English proof grade.
Accept valid alternative arguments, not just reference wording.

The review packet hides model labels and shuffles responses. Keep its separate
identity map away from the reviewer. This reduces presentation bias but does not
prevent a reviewer from guessing a model from its style. All original questions
remain in the denominator. Missing and pending responses do not become accuracy
results; recorded errors and unassessable cases receive no correctness credit.

## Run and retain evidence

Use the inference environment from `requirements-inference.txt`; this workspace
already has `.venv-inference`. First perform a readiness check, which loads no
model and starts no hosted job:

```sh
python scripts/evaluate_report002.py --suite data/evaluation/report-002-20261202 --check-only
```

For a reproduction with the adapter installed at `outputs/math-soup-run-002/`:

```sh
python scripts/evaluate_report002.py --suite data/evaluation/report-002-20261202 --output reports/report-002-20261202/generation --device cpu
```

The default is offline. `--allow-download` permits downloading the pinned base
when needed. `--device cuda` uses an already available CUDA device; this script
does not allocate or purchase cloud compute. The full CPU comparison can be slow.
Do not launch a competing hosted GPU job while training is active.

For the free Kaggle workflow, build a new bundle directory:

```sh
python scripts/build_report002_notebook.py --output-dir outputs/report002-hosted-build
```

Import `notebooks/evaluate_report002_kaggle.ipynb`, attach the generated
`mtai-report002-data.zip` as a private dataset, enable Internet, and select the
free T4 accelerator. Submit **Save Version → Save & Run All** once. The notebook
uses device 0, verifies exact source/data/adapter hashes, and retains every
attempt. Download `MTAI/mtai-report002-result.zip` after completion. A caught
failure instead produces a partial archive; neither archive assigns grades.
The hosted runtime pins its inference dependencies and preserves Kaggle's CUDA
PyTorch installation. Record those versions when reproducing or resuming a run.

Generation records are retained after every attempt. Resume uses the same command
and rejects changed suite bytes, model identities, settings, or source. Recorded
generation failures are preserved as failed attempts and are not silently retried.
Do not edit the frozen suite to make difficult cases disappear.

Create a blinded review packet after generation:

```sh
python scripts/grade_report002.py export --suite data/evaluation/report-002-20261202 --run reports/report-002-20261202/generation --output reports/report-002-20261202/review
```

Edit only the `grade` fields in `review/review.jsonl`, using the instructions in
`review/review-manifest.json`. Each completed grade needs a rationale. Then run:

```sh
python scripts/grade_report002.py summarize --suite data/evaluation/report-002-20261202 --run reports/report-002-20261202/generation --review-packet reports/report-002-20261202/review --output reports/report-002-20261202/summary.json
```

Keep questions, references, raw outputs, review records, and hashes in the local
archive. Publish measured results only after this process is complete, with the
limitations above. Do not describe a preparation check as an accuracy evaluation.

For a fresh reproduction, `python scripts/prepare_report002.py --download` obtains
the pinned source and requires the local exclusion evidence. It refuses to
overwrite an existing suite. For **future training**, pass this suite's
`questions.jsonl` to the existing `prepare_data.py --exclude-jsonl` option; keep
the evaluation set out of model tuning and training.
