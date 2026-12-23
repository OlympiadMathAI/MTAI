# Mixed 034 · Does a plan help Qwen choose a formula?

**Planning recovered one extra step overall.** It fixed three mistakes the expression alone missed and lost two the expression alone fixed. The net gain came from combinatorics. Both methods solved all four versions in just one of six families.

## One rejected step, two retries

Qwen got 2 of 24 intermediate integers right on its first try. We kept these and retried the same 22 mistakes two ways. Both retries started fresh, with no access to the rejected value, the reference key or each other.

1. **Expression alone** used the [Mixed 033 method](mixed-033.md). Qwen wrote a calculation for an exact calculator.
2. **Condition first** gave Qwen an extra turn to quote up to six consecutive words from the problem and select a final operation. Qwen then saw the problem and this plan as a suggestion when writing the calculation. It could change its mind.

Both used the same calculator and finite checker. The checker released only verified integers. Unfinished calculations and fractions that do not give an integer count as unresolved.

| Outcome | Expression alone | Condition first |
|---|---:|---:|
| Recovered after rejection | 7/22 | 8/22 |
| Repeated the first wrong number | 0/22 | 0/22 |
| No usable integer | 0/22 | 0/22 |
| Verified including first successes | 9/24 | 10/24 |

Both methods fixed 5 mistakes. Only the expression retry fixed 2, only the planned retry fixed 3, and neither fixed 12.

## What did Qwen pick?

| What we checked | Times observed | Of those, verified |
|---|---:|---:|
| Quote contained the changed word | 0/22 | 0 |
| Chosen operation matched the reference | 7/22 | 3 |
| Expression ended with the chosen operation | 9/22 | 4 |

We checked for the changed word as a whole word, ignoring case. We compared the selected operation with the outermost operation of a reference expression and with that of the generated calculation. Equivalent expressions can end differently. These diagnostics never determined acceptance.

Every quoted phrase contained a digit. None included the word that distinguished the two conditions. In the ten pairs where both versions needed a retry, Qwen gave the same plan nine times. The resulting expressions were identical across conditions in five pairs with planning and seven without. These comparisons of the saved responses help explain why a small gain in verified values gives little evidence of better condition selection.

One recurring mistake survived both methods. Qwen found a valid intermediate quantity but stopped one operation short of the requested value. In another family it used the same calculation for two distinct requests, so a correct result on one version masked a failure on the other.

## Changing one thing at a time

Each of six families combines two sets of numbers with two versions of a problem that differ by one word. A pair passes only if both values verify. The last row requires all four. All columns retain initially correct steps.

| What had to pass | First attempt | Expression alone | Condition first |
|---|---:|---:|---:|
| Both conditions at fixed numbers | 0/12 | 2/12 | 2/12 |
| Both number sets at fixed condition | 1/12 | 4/12 | 4/12 |
| All four versions in a family | 0/6 | 1/6 | 1/6 |

## Subject results

| Subject | First pass | Retried | Expression recoveries | Planned recoveries | Final expression | Final planned |
|---|---:|---:|---:|---:|---:|---:|
| Algebra | 0/4 | 4 | 0 | 0 | 0/4 | 0/4 |
| Combinatorics | 0/4 | 4 | 1 | 2 | 1/4 | 2/4 |
| Geometry | 0/4 | 4 | 2 | 2 | 2/4 | 2/4 |
| Number theory | 2/12 | 10 | 4 | 4 | 6/12 | 6/12 |

## Protocol and limits

The cached Qwen2.5-Math-1.5B-Instruct base ran on CPU in FP32 without an adapter, using greedy decoding. Both expression calls allowed 32 output tokens. Planning added another call of up to 24 tokens per retry, with a source phrase of at most 12 tokens. Across 22 retries Qwen generated 116 tokens for expressions alone, compared with 206 for plans plus 107 for the subsequent expressions, including stop tokens. The two methods have different compute costs.

We reconstructed 94 prompt token sequences, checked 90 saved outputs and independently verified the keys across 6,408 finite assignments. We screened the final questions for exact and digit-masked matches against 396 earlier questions from Mixed 024–033, other new families and three demonstrations. The highest prior word-set similarity was 0.375. We also checked 1,194 historical prompt and template hashes and 13,546 archived question hashes. These checks cannot rule out paraphrases or pretraining overlap.

This development panel puts half the questions in number theory. Each other subject has only one family. Related variants share structure. Scores from different panels are not directly comparable. The checker relies on supplied mathematical constraints and verifies intermediate integers only. A correct integer cannot establish that a proof is sound. No weights or solver defaults changed.

## Decision

Keep the planner optional. Test a version that can quote only phrases without digits. Leave the full problem visible and never tell Qwen which word changed. Compare both planners with the expression alone on fresh pairs. Track both gains and losses, including whether more pairs pass together.

To try the [planner](../../mtai/condition_retry.py) on the [public example](../../examples/finite-relation.json) with a cached base model, run the following from the repository root. Substitute `--retry expression` to compare the two methods.

```sh
python scripts/check_integer_step.py --case examples/finite-relation.json --claim "t = 7" --retry condition
```
