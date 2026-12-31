# Contributing to MTAI and EMTAI

## MTAI · Lessons and teaching materials

[Ask a question, flag a mistake or suggest a topic](https://github.com/OlympiadMathAI/MTAI/issues/new?template=dars.yml).
Name the lesson and point to the first step that was unclear. If you found
another solution, explain why it works. Issues are public, so please leave
out personal information.

We publish lessons in English for students and teachers in the Uzbek
community. Use an [existing lesson](lessons/README.md) as a guide.

- State the problem and its assumptions. Explain how a student might discover the key idea.
- Justify each step. Include equality cases, counterexamples or a diagram when they help.
- Explain a common mistake. Give two exercises with hints and solutions that readers can open separately.
- Credit your sources. Share only original work or material you have permission to publish.

For a [camp handout](lessons/handouts/README.md), edit the chapter first.
Keep each numbered question with its own hint and proof. Update
[the source guide](lessons/handouts/archive.md) when changing the connection
to a historical problem, or the [graph references](lessons/handouts/graphs/README.md)
for a graph sheet. Run `python scripts/build_camp_handouts.py` in the project
environment with Tectonic 0.17.0 and Poppler's `pdfinfo` on PATH. The first
build downloads TeX resources to `.cache/tectonic`. Use `--offline --check`
to compare a cached rebuild with the committed PDFs and `print.json`.
Inspect the page breaks, formulas and links. Each student sheet needs
one side of A4. Keep worked solutions in the separate two-pages-per-sheet key.

For a [practice library](lessons/library/README.md) correction, name the
assignment code and question number. Follow the [build instructions](scripts/lesson_library/README.md)
to update the source and regenerate the book. Keep the public exercises
separate from research and evaluation data.

For [hard problems](lessons/hard/README.md), use the problem code and
identify the first step that needs attention. Check edge cases, equality
conditions and both directions of any classification. Follow the
[book build notes](scripts/lesson_library/hard-book.md) after a correction.

## EMTAI · Research and implementation

[EMTAI](docs/EMTAI.md) welcomes reproducible solver failures, small
Lean examples, improved references and careful evaluation design.
Keep model generation and proof checking separate. Published lessons
and teaching examples must stay outside held-out evaluations. Never
copy a student’s private submission into a research dataset.

## Share an Olympiad idea

[Step 001](docs/evaluations/step-001.md) asks whether Qwen can learn
when a deduction applies. [Propose a mathematical idea](https://github.com/OlympiadMathAI/MTAI/issues/new?template=math-idea.yml)
in plain language or LaTeX. A few lines are enough to start.

1. Give an original problem and change one hypothesis.
2. Identify the last line of reasoning that works in both versions.
3. Explain which step follows in each version and why it fails in the other.

In a triangle with unequal sides adjacent to a vertex, the internal angle
bisector meets the opposite side between its endpoints. The two distances
to those endpoints add up to the side length. The external bisector meets
the extended line outside the side, so the larger distance minus the
smaller one equals the side length. See the [worked triangle example](docs/evaluations/step-001.md#one-mathematical-example)
for the exact conditions. A diagram, counterexample or full proof can
help reviewers check your idea.

Issues are public. Credit any inspiration and share only material you
have permission to post. Label invented mistakes as examples. Keep
private problems and model responses out of issues. Public examples
stay out of the study's training and evaluation sets.

## Working branches

| Branch | Purpose | Start here |
| --- | --- | --- |
| [MTAI](https://github.com/OlympiadMathAI/MTAI/tree/MTAI) | English lessons for the Uzbek community, exercises and teaching materials | [Lessons](lessons/README.md) |
| [EMTAI](https://github.com/OlympiadMathAI/MTAI/tree/EMTAI) | Solver implementation, experimental methods and reports | [Research guide](docs/EMTAI.md) |
| [main](https://github.com/OlympiadMathAI/MTAI) | Shared public homepage and reviewed releases | [Roadmap](docs/ROADMAP.md) |

Submit teaching changes against `MTAI` and technical changes against
`EMTAI`. Publish reviewed changes to `main` through a pull request, keeping
the teaching homepage on `main` and the technical introduction on `EMTAI`.
Training scripts still use the package name `mtai`.

## Development

Use Python 3.11–3.13. The standard-library unit tests do not require model weights
or API keys.

```sh
python -m unittest discover -s tests -v
```

For the two proof studies, `python scripts/check_proof_results.py`
checks the public counts using only the standard library. The optional
cached-sampling test uses the inference dependencies in
[`requirements-inference.txt`](requirements-inference.txt). An environment
with Transformers 4.57.1 lacks the cache interface that test exercises.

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
the private report archive. Preserve existing numbered evaluation reports. Each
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

## Report a reproducibility issue

Link the report or code at the commit you checked. Include the command,
relevant Python or Lean versions, expected result and what you observed.
For a score discrepancy, identify the study, split, metric, numerator
and denominator. A short calculation from public data can be enough
to reproduce the issue. Distinguish unaided and tool-assisted results.

For a verifier issue, include a small public formal statement, proof
body and diagnostics. The verifier accepts a limited subset of Lean
syntax. Remove credentials, private problem text and personal paths
before posting.
