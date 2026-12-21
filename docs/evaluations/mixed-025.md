# Mixed 025 · Can a binary layer learn when a step is valid?

**The learned layer fixed six held-out mistakes and introduced six
new ones.** It completed 8 of 16 training pairs versus 5 for the fixed
layer. Both completed zero held-out pairs. Digit prediction did best
in this trial with 5 of 16 held-out pairs, but got all four decisions
right in only one of the eight new problem families.

[Mixed 024](mixed-024.md) failed to accept the sound step and reject
the mistake on any of its 36 training pairs. In this study, each step
is correct under one set of givens and incorrect under another. A
checker that ignores the givens can get half the verdicts right while
missing every complete family.

## Experiment

We wrote eight training families and eight separate evaluation families.
Each split contains two families each from algebra, geometry, number
theory and combinatorics. Changing one token in a given reverses which
of two proposed steps is correct. The steps also differ by one token.
All four combinations stay together. Each split has 32 individual
verdicts, 16 pairs and eight families.

The questions have no exact or number-masked matches across families
or against 76 questions from the preceding checker studies. This screen
does not cover the full training history or Qwen pretraining. These
short steps test a prerequisite for checking proofs. They provide no
estimate of performance on complete olympiad problems.

## Three controlled comparisons

All three conditions start from Qwen2.5-Math-1.5B-Instruct and fresh
rank-16 LoRA weights. Each uses the same training prompts, with one
family per microbatch and four families per update. The budget is 32
passes and 64 updates per condition, with seed 42, AdamW and a cosine
schedule starting at 0.0001. Soup handles training. The held-out prompts
stay outside the training notebook.

| Condition | Score | Supervision alongside pair ranking |
|---|---|---|
| Digit | Logit for 1 minus logit for 0 | Predict the digit and end token over the full vocabulary |
| Fixed | Frozen difference of the two output vectors | Binary cross-entropy |
| Binary | Trainable scalar projection initialized from that same difference | Binary cross-entropy |

All three losses add half the mean supervision loss to the mean
pair-ranking loss. The latter is the softplus of the faulty score minus
the sound score. Comparing **binary with fixed** isolates learning the
output layer. Comparing **fixed with digit** also changes the supervision
and how the projection is computed.

The [binary layer](../../mtai/step_head.py) reads Qwen's last unpadded
prompt state. It receives no verdict token. Positive scores accept a
step and negative scores reject it. An exact tie earns no credit. A
complete pair requires both decisions to be right. A correct ranking
only requires a higher score for the valid step. A complete family
requires four correct decisions across both versions.

## Baseline · Complete

Before training, Qwen scored the digit 1 higher than 0 on all 64 prompts.
This comparison restricts the choice to those digits. It does not
measure which token Qwen would generate freely.

| Split | Correct verdicts | Complete pairs | Correct rankings | Both rankings right | All four verdicts right |
|---|---:|---:|---:|---:|---:|
| Training | 16/32 | 0/16 | 10/16 | 2/8 | 0/8 |
| Held out | 16/32 | 0/16 | 8/16 | 0/8 | 0/8 |

## Matched training · Complete

All three conditions finished 64 updates on one free T4. We checked
the starting LoRA weights, family order in every pass, learning rate
and update count against the study plan. All three adapters have 224
finite tensors each. The learned output layer has 1,536 weights and one
bias. Its weights changed during training and matched the saved export.

| Condition | First logged loss | Last logged loss | Mean logged loss |
|---|---:|---:|---:|
| Digit | 6.682 | 0.246 | 1.351 |
| Fixed | 1.707 | 0.865 | 0.994 |
| Binary | 1.707 | 0.739 | 0.878 |

The binary layer had lower mean training loss than its frozen
counterpart. Only those two conditions share the same objective.
Loss alone cannot establish whether the new layer makes more correct
decisions.

## Local comparison · Complete

We loaded each adapter offline on the same FP32 base. All four models
saw the same prompts, with no reference verdict in the input. Every
family contributes four decisions. In the last two columns, a family
earns credit only if the checker ranks the two proposals correctly
under **both** sets of givens or gets **all four** verdicts right,
respectively.

| Split | Model | Right verdicts | Faults caught | Sound steps rejected | Complete pairs | Sound ranked higher | Both rankings | All four |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Train | Qwen | 16/32 | 0/16 | 0/16 | 0/16 | 10/16 | 2/8 | 0/8 |
| Train | Digit | 30/32 | 14/16 | 0/16 | 14/16 | 15/16 | 7/8 | 7/8 |
| Train | Fixed | 20/32 | 6/16 | 2/16 | 5/16 | 12/16 | 4/8 | 2/8 |
| Train | Binary | 23/32 | 8/16 | 1/16 | 8/16 | 14/16 | 6/8 | 2/8 |
| Held out | Qwen | 16/32 | 0/16 | 0/16 | 0/16 | 8/16 | 0/8 | 0/8 |
| Held out | Digit | 20/32 | 7/16 | 3/16 | 5/16 | 12/16 | 4/8 | 1/8 |
| Held out | Fixed | 16/32 | 4/16 | 4/16 | 0/16 | 8/16 | 1/8 | 0/8 |
| Held out | Binary | 16/32 | 6/16 | 6/16 | 0/16 | 10/16 | 2/8 | 0/8 |

### Held-out verdicts by subject

| Subject | Original Qwen | Digit | Fixed | Binary |
|---|---:|---:|---:|---:|
| Algebra | 4/8 | 5/8 | 4/8 | 4/8 |
| Geometry | 4/8 | 6/8 | 4/8 | 4/8 |
| Number theory | 4/8 | 5/8 | 4/8 | 4/8 |
| Combinatorics | 4/8 | 4/8 | 4/8 | 4/8 |

Each subject has just two independent families. The four decisions
within a family are related, so one family can move the subject score
by half its range.

### What changed when we swapped only the output layer?

The published layer reproduced all 64 binary scores from the independent
evaluator exactly. We then held the trained binary adapter fixed and
applied both the original and learned output weights to the same prompt
vectors. This isolates the direct effect of the layer after training.
The fixed condition above trained its own adapter.

| Split | Verdicts changed | Mistakes fixed | New mistakes | Complete pairs before → after |
|---|---:|---:|---:|---:|
| Training | 6/32 | 5 | 1 | 3 → 8 of 16 |
| Held out | 12/32 | 6 | 6 | 0 → 0 of 16 |

On the held-out split the original projection accepted every proposal.
The learned layer rejected both proposals in six pairs. Each time it
caught a mistake, it also rejected the valid step for that problem.

## Decision

The binary checker caught two more held-out faults than the fixed
checker but rejected two more valid steps. It accepted both proposals
on ten problems and rejected both on six. It ranked the valid step
higher in 10 of 16 cases, yet the scores never fell on opposite sides
of zero. Relative ranking and a trustworthy verdict are different tests.

Keep digit prediction as the reference for a repeat with new families
and more than one seed. It fell from seven complete training families
to one on held-out questions. These numbers cannot establish that
switching givens alone caused progress over Mixed 024. The study also
changed the data, batching, number of updates and evaluation questions.

The checker remains separate from the default solver and reward training.
