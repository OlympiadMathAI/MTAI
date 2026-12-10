# Olympiad proof development evaluation 001

**Status: submitted on free Kaggle T4; results pending.** The suite contains **12 development
problems and 12 separate reserved test problems**, with three problems in each
of Algebra, Number Theory, Geometry and Combinatorics in each split. All 24
references passed two assistant mathematical reviews, and both splits were
frozen before generation. The private execution package is validated. There are
no model results for this suite yet. Kaggle reported the first saved version as
running; this is a job status, not a completed or graded result.

The [public preparation record](olympiad-proof-dev-001-preparation.json) preserves
counts, protocol and artifact hashes without private problem text or run dates.

This comparison asks whether the original base and unchanged Pilot 004 step 14
can produce complete proofs on a small, deliberately selected Olympiad problem
set. [Report 005](report-005.md) found uneven improvement and did not cover
Geometry or Counting & Probability. This proof evaluation has its own questions,
output budget and results; its scores will not be pooled with earlier reports.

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

Reviewers will read the full saved responses with model identities hidden.
Grades and any adjudications will be frozen before joining model identities.
Token limits and formatting will be recorded separately: reaching a token limit
does not by itself decide correctness, and correct formatting does not establish
a valid proof. Results will include per-topic counts and paired gains and losses,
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
