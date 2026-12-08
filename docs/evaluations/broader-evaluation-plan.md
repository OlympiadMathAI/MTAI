# Broader evaluation of Pilot 004

**Status: Report 005 running as saved private Kaggle version 1; suite and protocol frozen.**
Results are pending. The original Qwen base and unchanged Pilot 004 step 14 will
each answer all **173 accepted questions**, for **346 planned responses**.
See [Report 005](report-005.md) for the topic and difficulty counts and the
[public preparation manifest](report-005-preparation.json) for hashes.

The [saved private run](https://www.kaggle.com/code/farrukhkhayitboev/mtai-report-005-broader-evaluation?scriptVersionId=379746862)
has verified the pinned dependencies, loaded the base weights and successfully
started generation. Full results and blind review remain pending; execution
progress does not establish accuracy.

[Report 004](report-004.md) measured 26/32 complete solutions for step 14 versus
23/32 for base. Report 005 tests that same candidate across more questions.
Report 004 remains separate, the default adapter is unchanged, and this work
does not train or select another checkpoint.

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
- Use the [prepared notebook](../../notebooks/evaluate_report005_kaggle.ipynb)
  with its matching private dataset. Preserve and audit the saved output archive
  before grading; a failed run must not be silently replaced.

## Response review and reporting

Review every complete response with model identities hidden. Score final
answers and complete reasoning separately. All 173 questions remain in each
variant's denominator, including missing, unsuccessful or unassessable responses.
Automatic answer matches are diagnostic and never establish complete reasoning.

Independently review every level-4/5 response and every primary flag, plus a
deterministic 10% sample of the remaining responses, rounded up. Resolve
correctness disagreements with third review and freeze anonymous grades before
joining model identities. Report truncation, paired gains/losses, and topic and
difficulty breakdowns alongside aggregate scores.

Publish results in [Report 005](report-005.md), without pooling scores with
earlier reports. Once these results inform tuning, the questions cannot serve
as a fresh test of that tuning. Private questions, reference reviews and future
model outputs remain outside Git.

[Project status](../STATUS.md) · [All reports](README.md) · [Roadmap](../ROADMAP.md)
