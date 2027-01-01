# MTAI and EMTAI · Project status

[Roadmap](ROADMAP.md) · [Lessons](../lessons/README.md) · [Research overview](EMTAI.md)

## MTAI · Education

The [first four lessons](../lessons/README.md) cover algebra, number theory,
combinatorics and geometry. Students can try eight exercises with separate
hints and solutions. Teachers can use the [45-minute card activity](../lessons/oqituvchi.md)
to explore the pigeonhole principle. All materials are in English for now.

The [practice library](../lessons/library/README.md) adds 25 topics per subject.
Each has 100 generated versions with one worked example and four exercises.
The [offline book](../lessons/practice-guide.md) also organizes those same
40,000 exercises into 5,000 printable mixed sheets. The [proof workshops](../lessons/workshops.md)
add twelve separate problems. These counts describe teaching materials.
They provide no evidence about learning outcomes or solver accuracy.

The separate [hard problem collection](../lessons/hard/README.md)
contains 128 proof problems with two hints each. The 32 mixed papers
reuse those same problems. The [IMO practice list](../lessons/hard/imo.md)
links to official papers for additional practice.

The [local handwriting reader](../lessons/handwriting.md) opens images and
multi-page PDFs in English or Uzbek. It can extract a page’s text or
transcribe a crop. **Read in sections** proposes horizontal cuts for a
long solution. Students can bring consecutive pages into one review,
keep a drawing intact, and compare the draft with the original ink before
adding it to blank paper. A colored-ink reading can recover labels but may
also change symbols. Compare drafts before choosing one. The offline HTML
copy includes saved figures.
A printed Uzbek Latin sample matched after apostrophe
cleanup. A Cyrillic sample had letter errors. Check handwriting, symbols
and script conversions by eye. The reader does not grade proofs.

The [math circle handouts](../lessons/handouts/README.md) include 100
problems on 14 printable sheets. The [graph theory course](../lessons/handouts/graphs/README.md)
has eight sheets, 64 problems and a separate solution book. Four classes
and two projects cover 36 more problems across several topics. The
[archive guide](../lessons/handouts/archive.md) credits the source
problems and offers four additional worked follow-ups.

