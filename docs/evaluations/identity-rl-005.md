# Identity RL 005 · One equation, two wordings

**Qwen got 29 of 128 factorizations right after reinforcement learning,
up from 27.** Five answers improved and three regressed. Of the same 64
equations, the model solved 28 in ordinary form, one in rearranged form
and just one in both. This is a test of a single step in a proof.

The strongest clue comes from training. **All 192 attempts at the
rearranged prompts scored zero.** That left the reinforcement algorithm
with no successful example to favor over its alternatives in any of
those groups. We retained the adapter for further study and kept the
default solver unchanged.

## Before reinforcement learning

[Identity 004](identity-004.md) passed eight of 64 questions without
a calculator. All eight used the ordinary wording, but the two
wordings used different equations. We could not tell how much the
wording mattered.

We also sampled eight answers on each of 32 practice questions.
Twenty groups contained both a correct and an incorrect mathematical
attempt. That cleared the minimum of 16 for an experiment on the
identity. Only one of 24 practice groups passed a similar check for
[complete proofs](factor-proof-003.md), so we left that task out.

## A matched comparison

We ask for each identity twice. One prompt presents the equation
as $pxy-qx-ry=s$. The other gives $s+ry+qx=pxy$ and asks for product
form. Both require the same five numbers for $(ax-b)(cy-d)=N$.

Each of 32 new test families also has two constants. Calculating $s+bd$
requires a carry once and no carry once. The result is **128 prompts,
64 equations and 32 families**. The family is the appropriate unit
for judging consistency. Ten families have four distinct coefficient
digits. The other 22 allow repeated digits, a case outside the
supervised training distribution. A separate 12 families contribute
24 validation prompts.

The 48 training equations use coefficient families from the Identity
004 training split. Both wordings appear in training. No Identity 004
validation, test or practice family appears in this training set.
Across the new splits, we reassigned the constants $s$ from the
earlier training set to different equations. Every target product
$N$ is new. We held both models to greedy
decoding and the same 24-token cap in evaluation. These questions
differ from the original Identity 004 test, so compare the two
columns in this report.

### What changed in the model

The starting point was the verified step-64 Identity 004 LoRA on
`Qwen/Qwen2.5-Math-1.5B-Instruct`. Soup 0.78.0 used TRL 0.29.1
on one free T4. We trained the FP32 LoRA over a frozen FP16 base for
one GRPO pass with DAPO loss, a cosine schedule starting at 0.00001,
zero KL coefficient and seed 42.

The 96 training prompts each received four sampled attempts. We used
four groups per optimizer update, for 24 updates. An attempt earned
one point only when the model finished a valid one-line identity
within the limit. The verifier checks the full expansion, including
the constant. Calculator assistance earned no credit in training or
the primary evaluation.

## What training rewarded

| Wording | Prompts | Attempts | Exact identities | Groups with both successes and errors |
|---|---:|---:|---:|---:|
| Ordinary | 48 | 192 | 47 | 24 |
| Rearranged | 48 | 192 | 0 | 0 |

GRPO compares each attempt with the other attempts for that prompt.
In 70 groups every attempt failed. In two groups all four passed.
Only the remaining 24 groups gave a within-group reward difference.
All 24 included a well-formed mathematical error. This explains why
more samples alone may do little for the second wording. The same
weights serve both wordings, so transfer is still possible.

The trainer recorded 24 optimizer steps. All 224 LoRA tensors changed
across 4,358,144 trainable parameters. The L2 norm of the change was
0.363% of the starting norm. Of 384 attempts, 371 ended naturally.
One capped attempt contained an internal token that also serves as
padding. The archived trainer used a different token for stopping.
We corrected the local replay check to flag that sample and retain
its zero score. All evaluation sequences passed the original stop
checks.

## After reinforcement learning

| Measure | Identity 004 | Identity RL 005 | Gains | Losses |
|---|---:|---:|---:|---:|
| Full identities | 27/128 | 29/128 | 5 | 3 |
| Correct in both wordings | 0/64 | 1/64 | 1 | 0 |
| All four variants correct | 0/32 | 0/32 | 0 | 0 |
| All four coefficients | 44/128 | 51/128 | 7 | 0 |
| Correct final product | 27/128 | 29/128 | 5 | 3 |
| Ordinary wording | 27/64 | 28/64 | 4 | 3 |
| Rearranged wording | 0/64 | 1/64 | 1 | 0 |
| Four distinct digits | 10/40 | 12/40 | 2 | 0 |
| Repeated digits | 17/88 | 17/88 | 3 | 3 |
| Carry required | 12/64 | 13/64 | 2 | 1 |
| No carry | 15/64 | 16/64 | 3 | 2 |
| Validation (separate) | 3/24 | 5/24 | 2 | 0 |

