# EMTAI · Evaluation reports

[Research overview](../EMTAI.md) · [Research agenda](../EMTAI-ROADMAP.md) · [MTAI darslari](../../lessons/README.md)

EMTAI publishes the technical experiments previously reported under MTAI.
These results measure model or tool behavior. We track feedback on the Uzbek lessons separately.

Each evaluation has a separate report identifier and an explicit status. Earlier results retain their
model versions, questions, settings and grading method.
Completion dates and exact timestamps are retained in the local report archive.

## Reproduce the proof comparisons

Run `python scripts/check_proof_results.py` from the project root. This
[offline check](../../scripts/check_proof_results.py) sums the 16 topic and
difficulty groups for each checkpoint, checks paired wins and losses and
applies each study’s checkpoint rule. It also recalculates the Proof 001
locked sign test and the Proof 002 development decision. The published
counts let readers check the arithmetic. Individual responses and reviews
remain private.

| Study | Registration | Development | Locked test |
| --- | --- | --- | --- |
| Proof 001 | [Rules](proof-001-protocol.md) | [Three checkpoints](proof-001-dev-aggregate.json) | [Paired counts](proof-001-locked-aggregate.json) |
| Proof 002 | [Rules](proof-002-protocol.md) | [Eight checkpoints](proof-002-dev-aggregate.json) | [Stopped on development](proof-002.md#decision-and-interpretation) |

## Reports and charts

![Score history and gains or losses by study](../assets/run-history.svg)

[**Run history and exact scores**](run-history.md) · [Illustrated register](../assets/run-register.svg) ·
[First runs and pilots](progress-table.md) · [How to read the charts](progress.md)

**[Step 001 · When does a deduction apply?](step-001.md)**
Study design, an [Olympiad feedback guide](step-001.md#how-to-contribute-an-olympiad-idea)
and a CPU data check. No evaluation scores yet.

**[Proof 002 · Scaling proof supervision](proof-002.md)**
The base earned 25 complete proofs, the best checkpoint one. The locked
test stayed closed. See [all eight checkpoints](proof-002.md#development-results),
[training exposure](proof-002.md#four-checkpoints-per-epoch) and
[preregistered rules](proof-002-protocol.md).

**[Proof 001 · Complete proofs across four topics](proof-001.md)**
See the [frozen scoring and checkpoint rules](proof-001-protocol.md).
Track admission, training, development and the locked decision separately.

**[Mixed 037 · Does a conceptual hint change the calculation?](mixed-037.md)**
Qwen recovered 6/20 mistakes independently. With a supplied phrase it
recovered 7/20. Adding an explanation to that plan recovered 8/20.
The extra recovery came from algebra.

**[Mixed 036 · Can Qwen use a supplied condition?](mixed-036.md)**
Qwen recovered 3 of 15 mistakes with its own choice of phrase and 4 with
a supplied phrase. The one additional recovery came from number theory.

**[Mixed 035 · Can Qwen pick the decisive word when it cannot quote digits?](mixed-035.md)**
The expression alone recovered 0/18 misses. Each planner recovered the same
1/18. Digit-free selection picked the changed word twice, with one correct
calculation and one error.

**[Mixed 034 · Does a plan help Qwen choose a formula?](mixed-034.md)**
The expression alone recovered 7/22. Quoting a phrase and choosing an
operation first recovered 8/22. None of the 22 quotes included the
word that changed the problem.

**[Mixed 033 · Does Qwen adapt its calculations?](mixed-033.md)**
The calculator method recovered 8/18 and the direct retry recovered 0/18.
Six of the eight successful expressions also worked after literal substitution
of the other input numbers.

**[Mixed 032 · Can Qwen fix a step by writing an expression?](mixed-032.md)**
A fresh direct retry recovered 2/19. An expression retry recovered 6/19.
The calculator evaluated every expression exactly. Thirteen expressions
still gave the wrong number.

**[Mixed 031 · Can Qwen repair a rejected integer?](mixed-031.md)** Both
retry policies recovered 0/21. Qwen repeated the rejected integer 17 times
after a plain rejection and 18 times with a high or low hint.

**[Mixed 030 · Checking an intermediate integer](mixed-030.md)**
tested 24 proposals against independently specified finite constraints.
The check blocked 19 wrong values and kept five correct ones. No
incorrect value was replaced or counted as a solved question.

**[Mixed 029 · Starting with a mathematical relation](mixed-029.md)**
compared two prompts on 24 development questions. Useful observations
rose from 1 to 10, but 13 new responses contained a math error. The
prompt did not qualify for a fresh test with the step checker.

**[Mixed 028 · Checking the condition](mixed-028.md)** compared the
same standalone checker with and without an observation from base Qwen.
Complete pairs fell from 19/48 to 18/48. False acceptances fell from
28 to 9 while false rejections rose from 9 to 33.

**[Mixed 027 · Comparing two proposed steps](mixed-027.md)** used
the same frozen checker on 48 fresh questions. Separate scores picked
the valid step 35 times. Direct comparison picked it in both orders
11 times and abstained 29 times. Calibration left the cutoff unchanged.

**[Mixed 026 · Digit replication](mixed-026.md)** tested three seeds on
sixteen fresh families. They completed 23, 23 and 19 of 32 pairs.
The previous checker completed 23. All three repeated the same ten
errors despite ranking the valid step higher in 30 of 32 pairs.

**[Mixed 025 · Binary verification](mixed-025.md)** compared verdict
tokens with fixed and trainable binary layers. Digit prediction got
both verdicts right on 5/16 held-out pairs. Both binary variants got
0/16 complete pairs.

**[Mixed 024 · One-token mistakes](mixed-024.md)** kept the two steps
the same length. The checker correctly judged both steps on 0/36
training pairs, 1/12 internal validation pairs and 0/12 local pairs.

**[Mixed 023 · Training on paired steps](mixed-023.md)** tested whether
rewarding the correct order helps the checker spot an error. It caught
more faults and rejected more sound steps. Complete pairs fell from
1/12 to 0/12 on internal validation and stayed at 1/12 locally.

**[Mixed 019–022 · Proof repair and step checking](mixed-019-022.md)**
follows the transition from full proofs to individual verdicts. Mixed 022
scored 11/24 on internal validation and 13/24 locally, against 12/24 for
the original model on each panel. It classified both steps correctly
on just one of 12 pairs in each comparison.

**[Mixed 010–018 · Four-subject proof studies](mixed-010-018.md)**
documents the earlier regressions and matched proof comparisons.
In Mixed 018 all five conditions proved the same one of 24 problems.
The [diagnostic chart](progress.md#targeted-training-experiments)
keeps these measures separate from the complete-solution series.

**Report 005 is complete after blinded assistant review:** unchanged Pilot 004
step 14 produced **135/173 complete solutions (78.03%)**, versus **122/173
(70.52%) for base**; correct answers were **146 versus 131**. Algebra accounts
for 12 of the 13 net additional complete solutions. **Level 5, Number Theory and
Prealgebra regressed**, so the result does not show improvement across every
topic or difficulty. No model was promoted.

See [Report 005](report-005.md), its [aggregate results](report-005-results.json),
the [frozen protocol](broader-evaluation-plan.md) and [project status](../STATUS.md).

**Completed: [Olympiad proof development evaluation 001](olympiad-proof-dev-001.md).**
Both original Qwen and unchanged Pilot 004 scored **0/12 complete valid proofs**
across Algebra, Number Theory, Geometry and Combinatorics. All 24 responses were
reviewed twice independently while identities were hidden. Twelve separate
reserved proofs remain unused. [Aggregate results](olympiad-proof-dev-001-results.json).

On four selected misses, Pilot 004 produced **0/4 complete proofs unaided**
and **0/4 with one hint per problem**. Both scores use the same checkpoint.
[One-hint follow-up](olympiad-proof-dev-001.md#one-hint-follow-up)

On eight fresh practice questions, Pilot 004 justified **0/8 deductions unaided
and 0/8 with one hint**. All 16 responses reached the 256-token limit. Reviewers
graded 12 incomplete and four incorrect. [Single-step diagnostic](olympiad-step-dev-001.md)

In the [short-answer revision experiment](finite-revision-001.md), original Qwen
and Pilot 004 each scored **1/18** on drafts, after a general reminder and
after specific feedback. A separate rule returned **4/6** complete factor-pair
lists on the same six drafts, including the one already correct.

On [24 fresh factor-pair tasks](pair-holdout-001.md), each model produced
**5/24** complete lists. After filtering and reversal, the system returned
**13/24** complete lists from Pilot drafts and **12/24** from original Qwen
drafts. Six empty controls are reported separately.

The [local response length comparison](step-budget-001.md) scored the first
256 tokens of each new response and then up to 768 tokens. Pilot 004 went
from 0/8 in both conditions to **1/8 unaided and 3/8 with one hint**. One
accepted counting argument has a wording caveat.

In the [eight-attempt study](reward-sampling-001.md), unchanged Pilot 004
produced both correct and incorrect answers on **5/40 training questions**.
All 12 correct attempts out of 320 came from ordered factor pairs. Neither
of the other two tasks yielded a complete correct answer.

The [divisor-step comparison](divisor-steps-001.md) tested the same 16
fresh questions in two formats. Direct sums and written divisor lists each
produced **0/128 correct sequences**. In 72 of 74 unfinished written answers
the first row already contained an invalid divisor.

The [one-step comparison](divisor-skills-001.md) separated finding the
divisors from adding a verified list. Pilot 004 scored **62/192 on lists**
and **14/192 on sums** across 24 fresh inputs. Of 78 addition attempts
that returned the requested single integer, 64 gave the wrong total.

The [addition format comparison](addition-format-001.md) tested 24 fresh
expressions with both checkpoints. Requiring a single integer raised
original Qwen from **8/192 to 21/192** and Pilot 004 from **5/192 to 20/192**.
Under that rule the two checkpoints tied on 23 of the 24 expressions.

In the [running totals study](running-totals-001.md), original Qwen
and Pilot 004 got **11/192 and 9/192** direct sums right. Each model
gave the correct final value in **3/192** running answers. All six
had a wrong intermediate total. Neither model produced a calculation
with every step correct.

On the same 24 word problems, Pilot 004 went from
[10 correct unaided and 11 with the calculator at 192 tokens](calculator-001.md)
to [**22/24 in each condition at 768 tokens**](calculator-budget-001.md).
All 48 responses matched their original openings. Of 26 missing
answers, 23 became correct and three became explicit wrong answers.

On [12 fresh pairs of word problems](calculator-selection-001.md),
one extra numerical fact reduced correct requests from **12/12 to 7/12**.
With that fact, fully supported solutions scored **10/12 unaided and
7/12 assisted**. The report also tests sentence order separately.

### Coefficients 009

[Does exchanging the variables help?](coefficient-009.md) compares
006 and 007 on 24 new equations. Correct factors in both orders
scored 11/24 and 12/24 respectively. The report also separates
first answers, verified retries and solution sets checked by Lean.

### Identity RL 007

[Reinforcement after paired training](identity-rl-007.md) produced
24 rearranged training groups with a useful reward difference.
On fresh equations, correct rearranged answers rose from 6/24 to
7/24. With a consistent form and calculator, 20/24 passed.

### Single-pair decisions 008

[One divisor pair at a time](pair-decision-008.md) tests whether
changing a bound changes the model's answer. The report separates
what the model actually wrote from its preference between two
specified labels. The checkpoint is Factor Proof 003.

### Factor pair decisions

[Why did valid pairs disappear?](factor-pair-decisions.md) revisits
the earlier 24 practice prompts with a correct identity supplied.
The proof writer rejected 20 of 24 observable valid pairs. This
analysis does not add any questions to the original proof comparison.

### Identity Format 006

[Five ways to ask the same question](identity-format-006.md)
compares matched supervised training with the earlier adapter.
Rearranged forms improved from 0/24 to 5/24. The report shows
which controls regressed and separates rewriting from arithmetic.

### Identity RL 005

[One equation, two wordings](identity-rl-005.md) compares the
supervised adapter with its reinforcement learning continuation.
Correct identities went from **27/128 to 29/128**. The new model
solved **1/64** equations in both forms. With the calculator,
51 of 128 identities passed. [Compare the training studies](progress.md#targeted-training-experiments)

### Identity 004

[Matching the coefficients and computing the constant](identity-004.md)
compares 64 new identities before and after training. The score went
from 0 to 8, and the calculator recovered three more. The same report
includes a separate laptop check with the correct identity supplied.

### Factor Proof 003

[Guided proofs with changing bounds](factor-proof-003.md) compares
Pilot 004 and a supervised adapter on 48 questions. Both scored 0/48.
The trained model finished every attempt, but all 42 parseable answers
failed the algebraic identity check. The report includes the evidence
for deferring further full-proof reinforcement learning.

### Selector RL 002

[Paired expression choices before and after RL](selector-rl-002.md)
compares 48 stories and 24 additional sets with changing targets.
Perfect stories rose from 17 to 20. Every changed choice moved from
A to B, which limits what we can conclude about reasoning.

### Planner RL 001

| Report | What it answers |
|---|---|
| [Before training](planner-rl-001-before.md) | Why we isolated the calculator request, how we scored it and why the planned prompt won validation 30/36 to 27/36. |
| [After training](planner-rl-001-after.md) | The prompt gained five correct requests, from 59/72 to 64/72. RL tied at 64/72. Supported solutions went from 17/24 to 19/24 and remained at 19/24. |

### Broader evaluations and proof studies

| Report | Scope | Base | Compared adapters |
|---|---|---:|---|
| [001](report-001.md) | Eight-question diagnostic | 2/8 | Run 001: 3/8 |
| [002](report-002.md) | 140 selected MATH questions + 20 proofs | **87/160** | Run 001: **84/160**; Run 002: **61/160** |
| [003](report-003.md) | 32 locked-test questions after development selection | **28/32** | Pilot 003 step 12: **27/32** |
| [004](report-004.md) | 32 different locked-test questions after development selection | **23/32** | Pilot 004 step 14: **26/32** |
| [005](report-005.md) | 173 broader questions; 346 reviewed responses | **122/173** | Unchanged Pilot 004 step 14: **135/173** |
| [Proof dev 001](olympiad-proof-dev-001.md) | 12 Olympiad proof problems; 24 responses reviewed twice | **0/12** | Unchanged Pilot 004 step 14: **0/12** |

[Report 004](report-004.md) selected Pilot 004 step 14 from a development tie
(27/32 complete solutions versus 26/32 for base). On the separate **32-question
locked test**, it completed **26/32 versus 23/32** for base, with **27/32 versus
23/32** correct answers. On 13 harder questions, complete solutions were 8/13
versus 7/13. This small test supports an improvement on this suite; no checkpoint
was reselected and no model was promoted.

The table shows complete-solution counts from assistant review.
Report 005's 192 primary reference reviews, 121 secondary reviews and 19
reference adjudications retained 173 unchanged sources. The 19 exclusions include correct-answer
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
[Report 005's result manifest](report-005-results.json) records aggregate scores,
paired changes and review evidence. Its [preparation manifest](report-005-preparation.json)
preserves source-review counts, the frozen suite hash and protocol without
private questions or review records. Report 005 scores are not pooled with
Report 004 or any earlier evaluation.

The separate [Qwen-to-Lean workflow demonstration](../formal-demo.md) checks six
fixed statements and is not another math accuracy report. Controlled fixtures
verified all five true statements; actual Qwen proposals verified none of those
five because they contained prose/LaTeX instead of Lean. The false control was
rejected in both modes. Full integrity and compiler evidence is retained locally.
