# Can Qwen choose what to calculate?

## What the model sent to the calculator

Pilot 004 selected the intended operation and quantities on **19 of 24**
word problems. All 24 requests were valid arithmetic. In all five misses
Qwen included a number that the problem did not ask it to use.

These scores measure the request only. The paired review of Qwen's
written answers is pending.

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

This small, purpose-written study tests one-step word problems with
explicit integer quantities. The questions differ from earlier studies.
The scores cannot establish a change in Olympiad proof ability.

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

[All reports](README.md) · [Project status](../STATUS.md)
