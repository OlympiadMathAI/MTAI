# Mixed 029 · Starting with a mathematical relation

**Development comparison.** Base Qwen produced a useful, correct fact on **1/24** questions with the original prompt and **10/24** with the new one. On the same 24 questions, 9 gained a useful fact and 0 lost one.

**The prompt stays optional.** It produced useful mathematics
more often, but **13 of 24** observations contained an error. The original
prompt usually spent the whole budget outlining a solution. Its low error
count reflects how few substantive claims it made.

The new prompt worked best in algebra. In number theory all six responses
had an error. We will test a single intermediate step with a substitution
or counterexample check on separate development problems before trying
the prompt in a fresh comparison of step verdicts.

## What counts as useful

A response must derive a complete mathematical consequence that depends on the distinguishing condition. Copying the givens, outlining a method or printing a bare answer earns no credit. A false mathematical claim anywhere in the observation overrides a useful step. Formatting alone earns nothing. An unfinished fragment is ignored unless it already makes a false claim.

| Measure | Original prompt | Relation first |
|---|---:|---:|
| Useful consequence | 1/24 | 10/24 |
| Contains an error | 0/24 | 13/24 |
| Neither | 23/24 | 1/24 |
| Useful on both versions in a family | 0/12 | 3/12 |
| Reached the token cap without stopping | 24/24 | 5/24 |
| Median generated tokens, including stop | 64 | 32 |

## Subject results

Each subject has three families. Each family has two problems that use the same numbers. A change in wording changes what the solver should derive. Arrows run from the original prompt to the new prompt.

| Subject | Useful facts out of 6 | Errors out of 6 | Both versions useful out of 3 |
|---|---:|---:|---:|
| Algebra | 0 → 5 | 0 → 1 | 0 → 2 |
| Combinatorics | 0 → 1 | 0 → 4 | 0 → 0 |
| Geometry | 1 → 4 | 0 → 2 | 0 → 1 |
| Number theory | 0 → 0 | 0 → 6 | 0 → 0 |

## Decision criteria

Before generation we set four requirements for a later experiment with the step checker. These thresholds are a project decision for a small development sample. They do not establish statistical significance.

| Requirement | Observed | Result |
|---|---:|---|
| At least 12 useful observations | 10 | Miss |
| At least 4 more useful observations | 9 | Pass |
| No more than 3 observations with errors | 13 | Miss |
| At least 1 useful observation per subject | 0 | Miss |

## How we tested it

We ran the unmodified Qwen2.5-Math-1.5B-Instruct offline in CPU FP32 with greedy decoding and a budget of 64 new tokens. Each problem got one attempt per prompt. We retained the entire response, including any extra prose or incomplete calculation.

The [original prompt](mixed-028.md) asks for a short sentence giving a condition and a consequence. The [new prompt](../../mtai/relation_first.py) asks for one equation, shows four fixed examples and supplies only the opening math delimiter. Qwen generates every mathematical symbol and value in the new calculation. Each example uses a different problem from the development set.

The original inputs used 71–90 tokens and the new ones used 279–298. The new prompt adds 208 input tokens. This comparison measures the combined change. It cannot isolate the effects of examples, added context, wording and the delimiter.

Two AI reviewers assessed 48 shuffled observations using the same rubric and reference consequences. They agreed on 47/48 before disagreements were resolved. Prompt names were hidden, although the format often reveals the method. Other valid derivations could earn credit. The answers did not go through a proof verifier.

The only disagreement concerned a restatement that ended at the token cap after the first digit of a number. We treated it as unfinished. Counting it as an error would put the original prompt at one error instead of zero, with no change to the useful counts or the decision. A correct calculation for a single subcase could count as useful without solving the full problem.

We found no exact or digit-masked match against the 276 prior questions checked from Mixed 024–028, the four demonstrations or other new families. We also checked 840 previous tokenized prompt hashes and 13,546 archived question hashes. The highest word-set similarity to an earlier question was 0.565. This screen cannot exclude paraphrases or overlap with unexamined data or pretraining.

This is a development check of generated facts only. We did not evaluate step verdicts, whole solutions or held-out proof accuracy. The numbers from Mixed 028 used other problems and a different review task. No model weights, reward settings or default solver behavior changed.

## Try it locally

Run the [comparison command](../../scripts/derive_relation.py) in the inference environment with the base model already cached. It needs no adapter, API key or network access.

```sh
python scripts/derive_relation.py --compare --problem "A circle has diameter 16. Find the area of a semicircle."
```

To try the observation as extra context for a trusted Mixed 025 digit adapter, add `--relation-first` to the [step checker command](mixed-028.md#try-it-locally). This is optional and experimental. Verify the generated math before relying on it.
