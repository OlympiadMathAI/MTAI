# Mixed 023 · Does ranking two steps help the checker spot a mistake?

**The checker caught more mistakes and rejected more correct steps.**
On internal validation it gave both versions of every problem the same
verdict. It accepted both on four problems and rejected both on eight.
That earned 12 correct decisions out of 24, yet it never accepted the
sound step and rejected its faulty partner. The default solver stays
unchanged. We did not use the checker to reward proof generation.

## What changed

[Mixed 022](mixed-019-022.md) trained on each proposed step separately.
Mixed 023 paired two versions of the same step during training. Both
start with the same givens and preceding reasoning. Each still gets its
own verdict at evaluation time.

The score for a proposal is the model's raw score for **1** (justified)
minus its score for **0** (faulty). The new training objective rewards
giving the sound proposal a higher score. We also kept half the usual
loss for predicting the verdict and ending the answer.

We trained a fresh rank-16 LoRA adapter on Qwen2.5-Math-1.5B-Instruct
using Soup 0.78.0 on one free Kaggle T4. The 36 training pairs, prompts
and evaluation splits matched Mixed 022. Four pairs per update over
four passes gave 36 updates. Pairing also changed the example order
and the random dropout pattern, so the comparison cannot isolate the
effect of the loss alone.

## Three ways to score a pair

- **Individual decisions** count each correct verdict separately.
- **Ranking** asks whether the sound step scored higher.
- **Complete pairs** require both correct verdicts. If both scores are
  positive, the checker accepts both even if it ranked them correctly.
  A tie gets no credit.

Each panel has 12 problems and 24 decisions. We used the original
zero cutoff. A constant verdict gets 12 decisions right and no complete
pairs. Compare models within a panel.

| Panel | Model | Decisions | Ranked correctly | Complete pairs | Faults caught | Sound steps rejected |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Internal | Original Qwen | 12/24 | 6/12 | 0/12 | 0/12 | 0/12 |
| Internal | Mixed 022 | 11/24 | 4/12 | 1/12 | 4/12 | 5/12 |
| Internal | Mixed 023 | 12/24 | 6/12 | 0/12 | 8/12 | 8/12 |
| Local | Original Qwen | 12/24 | 7/12 | 0/12 | 0/12 | 0/12 |
| Local | Mixed 022 | 13/24 | 7/12 | 1/12 | 5/12 | 4/12 |
| Local | Mixed 023 | 13/24 | 6/12 | 1/12 | 7/12 | 6/12 |

The local total hides a swap. Mixed 023 lost a geometry pair that
Mixed 022 handled correctly and gained a combinatorics pair flagged for
similarity to earlier material. Removing all four flagged problems left
**0/8 complete pairs** for Mixed 023 versus **1/8** for Mixed 022.
That subset excludes every number theory problem.

On the training questions, both adapters got 37/72 decisions and 4/36
pairs right. Mixed 023 ranked 22/36 pairs correctly, down from 24/36.
Choosing the longer step would rank 23/36 training pairs and 7/12
internal pairs correctly.

## Would a different cutoff help?

A cutoff chosen using training data alone gave Mixed 023 **0/12**
complete pairs internally and **2/12** locally. A single cutoff can
separate a pair only when it falls between the faulty score and the
higher sound score. Six pairs on each panel were ranked backwards.
Even choosing a cutoff after seeing the answers could separate at most
**3/12 pairs** on either panel. This is an upper bound. We kept the
original cutoff.

## Limits and next comparison

Both panels are small and reused. The internal questions came from
an earlier training pool. The local check used higher precision. These
results cannot establish how well the solver writes new proofs.

For Mixed 024 we prepared 36 alternative faulty steps, each differing
from its sound partner by one token with the same total length. This
removes length as a clue within each pair. These alternatives played
no part in Mixed 023. A gain on familiar questions would still need
replication on new problem families.
