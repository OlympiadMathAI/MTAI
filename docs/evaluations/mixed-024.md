# Mixed 024 · Does changing one token teach a checker to spot an error?

**The checker missed the distinction even on the training examples.**
It gave the same verdict to 35 of 36 pairs and reversed the two verdicts
on the remaining pair. We kept the solver unchanged and did not use the
checker as a reward for proof generation.

## Training

In [Mixed 023](mixed-023.md), the sound proposal was longer in 23 of 36
training pairs. A checker could often pick the longer step without doing
any math. In Mixed 024 we kept every sound step and changed exactly
one Qwen token to create each faulty alternative. Both proposals now
have the same length. The givens, previous steps and verdict format
stay the same.

The 36 training problems include nine each from algebra, geometry,
combinatorics and number theory. The two versions yield 72 examples.
We trained a fresh rank-16 LoRA adapter on Qwen2.5-Math-1.5B-Instruct
with Soup for four passes and 36 optimizer updates. The starting
weights, question order and loss match Mixed 023. We train the checker
to score the sound step higher and give each proposal its own verdict.

## How to read the results

A **complete pair** requires accepting the sound step and rejecting the
fault. A checker that always says yes gets half the verdicts right and
zero complete pairs. A ranking instead compares the two scores, even
if both steps receive the same verdict. The score is the difference
between the logits for 1 and 0. A tie earns no credit.

Internal validation contains 12 questions excluded from both checker
runs. They appeared in an earlier training pool. The local comparison
uses another 12 questions. The panels are small and reused. They measure
single steps and cannot establish progress on complete proofs.

## Mixed 024 training and internal evaluation · Complete

| Panel | Model | Right verdicts | Sound steps rejected | Faults caught | Both right | Sound ranked higher |
|---|---|---:|---:|---:|---:|---:|
| New training pairs | Original Qwen | 36/72 | 0/36 | 0/36 | 0/36 | 23/36 |
| New training pairs | Mixed 024 | 35/72 | 9/36 | 8/36 | 0/36 | 19/36 |
| Internal | Original Qwen | 12/24 | 0/12 | 0/12 | 0/12 | 6/12 |
| Internal | Mixed 023 | 12/24 | 8/12 | 8/12 | 0/12 | 6/12 |
| Internal | Mixed 024 | 11/24 | 5/12 | 4/12 | 1/12 | 5/12 |

The two runs have different training faults, so the comparison uses the
unchanged internal prompts. Mixed 024 rejected three fewer correct steps
but missed four more faults. It emitted a verdict digit first on all 24
internal prompts. Even the best possible single cutoff on these scores
could separate only 2 of 12 internal pairs. That ceiling uses the labels
for diagnosis. We kept the decision threshold at zero.

## Mixed 024 local comparison · Complete

| Model | Right verdicts | Sound steps rejected | Faults caught | Both right | Sound ranked higher |
|---|---:|---:|---:|---:|---:|
| Original Qwen | 12/24 | 0/12 | 0/12 | 0/12 | 7/12 |
| Mixed 023 | 13/24 | 6/12 | 7/12 | 1/12 | 6/12 |
| Mixed 024 | 12/24 | 5/12 | 5/12 | 0/12 | 7/12 |

Mixed 024 accepted both versions on seven problems and rejected both
on five. It got one more ranking right than Mixed 023 without making
the two correct decisions on any problem. Restricting the comparison
to the eight questions without historical similarity flags left both
checkers at 8/16 decisions and 0/8 complete pairs. This subset excludes
all local number theory problems. Neither checker got a complete pair
on the six local problems with at most ten token edits.

## Mixed 024 changed givens · Complete

A second local check changes one fact in each of eight problems so
that the correct choice between the same two steps reverses. There are
16 problem variants and 32 decisions. The two variants in each family
are related.

| Changed givens | Right verdicts | Both right | Sound ranked higher | Ranked both variants correctly |
|---|---:|---:|---:|---:|
| Original Qwen | 16/32 | 0/16 | 9/16 | 2/8 |
| Mixed 023 | 14/32 | 1/16 | 6/16 | 0/8 |
| Mixed 024 | 16/32 | 0/16 | 8/16 | 1/8 |

Both checkers preferred the same proposal on both variants in six
families. Mixed 024 ranked the steps correctly under both sets of
givens in one family, yet it accepted all four proposals there.
It gave the two steps the same verdict in every one of the 16 variants.
No model got all four decisions right in any family.

The verdict scores compare only the two digits. Original Qwen preferred
the positive digit in every case, even though its highest-scoring token
was never a verdict digit. Mixed 023 produced a digit first on 28/32
prompts and Mixed 024 on 32/32.

We fixed these additional prompts before local scoring and checked for
matching questions against the 60 problems in the current study. We
found no exact or number-masked question match. We did not assess the
full historical or pretraining corpus. These eight families are a
diagnostic, too small to estimate general performance.

## Decision

Keep this checker out of solver training. First establish that the
model can learn a small set of new training problems where one given
changes which proposal is correct. Compare direct binary classification
with verdict-token training on those same problems. Keep evaluation
questions separate and require gains on fresh families before scaling up.
