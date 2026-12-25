# Lean 4 verification

MTAI uses **Lean 4.36.0**, pinned in [`lean/lean-toolchain`](../lean/lean-toolchain),
to check proof terms against a supplied formal statement. It imports only the
`Std` library shipped with Lean. It does not download Mathlib or install packages
while checking a proof.

A result of `verified` means Lean accepted the theorem `MTAI.candidate` and the
theorem's transitive axiom dependencies passed the audit. It **does not** mean
that the formal statement faithfully translates the original natural-language
problem. Review the statement, its types, and its assumptions separately.

## Install

On Windows, run the repository installer:

```powershell
python scripts/install_lean.py
```

The toolchain is kept in `.cache/lean/lean-4.36.0-windows/` inside the repository.
Alternatively, install the [official Lean 4.36.0 release](https://github.com/leanprover/lean4/releases/tag/v4.36.0)
and set `MTAI_LEAN` to its `bin/lean` or `bin/lean.exe` executable. An executable
on `PATH` is also detected. The verifier checks the version before compilation;
another version produces `unavailable`, rather than an accepted proof.

The executable and its bundled libraries are trusted local software. Avoid
pointing `MTAI_LEAN` at a wrapper that downloads a different toolchain. External
Lean import-path environment overrides are removed for verification.

## Formal input

Keep the theorem statement and proof body in separate text files. A statement is
a proposition expression, without a declaration name or `theorem` command:

```lean
∀ a b : Nat, a + b = b + a
```

The proof file contains only its proof body:

```lean
by
  intro a b
  exact Nat.add_comm a b
```

Working pairs are provided under [`lean/examples/`](../lean/examples/).
`false_equality` deliberately claims `2 + 2 = 5`, so its proof is rejected.
The CLI documentation in the repository README explains how to combine these
files with Gemini and Qwen.

The Python entry point is:

```python
from pathlib import Path
from mtai.lean_verifier import verify_proof

result = verify_proof(
    "∀ n : Nat, n + 0 = n",
    "by\n  intro n\n  rfl",
    work_dir=Path("outputs/my-run/lean"),
)
print(result["status"], result["assumptions"])
```

Every compiler attempt gets a unique child directory with its generated
`Candidate.lean`, compiler output, and source hash in the returned result. Model
proposals should be retained alongside these artifacts for reproducibility.

## Acceptance boundary

The verifier requires all of the following:

1. Input passes the restricted statement/proof interface. It rejects admissions
   (`sorry`, `admit`), declarations, imports, command injection, quotations,
   escaped identifiers, custom elaborators, and native/meta evaluation. The
   statement cannot contain `_` or metavariable holes. It is elaborated as a
   separate closed proposition before the proof, so proof search cannot fill
   missing statement types or change the proposition being checked.
2. The pinned compiler exits successfully on the generated theorem.
3. Exactly one recognizable `#print axioms MTAI.candidate` report is present.
4. Every dependency is one of Lean's standard mathematical axioms: `propext`,
   `Classical.choice`, or `Quot.sound`. The actual list is returned in
   `assumptions`. `sorryAx`, unknown axioms, and native-evaluation axioms fail.

The compiler is limited to 1 GiB, one worker thread, 200,000 heartbeats,
recursion depth 1,024, and a wall-time budget (30 seconds by default). Input
fragments are limited to 32 KiB each. Syntax checks are deliberately conservative
and may reject otherwise valid unrestricted Lean programs. This interface is a
local tool, **not an operating-system sandbox or a public code-execution service**.

Statuses distinguish `verified`, `rejected`, `timeout`, `unavailable` (missing or
wrong compiler), and `error` (local execution/storage failure). Only `verified`
is formal acceptance. Compiler warnings and model confidence never count as
proofs.

## Factor identities

The [identity command](architecture.md#complete-and-check-an-integer-solution-set)
can construct a theorem from the original coefficients and the proposed
solution set. It uses a fixed proof template. Only validated integers
enter that template. For example, when the equation is
$35xy-15x-14y=306$ with $x\ge 1$ and $y\ge 2$, the statement is

```lean
∀ x y : Nat, (1 ≤ x ∧ 2 ≤ y ∧ 35*x*y = 306 + 15*x + 14*y) ↔
  (x,y) ∈ ([(2,6)] : List (Nat × Nat))
```

Writing the original equation with addition avoids truncated subtraction
on natural numbers. The proof shows that both factors are positive under
the bounds and establishes the equivalence to the product equation.
Each solution gives a divisor no larger than the product. Lean checks
that enumerating those possible divisors and testing both coordinates
gives exactly the claimed list. The enumeration uses `decide +kernel`.

For this example, $(16,1)$ would satisfy the equation but violates
the bound on $y$. The compiler tests cover a missing solution, an
extra pair below a bound, and complete lists including the empty list.

Qwen supplies the factorization candidate. Python writes the explanation
and constructs the Lean proof. A successful check applies to the displayed
formal statement. It leaves the original model score unchanged.

## Bounded proof repair

The `solve` command can ask Qwen to revise a failed proof using Lean's diagnostic
text. This example allows two local repairs.

```sh
python -m mtai solve --adapter outputs/math-soup --offline --problem "Prove that adding zero to a natural number leaves it unchanged." --statement-file lean/examples/add_zero.statement --proof-repair-attempts 2
```

The default is zero repairs. The allowed budget is zero to three **additional**
proposals per plan, for at most four checks on each plan. A supplied
`--proof-file` can also be repaired when this option is explicitly enabled.
The standalone `verify` command never loads Qwen or repairs the supplied proof.

Every attempt uses the exact original formal statement and records its SHA-256.
For a local repair, Qwen receives the previous proposal and bounded diagnostics
as data. It cannot replace the statement, introduce assumptions, or choose a compiler command.
Only optional feedback is shortened to fit the model context. The theorem is
never shortened. If it and the output budget cannot fit, generation fails.

### Asking Gemini for a new plan

Add `--gemini --proof-repair-attempts 1 --gemini-replans 1` to a solve with a
reviewed `--statement-file`. The [quick start](getting-started.md#4-let-qwen-repair-a-proof-and-gemini-suggest-a-new-approach)
shows a complete command. Leave out `--offline` when using the Gemini API.

1. Gemini proposes a strategy. Qwen drafts a solution and a Lean proof body.
2. If Lean rejects the proof or the output is malformed, Qwen tries a local
   repair when one is available. This step makes no Gemini request.
3. When the local repairs run out or a proof repeats, the solver can ask Gemini
   for a different strategy. Qwen drafts a fresh solution and proof for the
   same theorem. A repeated proof never triggers another compiler call.
4. A successful Lean check ends the run immediately. A repeated strategy,
   timeout, unavailable compiler, provider or execution error, or exhaustion
   of all attempts ends the run without verification. A failed attempt
   cannot establish that the theorem is false.

The initial Gemini request sends the original problem. A replan adds a bounded
excerpt of Gemini's prior suggestions and a failure category chosen from a
fixed list. The local solution, statement file, proof and raw compiler
diagnostics stay local. Avoid including private information in the problem.

`--gemini-replans` accepts **0 to 3** additional strategies and defaults to
zero. A positive value requires both `--gemini` and `--statement-file`.
With *N* replans and *R* local repairs, the limits are **N + 1** Gemini
requests when enabled and **(N + 1) × (R + 1)** proof attempts. One replan and
one repair per plan allow two requests and four attempts. With `--gemini`
alone, the solver asks Gemini once.

### Inspecting a run

For a run with replanning enabled, start with `result.json`. Open
`plans/plan-001/ideas.txt` and `plans/plan-001/solution.txt` for the first
strategy and candidate. Later plans have their own directories.

The run retains `proof-attempts/attempt-001/`, `attempt-002/`, and so on, with
the raw proposal, extracted proof when available, feedback, verification evidence,
and an attempt `result.json`. The main result includes `proof_attempts` and
`proof_repair`, including the stop reason and number of repairs used. The usual
root proof files identify the latest proposal. Earlier attempt files remain.

Integration tests use controlled proposals and the real Lean kernel to test
transitions. Model proof success must be measured separately. Even after a
successful repair, `original_problem_verified` remains false. A person must
check that the reviewed formal statement matches the original problem.

## Tests and current limits

The ordinary unit suite tests compiler failure, wrong versions, missing audits,
unknown axioms, admissions, injection, timeout handling, and artifact retention
without needing a Lean installation. To also execute the actual kernel checks:

```powershell
$env:MTAI_RUN_LEAN_INTEGRATION = '1'
python -m unittest discover -s tests -p test_lean_verifier.py -v
```

The bundled arithmetic examples demonstrate the connection, not broad olympiad
coverage. The current Qwen adapter was trained on mathematical text, not a Lean
proof corpus; formal proof generation is experimental. Larger formalization
projects commonly need Mathlib and a reviewed library/toolchain configuration,
which this first verifier intentionally does not include.

For the proof boundary, see Lean's documentation on
[kernel checking](https://lean-lang.org/doc/reference/latest/Elaboration-and-Compilation/)
and [axiom dependencies](https://lean-lang.org/doc/reference/latest/Axioms/).
