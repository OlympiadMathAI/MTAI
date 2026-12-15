# Does showing a running total improve addition?

**No, on these 24 expressions.** Asking for a total after each addition
reduced the number of correct final sums for both models. Each model got
three final sums right in that format, and **all six answers contained
an earlier error**.

| Model | Direct final | Running final | Change in percentage points | Every running total correct |
|---|---:|---:|---:|---:|
| Original Qwen | 11/192 (5.73%) | 3/192 (1.56%) | −4.17 | 0/192 |
| Pilot 004 step 14 | 9/192 (4.69%) | 3/192 (1.56%) | −3.13 | 0/192 |

For both models, running totals helped on one expression, tied on 18
and hurt on five, counting correct attempts out of eight per expression.
The checkpoints tied with each other on 22 of 24 expressions for direct
answers and all 24 for running answers. The similar pattern gives little
evidence that this difficulty arose from fine-tuning.

| Addends | Qwen direct | Qwen running final | Pilot direct | Pilot running final |
|---|---:|---:|---:|---:|
| Three | 9/64 | 3/64 | 7/64 | 3/64 |
| Five | 1/64 | 0/64 | 1/64 | 0/64 |
| Seven | 1/64 | 0/64 | 1/64 | 0/64 |

On the first attempt alone each model scored 1/24 directly and 0/24
with running totals. Across all eight attempts, seven expressions for
Qwen and six for Pilot yielded both right and wrong direct answers.
Only two expressions per model did so for running finals. All other
expressions in each condition had eight wrong answers.

## Where the calculation first went wrong

Both models missed the **first total on 180 of 192 attempts**. On the
remaining 12, they missed the second total. Neither model opened with
two correct additions in a row. All 768 responses had the required
number of entries and finished before the token limit. No closing
delimiter had to be forced by the remaining budget.

| Check across running answers | Original Qwen | Pilot 004 |
|---|---:|---:|
| Wrote the first addend where the first sum belonged | 146/192 | 144/192 |
| Entire answer matched the correct sequence shifted one place | 22/192 | 18/192 |
| Reported the correct sum of the terms so far | 16/768 | 16/768 |
| Added the next term correctly to the reported value | 42/768 | 41/768 |
| Did so after a wrong total | 30/563 | 29/563 |

We checked the shift after noticing how often answers began with 1.
For example, writing `[1,3]` for 1 + 2 + 5 would put the initial 1
first, then the first sum, leaving out the final 8. This pattern fits
only a minority of answers that began with 1. We awarded no credit for
shifting. Every expression started with 1, so the study cannot tell us
whether the models copied the first term or favored that digit for
another reason.

The prompt tested a particular way of recording work. It leaves open
whether a worked example or a different way of writing the steps would
help. The earlier study used different expressions, so changes between
studies cannot measure a gain or loss in model ability.

## What to try next

An all-steps-correct reward would give every running answer zero.
Before trying reinforcement learning, test a simpler division of work
on fresh word problems. Let the model decide whether to add and choose
the terms. Give only its selected terms to an exact calculator. Include
problems that call for a different operation and record inappropriate
uses of addition. Score the choice of terms, the unaided answer and
the assisted answer separately. A correct sum of the wrong quantities
still fails the selection check.

## The comparison

The [previous study](addition-format-001.md) required a single integer and
found that both checkpoints still struggled with longer sums. We gave
each model 24 fresh expressions in two formats, with eight attempts per
expression and format.

| Format | Requested answer | Example for 1 + 2 + 5 |
|---|---|---|
| Direct | One final sum | `[8]` |
| Running | Add the first two numbers, then add each remaining number to the last total | `[3,8]` |

We scored the **final sum** the same way in both formats. A fully correct
running answer also had to give every intermediate total correctly. The
example above was absent from the model prompts.

## How to check each step

The first wrong total locates the first failed addition. From that point,
two separate questions matter.

1. Does the reported total equal the sum of all the original terms so far?
2. Did the model add the next term correctly to the value it actually wrote?

For example, `[4,9]` for the expression above starts with a mistake. The
second addition, 4 + 5 = 9, is locally correct, though the true total is 8.
The answer `[4,8]` ends at the right total but fails both addition checks.

The [local checker](../architecture.md#check-an-integer-sum-locally)
accepts signed integers without using a model or API. Try either example
by changing the two numbers after `--totals`.

```sh
python -m mtai check-sum --terms 1 2 5 --totals 4 9
```

The check reports the true running totals, the first error, whether the
final value is correct and whether each addition is locally correct.
An incorrect calculation returns exit code 1. The command runs separately
from generation and never supplies a correction to the model.

## Study design

- We used the base `Qwen/Qwen2.5-Math-1.5B-Instruct` at revision
  `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. All base batches finished
  before the Pilot 004 step-14 LoRA adapter was attached. The weights
  stayed fixed. Inference used FP32 on the CPU at temperature 0.8.
- We constructed the expressions from sorted proper divisors of fresh
  composite numbers. The models only saw the numbers to add. All 24
  expressions were distinct. Each group of three, five or seven addends
  included four sums between 100 and 199 and four between 200 and 299.
  Each of these six groups used two odd and two even source numbers.
- We excluded earlier divisor-sequence terms and checked question and
  prompt fingerprints against prior material. Only fingerprints were used
  for the 12 reserved proofs. Similar arithmetic may occur in pretraining.
- Attempts used paired seeds starting at 74201, increasing by one for
  each draw and continuing in expression order. Each condition used the
  same expressions, order and seeds. No example, hint or feedback was
  supplied. Each format required the requested number of unsigned integers
  in a JSON array. The decoder supplied no digits. The 80-token budget
  included the stop token. Reference answers used six tokens directly
  and 8–21 with running totals.
- The main comparison is the change in final accuracy within each
  checkpoint. Each expression has eight draws, so 192 attempts represent
  only 24 distinct expressions. This study tests two specific prompts
  under constrained decoding. It does not measure free-form reasoning or
  Olympiad proof quality.

## Running a separate comparison

Use the local inference environment, a cached base and an adapter with
its checkpoint receipt. Supply a JSON list of distinct one-step tasks,
for example `[{"kind":"iterate","params":[10,1]}]`. Each starting number
must have at least three proper divisors.

```sh
python scripts/sample_running_totals.py --suite cases.json --adapter path/to/checkpoint-14 --output outputs/running-demo --threads 5
```

The [sampler](../../scripts/sample_running_totals.py) saves the manifest,
checkpoint states, raw batches and four summaries. Resuming checks the
manifest and reconstructs prompts, tokens and grades.

We independently replayed the saved prompts and token records, checked
all 768 answers and 1,536 additions, and reconciled the four summaries.
Questions and generated responses stay in the local archive.

| Private artifact | SHA-256 |
|---|---|
| Questions | `e73f747c5baca9a1e43dc9fa28ede79a68c7674e99db1f5ee7977d3621716394` |
| Pool and screening record | `9c324a8c6f226081baa3b910c8ae4567ec978a94ec7c58e9e18ea5b75ba5b19b` |
| Frozen protocol | `8a0bf1f81c997daf54cc40072a025aa462445026c8249aa261224f336e9ae33a` |
| Independent audit | `adfd856a43eeaacdba042d2704455599d3ff07c7d8a00fbfba7b4af36a602ed9` |

[Previous format study](addition-format-001.md) · [All reports](README.md)
