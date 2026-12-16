# Planner RL 001 · Before training

**The planned request won validation, 30/36 versus 27/36.** Both runs
used the same Pilot 004 weights. We selected the planned prompt for the
reinforcement learning run before measuring either prompt on the test set.

[After training and release decision](planner-rl-001-after.md) · [All reports](README.md)

## Why train the calculator request?

In the [previous experiment](calculator-selection-001.md), the calculator
evaluated every request exactly. Qwen still picked a wrong expression on
five of 12 problems with an irrelevant quantity. All five included that
quantity. Moving the irrelevant fact from the beginning to the end cut
correct requests from 11 to six on the same stories.

We separated the decision about **what to calculate** from writing a
solution. The starting point for both roles was Pilot 004, step 14,
on [Qwen2.5-Math-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct).
Only a copy of the request adapter could change. The calculator, writer
and original offline installation stayed fixed.

## What changed before learning

1. **Ask which numbers belong.** The [new prompt](../../mtai/planner_policy.py)
   asks for the target, a short justification of the inputs and one
   unevaluated expression. It includes worked demonstrations. We tested
   the entire prompt change together. Only a parsed expression and its
   value can reach the writer.
2. **Check the operation and inputs.** The [binary reward](../../mtai/quantity_reward.py)
   requires a completed request, the intended operation, every required
   integer with the correct multiplicity and the exact result. Order
   matters for subtraction and division. Giving the answer alone, using
   a spare number that cancels out, or hitting the token limit earns zero.
   The two planning lines must be present and nonempty. Their meaning
   receives no score. A correct request alone cannot certify a solution.
3. **Separate prompt selection from testing.** We generated new stories
   and kept all three versions of a story in one split. The GPU received
   only IDs and problem text for the test set. Its answer key stayed local.

The expression scorer also agreed with all 48 previously graded requests
from the earlier selection and sentence-order checks. Those cases served
as a software check and were excluded from this experiment.

## What the model saw

Each story has a plain version and two variants with the same extra fact
placed first or last. Half the stories in each split have a spare quantity
in the same unit. The six equally represented groups are sums with three,
five or seven terms, subtraction, multiplication and exact division.

| Split | Stories | Variants available | Prompts used |
|---|---:|---:|---:|
| Training | 96 | 288 | 96, one per story |
| Prompt selection | 12 | 36 | 36 per prompt |
| Held-out test | 24 | 72 | 72 per condition |

Training used 24 plain, 24 extra-first and 48 extra-last questions to
emphasize the weakness seen earlier. Four sampled requests per question
give 384 attempts on **96 distinct training problems**.

## Prompt selection on validation

| Prompt | Right expression | Misses | Time for 36 requests |
|---|---:|---:|---:|
| Original | 27/36 (75.0%) | 9 | 7.9 s |
| Planned | 30/36 (83.3%) | 6 | 15.8 s |

Both prompts used greedy decoding with a 96-token limit on the same T4
after a shared warm-up. The planned prompt gained three correct requests
at roughly twice the inference time. Validation chose the higher count,
with ties going to the original prompt. The held-out comparison measures
how well this choice transferred.

## Decision rule fixed before training

The [experiment runner](../../scripts/run_planner_rl.py) compares the old
prompt, the selected prompt with unchanged weights, and the selected
prompt after one [Soup GRPO run](../../scripts/planner_soup.py). The
second comparison isolates training. The three versions of each story
are related, so the test contains only 24 independent story groups.

For a separate check, the original writer receives one extra-fact problem
per test story, balanced by order and group, with each method's calculator
result when accepted. The writer has 768 tokens. Masked reviewers check
the final number, setup, arithmetic and consistency of the argument.

To qualify for use, the new planner must beat both baselines on total
correct requests, hold or improve every placement against the selected
prompt, and match or beat both baselines on correct and fully supported
written answers. Otherwise it stays experimental. This test cannot
establish any improvement in olympiad proofs.

## Private evidence

| Frozen record | SHA-256 |
|---|---|
| Protocol | `2a716147216b3847fa9bf00279eed3a30b2357e1548b0ad870ebf5f1c5de62cb` |
| Training pool | `ef891cf52b1f656d07e05b5171c9ff14b1ba9f8069b5f485202e76594e14e274` |
| Validation | `760060f70eb74eb8c1b9c5e6a480cc3e2c8176e80ebe057eb206b333462e644b` |
| Local test key | `378e38ae3a37ea3fdb20a5da97f333706c077e3395c9d4ac824a5001c95ad92d` |
| Writer subset | `47a5f62e5c168a90e604e80208258d65b4d243898391d98bec5845de2b30a161` |
| Submitted notebook | `e6d49174abde234385ffa2983a838fc5a8855f7b14b405c2d70179c63e049bd6` |
