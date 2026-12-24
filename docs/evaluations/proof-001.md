# Proof 001 · Can Qwen produce more complete proofs?

The primary outcome is a complete, valid proof judged blind. The comparison uses
[Qwen2.5-Math-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct/tree/aafeb0fc6f22cbf0eaeed126eff8be45b0360a35)
and one fresh adapter. **Run 001 remains the default.** The selected
checkpoint earned **3/100 complete proofs** against **2/100** for the
base. It failed both the minimum gain and the paired significance test.
[Locked results and limitations](#locked-results) · [All paired counts](proof-001-locked-aggregate.json)

[Preregistered rules](proof-001-protocol.md) · [Admission checks](../../mtai/proof_data.py) ·
[Blind scoring and decision](../../mtai/proof_trial.py) · [Soup training](../../scripts/proof001_soup.py) ·
[Unaided inference](../../scripts/proof001_generate.py)

## Why change the data?

The earlier Pilot 004 optimizer split contained 315 word problems and no
proof-labelled questions. Its answer gain on Report 005 came with a level-5
drop from 22/40 to 19/40. Neither the original base nor Pilot 004 produced
a complete proof on the earlier 12-question Olympiad panel. That panel is
excluded here. Its score is historical context only.

## Proof admission

Two separate AI reviewers judged each prompt and all 456 solution steps.
One reviewer flagged an ambiguity in a permutation argument and a missed
isosceles case. Either rejection was sufficient. The similarity screen
removed two further candidates. This left 438 steps in 116 proofs.

| Topic | Proposed | Review exclusions | Similarity exclusions | Admitted |
| --- | ---: | ---: | ---: | ---: |
| Algebra | 30 | 0 | 1 | 29 |
| Combinatorics | 30 | 1 | 0 | 29 |
| Synthetic geometry | 30 | 1 | 0 | 29 |
| Number theory | 30 | 0 | 1 | 29 |
| Total | 120 | 2 | 2 | 116 |

The historical manifest contains 19,379 normalized questions and 19,339
lexical fingerprints. It covers the frozen suites, the 25-entry Olympiad
register and the 12 reserved questions. All 14 previously hash-only exclusions
were recovered by matching the original cached dataset. No admitted question
matched either exact screen. Reworded problems and shared reviewer mistakes
remain possible.

The local Soup setup checked 22,052 supervised tokens, including 116 ends of
sequence. The longest complete example used 572 tokens. The setup changed no
weights. The proposed rank-16 adapter exposes 4,358,144 trainable parameters.

## Frozen evaluation

The evaluation bank contained 204 new proposals. Reviewers excluded 25 for
overlap or topic mismatch. Four triggered the automated similarity screen,
one of them already excluded by review. Of 176 eligible problems, the
fixed allocation selected 50 for development and 100 for the locked test.
The remaining 26 are outside this trial. A second implementation checked
all 266 admitted training and evaluation statements against the archive
and each other. It found zero normalized or lexical matches.

| Private artifact | SHA-256 commitment |
| --- | --- |
| Registration | `41bda58c5bf73ddb3fde487952d19985e817f4215119b1e640290048d06fc76e` |
| Historical exclusions | `f66877a1f0f01b36dce742071647e304f4db3ac38cf395f7f926735c0334381f` |
| Training curriculum | `ef57550b19737c25ac1cc028d23e93a9a7fc71d88a93f5a5926da80d5f725d48` |
| Development prompts | `16d3bb164c12b6489df6f133b060cbca33424dfd2a3c7e7fd9061082c8d3223c` |
| Locked prompts | `23a57ab3141adcdcf487dbed06d3f9ed0bfab7aa5b23aefe73d1b81c6fcae9cb` |

## Run ledger

| Stage | Status | Evidence or next action |
| --- | --- | --- |
| Training v1 | Setup failed | 0 optimizer updates, 0 checkpoints and no comparison with the base |
| Training v2 | Completed | One pass, 29 optimizer updates, checkpoints at 10, 20 and 29 |
| Development v1 | Graded | 200 responses, 400 independent assessments and 33 adjudications. Step 20 selected |
| Locked v1 | Graded | 200 responses, 400 independent assessments, 12 adjudications |
| Decision | Closed | Gain of one proof, paired p = 0.50. No promotion or further training |

### Training v1 · Setup failure and runtime correction

The T4 worker reported the registered input digest and device 0. At 119.5
seconds the job ended in failure. Soup was constructing an Arrow dataset
when the dataset fingerprinting code raised a Python pickling error for
`MonthDayNano`. The traceback ends inside trainer setup before the call
to train. No optimizer update or evaluation took place. There is no
accuracy result for this attempt.

The Kaggle wrapper I prepared installed dependencies into a temporary
`packages` directory. A local check with the same synthetic row, PyArrow
24.0.0, Datasets 5.2.0 and dill 0.4.1 reproduced the error with that
module path. With `site-packages` the same row round-tripped successfully.
The correction changes that directory name alone. A byte comparison
confirmed that the embedded bundle and the entire remainder of the
notebook are unchanged. The original registration stays on record.

| Runtime commitment | SHA-256 |
| --- | --- |
| Original training notebook | `603c004dea87cf18d26079293505488b7fde17484e83c7281842f3ebf460d610` |
| Corrected training notebook | `684e9c810633062c6d786771603544d394ad3d207d45dd102f3149f84b323b95` |
| Runtime addendum | `d601282fee5c6cde55912ee1f7dacb7b757eedd6e84d7b5ee746b9d58c134cda` |
| Unchanged training plan | `9523ebe2048dfab4ca742b321d6464f24d2889c7c6e308284f7b261a722b9ced` |

### Training v2 · One pass completed

The corrected private worker completed all 29 optimizer updates on one
visible Tesla T4. The input sequence and supervision hashes matched the
preflight, with 22,052 supervised tokens across 116 proofs. The reported
training loss was 2.003566. This measures the training objective. The
blind comparisons below assess proof quality.

The 52,395,708-byte download matched the worker's SHA-256. A separate
local audit checked archive integrity, step counts, the base revision,
LoRA settings and all 224 tensors per checkpoint. Each of the 112
B matrices at each checkpoint was nonzero. All tensors were finite.

| Update | Adapter weights SHA-256 |
| ---: | --- |
| 10 | `a67c1505af34b6697267f7924e6e06afb1e1d6f97f6b0ab1079d07131d585b3d` |
| 20 | `b13a4845454bdab42390000117d46856f4042af8b63cdb2420fc65635c4c1e52` |
| 29 | `6ef59c241a345906b168752eefac50c95bb71b64bc955dcff5f5305b58b6ab9f` |

### What each checkpoint had seen

The training worker checked each batch against the ordered curriculum and
recorded a checkpoint every time the optimizer reached a scheduled step.
With four proofs per update, the frozen order gives the following cumulative
exposure. The ordered IDs match the hash saved in the training archive.

| Step | Proofs seen | Level 2 | Level 3 | Level 4 | Level 5 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 40 | 25 | 15 | 0 | 0 |
| **20** | **80** | **25** | **40** | **15** | **0** |
| 29 | 116 | 25 | 40 | 32 | 19 |

The first level-5 proof was row 98. The selected adapter had seen 21
algebra, 19 combinatorics, 20 geometry and 20 number theory examples,
all at levels 2–4. Only step 29 saw the hardest part of the curriculum.
It tied step 20 on both development criteria. Its locked performance is
unknown and the protocol rules out testing it on this panel.

### Development v1 · Generation

The original base and all three checkpoints each produced 50 responses.
The independent import check matched all 200 token sequences to their
decoded text and all prompt hashes to the frozen panel. Four responses
reached the generation limit. They cannot earn complete-proof credit.
All responses received separate anonymous judgments, including repeats.

### Development v1 · Selection committed before the locked test

| Arm | Correct conclusion / 50 | Complete proof / 50 | Style / 50 | Complete at level 5 / 14 |
| --- | ---: | ---: | ---: | ---: |
| Original base | 29 | 2 | 10 | 0 |
| Step 10 | 30 | 1 | 8 | 0 |
| **Step 20** | **29** | **2** | **10** | **0** |
| Step 29 | 28 | 2 | 9 | 0 |

Steps 20 and 29 produced complete proofs on the same two problems as the
base, one in algebra and one in number theory. Step 10 lost the number
theory proof. All arms scored zero complete proofs in geometry and
combinatorics and at levels 4 and 5. Since steps 20 and 29 tied on both
selection counts, the earlier checkpoint enters the locked comparison.
This selection provides no evidence of improvement.

The two blind judgments agreed on 200/200 completeness grades, 191/200
conclusion grades and 176/200 style grades before adjudication. A separate
blind adjudicator ruled on all 33 disputed responses. Two of 44 groups
of identical responses to the same problem received different final style
grades. Conclusion and completeness were consistent across all repeats.
The review sessions used the same underlying AI model family.

- [Paired development counts by arm, level and topic](proof-001-dev-aggregate.json)
- Selected step 20 weights SHA-256 `b13a4845454bdab42390000117d46856f4042af8b63cdb2420fc65635c4c1e52`
- Selection receipt SHA-256 `214fe5072ea9149319934e8788c42aeada9a741aa8262d883a638e2c1be63b84`

### Locked v1 · Generation

The original base and step 20 each answered all 100 problems once. The
archive matched the worker's SHA-256. A local audit checked the locked plan,
question order, prompt hashes, stop conditions and decoded text against the
saved tokens for every response. Of 200 anonymous responses, 188 had distinct
text. All 200 received two reviews. Thirteen reached the 2,048-token limit and are
ineligible for complete-proof credit under the protocol.

## Locked results

Each model had one unaided attempt per problem. A win means only step 20
earned the point. A loss means only the base did.

| Metric | Base / 100 | Step 20 / 100 | Change | Wins | Losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Complete valid proof** | **2** | **3** | **+1** | **2** | **1** |
| Correct conclusion | 60 | 58 | −2 | 8 | 10 |
| Style | 25 | 30 | +5 | 10 | 5 |

One problem earned proof credit for both models and 96 earned it for
neither. From the three discordant pairs, the one-sided exact probability
of at least two wins under the null is 4/8 = **0.50**. Promotion required
a gain of at least five and p ≤ 0.05. The level-5 condition passed only
because neither model earned any proof credit there, including in each
of the four topics.

### By level and topic

Each arrow goes from the original base to step 20. The last column counts
paired changes on the primary metric. Level and topic are two views of
the same problems. The [full table](proof-001-locked-aggregate.json)
includes the 16 topic-by-level cells and all three metrics.

| Group | Problems | Complete proofs | Correct conclusions | Style | Proof wins / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Level 2 | 12 | 0 → 1 | 10 → 9 | 6 → 7 | 1 / 0 |
| Level 3 | 24 | 2 → 2 | 15 → 15 | 6 → 9 | 1 / 1 |
| Level 4 | 32 | 0 → 0 | 17 → 15 | 7 → 8 | 0 / 0 |
| Level 5 | 32 | 0 → 0 | 18 → 19 | 6 → 6 | 0 / 0 |
| Algebra | 25 | 2 → 2 | 11 → 11 | 11 → 11 | 1 / 1 |
| Combinatorics | 25 | 0 → 0 | 17 → 15 | 4 → 5 | 0 / 0 |
| Synthetic geometry | 25 | 0 → 0 | 13 → 12 | 2 → 3 | 0 / 0 |
| Number theory | 25 | 0 → 1 | 19 → 20 | 8 → 11 | 1 / 0 |

Step 20 gained a level-2 algebra proof through consistent coefficient
comparison and a level-3 number theory proof by covering a full period
of residues. Correct conclusions fell in combinatorics and geometry,
and at levels 2 and 4. A proof prompt can itself state the target, so a
correct conclusion alone is weak evidence of reasoning.

### A grading discrepancy

Two independent blind AI judgments agreed on all 200 proof grades, 197
conclusions and 191 style grades. A separate blind reviewer adjudicated
the 12 disagreements. These sessions shared a model family and may share
errors. The scores are judgments of English proofs.

Twelve pairs had identical text. One received inconsistent proof credit
across its two anonymous appearances. Both reviewers on one copy accepted
an implicit discriminant check. Both on the other required an explicit
argument for distinct real roots. Each pair of reviewers agreed internally,
so the discrepancy surfaced only in the duplicate audit. This accounts for
the sole recorded proof loss, in level-3 algebra. The outputs were identical.

The registered scores stand. As a sensitivity check, either consistent
grade on that pair would leave two wins and zero losses, a gain of two
with p = 0.25. The decision would still fail both thresholds.

### Why the adapter stayed experimental

The adapter reached 58 correct conclusions but supplied a complete proof
for only three. Of the other 55, **54 ended before the length limit**.
Six adapter responses and seven base responses hit that limit. In each
arm, 91 incomplete proofs ended without reaching the cap. The cap cannot
explain those 91 failures.

All 19 level-5 responses from step 20 that earned conclusion credit
ended below the limit. We read the stored reviewer reasons for all 19.
The examples below describe gaps within that subset. The counts refer
to responses, and a response could contain several gaps.

| Topic | Correct conclusions without a proof / 8 | Gaps in the reasoning |
| --- | ---: | --- |
| Algebra | 2 | An induction used the wrong parity. Checking one proposed solution left uniqueness open. |
| Combinatorics | 5 | A bipartition conflicted with an odd cycle. An upper bound was used to claim existence. An induction omitted the converse. |
| Synthetic geometry | 4 | The argument assumed a center or a cyclic configuration without establishing it. Closedness alone was used to infer tangency. |
| Number theory | 8 | Multiplicativity was applied without coprimality. A congruence was treated as equality. A pointwise choice was used where one uniform choice was required. |

This experiment identifies a failure to justify critical inferences.
The curriculum order limited the selected checkpoint's exposure to hard
proofs, but even step 29 earned 0/14 at level 5 on development. One
training pass at one model size cannot distinguish the effects of training
volume, ordering, model capacity or shared reviewer errors.

**Decision · Retain Run 001 and retire this panel.** No second checkpoint
was tested on these problems. No follow-up adapter was launched.

- Decision SHA-256 `c210d9ef547d799305a4c63e384e9f324f11074c1b8855f5878c78ee4d09b077`
- [Aggregate results](proof-001-locked-aggregate.json) SHA-256 `166ac98b1eb03b1f0291c6d44a802161948d6d794d57861867a6c083c7b39737`

The only model comparison in this experiment is unaided. Calculator,
finite-checker, exact completion and Lean outcomes stay separate.