A gain is a previously wrong answer that became correct. A loss is
the reverse. For paired and family rows, every variant has to pass.
The product check compares the proposed $N$ with the true $s+bd$
even if the model proposed incorrect factors. The two measures happened
to agree on these prompts.

The primary result rose from **21.09% to 22.66%**, a gain of 1.56
percentage points using the unrounded scores. Four families improved,
three declined and 25 tied on the number of correct answers. An
exploratory two-sided sign test on the seven changed families gives
$p=1.00$. This single run provides little evidence of a reliable
accuracy gain. The subgroup rows overlap and use small samples.

### Where the answers changed

- **Coefficients improved.** Seven previously wrong sets of coefficients
  became correct and none regressed. Five of the seven also had the
  right product. The other two still failed the constant check.
- **Arithmetic caused all three losses.** Each previously correct line
  kept all four coefficients and changed only the product. All three
  used ordinary wording. One required a carry and two did not.
- **Wording made the largest difference.** On the rearranged
  prompts, 33 proposed products were smaller than $s$. This is impossible
  because $b,d>0$. None of the ordinary responses did that. Every test
  answer finished within the same token limit. Four rearranged responses
  failed the format check after training. Changing the equation order,
  sides and phrasing together leaves their individual effects unresolved.

### What the calculator can repair

We checked the coefficients first. Only after verifying $ac=p$,
$ad=q$, $bc=r$ and the normalization conditions did the calculator
recompute $N=s+bd$. We then checked the complete expansion again.

| System | Already correct | Product repaired | Total with calculator |
|---|---:|---:|---:|
| Identity 004 | 27 | 17 | 44/128 |
| Identity RL 005 | 29 | 22 | 51/128 |

The 22 repairs include all three regressions. The remaining 77
responses had wrong coefficients or invalid formatting. Assisted
counts stay separate from the model's own score.

## Decision and next test

The predeclared criteria for further study were more exact identities,
more equations correct in both wordings, and no decline in either
wording, validation or correct coefficients. All passed. Only one
equation survived the wording change and no family passed all four
variants. The default proof writer stays in place.

On fresh equations, compare the raw input with a consistent equation
format, each with and without the calculator. Score unique equations
once when both prompts normalize to identical text. Check that the
rewrite preserves the mathematics. Before another reinforcement pass
on rearranged questions, look for groups with both correct and incorrect
attempts. Full proofs still need a separate test of which divisor
pairs the model wrongly discards.

[Offline identity check](../architecture.md#check-an-algebraic-identity) ·
[Training comparisons](progress.md#targeted-training-experiments) ·
[Training code](../../scripts/identity_soup.py) ·
[Experiment runner](../../scripts/run_identity_rl.py)

## Follow-up

[Identity Format 006](identity-format-006.md) tests a supervised
update on matched wordings. Separate controls change the instruction,
the order of the linear terms and the side of the equation.

## Evidence fingerprints

The local audit verified the archive, checked the adapter change,
reconstructed the training prompts from their recorded positions
and regraded all 384 attempts and 304 evaluation outputs from saved
tokens. It did not rerun stochastic training. Raw examples, responses
and weights remain private.

| Private record | SHA-256 |
|---|---|
| Fixed protocol | `86128ed4521725fd1ac937a9e8f48cb9ba062e66c8c88ce2ff201b4aab5b9367` |
| Training set | `4dbf69d84409f7f60cc3fec3e5418caeeb75965d510ca88da0e3d6c24bd8f0b3` |
| Validation set | `31e9b64202b98c0ff7d0a4d054efa96ac1ecfac5b0e4991574dcb832ba78f610` |
| Test set | `31c8b04efe89a085b716d82742ae7f7d7cb1ac69314d77a876a02cfef2c82cd0` |
| Submitted notebook | `8879b7e678f920bd105f990f93668012a78a2ee79d8e7de85c451c15918054e7` |
| Kaggle export | `ece1c28b738e72c53e09b8283edb1b9b06cc3c524ec4cc4c0ca54c45e6b5e477` |
| Trained adapter | `be0d7042a28fb39473e59525516fb6beb597230caf98a63ba2983434467d8bb9` |
| Independent replay | `8194831456fec268ae51b2011c84cddd1f8bea7a1aa15edac3abf41cc2c23b6e` |
| Rollout records | `aca4d987a82194a11b51ece0d5306bdfb9ef4b86e4197db65be90cf8cdef19c9` |
