# Can Qwen ignore an irrelevant number?

On 12 fresh word problems, Pilot 004 chose the right calculator
expression **12 times**. After we added a sentence with an unrelated
quantity to each problem, it chose correctly **7 times**. All five
incorrect requests used the extra number. The calculator evaluated each
request exactly.

The distinction matters for the written solutions. On the versions with
an extra fact, **10 of 12 unaided solutions** gave the right answer with
consistent steps. **7 of 12 calculator-assisted solutions** met the same
standard. Each assisted solution used Qwen's own request.

## Paired results

| Measure | Plain | With extra fact | Gained | Lost |
|---|---:|---:|---:|---:|
| Correct calculator expression | 12/12 | 7/12 | 0 | 5 |
| Correct final answer, unaided | 12/12 | 10/12 | 0 | 2 |
| Correct final answer, assisted | 12/12 | 9/12 | 0 | 3 |
| Fully supported solution, unaided | 11/12 | 10/12 | 0 | 1 |
| Fully supported solution, assisted | 11/12 | 7/12 | 0 | 4 |

Gains and losses compare the same problem before and after adding the
extra sentence. Both methods gave a correct number on every plain
question. On one of these questions both explanations changed the
category of a quantity while keeping its number, which made the stated
justification invalid.

With the extra fact, calculator assistance cost one correct answer and
three fully supported solutions compared with solving unaided. It
produced no gains on either measure in these pairs. All 48 responses
ended naturally within the 768-token limit. The longest used 383 tokens.

## What failed

Of the five requests that used the irrelevant quantity, two kept the
intended operation and three introduced a different operation. All five
gave a wrong value for the question. The written solutions then took
two paths.

- Three gave a wrong final number. One solution subtracted a quantity
  from a subtotal that had already excluded it.
- Two reached the right answer but retained contradictory instructions
  in their plans. Each proposed subtracting an unrelated quantity, then
  correctly left it out of the calculation. Both received numerical
  credit only.

Across all 24 questions, every correct request led to a correct assisted
answer. Of those 19 responses, 18 also had consistent reasoning. Of the
five incorrect requests, none led to a fully supported assisted solution.

The reviewers found no numerical errors in the arithmetic itself.
A separate exact check verified all **175 numerical equalities** written
in 46 responses. It excluded one symbolic definition. Two other
responses explained their calculations in prose. Reviewers checked
the prose, place values and intermediate steps as well. Correct
arithmetic can still answer the wrong question.

## Does sentence order matter?

All five selection errors occurred on stories where the extra fact came
last, just before the question. In the original test those were
different stories from the ones where the extra fact came first.

We therefore ran a separate **exploratory check of calculator requests**.
We swapped the two statements in each of the 12 stories with an extra
fact. We kept every word, number and question fixed. We also repeated
the 12 plain prompts in their original batch positions. All 12 produced
identical request tokens.

| Position of the extra fact | Correct request | Included the irrelevant number |
|---|---:|---:|
| Before the relevant information | 11/12 | 1/12 |
| After the relevant information | 6/12 | 6/12 |

Six stories produced correct requests in both orders. Five were correct
only when the extra fact came first. One failed in both orders. No
story improved when the extra fact moved to the end.

This comparison combines each original request with its reversed
counterpart. We did not generate written solutions for the reversed
prompts. We chose the follow-up after seeing the initial pattern,
and some sentences may read more naturally in one order. A fresh
sample is needed to check whether the pattern holds.

## How we ran it

We used the unchanged Pilot 004 step 14 adapter on
`Qwen/Qwen2.5-Math-1.5B-Instruct` at revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. The
[paired evaluation script](../../scripts/evaluate_calculator_pairs.py)
uses the original [calculator prompts](../architecture.md#give-qwen-a-calculator).
Each question receives one calculator request of up to 96 tokens,
one direct answer and one answer with the calculated result. We used
greedy CPU FP32 decoding with five threads and eight independent prompts
per batch. The solver had no access to the answer key or the paired
version of a question.

There were two pairs for each of six tasks. We tested addition of three,
five or seven quantities, subtraction, multiplication and exact division.
Each pair kept the relevant quantities and question unchanged. Within
each task, the added fact came before the relevant information once
and after it once. No story or full set of operands was reused from the
[earlier calculator study](calculator-budget-001.md).

Two independent assistant reviewers graded 48 shuffled responses without
the condition labels, calculator logs or answer key. They could see the
question and its wording. They agreed on all final numbers and all
three checks per response. A fully supported solution required a correct
answer, the right quantities and operation, valid arithmetic and a
consistent explanation. A correct equation using the appropriate inputs
could suffice. Every extracted answer also matched the boxed number.

These 12 pairs measure simple word problems. The added sentence changes
wording and length as well as introducing a number. This study cannot
establish performance on Olympiad proofs or an overall benefit or harm
from calculators. It stays separate from the [proof and solution chart](progress.md).

## Next test

On new problems, compare the existing request prompt with one that asks
Qwen to identify the target quantity and justify which inputs belong
before requesting a calculation. Test both sentence orders. Track
correct requests, fully supported solutions and added inference time.
Keep the current solver and model weights unchanged during the comparison.

## Private evidence

| Record | SHA-256 |
|---|---|
| Primary protocol | `ba19680bc59ec09b2cd6aa4177325e25c3b329feeb3e366adccabb9c64d5d197` |
| Reference set | `f4dc81e6b66b0448775b7cca7997c2be2d7ff81da678a7200f5de4f536fb9bb7` |
| Independent audit | `eea15d868dd70846600792bacea0a7ef228675b6c176ac77a683882de93a5468` |
| Masked review packet | `6a5ab43f380095b35786b99416ff185433ae3d8098719da4e8f525fc5ee853c2` |
| Reviewer decisions | `ed1266b7788fef9c6a91cd0cdc0ef40c7599037b9692f1b4e29b1b75d208016c` |
| Numerical equality checks | `f214092ce2396ebf97ab43a798aeaf8356615070e212e19ef17d114b26f68c71` |
| Paired results | `cd6ede24b8a8050ef5f414e8520920c0dacd8ce31db62e2a99b506df5571a116` |
| Order protocol | `98fc6662db70be576f636aadca963bd35e4afc3c9f93ff5fe197f1f3bfbc96d5` |
| Order results | `6947ef4a8af9cac2f9de6b7477abf368a1afced795c612385f4f041874f9ebf0` |

[All reports](README.md) · [Project status](../STATUS.md)
