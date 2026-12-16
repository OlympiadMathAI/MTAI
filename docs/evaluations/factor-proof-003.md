# Can Qwen construct a complete factorization proof?

**No complete proof passed in either set of 48 attempts.** After
supervised training, all 48 responses finished within the budget and
42 used a readable certificate format. Every one of those 42 proposed
an incorrect identity. The first mathematical step is the immediate
obstacle.

## Before training

[The earlier proof evaluation](olympiad-proof-dev-001.md) found no
complete solutions on 12 development problems for either original
Qwen or Pilot 004. In a [separate factor-pair study](pair-holdout-001.md),
Pilot 004 supplied every requested pair in 5 of 24 drafts.

Here Qwen must supply an algebraic identity and a complete list of
decisions about possible factors. The prompt tells Qwen the method and
gives a small formatting example. It measures execution of a guided
proof. The 12 reserved Olympiad problems remain unused.

### What counts as a proof

For positive integers satisfying $pxy-qx-ry=s$, the model proposes
$(ax-b)(cy-d)=N$. The checker expands the product, checks the
coefficients, and verifies that both factors must be positive. The
model must list **every** positive divisor $u$ of $N$ once in order,
with $v=N/u$. Each row must give the integer solution

$$
x = \frac{u+b}{a}, \qquad y = \frac{v+d}{c}
$$

or reject that pair. The checker recomputes divisibility and both
bounds. It also substitutes each accepted pair into the original
equation. Omitting a rejected divisor still loses credit. A response
that reaches the token cap without an end token also fails.

This is a small arithmetic verifier implemented in Python. It checks
one family of certificates. It makes no Lean 4 proof claim.

### How we separated the questions

| Split | Equations | Questions | Use |
|---|---:|---:|---|
| Training | 64 | 128 | Two supervised passes |
| Validation | 8 | 16 | Separate descriptive comparison |
| Test | 24 | 48 | Primary comparison |
| Training-side probe | 12 | 24 | Check whether RL has enough contrasting attempts |

Each equation appears under two different lower bounds that change the
solution set. All four splits use distinct product values. Test equations
use six held-out coefficient families, accounting for swaps of the two
variables. The test has 16 questions with no solution, 16 with exactly one
and 16 with multiple solutions. Half the equations are rearranged and
worded differently. They are different equations, so wording effects
cannot be isolated.

The data checks compared every answer against direct substitution.
For these inputs, each positive factor is at least as large as its
variable and the product is at most 100. It therefore suffices to
check $1\le x,y\le100$. The primary endpoint counts valid certificates
out of 48. We also check how many equations pass under both sets of
bounds. Each pair of questions is related.

### What changed

We continued Pilot 004 step 14 on `Qwen/Qwen2.5-Math-1.5B-Instruct`
using Soup 0.78.0 on a free T4. The base stayed frozen in FP16 while the
rank-16 LoRA trained in FP32. The 32 supervised optimizer updates used a
batch of two, four accumulation steps, a cosine schedule starting at
0.0001 and seed 42. Only the assistant's answer through its end token
received supervision. We checked the masks against the collator and
reconstructed 4,790 supervised tokens per epoch, 9,580 total.

Both versions received the same prompts in the same order, with greedy
decoding and a 160-token answer budget. The last checkpoint was fixed
before the comparison. There was no search over validation or test scores.

## After training

| Measure | Pilot 004 | Trained adapter | Gains | Losses |
|---|---:|---:|---:|---:|
| Full certificates | 0/48 | 0/48 | 0 | 0 |
| Both sets of bounds correct | 0/24 | 0/24 | 0 | 0 |
| Ordinary wording | 0/24 | 0/24 | 0 | 0 |
| Rearranged wording | 0/24 | 0/24 | 0 | 0 |
| Validation (separate) | 0/16 | 0/16 | 0 | 0 |

### First failed check on the 48 test questions

| Outcome | Pilot 004 | After training |
|---|---:|---:|
| Token limit reached | 48 | 0 |
| Invalid format | 0 | 6 |
| Incorrect factorization | 0 | 42 |
| Incomplete or incorrect divisor list | 0 | 0 |
| Incorrect decision or coordinates | 0 | 0 |
| Fully correct | 0 | 0 |

The zero counts for later failures reflect the order of the checks.
No test answer got past the identity check, so these rows tell us
nothing about the model's ability to finish a proof given a correct
factorization.

All 224 adapter tensors changed. The update norm was 8.16% of the
original adapter norm. Mean training loss fell from 0.770 in the
first epoch to 0.388 in the second. This was compatible with learning
the output format while still missing every test identity.

