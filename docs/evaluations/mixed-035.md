# Mixed 035 · Can Qwen pick the decisive word when it cannot quote digits?

**Excluding digits helped Qwen quote the changed word twice, with no additional correct answers.** Both planners recovered the same one of 18 rejected steps and finished at 7/24. Writing an expression without a plan left the total at 6/24.

## What changed

In [Mixed 034](mixed-034.md), every selected phrase contained a digit. None included the word that changed the problem. We tested one change on fresh questions. The [new planner](../../mtai/words_retry.py) can select only phrases without digits. All numbers stay visible in the problem. The restriction applies to the quote alone. Number words remain valid.

Qwen proposed an intermediate integer for each of 24 questions. The checker kept 6 correct values. Each of the 18 rejected steps received three independent retries with the rejected value hidden.

1. **No plan.** Qwen wrote an expression for the exact calculator.
2. **Original planner.** Qwen first quoted up to six consecutive words and selected a final operation. It could revise the plan while writing the expression.
3. **Digit-free planner.** Qwen received the same planning instructions, examples and problem as the original planner. Only the allowed quotes changed. Neither planner was told which word differed between versions.

The same finite checker decided whether to release each result. It verifies the requested integer given the supplied constraints. It cannot certify the reasoning or a complete proof.

## Verified results

| Outcome | No plan | Original planner | Digit-free planner |
|---|---:|---:|---:|
| Recovered after rejection | 0/18 | 1/18 | 1/18 |
| No usable integer | 2/18 | 2/18 | 2/18 |
| Verified including first successes | 6/24 | 7/24 | 7/24 |
| Both conditions at fixed numbers | 2/12 | 2/12 | 2/12 |
| Both number sets at fixed condition | 3/12 | 3/12 | 3/12 |
| All four versions in a family | 1/6 | 1/6 | 1/6 |

Each family contains two sets of numbers crossed with two versions that differ by a single word. A pair passes only if both values verify. Pair and family counts retain correct first attempts.

### Where the methods disagreed

| Two methods compared | Both fixed | First only | Second only | Neither |
|---|---:|---:|---:|---:|
| Original vs digit-free | 1 | 0 | 0 | 17 |
| No plan vs digit-free | 0 | 0 | 1 | 17 |
| No plan vs original | 0 | 0 | 1 | 17 |

## What Qwen quoted

| Diagnostic | Original planner | Digit-free planner |
|---|---:|---:|
| Quote contained a digit | 18/18 | 0/18 |
| Quote contained the changed word | 0/18 | 2/18 |
| Quoted the changed word and recovered the step | 0/18 | 1/18 |
| Chosen operation matched the reference | 5/18 | 6/18 |
| Expression ended with the chosen operation | 13/18 | 12/18 |

We checked for the changed word as a whole word, ignoring case. We compared the chosen operation to the outermost operation of a reference formula and to the one in the generated expression. Equivalent calculations can end differently. None of these diagnostics decided acceptance.

Both versions needed a retry in 8 condition pairs. Across those pairs the original planner repeated the same quote and operation 7 times and the digit-free planner did so 6 times. The two versions produced identical expressions in 5 pairs without planning, 6 with the original planner and 5 with the digit-free planner.

The two planners produced identical calculations on 13 of 18 retries. The five changed calculations were all unsuccessful with either planner. Both times the digit-free planner selected the changed word, it chose the same direction in the same problem family. One calculation used the nearest valid value. The other skipped it.

An exploratory check reused the [literal substitution method](mixed-033.md) on the one successful formula shared by both planners. It gave the wrong value on the second set of numbers because a derived number stayed fixed. That limits the diagnostic. The original calculation was valid, and Qwen independently missed the second version.

## By subject

These totals include the correct first attempts.

| Subject | First attempt | No plan | Original planner | Digit-free planner |
|---|---:|---:|---:|---:|
| Algebra | 0/4 | 0/4 | 0/4 | 0/4 |
| Combinatorics | 0/4 | 0/4 | 0/4 | 0/4 |
| Geometry | 4/4 | 4/4 | 4/4 | 4/4 |
| Number theory | 2/12 | 2/12 | 3/12 | 3/12 |

## Protocol and limits

We ran the cached Qwen2.5-Math-1.5B-Instruct base locally in FP32 on CPU with greedy decoding, without an adapter. The initial proposal allowed 11 output tokens. Each expression allowed 32. Both planners added a call of up to 24 tokens, including up to 12 tokens for the quoted phrase. Across all retries the three methods generated 110, 326 and 278 tokens respectively, including stop tokens.

Before inference we checked that every changed word remained selectable with all four operations and that the new grammar removed exactly the quotes containing digits. We reconstructed 108 distinct prompt token sequences and checked all 114 generated outputs, including both plans for each retry. We independently verified the keys across 10,198 finite assignments.

We screened the final questions against 420 earlier questions from Mixed 024–034, other families and three demonstrations. We found no exact or digit-masked duplicates. The maximum earlier word-set similarity was 0.387. We also checked 1,288 prior prompt and template hashes, including 22 calculation prompts from Mixed 034, and 13,546 archived question hashes. These checks cannot exclude paraphrases or pretraining overlap.

This small development panel has six families, three of them in number theory. Related variants are not independent. Scores apply to these intermediate integers and cannot measure progress over earlier panels with different questions. No weights, held-out tests or solver defaults changed.

## Decision

Keep both planners optional. On fresh development pairs, compare self-selected text with a human-selected phrase from the question. Supply no operation, formula or answer. Report assisted results separately. This tests whether pointing out the condition is enough to help Qwen form the right calculation.

To use the [public example](../../examples/finite-relation.json) with a locally cached base model, run this from the repository root. The other options in this comparison are `--retry expression` and `--retry condition`.

```sh
python scripts/check_integer_step.py --case examples/finite-relation.json --claim "t = 7" --retry words
```
