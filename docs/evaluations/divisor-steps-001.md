# Does listing divisors help Qwen calculate their sum?

**Neither format produced a correct sequence on any of the 16 questions.**
Pilot 004 had eight attempts per question in each format. Writing out the
divisors exposed errors in the first list and made it harder to finish.
On 72 of the 74 unfinished attempts, the model had already committed to
an invalid divisor.

## Results

| Measure | Direct | Written divisors |
|---|---:|---:|
| Correct sequence of sums | 0/128 | 0/128 |
| Correct first sum | 3/128 | 0/128 |
| Finished with the requested number of steps | 103/128 | 24/128 |
| Hit the token limit | 0/128 | 74/128 |
| Questions with at least one fully correct answer | 0/16 | 0/16 |
| Questions with different partial scores across attempts | 1/16 | 1/16 |

The three correct first sums all came from one question. Only one of
those attempts gave the requested number of steps. For every question,
more direct attempts than written attempts finished with the right number
of steps. The 128 attempts in each column share just 16 questions.

### Where the first step failed

Of the 54 written attempts that finished, two returned an empty array.
Among the 52 that supplied a first row, **51 omitted at least one required
divisor** and 47 included an extra entry. Those errors overlap.

| First row in a finished, nonempty answer | Added its list correctly | Failed the addition check |
|---|---:|---:|
| Correct divisor list | 0 | 1 |
| Incorrect divisor list | 15 | 36 |

The model sometimes added the numbers it wrote correctly. In all 15 such
cases it was adding the wrong numbers. On the one correct list it gave
the wrong sum. One example of a correct list is too little evidence to
estimate how reliably it can add a supplied list.

### Could a larger token budget help?

After grading we examined the first row of each unfinished answer. We counted a number
as a proposed divisor only when a following comma within the row confirmed
that it was a divisor entry. We ignored the trailing number, which might
still be incomplete or represent the sum. **72/74** unfinished answers
already contained a number that was not a proper divisor of the starting
value. Continuing those outputs could not yield a strictly correct answer
without changing earlier entries.

We also checked for exact matches to the example in the prompt. Eleven
direct answers across five questions matched it. None of the 54 finished
written answers did. This observation alone cannot establish why
the model produced those values. Neither follow-up check changed any grade.

### Is there enough feedback for reinforcement learning?

The binary reward was zero on every attempt. With partial credit, each
format awarded one point to a single attempt and zero to the other 127.
The two positive attempts came from different questions. Excluding
unfinished and incorrectly sized attempts still left just one question
per format with different scores. We are deferring reinforcement learning
with this reward.

The next test should separate the two skills on fresh one-step questions.
Ask for **only the proper divisors** in one condition. In a separate
condition, supply the correct list and ask for **only its sum**. This will
test addition without requiring the model to discover the divisors first.

## What we compared

In the [previous experiment](reward-sampling-001.md), Pilot 004 got the first
proper-divisor sum right on just 1 of 64 attempts. We wanted to know whether
writing out the divisors would help, and whether individual steps could earn
useful feedback even if the final answer was wrong.

Both formats ask the model to replace the current number by the sum of its
positive divisors smaller than itself. The model repeats this two or three
times. Each prompt gives one example using the same starting value.

| Format | What the model writes | Example from the prompt, starting at 10 |
|---|---|---|
| Direct | Each successive sum | `[8,7]` |
| Written divisors | One row per step, with each proper divisor once and the sum last | `[[1,2,5,8],[1,2,4,7]]` |

For 10, the proper divisors are 1, 2 and 5. They sum to 8. The proper
divisors of 8 are 1, 2 and 4. They sum to 7.

## How the verifier works

The primary measure is identical in both formats. **All the sums must be
correct, in order**, with the requested number of results and a stop token.
For the written format we read the last entry of each row as the sum.

The [verifier](../../mtai/divisor_steps.py) also checks three things separately.

1. **Divisor list.** Does the row contain exactly the proper divisors of
   the correct input for this step? Order is free and duplicates fail.
2. **Addition.** Does the reported sum equal the total of the positive
   integers the model actually listed? This can pass on a wrong list.
3. **Mathematical result.** Does the sum equal the true result at this step?
   The reference always follows the correct sequence, even after a mistake.

For a strict pass, every requested list and sum must be right. We also
tested a point score. Each correct component earns a point until the first
mistake. A written step offers one point for the list and another for its
sum. A direct step offers one for the sum. An unfinished answer or a wrong
number of steps earns zero points. We count how often the eight attempts
on a question earn different scores within a format. The two formats have
different maximum scores.

## Controls and limits

- We fixed the questions, prompts, scoring rules and sampling settings
  before generation. The 16 new training questions use distinct composite
  starts, eight each for two and three steps. In each group four starts
  have two to four proper divisors and four have at least five. All 40
  inputs to the individual operations are distinct within the pool.
- The starts exclude numbers used as inputs in earlier divisor sequences.
  No chain contains a term from the example. We screened questions and
  full prompts against previous text fingerprints, using only hashes for
  the 12 reserved proofs. Similar problems may exist in pretraining.
- We used the unchanged Pilot 004 step-14 adapter on
  `Qwen/Qwen2.5-Math-1.5B-Instruct` revision
  `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. Each format received eight
  attempts on each question, matched by question and random seed. We used
  FP32 CPU inference, temperature 0.8 and seeds starting at 74201, increasing
  by one across attempts and then questions in each format.
- Both formats use a limit of 80 tokens including the stop token. We
  replayed all 32 reference answers through the allowed tokens. Direct
  answers needed 8–13 tokens and written answers 21–65. The syntax rules
  supply no correct numbers, list lengths or row counts. Written answers
  take more space and the prompts differ, so this comparison measures
  the two formats as a whole.
- The verifier runs after generation. No answers were repaired, no feedback
  was returned to the model and no weights changed. These 16 questions
  measure short calculations. They cannot establish Olympiad proof quality.

## Running a separate comparison

The [sampler](../../scripts/sample_divisor_steps.py) accepts a JSON list of
tasks like `[{"kind":"iterate","params":[16,3]}]`. Use distinct starting
values and chains with no repeated terms or values below two. The local
inference environment needs the cached base model and an adapter with its
checkpoint receipt.

```sh
python scripts/sample_divisor_steps.py --suite cases.json --adapter path/to/checkpoint-14 --output outputs/divisor-demo --threads 5
```

The output includes a manifest, separate batches for each format and a
summary. On resume, the sampler checks the manifest and reconstructs
prompts, token constraints and scores before accepting saved results.
An independent audit enumerated divisors directly, checked the prompt
and answer tokens, and reproduced all 256 grades and both summaries.

| Private artifact | SHA-256 |
|---|---|
| Questions | `924df9bffdbc74463885cdb48067c66b05919a653a87b8bb158d72dd223311cb` |
| Pool and screening record | `782921242f93b8e85371b5bc765306a271f65c7504da230c419615b1c64ed205` |
| Frozen protocol | `73a65397a0aa0d5d4edbb4a584876988b7cf04424e01ed21717ee3d3411a7a54` |
| Independent audit | `d1a510cdf1518403accccf642ee6f2254d414649175e4dd37d8015e502dfea97` |

[Previous sampling study](reward-sampling-001.md) · [All reports](README.md)
