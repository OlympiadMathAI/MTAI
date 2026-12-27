<div align="center">

# EMTAI · Experimental MTAI

**Can a small language model learn when a proof step applies and use it to finish an unfamiliar proof?**

[Research plan](docs/EMTAI-ROADMAP.md) · [Results](docs/evaluations/README.md) · [Implementation](docs/architecture.md) · [MTAI lessons](https://github.com/OlympiadMathAI/MTAI/tree/MTAI/lessons)

</div>

**EMTAI** is the experimental branch of MTAI. The **E** stands for
*Experimental*. We study mathematical reasoning in algebra, combinatorics,
geometry and number theory with **Qwen2.5-Math-1.5B-Instruct**.

For students and teachers in the Uzbek community, MTAI offers
[free Olympiad lessons](https://github.com/OlympiadMathAI/MTAI/tree/MTAI/lessons)
and a [teacher guide](https://github.com/OlympiadMathAI/MTAI/blob/MTAI/lessons/oqituvchi.md)
in English.

## Current experiment · Step 001

Changing a hypothesis can reverse which deduction is valid.
[An angle bisector example](docs/EMTAI.md#current-study--one-changed-hypothesis)
illustrates the idea. We plan to compare the pinned base, supervised training
on correct steps and step-level preference training. The primary outcome is
a complete unaided proof on a new problem, graded blind.

**In preparation.** We have drafted 24 training questions. The next step is
to collect Qwen’s first attempt at each one. Step 001 has no model scores yet. A larger-model
replication depends on a successful locked comparison.

[Study design](docs/evaluations/step-001.md) · [Worked examples](examples/step001.jsonl) ·
[Propose a pair](https://github.com/OlympiadMathAI/MTAI/issues/new?template=math-idea.yml)

## Evidence

| Study | Complete proofs on each study’s panel | Decision |
| --- | --- | --- |
| [Proof 001](docs/evaluations/proof-001.md#locked-results) | Original 2/100, adapter 3/100 on the locked panel | Missed promotion |
| [Proof 002](docs/evaluations/proof-002.md#development-results) | Original 25/100, adapter 1/100 on a different development panel | Stopped before the locked test |

Run 001 remains the default solver. The two trials used different panels.
The [research overview](docs/EMTAI.md) explains the paired counts, reviewer
limitations and separate results for tool-assisted steps.

Check the aggregate arithmetic offline with Python 3.11–3.13.

```sh
python scripts/check_proof_results.py
```

## Implementation

| Task | Start here |
| --- | --- |
| Run Qwen locally | [Setup and examples](docs/getting-started.md) · [Python package](mtai/) |
| Prepare paired deductions | [Step 001 compiler](mtai/step001.py) · [Offline tests](tests/test_step001.py) |
| Understand training | [Soup and LoRA](docs/training.md) · [Notebooks](notebooks/) |
| Inspect tool use | [Calculator and solver workflow](docs/architecture.md) · [Lean 4 checks](docs/lean-verifier.md) |
| Review prior runs | [Run history](docs/evaluations/run-history.md) · [Project status](docs/STATUS.md) |

![Matched comparisons and changes relative to each baseline](docs/assets/run-history.svg)

The original package name `mtai`, study identifiers and archive paths remain
stable. Published lessons stay outside held-out evaluations.

[Shared roadmap](docs/ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Citation](CITATION.cff)
