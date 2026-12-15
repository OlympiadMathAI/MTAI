# Does a specific error message help Qwen revise a short answer?

**Neither model corrected a failed draft.** Original Qwen and Pilot 004 each
solved the same one of 18 tasks. All 108 responses in the structured comparison
were readable and finished within the token budget.

| Model | Correct drafts | After a general reminder | After specific feedback | Answers changed by specific feedback |
|---|---:|---:|---:|---:|
| Original Qwen | 1/18 | 1/18 | 1/18 | 4/18 |
| Pilot 004 step 14 | 1/18 | 1/18 | 1/18 | 3/18 |

The general reminder reproduced every draft exactly. Specific feedback
preserved the one correct answer. On one task, both models corrected the
smallest integer but kept exponents that no longer described that integer.
On two others, both added pairs that violated a lower bound while still
missing valid pairs. A response had to satisfy every condition to pass.

Both models scored 0/6 on divisor sums, 1/6 on ordered pairs and 0/6 on
divisor-count minima in all three conditions. Their answers matched exactly
on 17/18 drafts, 17/18 general revisions and 16/18 guided revisions.
Switching the adapter changed the scores assigned to possible first digits
on one sampled prefix per family, while the highest-scoring digit stayed the
same on all three. This small check confirms the adapter affected predictions
even when greedy decoding selected the same digit.

## What a separate repair rule recovered

Both models produced **the same six pair drafts**. After inspecting Pilot
004's errors, we tried a rule that tests both orders of each proposed pair,
checks the product and both bounds, and removes duplicates. An exhaustive
checker accepts a list only if it is complete. Otherwise the rule abstains.

| Shared set of six drafts | Count |
|---|---:|
| Already correct | 1 |
| Fixed by removing an invalid pair | 1 |
| Fixed by adding missing reversed pairs | 2 |
| Still incomplete, so no answer returned | 2 |

The rule returned **4/6** complete lists, including the original correct one.
It made no new model calls. The checker itself can enumerate every solution
for this narrow family. The replay measures how much could be recovered
from factors the model had already supplied. It gives no estimate of
performance on unseen problems. No model weights changed.

The [follow-up on new products](pair-holdout-001.md) keeps this rule fixed
and separates 24 nonempty tasks from six controls with no valid pairs.

## Comparison

For each of 18 new practice problems, the model made one draft. Two independent
conversations then started from that exact question and draft. One asked the
model to check its work against the problem. The other gave a specific check
result, such as “An admissible pair is missing. Check every divisor in the first
position.” The checker supplied no reference values. A correct draft received
confirmation. Both conversations asked for one final answer and allowed the
same number of new tokens. The order of the two revisions alternated.

| Six tasks per family | What the model supplies | What the checker verifies |
|---|---|---|
| Repeated proper-divisor sums | Every successive value, excluding the start | The exact number of operations and each intermediate sum |
| Ordered factor pairs | All pairs satisfying two lower bounds | Bounds, products, duplicates and completeness by enumerating all divisors |
| Smallest integer with a given divisor count | Integer and its exponents in consecutive prime order | The least integer by exhaustive search and the matching prime factorization |

The experiment compares the original `Qwen/Qwen2.5-Math-1.5B-Instruct` and
Pilot 004 step 14 by disabling and enabling the same LoRA adapter. Each model
produces its own drafts. Inference uses the pinned base revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`, CPU FP32, greedy decoding
and an 80-token limit for every response. All weights are frozen.

## Why the answer format matters

An initial trial asked Pilot 004 for JSON through the prompt alone. We stopped
after the first saved batch. All six drafts and twelve revisions reached the
limit while writing prose. They are retained separately as a format check.

The main comparison uses an exploratory change to the decoder for every task,
model and condition. It permits only unsigned integers, array delimiters and
a stop token after the closing array. The decoder knows the shape of the
answer (numbers or pairs). It has no access to the reference, the correct
number of entries or the required values. Each prompt includes one worked
format example. In the iteration family that example always has two entries,
which could influence how many results the model emits.

An exact match earns credit. Pair order is immaterial. Unreadable or capped
responses are marked unknown and count as unsuccessful. A pass establishes
the requested finite result. The model has no space to write a derivation
under this grammar, so the experiment cannot measure proof quality. The
practice problems were selected to probe known failures and are unsuitable
for estimating general Olympiad accuracy.

## Verification

A second implementation independently enumerated all 18 references. We
checked the saved prompts, draft and feedback pairings, decoded tokens and
grades for all 108 responses, then compared every accepted repair with the
independent enumeration. The questions and full responses remain private.

The [runner used for this comparison](https://github.com/OlympiadMathAI/MTAI/blob/4ea3ab75ac83760b249788f5500026c1544e1936/scripts/evaluate_finite_revision.py)
and checker matched the hashes recorded in the run manifest. Its SHA-256 is
`555d40da0d06a023fb9d61fdc35a74db74ff62fc1a2276d3bad2b97935464a08`.

## Running another local comparison

Use the project's inference environment, cached base model and a Pilot
checkpoint containing its original `pilot-checkpoint.json`. Supply a JSON list
of tasks. For example, this short suite uses the demonstration inputs from
the prompts.

```json
[
  {"kind": "iterate", "params": [10, 2]},
  {"kind": "pairs", "params": [6, 2, 2]},
  {"kind": "minimum", "params": [4]}
]
```

```sh
python scripts/evaluate_finite_revision.py --suite cases.json --adapter path/to/checkpoint-14 --output outputs/revision-demo --constrain-arrays
python scripts/replay_pair_repair.py outputs/revision-demo
```

Use different inputs for a new evaluation. Each completed batch stores the
messages, generated token IDs, decoded answers and check results locally.
The current runner rejects constrained tasks whose complete answers cannot
fit the budget. On resume it checks the manifest, prompts, stop markers,
decoded tokens and grades. Use a new output directory after changing the
code, checkpoint, tasks or settings.

[Exact checker](../../mtai/finite_checks.py) · [Experiment runner](../../scripts/evaluate_finite_revision.py) · [Pair repair replay](../../scripts/replay_pair_repair.py) · [All reports](README.md)
