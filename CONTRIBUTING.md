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

## Updating evaluation progress

Add each completed public `docs/evaluations/*-results.json` to
[`progress-series.json`](docs/evaluations/progress-series.json) with its report
label, scope, completion-status checks and JSON Pointer paths for complete counts
and denominators. The chart reads these source counts directly. New unregistered
reports fail validation instead of being silently omitted.

Run `python scripts/build_evaluation_chart.py --validate-only` to check the data.
The Evaluation chart workflow renders pull requests and commits refreshed SVG
and score-table files after relevant changes reach `main`. It does not train or
evaluate a model. See [chart maintenance](docs/evaluations/progress.md).

## Reporting a problem

Include the command, Python/Lean versions, expected result, actual result, and a
small non-sensitive example. For a verifier issue, include the formal statement,
proof body, and diagnostics. Remove credentials and private problem text before
posting. A rejected valid proof can reflect this verifier's deliberately limited
syntax rather than a flaw in Lean.
