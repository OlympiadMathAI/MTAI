# Why did valid divisor pairs disappear?

**The proof writer rejected 20 of 24 valid pairs we could observe.**
Even when we supplied the correct factorization, the model often
discarded every possible solution.

This is a closer look at the [laptop comparison](identity-004.md#does-the-first-line-unlock-a-complete-proof)
with the earlier [Factor Proof 003](factor-proof-003.md) adapter.
It uses the same 12 practice equations under two sets of lower bounds.
We reused the saved outputs. No new training or held-out proofs were
involved.

## How we checked each decision

For $(ax-b)(cy-d)=N$, a positive ordered divisor pair $(u,v)$
with $uv=N$ gives one possible solution. Compute
$x=(u+b)/a$ and $y=(v+d)/c$. Keep the pair exactly when both
coordinates are integers and meet the stated bounds. We cross-checked
the solutions by direct substitution in the original equation.

With the right identity supplied, 21 of 24 responses had a parseable
list. Three malformed responses left six of the 80 expected decisions
unobservable, including one valid solution. We counted each true pair
once per prompt, using its first occurrence. Full certificates still
require all pairs in order.

| True pair status | Rejected | Gave correct coordinates | Gave incorrect coordinates | Total observed |
|---|---:|---:|---:|---:|
| Valid | 20 | 3 | 1 | 24 |
| Invalid | 46 | 0 | 4 | 50 |

Thirteen of the 21 parseable responses rejected every candidate.
Those responses account for 16 of the 20 false rejections. Restricting
the comparison to the 19 responses with complete, ordered divisor
lists still leaves 19 false rejections among 23 valid pairs.

## Did the model respond to the bounds?

Changing the bounds changed the correct decision for 17 pairs.
We could read both decisions for 15 of them. The model rejected 12
twice and accepted two twice. It changed direction correctly on just
one pair, then supplied incorrect coordinates. **None of the 15
passed in both contexts.**

We also examined the next token after supplying every preceding
token correctly, through the current divisor pair. At that point
a rejection starts with a space and a dash encoded together. An
acceptance starts with a separate space. The model still preferred
the rejection token on 17 of its 20 false rejections. This makes an
earlier generation mistake an incomplete explanation.

## What to isolate next

The model gave coordinates only on the last pair, in eight responses.
It rejected all 21 observed first pairs and all 32 middle pairs.
Position, list length and divisor value overlap here. All eight
attempts came from lists of length two whose last pair had $v=1$.
These data cannot distinguish the effects.

A cleaner test would present one pair at a time, vary the bounds
while holding the equation and pair fixed, and require a separate
accept or reject decision before asking for coordinates. Score both
the change in decision and the accuracy of the accepted coordinates.
Keep full-certificate accuracy as a separate outcome.

## Follow-up

[Single-pair decisions 008](pair-decision-008.md) tests the 17 pairs
whose status should change. It compares the same questions under
two assignments of the answer labels.

Private analysis SHA-256
`df1f508a14c9753b657326e837032a5a881716196bc92c2369a54c96f9528b1c`.
