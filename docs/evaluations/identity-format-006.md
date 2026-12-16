# Identity Format 006 · Five ways to ask the same question

**Five of 24 rearranged equations passed after training, up from zero.**
The score across all five forms rose from 22 to 30 out of 120. Changing
only the instruction hurt accuracy. When we used ordinary form and
checked the constant with a calculator, the earlier model led 18 to 13.

The new adapter qualifies for another experiment. The default solver
is unchanged. This study checks one algebra step in a restricted family
of equations. It does not measure complete proofs.

## Why we changed the training examples

All 256 supervised training prompts in [Identity 004](identity-004.md)
used ordinary form. The next experiment included both forms, but
[Identity RL 005](identity-rl-005.md) got zero rewards across all 192
sampled attempts at rearranged questions. Within each group the
reinforcement algorithm saw four tied failures.

This time we supplied a correct target for each wording. For example,
the following two prompts describe the same task.

- Factor $25xy-5x-10y=199$.
- Put $199+10y+5x=25xy$ in product form.

Both have the identity $(5x-2)(5y-1)=201$. Expanding the left side
recovers $25xy-5x-10y+2$. This example illustrates the task and
sits outside the scored comparison.

## Before and after on the same equations

We started with the verified Identity RL 005 adapter on
`Qwen/Qwen2.5-Math-1.5B-Instruct`. We selected 64 equations from the
original supervised training split and paired each ordinary prompt
with its rearrangement. Both had the same target. The 128 examples
were balanced across whether adding $bd$ required a carry and whether
the coefficient of $x$ was smaller than that of $y$.

The test set contains **24 fresh coefficient families**. It excludes
swapping variables on a previously used family. The available families
all have repeated digits. Eight share a multiplier, eight share a shift
and eight reuse a digit across a multiplier and a shift. Input and
target constants were reassigned from Identity 004 training, with
no repeated pair or overlap with the new training or probe numbers.
This tests new equations with familiar numbers.

Each equation has five presentations. For $pxy-qx-ry=s$ we changed
one thing at a time, then combined the three changes.

| Form | Instruction | Equation |
|---|---|---|
| Ordinary | Factor | $pxy-qx-ry=s$ |
| Instruction | Put in product form | $pxy-qx-ry=s$ |
| Order | Factor | $pxy-ry-qx=s$ |
| Moved | Factor | $s+qx+ry=pxy$ |
| Rearranged | Put in product form | $s+ry+qx=pxy$ |

Each model generated 120 answers using greedy decoding and a
24-token limit. We checked complete one-line answers by expansion,
including the product and the end token. **The primary measure is
the rearranged form on 24 equations.** The five versions of one
equation are related observations. The total across prompts is
descriptive.

### Supervised update

Soup 0.78.0 trained the FP32 LoRA over a frozen FP16 base on one
free Kaggle T4. Only the answer and its end token contributed to
the loss. We used two epochs, effective batch size eight, seed 42
and a cosine schedule starting at 0.0001. The checkpoint was fixed
at 32 updates. We had no equal-duration ordinary-only training arm,
so we cannot separate the effect of pairing from extra training.

All 224 trainable tensors changed. The L2 norm of the change was
4.68% of the starting norm. Mean training loss was 0.204.

## Which changes helped?

| Measure | Identity RL 005 | Identity Format 006 | Gains | Losses |
|---|---:|---:|---:|---:|
| Rearranged | 0/24 | 5/24 | 5 | 0 |
| Ordinary | 10/24 | 11/24 | 3 | 2 |
| Instruction | 11/24 | 8/24 | 3 | 6 |
| Order | 1/24 | 2/24 | 1 | 0 |
| Moved | 0/24 | 4/24 | 4 | 0 |
| Both original wordings | 0/24 | 2/24 | 2 | 0 |
| All five forms | 0/24 | 0/24 | 0 | 0 |
| All prompts | 22/120 | 30/120 | 16 | 8 |
| Correct coefficients | 38/120 | 41/120 | 18 | 15 |
| Correct product | 29/120 | 40/120 | 20 | 9 |

Gains and losses refer to the same items before and after training.
Five previously incorrect rearranged answers became correct and none
regressed. With only five changed equations the two-sided exact paired
test gives $p=0.0625$. This small result needs replication.

- All five rearranged gains fixed coefficient errors. Before training,
  15 rearranged answers proposed a product smaller than $s$, impossible
  for positive $b,d$. After training, none did.
