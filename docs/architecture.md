# EMTAI · Solver architecture

[Research overview](EMTAI.md) · [Run locally](getting-started.md) · [MTAI darslari](../lessons/README.md)

The experimental solver uses a local Qwen model to write candidate solutions. Qwen can request
an exact calculation before drafting its answer. Gemini can optionally suggest
an approach, and Lean 4 can check a proof against an explicit theorem statement.

Only a successful Lean check establishes the supplied formal theorem. The
solver can send a failed proof back to Qwen for a local repair or ask Gemini
for a new strategy. Both paths keep the reviewed statement fixed.

```mermaid
flowchart TD
    P[Problem] --> Q[Qwen drafts a solution]
    P -. optional .-> G[Gemini proposes a strategy]
    P -. optional .-> C[Qwen requests exact arithmetic]
    C --> Q
    G --> Q
    Q --> F[Qwen writes a Lean proof]
    S[Fixed reviewed statement] --> F
    S --> L[Lean checks proof and axioms]
    F --> L
    L -->|Accepted| V[Verified formal statement]
    L -->|Rejected| D{Local repair left?}
    D -->|Yes, use diagnostics| F
    D -->|No| A{New plan left?}
    F -->|Repeated proof| A
    A -->|Yes, send failure category| G
    A -->|No| X[Stop without verification]
    L -->|Timeout or unavailable| X
```

## Components

| Component | Input | Output | Role |
|---|---|---|---|
| Gemini | Problem and, on a replan, previous suggestions and a failure category | Suggested approach | Optional external API assistance. |
| Qwen | Problem, optional ideas and optional arithmetic | Candidate solution and, when requested, a candidate Lean proof | Local generation with the saved adapter. Works without Gemini. |
| Calculator | One expression selected by Qwen | Integer or reduced fraction | Evaluate the arithmetic exactly. Qwen must still choose the right quantities. |
| Lean 4 | Reviewed formal statement and proof body | Formal result, diagnostics, and reported assumptions | Check the exact formal theorem in a controlled Lean environment. |

