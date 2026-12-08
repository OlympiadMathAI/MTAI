# Evaluation reports

Each evaluation gets a separate report number and an explicit status. Earlier results retain their
model versions, questions, settings and grading method.
Completion dates and exact timestamps are retained in the local report archive.

**Report 005 is running as saved private Kaggle version 1; results are pending.** The unchanged
Pilot 004 step 14 and original base will each answer 173 frozen questions,
including 78 labeled level 4/5: 346 responses planned. See
[Report 005](report-005.md), the [evaluation plan](broader-evaluation-plan.md) and
[project status](../STATUS.md).

| Report | Scope | Base | Compared adapters |
|---|---|---:|---|
| [001](report-001.md) | Eight-question diagnostic | 2/8 | Run 001: 3/8 |
| [002](report-002.md) | 140 selected MATH questions + 20 proofs | **87/160** | Run 001: **84/160**; Run 002: **61/160** |
| [003](report-003.md) | 32 locked-test questions after development selection | **28/32** | Pilot 003 step 12: **27/32** |
| [004](report-004.md) | 32 different locked-test questions after development selection | **23/32** | Pilot 004 step 14: **26/32** |
| [005](report-005.md) · running | 173 reviewed questions; 346 responses planned | Pending | Unchanged Pilot 004 step 14: pending |

[Report 004](report-004.md) selected Pilot 004 step 14 from a development tie
(27/32 complete solutions versus 26/32 for base). On the separate **32-question
locked test**, it completed **26/32 versus 23/32** for base, with **27/32 versus
23/32** correct answers. On 13 harder questions, complete solutions were 8/13
versus 7/13. This small test supports an improvement on this suite; no checkpoint
was reselected and no model was promoted.

Completed rows show complete-solution counts. Report 005 has no accuracy result.
Its 192 primary reference reviews, 121 secondary reviews and 19 adjudications
retained 173 unchanged sources. The 19 exclusions include correct-answer
references with typos, domain ambiguities or proof gaps, not just wrong answers.
Report 002 also separates final-answer
correctness, proof validity, truncation, formatting, and unassessable responses.
The 10,125-example Run 002 adapter regressed overall relative to both comparisons.

Report 003 selected `lr1e-4-step12` from six checkpoints across two arms trained
independently from the original base. Its development gain of 16/24 complete
solutions versus 14/24 was not confirmed on the separate locked test: the
candidate completed 27/32 versus 28/32 for base, with both answering 29/32
correctly. On the 12 harder level-4/5 questions, complete solutions were 8/12
versus 9/12. No checkpoint was reselected and no model was promoted.

These are assistant-graded results, not human-certified or Lean-certified
accuracy. Report 002 includes a retained missing-diagram question and documents
reference and rubric ambiguities. Reports use different questions and inference
settings; compare variants within each report.

Full questions, raw responses, initial grades, adjudications, logs, and checksums
remain in the local `reports/` and `outputs/` archives. Public pages are concise
summaries; [Report 002's result manifest](report-002-results.json) records exact
metrics and artifact hashes alongside its [frozen preparation manifest](report-002-manifest.json).
[Report 003's result manifest](report-003-results.json) records all seven
development scores, the separate locked-test results, and the frozen selection
and checkpoint hashes.
[Report 004's result manifest](report-004-results.json) records its four development
scores, grading sensitivity, frozen checkpoint selection and separate locked-test results.
[Report 005's preparation manifest](report-005-preparation.json) records public
counts, the frozen suite hash and the planned protocol without private questions
or review records.

The separate [Qwen-to-Lean workflow demonstration](../formal-demo.md) checks six
fixed statements and is not another math accuracy report. Controlled fixtures
verified all five true statements; actual Qwen proposals verified none of those
five because they contained prose/LaTeX instead of Lean. The false control was
rejected in both modes. Full integrity and compiler evidence is retained locally.
