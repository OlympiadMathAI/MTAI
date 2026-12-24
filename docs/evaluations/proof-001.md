# Proof 001 · Can Qwen produce more complete proofs?

The primary outcome is a complete, valid proof judged blind. The comparison uses
[Qwen2.5-Math-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct/tree/aafeb0fc6f22cbf0eaeed126eff8be45b0360a35)
and one fresh adapter. Run 001 remains the default.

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
| Training v2 | Completed | One pass, 29 optimizer updates, three checkpoints. Proof scores pending |
| Development v1 | Graded | 200 responses, 400 independent assessments and 33 adjudications. Step 20 selected |
| Locked v1 | Generated | 200 audited responses on 100 problems, including 32 level-5 problems. Blind grading pending |
| Decision | Pending | Retain Run 001 until all gates pass |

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
training loss was 2.003566. This measures the training objective. Proof
accuracy and the difference from the original base remain unknown.

The 52,395,708-byte download matched the worker's SHA-256. A separate
local audit checked archive integrity, step counts, the base revision,
LoRA settings and all 224 tensors per checkpoint. Each of the 112
B matrices at each checkpoint was nonzero. All tensors were finite.

| Update | Adapter weights SHA-256 |
| ---: | --- |
| 10 | `a67c1505af34b6697267f7924e6e06afb1e1d6f97f6b0ab1079d07131d585b3d` |
| 20 | `b13a4845454bdab42390000117d46856f4042af8b63cdb2420fc65635c4c1e52` |
| 29 | `6ef59c241a345906b168752eefac50c95bb71b64bc955dcff5f5305b58b6ab9f` |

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
text. All 200 enter review. Thirteen reached the 2,048-token limit and are
ineligible for complete-proof credit under the protocol.

The only model comparison in this experiment is unaided. Calculator,
finite-checker, exact completion and Lean outcomes stay separate.
