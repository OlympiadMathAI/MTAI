# Identity RL 007 · Reinforcement after paired training

**The model learned from both forms of the training equations.**
On rearranged training prompts, 36 of 192 attempts earned a reward.
Half of those 48 groups contained both a success and a mathematical
error. This gives GRPO a signal it lacked in the first identity run.

On fresh equations the primary score moved from **6/24 to 7/24**.
Ordinary form improved more, from **8/24 to 12/24**. With ordinary
form and verified arithmetic the system reached **20/24**. Only four
equations passed in both original forms without help. No equation
passed all five forms.

The adapter remains available for further study. The default solver
is unchanged. These scores measure one algebraic identity in a small
family of equations. They do not measure complete Olympiad proofs.

## Before reinforcement learning

The starting checkpoint was [Identity Format 006](identity-format-006.md),
a supervised continuation of `Qwen/Qwen2.5-Math-1.5B-Instruct`.
It gave both correct answers and mathematical errors on nine of
16 rearranged practice questions. This met our threshold of eight
for trying another reinforcement pass.

The earlier [Identity RL 005](identity-rl-005.md) study had found
no successful rearranged training attempts. A group of four identical
rewards cannot teach GRPO which answer to prefer.

### The intervention

We revisited 48 of the 64 equations from the paired supervised
training split, each in ordinary and rearranged form. This makes
96 training prompts. Neither the practice questions nor test
questions supplied rewards.

For each prompt, Soup 0.78.0 sampled four completions. A complete
identity that expanded correctly, including its constant, earned
one point. Anything else earned zero. The model had 24 tokens and
had to finish with the end token. Four prompt groups made one
optimizer update. The calculator played no part in training.

One free T4 ran a single 24-step GRPO pass with DAPO loss, seed 42,
a cosine schedule starting at 0.00001 and zero KL coefficient.
Only the FP32 LoRA weights changed on the frozen FP16 base.

### How we compared the models

The primary measure was the number of rearranged equations solved
without help. We used **24 fresh coefficient families** with repeated
digits, excluding mirror images and all prior identity families. The
48 numbers used as input and target constants came from Identity 004
training. None occurred in Identity RL 005 or Identity Format 006.

Each equation contributed five prompts. Relative to ordinary form,
the three controls changed just the instruction, just the order of
the linear terms or just which side contained them. The rearranged
form combined all three changes. Both checkpoints used the same
greedy decoding and 24-token cap. The five prompts for each equation
are related. The two columns below belong to this study alone.

## Did training reward the rearranged prompts?

| Training form | Correct attempts | Mixed groups | Groups with mathematical contrast |
|---|---:|---:|---:|
| Ordinary | 103/192 | 26/48 | 26/48 |
| Rearranged | 36/192 | 24/48 | 24/48 |

A mixed group contains both reward values. The final column requires
at least one well-formed mathematical error alongside a correct answer.
The training examples were familiar. Their reward rate is separate
from the fresh comparison below.

The optimizer completed 24 updates. Of 224 trainable LoRA tensors,
224 changed. The L2 norm of the change was
0.382% of the starting norm.

## What changed on fresh equations?

| Measure | Identity Format 006 | Identity RL 007 | Gains | Losses |
|---|---:|---:|---:|---:|
| Rearranged | 6/24 | 7/24 | 2 | 1 |
| Ordinary | 8/24 | 12/24 | 5 | 1 |
| Instruction | 2/24 | 3/24 | 1 | 0 |
| Order | 4/24 | 4/24 | 0 | 0 |
| Moved | 1/24 | 2/24 | 1 | 0 |
| Both original wordings | 2/24 | 4/24 | 3 | 1 |
| All five forms | 0/24 | 0/24 | 0 | 0 |
| All prompts | 21/120 | 28/120 | 9 | 2 |
| Correct coefficients | 42/120 | 49/120 | 7 | 0 |
| Correct product | 33/120 | 38/120 | 8 | 3 |

A gain is an item that became correct. A loss is a formerly correct
item that failed. The paired rows require every named form to pass
for that equation. Coefficient and product checks are independent.

On the primary comparison, two gains and one loss give a two-sided
exact paired test of $p=1.00$. This provides little evidence of
a reliable improvement on rearranged equations. The larger total
across all forms includes several responses to each equation.

