# Olympiad proof development evaluation 001

**Status: completed after blinded assistant review.** Both the original Qwen
base and unchanged Pilot 004 step 14 produced **0/12 complete valid proofs**.
All 24 responses were saved and reviewed twice independently; three received a
third blind review. Final grades were frozen before model identities were joined.
The separate 12-problem reserved test remains unused by model generation.

| Topic | Original base | Pilot 004 step 14 |
|---|---:|---:|
| Algebra | 0/3 | 0/3 |
| Number Theory | 0/3 | 0/3 |
| Geometry | 0/3 | 0/3 |
| Combinatorics | 0/3 | 0/3 |
| **Complete valid proofs** | **0/12** | **0/12** |

There were no paired gains or losses: both models failed all 12 problems under
the complete-proof criterion. This small, deliberately selected development
suite does not establish a general zero success rate, but it provides no evidence
that the current adapter solves these Olympiad proofs successfully.

The [aggregate results](olympiad-proof-dev-001-results.json) preserve exact counts
and evidence hashes. The [preparation record](olympiad-proof-dev-001-preparation.json)
is a historical snapshot from submission, not the current run status.

## What failed and what it means

The saved responses contain substantive mathematical failures: false
factorizations and divisor formulas, unjustified assumptions about recurrence
initial values, false geometric relations, and probability calculations that do
not describe the required events. Some arguments give an insufficient bound or
use evidence for fixed parameters to claim a uniform result. Fluent presentation
and a restated final claim did not supply the missing proof.

Every Pilot 004 response ended naturally, using 438–1,558 of the 2,048-token
budget. The base ended naturally on 11 responses and reached the limit on one.
The candidate's failures therefore were not caused by output truncation. More
tokens alone are not supported as a remedy by this experiment.

[Report 005](report-005.md) found 135/173 complete solutions for this candidate
versus 122/173 for base on a different, broader mathematics set. This comparison
instead requires complete Olympiad proofs and includes Geometry and Combinatorics.
The changed question set and output budget prevent treating the two percentages
as a before/after training drop. No weights changed between these evaluations.

Four of the missed problems were subsequently reviewed to identify a decisive
idea, a minimal hint, the first invalid step and a clean proof.

## One-hint follow-up

Pilot 004 completed **0/4 proofs unaided and 0/4 after receiving one hint per
problem**. The four cases were chosen after their original failures were known,
one per topic. This measures how the checkpoint responded to these particular
hints. Its success rate on fresh problems remains an open question.

| Topic | Unaided complete | With one hint | How the response used the hint |
|---|---:|---:|---|
| Combinatorics | 0/1 | 0/1 | Tried the suggested construction but never identified the obstruction. |
| Geometry | 0/1 | 0/1 | Attempted the reflection and identified the wrong angle. |
| Algebra | 0/1 | 0/1 | No identifiable use. The argument assumed periodicity. |
| Number theory | 0/1 | 0/1 | No identifiable use. The proposed minimum has a counterexample. |

The same step-14 adapter ran on a free Kaggle T4 with the original system
prompt, FP16 and greedy decoding. Each prompt added a single assistant-written
hint informed by the contributor's Olympiad practice notes. All four outputs
ended naturally after 516–824 generated tokens, within the 2,048-token budget.
Two independent assistant reviews agreed on every proof grade and hint-use
label. All four proofs contained a mathematical error. Neither Gemini nor Lean
participated in this evaluation.

The saved result archive has SHA-256
`bc18e9d049ac10069384d0d61bda04b492647926c3735f15d0e9d031236b15a8`.
Local verification reproduced the four prompts and decoded responses from their
token IDs and matched the adapter to the unaided run. Twelve separate problems
remain reserved. A [single-step follow-up](olympiad-step-dev-001.md) tested
whether the model could carry out a suggested deduction on fresh problems.

## Evidence and review

The completed free-T4 export passed **481/481 record-integrity checks**, including
frozen inputs, model identity, manifests, hash chains, exact prompt tokens and
full response decoding. These checks establish record consistency, not proof
validity. All 12 questions remain in each model's denominator.

An independent **405/405 grade-consistency audit** reconstructed the anonymous
packets, review coverage, adjudications, identity join and aggregate scores.
Artifact hashes support the recorded workflow; they do not independently prove
when a reviewer first saw model identities or certify the mathematics.

The 24 primary and 24 independent secondary reviews agreed on complete-proof
credit for every response. They differed on two failure classifications;
those cases and one additional diagnostic case received a third blind review.
Original reviews and final adjudications are retained separately. Full texts,
individual grades, identity maps and exact completion times remain private/local.
These are **blinded assistant judgments, not human-panel or Lean-certified accuracy**.

