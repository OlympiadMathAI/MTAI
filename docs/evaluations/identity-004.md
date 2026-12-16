# Can Qwen factor the equation before attempting the proof?

**The new adapter gave 8 correct identities in 64 attempts. The
original gave none within the 24-token limit.** Recomputing the
constant after checking the four coefficients raised the score to
11/64. All eight unassisted successes were on ordinary wording.
The [local command](../architecture.md#check-an-algebraic-identity)
keeps the original model grade separate from any calculator correction.

## What we changed

In [Factor Proof 003](factor-proof-003.md), every test proof failed at
or before the algebraic identity. Even with the preceding work supplied
correctly, 23 of the 24 first mistakes on separate practice questions
were coefficients or digits of the product.

Here the model only has to rewrite $pxy-qx-ry=s$ as

$$
(ax-b)(cy-d)=N.
$$

Expanding gives $ac=p$, $ad=q$, $bc=r$ and $N=s+bd$. We told Qwen
these relationships and showed one worked example. Each response had
to supply all five integers in one line and finish within 24 tokens.
An incorrect coefficient fails the identity even if the final number is
right. The product column always uses the true shifts as its reference.

We compared Pilot 004 step 14 with the same adapter after **two epochs
on 256 training questions**. We returned to the original checkpoint so
that the earlier proof training could not affect this comparison. It
uses `Qwen/Qwen2.5-Math-1.5B-Instruct` with a frozen FP16 base and a
trainable FP32 rank-16 LoRA. Soup 0.78.0 ran 64 updates on one free T4
with seed 42, batch size two, four gradient accumulation steps and a
cosine schedule starting at 0.0001. The independent audit reconstructed
7,168 supervised answer and end tokens. Both checkpoints used the same
greedy decoding settings on identical prompts.

### Why two constants per family?

Each family has the same four factor coefficients twice. We change
$s$ so that adding $bd$ requires a decimal carry once and no carry once.
This lets us check whether a model that finds the factors can handle a
different constant without changing the factors.

| Split | Families | Questions |
|---|---:|---:|
| Training | 128 | 256 |
| Validation | 16 | 32 |
| Test | 32 | 64 |
| Stochastic practice | 16 | 32 |

The splits share no coefficient families, even after swapping $x$ and
$y$. Every $s$ and $N$ is a distinct three-digit number. All four
coefficient digits are different, and at least one multiplier exceeds
four. These restrictions separate the task from the preceding proof
study and limit the conclusions to this subset. Rearranged questions
use different families from ordinary questions, so a difference between
those groups cannot be attributed solely to wording.

## Results

The primary score counts fully correct identities. Gains and losses
compare the same question before and after training. Family-level
scores require both constants to be correct.

| Measure | Pilot 004 | Identity 004 | Gains | Losses |
|---|---:|---:|---:|---:|
| Full identities | 0/64 | 8/64 | 8 | 0 |
| Both constants in a family | 0/32 | 3/32 | 3 | 0 |
| All four coefficients | 0/64 | 11/64 | 11 | 0 |
| Correct final product | 0/64 | 8/64 | 8 | 0 |
| Carry required | 0/32 | 4/32 | 4 | 0 |
| No carry | 0/32 | 4/32 | 4 | 0 |
| Ordinary wording | 0/32 | 8/32 | 8 | 0 |
| Rearranged wording | 0/32 | 0/32 | 0 | 0 |
| Validation (separate) | 0/32 | 11/32 | 11 | 0 |

The original model reached the cap on all 64 questions. The trained
model finished every response. Three responses were malformed, 50 had
wrong coefficients and three had only a wrong product. The final eight
were correct. The two models differed in both their ability to follow
the required format and the number of valid answers they produced.

All 224 LoRA tensors changed. Mean training loss fell from 0.625 in
epoch one to 0.177 in epoch two. This does not by itself establish
generalization. Only three families passed both constants.

## Which term failed?

For the 64 trained attempts, the model matched $a$ and $c$ 46 times each,
$b$ 13 times, $d$ 33 times and $N$ eight times. The first shift
$b$ was the weakest coefficient. A carry was required for half the
questions and the model got four right in each half. A carry alone
does not explain these results.

For a separate assisted check, the local calculator receives $s+bd$
only when all four proposed coefficients already pass. We re-expand
the corrected result and require the original equation. This recovered
the three product-only failures and left 53 test questions unanswered.
On validation the calculator raised 11/32 to 17/32. The original model
provided no eligible lines for correction.

In a separate laptop example the trained model transformed
$25xy-5x-10y=199$ into $(5x-2)(5y-1)=201$ unaided.
That example uses repeated coefficient digits and is outside the
scored split.

## Does the first line unlock a complete proof?

A separate laptop comparison used the **earlier Factor Proof 003
adapter** on its 24 practice questions. We compared greedy generation
with the same generation after supplying the correct first line. That
line used 13 of the 160 available tokens. We held the question order,
batching and total budget fixed.

| Check on the same questions | Unaided | Given the identity |
|---|---:|---:|
| Correct ordered divisor list | 8/24 | 19/24 |
| Complete certificate | 0/24 | 4/24 |
| Complete with no solutions | 0/8 | 3/8 |
| Complete with one solution | 0/8 | 1/8 |
| Complete with multiple solutions | 0/8 | 0/8 |

The divisor check compares a parseable list with the true factor pairs
independently of the submitted first line. Among the assisted attempts,
three failed to parse and two failed the ordered list check. Another
15 had the complete list but misclassified a pair or gave incorrect
coordinates. Across all parseable assisted attempts we counted 20
false rejections, four false acceptances and one wrong coordinate pair.
These are individual mistakes and a response can contain several.

The practice questions share 12 equations. Supplying the identity
helped, but 20 answers still failed. This comparison provides no
estimate of complete proof accuracy for Identity 004.

## Is another reinforcement run warranted?

On 32 separate practice questions we drew eight samples each, using
seed 73, temperature 0.8, top-p 0.95 and no top-k cutoff. Of 256
attempts, 61 were correct. **20 of 32 groups** contained both an
exact match and a complete but mathematically wrong identity. A
coefficient-only check found 24 groups with contrasting outcomes.
Both passed the predeclared minimum of 16.

The next experiment can therefore train on the **identity alone**.
Start from the verified Identity 004 adapter and keep the same
one-line prompt. Test ordinary and rearranged versions of each new
equation to separate wording from content. Keep the full-proof
experiment on hold and leave the default writer unchanged.

## Follow-up

[Identity RL 005](identity-rl-005.md) starts with these exact supervised
weights. It asks about the same equation in two wordings and checks
whether both answers are correct.

## Evidence fingerprints

The audit checked the submission, exact supervision, saved tensor
changes, generated tokens, independent coefficient expansion and
calculator decisions. The local paired comparison also replayed every
saved batch. No optimization was repeated as part of the audit.

| Private record | SHA-256 |
|---|---|
| Fixed protocol | `2523a179ce3cbf910e338b89ca02be5c32954f05a6905be0aaa6f1be825c82a0` |
| Training set | `b69f3c466530e222127caf92a33393744f0c0aa781d273a91e32fe2fccd809b9` |
| Validation set | `4f10dc2415017f9547e2ce5ea5c731305d2f1e0f50372e7081615c7430a62772` |
| Test set | `41119c111e16853efda11d77c4219e2944dc44d36d7e54cfc47dd2f9bd42a5f7` |
| Training-side probe | `efb3c80903a13aad6cd174616c52ea24796965bc0149c96a5f9f1449fc52783b` |
| Submitted notebook | `de749b7f79b5efc2ce4c2745d2cf6e2d7ad453ba9d0053da672892cd27aaf576` |
| Kaggle export | `4778eb8a8e63dc92d4e4f858f895b8dcac3aae0e15b89620a2cc35ebbdd8d65b` |
| Trained adapter | `ceab0ecc733668ee25643495f89604dd06bc9be176eff7880403369656fbedf9` |
| Independent replay | `fbf9b36b9a80acacabff263d8ecf91c7151fbb449d402c517e7269de429b14a0` |
| Calculator comparison | `8a2efbf5cc7ac7d4e45569e757fab0582184f11516014d26d02ee81a43f9a514` |
| Paired proof follow-up | `c659f523a7fba8096043d918e12f663a4522c095b98eb913847b3cbff68e291c` |
