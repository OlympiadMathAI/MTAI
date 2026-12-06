# Report 004: Pilot 004 development and locked-test comparison

**Step 14 improves on the separate 32-question test.** It completed **26/32
solutions (81.25%)**, versus **23/32 (71.88%)** for the original base. Correct
final answers were **27/32 versus 23/32**. The checkpoint gains three complete
solutions and loses none on this test. It remains experimental; the default model
is unchanged.

Checkpoint selection was frozen using development results before the separate
test was opened. No checkpoint was reselected after testing. This small,
assistant-graded comparison does not establish broad olympiad accuracy.

## Separate locked-test results

| Metric | Original base | Selected step 14 |
|---|---:|---:|
| Complete solutions | 23/32 (71.88%) | **26/32 (81.25%)** |
| Correct final answers | 23/32 (71.88%) | **27/32 (84.38%)** |
| Complete solutions on 13 level-4/5 questions | 7/13 | **8/13** |
| Correct answers on those 13 questions | 7/13 | **9/13** |

The paired comparison gains **three complete solutions and four correct
answers**, with **zero losses** in either metric. The complete-solution gains
concern an inverse-trigonometric range, a weighted mean and a complex rotation.
The extra answer-only gain gives the right interval without establishing its
lower bound or full attainability. Correct answers alone do not demonstrate
valid reasoning.

Every question remains in each denominator. Each variant produced one response
with no final angle: its answer is unassessable and earns zero credit; its
reasoning also contains errors. The remaining non-correct solutions are graded
incorrect, with no incomplete or unassessable solution grades. Both variants
ended 31 responses at EOS and one at the 1,536-token limit.

Two blinded assistant reviewers read all **64 full responses**. A second review
covered **35**: all 26 responses on the harder subset and nine additional
responses, including every primary flag. It agreed on 34; a third blinded
reviewer adjudicated the remaining response. The disagreement was whether its
unsupported lower-bound argument was incorrect or incomplete. Adjudication
retained the primary incorrect grade; neither classification awards solution
credit. All judgments were frozen before the identity join. These are assistant
judgments, not human certification or Lean verification.

