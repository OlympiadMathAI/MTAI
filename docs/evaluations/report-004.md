# Report 004: Pilot 004 development comparison

**A small development gain; independent test results are pending.** The selected
`lr1e-4-step14` checkpoint completed **27/32 solutions**, compared with **26/32**
for the original base. Correct final answers were **28/32 versus 27/32**.
All three checkpoints tied; the prespecified rule selects the earliest one.
The model default remains unchanged.

These 32 questions were used to select the checkpoint. They are development
results, not an unbiased test estimate or evidence of broad olympiad accuracy.
The separate 32-question test was kept unopened during selection.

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

## Frozen decision and next test

Selection maximizes complete solutions, then correct answers, then prefers the
base and earlier checkpoints for ties. Step 14 wins the three-checkpoint tie.
Its frozen selection SHA-256 is
`d3d61e6ed256b1ed65fef20a697ea76957caf0a4d2048475b5c9df0e2c74b545`.

The [private saved locked-test run](https://www.kaggle.com/code/farrukhkhayitboev/mtai-pilot-004-locked-test?scriptVersionId=378537508)
is now running on free T4 compute: base versus this checkpoint once on the
separate 32-question test, using the same inference settings (**64 responses**).
Its bundle passed 94 preflight checks, 13 software tests and an independent
code-and-byte review before launch. Results are pending. Test results cannot trigger
checkpoint reselection. No model has been promoted. Unknown pretraining overlap,
assistant grading, small selected suites and changes in curriculum size and
distribution limit broader conclusions. Scores from different reports are not
directly comparable.

The [public result manifest](report-004-results.json) records aggregates and
evidence hashes. Full responses, initial and adjudicated grades, the private
identity map, adapters and exact completion timestamps remain in the local
`reports/` and `outputs/` archives under `D:\MTAI`.

[All reports](README.md) · [Report 003](report-003.md) · [Separate Lean demonstration](../formal-demo.md)
