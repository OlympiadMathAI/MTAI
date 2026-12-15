# Can an exact reward distinguish Qwen's attempts?

**Only 5 of 40 questions produced both correct and incorrect attempts.**
Pilot 004 earned 12 points across 320 attempts. All 12 came from ordered
factor pairs, and one question accounted for six of them. We are holding
off on reinforcement learning across the three tasks. On the other 35
questions the reward gave every attempt zero.

## What counts as useful feedback?

We sampled eight answers to each of 40 fresh training questions with Pilot
004 step 14. A **mixed** question has at least one correct answer and at
least one failed answer. A reward that gives every attempt the same score
cannot rank those attempts against one another. Different wrong answers
can still receive the same zero.

The main measure is the number of mixed questions among the 40. We also
check whether each question still has both outcomes when we remove
attempts that hit the token limit. Question counts measure the availability
of feedback for a possible training experiment. This run made no updates
to the weights and gives no estimate of improvement after training.

## Results

| Task | Questions | All wrong | Mixed | All correct | Correct attempts | Hit token limit |
|---|---:|---:|---:|---:|---:|---:|
| Ordered factor pairs | 24 | 19 | 5 | 0 | 12/192 | 6 |
| Repeated proper-divisor sums | 8 | 8 | 0 | 0 | 0/64 | 0 |
| Minimum integer and prime exponents | 8 | 8 | 0 | 0 | 0/64 | 2 |
| **Total** | **40** | **35** | **5** | **0** | **12/320** | **8** |

Every question produced at least two different completed mathematical
answers. Removing the eight attempts that hit the limit left the same five
mixed questions. The model varied its answers even when it earned zero
on all eight attempts.

The pair results depend on the bounds. When all distinct reversals were
valid, four questions accounted for 10/64 correct attempts. When only some
were valid, the model scored 0/64. When none were valid, one question
accounted for 2/64. Each group had only eight questions.

### How much did extra attempts help?

| Attempts considered per question | Questions with a correct answer | Mixed questions | Mean mixed across all subsets of that size |
|---:|---:|---:|---:|
| First 1 | 2/40 | 0 | 0.00 |
| First 2 | 2/40 | 2 | 1.79 |
| First 4 | 2/40 | 2 | 3.36 |
| All 8 | 5/40 | 5 | 5.00 |

The first four attempts missed three questions that later attempts solved.
To check how much the order mattered, we also averaged over every choice
of one, two, four or eight attempt positions in the same run. All rows
reuse the same answers. Finding a correct answer among eight attempts
requires a way to recognize it and gives no evidence of better first tries.

### Where the answers failed

We examined the finished answers after grading. These checks gave no
partial credit.

- **Pairs.** On 9 of the 19 questions with no success, at least one draft
  needed just one pair added or removed. Across all 186 finished lists,
  162 omitted a required pair, 85 violated a lower bound and 71 included
  a wrong product. These categories overlap.
- **Divisor sums.** All 64 attempts finished. Although 52 supplied the
  requested number of steps, only **1/64** got the first sum right.
  The failure usually appeared before the second operation.
- **Minima.** Of 62 finished answers, three gave the right minimum and two
  gave the right exponent list. None got both right.

### Next experiment

The current format leaves no space to show a calculation. On fresh
training questions, compare direct answers with answers that first list
the proper divisors and then add them. Check each divisor list, each sum
and the complete sequence independently. Track whether more questions
produce both successful and unsuccessful attempts before changing weights.
Keep the reserved proof problems out of this experiment.

## Questions and controls

- **24 ordered factor-pair lists.** Each product is new, with two to six
  valid pairs allowed by the design. The three groups have eight questions
  each. A distinct reverse is valid for every pair, some pairs or no pairs.
  We balanced which coordinate had the higher minimum within each group.
  Every task has a nonempty answer.
- **8 repeated proper-divisor sums.** Four tasks require two operations
  and four require three. The model must supply all intermediate results.
- **8 divisor-count minima.** Each answer needs the smallest positive
  integer with the requested divisor count and its consecutive prime
  exponents. The eight counts exhaust the current checker's supported
  values after exclusions. Expanding this family for a future independent
  test would require additional supported counts or a new task design.

We excluded earlier products, starting numbers and divisor counts within
each family, including the examples shown in prompts. We screened both the
question text and the complete prompt against prior normalized and lexical
fingerprints. We used only fingerprints for the 12 reserved Olympiad
problems. Screening cannot rule out similar reasoning patterns or exposure
during base-model pretraining.

## Sampling and grading

The [local sampler](../../scripts/sample_finite_rewards.py) uses
`Qwen/Qwen2.5-Math-1.5B-Instruct` revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35` with the unchanged step-14 LoRA
adapter. Inference runs in FP32 on the CPU. Eight prompts share a batch.
The sampler processes each prompt once and copies its stored attention
state into eight independent continuations. The answer to one attempt
never enters another's prompt.

We sampled at temperature 0.8 over all tokens allowed by the
[array grammar](finite-revision-001.md#why-the-answer-format-matters).
Each draw has its own random stream, starting at seed 74201 and increasing
by one in prompt order and then draw order within each prompt. The grammar
controls syntax, permits variable list lengths and requires a stop token
after the closing bracket. The 80-token limit includes that stop token.

The [binary reward](../../mtai/finite_rewards.py) evaluates the original
answer before any filtering, swaps or other repair. It gives one point for
a complete, correct answer. A missing entry, wrong value, duplicate pair or
missing stop token earns zero. The order of entries in a factor-pair list
does not matter, but the order of the coordinates within each pair does.
The results apply only to short numerical outputs. Olympiad proofs require
separate evaluation.

An independent audit recomputed all 40 reference answers by direct
enumeration and checked all 320 saved attempts against their token IDs,
stop conditions and grades. It also verified the prompts, model identity
and aggregate counts.

## Running the diagnostic

Supply separate training-side questions in the
[finite suite format](finite-revision-001.md#running-another-local-comparison).
Use the project's local inference environment, a cached base model and a
checkpoint with its original receipt.

```sh
python scripts/sample_finite_rewards.py --suite cases.json --adapter path/to/checkpoint-14 --output outputs/sampling-demo --threads 5
```

The output directory holds the run manifest, one file per batch and a
summary. Rerunning the command with unchanged settings checks saved batches
before resuming. The run used PyTorch 2.9.0 CPU, Transformers 5.24.0 and
PEFT 0.22.0. Its private artifacts are retained locally.

| Artifact | SHA-256 |
|---|---|
| Training questions | `3565058a0e64dbeea1e7a4ae1a1e04aa94f2fd7901f0b29ab49b2b604748e8cc` |
| Frozen pool and screening record | `1d00eaf5bbca93f3442f2406b45be732664130b0e99f5ea65c51e625fd2b71dc` |
| Frozen protocol | `8c1c4b86e1da1ada9d00dcbe6ed7763456fedfb906e637d2091fd585bdd4fd3c` |
| Independent audit | `b758c1da31f4d1e33bb3f5741a7941159a1de616a84020574bcc2533a16fd38a` |

[Previous repair study](pair-holdout-001.md) · [All reports](README.md)
