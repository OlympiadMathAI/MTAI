# What changed when Qwen had room to finish?

Pilot 004 answered **22 of 24 word problems correctly (91.7%)** both
unaided and with a calculator. In the [original run](calculator-001.md),
the same model scored 10/24 and 11/24. We raised the answer limit from
192 to 768 tokens and kept the questions, prompts and calculator requests
fixed. No weights changed.

**23 of the 26 previously missing answers became correct.** The other
three became explicit wrong answers. All 21 originally correct answers
stayed correct. The one originally wrong answer stayed wrong.

| Condition | Correct at 192 | Correct at 768 | Missing at 192 | Of those, correct at 768 |
|---|---:|---:|---:|---:|
| Unaided | 10/24 (41.7%) | 22/24 (91.7%) | 14 | 12/14 |
| With calculator | 11/24 (45.8%) | 22/24 (91.7%) | 12 | 11/12 |

All 48 responses reproduced the original token sequence exactly through
the earlier stopping point. We can therefore compare the same answer
before and after the cutoff. The old limit interrupted 37 responses,
11 of which had already stated a correct value. All 48 finished naturally
in the longer run. The longest used 405 tokens, including the stop token.

## Where the calculator mattered

On 21 questions both methods were correct. The other three questions
explain why equal scores can hide different errors.

| Outcome at 768 tokens | Questions | What happened |
|---|---:|---|
| Correct only with the calculator | 1 | The unaided solution made an arithmetic error in the last step of a seven-term sum. |
| Correct only unaided | 1 | The calculator request subtracted an unrelated quantity from a correct subtotal. The written solution repeated that error. |
| Incorrect both ways | 1 | Both solutions counted an extra quantity outside the group the question asked about. |

Qwen selected the intended calculation on 19 questions. All 19 assisted
responses gave the right answer at 768 tokens, including **all nine**
that previously stopped without a clear result. On five questions the
request included an irrelevant number. Qwen recovered the correct answer
on three and repeated the wrong result on two. The calculator evaluated
the requested arithmetic exactly in every case.

| Task | Questions | Unaided at 192 | Unaided at 768 | Assisted at 192 | Assisted at 768 |
|---|---:|---:|---:|---:|---:|
| Add three quantities | 4 | 3 | 3 | 3 | 3 |
| Add five quantities | 4 | 4 | 4 | 2 | 3 |
| Add seven quantities | 4 | 0 | 3 | 0 | 4 |
| Subtract | 4 | 2 | 4 | 3 | 4 |
| Multiply | 4 | 0 | 4 | 1 | 4 |
| Divide | 4 | 1 | 4 | 2 | 4 |

## How we checked

We used Pilot 004 step 14 on `Qwen/Qwen2.5-Math-1.5B-Instruct` at
revision `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. The
[evaluation script](../../scripts/evaluate_calculator_budget.py) checks
the earlier study's files, model receipt, code and package versions. It
generates from the original prompts, without feeding back any earlier
answer. We used greedy CPU FP32 decoding in six batches of eight, with
five threads. The original assisted prompts already included the result
of the separate calculator request. We made no new requests.

An independent replay checked all six batches, including the first
192 tokens or the earlier end token. We reused the original grades for
all 48 matching short answers. Two assistant reviewers read the shuffled
long responses with the condition labels, calculator records and answer
key hidden. They agreed on all 48 final numbers. Each reading also
matched the single boxed integer in the response.

The score covers only the final numerical value. On one subtraction
question both explanations mishandled borrowing but still gave the
correct final number. These results cannot establish proof quality or
performance on fresh questions. They stay separate from the
[complete-solution chart](progress.md).

## Follow-up with fresh questions

The [quantity selection study](calculator-selection-001.md) held the
answer limit at 768 tokens and introduced an irrelevant number in each
of 12 new stories. Correct calculator requests fell from 12 to 7. The
study checked intermediate steps as well as final answers. The original
24 questions remain excluded from training.

## Private evidence

| Record | SHA-256 |
|---|---|
| Protocol | `bc75d12c317b23158c72418773c4096f13e70638a91f7b9c4bbfd0871d11f06e` |
| Run manifest | `fe80fc51e7ccb110983727afbc2f5953907a9edc36a6d78f9200f66f7d6dc47e` |
| Batch summary | `2ff3bb2685782784b717c8f6925ea93a08260a647e692953b24f058855bf4441` |
| Independent audit | `5123d0bd433bf9622c5746d8a8267a726e9a8c74cc809d74eae376778d909657` |
| Masked review packet | `0f032d28133f6ab81feddedc7350b89421ee79fda50d65cc90c76629d494237f` |
| Reviewer decisions | `5fd15587dccbfce3083f24dd513e69d7061c0363cebce6a808e6ff103a3dee9d` |
| Paired results | `8de6d39f106eaf9c4a43c40974bc5fbadd2da37128645207b65a70411f7b6369` |

[All reports](README.md) · [Project status](../STATUS.md)
