# Pilot 004 single-step Olympiad diagnostic

**Pilot 004 justified 0/8 deductions unaided and 0/8 with one hint.**
Every response reached the 256-token output limit. On this small practice
set, the result measures what the model could justify within that budget.
Many outputs stopped in the middle of a calculation. A [separate local
comparison](step-budget-001.md) found 1/8 unaided and 3/8 with one hint
when the model had up to 768 tokens.

| Condition | Justified | Incomplete | Incorrect | Unassessable | Hit limit |
|---|---:|---:|---:|---:|---:|
| Unaided | 0 | 5 | 3 | 0 | 8 |
| One hint | 0 | 7 | 1 | 0 | 8 |

On three questions the unaided argument was incorrect and the hinted one
was incomplete. On one question the reverse happened.
The remaining four pairs were incomplete in both conditions. Two independent
assistant reviewers agreed on all 16 grades with the conditions hidden.

The retained archive matched the Kaggle log. The audit checked the adapter,
frozen inputs, token IDs, decoded responses and record hashes for all 16
generations. The archive SHA-256 is
`3722da3bca69df5ae20bd06dfeaf0a24042bedd56bffe3abcabf8af819c644e5`.

The question is whether one short hint helps Pilot 004 justify a particular
deduction on a fresh practice problem. In the [earlier full-proof follow-up](olympiad-proof-dev-001.md#one-hint-follow-up),
the model completed 0/4 previously missed proofs under each condition. The new
experiment changes the problems, the requested work and the output budget.

## Comparison

Eight assistant-authored questions cover algebra, combinatorics, geometry and
number theory, two per topic. Ideas from a contributor’s Olympiad practice notes
informed their design. The questions, acceptable deductions and hints were
reviewed and frozen before inference.

Each question is assigned twice, for eight responses per condition. Both
generations start with a fresh conversation and the same system instruction and
question. The hinted condition appends one hint. Which condition appears first
alternates from one pair to the next. The model sees only its assigned messages.

Both conditions use the same `Qwen/Qwen2.5-Math-1.5B-Instruct` revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35` and Pilot 004 step-14 adapter.
Generation uses FP16, greedy decoding, one beam, seed 42 and a maximum of
256 new tokens per response.

## Scoring

One point requires the requested conclusion and a sound justification. A
correct alternative argument earns the same point. An unsupported answer, an
essential gap or a false assertion on which the deduction depends earns zero.
Reviewers grade the text produced even if it reaches the token limit.

Two independent assistant reviewers receive the bare question, its answer key,
the rubric and shuffled anonymous responses. The condition, hint and model
identity are hidden. Differences are adjudicated before the grades are joined
to conditions. An output can reveal its own approach.

The [preregistered protocol](https://github.com/OlympiadMathAI/MTAI/blob/cfef720/docs/evaluations/olympiad-step-dev-001.md)
counts justified deductions on the eight problems per condition. Complete
Olympiad proofs require a separate evaluation.

## Item screening and frozen records

The project checked the questions against 13,846 distinct prior training,
development and evaluation texts using normalized identities, lexical
fingerprints and five-token overlap. It checked the 12 reserved Olympiad items
using their existing fingerprints. No match was flagged. This screening does
not establish whether similar tasks appeared in model pretraining.

| Frozen file | SHA-256 |
|---|---|
| Problems, hints and answer key | `8ad1874202e810cbb9cc46ed3e458256ea11da7c9569ac8380c11bb040c59112` |
| Sixteen model prompts | `e18ba948bf2a52abb77d2f0384666b5b932fbd647a43e231db6178207f98d068` |
| Scoring rubric | `d563855e3d2ec827a25740a8a9c2a5435e4e2e1c54666a483d9b933ce6d5dca9` |

[Notebook builder](../../scripts/build_step_notebook.py) ·
[Inference runner](../../scripts/run_kaggle_steps.py) · [Evaluation reports](README.md)
