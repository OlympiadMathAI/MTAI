# Does more space help Pilot 004 justify one deduction?

## What we compare

The [earlier Kaggle study](olympiad-step-dev-001.md) stopped all 16
responses at 256 generated tokens. Pilot 004 justified 0/8 deductions unaided
and 0/8 with one hint within that budget. To isolate the effect of seeing more
of the same argument, this follow-up scores two views of a **single local
generation per prompt**.

1. Score the first 256 generated tokens.
2. Score the same response up to 768 generated tokens.

The model receives no request to revise and no feedback between the two
cutoffs. If it stops early, each view ends at the first stop token. The
shorter view must match the corresponding prefix of the longer one exactly.
This gives 16 paired comparisons across eight questions, with two prompts
per question. The views are dependent.

## Model and grading

The [local runner](../../scripts/evaluate_step_budget.py) uses
`Qwen/Qwen2.5-Math-1.5B-Instruct` at revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`, Pilot 004 step 14, greedy
decoding, one beam and seed 42. The same 16 prompts run in separate contexts
in a single batch. Their unpadded input tokens must match the prior run.
The CPU uses FP32. The earlier Kaggle run used a T4 with FP16 and processed
one response at a time. We keep its scores separate.

Use the [original rubric](olympiad-step-dev-001.md#scoring) at each cutoff.
A point requires a valid deduction and its justification. Grade what is
present even at the output limit. Two independent assistant reviewers per
view receive shuffled responses, bare questions and answer keys without the
model, condition or hint labels. Resolve disagreements before joining labels
to conditions. The text can still suggest an approach or a cutoff.

These are development questions. This comparison measures the requested
step and does not establish complete proof accuracy. The 12 reserved
questions stay unused.

The local protocol SHA-256 is
`106a31ca644181dbba493bb8c8ff23633d7e16f1e25eacb491ecfe5f93edde79`.
The private protocol binds the prompt, grading rubric, adapter, run settings,
code and previous generation hashes. The inputs and full text remain local.

[All reports](README.md)
