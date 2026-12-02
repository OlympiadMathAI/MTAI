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
