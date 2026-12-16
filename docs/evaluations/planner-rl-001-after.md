# Planner RL 001 · After training

**Changing the prompt fixed five calculator requests. Reinforcement
learning fixed zero more.** We installed the trained planner as an
optional experiment. The default solver and Pilot 004 writer stay unchanged.

[Before training and decision rule](planner-rl-001-before.md) · [All reports](README.md) · [Run locally](../training.md#calculator-planner-experiment)

## What improved?

We tested all three conditions on the same 72 questions. They cover 24
stories, each presented with no extra fact, an extra fact first and the
same fact last. We also reviewed a written answer for one extra-fact
version of each story. Pilot 004 step 14 wrote every answer.

| Calculator planner | Correct requests | Correct final numbers | Fully supported solutions |
|---|---:|---:|---:|
| Pilot 004, original prompt | 59/72 (81.9%) | 19/24 | 17/24 |
| Pilot 004, planned prompt | **64/72 (88.9%)** | **21/24** | **19/24** |
| RL adapter, planned prompt | **64/72 (88.9%)** | **21/24** | **19/24** |

The prompt change gained five requests, two correct numbers and two
supported solutions, with no losses in any of those measures. The
trained adapter changed four planning texts. **All 72 calculator actions
were identical to the planned prompt before training**, including two
rejections. The 24 writer inputs and completions also matched token for
token. The prespecified rule required a strict improvement over both
baselines. The trained adapter missed that requirement.

## Where the planner still fails

| Question type | Original | Planned | Planned + RL |
|---|---:|---:|---:|
| No extra fact | 24/24 | 24/24 | 24/24 |
| Extra fact first | 20/24 | 22/24 | 22/24 |
| Extra fact last | 15/24 | 18/24 | 18/24 |
| All three versions correct for the same story | 14/24 | 16/24 | 16/24 |

The earlier [order effect](calculator-selection-001.md#does-sentence-order-matter)
appeared again. With the planned prompt, six stories succeeded only
when the extra fact came first. Two succeeded only when it came last.

An exploratory breakdown points to **quantities that share a unit**.
Both planned conditions scored 24/24 when the extra fact used another
unit, and 16/24 when the units matched. In the latter group, scores were
10/12 for extra-first and 6/12 for extra-last. The original prompt
scored 22/24 and 13/24 respectively across those two unit groups.
The groups use different stories, so other wording differences may
contribute.

Six of the eight remaining failures sent an irrelevant number to the
calculator. The other two put division outside the closing parenthesis
of the request and the parser rejected them. In some failures the plan
explicitly excluded a quantity that the expression still used. A check
on the explanation alone would miss this inconsistency.

## What the training signal rewarded

We continued a copy of Pilot 004's rank-16 LoRA on the pinned
[Qwen2.5-Math-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct/tree/aafeb0fc6f22cbf0eaeed126eff8be45b0360a35)
base. [Soup GRPO](../../scripts/planner_soup.py) used one free Kaggle
T4, Soup 0.78.0, TRL 0.29.1 with DAPO loss, a frozen FP16 base and
FP32 adapter parameters. The single pass used 24 optimizer steps,
four problems per step, four online attempts per problem, seed 42,
a cosine learning rate starting at 0.00001, zero KL penalty and a
96-token request limit.

| Outcome of a sampled training request | Attempts |
|---|---:|
| Correct expression and result | 135 |
| Executable but wrong | 33 |
| Missing or malformed request format | 182 |
| Rejected by the arithmetic parser | 4 |
| Reached the token cap | 30 |
| **Total** | **384** |

The 135 successful samples are training attempts under sampling. The
held-out scores above use greedy decoding. Comparing those percentages
would conflate the data and the decoding method.

GRPO compares attempts on the same problem. Of 96 groups, 23 earned
zero throughout and two earned full credit throughout. Of the **71
mixed groups**, 57 contrasted success only with unusable requests.
Just 14 included an executable wrong request, and only **10** included
an executable request using the extra number. The
[group audit](../../scripts/audit_planner_groups.py) counts that
distinction. This run provided few direct comparisons for the mistake
we wanted to fix. It cannot establish why the model kept making it.

### Verification and cost

- The saved adapter matched the training-time tensor fingerprints.
  All 224 LoRA tensors changed, covering 4,358,128 changed scalar
  values out of 4,358,144. The norm of the change was 0.452% of the
  original adapter norm. All exported values were finite.
- We replayed the 384 rewards from saved completions and reconstructed
  their prompts from the logged training slots. Evaluation prompts and
  outputs were checked directly against their saved token IDs. Two
  unsuccessful training texts normalized differently on re-encoding.
  One rewarded training sample included an ID from the model's padded
  vocabulary that disappeared on decoding. Its expression was correct.
  We retained the actual reward. None of the 360 validation, test or
  written outputs had either issue.
- The full notebook took 12 min 40 s, including 4 min 38 s for training.
  After warm-up, generating the 72 requests took 17.1 s with the original
  prompt, 28.4 s with planning and 29.6 s after RL. These are single
  batched GPU runs. They do not predict laptop latency.

## Written solutions

Two independent assistant reviewers graded 30 unique masked
question-and-answer pairs. Identical pairs shared a grade across the
72 recorded responses. The reviewers agreed on the stated final answer,
setup, arithmetic and reasoning for every pair. A supported answer
requires all four to be correct. An additional check of explicit
numerical equations found 105 valid equalities and one invalid equality.
The reviewers also inspected the remaining prose and symbolic steps.

With the trained planner, 22 of the 24 writer inputs had the right
calculation. Three of those 22 still lacked a fully supported solution.
One recomputed a correct tool result incorrectly, one explained
borrowing incorrectly and one attributed distances to the wrong place.
Across all 24, two answers were wrong, two had the right number with
flawed reasoning and one reached the 768-token limit without a final
answer. All stayed in the denominator.

The writer sample paired all 12 same-unit cases with extra-first wording
and all 12 different-unit cases with extra-last wording. It supports
paired comparisons across methods. It cannot separate the effects of
unit and order on writing, and it misses the hardest combination.
The request comparison above tests both orders on every story.

## Next experiment

Use new stories. Balance unit type and order together in training and
written evaluation. Generate several **executable** candidates per
problem and measure how often they disagree about the relevant inputs.
Check the selected quantities against the actual expression, and flag
a disagreement between the writer's arithmetic and the calculator.
Keep this test set out of training. These small arithmetic results
give no estimate of olympiad proof accuracy.

## Follow-up

[Selector RL 002](selector-rl-002.md) supplies two executable expressions
and reverses their order. It isolates the choice of inputs from the
ability to generate the right calculation in the first place.

## Private evidence

| Record | SHA-256 |
|---|---|
| Kaggle export | `74cbf34b73927100cfac59d7744e6216388325cf079dada3b7f8708e978af07a` |
| Trained adapter | `c64a30e0416a60451ebf2ec3e0751afae8fe525137349989d22274296e9d0447` |
| Independent replay | `3b4f84d14a328c87f3c5b01f21e405b01197837c43451e88c7c40d38b82f0ee0` |
| Masked packet | `cece793170b645c4298dc98dbf0c6adf52ba0ea90567762996a37d2480836a15` |
| Review decisions | `ddde348a99492aa53d793969d8887dc78ccde5e26039e7bb41e6da8a21305136` |
| Equation checks | `5cf1b2830d3b67519eaa573d84326598b0c935f65e46a5b7f03437d5be5c35b0` |
| Written results | `a256abaddac2649109903bceb160a454042e77421f50149290cc28b3338724aa` |
| Adoption decision | `b474a0fb7ade2c31a990e5d02bb84919402d8918fc0d9a56916f4d08e11ce257` |
