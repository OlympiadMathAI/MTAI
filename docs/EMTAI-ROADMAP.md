# EMTAI · Research agenda

**Can training on the first invalid deduction help a small language model
finish unfamiliar proofs?** Our first test bed is Qwen2.5-Math-1.5B-Instruct.
We would like to identify a training method that also works on larger models.

[Both branches](ROADMAP.md) · [EMTAI overview](EMTAI.md) · [Active study](evaluations/step-001.md) · [Project status](STATUS.md) ·
[Study reports](evaluations/README.md) · [Contribute](../CONTRIBUTING.md)

## Current priority · Complete mathematical proofs

[Step 001](evaluations/step-001.md) is in data preparation. Consider two
problems that share a proof up to one line. Changing one hypothesis
reverses which next step is valid. A model that always prefers the shorter
step will fail at least one version.
[See the angle bisector example](evaluations/step-001.md#one-mathematical-example).

| Question | Comparison | Evidence needed |
| --- | --- | --- |
| Does contrasting a valid step with a real mistake improve proof writing? | Step-DPO against both original Qwen and supervised training on the same correct steps | More complete unaided proofs on unseen families, with paired gains and losses |
| Does the gain reach harder problems? | Compare the same models by topic and level | Report levels 4 and 5 separately, including regressions and any groups where all models failed |
| Does the method transfer to a larger model? | After a successful locked comparison, repeat the procedure with fresh problems and that model’s own baselines | An independent result at the larger scale |

These comparisons would test the training methods as a whole. Isolating
the effect of reversing the hypothesis would require another control.
No result on a larger model has been established.

### Work in order

1. **Collect actual errors.** Start with the 24 training questions.
   Retain successes and unusable attempts in the counts. Identify the
   first invalid inference after a sound argument. Label any invented
   alternative explicitly. Ask two reviewers to check both versions.
2. **Register the experiment.** Keep related problem families together.
   Screen public MTAI lessons, exercises and classroom examples out of new
   held-out panels along with prior study material.
   Freeze the data, checkpoint rules, compute budget and minimum gains
   before training. The design calls for at least 100 fresh development
   problems and 150 separate locked problems. Numerical thresholds remain
   open until registration.
3. **Measure full proofs.** Give each model only the problem and the
   same generation budget. Blind the reviews, grade identical texts
   consistently and resolve disagreements before revealing identities.
   Use development results to decide whether to open the locked test.
4. **Publish the decision.** Report paired counts, uncertainty, failure
   cases and topic and level breakdowns even when a trial stops early.
   Keep calculator, finite checker and Lean results separate.

### Why change the training signal?

[Proof 001](evaluations/proof-001.md) gave 3/100 complete proofs against
2/100 for the original model on its locked test. The selected checkpoint
had yet to see a level-5 example. [Proof 002](evaluations/proof-002.md)
gave every checkpoint exposure to every level and topic and increased
the training set to 2,240 proofs. Its best candidate scored 1/100 against
25/100 on a different development panel. The study stopped there.

These results leave open whether the model failed to find a useful idea,
apply a theorem correctly or finish a proof it had started. Step 001
targets the second possibility. Both earlier studies are closed and
Run 001 remains the default solver.

## Earlier work

The sections below record prior experiments and potential follow-ups.
The active research sequence is the one above. For exact counts and
protocols, use the [evaluation index](evaluations/README.md).

### Distinguishing valid steps from plausible mistakes

[Mixed 024](evaluations/mixed-024.md) removed length as a clue by
changing one token in each training step. The checker got both
verdicts right on none of the 36 training pairs.

When one fact reversed which step was correct, Mixed 024 ranked both
versions correctly in 1/8 families, up from 0/8 for
[Mixed 023](evaluations/mixed-023.md). Neither checker got every
verdict right in any family.

In [Mixed 025](evaluations/mixed-025.md), digit prediction completed
seven of eight training families and one of eight held-out families.
The frozen and trainable binary layers completed none on the held-out
questions.

[Mixed 026](evaluations/mixed-026.md) repeated the digit recipe with
three seeds. All three ranked the valid step higher in 30/32 pairs.
Judging one step at a time, they completed 23, 23 and 19 pairs, against
23 for the previous checker. A majority vote repeated the same ten errors.

In [Mixed 027](evaluations/mixed-027.md), separate scores ranked the
valid step higher in 35/48 cases. Direct choice got 11/48 right in
both orders and abstained on 29. The development split selected the
existing cutoff. It produced 20/48 complete pairs, including just 4/16
when the wording changed but the numbers stayed fixed.

In [Mixed 028](evaluations/mixed-028.md), a generated observation
reduced false accepts from 28 to 9 but increased false rejects from 9
to 33. Complete pairs fell from 19/48 to 18/48. All 48 observations
used the full budget and only five contained a clear, useful fact
specific to the changed condition.

In [Mixed 029](evaluations/mixed-029.md), asking for a relation first
raised useful observations from 1/24 to 10/24 on development questions.
Thirteen responses contained an error, including all six number theory
responses. The prompt missed three of the four criteria for testing
it with the checker.

In [Mixed 030](evaluations/mixed-030.md), the finite checker retained
five correct intermediate integers and blocked all 19 wrong proposals.
It required an independently supplied mathematical model for each
question. Those 19 questions remained unresolved.

[Mixed 037](evaluations/mixed-037.md) found that changing an expression
often left the mathematical error intact. An explanation corrected one
additional calculation compared with a supplied phrase alone.
The checker studies remain on hold. Their step-level results do not
establish that using a checker to reward generation would improve proofs.

## Earlier proof and arithmetic diagnostics

[Proof development evaluation 001](evaluations/olympiad-proof-dev-001.md) is
complete: both original Qwen and unchanged Pilot 004 produced **0/12 complete
valid proofs**. All 24 responses were reviewed twice with identities hidden;
12 separate problems remain reserved. On four selected misses, Pilot 004
completed **0/4** with a minimal hint per problem. In a separate study of
individual deductions, it justified **0/8** in each condition. Every response
reached the 256-token limit. In the [local follow-up](evaluations/step-budget-001.md),
we scored a new set of responses at two cutoffs. Pilot 004 earned 0/8
in both conditions at 256 tokens and **1/8
unaided and 3/8 with a hint** at 768 tokens. Fourteen finished naturally.
Ten of those finished responses contained a substantive error.
[One-hint follow-up](evaluations/olympiad-proof-dev-001.md#one-hint-follow-up) ·
[Single-step diagnostic](evaluations/olympiad-step-dev-001.md)

In the [short-answer comparison](evaluations/finite-revision-001.md),
both models solved 1/18 tasks and neither corrected a failed draft after
feedback. On the [fresh factor-pair test](evaluations/pair-holdout-001.md),
filtering and reversing proposed pairs recovered 8 additional lists for
Pilot and 7 for base. Both models solved 5/24 independently.

In the [eight-attempt study](evaluations/reward-sampling-001.md), the raw
reward could rank Pilot 004's drafts on **5/40 training questions**, all
about factor pairs. Only 1/64 attempts got the first proper-divisor sum
right. In the [divisor-step comparison](evaluations/divisor-steps-001.md),
direct answers and written divisor lists each yielded 0/128 correct sequences.
Partial credit distinguished attempts on just 1/16 questions per format.
In the [one-step follow-up](evaluations/divisor-skills-001.md), Pilot 004
returned 62/192 correct lists and 14/192 correct sums when given verified
addends. Only 78 addition attempts produced one integer. In the
[addition format comparison](evaluations/addition-format-001.md), requiring
one integer raised accuracy to 21/192 for original Qwen and 20/192 for
Pilot 004. Both missed every seven-addend attempt.

On [24 fresh expressions](evaluations/running-totals-001.md), requiring
running totals reduced correct finals from 11 to 3 for Qwen and from
9 to 3 for Pilot 004 out of 192 attempts each. Neither produced a fully
correct calculation.

Giving Pilot 004 [up to 768 tokens](evaluations/calculator-budget-001.md)
raised final answers from [10/24 unaided and 11/24 assisted](evaluations/calculator-001.md)
to **22/24 in both conditions**. All nine missing answers with correct
[calculator](architecture.md#give-qwen-a-calculator) results became correct.
Both assisted errors involved an irrelevant quantity.

On [12 fresh pairs](evaluations/calculator-selection-001.md), adding an
irrelevant fact reduced correct requests from 12 to 7. In an exploratory
check, the same stories yielded 11 correct requests with that fact first
and six with it last.

[Planner RL 001](evaluations/planner-rl-001-after.md) tested both orders
on 24 new stories. The [prompt change](evaluations/planner-rl-001-before.md)
fixed five requests. RL changed none of the resulting 72 calculator
actions. Only ten training groups directly contrasted a correct request
with an executable request using the irrelevant number.

[Selector RL 002](evaluations/selector-rl-002.md) supplied two possible
calculations and balanced unit type, fact order and choice position.
Complete stories went from 17/48 to 20/48. Next, measure whether the
writer can generate the candidates, decline two wrong options and
preserve the selected calculation in a complete answer.

[Factor Proof 003](evaluations/factor-proof-003.md) used paired lower
bounds and checked every proposed solution independently. Neither
model solved any of the 48 questions. The supervised adapter produced
42 complete, parseable attempts, all with incorrect factorizations.

[Identity 004](evaluations/identity-004.md) separated coefficient
matching from the constant adjustment. Correcting three products
raised 8/64 valid identities to 11/64. In a separate paired comparison,
giving the correct first line helped the earlier adapter complete
four of 24 proofs. None with multiple solutions passed.

[Identity RL 005](evaluations/identity-rl-005.md) improved direct
answers from 27/128 to 29/128. Only one of the 64 equations was
correct under both wordings.

[Identity Format 006](evaluations/identity-format-006.md) improved
rearranged answers from 0/24 to 5/24. With a consistent format and
calculator help the earlier model led 18/24 to 13/24.

[Identity RL 007](evaluations/identity-rl-007.md) produced 7/24
unaided rearranged answers and 12/24 ordinary answers on another
24 equations. With ordinary form and a calculator the system passed
20/24. Only four passed in both original forms unaided.

[Coefficients 009](evaluations/coefficient-009.md) found correct
factors in both ordinary variable orders on 11/24 for 006 and
12/24 for 007. The new solver can retry with exchanged variables,
enumerate positive solutions and check the complete list in Lean.
Only four of the 24 equations had any positive solutions.

- Test a balanced set of impossible, single-solution and
  multiple-solution equations. Keep unaided model accuracy separate
  from the optional retry, arithmetic and Lean checks.
- [False rejections](evaluations/factor-pair-decisions.md) persisted
  with the correct factorization supplied. The [isolated check](evaluations/pair-decision-008.md)
  returned no usable one-letter decisions on 68 prompts. Next compare
  computing coordinates with receiving them, then score the bound
  checks separately. Hold off on full-proof reinforcement learning
  until the model produces enough contrasting mathematical attempts.

Synthetic geometry is a presentation preference;
correctness and completeness remain the primary grading criteria.

[Report 005](evaluations/report-005.md) completed blinded assistant review of
346 responses on 173 questions. Unchanged Pilot 004 step 14 produced **135/173
complete solutions versus 122/173 for base**, with **146 versus 131** correct
answers. No new training, checkpoint reselection or promotion occurred.

The overall gain is concentrated: Algebra rose from **57/75 to 69/75**, accounting
for 12 of the 13 net additional complete solutions. Level 4 improved from
**23/38 to 30/38**, but **level 5 declined from 22/40 to 19/40**, **Number Theory
from 15/20 to 13/20**, and **Prealgebra from 21/26 to 20/26**. The combined
level-4/5 gain does not establish improvement across harder mathematics.

- Analyze the level-5 and Number Theory losses, including correct answers with
  incomplete or invalid reasoning, before designing another training experiment.
- Add reviewed coverage for Geometry and Counting & Probability dataset labels,
  which are absent from this suite. Preserve a fresh test before using findings
  from Report 005 to tune anything.
- Keep the existing default adapter unchanged while evaluating targeted changes.
  Continue using only free GPU compute and report future experiments separately.
- Preserve the 173-question denominator, the 19 source-reference exclusions and
  all review evidence. These assistant judgments are not human or Lean certification.

See [project status](STATUS.md), the [completed report](evaluations/report-005.md)
and its [frozen evaluation protocol](evaluations/broader-evaluation-plan.md).

## Existing baseline

- Soup fine-tuning and local inference for
  `Qwen/Qwen2.5-Math-1.5B-Instruct`, including a saved rank-16 LoRA adapter.
- Free Kaggle and Colab training notebooks, data preparation, export tooling,
  and an offline integration check.
- A fixed first diagnostic, preserved as [Report 001](evaluations/report-001.md).
  It scored 3/8 complete solutions for the adapter and 2/8 for the base. Both
  scored 0/2 on the proof questions.

## Three-part workflow

The first integration joins optional Gemini ideas, local Qwen generation, and
Lean 4 proof checking. Its acceptance criteria are concrete:

- One local CLI can run the stages and retain their separate artifacts.
- Qwen remains usable without a Gemini key.
- A supplied formal theorem and proof can be checked without loading a model.
- Correct example proofs pass; wrong proofs, placeholders, unsupported source,
  and unavailable or timed-out checks never receive a verified status.
- Documentation distinguishes the proved formal statement from the original
  natural-language problem.

See [architecture](architecture.md) and the [verifier guide](lean-verifier.md).
Integration tests measure the software contract; they are not a benchmark of
Qwen's ability to write Lean proofs.

## Training experiments

The first experiment selected 500 examples: 405 reached optimizer training,
45 were used for Soup's internal validation, and 50 stayed externally held out.
[Run 002](training-run-002.md) completed 10,125 optimizer-training questions.
[Report 002](evaluations/report-002.md) measured an overall regression: 61/160
complete solutions, versus 87/160 for base and 84/160 for Run 001. That regression
motivated the smaller Pilots 003 and 004 below, with reviewed data and checkpoint
selection on separate development sets before testing. More examples
alone are not an established improvement. The datasets below remain candidates
for future controlled experiments.

[Pilot 003](evaluations/report-003.md) completed this smaller comparison. Its
development gain did not carry over to the locked test: the chosen adapter had
27/32 complete solutions versus 28/32 for the base. It was not promoted.
[Pilot 004](training-pilot-004.md) has 350 reviewed examples for complete
case coverage, bounds and counting, with new development and locked-test sets.
Its free-T4 training and separate test are complete. [Report 004](evaluations/report-004.md)
selected step 14 on development, then measured 26/32 complete test solutions
versus 23/32 for base; on 13 harder test questions it scored 8/13 versus 7/13.
The different harder development subset was weaker under the primary rubric.
The [broader follow-up](evaluations/report-005.md) found a level-5 decline
from 22/40 to 19/40. The checkpoint remains experimental.

| Candidate dataset | Published scale | Intended use |
|---|---|---|
| [NuminaMath-1.5](https://huggingface.co/datasets/project-numina/NuminaMath-1.5) | 896,215 problem/solution rows | First choice; already supported by the preparation pipeline. |
| [OpenMathInstruct-2](https://huggingface.co/datasets/nvidia/OpenMathInstruct-2) | About 14 million solution pairs over roughly 600,000 questions | Complementary exact-answer and competition practice after field conversion and quality checks. |
| [OpenR1-Math-220k](https://huggingface.co/datasets/open-r1/OpenR1-Math-220k) | 225,129 problem records, with multiple traces | Later experiment; questions overlap NuminaMath and long traces need careful selection. |

Published row counts are not counts of unique usable training questions.
NuminaMath and OpenR1 declare Apache-2.0; OpenMathInstruct-2 declares CC-BY-4.0.
Pin dataset revisions and retain applicable attribution and provenance before
preparing or distributing artifacts.

1. Select a topic- and source-balanced candidate pool, initially around 15,000
   to 20,000 examples, with an explicit scan budget.
2. Deduplicate questions before splitting. Exclude all saved evaluation
   questions from every completed report and frozen evaluation suite; inspect
   potential paraphrase overlap.
3. Review a sample of solutions independently. Validity labels alone do not
   guarantee a correct proof.
4. Keep complete examples that fit the saved tokenizer's budget. The current
   training limit is 2,048 tokens and the model context is 4,096; do not cut off
   proof endings to reach a desired count.
5. Count retained optimizer examples after both validation splits. Before
   length filtering, two 90/10 splits retain about 81%, so 10,000 selected rows
   alone would yield about 8,100 optimizer examples.
6. Measure throughput on a small run before scheduling the larger free-GPU
   experiment. Quota, retained token count, and checkpoint recovery determine
   feasibility. No paid compute is part of this plan.
7. Save to new data and model directories, retain the first adapter, and publish
   a new comparison under its own report number. Once evaluation failures guide
   tuning, lock a fresh test set for the next comparison.

## Later formal-math work

The [Report 002 comparison](evaluations/report-002.md) is complete; it measures
English solutions without Lean. The [bounded repair loop](lean-verifier.md#bounded-proof-repair)
is implemented with an immutable theorem and retained attempts. Its effect on
model-generated formal proofs remains unmeasured.

The [six-case Qwen-to-Lean demonstration](formal-demo.md) passed its controlled
wiring checks, but Qwen returned prose/LaTeX rather than Lean in every proof
stage: 0/5 true propositions were verified. The false control remained rejected.
Producing valid Lean syntax is an immediate limitation; fixtures are not model
accuracy evidence.

- Build a separate suite of reviewed Lean statements covering progressively
  harder arithmetic, algebra, and proof tasks.
- Measure formalization correctness separately from proof success. Record
  rejected, timed-out, and unsupported attempts in the denominator.
- Evaluate a pinned mathlib integration before expanding beyond the initial
  standard-library checker.
- Measure the implemented bounded proof repair against a fixed formal suite
  before choosing dedicated formal-proof training data.

No date or accuracy target is promised for these research steps. More data and
more components must demonstrate their value in held-out evaluation.
