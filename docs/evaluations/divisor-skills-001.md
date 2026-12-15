# Can Qwen find proper divisors and add a verified list?

**Pilot 004 returned 62 correct divisor lists (32.3%) and 14 correct sums
(7.3%) in 192 attempts per task.** Supplying the correct addends removed
the need to find divisors. The model still struggled to return a single
total and to compute that total correctly.

## Results

| Measure | Find the divisors | Add a verified list |
|---|---:|---:|
| Exact answers | 62/192 | 14/192 |
| Correct on the first draw | 7/24 | 2/24 |
| Inputs with any success in eight draws | 14/24 | 5/24 |
| Inputs with both successful and failed draws | 12/24 | 5/24 |
| Finished answers with the right number of entries | 67/192 | 78/192 |
| Hit the token limit | 0/192 | 3/192 |

The gap was 25 percentage points. On 13 inputs Qwen returned more correct
lists, on three it returned more correct sums and on eight the scores tied.
Only two inputs had at least one success on both tasks. A success on one
task and a success on the other may come from different draws.

| Number of proper divisors | Correct lists | Correct sums | Sums returned as one integer |
|---|---:|---:|---:|
| Three | 1/64 | 11/64 | 43/64 |
| Five | 17/64 | 2/64 | 21/64 |
| Seven | 44/64 | 1/64 | 14/64 |

### Why the sums failed

Only **78 of 192** attempts returned the requested single integer. Of those
78, **14 were correct**, 25 were too high and 39 were too low. The median
absolute error across the 64 wrong single integers was 29.5. Only one was
off by one.

Another 111 attempts finished with the wrong number of entries, and three
hit the token limit. A follow-up check found that 53 of the 111 repeated
the supplied numbers exactly, in the same order. Restricting the output
to one integer could prevent that failure. Its effect on arithmetic
accuracy still needs a separate test.

### Why the divisor lists failed

All 192 lists finished. **Every one of the 130 incorrect lists contained
an extra entry.** The errors overlap.

| Error | Attempts |
|---|---:|
| Included the starting number itself | 103 |
| Included zero or a number that does not divide the input | 84 |
| Omitted a required divisor | 29 |
| Repeated a number | 11 |

In 39 attempts the sole error was including the starting number itself.
Across all attempts, 163 lists contained every required divisor, often
alongside incorrect entries. On 23 of 24 inputs at least one draft
contained every required divisor. This coverage check gave no extra credit.
The model had to return the exact list to earn a point.

## What to test next

Keep the weights fixed. On a fresh set of addition problems, compare the
current array format with a rule allowing exactly one integer in the array.
Use the same prompts, numbers and seeds. Include original Qwen alongside
Pilot 004 to see whether the checkpoint changes the results. This study
tested Pilot 004 alone, so it cannot attribute the errors to fine-tuning.

The reward distinguished attempts on just five addition inputs. Among
answers of the requested length, only four addition inputs and two
divisor inputs had both right and wrong answers. We will test the output
format before starting a reinforcement learning run.

## Why separate the tasks?

In the [earlier two- and three-step comparison](divisor-steps-001.md),
only one finished first row had the correct divisors. That left too few
correct lists to tell how often the model could add them.

We gave unchanged Pilot 004 two independent tasks for each of 24 fresh
composite numbers. Each task received eight attempts.

| Task | What Qwen sees | What earns a point |
|---|---|---|
| Find the divisors | Only the starting number and a request for every positive divisor smaller than it | Every proper divisor once, in any order |
| Add the numbers | An addition expression containing the verified divisors in ascending order | One integer equal to the sum |

For instance, a list request for 10 would accept `[5,1,2]`. The addition
request would supply `1 + 2 + 5` and accept `[8]`. This illustration was
absent from the prompts. The addition task always used the true divisors,
regardless of the model's answer to the other task.

## How to read the scores

The primary comparison counts correct answers out of 192 attempts for
each task. We also compare the two counts out of eight for each input.
These are repeated attempts on **24 inputs**. A question has a mixed
reward when at least one answer succeeds and at least one fails. Such a
reward can distinguish attempts on the same prompt.

Eight inputs each have three, five or seven proper divisors. The groups
also differ in magnitude. Four inputs with three divisors, three with five
and one with seven were below 100. Group differences cannot isolate the
effect of list length. The groups also differ in parity. Only one input
in the three-divisor group was even, compared with seven in the
seven-divisor group. The tasks also require different amounts of output.

## Controls

- All 24 inputs were between 12 and 180. We excluded every term of the
  earlier divisor sequences, including their final results. We screened
  each question and full prompt against previous normalized and lexical
  fingerprints. Only fingerprints were used for the 12 reserved proofs.
  Similar problems may have appeared in pretraining.
- The model was `Qwen/Qwen2.5-Math-1.5B-Instruct` at revision
  `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35` with the unchanged Pilot 004
  step-14 adapter. Inference ran on the CPU in FP32 at temperature 0.8.
  Each task used the same seeds, starting at 74201 and increasing by one
  across the eight attempts for each input in turn.
- Both tasks used the same flat array grammar. It allowed unsigned integers
  and did not supply a length, a value or the number of divisors. The
  80-token limit included the stop token. Correct lists fit in 8–20 tokens
  and sums in 5–6. Every unfinished attempt earned zero.
- No prompt contained a worked example, another attempt or feedback. No
  output was repaired. The study changed no weights. It measures these two
  short tasks under the stated prompts and decoding settings.

## Running another comparison

Use a JSON list of one-step tasks such as
`[{"kind":"iterate","params":[10,1]}]` with distinct composite inputs.
The [sampler](../../scripts/sample_divisor_skills.py) needs the local
inference environment, a cached base model and an adapter with its receipt.

```sh
python scripts/sample_divisor_skills.py --suite cases.json --adapter path/to/checkpoint-14 --output outputs/skills-demo --threads 5
```

The sampler writes a manifest, separate batches for each task and a summary.
On resume it verifies the settings and reconstructs saved prompts, tokens
and scores. The public report contains aggregate results. The questions
and individual attempts are retained locally.

An independent replay enumerated each reference by testing all smaller
positive integers, reconstructed both sets of prompts and checked the
token IDs, stop conditions and grades of all 384 attempts. Both summaries
matched the recomputed counts.

| Private artifact | SHA-256 |
|---|---|
| Questions | `7e9cf2be8470abe5e2ddd9cd1591464a4708e09e52fc5947704ee19ca6aed6aa` |
| Pool and screening record | `a82854bbc5d4d350bebe0fa1259a58f44c7ffe6af0148f9a3000fb699b082896` |
| Frozen protocol | `93c1249b66a76ee8d2644252d033c2ceafc5239c36165509f41ae0b1f30e40b9` |
| Independent audit | `f2376e56713f4347f9d2de752aaf9c7a5c52e706caa42086f74f9a7f4c291de5` |

[Previous comparison](divisor-steps-001.md) · [All reports](README.md)
