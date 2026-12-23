# Mixed 037 · Does a conceptual hint change the calculation?

**The conceptual hint recovered one additional intermediate value.** Qwen verified 10 of 24 steps with a self-selected phrase, 11 with a supplied phrase and 12 with the same supplied plan plus an explanation. The one extra recovery came from algebra.

## What we tested

In [Mixed 036](mixed-036.md), pointing out the decisive phrase changed just one calculation. This time we held the supplied phrase and Qwen’s planned operation fixed and added a short explanation when Qwen wrote the expression.

The finite checker verified 4 of 24 intermediate integers on the first try. Each of the 20 rejected steps received three fresh calculation attempts. We hid the previous number, the other calculations, the reference formula and the verification evidence.

1. **Self-selected.** Qwen chose a phrase without digits from the problem, selected an operation and wrote an expression.
2. **Supplied phrase.** We selected a short phrase from the question before inference. Qwen chose the operation and wrote an expression.
3. **Phrase plus concept.** We reused the exact plan from the second method, including its operation. Only this calculation prompt received an extra sentence describing a mathematical relationship.

Each group of four questions used the same explanation across both sets of numbers and both conditions. We reviewed each sentence for meaning and excluded numerical work, formulas and answers. Both supplied methods measure assisted performance. The comparison cannot separate the content of the explanation from the effect of a longer prompt.

## Verified results

| Measure | Self-selected | Supplied phrase | Phrase plus concept |
|---|---:|---:|---:|
| Recovered after rejection | 6/20 | 7/20 | 8/20 |
| No usable integer | 0/20 | 0/20 | 0/20 |
| Verified including first successes | 10/24 | 11/24 | 12/24 |
| Both conditions at fixed numbers | 1/12 | 2/12 | 2/12 |
| Both number sets at fixed condition | 4/12 | 5/12 | 5/12 |
| All four versions in a family | 0/6 | 1/6 | 1/6 |

Each family combines two sets of numbers and two conditions that differ by a single word. Both versions of a pair must verify for it to pass. The pair and family counts include the initially correct answers.

## What changed on the same mistakes

| First method vs second | Both fixed | First only | Second only | Neither |
|---|---:|---:|---:|---:|
| Supplied phrase vs phrase plus concept | 7 | 0 | 1 | 12 |
| Self-selected vs supplied phrase | 6 | 0 | 1 | 13 |
| Self-selected vs phrase plus concept | 6 | 0 | 2 | 12 |

Adding the explanation changed 9 of 20 expressions. The expression ended in the planned operation 5 times with the supplied phrase alone and 5 times with the explanation. Qwen could revise its plan. An equivalent formula might end differently, so only the verified integer determined the score.

Of the nine changed expressions, four gave exactly the same values as before. All four were in geometry. The explanation made the calculation more explicit, but Qwen still treated two different orientations alike. Of the five changed values, four remained wrong. In the sole additional recovery, Qwen finally used a given quantity it had omitted from an algebraic expression.

The extra correct step did not improve the number of fully verified pairs or families. Both assisted methods solved all four versions in only one of the six families.

## By subject

Totals include correct first attempts.

| Subject | First attempt | Retried | Self-selected | Supplied phrase | Phrase plus concept |
|---|---:|---:|---:|---:|---:|
| Algebra | 0/4 | 4 | 0/4 | 0/4 | 1/4 |
| Combinatorics | 0/4 | 4 | 2/4 | 2/4 | 2/4 |
| Geometry | 0/4 | 4 | 2/4 | 2/4 | 2/4 |
| Number theory | 4/12 | 8 | 6/12 | 7/12 | 7/12 |

## Protocol and limits

The cached Qwen2.5-Math-1.5B-Instruct base ran on CPU in FP32 with greedy decoding and no adapter. The first response allowed 11 tokens, each plan 24, and each calculation 32. The additional sentence and its label used 475 extra input tokens across the 20 conceptual retries. Both assisted methods shared the same 202 plan tokens. Their calculations used 118 and 145 output tokens respectively, including stops.

We reconstructed 106 distinct prompt token sequences and checked 124 generated outputs. For each rejected step we counted two plans and three calculations. We independently checked the reference keys over 2,680 finite assignments and verified that the two assisted methods shared the same plan on every retry.

Screening against 468 earlier questions from Mixed 024–036, other new families and three demonstrations found no exact or digit-masked duplicates. The maximum earlier word-set similarity was 0.324. We also checked 1,474 historical prompt and template hashes and 13,546 archived question hashes. These checks cannot exclude paraphrases or pretraining overlap.

There are only six families. Number theory accounts for three and the other subjects for one each. Related versions share structure. These are intermediate values checked under supplied constraints, so the scores cannot establish proof correctness or measure progress across different panels. We left model weights, solver defaults and held-out tests unchanged.

## Decision

Keep conceptual hints optional. On fresh paired questions, ask Qwen to identify which quantity changes and which stays fixed before calculating. Compare that step with the explanation alone and with neutral text of matching length. Keep a separate self-selected baseline.

## Try the optional retry

With the cached base model, use the [public example](../../examples/finite-relation.json) from the repository root. The [concept mode](../../mtai/concept_retry.py) requires a phrase from the question and a short English sentence. Its format checks cannot rule out hints that reveal too much, so review the meaning separately.

```sh
python scripts/check_integer_step.py --case examples/finite-relation.json --claim "t = 7" --retry concept --hint "less than" --concept "The smaller digit and the larger digit lie equally far from their average."
```

Use `--retry hint` with the same `--hint` and omit `--concept` for the phrase alone. Use `--retry words` without either supplied field for the self-selected method. Only a refuted step triggers a retry. Both assisted modes mark the result with `"assisted": true`.