- **Term order still mattered.** The new model solved 11 ordinary
  prompts. Reversing just the linear terms broke ten of them and
  rescued one other, leaving two correct. Moving the terms without
  reversing them left four correct.
- The instruction-only control regressed. Of its six losses, five
  had wrong coefficients and one had a wrong product alone. Both
  losses in ordinary form were coefficient errors.
- Both original forms passed on two equations. Nine passed in
  ordinary form alone, three in rearranged form alone and ten
  in neither. No equation passed all five ways.

## What did rewriting and the calculator contribute?

Each entry below counts successes out of **24 equations**. The
calculator only recomputes $N=s+bd$ when all four coefficients
are verified. A model-only answer must already include the right
product.

| Input | 005 direct | 005 assisted | 006 direct | 006 assisted |
|---|---:|---:|---:|---:|
| Rearranged | 0 | 0 | 5 | 7 |
| Instruction | 11 | 16 | 8 | 10 |
| Order | 1 | 3 | 2 | 4 |
| Moved | 0 | 1 | 4 | 7 |
| Ordinary or rewritten | 10 | 18 | 11 | 13 |

The [parser](../../mtai/identity_format.py) binds coefficients to
variables and moves the terms to ordinary form. All 120 phrasings
mapped to the exact 24 ordinary inputs, so we reused those 24 outputs
per checkpoint. This is a replay of a deterministic preprocessing
rule. Counting the identical normalized inputs five times would
overstate the evidence.

Rewriting the rearranged form gives the new model nine gains and
three losses, raising its direct score from 5 to 11. Adding the
calculator brings it to 13. The earlier model gave the strongest
assisted result under that rule, **18/24**. The direct ordinary score
rose by one, while fewer answers had the correct set of coefficients
that the calculator needs.

## Is there now a reward signal?

We sampled eight attempts on each of 16 rearranged practice questions
using seed 73, temperature 0.8 and top-p 0.95. The equations had
appeared in ordinary form during Identity 004. They were excluded
from Identity RL 005 training and from both training and testing in
this comparison. They measure readiness for training on familiar
content.

Of 128 attempts, 19 were correct, 99 had coefficient errors and
ten missed only the constant. **Nine of 16 groups** contained both
a correct identity and a well-formed mathematical error. That clears
the preset threshold of eight. The other criteria also passed.
Rearranged accuracy improved, and ordinary and paired accuracy held
or improved. The earlier study used different questions and four
attempts per prompt, so the two sampling rates are not directly
comparable.

The next experiment will test whether reinforcement learning retains
these gains on fresh equations. It will check the ordinary coefficients
and term-order control explicitly. Full-proof training remains separate.

[Offline use](../architecture.md#check-an-algebraic-identity) ·
[Study runner](../../scripts/run_identity_format.py) ·
[Training chart](progress.md#targeted-training-experiments)

## Follow-up

[Identity RL 007](identity-rl-007.md) measures whether a new reinforcement
pass helps on a separate set of 24 equations, with the same five controls.

## Evidence fingerprints

We verified the starting adapter, reconstructed all 3,584 supervised
token positions across two epochs and checked the exported weights.
The local replay regraded 240 test responses and 128 practice attempts
from token IDs. A separate arithmetic check recovered the factors by
greatest common divisors and confirmed the test grades. Raw records
and weights stay private.

| Private record | SHA-256 |
|---|---|
| Fixed protocol | `6458f283c68f059c39bd51092c1b208ff705abbc3c809924e40140234784d4a0` |
| Training set | `0491660891e83efed7044deead76454ad43c7fa3b1a22f2f816500aa84656cc5` |
| Development probe | `847c0947b51525c813abf2fd902afb1fdbe50fa8602b77af67d5ee338c5fe3b2` |
| Test set | `612c6122e9a13693924cf0a2045b22b72f985b1837766849ee6a6028e1ba629a` |
| Submitted notebook | `bf05714d7bf010022d1d9959185850bdf7b3cd3e28ad336f2f21246b713623ad` |
| Kaggle export | `65fd2228f8c1bbafa147319676ca93bfb75fdfda1b28fc5bd814c7c4925bc22a` |
| Trained adapter | `651384b0960cfbc051b13e5e7e24e5644499eed32cd87d2f3eaa64d94a9da35d` |
| Independent replay | `a9fdf8dd19304f231bfe88423a5af33166419a8d6127281ce76740be0909254a` |
| Sampled probe outputs | `a280c9f1894937c31ad3c73671cb8a719939ee4eb465f32ac6f2a9f0b6be321d` |
