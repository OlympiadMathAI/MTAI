# Mixed 032 · Can Qwen fix a step by writing an expression?

**Writing an expression recovered 6 of 19 rejected steps. A fresh integer guess recovered 2 of 19.** With the five initial successes included, that raised the verified total from 7/24 (29.2%) for the direct retry to 11/24 (45.8%) for the expression retry. The difference was four steps, or 16.7 percentage points.

## The same 19 mistakes, two fresh attempts

Qwen got 5 of 24 intermediate integers right initially. We kept those five successes. For each of the 19 refutations, we opened two fresh conversations and checked each new proposal against the original constraints. No incorrect value passed.

| Outcome | Direct integer | Expression and calculator |
|---|---:|---:|
| Verified recoveries | 2/19 | 6/19 |
| Repeated the rejected value | 16/19 | 4/19 |
| Reduced absolute error, including recoveries | 3/19 | 11/19 |
| No usable integer | 0/19 | 0/19 |
| Verified after one retry | 7/24 | 11/24 |
| Both conditions in a pair verified | 2/12 | 4/12 |

Of the 19 mistakes, both policies corrected **1**, the direct retry alone corrected **1**, the expression retry alone corrected **5**, and **12** remained unresolved under both policies.

## Where the calculator helped

All 19 expressions produced an integer. Independent arithmetic checks agreed with all 19 calculations. Thirteen of those integers still failed verification. The model often chose a calculation that ignored a condition. It repeated its first wrong value less often with an expression, but a different answer could still be wrong.

Eight pairs needed retries on both questions. In five of those pairs the expression retry produced the same value for both conditions, even though the targets differed. In three pairs the formula itself was identical. One unchanged formula gave the right integer on one member of a pair. We counted the verified integer and left the underlying reasoning unverified.

Geometry had the most expression recoveries, with three out of four retries. All six number theory questions remained unresolved under both methods. With just six questions per subject, these differences need confirmation.

## Results by subject

| Subject | First pass | Retried | Direct recoveries | Expression recoveries | Final direct | Final expression |
|---|---:|---:|---:|---:|---:|---:|
| Algebra | 1/6 | 5 | 0 | 1 | 1/6 | 2/6 |
| Combinatorics | 2/6 | 4 | 1 | 2 | 3/6 | 4/6 |
| Geometry | 2/6 | 4 | 1 | 3 | 3/6 | 5/6 |
| Number theory | 0/6 | 6 | 0 | 0 | 0/6 | 0/6 |

## What changed

The first attempt used the [same integer prompt and finite verifier](mixed-030.md) as before. Both retries knew an attempt had failed. Neither received the rejected number, a direction hint, finite constraints, the solution key or the other response. Each saw the same problem, requested quantity and three demonstration tasks.

- **Direct** asked for a signed decimal integer of up to nine digits.
- **Expression** asked for arithmetic using integers, parentheses and `+ - * /`. The decoder required a binary operation. The [calculator](../../mtai/calculator.py) used exact rational arithmetic. Only a complete expression with an integer result in the same range could reach the verifier. Truncations and fractions counted as unresolved.

The model was the cached Qwen2.5-Math-1.5B-Instruct base in CPU FP32 with greedy decoding and no adapter. Both retries had a ceiling of 32 new tokens. The expression instructions and examples added 30 input tokens. The 19 direct retries used 58 output tokens in total, including stop tokens. The expression retries used 121. Output grammars also differed. The comparison measures the two complete methods. It cannot isolate the effect of arithmetic alone or of hiding the old answer.

## Evidence and limits

The 24 fresh development questions form 12 related pairs. Changing one condition changes the required integer while the numbers stay fixed. We screened for exact and digit-masked matches against 348 earlier questions from Mixed 024–031, other new families and the three demonstrations. The highest word-set similarity to an earlier question was 0.364. We also compared 72 prompt hashes with 1,050 historical prompt and template hashes and checked exact exclusions against 13,546 archived question hashes. Paraphrases, unexamined data and pretraining overlap remain possible.

We reconstructed all prompt tokens and decoded all 62 saved proposals. We independently recomputed the arithmetic and enumerated 80,046 assignments against the worked keys. A correct integer does not establish that the expression represents the right reasoning. The finite checker depends on a supplied translation of each problem. We measured intermediate values only. We generated no complete solutions and changed no weights. [Mixed 031](mixed-031.md) used different questions.

## Decision

Keep both modes optional. Five cases favored the expression and one favored the direct guess. The questions within a pair are related, and a single small comparison gives limited evidence about future problems. Next, vary both the numbers and the condition on fresh pairs, especially in number theory. Check that formulas track those changes before considering them for training.

## Try the optional modes

With the model cached, these commands use the same supplied incorrect first claim from the [public example](../../examples/finite-relation.json).

```sh
python scripts/check_integer_step.py --case examples/finite-relation.json --claim "t = 7" --retry direct
python scripts/check_integer_step.py --case examples/finite-relation.json --claim "t = 7" --retry expression
```

Omit `--claim` for a model-generated first attempt. The [command](../../scripts/check_integer_step.py) preserves the original evidence and allows one [fresh retry](../../mtai/fresh_retry.py) only after a refutation. Omit `--retry` to keep the default behavior. Any continuation after a verified step remains unchecked.
