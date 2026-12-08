# Broader evaluation of Pilot 004

**Status: Report 005 completed after blinded assistant review.** The original
base and unchanged Pilot 004 step 14 each answered all **173 accepted questions**,
producing **346 reviewed responses**. Complete solutions were **122/173 for base
and 135/173 for the candidate**; correct answers were **131 versus 146**.

The gain was uneven: Algebra accounts for 12 of the 13 net additional complete
solutions, while level 5 fell from 22/40 to 19/40, Number Theory from 15/20 to
13/20, and Prealgebra from 21/26 to 20/26. See [Report 005](report-005.md) and its
[aggregate results](report-005-results.json) for the full breakdowns and limits.

This page preserves the frozen preparation and review protocol. Report 004
remains separate; the candidate was not retrained, reselected or promoted, and
the default adapter is unchanged.

## Reference review and freeze

| Preparation stage | Questions |
|---|---:|
| Candidates receiving full primary reference review | 192 |
| Independent secondary review, including all level-4/5 and flagged references | 121 |
| Third-review adjudications | 19 |
| Excluded under unchanged-source requirements | 19 |
| **Accepted and frozen** | **173** |
| Accepted questions labeled level 4 or 5 | 78 |

The 19 exclusions are not a count of wrong final answers. They include
correct-answer references with source typos, unresolved domain assumptions or
incomplete arguments. Problems, answers and reference solutions were preserved
unchanged; unsuitable references were excluded rather than repaired for this
suite. These are assistant reviews, not human or Lean certification.

Normalized and conservative lexical checks were repeated against retained
training and prior evaluation data, all Pilot 004 training/development/test
questions, and six formal workflow controls. Such checks cannot eliminate every
semantic paraphrase or unknown exposure during base-model pretraining.

The frozen suite has no Geometry or Counting & Probability dataset labels.
Those categories need additional reviewed data; difficulty labels do not
certify olympiad difficulty or representative coverage.

## Frozen execution protocol

- Original `Qwen/Qwen2.5-Math-1.5B-Instruct` at revision
  `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`, compared with its unchanged
  Pilot 004 `lr1e-4-step14` adapter. Both model and adapter identities are pinned.
- Same prompts and generation settings as Report 004: FP16, greedy decoding,
  seed 42, one beam and at most 1,536 new tokens per response.
- Report 004 runtime: PyTorch `2.11.0+cu130`, CUDA `13.0`; free Kaggle T4
  device 0 only. No paid compute, training or automatic promotion.
- The [evaluation notebook](../../notebooks/evaluate_report005_kaggle.ipynb)
  used the matching private dataset. The saved output archive was preserved and
  audited before grading; no failed or unassessable answer was removed.

## Response review and reporting

All 346 full responses received primary review with model identities hidden.
Final answers and complete reasoning were scored separately. All 173 questions
remain in each denominator, including two unassessable candidate answers.
Automatic answer matches were diagnostic and did not establish complete reasoning.

The frozen secondary rule covered every level-4/5 response and every primary
flag, plus a deterministic 10% sample of the remaining responses, rounded up.
This produced 184 secondary reviews, with 181 agreements on grades. Third review
resolved three disagreements and retained all three primary grades. Anonymous
grades were frozen before joining model identities.

Run-integrity checks passed 3,338/3,338; an independent grade-consistency audit
passed 5,958/5,958. These verify retained records and aggregation, not mathematical
certification. Results are published in [Report 005](report-005.md), without
pooling scores with earlier reports.

## Next work

Analyze the level-5 and Number Theory losses and add reviewed coverage for the
missing topic labels before further training or promotion. Once results inform
tuning, these questions cannot serve as a fresh test of that tuning. Private
questions, reference reviews, model outputs and identity maps remain outside Git.

[Project status](../STATUS.md) · [All reports](README.md) · [Roadmap](../ROADMAP.md)
