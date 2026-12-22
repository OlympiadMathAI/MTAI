# Mixed 031 · Can Qwen repair a rejected integer?

**The blind retry recovered 0 of 21 rejected values. A high or low hint recovered 0 of the same 21.** Each policy got one attempt. The verifier checked every new integer before allowing it through.

On **16 of 21** rejected steps, both retries repeated the original number.
Even before retries, Qwen proposed the same number for both questions in
8 of 12 pairs despite a changed condition that required a different value.
These results leave open whether showing the rejected number encourages
repetition. Retries remain off by default.

The next test will hide the rejected number and ask Qwen to derive an
arithmetic expression from the problem. The exact calculator will evaluate
the expression, and the verifier will check the result. A direct integer
retry with the same information will serve as the control.

## Paired results

Qwen got 3 of 24 intermediate values right on the first attempt. The verifier rejected the other 21. Both retries started from those same mistakes. Correct first answers were kept.

| Outcome | Rejection only | High or low hint |
|---|---:|---:|
| Recovered after rejection | 0/21 | 0/21 |
| Repeated the rejected integer | 17/21 | 18/21 |
| Moved in the correct direction | 1/21 | 2/21 |
| Reduced absolute error | 0/21 | 1/21 |
| Still blocked after retry | 21/21 | 21/21 |
| Verified values including initial successes | 3/24 | 3/24 |
| Both questions in a family verified | 0/12 | 0/12 |

The same 21 cases remained unresolved under both policies. The two retries returned the same integer on 18 of those cases.

Moving in the correct direction can overshoot the target. Reduced absolute error means the new value was strictly closer. Only the exact verified value counts as a recovery. Neither policy released an incorrect value.

## Subject results

| Subject | First pass | Retried | Recovered without direction | Recovered with direction |
|---|---:|---:|---:|---:|
| Algebra | 1/6 | 5 | 0 | 0 |
| Combinatorics | 0/6 | 6 | 0 | 0 |
| Geometry | 1/6 | 5 | 0 | 0 |
| Number theory | 1/6 | 5 | 0 | 0 |

## What the model saw

Both prompts contained the problem, the requested quantity and Qwen’s rejected proposal. The retry messages differed by two tokens. They were equal in length and had the same output budget. Neither contained the worked answer, finite constraints, counterexample, actual count or the other retry.

> The verifier rejected your proposal. The integer was **not right**. Recheck the conditions and try again. Reply with t = followed by one integer only.

For the directional retry, the verifier replaced **not right** with **too low** or **too high**. That reveals one bit from comparing the proposal with the value in a counterexample or the independently enumerated count. The feedback may narrow a small answer space considerably. Both retries could repeat the original answer.

## Protocol and limitations

We used cached Qwen2.5-Math-1.5B-Instruct without an adapter in CPU FP32. Each prompt used greedy decoding restricted to a signed integer with at most nine digits. Every initial response and retry had to pass the [same finite check](mixed-030.md). We reconstructed the prompt tokens, rechecked the saved outputs and independently enumerated the constraints against the worked keys.

The 24 fresh development questions form 12 pairs across four subjects. Changing one condition in each pair changes the intermediate quantity while the numbers stay fixed. The two questions in a family are related. This is a small development comparison. Mixed 030 used different questions.

These checks depend on a supplied finite translation of the problem. Each value target was unique over the admissible assignments. Each counting question used one assignment per object. The verifier cannot establish the translation itself. We measured intermediate integers only. We did not generate final solutions in this study, update weights or change the default solver.

Screening found no exact or digit-masked matches with the 324 prior questions checked from Mixed 024–030, the three demonstrations or other new families. We also checked 912 prior tokenized prompt hashes and 13,546 archived question hashes. The highest word-set similarity to a prior question was 0.435. Unexamined data, paraphrases and pretraining overlap remain possible.

## Try a single retry locally

With the cached model in the inference environment, run either command from the repository root. The [example](../../examples/finite-relation.json) supplies the same wrong initial claim in both commands.

```sh
python scripts/check_integer_step.py --case examples/finite-relation.json --claim "t = 7" --retry blind
python scripts/check_integer_step.py --case examples/finite-relation.json --claim "t = 7" --retry feedback
```

Omit `--claim` for a model-generated first attempt. The [command](../../scripts/check_integer_step.py) preserves the initial evidence if a retry runs. The [retry logic](../../mtai/integer_retry.py) skips verified and unknown claims. A second failure stops the process. Without `--retry`, the original single-attempt behavior remains. With `--continue`, only a verified value can reach the next step, and the subsequent solution is unverified.
