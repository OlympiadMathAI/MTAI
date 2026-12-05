# Report 003: Pilot 003 development comparison

**Development review complete; locked test pending.** The selected checkpoint is
`lr1e-4-step12`, with **16/24 complete solutions** and **19/24 correct final
answers**, compared with **14/24** and **17/24** for the original base. This is a
checkpoint-selection result on development questions. It does not establish
general improvement or promote the adapter to the default model.

The separate 32-question locked test is running in a
[private Kaggle saved run](https://www.kaggle.com/code/farrukhkhayitboev/mtai-pilot-003-locked-test?scriptVersionId=378344763)
on the free T4. The candidate and base are compared once under identical
inference settings, producing 64 responses for separate mathematical review.
The selection was frozen before any locked-test generations; test results
are not available yet.

## Comparison and execution

Both training arms started independently from
`Qwen/Qwen2.5-Math-1.5B-Instruct`, revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. They used the same reviewed data,
ordering, initialization and seed; peak learning rate was the planned difference.

| Setting | Executed comparison |
|---|---|
| Training | Soup 0.78.0; LoRA rank 16; one epoch per arm |
| Learning rates | 0.0001 and 0.00003 |
| Training-side data | 160 reviewed conversations: 144 optimizer examples and 16 internal validation examples |
| Checkpoints | Steps 6, 12 and 18 from each arm; both arms completed 18 steps |
| Development set | 24 separate MATH-500 questions; base plus six checkpoints; 168 responses |
| Generation | Identical question-only prompt; FP16 weights; greedy decoding; 1,536 new tokens |
| Compute | Free Kaggle T4 x2 option, using only device 0; observed hosted runtime 5,162.4 seconds |

The downloaded result archive passed **2,051/2,051 integrity and execution
checks**, including retained artifact identity, training completion, exact prompt
tokenization and response decoding. These checks are separate from mathematical grading.
See the [training protocol](../training-pilot-003.md) for data selection,
supervision checks and runtime details.

## Development scores

All denominators remain 24. Unassessable answers receive no correctness credit.
A correct answer alone does not establish a complete mathematical solution.

| Variant | Complete solutions | Correct final answers | Incomplete solutions | Unassessable answers |
|---|---:|---:|---:|---:|
| Base | 14/24 | 17/24 | 1 | 0 |
| `lr3e-5-step6` | 15/24 | 17/24 | 1 | 1 |
| `lr3e-5-step12` | 14/24 | 16/24 | 1 | 1 |
| `lr3e-5-step18` | 14/24 | 16/24 | 1 | 1 |
| `lr1e-4-step6` | 15/24 | 18/24 | 1 | 0 |
| **`lr1e-4-step12` — selected** | **16/24** | **19/24** | 1 | 0 |
| `lr1e-4-step18` | 16/24 | 19/24 | 1 | 0 |

Selection follows the prespecified order: complete solutions, correct final
answers, then base preference, lower learning rate and earlier checkpoint.
Steps 12 and 18 at learning rate 0.0001 tie on both scores, so step 12 wins the
earlier-checkpoint tie-break.

Paired against the base, the selected checkpoint gains two complete solutions
and loses none; it also gains two correct answers and loses none. The two sets
of gains are not identical. These are development-set changes, not independent
test estimates.

## Mathematical review

Three assistant reviewers read all 168 full responses with model identities
hidden. They graded final-answer correctness and complete-solution validity
separately, checked the supplied references and did not execute model-written
code. This is assistant review, not human certification or Lean verification.

An independent second review covered 59 responses: all 49 responses on the seven
harder questions, all seven responses on the cube-root item, and three additional
flagged responses. It agreed with the primary answer and solution grades on all
59; no grade-changing adjudication was needed. Agreement between assistant
reviews is not a guarantee of correctness.

All seven responses to the circle-intersection item establish an upper bound but
omit attainability, so each receives a correct answer and an incomplete solution.
Crediting that omission would add one complete solution to every variant and
leave the ranking and selection unchanged. Some correct final answers elsewhere
have invalid reasoning; the two metrics intentionally retain that distinction.

## Limits and retained evidence

The 24 questions were used to choose among checkpoints, so the selected score is
not an unbiased test result. The suite differs from Reports 001 and 002; headline
percentages should not be compared across them. The tractable reviewed subset,
small sample and unknown pretraining overlap limit broader conclusions. The
pilot also cannot isolate the effects of data cleaning, data size and distribution
relative to Run 002.

The frozen selection SHA-256 is
`c0afad4e7316e4f1f29d3be35e3b9530fbd1f0ba71be63ebd5ebe9fb43214ccf`.
The [public result manifest](report-003-results.json) records aggregate scores,
checkpoint identities and evidence hashes. Full questions, raw responses,
individual grades, the private blinding map, and completion dates/timestamps
remain in the local archive under `reports/pilot-003-20261205/` and
`outputs/pilot003-result-review-20261205/`.

[All evaluation reports](README.md) · [Report 002](report-002.md)
