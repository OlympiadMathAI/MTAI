# MTAI va EMTAI · Hissa qo‘shish

## MTAI · Darslar uchun

[Dars bo‘yicha savol yoki taklif yuboring](https://github.com/OlympiadMathAI/MTAI/issues/new?template=dars.yml).
Qaysi qadam tushunarsiz bo‘lganini ayting. Boshqa yechim topsangiz,
uning nima uchun ishlashini yozing. Xabarlar hammaga ko‘rinadi. Shaxsiy
ma’lumotlarni kiritmang.

Yangi dars uchun [darslar ro‘yxati](lessons/README.md)dagi biror misolni
namuna sifatida oling. Masala shartini o‘zbek tilida aniq yozing, asosiy
g‘oyani tushuntiring va har bir qadamni asoslang. O‘quvchi o‘zi urinib
ko‘rishi uchun mashqlarni ishora va to‘liq yechimdan alohida bering.
O‘zingiz tuzgan yoki ulashish huquqiga ega bo‘lgan materiallarni yuboring.
Foydalanilgan manbalarni ko‘rsating.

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

For example, an internal angle bisector splits a side into two lengths
that add to the side length. With an external bisector, the difference
of the lengths matters. See the [worked triangle example](docs/evaluations/step-001.md#one-mathematical-example)
for the exact conditions. A diagram, counterexample or full proof can
help reviewers check your idea.

Issues are public. Credit any inspiration and share only material you
have permission to post. Label invented mistakes as examples. Keep
private problems and model responses out of issues. Public examples
stay out of the study's training and evaluation sets.

## Working branches

| Branch | Purpose | Start here |
| --- | --- | --- |
| [MTAI](https://github.com/OlympiadMathAI/MTAI/tree/MTAI) | Uzbek lessons, exercises and teaching materials | [Darslar](lessons/README.md) |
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
