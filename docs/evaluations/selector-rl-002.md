# Can Qwen pick the right calculation when the choices swap?

**Selector RL 002 got all four variants right on 20 of 48 stories.
Pilot 004 got 17.** Four stories improved and one regressed. The model
also became more willing to pick the second option. Every changed
answer across both tests went from A to B. That makes a change in
position preference a plausible part of the gain.

The adapter qualifies for more testing under the original decision
rule. It remains an [optional offline experiment](../architecture.md#compare-two-calculations-offline).
The default solver still uses the original weights.

## Before training

[Planner RL 001](planner-rl-001-after.md) left all 72 greedy calculator
actions unchanged. Only 10 training groups directly contrasted a
correct calculation with one that used the irrelevant quantity.

For this study, we supplied two executable expressions. Exactly one
used the right inputs. The other substituted a number from an
irrelevant fact. Each story appeared four ways. The extra fact came
first or last, and the correct expression was A or B. We held the
prompt fixed and changed only the weights between evaluations.

The primary score required **four correct answers on the same story**.
The test used 48 new stories and validation used 24 others. Both
sets were separate from the 96 training stories. We kept the test
keys local. We also prepared a second test before launch because the
model could learn to ignore the sentence containing just one number.

## What the model learned from

We started from Pilot 004 step 14 on the pinned
`Qwen/Qwen2.5-Math-1.5B-Instruct` base. Soup 0.78.0 ran one GRPO
pass with TRL 0.29.1 on a free T4. The base stayed frozen in FP16.
We updated the FP32 rank-16 LoRA for 96 steps, using a cosine schedule,
a starting learning rate of 0.00002, DAPO loss, zero KL coefficient
and seed 42.

Each of the 384 prompts produced four samples. A single correct letter
after trimming whitespace earned one point if the response reached
its end token within three tokens. Of 1,536 samples, 973 were correct,
530 chose the wrong option and 33 were invalid. Of 213 groups with
mixed rewards, **200 had both a correct and an incorrect letter**.
The other 13 had only invalid negatives. The remaining 171 groups
had no reward contrast.

We replayed the token and reward records locally, checked the inference
prompts against the frozen inputs and compared all 224 exported LoRA
tensors with the starting checkpoint. All 224 changed. The L2 norm of
the update was 1.63% of the original adapter norm. The audit did not
rerun GPU optimization.

## After training

| Test measure | Pilot 004 | Selector RL 002 |
|---|---:|---:|
| All four variants correct | 17/48 | **20/48** |
| Individual choices correct | 134/192 | **141/192** |
| Both orders correct at one fact placement | 43/96 | **53/96** |
| Same wrong expression in both orders | 5/96 | 8/96 |
| Different expressions when order changed | 48/96 | 35/96 |
| Invalid or unfinished choices | 0/192 | 0/192 |

The primary comparison had 16 stories correct for both models and
27 incomplete for both. Only five changed status. An exact two-sided
sign test on the four wins and one loss gives **p = 0.375**.
The 192 prompts are repeated variants of 48 stories. The size of
the gain remains uncertain.

Validation rose from 62/96 to 69/96 on individual choices and from
4/24 to 9/24 on complete stories. The primary and individual test
scores rose, neither unit nor placement subgroup fell, and validation
held up. These were the predeclared criteria for further testing.

| Test condition | Pilot 004 | Selector RL 002 |
|---|---:|---:|
| Extra fact first | 72/96 | 76/96 |
| Extra fact last | 62/96 | 65/96 |
| Different units | 68/96 | 74/96 |
| Same units | 66/96 | 67/96 |
| Correct expression in A | 86/96 | 79/96 |
| Correct expression in B | 48/96 | 62/96 |

All 21 changed choices moved from A to B. Fourteen changes fixed
a mistake and seven introduced one. Across the six arithmetic groups
the clearest regression was on seven-addend sums, from 14/32 to 11/32.
Neither model got all four variants right on any of those eight stories.

## Changing the question while keeping the facts

The transfer test used 24 new sets of facts, each with two targets.
Changing the target changed which expression was correct. We reversed
the choices for each target.

| Transfer measure | Pilot 004 | Selector RL 002 |
|---|---:|---:|
| Correct on both targets in both orders | 2/24 | 5/24 |
| Correct on both orders for one target | 14/48 | 26/48 |
| Individual choices correct | 60/96 | 72/96 |
| Same wrong expression in both orders | 2/48 | 2/48 |

All 12 changes here also went from A to B. Three fact sets became
fully correct and none lost that status. The paired sign test gives
p = 0.25. Just five sets passed all four checks.

## What still fails

Reversing the choices filters out some unstable guesses, but agreement
can still give a wrong answer. On a separate laptop check, both
models subtracted an unrelated quantity in both orders. Each gave 285
when the correct total was 342.

The experiment supplies the right expression as an option. It leaves
open whether Qwen can generate that expression, justify the steps or
produce a better proof. Before integration, test model-generated
candidates, including cases where both choices are wrong, and check
the complete written solution independently.

## Evidence fingerprints

| Private record | SHA-256 |
|---|---|
| Fixed protocol | `03374e960a265455ad2a6405e6c15666ad7c06711abf0c1de13ea5df8df2b041` |
| Training prompts and labels | `82c8a4caa53b84317405b408b512de3a65798f010a084ab0bb45d1fc3bd1ff67` |
| Validation set | `42634d3b88e04c9092d70dccce4ca0f01705f375a761d6c8dc6613015ca11e23` |
| Primary key | `2a7ac7443444f2fff574def034134046d9faa1147b302ec32e292dc50000a692` |
| Transfer key | `ae322dd4cb06237ad40b78b9d6bd90e6b9a63ec1ccd72ea723644648f2c17964` |
| Submitted notebook | `e5ff4b5ca18797853e040df80ef15782350e62dfc93bc8c34f5b66fa9fa7f4f0` |
| Kaggle export | `56cb7b106f6c0ca444fb6da1462948664853dd1e42e781cba2cd75ec794751e3` |
| Trained adapter | `a4ca3273f4cf6552123b8b3d23319ab543c9f9f61b4eae2303d1df921356d931` |
| Independent replay | `e2ad9ed6531c9372579cac7c4ebea9d6ab23d6d4cd3a44ece391df4f9d914ad5` |
| Transfer scoring | `1b300b1a01d16ef094e961807f7cdf51179d8c94951579415ae8161827d11e27` |
