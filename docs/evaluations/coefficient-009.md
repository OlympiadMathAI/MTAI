# Coefficients 009 · Does exchanging the variables help?

On 24 new equations, [Identity Format 006](identity-format-006.md)
got the factors right in **11/24** in both orders of the variables.
[Identity RL 007](identity-rl-007.md) did so on **12/24**.
The newer checkpoint gained one equation and lost none on this measure.
That small change gives us little evidence of general improvement.

For 007 in ordinary wording, the first attempt gave **10/24**
correct identities. Checking the factors and correcting the constant
when possible gave **17/24**. One retry with the variables exchanged
recovered **4** more. That last result requires extra computation.
These are the same two checkpoints throughout. No weights changed.

## Design

We froze 24 new coefficient families before running the models. We
excluded earlier identity equations, their mirror images and the laptop
example. We chose eight cases each with equal slopes, equal shifts, or
a slope equal to the other shift. Half required a decimal carry.
The 48 constants were familiar individually from Identity 004 training.
None of their original pairings recurred.

Each equation appeared in ordinary and rearranged wording, with
and without exchanging $x$ and $y$. Both adapters saw the same 96
prompts in the same shuffled batches. We used greedy CPU inference
in FP32 with 24 tokens including the end token. The four versions of
one equation are related. Earlier GPU comparisons used different
equations and precision.

For $pxy-qx-ry=s$, we check $(ax-b)(cy-d)=N$ by requiring

$$
ac=p,\qquad ad=q,\qquad bc=r,\qquad N=s+bd.
$$

Exchanging the variables swaps $q$ and $r$. It also exchanges
$(a,b)$ with $(c,d)$ and leaves $N$ unchanged. We reverse that
exchange and check the result against the original equation.

## First answers and verified retries

Every entry below counts equations out of 24. **Both orders** is
the primary measure in ordinary wording. It requires correct factors
twice. **With retry** accepts a verified result in either order,
using the original first. We replayed that rule on the saved batches.
The [local command](../architecture.md#retry-with-the-variables-exchanged)
actually runs the second prompt only after failure.

| Adapter | Wording | First unaided | With retry | First + calculator | Retry + calculator | Both orders, factors |
|---|---|---:|---:|---:|---:|---:|
| 006 | Ordinary | 8 | 11 | 16 | 20 | 11 |
| 007 | Ordinary | 10 | 14 | 17 | 21 | 12 |
| 006 | Rearranged | 3 | 4 | 6 | 8 | 1 |
| 007 | Rearranged | 3 | 4 | 6 | 8 | 2 |

In ordinary wording, 007 gained three first answers and lost one
relative to 006. In rearranged wording both solved the same three.
The calculator only adjusts $N$ after all four coefficients pass.
A successful retry leaves the first answer's grade unchanged.
Rearranging the equation also changes the instruction and term order.
This comparison cannot attribute a change to any one of them.

## Which coefficient went wrong?

The columns count responses across both variable orders, 48 per
row. A wrong factor may still give an internally consistent constant.
The fourth numeric column counts how often $N$ matches $s+bd$ using
the model's own shifts among answers with wrong factors.

| Adapter | Wording | Only $b$ wrong | Only $d$ wrong | Other factor error | Internally consistent | Invalid format or capped |
|---|---|---:|---:|---:|---:|---:|
| 006 | Ordinary | 10 | 3 | 4 | 12/17 | 0 |
| 007 | Ordinary | 9 | 2 | 4 | 13/15 | 0 |
| 006 | Rearranged | 15 | 8 | 16 | 29/39 | 0 |
| 007 | Rearranged | 15 | 8 | 15 | 28/38 | 0 |

On ordinary prompts, 007 calculated the constant correctly for
its own incorrect factors in 13 of 15 misses. In nine of the 15,
only $b$ was wrong. This explains why recomputing the constant
alone cannot fix those answers.

For unequal shifts, we can ask whether a single error follows
the same output position or the same mathematical shift when
the variables trade places. We include only equations with a
single shift wrong in each order.

| Comparison | Same position | Same true shift |
|---|---:|---:|
| 006 ordinary | 0 | 0 |
| 007 ordinary | 0 | 0 |
| 006 rearranged | 1 | 1 |
| 007 rearranged | 1 | 1 |

These small subsets cannot establish the cause of the errors.

## What could the tools prove?

We added this engineering check during the comparison. We used
ordinary wording, calculator help and at most one variable swap.
For every verified identity, an exact divisor search produced
a list of positive integer solutions. A separate search substituted
into the expanded equation. The [Lean template](../lean-verifier.md#factor-identities)
then checked that the solution list is complete for all $x,y\ge 1$.

| Adapter | Verified sets | Empty | One solution | Two solutions | No verified identity |
|---|---:|---:|---:|---:|---:|
| 006 | 20/24 | 16 | 2 | 2 | 4 |
| 007 | 21/24 | 17 | 2 | 2 | 3 |

Across the entire test, 20 equations have no solution, two have
one and two have two. That leaves only four opportunities to find
any solutions. Empty lists still require a proof of impossibility.
We checked 21 distinct theorems and reused identical verified
statements and proofs across adapters.

**Qwen supplied the factors.** Python enumerated the pairs and
wrote the proof. Lean checked the formal theorem. These numbers
measure this narrow combination of tools. They give no estimate
of unaided Olympiad proof accuracy. The default writer is unchanged.

### Laptop example

Outside the test, we asked 007 to factor $25xy-5x-10y=110$ after
normalizing a rearranged prompt. It produced $(5x-2)(5y-1)=112$
on the first attempt. The calculator confirmed the constant.
The divisor search found $(2,3)$ and $(6,1)$. Lean verified that
these are exactly the positive integer solutions. The
[example command](../architecture.md#complete-and-check-an-integer-solution-set)
uses the same ordinary equation.

## Verification

We replayed the prompts and completion tokens with the pinned local
tokenizer. Independent graders recovered the factors by enumerating
primitive pairs and by reducing fractions. We checked the calculator
and swap mapping against the original equation.

| Private record | SHA-256 |
|---|---|
| Frozen input and inference manifest | `3c1ce19704f1dbf7a97559b6f2cd31ad9609bc2b82e540fe8e0444dacfb76fd3` |
| Responses and token traces | `e63e8066fc821140e13deb52f0540d766bbf40c9519c87d42f201b851dc68602` |
| Grades and paired comparisons | `ccf7298ad20030ebc819699a3a535c27035e08e4d05c83751c0afb9d1aec5739` |
| Exact completion and formal evidence | `98d6a5c7b3641345fc485e7eb2ef6d846496aa078bd037eb0a32bebe74e4b497` |
