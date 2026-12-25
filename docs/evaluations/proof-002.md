# Proof 002 · Does more proof supervision help Qwen?

**Status · Training complete. Development scores pending.** Run 001 remains the default.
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
Independent reconstruction found zero matches on either screen against
the exclusion list or between the three new splits. Paraphrases and
exposure during base pretraining remain possible.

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

Four AI authors drafted 94 proposals apiece. A separate AI reviewer for each
topic checked all 376 questions and reference arguments. Reviewers excluded
18 items and the similarity screen excluded four others. The fixed ordering
selected 250 of the 354 eligible questions. A separate implementation
reproduced every assignment. The 104 surplus questions are outside this trial.

| Panel | L2 | L3 | L4 | L5 | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 25 | 35 | 25 | 15 | 100 |
| Locked | 30 | 45 | 45 | 30 | 150 |

The training bundle contains neither panel nor its reference material.

The earliest checkpoint tied for the most complete development proofs
advances only if it beats the base by at least four. Otherwise the locked
test stays closed. On the locked test, require eight additional complete
proofs, one-sided exact paired p ≤ 0.05, no level or topic dropping by
more than two, and no decline at levels 4 or 5. Review sessions share
a model family. All scores are unaided. External tools earn no credit.

## Commitments

| Private record | SHA-256 |
| --- | --- |
| Registration | `ccc8e3a50cd562431b4897b200eab639fc509568836cfe13ddc46484bde0b009` |
| Data manifest | `d9e9a3c23f5a39c822bcd79b3113c8b6abb2bc3acc4a479b3e5e80af1832282a` |
| Source and certificate audit | `8f80df573780957dc4a6842722da1a1bf6a0b871c2f15bac45f18d1f12dd7bcb` |
| Training statements and solutions | `0df8b97dbada052557987028b22596ac20e17113f820f68aa21eb903888c702a` |
| Epoch orders | `d922e80e0a340d9219f58f38be4185c989dfa81692a8ee3a18eb516bceb2a5e4` |
| Exclusions | `fc90660344c0e2af69db97d3579ce5614c14ae56afdabc12546743a2c8ed244f` |
| Evaluation admission | `3d8e614d1d3989e5626f363708aac59222f7263ab30b0ad5a02fffa3a4bc996d` |
| Development prompts | `a203735bbb78fd704e6054592c0bea902d7c333bc1be3103144ef86b03eab28d` |
| Locked prompts | `ed1a6b0223e5e6a62a296e5115f9e62daef72492ab27b469c64376a211b2138b` |

The private training plan has SHA-256
`a02b6ecd151fa77d23b0bf32627a11665314b71a34683c57d60721d739bccaa8`.
The notebook has SHA-256
`5e0ca181aeafd04a2575dc50f7b94bbf4b5f06619683a40e417e6b9edbea7b8e`.

## Run ledger

| Stage | Status | Evidence |
| --- | --- | --- |
| Training | Complete | 1,120 updates and eight distinct exports |
| Development | Awaiting grades | 900 responses in 885 blind groups |
| Locked | Sealed | Requires the development gate |

## Training audit

The single private Kaggle job finished in 1,797.7 seconds. The trainer
checked all 4,480 batches against the scheduled rows and masks. All 1,120
optimizer steps advanced the scheduler. The downloaded 139,740,099-byte
archive matched the worker digest. The local audit checked the plan, base
revision, eight distinct weight files and all 224 FP32 tensors per checkpoint.
Each adapter contained 4,358,144 finite parameters, with nonzero entries
in all 112 B projections.

Mean training loss was 0.637409. Each row below averages the preceding 140
updates. Loss measures fit to the training examples. Complete proofs,
correct conclusions, style and paired wins and losses against the base
remain unmeasured at this milestone.

| Step | Mean loss for the quarter | Adapter weights SHA-256 |
| ---: | ---: | --- |
| 140 | 1.7403 | `2726fa0d0132a40c2fed5cd9302f77fd126269bd57c48bf568c7a30f2f9bac89` |
| 280 | 1.1498 | `86679ca38f388be0744c1ff076366dcb7fa675a7745486227db4c7afa509b7c9` |
| 420 | 0.7165 | `a48c634bb27d304789b404503e9a23ae14129c0c5927a2b6689ca7df6eaf2418` |
| 560 | 0.4725 | `f07588bc7473d6ec2cf37341bc5a035c5b85f384b2ff20864d8ae27ec4cb04e4` |
| 700 | 0.3190 | `534d1050faf05a74199041a0cad5c2c764595d64640477a2b7b02bfb4295b3dc` |
| 840 | 0.2635 | `220fa76d67991c66278afc1dcc10c1578b3d55c2fa354ccc84df4332dcfa3937` |
| 980 | 0.2199 | `32449b0fe8def2a09cc2a2667bb029db6f2bde5d4c89c50fb1a6c5383c7ebc3c` |
| 1120 | 0.2178 | `7189301c48acd1dea0da3f2b99c3bd278aca2d3261c180e684425478f2e08f5d` |

| Record | SHA-256 |
| --- | --- |
| Training archive | `62baf2ebd339063724ec0813ea970c9fce72efbc19a9913948adda74f849044d` |
| Local audit | `910e19264f3d9dcfa20ad21f1fcd557d2e3d59909909625ce8ac95219290df4e` |
| Development plan | `29911503862aa49debde72625643c4611285adf919d964818be97666007b0186` |
| Development notebook | `6f946b64cc2130ff855e9ababd22a7bf0815c3ea0b5a795053cc12143b8af15e` |

The development package contains 100 prompts with no answers or locked
items. It requires the original archive and all eight checkpoint digests.

## Development generation

The single development run finished in 5,267.9 seconds. All nine arms
produced one response to each of the 100 prompts. The local audit matched
the notebook plan, input hashes, token sequences, stop flags and decoded
texts. Generation used greedy decoding and a 2,048-token limit with no tools.

Grouping identical responses to the same question left 885 anonymous
groups, including 32 at the length limit. No identical responses differed
in stop status. The 15 repeat occurrences share their group's grades. The
reviewers see neither the arm nor the group size. Grades freeze before
the identities are joined.

| Record | SHA-256 |
| --- | --- |
| Development archive | `9b9051af41e221571763c244197102164000c5f344492f7659235c7465e2f895` |
| Anonymous grading packet | `0d10aebdffb9ddb72f0d996ada79599bf0510cec7da08db8da5980e1941dcfa8` |
