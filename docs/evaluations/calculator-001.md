# Did a calculator improve Qwen's final answers?

Pilot 004 gave **10/24 correct answers unaided and 11/24 with a calculator**
on the same word problems. Four answers improved, three regressed and 17
kept the same score. The net gain of one answer is too small to establish
a reliable improvement.

**In 26 of the 27 misses, the response hit the token limit without a
clear final value.** Qwen requested the right calculation on 19 problems. On nine
of those, the calculator supplied the correct value and Qwen still
reached the 192-token limit without stating a clear final answer.

## What reached the reader

| Outcome | Unaided | With calculator |
|---|---:|---:|
| Correct final answer | 10/24 (41.7%) | 11/24 (45.8%) |
| Incorrect final answer stated | 0/24 | 1/24 |
| No clear final answer by the cutoff | 14/24 | 12/24 |

Seven answers were correct both ways. On nine problems neither response
gave a clear final value. On one more, Qwen went from no answer to a
wrong one. On all four gains the unaided response had stopped before
giving a final answer. On all three losses the assisted response did so.

The limit interrupted 20 unaided and 17 assisted responses. Six of
those unaided responses and five assisted ones had already given a
correct final value. The graders credited those values even when the
closing sentence was incomplete. We cannot tell how the unfinished
solutions would have ended with more space.

| Task | Correct unaided | Correct with calculator |
|---|---:|---:|
| Add three quantities | 3/4 | 3/4 |
| Add five quantities | 4/4 | 2/4 |
| Add seven quantities | 0/4 | 0/4 |
| Subtract | 2/4 | 3/4 |
| Multiply | 0/4 | 1/4 |
| Divide | 1/4 | 2/4 |

On the seven-quantity sums Qwen selected three correct expressions.
All eight written responses across both conditions stopped before
stating their totals. This distinction matters when deciding whether to
work on arithmetic, quantity selection or answer length.

## What the model sent to the calculator

Pilot 004 selected the intended operation and quantities on **19 of 24**
word problems. All 24 requests were valid arithmetic. In all five misses
Qwen included a number that the problem did not ask it to use.

| Task | Correct expression | Without an irrelevant number | With an irrelevant number |
|---|---:|---:|---:|
| Add three quantities | 3/4 | 2/2 | 1/2 |
| Add five quantities | 2/4 | 2/2 | 0/2 |
| Add seven quantities | 3/4 | 2/2 | 1/2 |
| Subtract | 4/4 | 2/2 | 2/2 |
| Multiply | 3/4 | 2/2 | 1/2 |
| Divide | 4/4 | 2/2 | 2/2 |
| **All** | **19/24** | **12/12** | **7/12** |

On one multiplication problem the model correctly multiplied the two
relevant quantities, then added a count of a different kind of object.
That was the only use of addition on the 12 problems that called for
another operation. Exact arithmetic alone cannot detect this error.

On 22 of 24 tasks, every operator in the expression matched the intended
operation. On the other two, Qwen combined two operations. The operands
and their order were correct on 19 of 24. Independent exact arithmetic
confirmed all 24 computed values for the expressions actually requested.

| Calculator result for the problem | Correct final | Wrong final | No clear final |
|---|---:|---:|---:|
| Right value (19) | 10 | 0 | 9 |
| Wrong value from irrelevant quantities (5) | 1 | 1 | 3 |

Of the five wrong selections, Qwen gave the right final answer once,
repeated the wrong value once and left three without a clear answer.
On questions without an extra number, accuracy rose from 4/12 to 6/12.
On questions with one, it went from 6/12 to 5/12.

### When arithmetic was unnecessary

None of the four qualitative prompts triggered a calculation. Qwen wrote
prose for all four, including two responses cut off at the token limit.
The parser rejected all four. The model produced **zero explicit skips**.
The fallback kept the ordinary prompt intact, but this gives no evidence
that the model can reliably follow the skip instruction.

