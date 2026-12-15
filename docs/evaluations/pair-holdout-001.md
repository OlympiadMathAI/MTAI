# Does the factor-pair repair work on new problems?

**Pilot 004 supplied 5 complete lists in 24 attempts. The repair rule recovered
8 more and abstained on 11.** Original Qwen also supplied 5 complete lists.
The two models gave identical drafts on 23 of the 24 problems. The one-list
difference after repair is weak evidence for any advantage of the adapter.

| Model | Correct draft | After filtering | After filtering and reversing | Wrong lists returned | Abstentions |
|---|---:|---:|---:|---:|---:|
| Original Qwen | 5/24 | 10/24 | 12/24 | 0 | 12 |
| Pilot 004 step 14 | 5/24 | 10/24 | 13/24 | 0 | 11 |

The middle column measures how many drafts already contained every needed
pair once invalid entries and duplicates were discarded. The final check also
tried each proposed pair in reverse. Each column uses the same 24 questions.
An abstention counts as a miss. The checker can enumerate all solutions, so
it can refuse incomplete lists. The experiment measures what can be recovered
from the model's proposed factors.

## Where the rule helped

Each task asks for every ordered positive integer pair with a specified
product and separate lower bounds on the two coordinates. Swapping the
coordinates preserves the product but can violate a bound.

| When a distinct reverse is also valid | Original draft | Original after repair | Pilot draft | Pilot after repair |
|---|---:|---:|---:|---:|
| Always | 3/8 | 6/8 | 3/8 | 6/8 |
| Sometimes | 0/8 | 2/8 | 0/8 | 3/8 |
| Never | 2/8 | 4/8 | 2/8 | 4/8 |

Five of Pilot's eight repairs needed only filtering. One needed only a reversal,
and two needed both operations. On the 11 remaining misses, at least one
required pair was absent in both orders. In five of those drafts, **none** of
the required factor pairs appeared in either order. Reordering alone cannot
recover factors the model never supplied.

Six separate controls had no valid pairs. Both models scored 0/6 unaided.
Filtering yielded the correct empty list on all six for each model. These
controls stay outside the main score because removing every entry is enough
to pass them.

## Implication for a learning reward

Seven of Pilot's eight newly repaired drafts contained invalid extra pairs.
Five included a product error. Giving the model credit for the repaired list
would reward those mistakes. The [binary reward](../../mtai/finite_rewards.py)
checks the original model text and requires a natural stop and a fully correct
answer. On these 24 tasks, each model earns five positive rewards.

The [reward audit](../../scripts/audit_pair_rewards.py) verifies the saved
replay and counts how often tool assistance would change the credit. A
separate local check compared the reward with direct enumeration on 1,960
other tasks. Across 23,606 combinations of candidate lists and stopping flags,
the two agreed every time. Checks included omissions, duplicates, extra
entries, wrong products and truncated answers. This tests the scoring code.
No reinforcement learning or other weight update ran.

## Protocol and checks

We froze the [existing rule](../../scripts/replay_pair_repair.py) from the
[exploratory study](finite-revision-001.md) before this run. Each of the 30
new tasks has a distinct composite product absent from the six earlier tasks
and the prompt example. The nonempty tasks have two to six valid pairs each.
We balanced which coordinate has the larger bound within each group. These
are deliberately selected cases in one problem family. The distribution and
prompt template limit how far the result generalizes.

The [runner](../../scripts/evaluate_finite_revision.py) generated one draft
per task for each model. We used the same pinned Qwen revision, Pilot 004
step 14, CPU FP32, greedy decoding, batches of six and an 80-token limit.
The decoder restricts the format to arrays of integer pairs. It supplies no
values or list length. All 60 responses finished within the limit. Independent
enumeration of both coordinates verified every grade and returned list.

| Private artifact | SHA-256 |
|---|---|
| Frozen tasks | `9693ed87e436787e7d40563c6857f2057e5ebc9d412f67ff5d83f95f2f725d40` |
| Protocol and source hashes | `66b1a2b6d62d530ea15e4667538331c0f1a08f20cd6ba6c411ff7851a189aad0` |
| Repair replay | `5a4290cc742fe55d4a52a15c291d6b10d56be7d05ffcc91427c80ec2d5cbf637` |

## Try the comparison with other inputs

Use the [suite format](finite-revision-001.md#running-another-local-comparison)
with your own pair tasks and a fresh output directory.

```sh
python scripts/evaluate_finite_revision.py --suite cases.json --adapter path/to/checkpoint-14 --output outputs/pair-demo --constrain-arrays --drafts-only --threads 5
python scripts/replay_pair_repair.py outputs/pair-demo
python scripts/audit_pair_rewards.py outputs/pair-demo
```

[All reports](README.md)
