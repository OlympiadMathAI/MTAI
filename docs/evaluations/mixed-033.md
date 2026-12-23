# Mixed 033 · Does Qwen adapt its calculations?

**Qwen recovered 8 of 18 rejected steps by writing a calculation. A fresh integer guess recovered none.** Including the six initial successes, the expression method verified 14/24 steps (58.3%) and the direct method verified 6/24 (25.0%). The gain of eight steps was concentrated in a few families.

## Comparing the same mistakes

Qwen proposed one intermediate integer for each of 24 questions. The verifier kept 6 correct proposals. Only the 18 refuted proposals qualified for the two fresh retries. Neither method saw the rejected number. Both had to pass the same finite check.

| Outcome | Direct integer | Expression with calculator |
|---|---:|---:|
| Recovered after rejection | 0/18 | 8/18 |
| Repeated the first wrong number | 16/18 | 2/18 |
| No usable integer | 0/18 | 0/18 |
| Verified including first successes | 6/24 | 14/24 |

Ten of the original mistakes remained unresolved under both methods. The checker withheld every incorrect result.

## Changing one thing at a time

Each of six families has four versions. We changed one condition while keeping the numbers fixed. We then used different numbers with both conditions. All four versions have different targets. The counts below require every member of a pair or family to pass. First successes carry over into both retry columns.

| What had to pass | First attempt | Direct retry | Expression retry |
|---|---:|---:|---:|
| Both conditions at fixed numbers | 2/12 | 2/12 | 4/12 |
| Both number sets at fixed condition | 2/12 | 2/12 | 6/12 |
| All four versions in a family | 1/6 | 1/6 | 2/6 |

## Subject results

| Subject | First pass | Retried | Direct recoveries | Expression recoveries | Final direct | Final expression |
|---|---:|---:|---:|---:|---:|---:|
| Algebra | 0/4 | 4 | 0 | 4 | 0/4 | 4/4 |
| Combinatorics | 0/4 | 4 | 0 | 2 | 0/4 | 2/4 |
| Geometry | 4/4 | 0 | 0 | 0 | 4/4 | 4/4 |
| Number theory | 2/12 | 10 | 0 | 2 | 2/12 | 4/12 |

## Did a correct expression also work with the other numbers?

For each verified expression recovery, we took the formula Qwen actually wrote, replaced every matching input numeral at once and evaluated it on the other set of numbers under the same condition. This [diagnostic](../../mtai/formula_review.py) runs after generation. Qwen receives neither the reference formula nor the second answer.

**Six of the eight** recovered expressions also produced the other target. The remaining two gave a different value.

Substitution is a limited check. A model may simplify numbers before writing a formula, or a constant may happen to equal an input. A match at two points cannot prove the rule. The pair scores above measure performance on independently generated proposals. The substitution check uses a single saved expression.

## What the formulas revealed

Both substitution misses involved a simplified input. Substitution left that number fixed when its underlying inputs changed. The original calculations were correct. The two misses alone cannot tell us whether Qwen understood the rule.

A separate error was easier to identify. Both members needed retries in eight of the twelve condition pairs. In three of those eight, Qwen wrote exactly the same expression for two different targets. In another, different expressions gave the same number. In the counting family, changing an exact requirement to a minimum required adding more cases. Qwen still computed just the boundary case at both sets of numbers.

All four algebra errors were fixed. Geometry was already correct on the first pass and contributed no recoveries. The expression retry fixed two of ten number theory errors, leaving eight unresolved. Every expression evaluated to an integer. The ten remaining failures were wrong calculations for the requested quantities, even though the arithmetic itself was exact.

## Protocol and limits

The comparison uses the same [two retry methods](mixed-032.md) as Mixed 032. The cached Qwen2.5-Math-1.5B-Instruct base ran on CPU in FP32 without an adapter, with greedy decoding. Both retries had a ceiling of 32 output tokens. The expression prompt used 30 more input tokens to describe and demonstrate the format. The grammars differ. This measures the complete retry methods.

We reconstructed 72 prompt token sequences and 60 saved responses, independently recomputed the arithmetic and checked the reference keys across 1,998 finite assignments. We screened for exact and digit-masked matches with 372 earlier questions from Mixed 024–032, other new families and the three demonstrations. The highest prior word-set similarity was 0.429. We checked 1,122 historical prompt and template hashes and 13,546 archived question hashes. Unseen data, paraphrases and pretraining overlap remain possible.

This development panel deliberately puts half the questions in number theory. Each other subject has only one family. Related variants share structure. Raw scores across studies cannot establish a gain in general ability. Verification depends on the supplied mathematical constraints and covers intermediate integers only. No weights or solver defaults changed.

## Decision

Keep retries optional. On new development pairs, ask Qwen to name the decisive condition and the operation it requires before writing its calculation. Compare this against writing the expression alone, with the same calculator and verifier. Focus on number theory and count both members of each condition pair. Keep these cases out of training.
