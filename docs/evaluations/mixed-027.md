# Mixed 027 · Comparing two proposed steps

**Completed on a frozen Mixed 025 digit adapter.** Each question has one valid step and one mistake. The same checker scored each step alone, then compared both steps together in each order. The stored model, default solver and reward rules stayed unchanged.

## Direct choice versus independent scores

| Method | Right choice | Both questions in a family right |
|---|---:|---:|
| Higher standalone score | 35/48 | 12/24 |
| Direct choice in both orders | 11/48 | 2/24 |

Both methods succeeded on 8 questions. Only independent scoring succeeded on 27, only direct choice on 3, and neither on 10.

Direct choice selected the valid step twice on 11 questions and the mistake twice on 8. It abstained on 29. A consistent answer is required for credit. Abstentions stay in the denominator.

The model chose the first position twice on 14 questions and the second twice on 15. There were no exact ties. Across both orders it chose the correct step 51/96 times.

## Judging one step at a time

The stricter task requires accepting the valid step and rejecting the invalid one. A correct ranking can still leave both steps on the same side of the cutoff.

| Split and cutoff | Correct verdicts | Faults caught | Valid steps rejected | Complete pairs | Complete families |
|---|---:|---:|---:|---:|---:|
| Development · default 0 | 36/48 | 15/24 | 3/24 | 12/24 | 3/12 |
| Development · frozen 0 | 36/48 | 15/24 | 3/24 | 12/24 | 3/12 |
| Held out · default 0 | 64/96 | 27/48 | 11/48 | 20/48 | 8/24 |
| Held out · frozen 0 | 64/96 | 27/48 | 11/48 | 20/48 | 8/24 |

## Held-out breakdown

| Slice | Higher score | Both orders | Complete pairs at zero | Complete pairs after calibration |
|---|---:|---:|---:|---:|
| Algebra | 8/12 | 5/12 | 2/12 | 2/12 |
| Combinatorics | 8/12 | 3/12 | 2/12 | 2/12 |
| Geometry | 12/12 | 1/12 | 10/12 | 10/12 |
| Number theory | 7/12 | 2/12 | 6/12 | 6/12 |
| Opposite digit direction | 12/16 | 2/16 | 7/16 | 7/16 |
| Same digit direction | 12/16 | 6/16 | 9/16 | 9/16 |
| Changed condition | 11/16 | 3/16 | 4/16 | 4/16 |

Each subject has six test families. The last three rows regroup the same questions by the edit in the givens. When a given increased, the correct step value either increased (same direction) or decreased (opposite direction). In the last row only the wording changed. Just 4 of those 16 questions got both verdicts right.

## Protocol and limits

We chose the older checker before scoring because it had tied the three-seed vote on the [Mixed 026](mixed-026.md) panel. This is a new panel. The baseline here uses that checker on exactly the same questions as direct choice.

Each family contains two closely related questions. One change reverses which of the two proposed steps is valid. Development and test families are disjoint. Each subject contributes three development and six test families. The numerical edits balance increases and decreases in the corresponding step digit and one- and two-digit values. Verbal edits keep the numbers in the question unchanged.

The model is Qwen2.5-Math-1.5B-Instruct with the Mixed 025 digit adapter. We scored 288 unlabeled prompts offline in FP32. The [experimental checker](../../mtai/paired_step_checker.py) uses the logit for 1 minus the logit for 0. In the paired prompt 1 selects the first step and 0 the second. Each method gets two scores per question. The paired prompts contain more text.

We chose the standalone cutoff from −4 to 4 in steps of 0.25 using only development scores. We maximized complete pairs, then correct verdicts, then preferred smaller absolute cutoffs and finally the lower cutoff. We saved the rule before scoring the test families. Ties earn no credit.

Screening found no exact or digit-masked question match against 156 recent questions from Mixed 024–026 or across new families, and no duplicate prompt among the 312 earlier prompts checked. The highest word-set Jaccard similarity against those earlier questions was 0.48. We also checked exact question hashes against 13,546 distinct earlier exclusion entries. This cannot rule out paraphrases or overlap with all past training data or pretraining.

These are small, constructed step checks. The two questions in a family are related. Choosing between alternatives with one guaranteed valid step does not establish proof correctness or the ability to recognize two bad proposals.

## What went wrong

The two orders gave different answers on **29/48** questions. The
split between first and second was nearly even. Requiring agreement
exposes the problem, but also makes the comparison stricter than a
single choice. Even counting each order separately gives 27/48 and
24/48 correct. This adapter learned to judge one step at a time. We
did not train it to interpret the digits as positions.

The standalone checker accepted both steps on 17 questions, rejected
both on 7 and reversed the verdicts on 4. Of its 35 correct rankings,
9 still accepted both steps and 6 rejected both. Ranking is useful
for this forced choice. It cannot certify a step on its own.

The next test will ask for a short check of the relevant condition
before each verdict, especially when the numbers stay fixed. Include
new cases where both proposals are invalid or both valid. Keep this
checker out of training rewards and proof verification.

## Try the comparison locally

Use a trusted Mixed 025 digit export and a cached copy of the base model.
Keep the training record `result.json` one directory above `export`.
From the repository root in the inference environment, try this new example.

```sh
python scripts/compare_steps.py --adapter path/to/digit/export --problem "Expand 2(z + 7)." --first "2z + 14" --second "2z + 7"
```

The [command](../../scripts/compare_steps.py) checks the adapter files against
the record and reports both choices, the two standalone verdicts and the
four raw scores. Use `--prior` once per earlier justified step. An abstention
means the two orders failed to pick the same proposal or a score was tied.
Only use this comparison when exactly one proposal is valid.
