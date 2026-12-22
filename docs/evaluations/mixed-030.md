# Mixed 030 · Checking an intermediate integer

**The checker blocked 19 wrong values and retained all 5 correct ones.** Base Qwen proposed one integer on each of 24 new development questions. The checked approach withheld a wrong value instead of replacing it. It did not solve any additional questions.

The next development study will compare a blind retry with one that
receives a reason for rejection. Neither should receive the correct
value. Both proposals must pass the same independent check before use.

## What reached the next step

| Same 24 proposals | Without checking | With checking |
|---|---:|---:|
| Correct values released | 5/24 | 5/24 |
| Wrong values released | 19/24 | 0/24 |
| No value released | 0/24 | 19/24 |

These are decisions about forwarding an intermediate value. No continuation was generated during this study. A blocked value leaves that question unresolved.

| Subject | Correct proposals | Wrong proposals blocked | Correct proposals blocked | Both versions correct |
|---|---:|---:|---:|---:|
| Algebra | 1/6 | 5 | 0 | 0/3 |
| Combinatorics | 1/6 | 5 | 0 | 0/3 |
| Geometry | 1/6 | 5 | 0 | 0/3 |
| Number theory | 2/6 | 4 | 0 | 1/3 |

Both versions got a correct value in 1/12 families. The model proposed the same number in 4/12 families even though the changed condition always changed the correct number. All 24 proposals had valid syntax. None returned an unknown verdict.

## What the check establishes

**Substitution.** On 18 algebra, geometry and number theory questions, the checker tried every integer assignment in the supplied bounds and tested the constraints. A value must agree with the target expression for every feasible assignment. The checker found a specific counterexample for each of the 14 incorrect values.

**Counting.** On six combinatorics questions, one satisfying assignment represented one object. The checker independently counted the assignments and found 5 incorrect counts. A count mismatch is supported by a full enumeration, not one counterexample.

People using the checker supply the bounds, constraints and target. The study used a separate worked answer for each problem to check those translations. The verifier cannot establish that the translation matches the natural-language problem or covers every case. In geometry, for example, a theorem used to translate the figure is an assumption of the check.

## Design and limits

We paired 24 problems into 12 families across four subjects. The numbers and requested quantity stayed fixed while one condition changed. The target was an intermediate integer distinct from the final task. The base Qwen2.5-Math-1.5B-Instruct model ran offline on CPU in FP32, with no adapter. It saw the problem and the name of the quantity, three fixed examples and a prefix of `t = `. Greedy decoding allowed only a signed decimal integer of up to nine digits and a stop token. It could not see the worked answers, search bounds, constraints or target expressions.

The primary measure was wrong values released out of the same 24 proposals. We also counted correct values retained, wrong values blocked and unknown verdicts. The independent recount checked response tokens, keys, feasible assignments and any returned witnesses. No retries, answer substitutions, weight changes or default solver changes occurred.

We found no exact or digit-masked match against 300 earlier questions from Mixed 024–029, the three prompt examples or other new families. We also screened against 888 earlier prompt hashes and 13,546 archived question hashes. The maximum word-set Jaccard similarity to a prior question was 0.467. Other training data, paraphrases and pretraining overlap remain possible.

These results cover small, explicitly bounded integer tasks. Scoring a requested integer differs from judging a free-form observation in [Mixed 029](mixed-029.md). Neither measure estimates complete proof accuracy.

## Try the check offline

The [public example](../../examples/finite-relation.json) describes a two-digit number. The two digits add to 11 and the tens digit is three less than the units digit. The constraints leave only 47. Try a wrong claim, then a correct one, from the repository root.

```sh
python scripts/check_integer_step.py --case examples/finite-relation.json --claim "t = 7"
python scripts/check_integer_step.py --case examples/finite-relation.json --claim "t = 4"
```

The first command returns a counterexample and the second releases `t = 4`. Both work without model weights. Omit `--claim` to ask cached Qwen for a proposal. Add `--continue` in the inference environment to request a solution only after the intermediate check passes. That continuation is unverified.

### Writing a case

Supply `problem`, `quantity` and `spec` in JSON. Only the first two reach the [proposal generator](../../mtai/integer_step.py). The [verifier](../../mtai/finite_relation.py) reads these four fields inside `spec`.

| Field | Accepted values |
|---|---|
| `domains` | One to five lowercase single-letter variables except `t`, with inclusive integer bounds between −10,000 and 10,000. The Cartesian product may contain at most 100,000 assignments. |
| `constraints` | Up to 12 comparisons, each using one of `==`, `!=`, `<`, `<=`, `>`, `>=`. All conditions must hold. |
| `mode` | `value` for equality across all feasible assignments, or `count` for their number. |
| `target` | An integer expression in value mode. Use `null` for counting. |

Expressions allow integer literals up to 10,000 in absolute value, declared variables, parentheses, addition, subtraction, negation, multiplication and remainder with a positive literal modulus. Invalid specifications fail before generation. Malformed or incomplete claims and empty feasible sets block continuation as unknown, even if a zero count was proposed.
