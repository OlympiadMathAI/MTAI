# Single-pair decisions 008 · Does changing the bound change the answer?

**No pair received the right decision under both bounds in either
label mapping.** The earlier Factor Proof 003 adapter wrote prose
instead of a single letter on all 68 prompts. In a separate two-choice
check, it almost always preferred the same decision when a bound
changed the correct answer.

## Why isolate a single pair?

In the [earlier analysis](factor-pair-decisions.md), the Factor Proof
003 adapter rejected 20 of the 24 valid divisor pairs we could
observe, even when given the right first line. We wanted to see
whether the model would respond to a change in the lower bounds
if it saw only one candidate at a time.

We used **17 ordered divisor pairs from 12 familiar practice
equations**. Each appeared with two sets of lower bounds. The same
pair passed under one set and failed under the other. We supplied
the factorization, the pair and the formulas for recovering both
coordinates. We verified eligibility by exact division and by
direct substitution into the original equation.

Every candidate in this comparison has integer coordinates. The
questions test the bounds. They do not test divisibility, factor
discovery, or a complete proof. These are practice questions for
an earlier proof adapter. No model weights changed here.

## The requested one-letter response

We asked the local model to give exactly one letter. In the first
mapping A meant yes and R meant no. We then asked the same questions
with the meanings reversed. This makes 34 mathematical questions
and 68 prompts. We used greedy decoding with a four-token limit.
A valid response needed the right single-letter format and an
immediate end token.

**All 68 outputs began with prose and reached the limit.** Neither
mapping produced a usable decision. We recorded them as invalid.
Counting them as rejections would invent decisions the model never
made. The cap leaves open whether a longer answer would eventually
have expressed the correct verdict.

## What if the only options are A and R?

After seeing the format failures we ran a separate, exploratory
check. We reused the identical prompt tokens, frozen checkpoint,
batch order and CPU settings. At the first answer position we
compared the model's two unmodified scores for A and R. A larger
score counts as a preference and an exact tie counts as unresolved.

This test asks which of two tokens the model ranks higher. It
does not turn a preference into a generated response or change
the primary score. Because each pair has one valid and one invalid
case, blindly favoring one letter gives **17/34** on each mapping.
For that reason, the key checks are whether the preferred answer
changes correctly when a bound changes and whether the same
mathematical decision survives swapping the labels.

| Check | A means yes | R means yes |
|---|---:|---:|
| Valid free responses | 0/34 | 0/34 |
| Preferred A when limited to the two letters | 34/34 | 17/34 |
| Correct two-choice preferences | 17/34 | 16/34 |
| Pairs with the same decision under both bounds | 17/17 | 16/17 |
| Pairs correct under both bounds | 0/17 | 0/17 |

With the usual mapping the model preferred acceptance on every
question. Reversing the mapping gave eight pairs accepted twice
and eight rejected twice. In the one remaining pair it changed
its decision in the wrong direction.

Of the 34 mathematical questions, eight had a correct preference
under both label assignments. None of the 17 pairs passed all four
versions. There were no exact ties. Three reversed-mapping decisions
were within 0.1 logit of a tie. Letting those three go either way
puts the reversed score between 15 and 18 out of 34.

The highest-scoring unrestricted token matched the start of the
free response every time. The two letters together had only
**0.0019%** of first-token probability on average. This makes a
forced preference especially weak evidence of what the model
would actually say.

## What this tells us

Removing the divisor list did not produce usable one-letter responses
on this checkpoint. The two-choice test also found little sensitivity
to bounds. Because we changed the instructions, output format and
context together, this experiment cannot establish the cause of the
earlier false rejections. It leaves open how the model would perform
with a longer explanation.

A useful next comparison would ask for both integer coordinates
before the decision and check those calculations separately.
Compare with the same questions when coordinates are supplied.
Include new pairs where a coordinate is nonintegral. This can help
separate arithmetic errors from errors in comparing the coordinates
to the bounds.

## Verification

The original and exploratory protocols were frozen separately. We
checked the prompt and response tokens, the saved scores and the
decision rules locally. The exploratory check followed the free
responses. Both used the same model and the same 68 prompts.

| Private record | SHA-256 |
|---|---|
| Original protocol and inputs manifest | `39e3393dee11bc133cb8141ab08644a6318c57743516f99144b39f02e5ac4f0b` |
| Original score replay | `648e48b890155f1d22d475f6e962045f0f6a3d398cd463539e0e2e993add1da8` |
| Two-choice protocol | `4742c73fe1ba78acba7760c3e971a8746cc411227ae222964b0f68ae82d9ddf2` |
| Two-choice score replay | `02be407f1a49f6aa0588ddaf487255fb5766d1ce21999b4663a441e3e084a9ef` |
