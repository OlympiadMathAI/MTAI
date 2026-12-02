# Contributing to MTAI

Useful contributions include reproducible solver failures, small Lean proof
examples, better evaluation references, and carefully documented dataset filters.
Keep model generation and proof verification separate in code and reporting.

## Development

Use Python 3.11–3.13. The standard-library unit tests do not require model weights
or API keys:

```sh
python -m unittest discover -s tests -v
```

Install the pinned Lean toolchain before enabling the real compiler integration
checks with `MTAI_RUN_LEAN_INTEGRATION=1`. See [the verifier guide](docs/lean-verifier.md).
The optional `scripts/smoke_training.py` needs the direct trainer's dependencies
and uses a tiny random model, never the production adapter.

If you change files listed in `scripts/build_training_bundle.py`, regenerate the
standalone Kaggle notebook using `python scripts/build_kaggle_notebook.py`.
Keep committed notebooks free of saved outputs and credentials.

## Pull requests

Explain the concrete behavior change and include relevant verification. Add a
regression test when changing parsing, proof acceptance, generation routing, or
data separation. Do not silently relax the axiom audit, replace formal statements,
or label natural-language answers as verified.

Never commit API keys, downloaded weights, datasets, generated run artifacts, or
the private report archive. Preserve existing numbered evaluation reports; a new
experiment belongs in a new report. Training uses only explicitly selected free
compute. Do not add workflows that purchase compute or run model training on push.

## Reporting a problem

Include the command, Python/Lean versions, expected result, actual result, and a
small non-sensitive example. For a verifier issue, include the formal statement,
proof body, and diagnostics. Remove credentials and private problem text before
posting. A rejected valid proof can reflect this verifier's deliberately limited
syntax rather than a flaw in Lean.
