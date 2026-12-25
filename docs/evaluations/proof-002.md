# Proof 002 · Does more proof supervision help Qwen?

**Status · Training bank audited. The new evaluation panels are in preparation.** Run 001 remains the default.
[Protocol](proof-002-protocol.md) · [Admission](../../mtai/proof002_bank.py) ·
[Ordering and gates](../../mtai/proof002_trial.py) · [Soup](../../scripts/proof002_soup.py) ·
[Unaided generation](../../scripts/proof002_generate.py)

[Proof 001](proof-001.md) selected a checkpoint with no level-5 exposure
and gained one complete proof in 100. This trial increases the data and
training time and mixes all 16 topic and level combinations from the first
quarter onward. It cannot isolate the effect of any single change.

[Training manifest summary](proof-002-training.json)

## Data audit

The pinned NuminaMath-1.5 shards contained 110,998 rows labelled as proofs.
Two disjoint samples provided 640 proposals. The second screen favored
cleaner notation after the first revealed transcription errors. Two
separate AI sessions reviewed each prompt and all 2,753 solution
segments. 162 proposals passed both reviews and 128 passed all
admission rules, including agreement on difficulty within one level.
The final screen removed 34 records for residual source material
or a rewording missed by the lexical tests.
A local replay located each accepted statement and solution at the
recorded offset in its original shard and matched the raw digest.

| Topic | NuminaMath | Parameterized | Families | Total |
| --- | ---: | ---: | ---: | ---: |
| Algebra | 30 | 530 | 15 | 560 |
| Combinatorics | 42 | 518 | 12 | 560 |
| Synthetic geometry | 23 | 537 | 17 | 560 |
| Number theory | 33 | 527 | 16 | 560 |
| **Total** | **128** | **2,112** | **60** | **2,240** |

Synthetic examples account for **94.3%** of the statements. Each family
contributes 21 to 64 instances. The checks bind canonical text to
parameters and replay exact calculations, such as enumeration, recurrence
identities, side conditions and rational geometric constructions. They
do not constitute formal checks of English proofs. The count of 2,240
measures distinct questions. Within a family many questions share a
solution method, so the effective variety is much smaller.

| Level | NuminaMath | Parameterized | All |
| --- | ---: | ---: | ---: |
| 2 | 75 | 485 | 560 |
| 3 | 47 | 737 | 784 |
| 4 | 6 | 554 | 560 |
| 5 | 0 | 336 | 336 |

All level-5 training statements are synthetic. A gain on unrelated hard
questions would show transfer for this particular mixture. A null result
cannot rule out benefits from a more diverse bank of hard proofs.

The historic exclusion list contained 19,379 normalized statements,
including the 25-question Olympiad register and 12 reserved tests. Adding
all 266 Proof 001 admissions and 58 other drafts raised the total to
19,703 normalized statements and 19,663 lexical fingerprints.
The training bank had zero matches on either exact screen against that
list or within the bank. The evaluation screens are pending. Paraphrases
and exposure during base pretraining remain possible.

## Four checkpoints per epoch

Each optimizer update covers four examples. The two epochs have different
precomputed orders. Columns count cumulative presentations except for
the unique column. A CPU-only Soup preflight compared all 4,480 collated
examples with the pinned orders, including response labels and padding,
without a forward pass or optimizer update.

| Step | Seen | Unique | Algebra | Counting | Geometry | Number theory | L2 | L3 | L4 | L5 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 140 | 560 | 560 | 140 | 140 | 140 | 140 | 140 | 196 | 140 | 84 |
| 280 | 1120 | 1120 | 280 | 280 | 280 | 280 | 280 | 392 | 280 | 168 |
| 420 | 1680 | 1680 | 420 | 420 | 420 | 420 | 420 | 588 | 420 | 252 |
| 560 | 2240 | 2240 | 560 | 560 | 560 | 560 | 560 | 784 | 560 | 336 |
| 700 | 2800 | 2240 | 700 | 700 | 700 | 700 | 700 | 980 | 700 | 420 |
| 840 | 3360 | 2240 | 840 | 840 | 840 | 840 | 840 | 1176 | 840 | 504 |
| 980 | 3920 | 2240 | 980 | 980 | 980 | 980 | 980 | 1372 | 980 | 588 |
| 1120 | 4480 | 2240 | 1120 | 1120 | 1120 | 1120 | 1120 | 1568 | 1120 | 672 |

There are **583,176 supervised tokens per epoch**
and 1,166,352 planned over both epochs, including one EOS per
example. The longest training sequence has 620 tokens including the
prompt. The model is Qwen2.5-Math-1.5B-Instruct at `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`
with a fresh rank-16 LoRA, learning rate 0.0001 and Soup 0.78.0. Only
device 0 of the free Kaggle T4 allocation can execute training.

## One blind comparison per stage

The earliest checkpoint tied for the most complete development proofs
advances only if it beats the base by at least four. Otherwise the locked
test stays closed. On the locked test, require eight additional complete
proofs, one-sided exact paired p ≤ 0.05, no level or topic dropping by
more than two, and no decline at levels 4 or 5. Review sessions share
a model family. All scores are unaided. External tools earn no credit.

## Commitments

| Private record | SHA-256 |
| --- | --- |
| Data manifest | `d9e9a3c23f5a39c822bcd79b3113c8b6abb2bc3acc4a479b3e5e80af1832282a` |
| Source and certificate audit | `8f80df573780957dc4a6842722da1a1bf6a0b871c2f15bac45f18d1f12dd7bcb` |
| Training statements and solutions | `0df8b97dbada052557987028b22596ac20e17113f820f68aa21eb903888c702a` |
| Epoch orders | `d922e80e0a340d9219f58f38be4185c989dfa81692a8ee3a18eb516bceb2a5e4` |
| Exclusions | `fc90660344c0e2af69db97d3579ce5614c14ae56afdabc12546743a2c8ed244f` |

## Run ledger

| Stage | Status | Evidence |
| --- | --- | --- |
| Training | Pending | No optimizer updates yet |
| Development | In preparation | Base and all eight checkpoints |
| Locked | Closed | Requires the development gate |
