# Mixed 028 · Does checking the condition help?

**Both verdicts were correct on 19/48 questions without the observation and 18/48 with it.** The same frozen digit checker saw the same proposed steps. Adding the observation fixed 10 previously incomplete pairs and broke 11 previously complete ones.

**The checker became much more likely to reject a step.** Of 96
decisions, 46 moved from accept to reject and only 3 moved the other
way. That helped when both steps were wrong, but the checker lost
eight previously correct questions where both were valid. We kept
the method out of the default solver.

The observations often ran out of space before reaching a useful
calculation. This test cannot separate the effect of the mathematics
from the extra text, its placement or the warning that it was unverified.
Next we will try a prompt that starts with a mathematical relation
on a development set. If that produces useful facts, a fresh comparison
should include neutral text of the same length.

## Matched results

| Measure | Original prompt | With observation | Change in count |
|---|---:|---:|---:|
| Complete pairs | 19/48 | 18/48 | -1 |
| All four verdicts in a family right | 2/24 | 1/24 | -1 |
| Correct step verdicts | 59/96 | 54/96 | -5 |
| Invalid steps accepted | 28/48 | 9/48 | -19 |
| Valid steps rejected | 9/48 | 33/48 | +24 |
| Tied verdicts | 0/96 | 0/96 | 0 |

Fewer false accepts, false rejects and ties are better. Of 96 decisions, 22 changed from wrong to right and 27 from right to wrong. Grouping related questions together, 4 families gained at least one complete pair, 5 lost ground and 15 had no net change.

## Where the scores changed

Arrows show counts before and after adding the observation. Each question has two verdicts. Gains and losses count questions where the checker started or stopped getting both right.

| Group | Questions | Complete pairs | Gains | Losses | Correct verdicts |
|---|---:|---:|---:|---:|---:|
| Algebra | 12 | 6 → 6 | 2 | 2 | 17 → 15 |
| Combinatorics | 12 | 3 → 4 | 4 | 3 | 12 → 13 |
| Geometry | 12 | 4 → 3 | 1 | 2 | 12 → 12 |
| Number theory | 12 | 6 → 5 | 3 | 4 | 18 → 14 |
| One valid step | 24 | 8 → 7 | 2 | 3 | 30 → 27 |
| Both valid | 12 | 9 → 1 | 0 | 8 | 20 → 5 |
| Both invalid | 12 | 2 → 10 | 8 | 0 | 9 → 22 |

The last three rows regroup the same questions by how many of the proposals are valid. There is no rule requiring the checker to choose one.

## What Qwen wrote

Base Qwen produced one observation per question without seeing the proposals or their labels. All 48 observations reached the 64-token limit without a stop token. We retained every output. None were empty.

Every response began with “To solve” (22), “To determine” (16) or “To find” (10). For one family the entire 64-token output was identical after the condition changed. Many outputs spent the available space restating the question or outlining a solution.

Two AI reviewers independently read the 48 observations against the questions and keys without seeing the judgment scores. They agreed on 46/48 labels before disagreements were resolved. The labels describe the text that the checker received. They were never used to filter observations, score verdicts or tune the model.

| Review category | Questions | Complete pairs | Gains | Losses | Correct verdicts |
|---|---:|---:|---:|---:|---:|
| Useful case-specific fact | 5 | 3 → 3 | 1 | 1 | 7 → 7 |
| Mathematical error | 0 | — | — | — | — |
| No clear case-specific fact | 43 | 16 → 15 | 9 | 10 | 52 → 47 |

A false claim takes priority over a useful fact in the same text. Generic advice, a restatement or an unfinished idea alone counts in the last row. These are qualitative judgments. Easier questions may produce both better observations and better verdicts, so these subgroups cannot establish causation.

## Protocol and limits

We constructed 24 new problem families across four subjects. For each family, a wording change preserves the numbers and reverses the validity of each proposed step. Three families per subject have one valid step in both questions. The other three switch between two valid and two invalid steps.

The generator was the unmodified Qwen2.5-Math-1.5B-Instruct in offline CPU FP32 mode with greedy decoding. It was asked to state the decisive condition and derive one useful consequence in a short sentence. Each observation was labeled unverified and inserted into both standalone prompts for that question. The original prompt had no observation. The same frozen Mixed 025 digit adapter judged all four prompts independently.

The primary measure was both verdicts correct on a question. We used the original zero cutoff for the difference between digit 1 and digit 0 logits. Ties earn no credit. No thresholds, weights, training rewards or solver defaults changed.

We screened the questions for exact and digit-masked matches against 228 earlier questions from Mixed 024–027 and across new families. The largest word-set Jaccard similarity to an earlier question was 0.50. We also checked 13,546 archived question hashes and 600 prior tokenized prompts. No matches were found. Paraphrases, other training data and pretraining overlap remain possible.

These are short, constructed checks with two related questions per family. There is no fresh proof accuracy estimate here. The [Mixed 027](mixed-027.md) test used different questions and always supplied exactly one valid proposal. Only comparisons within this study measure the effect of adding the generated text.

## Try it locally

The [offline command](../../scripts/check_condition.py) needs the cached model, a trusted Mixed 025 digit export and its training record `result.json` one level above the export directory. Run it from the repository root in the inference environment.

```sh
python scripts/check_condition.py --adapter path/to/digit/export --problem "An integer t is divisible by 14. What follows?" --first "t is even." --second "7 divides t."
```

This separate example has two valid steps. The [checking code](../../mtai/condition_check.py) reports the observation and both sets of decisions. Treat each observation as a suggestion to verify.
