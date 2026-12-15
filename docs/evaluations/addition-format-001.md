# Does requiring one integer improve addition?

**Yes, on these expressions.** With the stricter rule, original Qwen got
21 of 192 sums right and Pilot 004 got 20. The models earned the same
number of points on 23 of the 24 expressions. The remaining expression
gave original Qwen one extra correct attempt.

The low accuracy appears in both checkpoints. One fewer success on this
sample is weak evidence for a decline caused by fine-tuning. Both formats
require an immediate numerical response, so these results tell us little
about how the models would perform with space to show their calculations.

## Results

| Model | Any length | One integer | Change in percentage points |
|---|---:|---:|---:|
| Original Qwen | 8/192 (4.17%) | 21/192 (10.94%) | +6.77 |
| Pilot 004 step 14 | 5/192 (2.60%) | 20/192 (10.42%) | +7.81 |

For each checkpoint, requiring one integer improved the score on seven
expressions, left 16 tied and lowered it on one. With that rule, both
models had a correct attempt on the same seven expressions and missed
all eight attempts on each of the other 17. Original Qwen answered 4/24
correctly on its first draw and Pilot 004 answered 3/24.

| Addends | Qwen, any length | Qwen, one integer | Pilot, any length | Pilot, one integer |
|---|---:|---:|---:|---:|
| Three | 8/64 | 20/64 | 5/64 | 19/64 |
| Five | 0/64 | 1/64 | 0/64 | 1/64 |
| Seven | 0/64 | 0/64 | 0/64 | 0/64 |

### What the stricter rule fixed

With unrestricted array length, original Qwen returned exactly one integer
89 times and Pilot 004 did so 81 times. They repeated the addends verbatim
57 and 63 times respectively. Three original Qwen responses and five
Pilot responses hit the token limit.

With one integer required, **all 384 responses had the requested form**.
None needed the last two positions reserved for the closing bracket and
stop token. Arithmetic errors persisted. Both models undershot the true
sum 118 times. Qwen overshot it 53 times and Pilot 54 times. Each model
had just one answer off by one. Among wrong totals, the median absolute
error was 56 for each model.

### Next test

Keep the weights fixed. On fresh addition expressions, compare immediate
answers against a running total after each addend. Check the final sum in
both conditions and verify each intermediate addition separately. This
can show whether a written calculation helps and where errors first occur.
Only seven expressions produced mixed rewards per checkpoint under the
stricter rule, all but one of them with three addends. We are deferring
reinforcement learning on these prompts.

## Why compare the two formats?

In the [previous one-step study](divisor-skills-001.md), Pilot 004 returned
one integer on only 78 of 192 addition attempts. Just 14 of those integers
were correct. This left two questions. Would a stricter output rule help?
Would the original model do better than the adapter under the same rule?

We tested the same 24 fresh addition expressions in four conditions.
Each expression received eight attempts per condition, for 768 responses.
The primary comparison was **Pilot 004 versus original Qwen with one
integer required**. We also compared the two formats within each model.

## What changed during generation?

Every prompt contained an addition expression and asked for the total as
one integer in a JSON array. Neither model had to find divisors. The input
tokens were identical across the four conditions.

| Rule | What the decoder permits | What earns credit |
|---|---|---|
| Any length | A flat array with zero, one or several unsigned integers | Exactly one integer equal to the sum |
| One integer | An opening bracket, one unsigned integer and a closing bracket | Exactly one integer equal to the sum |

The [one-integer rule](../../scripts/sample_addition_format.py) removes
the empty array and comma from the allowed tokens. It supplies no digits.
Both rules allow 80 tokens including the stop token. The stricter rule
reserves the last two positions for the closing bracket and stop token.
All reference answers fit in five or six tokens. We graded the original
outputs without repairing any answer.

## Controls and interpretation

- The base was `Qwen/Qwen2.5-Math-1.5B-Instruct` at revision
  `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. We finished all baseline
  batches before attaching the Pilot 004 step-14 LoRA adapter. Inference
  used FP32 on the CPU. No training or feedback occurred.
- The 24 expressions use the verified proper divisors of fresh composite
  numbers between 12 and 300. We excluded all terms of earlier divisor
  sequences and screened both question and full prompt fingerprints.
  Only hashes were used for the 12 reserved proofs. Similar problems may
  have appeared during pretraining.
- Each group of eight expressions used three, five or seven addends. The
  source numbers in each group were evenly split between odd and even.
  The totals also differed in size. Five three-term sums and two five-term
  sums had two digits, while all seven-term sums had three. Differences
  between groups cannot isolate the effect of length.
- Sampling used temperature 0.8. The same seeds were used in each
  condition, starting at 74201 and increasing by one in draw order for
  each successive expression. Each draw had a separate random stream.
  Removing a completed draw from a batch kept the other draws' original
  stream assignments.
- The 192 attempts per condition represent only **24 expressions**. A win
  on an expression means more correct attempts out of eight. Mixed rewards
  mean at least one success and at least one miss for the same expression.
  These results describe short addition prompts with a restricted output
  vocabulary. They cannot establish a general effect on proof quality.

## Running a separate comparison

Use the project's local inference environment and a cached base model.
The [runner](../../scripts/sample_addition_format.py) takes a list of
one-step tasks with distinct composite inputs, for example
`[{"kind":"iterate","params":[10,1]}]`. It constructs the addition
expression from each input and keeps the source number out of the prompt.

```sh
python scripts/sample_addition_format.py --suite cases.json --adapter path/to/checkpoint-14 --output outputs/addition-demo --threads 5
```

The output directory holds a manifest, a state record for each checkpoint,
a file per batch and a summary. Resuming requires unchanged settings and
reconstructs saved prompts, token constraints and grades.

An independent replay verified the two checkpoint states, recomputed
every sum by enumerating the proper divisors, checked the prompts, tokens,
stop conditions and grades of all 768 attempts, and reproduced all four
summaries. Individual expressions and responses remain local.

| Private artifact | SHA-256 |
|---|---|
| Questions | `c379dbc989e6f8e42bce7c2730ca36985be755f467c4356079a80df537962e4c` |
| Pool and screening record | `372136304f5f5341558c10eb9cf34f15f1cdb6478f2d6a816a96b2ec27c0ceab` |
| Frozen protocol | `c393a17ae45a1c9a6f855ca7bf52e999b75e87f0b563756ea9228c3e7d49b24d` |
| Independent audit | `e92925cb47fc322b7f9471b3d6b2bb3f0d36e193d9673574557792273157e5f8` |

[Previous one-step comparison](divisor-skills-001.md) · [All reports](README.md)
