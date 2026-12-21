# Mixed 026 · Does digit verification hold up across seeds?

**The three new checkers learned every training example. None beat the
previous digit checker on held-out verdicts or complete pairs.** Seeds
42 and 137 each scored 54/64 and completed 23/32 pairs, matching the
frozen checker. They completed one more family, gaining one verdict in
combinatorics and losing one in geometry. Seed 2027 missed four extra
faults and completed 19/32 pairs.

## Where the checkers failed

All three ranked the valid step higher in 30/32 pairs. A high ranking
helps when comparing alternatives. It can still leave a bad step above
the acceptance threshold, or a good one below it.

- Seeds 42 and 137 made identical decisions. In six pairs they accepted
  both steps, in two they rejected both, and in one they accepted only
  the mistake. They ranked the steps correctly in seven of those nine
  failed pairs.
- Seed 2027 accepted both steps in ten pairs, rejected both in two and
  reversed the verdicts in one. It ranked eleven of these thirteen pairs
  correctly.
- All three missed the same ten verdicts across five families. Four
  errors were in combinatorics, three in geometry and three in number
  theory. Seven were missed faults and three were false alarms. A
  majority vote reproduced the decisions of seeds 42 and 137.

No single cutoff can fix a reversed ranking. Even among correctly
ranked pairs, some invalid steps scored higher than valid steps from
other problems. Next, test a direct choice between competing steps on
fresh, balanced examples. Evaluate standalone accept or reject decisions
separately, using a distinct development set for any threshold changes.

[Mixed 025](mixed-025.md) completed five of sixteen held-out pairs
with digit prediction. This study repeats that recipe on fresh questions.
Original Qwen and the frozen Mixed 025 digit checker answer the same new
questions as the three new adapters. Compare models within this study.
The old and new panels have different problems and different sizes.

## Study design

Eight new training families and sixteen new held-out families cover
algebra, geometry, number theory and combinatorics in equal proportions.
Each family has two versions of a problem and two proposed steps. A
one-token change in the givens reverses which step is valid. The steps
also differ by one token. All four combinations stay in one split.

Each Soup run starts from Qwen2.5-Math-1.5B-Instruct with a fresh rank-16
LoRA adapter. Seeds 42, 137 and 2027 control initialization, shuffling
and dropout. All runs use pair ranking plus half the language-model
loss on the verdict digit and end token. The budget is 32 passes over
32 training prompts, four families per update and 64 updates with a
cosine schedule starting at 0.0001. Only training prompts go to the GPU.

The 96 prompts were checked against each other and the 216 prompts
from 108 recent questions. No exact or number-masked question matched
across families or against those earlier questions. This screen does
not cover the full historical corpus or Qwen pretraining.

## Run status

| Model | Status |
|---|---|
| Original Qwen | Scored |
| Mixed 025 digit | Scored |
| Seed 42 | 64 updates, scored |
| Seed 137 | 64 updates, scored |
| Seed 2027 | 64 updates, scored |

## How to read the scores

Each prompt is scored independently in FP32 on the local CPU. A positive
difference between the logits for 1 and 0 accepts a step. A negative
difference rejects it. Ties get no credit. A complete pair requires
accepting the sound step and rejecting the mistake. A complete family
requires both pairs. A ranking only compares the two scores.

The same held-out families are reused across seeds. The sample size stays at sixteen
families across all three runs. These short step checks
cannot establish performance on full olympiad proofs.

## Held-out results

| Model | Right verdicts | Faults caught | Sound steps rejected | Complete pairs | Sound ranked higher | Both rankings | Complete families |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original Qwen | 32/64 | 0/32 | 0/32 | 0/32 | 20/32 | 4/16 | 0/16 |
| Mixed 025 digit | 54/64 | 25/32 | 3/32 | 23/32 | 30/32 | 14/16 | 10/16 |
| Seed 42 | 54/64 | 25/32 | 3/32 | 23/32 | 30/32 | 14/16 | 11/16 |
| Seed 137 | 54/64 | 25/32 | 3/32 | 23/32 | 30/32 | 14/16 | 11/16 |
| Seed 2027 | 50/64 | 21/32 | 3/32 | 19/32 | 30/32 | 14/16 | 9/16 |

### Held-out verdicts by subject

| Model | Algebra | Geometry | Number theory | Combinatorics |
|---|---:|---:|---:|---:|
| Original Qwen | 8/16 | 8/16 | 8/16 | 8/16 |
| Mixed 025 digit | 16/16 | 14/16 | 13/16 | 11/16 |
| Seed 42 | 16/16 | 13/16 | 13/16 | 12/16 |
| Seed 137 | 16/16 | 13/16 | 13/16 | 12/16 |
| Seed 2027 | 14/16 | 13/16 | 12/16 | 11/16 |

Each subject has four families. The four decisions within each family are related.

## Training fit

| Model | Right verdicts | Faults caught | Sound steps rejected | Complete pairs | Sound ranked higher | Both rankings | Complete families |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original Qwen | 16/32 | 0/16 | 0/16 | 0/16 | 9/16 | 1/8 | 0/8 |
| Mixed 025 digit | 27/32 | 12/16 | 1/16 | 11/16 | 15/16 | 7/8 | 5/8 |
| Seed 42 | 32/32 | 16/16 | 0/16 | 16/16 | 16/16 | 8/8 | 8/8 |
| Seed 137 | 32/32 | 16/16 | 0/16 | 16/16 | 16/16 | 8/8 | 8/8 |
| Seed 2027 | 32/32 | 16/16 | 0/16 | 16/16 | 16/16 | 8/8 | 8/8 |

## How the changed digits relate

In all eight training families and thirteen held-out families, increasing
the edited digit in the question also increases the edited digit in the
correct step. In the other three held-out families the digit decreases.
This describes digit order, which can differ from the order of signed values.
The checker sees one prompt at a time. This exploratory breakdown alone
cannot tell us whether it learned a shortcut.

| Model | Same direction, verdicts | Same direction, pairs | Opposite direction, verdicts | Opposite direction, pairs |
|---|---:|---:|---:|---:|
| Original Qwen | 26/52 | 0/26 | 6/12 | 0/6 |
| Mixed 025 digit | 45/52 | 20/26 | 9/12 | 3/6 |
| Seed 42 | 45/52 | 20/26 | 9/12 | 3/6 |
| Seed 137 | 45/52 | 20/26 | 9/12 | 3/6 |
| Seed 2027 | 42/52 | 17/26 | 8/12 | 2/6 |

## Agreement across the three new adapters

All three gave the same verdict on 60/64 prompts and were all correct
on 50/64. They all completed 19/32 of the same pairs and
9/16 of the same families. At least one seed completed
23/32 pairs and 11/16 families.

A two-of-three vote got 54/64 verdicts, 23/32 pairs and
11/16 families right. This is a descriptive comparison on
the same panel. It uses three adapters for each decision.

The default solver and reward pipeline remain unchanged.
