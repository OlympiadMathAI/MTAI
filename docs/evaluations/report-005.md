# Report 005 — broader evaluation of unchanged Pilot 004

**Completed after blinded assistant review.** The unchanged Pilot 004 step-14
checkpoint produced **135/173 complete solutions (78.03%)**, versus **122/173
(70.52%) for the original base**. Correct final answers were **146/173 versus
131/173**. All 346 responses were reviewed, with the full denominators retained.

**The gain is concentrated, with important regressions.** Algebra improved from
57/75 to 69/75 complete solutions, accounting for 12 of the 13 net additional
solutions. Level 4 improved from 23/38 to 30/38, but **level 5 declined from
22/40 to 19/40**, **Number Theory from 15/20 to 13/20**, and **Prealgebra from
21/26 to 20/26**. These results support an overall gain on this suite, not a
uniform improvement across harder mathematics or every topic.

The checkpoint remains experimental. There was no new training, checkpoint
reselection, promotion or default-adapter change. [Report 004](report-004.md)
retains its separate 32-question results; no scores are pooled across reports.

## Results

| Metric | Original base | Pilot 004 step 14 |
|---|---:|---:|
| Complete valid solutions | 122/173 (70.52%) | 135/173 (78.03%) |
| Correct final answers | 131/173 (75.72%) | 146/173 (84.39%) |
| Complete solutions, levels 4/5 | 45/78 (57.69%) | 49/78 (62.82%) |
| Correct answers, levels 4/5 | 49/78 (62.82%) | 55/78 (70.51%) |

On paired questions, complete solutions had **19 gains and 6 losses**, a net
increase of 13. Final answers had **21 gains and 6 losses**, a net increase of
15. Two candidate final answers were unassessable and earned no answer credit;
both remain in the 173-question denominator. A correct final answer did not
suffice for complete-solution credit.

### Dataset difficulty

| Level | Questions | Base complete | Candidate complete | Base answers | Candidate answers |
|---|---:|---:|---:|---:|---:|
| 1 | 21 | 19 | 21 | 20 | 21 |
| 2 | 41 | 35 | 39 | 36 | 40 |
| 3 | 33 | 23 | 26 | 26 | 30 |
| 4 | 38 | 23 | 30 | 26 | 33 |
| 5 | 40 | 22 | 19 | 23 | 22 |

The combined level-4/5 count conceals opposing changes: seven additional
complete level-4 solutions and three fewer complete level-5 solutions. Dataset
labels do not establish olympiad difficulty or representative coverage.

### Dataset topic

| Topic | Questions | Base complete | Candidate complete | Base answers | Candidate answers |
|---|---:|---:|---:|---:|---:|
| Algebra | 75 | 57 | 69 | 58 | 69 |
| Intermediate Algebra | 41 | 21 | 24 | 26 | 29 |
| Number Theory | 20 | 15 | 13 | 15 | 16 |
| Prealgebra | 26 | 21 | 20 | 23 | 23 |
| Precalculus | 11 | 8 | 9 | 9 | 9 |

Number Theory gained one correct answer while losing two complete solutions,
illustrating why answer and reasoning scores are separate. No accepted question
carries the Geometry or Counting & Probability dataset labels, so this suite
does not measure coverage of those categories.

## Review and integrity

Three primary reviewers read all **346 full responses** with model
identities hidden. Independent secondary review covered **184 responses**:
all level-4/5 responses, all primary flags and the predetermined sample of others.
The reviews agreed on answer/solution grades for **181 of 184** responses.
Third review resolved the remaining **3**, retaining the primary grades in all
three cases: **0 grade-changing adjudications** and no unresolved disagreements.
Anonymous grades were frozen before joining model identities.

One base response and three candidate responses reached the token limit. Reviewers
read the full saved text; reaching that limit did not by itself determine
mathematical correctness.

The retained run passed **3,338 run-integrity checks**. An independent
**5,958-check grade-consistency audit** reproduced assignments, packet ordering,
source bindings, grades, aggregates and paired counts. These are record and
aggregation checks, not independent mathematical certification. The mathematical
scores are assistant judgments, not human-panel or Lean-certified accuracy.

The [public result manifest](report-005-results.json) records aggregate scores,
complete answer/solution classifications and evidence hashes. Private questions, full responses, reviewer text
and identity maps remain outside Git.

## Reference preparation

All **192 candidate references** received full primary review. Independent
secondary review covered **121**, including every level-4/5 or primary-flagged
reference and a predetermined sample of others. **19 reference adjudications**
resolved all flagged cases. The unchanged-source filter accepted **173** and
excluded **19**; **78 accepted questions** carry difficulty labels 4 or 5.

The 19 exclusions are **not 19 wrong final answers**. They include correct-answer
references with source typos, domain ambiguities or incomplete arguments.
Original problems, answers and solutions were not rewritten. Reference review
is separate from response grading and is also not human or Lean certification.

The freeze rechecked source hashes, prior exclusions, normalized and lexical
duplicates, all Pilot 004 training/development/test questions, and six formal
workflow controls. Unknown pretraining exposure and semantic paraphrases remain
possible. The frozen suite manifest SHA-256 is
`1088f9b39a3fe67ae69452ab70402f3d7abc9cf40df67530d6960471e8c3a984`.
The [preparation manifest](report-005-preparation.json) preserves aggregate
source-review counts, model/adapter identities and the frozen protocol.

## Pinned execution

| Setting | Retained configuration |
|---|---|
| Base | `Qwen/Qwen2.5-Math-1.5B-Instruct` |
| Base revision | `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35` |
| Candidate | Original Pilot 004 `lr1e-4-step14`, with unchanged pinned adapter bytes |
| Generation | FP16, greedy, seed 42, one beam, maximum 1,536 new tokens; same prompts as Report 004 |
| Runtime | PyTorch `2.11.0+cu130`, CUDA `13.0`; Transformers `5.20.2`, PEFT `0.21.2`, Accelerate `1.15.0` |
| Compute | Free Kaggle T4, device 0 only |
| Responses | 173 per variant, 346 total |
| Saved-run duration | 8,796.9 seconds |
| Retained result archive | 16,526,353 bytes; 27 members |

The [evaluation notebook](../../notebooks/evaluate_report005_kaggle.ipynb)
ran as [saved private Kaggle version 1](https://www.kaggle.com/code/farrukhkhayitboev/mtai-report-005-broader-evaluation?scriptVersionId=379746862).
Its outputs were downloaded and audited before blind review. No paid compute,
new training or automatic promotion was involved.

## Next analysis

Examine the level-5 and Number Theory losses, including failures where a correct
answer accompanies invalid or incomplete reasoning. Add reviewed coverage for
the missing topic labels before considering broader claims, another controlled
training experiment or promotion. Once these findings inform tuning, preserve
fresh evaluation questions for that tuning; this suite is then exposed.

[Evaluation protocol](broader-evaluation-plan.md) · [Project status](../STATUS.md) ·
[All reports](README.md)