Next, we’ll use [questions and suggestions](https://github.com/OlympiadMathAI/MTAI/issues/new?template=dars.yml)
from students and teachers in the Uzbek community to improve the explanations
and choose the next topics.

## EMTAI · Research and engineering

The following results describe the experimental solver. They do not measure
student learning. Historical study names, scores and test decisions stay intact.

**The default solver still uses the Run 001 adapter.**

[Step 001](evaluations/step-001.md) is preparing a study of first-error
preferences. A change of hypothesis reverses which proof step is valid.
The CPU check passed 16 example pairs through Soup with the prefix and
stop tokens excluded from the objective. There were no weight updates
or model predictions. The [worked geometry example](evaluations/step-001.md#one-mathematical-example)
shows the feedback we want to collect.

[Proof 002](evaluations/proof-002.md) **stopped at the development gate**.
Original Qwen earned 25 complete proofs on 100 problems. The best two
checkpoints earned one each. The frozen tie-break selected step 140,
with zero paired wins and 24 losses. No model completed a level-4 or
level-5 proof. The 150 locked questions stayed closed. Run 001 remains
the default.

The [single training run](evaluations/proof-002.md#training-audit) covered
2,240 proofs twice, including 128 from NuminaMath and 2,112 from 60
parameterized families. All eight checkpoints saw every topic and level.
See [the full development results](evaluations/proof-002.md#development-results)
and [the decision](evaluations/proof-002.md#decision-and-interpretation).
Keep the calculator, finite checker and expression retry outside the
unaided model scores.

[Proof 001](evaluations/proof-001.md) studies complete proofs across
algebra, combinatorics, synthetic geometry and number theory. Its
[protocol](evaluations/proof-001-protocol.md) separates checkpoint
selection from a single locked comparison against the original base.
After a setup failure with zero updates, training v2 completed one pass
over 116 proofs. On development, step 20 tied the base at 2/50 complete
proofs and 0/14 on level 5. The frozen tie-break selected it over step 29.
On the locked test, step 20 earned **3/100 complete proofs versus 2/100**
for the base. The paired p-value was 0.50 and both scored 0/32 at level 5.
One identical answer received different completeness grades. Resolving it
consistently would still leave the gain below five. The experiment is closed.

[Mixed 037](evaluations/mixed-037.md) tested conceptual hints after planning.
Qwen recovered 6 of 20 mistakes with its own phrase, 7 with a supplied
phrase and 8 with the same supplied plan plus an explanation. All four
geometry expressions changed, yet the values stayed the same.

[Mixed 036](evaluations/mixed-036.md) tested whether supplying a phrase
from the question would help Qwen use the relevant condition. The
self-selected planner recovered 3/15 misses. The assisted planner recovered
4/15. The two wrote identical formulas in 14 cases.

[Mixed 035](evaluations/mixed-035.md) added an optional planner that
excludes digits from the selected phrase. The number of quotes containing
the changed word rose from 0/18 to 2/18. Both planners recovered the same
one mistake.

[Mixed 034](evaluations/mixed-034.md) added an optional planning step to
the local integer checker. Qwen fixed 8 of 22 misses with a plan and 7
without one. The plan gained three answers and lost two. Neither method
improved on the other in number theory.

[Mixed 033](evaluations/mixed-033.md) varied the condition and the numbers
independently. Writing a calculation recovered 8 of 18 rejected steps.
A direct guess recovered none. The two methods finished at 14/24 and 6/24
respectively. The expression method solved all four variants in two families
out of six.

[Mixed 032](evaluations/mixed-032.md) compared two fresh retries after
hiding the rejected value. A direct integer guess recovered 2 of 19 errors.
Writing an expression for the calculator recovered 6. The verifier released
7/24 and 11/24 intermediate values respectively, including five initial
successes. Neither method solved the six number theory steps.

[Mixed 031](evaluations/mixed-031.md) tested one retry on the same 21
rejected intermediate integers. Rejection alone recovered 0. Adding a high
or low hint also recovered 0. Both policies finished at 3/24 verified steps.

[Mixed 030](evaluations/mixed-030.md) tested one intermediate integer
on each of 24 development questions. With explicit constraints, exhaustive
checking caught all 19 wrong values and retained all five correct ones.
The checker is optional.

[Mixed 029](evaluations/mixed-029.md) tested starting with an equation.
Qwen produced 10 useful observations on 24 development questions, up
from 1, but made errors in 13. We kept the new prompt optional.

[Mixed 028](evaluations/mixed-028.md) added a short observation before
each judgment. Both verdicts were correct on 18/48 questions, down
from 19/48. The checker rejected 33 valid steps instead of 9. We kept
the method experimental.

[Mixed 027](evaluations/mixed-027.md) tested two ways of using the
same frozen checker. Separate scores picked the valid step on 35/48
questions. Direct comparison picked it in both orders on 11/48 and
abstained on 29. The existing cutoff got both verdicts right on 20/48.

[Mixed 026](evaluations/mixed-026.md) tested three new digit checkers
on 16 fresh held-out problem families. Seeds 42 and 137 matched the
previous checker at 54/64 verdicts and 23/32 complete pairs. Seed 2027
scored 50/64 and 19/32. All three missed the same ten decisions.

In [Mixed 025](evaluations/mixed-025.md), the new binary layer helped
the checker fit training examples. Both frozen and trained output
layers got **0/16 complete pairs** on held-out questions. Digit
prediction led with **5/16**, but got all four decisions right in
just one of eight families. None of the checkers is used for rewards.

[Mixed 024](evaluations/mixed-024.md) changed one token per training
pair. It got both verdicts right on 0/36 training pairs and 1/12
internal pairs. It caught four faults and rejected five sound steps
internally. On the separate local check it gave both steps the same
verdict on all 12 problems. Changing one given reversed which step
was correct in a separate test. The checker followed that change in
only 1/8 families. It remains outside the solver and its reward system.

In [Mixed 023](evaluations/mixed-023.md) we trained a checker to rank the
sound version of a step above a mistake. It gave both versions the
same verdict on all 12 internal problems and 11 of 12 local problems.
Its only complete local pair was flagged for similarity to earlier
material. We kept the checker out of solver training.

[Mixed 022](evaluations/mixed-019-022.md) learned to give a digit first
on all 24 prompts in each panel.
Correct decisions fell from 12 to 11 on internal validation and rose
from 12 to 13 on the separate local check. On each panel, the checker
judged both versions of just **1/12** problems correctly. In Mixed 021,
always blaming the first step tied the best unadjusted score of 12/48.
The 16-problem Mixed 020 proof comparison remains unscored.

In Mixed 019, each model completed **0/12** independent proofs and
successfully replaced one faulty step. In [Mixed 018](evaluations/mixed-010-018.md),
original Qwen, Direct and Repair all completed the same **1/24** proof
on the reused Mixed 017 panel.

[Coefficients 009](evaluations/coefficient-009.md) compared Identity
Format 006 and RL 007 on 24 new equations. In ordinary wording, 006 got the
factors right in both variable orders on **11/24** and 007 on **12/24**.
On the original prompts 007 gave 10 exact identities without help.
Allowing a verified constant correction and one swap retry gave
21 identities. An exact divisor search and a fixed Lean proof checked
the corresponding solution sets, 17 of which were empty.
The [new options](architecture.md#complete-and-check-an-integer-solution-set)
are disabled by default.

[Identity RL 007](evaluations/identity-rl-007.md) started with the
paired supervised adapter. Half of its 48 rearranged training prompts
produced both correct and mathematically wrong answers. On 24 fresh
equations, rearranged accuracy went from **6 to 7**, ordinary accuracy
from **8 to 12**, and both forms correct from **2 to 4**. Rewriting
to ordinary form and correcting the constant only after checking
the factors gave **20/24**. The new checkpoint passed the preset
criteria for further study. The default solver remains unchanged.

[Identity Format 006](evaluations/identity-format-006.md) gave the
same target for two versions of each training equation. New rearranged
questions improved from **0/24 to 5/24**. Both original wordings passed
on **2/24** equations. The instruction-only control fell from 11 to 8
and the ordinary form with a calculator fell from 18 to 13. Nine of
16 practice questions produced both a correct answer and a mathematical
error. This met the threshold for the next reinforcement experiment.

[Identity RL 005](evaluations/identity-rl-005.md) compared both wordings
of the same 64 equations. Direct answers rose from **27/128 to 29/128**
after reinforcement learning. Five answers improved and three regressed.
Only **one equation** passed in both forms. All three regressions came
from the constant term. With verified coefficients and a calculator,
the assisted score rose from **44/128 to 51/128**. The default solver
is unchanged. The follow-up above separates consistent formatting
from calculator corrections.

[Identity 004](evaluations/identity-004.md) gave **8/64 correct
identities**, up from 0/64 under the same budget. Recalculating the
constant after verifying all coefficients raised the score to **11/64**.
In a separate check, giving the earlier proof adapter the right
identity raised complete practice proofs from 0/24 to 4/24. Most
remaining errors involved deciding which pairs to keep.

For identities alone, 20 of 32 practice groups had both a correct
and a mathematically wrong attempt. This clears the requirement of
16 to try the focused reinforcement update in Identity RL 005.

[Factor Proof 003](evaluations/factor-proof-003.md) tested whether
Qwen could factor an equation and account for every possible solution.
Both models scored **0/48**. After supervised training on 128 questions,
all responses finished. Six were malformed, 33 had incorrect factor
coefficients and nine had the right coefficients but the wrong product.
Just one of 24 practice questions produced both a valid proof and a
substantive error across eight samples. The minimum for a new full-proof
RL run was 12. That full-proof run remains on hold.

[A closer look at divisor decisions](evaluations/factor-pair-decisions.md)
found 20 false rejections among 24 observable valid pairs on the
practice questions with a supplied identity. On 15 pairs where a
change in bounds should change the decision, the writer changed its
decision only once. In the [single-pair follow-up](evaluations/pair-decision-008.md),
the earlier adapter returned no valid one-letter answers. When
limited to two labels, it scored **0/17** on pairs requiring the
right decision under both bounds. Swapping the labels also gave
**0/17**. The next comparison should measure coordinates separately
from bound checks.

[Selector RL 002](evaluations/selector-rl-002.md) improved from
**17/48 to 20/48** stories correct in all four variants. On a separate
test that changed the question while keeping the facts, the score
went from **2/24 to 5/24**. Across both tests all 33 changes were
from A to B. Both options were supplied, and the trained selector
still agreed on a wrong expression in 8/96 primary order pairs.
It remains [optional](architecture.md#compare-two-calculations-offline).

[Planner RL 001](evaluations/planner-rl-001-after.md) is complete.
The [planned prompt](evaluations/planner-rl-001-before.md) improved
request selection from **59/72 to 64/72**. One Soup GRPO run on 96
questions changed the weights but left every calculator action unchanged.
Fully supported written solutions scored **17/24, 19/24 and 19/24**
for the original prompt, planned prompt and trained planner respectively.
The new adapter stays experimental and the default solver is unchanged.

On [12 fresh pairs of word problems](evaluations/calculator-selection-001.md),
adding one irrelevant numerical fact reduced correct calculator requests
from **12/12 to 7/12**. With the extra fact, Pilot 004 produced **10/12
fully supported solutions unaided and 7/12 with the calculator**.
All 48 answers finished. In a separate exploratory check of the same
stories, Qwen selected the right expression 11 times when the extra
fact came first and six times when it came last.

In the [longer answer study](evaluations/calculator-budget-001.md),
Pilot 004 scored **22/24 both unaided and with the calculator**, up
from [10/24 and 11/24 at 192 tokens](evaluations/calculator-001.md).
All 48 openings matched the original responses exactly. With up to 768
tokens, 23 of 26 missing answers became correct. Calculator assistance
fixed one error and introduced another. Both assisted misses involved an
irrelevant number. The checkpoint and default solver are unchanged.

In the [running totals study](evaluations/running-totals-001.md),
original Qwen gave **11/192** correct direct sums and Pilot 004 gave
**9/192**. With intermediate totals required, both scored **3/192**
on the final answer and **0/192** on the entire calculation. Each
missed the first sum 180 times. A new [local arithmetic checker](architecture.md#check-an-integer-sum-locally)
can flag these errors independently. The default solver and weights
are unchanged.

In the [addition format comparison](evaluations/addition-format-001.md),
requiring one integer raised original Qwen from **8/192 to 21/192** correct
and Pilot 004 from **5/192 to 20/192**. The models tied on 23 of 24
expressions under the stricter rule. Each scored just 1/128 across the
five- and seven-addend groups combined. These results give little evidence
that fine-tuning caused the difficulty with addition.

In the [separate divisor and addition tests](evaluations/divisor-skills-001.md),
Pilot 004 returned **62/192 correct divisor lists and 14/192 correct sums**.
We supplied the correct addends independently. Only 78 answers returned
a single integer, and 64 of those totals were wrong. All 130 incorrect
divisor lists included an extra entry. No weights changed.

In the [divisor-step comparison](evaluations/divisor-steps-001.md), unchanged
Pilot 004 completed **0/128 correct sequences in each format**. Writing the
divisors exposed a problem at the first step. Of 52 finished answers with
a first row, just one listed the right divisors. Partial credit distinguished
attempts on only one of 16 questions in each format.

The [eight-attempt study](evaluations/reward-sampling-001.md) found both
correct and incorrect answers on **5/40 training questions**. Pilot 004
step 14 earned 12/320 points, all on factor pairs. On the other 35 questions,
the reward could not distinguish the drafts. We are holding off on a broader
reinforcement learning run. The weights are unchanged.

In the [response length comparison](evaluations/step-budget-001.md), Pilot
004 justified **1/8 deductions unaided and 3/8 with a hint** at 768 tokens.
All four successes were incomplete at the 256-token cutoff. Both reviewers
accepted one imprecisely worded counting argument. Fourteen responses finished
naturally, and ten of those still contained errors.

On a [fresh factor-pair test](evaluations/pair-holdout-001.md), both models
produced **5/24** complete lists. A fixed repair rule recovered eight more
from Pilot 004 and seven more from original Qwen. A new [reward function](../mtai/finite_rewards.py)
scores only the original completion. No weights changed.

In the [short-answer study](evaluations/finite-revision-001.md), original Qwen
and Pilot 004 both scored **1/18** before and after feedback. All responses
finished. A separate rule recovered three more complete answers from the six
shared factor-pair drafts. We designed that rule after inspecting the errors.

In the [single-step study](evaluations/olympiad-step-dev-001.md), Pilot 004
justified **0/8 deductions** with and without hints. Every response reached
the output limit.

[Proof evaluation 001](evaluations/olympiad-proof-dev-001.md) is complete:
**0/12 complete valid proofs for both original Qwen and unchanged Pilot 004**.
All 24 responses received two independent blind assistant reviews; final grades
were frozen before unblinding. Twelve separate test problems remain unused.

The separate broader Report 005 found 135/173 complete solutions for unchanged
Pilot 004 step 14 versus 122/173 for
base. Algebra accounts for 12 of the 13 net additional solutions, while level 5,
Number Theory and Prealgebra declined. No default-model change has been made.

## What has been completed

| Work | Result | Evidence |
|---|---|---|
| Independent local solver | Soup LoRA fine-tuning of `Qwen/Qwen2.5-Math-1.5B-Instruct`; local inference works without Gemini. | [Training guide](training.md) |
| First experiment | 500 selected problems: 405 optimizer examples, 45 internal validation, 50 held out. An eight-question diagnostic scored 3/8 complete solutions versus 2/8 for base. | [Report 001](evaluations/report-001.md) |
| Larger training run | 10,125 optimizer examples and 1,266 steps on free Kaggle T4 compute. On the 160-question comparison, Run 002 scored 61/160 complete solutions, Run 001 84/160, and base 87/160. The larger run regressed overall. | [Run 002](training-run-002.md), [Report 002](evaluations/report-002.md) |
| Controlled Pilot 003 | Two learning rates, 144 optimizer examples per arm, and development checkpoint selection. The selected step 12 scored 27/32 complete solutions versus 28/32 for base on its separate test. It was not promoted. | [Report 003](evaluations/report-003.md) |
| Targeted Pilot 004 | 350 reviewed conversations: 315 optimizer examples and 35 internal validation; 40 training steps. Step 14 was selected before testing and scored 26/32 complete solutions versus 23/32 for base. | [Report 004](evaluations/report-004.md) |
| Broader Report 005 | Same step-14 checkpoint: 135/173 complete solutions and 146/173 correct answers, versus 122/173 and 131/173 for base. All 346 responses reviewed; level-5 and topic regressions retained. | [Report 005](evaluations/report-005.md), [aggregate results](evaluations/report-005-results.json) |
| Olympiad proof development 001 | Both base and unchanged Pilot 004 completed 0/12 proofs across four topics. All 24 responses reviewed twice; 481/481 integrity checks passed. Twelve reserved problems remain unused. | [Proof report](evaluations/olympiad-proof-dev-001.md), [aggregate results](evaluations/olympiad-proof-dev-001-results.json) |
| Three-component workflow | Optional Gemini ideas, local Qwen generation, and Lean 4 checking through one CLI, with separate saved evidence. | [Architecture](architecture.md) |
| Formal proof checking | Pinned Lean 4.36.0/Std verifier and bounded proof repair are implemented. Five true controlled fixtures passed and the false control was rejected; actual Qwen proposals verified 0/5 true statements. | [Formal demonstration](formal-demo.md), [verifier guide](lean-verifier.md) |
| Result preservation | Training and evaluation exports, frozen selections, full responses, grades, and checksums are retained locally. Public reports publish aggregate outcomes and evidence hashes. | [Evaluation index](evaluations/README.md) |

The training experiments start independently from the original pinned base;
their example counts must not be added together as cumulative training of one
adapter. Report scores use different question sets; compare models within each
report. Natural-language solutions were reviewed by assistants, not certified
by a human panel or Lean.

## Historical candidate · Pilot 004

- **Base:** `Qwen/Qwen2.5-Math-1.5B-Instruct`, approximately 1.5 billion parameters.
- **Pinned revision:** `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`.
- **Candidate:** Pilot 004 `lr1e-4-step14`, a rank-16 Soup LoRA adapter trained
  from the original base, not continued from Run 002 or Pilot 003.
- The [one-hint follow-up](evaluations/olympiad-proof-dev-001.md#one-hint-follow-up)
  gave Pilot 004 one hint on each of four selected misses. It scored **0/4**
  both unaided and with hints. The original 12-problem comparison scored **0/12**
  for both base and Pilot 004.
- **Separate broader evaluation:** Report 005, 135/173 complete solutions and
  146/173 correct answers, versus 122/173 and 131/173 for base. The 78 level-4/5
  questions gave 49/78 complete solutions versus 45/78, but level 5 alone
  declined from 22/40 to 19/40. Report 004 remains a separate 32-question result.
- **Default:** the existing local `outputs/math-soup/` adapter is unchanged.
  Publishing the experiment on `main` does not promote its weights.

Report 005's complete-solution gains were uneven: Algebra rose from 57/75 to
69/75 and level 4 from 23/38 to 30/38, while Number Theory fell from 15/20 to
13/20 and Prealgebra from 21/26 to 20/26. Together with the level-5 regression,
this prevents a general claim of improvement across harder math or all topics.
Gemini and Lean remain separate from the saved Qwen adapter.

### Report 005 diagnostic review

The four level-5 regressions were inspected: missed factorization, a divisor-sum
exponent error, discarded valid cases, and an unnecessary extra operation. These
responses ended naturally below their token limit. Their corrected diagnostic
proofs are retained locally; they are not fresh training or evaluation results.

All 173 questions stayed in each denominator, including two unassessable
candidate answers. The 346 primary response reviews were supplemented by 184
independent secondary reviews; 181 agreed on grades, and all three third reviews
retained the primary grades. The 3,338 run-integrity checks and 5,958 independent
grade-consistency checks passed. Those checks verify retained records and
aggregation, not mathematical correctness.

Reference preparation accepted 173 of 192 candidates, including 78 labeled
level 4/5, after 121 secondary reviews and 19 adjudications. The 19 exclusions
include correct-answer sources with typos, domain ambiguity or proof gaps;
they are not 19 wrong answers. See the [frozen protocol](evaluations/broader-evaluation-plan.md)
and [roadmap](ROADMAP.md) for context and future work.

## What we are trying next

1. Gather unaided attempts from the original Qwen model on the 24 proposed
   Step 001 training questions. Keep reviewer suggestions separate from
   actual model errors.
2. Find the earliest invalid step in each usable response. Check the
   preceding argument and both alternative deductions under the changed
   hypothesis. Track how many attempts survive review.
3. Freeze a fresh family-disjoint comparison and its decision rules before
   training. See the [research agenda](EMTAI-ROADMAP.md) for the proposed
   controls, stopping rules and larger-model replication.

The reserved Olympiad problems and both previous proof panels stay outside
the new study. Tool-assisted measurements remain separate.

## Where the evidence lives

Start with the [evaluation index](evaluations/README.md). It links to
the proof studies, the earlier numbered reports and specialized diagnostics.
The [offline count check](../scripts/check_proof_results.py) recomputes
the Proof 001 and Proof 002 decisions from published aggregate tables.
It cannot reproduce the underlying mathematical judgments.

Private questions, complete generations, review records, adapters, datasets,
result archives and exact completion times remain under
`D:\MTAI\math-core-solver`, primarily in `reports/`, `outputs/`, and `data/`.
Public status pages omit run completion dates. No weights, credentials or
private evaluation contents are included in Git.
