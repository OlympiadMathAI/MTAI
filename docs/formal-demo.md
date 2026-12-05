# Qwen to Lean demonstration

Six small, separately reviewed examples exercise case coverage, inclusive bounds,
power cutoffs and finite counting. They are demonstration fixtures, excluded from
Pilot 004 training, development and test data. This is not a model accuracy benchmark.

The local harness uses the existing MTAI pipeline and pinned Lean 4.36.0/Std
checker. It never loads Qwen or calls Gemini. The informal text and proof are saved
inputs; the result is limited to the supplied formal statement. The original
English problem remains marked unverified.

## Controlled wiring check

```powershell
python scripts/run_pilot004_formal_demo.py --controlled --output-dir outputs/formal-demo-controls
```

Four correct proofs should pass. A fifth case starts with a deliberately wrong
proof and then checks a fixed correct fixture against the same proposition. A
sixth false counting statement must be rejected. This fixed sequence tests
rejection and correction; it is not a model-generated repair or evidence of Qwen
capability. Source proofs, exact statements, compiler diagnostics and axiom audits
are retained. Each output directory must be new.

The completed controlled run matched all six expected outcomes: five true
statements accepted and the false statement rejected. The repair control retained
both its initial rejection and subsequent acceptance. Actual Qwen results are
reported separately after hosted generation and local proof checks.

Closed `decide` fixtures first use `change` with the exact proposition because the
checker elaborates the proposition as the separate definition `MTAI.statement`.
The demonstration allows 60 seconds per Lean invocation to accommodate cold
startup; the verifier's memory, heartbeat and axiom restrictions remain unchanged.

## Actual Qwen proposals on a free T4

The private hosted generation and local checks are complete. Qwen produced
prose/LaTeX in all six proof stages, despite an explicit Lean proof-body request.
Lean 4.36.0 rejected all six proposals with compiler errors; none was replaced
or repaired.

| Check | Controlled fixtures | Saved Qwen proposals |
|---|---:|---:|
| True propositions verified | 5/5 | **0/5** |
| False counting control rejected | 1/1 | 1/1 |

The model's prose recognized that the false control should count ten odd numbers,
not eleven. That is not a verified proof. One informal response reached the token
limit; all six proof-stage responses ended normally. The failure is formal-output
generation, not an unavailable checker. These six deliberately small cases do not
measure broad mathematical accuracy, and no model was promoted.

All **245 integrity checks passed**, covering the original source and inputs,
12 prompt/token records, response bindings and hash chain. The 28,045-byte archive
has SHA-256 `63e625d56bd12da6c5c62f01dd2dc145eedc2d609fa2d7f67f7888c55771e24c`.
[Machine-readable aggregate results](formal-demo-results.json) retain evidence
hashes; full responses, compiler diagnostics and exact completion times stay in
the local evidence archive.

```powershell
python scripts/build_pilot004_formal_notebook.py --output-dir outputs/formal-demo-kaggle
```

Import `notebooks/evaluate_pilot004_formal_kaggle.ipynb` into a private Kaggle
notebook, select its free T4 option, enable Internet, and save/run one version.
The notebook embeds only source, six English problems and their reviewed formal
statements. It contains no fixture proofs, repairs, expected outcomes or adapters.
It makes no Gemini request, performs no training and does not run Lean in Kaggle.

The original `Qwen/Qwen2.5-Math-1.5B-Instruct` base is pinned to revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. It is loaded once in FP16 on device 0.
Each case gets an informal solution followed by a proof-body proposal, with greedy
decoding, seed 42 and a 1,536-token budget for each stage. The proof prompt explains
the `MTAI.statement` wrapper and permits `change`/unfolding of that exact proposition;
this is recorded scaffolding, not a supplied solution. Full messages, input and
output token IDs, endings, model/dependency/source identities and hash chains are
retained. The false proposition is a negative control and cannot receive a valid
proof under the verifier's assumptions.

Download `MTAI/mtai-pilot004-formal-result.zip` and verify its printed checksum.
Audit the download against the frozen launch notebook before local replay. The
auditor uses cached tokenizer files only and never loads model weights or executes
downloaded source. It audits this exact retained run, requiring its frozen local
launch snapshot and cached tokenizer; it is not a general auditor for a newly
generated notebook. Use `--launch-dir` when that preserved snapshot is elsewhere:

```powershell
python scripts/audit_pilot004_formal_result.py --archive mtai-pilot004-formal-result.zip --expected-sha256 63e625d56bd12da6c5c62f01dd2dc145eedc2d609fa2d7f67f7888c55771e24c --expected-bytes 28045 --destination outputs/formal-demo-audited --verify-lean
```

For an already audited, safely extracted response bundle, the replay alone is:

```powershell
python scripts/run_pilot004_formal_demo.py --responses outputs/formal-demo-result/reports/pilot004-formal/responses.json --output-dir outputs/formal-demo-verified
```

The importer requires all six case IDs, the pinned base identity and exact reviewed
statement hashes. These declarations alone do not prove provenance: separately
audit the saved generation records against the original notebook bundle before
reporting model results. No failed proposal is silently replaced with a fixture
proof. This import performs one Lean check per saved proposal; further Qwen repairs
would require a separately retained hosted generation using the actual diagnostics.

Gemini is optional in MTAI's general workflow. This demonstration leaves it off so
the independent Qwen-to-Lean path can be measured without an API key or API charge.