## Problems and reference review

The source is [Hothan/OlympiadBench](https://huggingface.co/datasets/Hothan/OlympiadBench),
pinned to revision `91184b52131e7fc9455fef848035173aea8cc01a`, using
`TP_TO_maths_en_COMP`: English, text-only mathematics proof problems from
competitions. The dataset card declares Apache-2.0. Original competition
attribution is retained where verified.

Selection targets distinct proof ideas, a mix of medium and harder problems,
and a few stretch problems. These are review judgments within this small suite;
the source's competition label alone does not establish difficulty or broad
coverage. The suite is a development diagnostic, not evidence of general IMO
proof competence.

Each retained statement and selected reference proof passed full mathematical
review, including domains, constructions, necessary cases and equality conditions.
Unresolved errors or ambiguities prevent acceptance. Statements and references
must be understandable from text alone. A source illustration is permitted only
after explicit review establishes that it supplies no essential premise or proof
step; the original source and that decision remain in the local archive.

Known local exact, normalized and lexical overlaps have been screened against
retained training and prior evaluation material. Flagged near matches must be
resolved before freezing the splits. These checks cannot eliminate every
semantic variant or establish that a public problem was unseen during base-model
pretraining. Closely related problems must not be divided between development
and reserved test sets.

The freeze binds the selected statements, reference proofs, review decisions
and split assignments to hashes before generation. References, reviewer records,
reserved test content and identity maps remain local and outside Git. Only the
development questions enter the private generation package; reference proofs
and reserved test problems are not uploaded.

## Fixed comparison

| Setting | Protocol |
|---|---|
| Original base | `Qwen/Qwen2.5-Math-1.5B-Instruct` |
| Model revision | `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35` |
| Candidate | Unchanged Pilot 004 `lr1e-4-step14` adapter |
| Development coverage | One saved response per model per problem: 24 responses |
| Generation | FP16, greedy decoding, one beam, seed 42 |
| Output budget | At most 2,048 new tokens within a 4,096-token context |
| Prompt | Existing shared solver instruction and the problem statement, identical for both models |
| Assistance | Unaided Qwen only; Gemini hints and Lean verification are not part of this comparison |
| Compute | Free Kaggle T4, device 0 |

The [shared prompt](../../solver_prompt.py) requests a complete, self-contained
solution with justified steps. No reference proof, hint or reviewer feedback is
included. The full prompt plus output budget must fit the context; oversized
inputs fail validation rather than being truncated. The adapter selected in
[Report 004](report-004.md) remains fixed. This evaluation includes no new
training, checkpoint reselection, promotion or default-adapter change.

## Proof review and reporting

The primary metric is **complete valid proofs out of all 12 development
problems per model**. Credit requires a correct conclusion supported by a complete
argument for the stated problem. A correct final expression, a plausible outline
or an unsupported central claim does not earn complete-proof credit. Incorrect,
incomplete and unassessable responses remain in the denominator.

Reviewers read the full saved responses with model identities hidden.
Grades and adjudications were frozen before joining model identities.
Token limits and formatting will be recorded separately: reaching a token limit
does not by itself decide correctness, and correct formatting does not establish
a valid proof. Results include per-topic counts and paired gains and losses,
with limitations stated for the small sample.

These are **blinded assistant judgments**, not human-panel or Lean-certified
accuracy. Source review and record-integrity checks do not provide formal
verification. Lean verification would require a faithful formal statement and a
kernel-checked formal proof; it does not directly certify an informal solution.

Elegance, concision and method preference are separate from correctness.
Synthetic geometry is preferred for explanatory feedback, while a complete valid
trigonometric or analytic proof still earns correctness credit unless the problem
itself requires a particular method. Proof completeness comes before brevity.

## Expert feedback and subsequent training

After development review, the user's Olympiad experience can help identify the
decisive insight, a useful minimal hint, the first invalid step, missing cases and
a clean complete proof. Feedback on synthetic constructions and unnecessary
calculations can guide the separate method-preference assessment. Any human
review will be recorded as such rather than inferred from assistant review.

Comments become possible training material only after conversion into validated
problem-and-proof records. Future training examples should use different problems
from this development set and the reserved test, with overlap checks repeated.
The development results can guide that work; once used for tuning, they measure
progress on a familiar development set. The reserved test stays separate until a
later fixed evaluation protocol is ready, and its results will be reported
separately. Expert corrections may improve the data, but their effect on the
model must be measured after any future training.

[All evaluation reports](README.md) · [Project status](../STATUS.md) ·
[Pilot 004 training protocol](../training-pilot-004.md)