The current local model is
[`Qwen/Qwen2.5-Math-1.5B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct)
at revision `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`, with a Soup-trained
rank-16 LoRA adapter. The adapter contains learned updates and still requires the
base weights. The existing training and standalone inference commands remain
available alongside the combined workflow.

## Give Qwen a calculator

Use the inference environment with a cached model and your adapter. Replace
`path/to/adapter` with its directory. Omitting `--adapter` uses the existing
`outputs/math-soup` default.

```sh
python -m mtai solve --offline --calculator --adapter path/to/adapter --problem "The hall has 18 rows with 24 seats each. How many seats are there?"
```

1. The local model sees the original problem and a few examples of the
   request format. It can send one expression such as `calc(18*24)` or
   reply `SKIP`. This extra pass has a separate 96-token budget.
2. The calculator parses the entire expression as arithmetic. For this
   example it returns `18*24 = 432`. It never runs generated code. A skip,
   malformed request, bare answer or undefined calculation leaves the
   original problem unchanged.
3. Qwen receives the problem and any successful calculation. It is asked
   to check that the calculation is relevant before using it. Its answer
   still has the full `--max-new-tokens` budget. It can make a mistake
   even when the supplied arithmetic is exact.

The solver prints a JSON record. See `calculator.status` for `computed`,
`skipped` or `rejected`. A computed result includes `expression` and
`value`. Open `solution.txt` in the displayed `run_dir` to read Qwen's
answer. The original problem, raw `calculator-request.txt` and `result.json`
remain available for review. A model loading or generation failure is
reported as an error.

The extra pass takes time and can load the model again. Omit `--calculator`
to use the original workflow. Saved answers replay without a calculator.
The first Gemini request contains the original problem. The local calculator
output stays out of subsequent requests. A calculation never changes the
reviewed Lean statement.

The [word problem evaluation](evaluations/calculator-001.md) and
[longer answer comparison](evaluations/calculator-budget-001.md) show
how the answer limit affected the result. The [quantity selection
study](evaluations/calculator-selection-001.md) checks how irrelevant
facts affected the request and the explanation.

### Experimental calculator planner

The [two-adapter runner](../scripts/solve_planner.py) loads the pinned
Qwen base once on CPU. It activates the planner to propose a calculation,
then switches to the original Pilot 004 step 14 adapter for a fresh
answer. The writer sees the problem and, if accepted, a calculation.
It never sees the planning text or a reference answer. A malformed or
unfinished request leaves the writer to answer unaided.

The [training reward](../mtai/quantity_reward.py) can check the operation
and operands against a known key. At inference the calculator can check
only the expression and its value. A valid expression may still target
the wrong quantity. See the [comparison](evaluations/planner-rl-001-after.md)
before using this option. The ordinary `--calculator` path is unchanged.

The planner warns when a single boxed integer differs from an integer
calculator result. A calculation can be an intermediate step, so the
runner preserves the answer. Agreement alone cannot verify the selected
inputs. This warning was added after the reported experiment.

### Compare two calculations offline

The [selector experiment](evaluations/selector-rl-002.md) asks the
same question twice, with the calculations in opposite orders. Pass a
local Pilot 004 step 14 directory or the experimental step 96 selector
and a new output directory. The pinned Qwen base must be cached locally.

```sh
python -m scripts.select_expression --adapter PATH_TO_ADAPTER --output outputs/choice-demo --problem "I had 9 pears and gave 2 away. How many remain?" --a "9-2" --b "9+2"
```

The bounded calculator checks both expressions before model loading.
The selector abstains if an answer is invalid, reaches the length cap
without stopping or disagrees with the other order. Agreement permits
the calculator to return a value. The model can still select the wrong
expression twice. The result records `verified=false` even on agreement.
Neither candidate is sent to the ordinary writer.

### Verify a factorization certificate locally

[Factor Proof 003](evaluations/factor-proof-003.md) asks Qwen to solve
integer equations of the form `Pxy - Qx - Ry = S`. The command accepts
Pilot 004 step 14 or the separate step 32 proof adapter. It uses the
cached Qwen base and an empty or new output directory.

```sh
python -m scripts.solve_factor_proof --equation 6 4 3 33 --bounds 1 1 --adapter PATH_TO_ADAPTER --output outputs/proof-demo
```

This experiment requires a factorization `(ax-b)(cy-d) = N`, with
primitive positive factors, multipliers from 1 to 4, nonnegative shifts
smaller than the respective multiplier and at least one nonzero shift.
The product must be between 2 and 100 with at most eight divisors.
Use an integer `S` from 1 to 100 and lower bounds from 1 to 4.

The model writes the certificate. A deterministic checker verifies the
identity, full divisor list and every accepted or rejected pair. The
command renders a short explanation from a passing certificate. On
failure it saves the raw attempt and reports the first failed check.
The checker never adds a missing solution to the model's output.

### Check an algebraic identity

[Identity 004](evaluations/identity-004.md) isolates the first line
of the proof. The command accepts Pilot 004 step 14, Identity 004
step 64, [Identity Format 006](evaluations/identity-format-006.md)
step 32 and both 24-step reinforcement adapters,
[Identity RL 005](evaluations/identity-rl-005.md) and
[Identity RL 007](evaluations/identity-rl-007.md). It checks the
weight and configuration fingerprints together before loading the
cached Qwen base. Use an empty or new output folder.

```sh
python -m scripts.solve_factor_identity --adapter PATH_TO_ADAPTER --output outputs/identity-demo --equation 25 5 10 199 --calculator
```

Here the desired equality is `(5x - 2)(5y - 1) = 201`. Both factors
must be primitive. The multipliers must be single digits from 2 to 9,
at least one of them 5 or greater. Each shift is a positive integer
smaller than its multiplier. Both the input constant and the adjusted
product must be three-digit positive integers.

Use `--alternate` to put the constant and linear terms on the left.
Add `--normalize` to convert that prompt back to ordinary form before
asking Qwen. The parser recognizes only this study's fixed grammar.
It matches coefficients to the variable names without computing any
factors. The result records both prompts and whether they differed.

The optional calculator can correct the product **only** if Qwen
already gave the right four coefficients in a complete response.
The command expands the result to check it. The original model grade
and any correction remain separate in `result.json`. A verified identity
by itself does not establish which integer pairs solve the equation.

### Retry with the variables exchanged

Add `--mirror-retry` for one more attempt when the first answer fails
verification. It exchanges the two linear coefficients, keeps the
selected wording, and asks Qwen a fresh question. With `--normalize`
both attempts use ordinary form. With `--calculator` both attempts
can correct the constant after their own coefficients pass.

The command verifies the second identity, exchanges its two factors
and checks the result against the original equation. It skips the
retry if the first answer passes or exchanging variables would leave
the equation unchanged. For example, the two linear coefficients
in this command are different.

```sh
python -m scripts.solve_factor_identity --adapter PATH_TO_ADAPTER --output outputs/identity-retry --equation 35 15 14 199 --mirror-retry --calculator
```

The first response and score stay in their original fields in
`result.json`. Look for `mirror_retry.status` to see whether the retry
ran. A verified retry stores the result in the original variables in
`mirror_retry.mapped_identity`. Its raw tokens are in
`mirror-completion.json`. See the [variable-swap comparison](evaluations/coefficient-009.md)
for results with and without the second attempt.

### Complete and check an integer solution set

For the identity family above, `--positive-solutions 1 1` asks for
all positive integer pairs. Replace the two numbers to set inclusive
lower bounds for $x$ and $y$ from 1 through 999. The command needs a
verified identity before it can proceed. It never supplies the target
factorization to Qwen.

An exact arithmetic routine lists every positive divisor, reconstructs
both coordinates, rejects nonintegral or out-of-bounds pairs and substitutes
each surviving pair into the original equation. It saves the reasoning
in `proof.md` and all decisions in `result.json` under `exact_completion`.
A null completion means the calculation could not start. An empty solution
list means the checker found no eligible pair.

Add `--lean` to check completeness with the [pinned Lean compiler](lean-verifier.md#factor-identities).

```sh
python -m scripts.solve_factor_identity --adapter PATH_TO_ADAPTER --output outputs/integer-demo --equation 25 5 10 110 --calculator --mirror-retry --positive-solutions 1 1 --lean
```

For this example the correct identity is $(5x-2)(5y-1)=112$ and the
two solutions are $(2,3)$ and $(6,1)$. The model can still fail the
factorization. A requested Lean check returns a nonzero exit code if
verification fails or cannot run. Check `lean.status` in `result.json`.

### Use the calculator without a model

```sh
python -m mtai calculate "(1/3 + 0.25) * 6"
```

The exact value is `7/2`. The parser accepts integers, decimals, parentheses,
unary signs, `+`, `-`, `*`, `/`, integer remainder `%` and integer powers
`^`. Use explicit multiplication and put `--` before an expression starting
with a minus sign. Powers associate to the right and bind more tightly than
a leading sign. Remainders follow the sign of the divisor.

Limits are 512 characters, 32 levels of parser recursion, exponents from
−100 to 100 and 1,024 bits per intermediate numerator or denominator.
Division by zero and `0^0` are rejected. No external packages, model
weights or API keys are needed for this command.

## Check an integer sum locally

```sh
python -m mtai check-sum --terms 1 2 5 --totals 4 8
```

The final answer 8 is correct, but the first total should be 3. The
checker reports `first_error` as 1 and `final_correct` as true. Use
`--total 8` to check only the final answer, or omit both options to
calculate the sum. The `addition_correct` array checks each addition
using the preceding reported total.

The command accepts signed integers. A correct claim or calculation
returns exit code 0, a mismatch returns 1 and invalid input returns 2.
It checks only the arithmetic supplied to it and runs without model
weights, Gemini or Lean. It never edits a generated answer.
[Running-total study](evaluations/running-totals-001.md)

## What a checked proof means

The formal statement is a separate input. A person must check that its variables,
domains, assumptions, and conclusion express the intended problem. For example,
changing a quantified integer problem into a natural-number theorem can change
what is proved.

The verifier checks the submitted proof against that statement. It does not
establish that an English explanation matches the theorem, and it does not
automatically certify every claim in Qwen's solution. An automatically proposed
translation should remain a proposal until reviewed.

The initial checker uses Lean's standard distribution and a restricted proof
interface. It rejects placeholders and unsupported executable constructs, audits
the target theorem's axioms, and bounds execution. See the
[verifier guide](lean-verifier.md) for the supported syntax, setup, and trust
assumptions. This restricted local interface is not a public code-execution
sandbox.

## Run modes

- **Local solving:** generate a candidate with Qwen. Gemini is optional, and no
  formal correctness claim is made when no theorem is supplied.
- **Combined solving:** request ideas from Gemini, generate with Qwen, and check
  a proof for a reviewed formal statement. Each stage retains its own outcome.
- **Proof checking:** supply the formal statement and proof directly. This does
  not require model weights or a Gemini key.
- **Replay:** inspect a saved candidate and proof without treating stored text as
  fresh model output.

A missing Lean installation, timeout, rejected proof, or service error cannot
become a verified result. An unsuccessful proof attempt also does not establish
that the theorem is false: the proof, syntax, available library, or resource
budget may be insufficient.

The combined solver records `unverified`, `formal_statement_verified`,
`verification_failed`, or `error`. A successful formal check has the scope
`supplied_formal_statement_only`; `original_problem_verified` remains false.
This makes the distinction available to other software as well as to a reader.

## Evidence and storage

Keep the problem, generated text, exact formal statement, submitted proof, and
verifier diagnostics together in each run's output directory. These artifacts
make failures inspectable and keep model generation distinct from proof checking.
API credentials are configuration, never run artifacts.

Each run receives a unique directory under `outputs/mtai/` by default. It contains
`result.json` and the applicable `problem.txt`, `ideas.txt`, `solution.txt`,
`statement.lean.txt`, and `proof.lean.txt`, plus the checker artifacts. Passing
`--solution-file` replays a saved candidate; it does not claim a new generation.
The `--offline` solve mode excludes Gemini and uses only local model files or
cached weights.

Set `--proof-repair-attempts` to allow up to three local Qwen repairs per
plan. Set `--gemini-replans` with `--gemini` and `--statement-file` to allow up
to three additional strategies. Both limits default to zero. A repeated proof
skips compilation and ends that plan. A repeated strategy, timeout, setup error
or exhausted overall budget ends the run without verification.

When replanning is enabled, `plans/plan-001/` and subsequent plan directories
preserve each strategy and candidate. `proof-attempts/attempt-001/` and later
attempts preserve individual proposals and checks. See the
[repair behavior and evidence](lean-verifier.md#bounded-proof-repair).

Source and concise evaluation summaries are public. Local weights, downloaded
data, run logs, and full report archives remain excluded from Git. New evaluation
reports preserve the earlier snapshots rather than replacing them.

The first model diagnostic remains [Report 001](evaluations/report-001.md): 3/8
complete solutions for the adapter versus 2/8 for the base, with 0/2 complete
proofs for both. Adding the verifier does not retroactively turn those responses
into formally checked proofs or demonstrate improved model accuracy.