The [private saved test run](https://www.kaggle.com/code/farrukhkhayitboev/mtai-pilot-004-locked-test?scriptVersionId=378537508)
completed in **1,505.9 seconds** on free Kaggle T4 compute. The result archive is
16,138,668 bytes with 27 members; it matched the hosted checksum and passed
**718/718 integrity checks**, including the frozen test inputs, step-14 adapter,
question-only prompts, token decoding and all 64 response chains. The model,
revision, FP16 precision, greedy decoding, seed 42 and 1,536-token budget match
the development comparison. No training, Gemini calls or local model inference
were performed during this test.

A separate grade-consistency audit passed **713/713 checks**, reproducing the
blinded assignment, frozen judgments, final identity join, scores and paired
comparison from retained evidence. These checks establish record consistency,
not mathematical certification.

## Development results

| Variant | Complete solutions | Correct final answers |
|---|---:|---:|
| Original base | 26/32 (81.25%) | 27/32 (84.38%) |
| **Step 14 — selected** | **27/32 (84.38%)** | **28/32 (87.50%)** |
| Step 27 | 27/32 (84.38%) | 28/32 (87.50%) |
| Step 40 | 27/32 (84.38%) | 28/32 (87.50%) |

Against the base, each checkpoint gains two complete solutions and loses one;
it also gains two correct answers and loses one. The gained question sets differ
between the two metrics. Every response remains in the denominator. There were
no unassessable answers or incomplete-solution grades; the remaining solutions
were graded incorrect.

| Subset: 11 questions labeled level 4 or 5 | Complete solutions | Correct answers |
|---|---:|---:|
| Original base | **8/11** | 8/11 |
| Each checkpoint | **7/11** | 8/11 |

The overall gain does not extend to this subset under the primary rubric.
Difficulty labels come from the dataset and include some elementary questions;
they do not establish olympiad difficulty. Topic coverage is uneven.

## Training and execution

The experiment starts a fresh adapter from **`Qwen/Qwen2.5-Math-1.5B-Instruct`**,
revision `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. It does not continue a previous
adapter. See the [frozen training protocol](../training-pilot-004.md).

| Setting | Executed |
|---|---|
| Curriculum | 350 reviewed NuminaMath conversations: 100 cases, 100 bounds, 100 counting, 50 general |
| Effective split | 315 optimizer examples; 35 internal validation |
| Training | Soup 0.78.0; LoRA rank 16; one epoch; 40 steps; learning rate 0.0001 |
| Training representation | NF4 base with FP16 computation; assistant-only supervision |
| Checkpoints | Steps 14, 27 and 40 |
| Development generation | Base plus three checkpoints; 32 questions each; FP16, greedy, 1,536 new tokens |
| Compute | Free Kaggle T4 x2 allocation; device 0 only |
| Runtime | 226.25 seconds for optimizer training; 3,574.1 seconds for the full hosted workflow |

All 128 generations were retained: 126 ended at EOS and two reached the token
limit, one each at steps 27 and 40. A token-limit ending alone does not determine
mathematical correctness. No Gemini calls or local model inference were used.

The [private saved training run](https://www.kaggle.com/code/farrukhkhayitboev/mtai-pilot-004-targeted-training?scriptVersionId=378506970)
produced a 73,868,029-byte archive. Its independent audit passed **1,943/1,943
integrity checks**, covering 93 members, the frozen inputs, all 350 actual
supervision records, training completion, distinct checkpoints, and all prompt,
token and response chains. A separate grade-consistency audit passed **1,289/1,289**
checks of response bindings, blinded assignments, frozen grades, aggregates and
selection. These integrity checks are separate from mathematical grading.

## Mathematical review and ambiguity

Three assistant reviewers read all 128 full responses with model identities
hidden, grading answers and complete reasoning separately. A second blinded review
covered **61 responses**: all 44 on the harder subset and 17 additional responses,
including every primary flag. It initially agreed on 58; the three disagreements
received a third blinded adjudication. Anonymous grades were frozen before model
identities were joined. No model-written code was executed. These are assistant
judgments, not human certification or Lean verification.

The disputed responses all concern one hyperbola question. They give the correct
answer but infer horizontal orientation from asymptote slopes alone; the later
point substitution does not explicitly repair that inference. The adjudicator
retained the primary **incorrect-solution** grade for all three checkpoints.
A more permissive reading accepts the supplied point as an immediate missing
justification. That would add one complete solution to every checkpoint:
**28/32 overall and 8/11 on the harder subset**. Base scores and checkpoint
selection would stay unchanged. This grading sensitivity limits the harder-subset
comparison.

Some responses contain a complete valid argument followed by erroneous redundant
code. They receive reasoning credit only where the original argument remains
complete and the conclusion clear. A response that explicitly abandons correct
domain endpoints for false ones receives no complete-solution credit even though
its final sum happens to be correct.

## Frozen decision and interpretation

Selection maximizes complete solutions, then correct answers, then prefers the
base and earlier checkpoints for ties. Step 14 wins the three-checkpoint tie.
Its frozen selection SHA-256 is
`d3d61e6ed256b1ed65fef20a697ea76957caf0a4d2048475b5c9df0e2c74b545`.

The separate test supports an improvement on these 32 questions, including a
one-solution gain on its 13 harder items. Development had a one-solution loss on
its different 11-question harder subset under the primary rubric. Those small,
different subsets cannot establish a reliable improvement across harder math.

The test bundle passed 94 preflight checks, 13 software tests and an independent
code-and-byte review before launch. Test results did not trigger checkpoint
reselection, and no model has been promoted. Unknown pretraining overlap,
assistant grading, small selected suites and changes in curriculum size and
distribution limit broader conclusions. Scores from different reports are not
directly comparable. A broader fresh evaluation is needed before treating this
checkpoint as the default; these now-exposed questions must not serve as a fresh
test for future tuning.

The [public result manifest](report-004-results.json) records aggregates and
evidence hashes. Full responses, initial and adjudicated grades, the private
identity map, adapters and exact completion timestamps remain in the local
`reports/` and `outputs/` archives under `D:\MTAI`.

[All reports](README.md) · [Report 003](report-003.md) · [Separate Lean demonstration](../formal-demo.md)