### Where the algebra broke

Of the 42 complete, parseable responses, **33 had the wrong coefficients**.
The remaining **nine had the correct factors but the wrong product**.
The identity requires $N=s+bd$ because expanding the left side adds
$bd$. Of the 40 questions requiring a nonzero adjustment, the model
copied $s$ unchanged 22 times. This extra check reads the first line
even when later rows are malformed. It does not award partial credit.

A simple illustration is $6xy-4x-3y=33$. Factoring gives
$(2x-1)(3y-2)=35$ because the product includes an extra $2$.
Writing 33 on the right would change the equation. The model needs
to match both variable coefficients and account for that extra term.

### What happens with a correct prefix?

In an exploratory laptop check on the 24 practice questions, we supplied
all preceding reference tokens before asking for each next token. This
prevents an early mistake from spoiling the rest of the diagnostic.
The first disagreement was a coefficient on 16 questions, a digit
of the product on seven and formatting on one.

| Next token with the preceding work supplied | Matches |
|---|---:|
| Factor coefficients and shifts | 69/96 |
| Digits of the product | 30/48 |
| Digits of the ordered factors | 221/224 |
| Digits of the solution coordinates | 27/63 |
| Rejection marker | 38/55 |

These counts measure individual token predictions against one canonical
certificate. They cannot tell us how often a generated list is complete.
Even after supplying each preceding step, recovering the original
coordinates remained difficult.

### Is there enough signal for reinforcement learning?

We sampled eight responses on each of 24 separate practice questions,
with seed 73, temperature 0.8 and top-p 0.95. A useful group needed
both a valid certificate and a finished, parseable proof containing a
mathematical error. A permutation or repeated correct row alone could
not qualify. No such presentation-only errors occurred.

| Check on the 192 samples | Passed |
|---|---:|
| Complete and parseable | 128 |
| Correct factorization in a parseable answer | 9 |
| Correct factorization and complete divisor list | 8 |
| All decisions correct as well | 1 |

The single accepted sample correctly proved there was no solution.
Just **1 of 24 groups** supplied both a successful and a mathematically
wrong attempt. We required at least 12. We therefore withheld a
full-proof GRPO run. An all-zero group gives the optimizer no preference
between its attempts.

## Decision

Keep the adapter [available for local analysis](../architecture.md#verify-a-factorization-certificate-locally).
Leave the ordinary writer unchanged. Test coefficient matching and
the constant adjustment separately, then measure what still goes
wrong when the exact factorization is supplied. Use fresh evaluation
problems for future weight changes.

## Follow-up

[Identity 004](identity-004.md) tests the first line on new equations.
It also reports a matched laptop check on the 24 practice questions
from this study. In one condition we supplied only the correct first
line and asked the model to finish the proof.

## Evidence fingerprints

The local audit verified the export, training mask, loss history,
tensor changes, prompt and response tokens, and both sets of proof
decisions. It did not repeat the optimization. The data, per-question
casebook and weights remain private.

| Private record | SHA-256 |
|---|---|
| Fixed protocol | `3e358bd42f53650214bf0f852bda229349a2ad87ae1845ac040c84fe1fa3f6e2` |
| Training set | `c64ee713ace38843cd184ed4777d3fe6cddf22eaeee390fcf5ddc7d1d5256ed4` |
| Validation set | `5b64451313b872eb2af8c549d25c98b19dfaf41a56eb6028f9f0251f9907cdca` |
| Test set | `35fa4c68a8fcdcc3585b134b3125a83bf69c2a51d0fdac5bebbe5d5fe9c80d50` |
| Training-side probe | `7271a5aa9ac99aaa58a18c1f9462fbb93842d4b8f9b1cbb722b89e6f417617cf` |
| Submitted notebook | `45baaed5d2a38ad1af0d0468cc1e8716e4b11251e1c7d38f37ad26392df71ab7` |
| Kaggle export | `773ed6f9c24d5e6ad107042c39dd4a9ec1814a0eb7dc7134934ef476b77596b6` |
| Trained adapter | `517ac3e03cf0c23069113b04a420f02d0422edabf1a5402dc624ff4404b4032f` |
| Independent replay | `2d84138d7cb5c08afd3a8417f223c7eb3d1ab33e803b44a06e0adac2c17d5571` |
| Correct-prefix check | `69b4a9e3586bcfd2530c1949ce589b8c59ff1f804d29618a83a7616f9284419a` |
