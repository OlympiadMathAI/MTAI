# Evaluation reports

Each completed evaluation gets a new report number. Earlier results retain their
model versions, questions, settings and grading method.
Completion dates and exact timestamps are retained in the local report archive.

| Report | Scope | Base | Run 001 | Run 002 | Selected Pilot 003 checkpoint |
|---|---|---:|---:|---:|---:|
| [001](report-001.md) | Eight-question diagnostic | 2/8 | 3/8 | Not tested | Not tested |
| [002](report-002.md) | 140 selected MATH questions + 20 proofs | **87/160** | **84/160** | **61/160** | Not tested |
| [003](report-003.md) | 32 locked-test questions after development selection | **28/32** | Not tested | Not tested | **27/32** |

[Report 004](report-004.md) covers a separate 32-question **development** comparison:
base completed 26/32 solutions and each Pilot 004 checkpoint completed 27/32.
Step 14 was selected by the earlier-checkpoint tie-break; its separate test is
running, with results pending. This development result is not an independent test estimate.

The table shows complete-solution counts. Report 002 also separates final-answer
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
scores, grading sensitivity and frozen checkpoint selection.

The separate [Qwen-to-Lean workflow demonstration](../formal-demo.md) checks six
fixed statements and is not another math accuracy report. Controlled fixtures
verified all five true statements; actual Qwen proposals verified none of those
five because they contained prose/LaTeX instead of Lean. The false control was
rejected in both modes. Full integrity and compiler evidence is retained locally.
