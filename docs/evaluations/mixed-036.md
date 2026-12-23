# Mixed 036 · Can Qwen use a supplied condition?

**Supplying the decisive phrase helped once in 15 retries.** Qwen verified 12 of 24 intermediate integers when it chose the phrase itself and 13 of 24 with assistance. The only gain came from number theory.

## One change to the retry

In [Mixed 035](mixed-035.md), Qwen rarely quoted the word that changed the problem. This study asks how often it can recover a rejected calculation when the relevant phrase is already selected.

On 24 new development questions, the finite checker kept 9 initially correct intermediate integers. We retried the same 15 refuted proposals in two ways. Both planners saw the complete problem and requested quantity. Neither saw the rejected number, reference formula, checker data or other retry.

- **Self-selected.** The [digit-free planner](../../mtai/words_retry.py) chose a short phrase from the question and selected a final operation.
- **Assisted.** Before inference we selected a short quote containing the word that distinguishes the two versions of the question. The [assisted planner](../../mtai/hint_retry.py) could only use that quote. Qwen still chose among all four arithmetic operations. The quote contained no number, explicit arithmetic operation, formula or answer.

The planning prompts, demonstrations, token limits and calculator were identical. Only the permitted quote changed. Each calculation prompt included the resulting plan. Qwen could revise the operation while writing the expression. The checker verified its integer value under the supplied constraints. The assisted score measures performance with a hint.

## Results

| Measure | Self-selected | Assisted |
|---|---:|---:|
| Recovered after rejection | 3/15 | 4/15 |
| No usable integer | 1/15 | 0/15 |
| Verified including first successes | 12/24 | 13/24 |
| Both conditions at fixed numbers | 4/12 | 5/12 |
| Both number sets at fixed condition | 5/12 | 6/12 |
| All four versions in a family | 1/6 | 2/6 |

Both methods recovered the same three steps. The assisted retry recovered one more and lost none. Eleven steps remained unresolved with either method.

Each family crosses two sets of numbers with two conditions that differ by a single word. Both values must verify for a pair to pass. Pair and family scores retain correct first attempts.

## Did the hint change the calculation?

Qwen selected the changed word itself in 0/15 retries. Every supplied phrase included it by design. The two methods chose the same final operation 11/15 times and wrote identical calculations 14/15 times.

| Diagnostic | Self-selected | Assisted |
|---|---:|---:|
| Chosen operation matched the reference | 2/15 | 3/15 |
| Expression ended with the chosen operation | 3/15 | 5/15 |

We compared the selected operation with the outermost operation of one reference expression and of the generated calculation. Equivalent formulas can end differently. Only the verified value counted toward the score.

In all four cases where the hint changed the planned operation, Qwen still wrote the same expression. The only gain occurred when the operation stayed the same. With the hint, Qwen calculated the requested part of a quantity instead of returning the entire quantity.

Eleven mistakes remained even with the relevant phrase supplied. Some responses stopped at a useful intermediate value. Others ignored a constraint on the result. This suggests that locating the condition is only part of the difficulty. The small panel cannot establish how often either failure occurs more broadly.

## By subject

These totals include correct first attempts. A subject with no retries gives no evidence about the hint.

| Subject | First attempt | Retried | Self-selected | Assisted |
|---|---:|---:|---:|---:|
| Algebra | 3/4 | 1 | 4/4 | 4/4 |
| Combinatorics | 0/4 | 4 | 0/4 | 0/4 |
| Geometry | 3/4 | 1 | 3/4 | 3/4 |
| Number theory | 3/12 | 9 | 5/12 | 6/12 |

## Protocol and limits

The cached Qwen2.5-Math-1.5B-Instruct base ran on CPU in FP32 without an adapter, using greedy decoding. The first response allowed 11 tokens, planning 24 and each expression 32. Across the 15 retries the self-selected method used 141 plan tokens and 77 calculation tokens. The assisted method used 149 and 76 respectively. Counts include required quote tokens and stop tokens.

We verified that every supplied quote was also a valid choice for the self-selected planner. Both methods received identical planning inputs. We reconstructed 78 distinct input sequences, checked 84 saved responses and independently verified the keys over 3,494 finite assignments.

Screening against 444 earlier questions from Mixed 024–035, other new families and three demonstrations found no exact or digit-masked duplicates. The maximum earlier word-set similarity was 0.30. We also checked 1,396 prior prompt and template hashes and 13,546 archived question hashes. These checks cannot exclude paraphrases or pretraining overlap.

The 24 questions cover six related groups of four. Number theory contributes three groups, and each other subject contributes one. A correct intermediate integer cannot establish proof correctness. This is a development comparison with fresh questions. It does not measure gains over earlier panels. We left the weights, solver defaults and held-out tests unchanged.

## Decision

Keep the supplied phrase as an optional diagnostic. Next, compare a source phrase with a brief hint that explains its mathematical consequence. Use fresh pairs and withhold formulas, worked numbers and answers. Keep the self-selected method as the baseline and report the two assisted results separately.

## Try the assisted mode

With the cached base model available, run this from the repository root using the [public example](../../examples/finite-relation.json). The hint must be a short, verbatim English phrase. The command checks the format and common number and operation words. Review the meaning before using a phrase in an evaluation.

```sh
python scripts/check_integer_step.py --case examples/finite-relation.json --claim "t = 7" --retry hint --hint "less than"
```

For a self-selected retry, replace `--retry hint --hint "less than"` with `--retry words`. Only a refutation triggers a retry. Assisted retries include `"assisted": true` in the output.
