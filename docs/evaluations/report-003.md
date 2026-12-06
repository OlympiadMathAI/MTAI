# Report 003: Pilot 003 development and locked test

**The development gain was not confirmed on the locked test.** The selected
`lr1e-4-step12` checkpoint completed **27/32 solutions**, compared with **28/32**
for the original base. Both gave **29/32 correct final answers**. The candidate
remains an experimental adapter; this result does not promote it to the default
model or trigger selection of another checkpoint.

Selection was frozen using 24 development questions before any locked-test
generations. The base and selected candidate were then compared once on the
separate 32-question test with identical inference settings. These are
assistant-reviewed mathematical responses, not human certification or Lean
verification.

## Locked-test results

All denominators remain 32. A correct final answer does not establish a complete,
valid solution; incorrect, incomplete and unassessable solutions receive no
complete-solution credit.

| Variant | Complete solutions | Correct final answers | Incomplete solutions | Unassessable answers |
|---|---:|---:|---:|---:|
| Base | **28/32 (87.5%)** | 29/32 (90.6%) | 0 | 0 |
| Selected `lr1e-4-step12` | **27/32 (84.4%)** | 29/32 (90.6%) | 2 | 0 |

Paired against the base, the candidate gains one correct final answer and loses
one; it gains one complete solution and loses two. Equal answer totals therefore
do not mean both models solved exactly the same questions.

| Harder subset: 12 level-4/5 questions | Complete solutions | Correct final answers |
|---|---:|---:|
| Base | 9/12 | 10/12 |
| Selected `lr1e-4-step12` | 8/12 | 9/12 |

The [private Kaggle saved run](https://www.kaggle.com/code/farrukhkhayitboev/mtai-pilot-003-locked-test?scriptVersionId=378344763)
completed on the free T4 in 1,400 seconds, retaining all 64 responses. Its archive
passed **701/701 integrity and execution checks**, including the frozen selection,
checkpoint, question set, prompt tokens and response records. Those checks
establish artifact consistency, not mathematical correctness.

Two assistant reviewers read all 64 full responses with model identities hidden.
They checked final answers and complete reasoning separately. A second blinded
review covered all 24 responses on the 12 harder questions plus four additional
flagged responses. All 28 agreed on both grades; no adjudication was needed.
Reviewers checked the references and did not execute model-written code.
Agreement between assistant reviews is not a guarantee of correctness.

On one sixth-root question, both responses state an explicit primitive sixth
root and leave minimality implicit. This was accepted as immediate standard
mathematics. Requiring a separate minimality statement would reduce each model's
complete-solution count by one, to 27/32 for base and 26/32 for the candidate,
leaving the difference unchanged.

## Training and development comparison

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

## Development mathematical review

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

The 24 development questions were used to choose among checkpoints, so the
selected development score is not an unbiased test result. The separate locked
test did not confirm that gain: final-answer accuracy tied and the candidate
completed one fewer solution. Its 32 questions, including the 12 harder items,
are a small selected suite. Unknown pretraining overlap and the tractable reviewed
subset limit broader conclusions; this does not establish a general performance
difference or broad olympiad ability.

The suite differs from Reports 001 and 002; headline percentages should not be
compared across them. The pilot also cannot isolate the effects of data cleaning,
data size and distribution relative to Run 002. No checkpoint was reselected from
the test scores, and no model was promoted.

The frozen selection SHA-256 is
`c0afad4e7316e4f1f29d3be35e3b9530fbd1f0ba71be63ebd5ebe9fb43214ccf`.
The [public result manifest](report-003-results.json) records development and
locked-test aggregates, checkpoint identities and evidence hashes. Full questions,
raw responses, individual grades, private blinding maps and completion timestamps
remain in the local `reports/` and `outputs/` archives. Development and locked-test
evidence are retained separately.

[All evaluation reports](README.md) · [Report 002](report-002.md)
