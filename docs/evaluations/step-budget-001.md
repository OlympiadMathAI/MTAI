# Does more space help Pilot 004 justify one deduction?

**Four responses that were incomplete at 256 tokens contained a justified
deduction by 768 tokens.** The model finished 14 of 16 responses naturally
at the longer limit. Most of those finished arguments still contained a
mathematical error.

| Local budget | Condition | Justified | Incomplete | Incorrect | Unassessable | Hit limit |
|---|---|---:|---:|---:|---:|---:|
| 256 | Unaided | 0/8 | 5 | 3 | 0 | 8 |
| 256 | One hint | 0/8 | 7 | 1 | 0 | 8 |
| 768 | Unaided | 1/8 | 1 | 6 | 0 | 1 |
| 768 | One hint | 3/8 | 0 | 5 | 0 | 1 |

Of the 12 incomplete prefixes, four became correct, seven became incorrect
and one remained incomplete. The four prefixes already judged incorrect
remained incorrect. The short limit hid some valid reasoning. It also cut
off arguments that went on to make substantive errors.

At 768 tokens, a hint accompanied a gain on three questions and a loss on
one. Neither condition succeeded on the remaining four. On one number theory
question, the unaided argument proved the required divisibility. The hinted
response established a weaker congruence and asserted the stronger result.
The sample is too small to infer that hints reliably improve performance.

**Review caveat.** One accepted counting argument described repeated
occurrences imprecisely. Both reviewers read the explicit sum and averaging
step as counting with multiplicity. We kept their grade. Requiring a precise
distinction between occurrences and distinct objects in that sentence would
lower the hinted score from 3/8 to 2/8.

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
one response at a time. We verified all 16 input sequences. The first 256
generated tokens matched the T4 run exactly for 15 of 16 prompts. We keep
its scores separate. Within the local comparison, all 16 short responses
matched the corresponding longer prefixes exactly.

We applied the [original rubric](olympiad-step-dev-001.md#scoring) to the
text available at each cutoff. A point requires a valid deduction and its
justification. A separate pair of independent assistant reviewers for each
view received shuffled responses, bare questions and answer keys without
the model, condition or hint labels. Reviewers agreed on 15/16 labels at
each cutoff. A third blind reviewer resolved the one disagreement in each
view before we joined the grades to conditions. The text can still suggest
an approach or a cutoff.

These are development questions. This comparison measures the requested
step and does not establish complete proof accuracy. The 12 reserved
questions stay unused.

The local protocol SHA-256 is
`106a31ca644181dbba493bb8c8ff23633d7e16f1e25eacb491ecfe5f93edde79`.
The private protocol binds the prompt, grading rubric, adapter, run settings,
code and previous generation hashes. The inputs and full text remain local.

| Private evidence | SHA-256 |
|---|---|
| 256-token responses | `ceeff4b22e4e6af84dfa5e43f73a9f3d0654d34ebaa5a4567ceff9e6d20820b6` |
| 768-token responses | `ddf1c37827ab225b9e12138676e843e0c2df50cd1744f6646506b69afb744326` |
| Final grades and paired counts | `8cfd33519df7035cf62545939dee97f0ba2a23d981a34d3dc6e1f6c1c05c79e3` |

[All reports](README.md)
