# Report 005 — broader evaluation of unchanged Pilot 004

**Running as saved private Kaggle version 1. Results pending; no model accuracy claim is available.**
The original Qwen base and unchanged Pilot 004 step-14 adapter will each answer
**173 frozen questions**, including **78 labeled level 4/5**: **346 planned
responses**. This is a broader evaluation of the existing checkpoint, with no
new training, checkpoint reselection or default-adapter change.

[Report 004](report-004.md) remains the latest completed comparison: 26/32
complete solutions for step 14 versus 23/32 for base on its separate test.
Its results and denominators are preserved and will not be pooled with this suite.

## Reference preparation

All 192 candidates received primary review of the complete problem and source
solution. Independent secondary review covered 121 references, including every
level-4/5 or primary-flagged reference and a predetermined sample of others.
Third review adjudicated 19 references. The final unchanged-source filter
accepted **173** and excluded **19**, with no unresolved decisions.

The 19 exclusions are **not 19 wrong final answers**. They include correct-answer
references with source typos, domain ambiguities or incomplete arguments.
Original problems, answers and solutions were not rewritten. Assistant review
can miss errors and does not provide human or Lean certification.

The freeze rechecked source hashes, prior exclusions, normalized and lexical
duplicates, all Pilot 004 training/development/test questions, and six formal
workflow controls. Unknown pretraining exposure and semantic paraphrases remain
possible.

| Dataset topic | Accepted questions |
|---|---:|
| Algebra | 75 |
| Intermediate Algebra | 41 |
| Number Theory | 20 |
| Prealgebra | 26 |
| Precalculus | 11 |
| **Total** | **173** |

| Dataset difficulty | Accepted questions |
|---|---:|
| 1 | 21 |
| 2 | 41 |
| 3 | 33 |
| 4 | 38 |
| 5 | 40 |
| **Levels 4 and 5** | **78** |

No accepted questions carry the Geometry or Counting & Probability dataset
labels. These labels do not establish representative topic coverage or
olympiad difficulty.

## Pinned comparison

| Setting | Protocol |
|---|---|
| Base | `Qwen/Qwen2.5-Math-1.5B-Instruct` |
| Base revision | `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35` |
| Candidate | Original Pilot 004 `lr1e-4-step14`; adapter bytes pinned to the frozen development selection |
| Generation | FP16, greedy, seed 42, one beam, 1,536 new tokens maximum; same prompts as Report 004 |
| Runtime | PyTorch `2.11.0+cu130`, CUDA `13.0` |
| Compute | Free Kaggle T4, device 0 only |
| Planned outputs | 173 per variant, 346 total |

The frozen suite manifest SHA-256 is
`1088f9b39a3fe67ae69452ab70402f3d7abc9cf40df67530d6960471e8c3a984`.
The [public preparation manifest](report-005-preparation.json) records the
original adapter hash, other aggregate counts and protocol metadata.

The [evaluation notebook](../../notebooks/evaluate_report005_kaggle.ipynb)
is executing as [saved private Kaggle version 1](https://www.kaggle.com/code/farrukhkhayitboev/mtai-report-005-broader-evaluation?scriptVersionId=379746862)
(`scriptVersionId=379746862`). The observed allocation is GPU T4 x2; the runner
uses device 0 only. Runtime checks confirmed PyTorch `2.11.0+cu130`, Transformers
`5.20.2`, PEFT `0.21.2` and Accelerate `1.15.0`; base weights loaded at 338/338.
Generation has successfully started; full results and blind review remain
pending. Full private questions, reference
judgments, adapters and output archives remain outside Git.

## Pending assessment

After execution and integrity checks, review every full response with model
identities hidden. Score final-answer correctness and complete valid reasoning
separately; a matching answer alone is insufficient. Keep all 173 questions in
each denominator, including missing or unsuccessful responses.

Secondary review will cover all level-4/5 responses, all primary flags and a
deterministic 10% sample of the remaining responses, rounded up. Third review
will resolve correctness disagreements before anonymous grades are frozen and
model identities joined. Report paired changes and topic/difficulty breakdowns;
automatic diagnostics are not reasoning grades or formal verification.

[Evaluation plan](broader-evaluation-plan.md) · [Project status](../STATUS.md) ·
[All reports](README.md)
