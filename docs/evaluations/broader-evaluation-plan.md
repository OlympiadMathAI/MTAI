# Broader evaluation of Pilot 004

**Status: candidate inventory complete; reference review and execution pending.**
No broader GPU evaluation has started. This page describes the next comparison,
not a completed result or a frozen execution manifest.

[Report 004](report-004.md) measured 26/32 complete solutions for Pilot 004 step 14
versus 23/32 for base. The purpose of the next evaluation is to test whether that
gain holds across more questions before further training or a default-model
change. Keep that checkpoint unchanged rather than selecting another checkpoint
using the already-opened test.

## Remaining question inventory

Counts use normalized question text because identifiers differ across source and
prepared artifacts. They describe questions unused in this project's previous
evaluations; base-model pretraining overlap remains unknown.

| Inventory stage | Questions |
|---|---:|
| Original MATH source pool | 500 |
| Prior project exposure or duplicate exclusions | 197 |
| Pilot 004 development and test questions | 64 |
| Raw unused questions | 239 |
| Remaining under the existing context and length filters | 196 |
| Previously rejected references among those remaining | 4 |
| **Unreviewed candidates for the next suite** | **192** |
| Candidates labeled level 4 or 5 | 92 |

| Topic | Candidates |
|---|---:|
| Algebra | 79 |
| Intermediate Algebra | 53 |
| Number Theory | 20 |
| Prealgebra | 28 |
| Precalculus | 12 |
| **Total** | **192** |

No geometry or counting candidates remain in this filtered pool. The final test
size can be smaller after reference review; 192 is not a promised accepted count.
Difficulty labels come from the dataset and do not certify olympiad difficulty.

## Before execution

- Review question completeness, reference correctness, answer assessability and
  overlap with training and prior evaluation. Retain exclusions with reasons.
- Freeze the accepted suite, topic/difficulty labels, grading rubric, model and
  adapter hashes, prompts, and execution settings before model generation.
- Plan to retain the Report 004 inference settings: pinned base revision,
  FP16, greedy decoding, seed 42, and a 1,536-new-token budget for both variants.
  Any necessary change must be documented before execution.
- Prepare a private Kaggle bundle and notebook with recoverable outputs. Run
  only on a free T4 allocation, then save and audit the results under `D:\MTAI`.

## Review and reporting

Evaluate the original base and frozen Pilot 004 step 14 on **every accepted
question**. Review full responses with model identities hidden; score final
answers and complete reasoning separately. Record truncation, missing answers,
ambiguities, paired gains/losses and topic/difficulty breakdowns. Save primary
reviews and adjudications before joining model identities.

Publish this broader comparison separately from Report 004. It is another
evaluation of the same candidate, not another training run. Do not pool scores
across different reports or describe unused project questions as guaranteed
unseen by Qwen. Once results inform tuning, these questions are exposed and
cannot serve as a fresh test for that tuning.

The local inventory and its source hashes are retained in the project archive;
full candidate questions and references remain outside Git.

[Project status](../STATUS.md) · [All reports](README.md) · [Roadmap](../ROADMAP.md)
