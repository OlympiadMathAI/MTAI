# Mixed 026 · Does digit verification hold up across seeds?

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
| Seed 2027 | 64 updates verified, local scoring pending |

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

### Held-out verdicts by subject

| Model | Algebra | Geometry | Number theory | Combinatorics |
|---|---:|---:|---:|---:|
| Original Qwen | 8/16 | 8/16 | 8/16 | 8/16 |
| Mixed 025 digit | 16/16 | 14/16 | 13/16 | 11/16 |
| Seed 42 | 16/16 | 13/16 | 13/16 | 12/16 |
| Seed 137 | 16/16 | 13/16 | 13/16 | 12/16 |

Each subject has four families. The four decisions within each family are related.

## Training fit

| Model | Right verdicts | Faults caught | Sound steps rejected | Complete pairs | Sound ranked higher | Both rankings | Complete families |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original Qwen | 16/32 | 0/16 | 0/16 | 0/16 | 9/16 | 1/8 | 0/8 |
| Mixed 025 digit | 27/32 | 12/16 | 1/16 | 11/16 | 15/16 | 7/8 | 5/8 |
| Seed 42 | 32/32 | 16/16 | 0/16 | 16/16 | 16/16 | 8/8 | 8/8 |
| Seed 137 | 32/32 | 16/16 | 0/16 | 16/16 | 16/16 | 8/8 | 8/8 |

The default solver and reward pipeline remain unchanged.
