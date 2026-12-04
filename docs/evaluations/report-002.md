# Report 002: frozen evaluation protocol

**Status: generation running; grading pending.** The suite was frozen on
December 2, 2026, before any Report 002 model generations. The
[Run 002 adapter](../training-run-002.md) was downloaded and verified on December 4.
The private Kaggle comparison was submitted that day as saved version
`378097146` using a free T4; all three variants have begun generating responses.
No completed accuracy result is claimed.
[Report 001](report-001.md) remains unchanged.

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
51 level-5 questions. Diagram-dependent questions were excluded. The 20 proof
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

After the new adapter is available at `outputs/math-soup-run-002/`:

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
