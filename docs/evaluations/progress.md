# Evaluation progress chart

## Run history

The [history page](run-history.md) links each result to its report.
The [line graphs](../assets/run-history.svg) compare models and methods on
four fixed tests. Read each line separately. A point in the lower panels
shows the difference between the two scores in one row of the
[run register](../assets/run-register.svg), in percentage points.
The register distinguishes training, follow-up evaluations and subsets.
It marks provisional results and leaves missing scores blank.

For an example, [Mixed 025](mixed-025.md) completed 5/16 pairs with its
digit checker. That same checker completed 23/32 on the new Mixed 026
questions. The useful comparison on that second test is 23/32 for the
old checker against 23/32 for the three-seed vote. The change was zero.

To add an experiment, publish its aggregate report and append a row to
[the numbered studies](history-studies.csv) or
[the diagnostic tests](history-diagnostics.csv). Use the next ID in
sequence. Record the named reference, result, shared test size and
metric. Use the detail field for other variants and limitations. Leave
both scores and model labels empty for an unscored test. Reserve a
missing reference alone for a measured result without a comparison.
Never copy private test questions into the registries.

Run `python scripts/build_run_history.py` to rebuild the images and
table. Add `--check` to verify the files without rewriting them. The
[renderer](../../scripts/build_run_history.py) adds an entry to the
overview for each new row. Extend the line graphs only when the
questions, scoring and denominator match. Mixed 025 and 026 variant
counts come directly from their public held-out tables.

## Complete-solution comparisons

![Base and trained-model comparisons within each evaluation](../assets/evaluation-progress.svg)

[Exact scores and report links](progress-table.md) · [All evaluation reports](README.md)

Each line joins original Qwen and a compared adapter on **the same questions**.
Green means a gain, orange means a regression, and gray means a tie. The values
on the right preserve the original denominators; changes are percentage points.
The chart includes both independently trained adapters from Report 002, the
locked tests for Pilots 003 and 004, and the unchanged Pilot 004 results from
Report 005 and the Olympiad development set. Report 005's level-5 subset stays
visible alongside its overall gain.

Different reports use different problems, settings and sometimes different
rubrics. There is no connecting line between reports, pooled accuracy, or claim
that training accumulates across runs. These are assistant-reviewed complete
solutions or complete valid proofs, not human-panel or Lean-certified accuracy.
The reserved Olympiad test has no model results and is not plotted.