## How the comparison works

The [running totals study](running-totals-001.md) found that both models
struggled to write out even the first sum. Here the model decides what
arithmetic to request. The [calculator](../architecture.md#give-qwen-a-calculator)
evaluates only its expression. Neither the intended operation nor the
answer key reaches the model.

We used the same Pilot 004 step 14 adapter throughout, with
`Qwen/Qwen2.5-Math-1.5B-Instruct` at revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. No weights changed.
Inference used greedy decoding, CPU FP32 and batches of up to eight.

- **Direct.** Qwen received the original word problem in the standard
  solution prompt.
- **Assisted.** A separate pass with five format examples gave Qwen up to
  96 tokens to request one calculation or say `SKIP`. Only an accepted
  expression and its exact result were added to the original problem.
  The prompt asked Qwen to check whether the calculation was relevant.
- **Both.** Qwen had up to 192 tokens for its final response. Each problem
  received one attempt per condition. The assisted system used more
  inference time. No answer was repaired or replaced.

We checked operations, operands and numerical results separately.
Reordering was allowed for addition and multiplication. Four additional
qualitative questions tested whether Qwen would skip the calculator.
They did not contribute to numerical accuracy.

### Grading the answers

Two independent assistant reviewers read the 48 responses in shuffled
order. They saw each problem and the response, with the condition,
calculator record and answer key hidden. They agreed on all 48 readings.
We then compared the extracted values with the references.

A final equation giving the requested quantity counted. A partial sum
or a quotient whose digits the reader had to assemble did not. Responses
without a clear final value scored zero. A correct number alone does
not establish that every reasoning step was valid. We checked all ten
batches against their saved prompts, tokens and model settings.

This small, purpose-written study tests one-step word problems with
explicit integer quantities. The questions differ from earlier studies.
The scores cannot establish a change in Olympiad proof ability.

## Next comparison

Hold the checkpoint, calculator requests and questions fixed. Generate
up to 768 tokens in both conditions, check the first 192 tokens against
the stored responses, and grade both cutoffs separately. Report any
changed prefixes separately. Track whether unfinished answers become
correct, turn out wrong or remain incomplete. Keep this follow-up
separate from a fresh test of generalization.

## Run a separate evaluation

Prepare two private JSON lists, one for arithmetic and one for controls.
Each record needs a unique string `id` and a `problem` string. Store the
references separately or in additional fields that the generator discards.
Use a local checkpoint with its `pilot-checkpoint.json` receipt.

```sh
python scripts/evaluate_calculator.py --suite questions.json --controls controls.json --adapter path/to/checkpoint-14 --output outputs/calculator-demo
```

The [evaluation script](../../scripts/evaluate_calculator.py) records
prompts, generated tokens and raw responses for separate grading.
It checks the source, checkpoint and input fingerprints when resuming.

| Private record | SHA-256 |
|---|---|
| Word problems | `71b876e440b56ae85d27f9b0442d41c826c290cb99b77fdf80eeeb8480ac24d5` |
| Qualitative controls | `0757bfde2b75d7afb51caee3852f489206b2fa83b0b8f6efebdf725e209d2b52` |
| Protocol | `ddedb6c00f86301965da7bc2c5cffd31e2144b4fd2c8e860a7d0abeece93742d` |
| Independent audit | `703db11a307f3cea0464130f90848d3b9c0852e5bc6600fbd9f32d127104168d` |
| Masked review packet | `74af1524ee7852b54a69eb176cbd33ff945cb3620028981bb76f305563221e9e` |
| Reviewer decisions | `96451fd182b68f591860b6cabc5370d9ff23c838ff287c4d04114c9c9b601ca5` |
| Paired results | `658bcc11204dc45f7e812f7ac06c8f65f177c1138a2a7b042ede0db77ca8b41d` |

[All reports](README.md) · [Project status](../STATUS.md)
