# Run 002: 10k+ math fine-tuning

Run 002 completed a new LoRA adapter from
`Qwen/Qwen2.5-Math-1.5B-Instruct`, revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`.
The first adapter and [Report 001](evaluations/report-001.md) remain unchanged.
Training completion and mathematical accuracy are measured separately.

## Completed run

Training completed, and the result was downloaded and verified locally.
Completion and verification timestamps are retained in the local run archive.
The training observer, final Trainer state, and native Soup database agree:
**10,125 optimizer examples,
1,125 internal validation examples, 1,266 steps, and one epoch**.

| Observed result | Value |
|---|---|
| Trainer runtime, including internal validation | 2 h 18 min 40 s |
| Total Kaggle notebook runtime | 2 h 22 min 51 s |
| Mean training loss | 0.717153 |
| Final internal validation loss | 0.696969 |
| Adapter | 4,358,144 parameters across 224 finite tensors |
| Recovery checkpoints retained | Steps 1,100, 1,200, and 1,266 |
| Run identity | `run_20261203_163018_95c91d45` |

The `mtai-run002-result.zip` archive is retained locally alongside extracted
evidence, completion timestamps and verification records.
The final adapter is installed separately at
`outputs/math-soup-run-002/`. It requires the pinned Qwen base weights for inference.
The [result manifest](training-run-002-result.json) records its checksums and
training measurements. Training loss and token prediction metrics are not
problem-solving accuracy. [Report 002](evaluations/report-002.md) subsequently
completed the frozen 160-question comparison: Run 002 achieved 61/160 complete
solutions, versus 87/160 for base and 84/160 for Run 001. These assistant-graded
results show an overall regression, with limitations documented in the report.

This run started from the pinned Qwen base, independently of Run 001. A future
Run 003 can load this adapter and continue training, with a separate output
directory and the frozen evaluation questions excluded.

## Training configuration

| Setting | Value |
|---|---|
| Dataset | `project-numina/NuminaMath-1.5` |
| Dataset revision | `1b05109f9e5c1ad06c0663519502416c30b300f8` |
| Prepared conversations | 12,500 |
| Actual optimizer training | 10,125 |
| Soup internal validation | 1,125 |
| Separate held-out questions | 1,250 |
| Training | Soup 0.78.0, one epoch, 1,266 optimizer steps |
| Adapter | LoRA rank 16, alpha 32, dropout 0.05 |
| Learning rate | 0.0001 |
| Batch / gradient accumulation | 1 / 8 |
| Sequence limit | 2,048 tokens, complete conversations only |
| Compute | One T4 from Kaggle's free T4 x2 option |
| Checkpoints | Every 100 steps; latest three retained |
| New adapter path | `outputs/math-soup-run-002/` |

The 11,250 training-side rows are shuffled deterministically before Soup reserves
its final 10% for internal validation. No held-out row enters optimizer training.
The first 100 optimizer steps provide a throughput estimate while the same run
continues; there is no separate pilot that trains the rows twice.

## Data preparation and limitations

The preparation script verifies the three pinned Parquet shard checksums, scans
the full corpus, requires both upstream validity flags, excludes known image or
missing-context questions, and deduplicates normalized question text. It excludes
all 500 questions selected for Run 001 plus the Report 001 diagnostic questions.
This checks exact normalized matches, not all semantic near-duplicates or unknown
pretraining contamination.

Source-balanced spot-checks found incorrect solutions and corrupted text despite
upstream validity labels. Run 002 excludes `aops_forum`, `inequalities`,
`metamath`, and `synthetic_math`, plus individual known defects and recognizable
translation artifacts. It samples from `amc_aime`, `cn_contest`, `cn_k12`,
`number_theory`, `olympiads`, `olympiads_ref`, and `orca_math`.
This is a bounded quality review, not independent verification of every solution.
The final 14-item candidate spot-check flagged eight records for mathematical,
ambiguity, OCR, or missing-context defects. Those records and recognizable
artifact patterns were excluded before the final reselection; this high defect
rate is a material limitation, not evidence that the remaining corpus is clean.
Retained data can still contain errors. The final data manifest records selection
rules, distributions, tokenizer provenance, and file hashes.
Candidate held-out samples informed these filters, so they are curation evidence,
not an untouched accuracy benchmark. Use a separately locked test set for the
next model comparison.

## Reproduce the saved workflow

The preparation requires the local Run 001 exclusion evidence. In the project
environment, run:

```sh
python scripts/prepare_run002_data.py
python scripts/build_run002_notebook.py
python scripts/check_source.py
```

The builder creates `notebooks/train_soup_kaggle_run002.ipynb` and the matching
private-data ZIP in `outputs/experiment-002-20261202/kaggle/`. The notebook contains
allowlisted source, settings, and checksums; the data is uploaded separately to a
private Kaggle dataset. Neither the training rows nor model weights belong in Git.

Import the notebook, attach the matching dataset, enable Internet, and select
the free T4 x2 accelerator. Use **Save Version → Save & Run All** once. Do not also
start an interactive copy. The runtime validates exact input hashes, CUDA and
NF4 training support, actual training/validation counts, and the complete epoch.
It uses the training package versions from the successful first run while keeping
the installed CUDA PyTorch version.

After completion, download `MTAI/mtai-run002-result.zip` from Kaggle outputs to
`D:\MTAI\math-core-solver`. The archive retains the adapter, available checkpoints,
logs, training state, validation data, and provenance. A caught failure produces
`mtai-run002-partial.zip`; abrupt runtime loss can prevent final archiving.
Resume requires explicit checkpoint recovery; the notebook refuses a duplicate
fresh run over existing outputs.

A saved adapter is accepted as complete only when both the observer and Soup's
native run record confirm all 1,266 steps. Accuracy is measured separately in
[Report 002](evaluations/report-002.md): Run 002 completed 61/160 solutions,
compared with 87/160 for the base model and 84/160 for Run 001.