A separate comparison held the adapter fixed and added one hint to each of
four previously missed problems. Pilot 004 completed **0/4 unaided and 0/4
with hints**. [One-hint follow-up](olympiad-proof-dev-001.md#one-hint-follow-up)

The [single-step study](olympiad-step-dev-001.md) and [response length
comparison](step-budget-001.md) score one justified deduction. The
[revision study](finite-revision-001.md) and [factor-pair follow-up](pair-holdout-001.md)
score short numerical answers. The [eight-attempt study](reward-sampling-001.md)
counts training questions with both correct and incorrect attempts from one
checkpoint. The [divisor-step comparison](divisor-steps-001.md) checks
short calculations under two answer formats. The [one-step follow-up](divisor-skills-001.md)
separates listing divisors from adding the correct list. The
[addition format comparison](addition-format-001.md) scores exact sums
under two output rules. The [running totals study](running-totals-001.md)
checks each addition as well as the final answer. The
[calculator evaluation](calculator-001.md) and its
[longer answer comparison](calculator-budget-001.md) measure final
numerical answers from one checkpoint with and without assistance.
The [quantity selection study](calculator-selection-001.md) also grades
the reasoning on paired arithmetic problems. [Planner RL 001](planner-rl-001-after.md)
tracks expression selection on 72 prompts and written solutions on a
24-question subset. [Selector RL 002](selector-rl-002.md) measures
whether the model can pick the right calculation from two options
across four variants of a story. The chart counts complete solutions,
so these diagnostics have their own tables.

[Factor Proof 003](factor-proof-003.md) has a dedicated table for
guided certificates. Its verifier accepts only a specified family
of integer equations and the prompt supplies the method.
[Identity 004](identity-004.md) isolates one algebra step and reports
the effect of recalculating the constant. Its results are separate
from the full-certificate and complete-solution scores.

## Targeted training experiments

![Before and after counts within each diagnostic study](../assets/training-diagnostics.svg)

The change column counts the difference in correct answers on each
study's own questions. Planner RL 001 uses the same prompt in both
columns. Selector RL 002 requires four correct variants per story.
Factor Proof 003 requires a complete checked certificate. The identity
experiments score a single algebraic step without calculator corrections.
[Identity Format 006](identity-format-006.md) and
[Identity RL 007](identity-rl-007.md) use rearranged prompts as
their primary measure. Each study tests different equations.
The four other forms appear in the individual reports.

[Mixed 010–018](mixed-010-018.md) includes both familiar and new
problem families. Transfer 011 and 013 compared existing checkpoints
without any extra training. The chart omits provisional grades and
unscored tests. In 018 and [019](mixed-019-022.md), the Repair adapter
tied original Qwen on complete proofs, as did the other training arm.

Mixed 021 counts correct verdicts with the first fault located when
one exists. Its 48 inputs come from 12 questions. Mixed 022 counts
individual decisions. On both panels it got **both versions right
on 1/12 problems**. The local and internal rows cover different
questions. Read the [paired comparison](mixed-019-022.md) before
interpreting the one-decision gain or loss.

[Mixed 023](mixed-023.md) uses Mixed 022 as the reference in all four
rows. Each panel appears twice because we counted both the 24 individual
decisions and the 12 pairs those decisions form. Internally, the model
got one more decision right but one fewer complete pair. The local
totals stayed the same even though the successful problem changed.

[Mixed 024](mixed-024.md) compares against Mixed 023. The internal
score fell from 12 to 11 correct decisions out of 24, while complete
pairs rose from zero to one. Locally, the checker fell from 13 to 12
correct decisions and from one to zero complete pairs.
The training proposals changed, so only evaluation panels with
identical prompts enter this comparison.

The two rows for changed givens use a separate local diagnostic. Each
of eight families contains two versions of a problem and two proposed
steps. Changing one given reverses which proposal is sound. The first
row counts correct decisions across the 32 combinations. The second
counts families where the sound proposal ranks higher in both versions.
That stricter ranking test rose from 0/8 to 1/8. Neither model got all
four verdicts right in any family.

[Mixed 025](mixed-025.md) compares three checkers within a new study.
The first two rows compare the fixed reference with a learned binary
layer. Complete training pairs rose from 5 to 8 of 16, while held-out
pairs stayed at 0 of 16. The last two rows use digit prediction as the
reference and the learned binary layer as the candidate. On the same
held-out problems the binary layer got four fewer verdicts and five
fewer complete pairs right. None of these rows compares scores across
different question sets.

[Mixed 026](mixed-026.md) scores the frozen Mixed 025 digit checker
again on 32 new pairs. Its 23 complete pairs are the reference in
each of the three rows. Seeds 42 and 137 matched it and seed 2027
completed four fewer pairs. These rows reuse the same sixteen
families. The earlier Mixed 025 study used different questions.

[Mixed 027](mixed-027.md) keeps the weights fixed. The first row
compares the higher standalone score with choosing the valid step in
both orders. Abstentions count as misses. The second row requires two
correct verdicts per question. Calibration on 24 development questions
selected the existing cutoff, so both methods scored 20/48 on the test.

[Mixed 028](mixed-028.md) adds a short observation from base Qwen.
Both methods judge the same 96 proposals. The first two rows count
correct verdicts and complete pairs. The other three split the 48
questions by the number of valid proposals. On questions with two
valid steps, complete pairs fell from 9/12 to 1/12. With two invalid
steps, they rose from 2/12 to 10/12. No step has to win by default.

[Mixed 029](mixed-029.md) compares two prompts for generating a
mathematical observation on the same 24 development questions. The
first row counts useful observations and the second counts families
where both versions received a useful observation. The new prompt also
made 13 errors, up from zero under the review rubric. These rows measure
the generated observations themselves. The study did not score any
step verdicts or complete proofs.

[Mixed 030](mixed-030.md) uses the same 24 integer proposals twice.
The history shows five correct values passed on in each case. The
second diagnostic row focuses on the 19 wrong proposals. Without
checking, none were blocked. With the finite constraints, all 19
were blocked. Those rejections do not count as correct answers.

Mixed 031 compares two retry policies on the same 21 rejected steps.
The recovery counts exclude the three initial successes. The overall totals
include them. One hint led to a closer value, but that value still failed
verification. Mixed 030 and 031 used different questions.

Mixed 032 compares a fresh integer guess with a fresh expression evaluated
by the calculator. The recovery denominator is the same 19 rejected steps.
The verified totals include five correct first attempts. The two methods
finished at 7/24 and 11/24. These are intermediate values on a new panel of
questions. They do not measure complete solutions or a change in weights.

Mixed 033 compares a direct retry and an expression retry on the same 18
mistakes. The condition and number rows each require both questions in a
pair to pass. The family row requires all four versions. These totals keep
first-pass successes. The panel contains 12 number theory questions and
four each in the other three subjects.

Mixed 034 compares expression-only retries with retries that add a plan.
Both addressed the same 22 mistakes. The total and pair rows include
the two correct first attempts. Planning gained three steps and lost two.
The questions differ from Mixed 033, so the two scores cannot measure
improvement over time on a fixed test.

Mixed 035 compares the original planner with a version that excludes
digits from its quotes. The expression row separately compares no plan
with the digit-free planner. The quoted-word row checks whether Qwen
selected the changed word. It does not count correct answers. The total
and pair rows preserve six first-pass successes. Both planners recovered
the same one of 18 misses.

Mixed 036 compares self-selected phrases with evaluator-supplied phrases
on the same 15 rejected steps. The assisted score includes help and should
be read separately from unaided accuracy. The operation row checks the
choice against a reference expression. The pair and total rows include
nine correct first attempts.

Mixed 037 compares two assisted calculations on the same 20 mistakes.
The phrase and planned operation stayed fixed. Only the second method
received an explanation. The baseline row separately compares a
self-selected phrase with a supplied phrase. The operation row counts
expressions that ended in the planned operation. Pair and total rows
retain four correct first attempts.

For a new matched study, record the two counts and shared denominator
in `ROWS` in [the renderer](../../scripts/build_diagnostic_chart.py).
Run `python scripts/build_diagnostic_chart.py` to refresh the SVG.
The test suite checks that the image matches the registered counts.

## Automatic updates

The [Evaluation chart workflow](../../.github/workflows/evaluation-chart.yml)
validates and renders both views on relevant pull requests. When a result or
registration reaches `main`, it rebuilds the three SVGs and two Markdown
tables, then commits changed outputs if needed. Manual refresh is
also available from **Actions → Evaluation chart → Run workflow**.

This uses the repository's built-in Actions token, standard CPU execution and
the plotting dependency. It needs no model weights, GPU, external chart service,
new secret or scheduled polling. Publishing requires the repository to permit
the workflow's `contents: write` permission and pushes to `main`; a denied push
fails visibly instead of silently claiming the chart updated. Token-generated
pushes do not recursively trigger another workflow, as described in
[GitHub's workflow-trigger documentation](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow).

Existing result changes are read directly from their aggregate JSON. For a new
completed evaluation:

1. Add the public `docs/evaluations/*-results.json` and its report. Preserve all
   failures in the denominator and keep private questions, dates and grades local.
2. Add its display label, scope, exact completed-status checks and JSON Pointer
   count/denominator paths to [progress-series.json](progress-series.json).
   Add one row per compared model; use locked-test results when applicable.
3. Add display metadata to `EARLY` in the history renderer for a new
   complete-solution comparison. It reads counts from the same registry.
4. Submit the result and registration together. CI rejects missing registrations,
   pending statuses, invalid counts and unequal denominators. The merged change
   triggers the chart update; do not edit the SVG or table manually.

The small Report 001 JSON is a retrospective transcription of its existing
public results table, not a new evaluation or a change to its grades. Historical
result manifests are otherwise read unchanged.

For a local preview:

```sh
python -m pip install -r requirements-charts.txt
python scripts/build_evaluation_chart.py --preview outputs/evaluation-progress.png
```

`python scripts/build_evaluation_chart.py --validate-only` checks the data without
installing Matplotlib. The chart intentionally contains no completion dates.