### Where the model still fails

- **The two losses were arithmetic errors.** One was ordinary and one
  rearranged. Both retained all four correct coefficients but gave
  the wrong product. Across all 120 prompts, seven sets of coefficients
  improved and none regressed.
- **Wording still changes the answer.** Of 12 ordinary successes, nine
  failed after changing only the instruction. Reversing the linear
  terms lost ten successes and gained two. Moving them to the other
  side without reordering them lost ten and gained none.
- **Longer answers would not directly address these errors.** All
  120 responses after training ended naturally in the required format.
  Of the 92 failures, 71 had incorrect coefficients and 21 missed only
  the constant.

## Separate system checks

The calculator recomputed $N=s+bd$ only after the verifier accepted
the four coefficients. We kept the original model answer and grade.
Every table entry below is a count out of 24 equations.

| Form | 006 direct | 006 assisted | 007 direct | 007 assisted |
|---|---:|---:|---:|---:|
| Rearranged | 6 | 9 | 7 | 10 |
| Instruction | 2 | 7 | 3 | 8 |
| Order | 4 | 5 | 4 | 5 |
| Moved | 1 | 4 | 2 | 6 |
| Ordinary or rewritten | 8 | 17 | 12 | 20 |

The limited [equation parser](../../mtai/identity_format.py) maps all
five supported presentations to the same ordinary prompt. We reused
one ordinary result per equation. For the new model, rewriting a
rearranged question recovered eight answers and lost three, going
from seven to 12 correct. The calculator repaired eight more. Of the
four remaining ordinary failures, three had only the shift $b$ wrong
among the four coefficients. A calculator cannot correct a wrong
factor by changing the constant alone.

### A regression on the laptop example

We also tried the [earlier illustration](identity-format-006.md)
outside the scored comparison. After rewriting to ordinary form,
Identity Format 006 solved $25xy-5x-10y=199$ unaided. Identity RL 007
found the factors $(5x-2)(5y-1)$ but left the constant at 199. The
calculator added $2\cdot 1$ and restored 201. This example shows why
we keep both the model answer and any calculator correction.

## How we decided

We required a strict improvement on rearranged equations and at least
one rearranged training group with a correct identity and a well-formed
mathematical error. We also required no declines on ordinary form,
both original forms correct, total correct across all prompts, ordinary
coefficient accuracy and the term-order control.

All seven conditions passed. We will retain the checkpoint for
research and check coefficient recovery on new equations before
considering a broader use. A separate [divisor decision analysis](factor-pair-decisions.md)
shows why even a correct identity can leave a proof incomplete.

## Verification

The local audit verified the private archive, checked the before and
after tensor fingerprints, replayed all 384 rewards and regraded
240 evaluation responses from saved tokens. A separate arithmetic
check used greatest common divisors to verify each test identity.

[Local use](../architecture.md#check-an-algebraic-identity) ·
[Reinforcement code](../../scripts/identity_soup.py) ·
[Study runner](../../scripts/run_identity_grpo.py) ·
[Training comparisons](progress.md#targeted-training-experiments)

| Private record | SHA-256 |
|---|---|
| Fixed protocol | `1f816487691de99f2b2a4feaac53828fa413d450b281d1ffd02bd5900564a7a4` |
| Training set | `f53c35930651d234ddd968a34dade5dde4a935cffc4d8bacbd3ca4830badce05` |
| Held-out equations | `c5d2d021aa986c3ca97e6c1235c6da3f70e0abe7f05a48ac1d742d076821ad22` |
| Submitted notebook | `80b3ef90b36607a4460a1ff38b1cbf05ac305e1946d57e60330498795c8f5570` |
| Kaggle export | `4c2bccbc81e6749e2c56857598ab96250b7141906c7bb77b8289bdf1f678f045` |
| Trained adapter | `976b02af95e33e02e1d6f569f1111d83fcc6656a6e96ea7175ecd2e7a8a0f8a6` |
| Independent replay | `7369d15c2bc9eecd1b575223936a8c82ae6007e7431c5adcd621ad4f442eecd9` |
| Rollout records | `4c19e580ad981974ca4d641d30bfc5829ed93c399211b0f5a4bc9eac36327cd1` |
