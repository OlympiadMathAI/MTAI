<div align="center">

# EMTAI · Experimental MTAI

**Can a small language model learn when a proof step is valid?**

[O‘zbekcha darslar](../lessons/README.md) · [Current study](evaluations/step-001.md) · [Findings](#where-the-project-stands) · [Run history](#measured-progress) · [Research agenda](EMTAI-ROADMAP.md) · [Quick start](#quick-start) · [Contribute](../CONTRIBUTING.md)

</div>

EMTAI is the research and engineering branch of [MTAI](../README.md).
We study how small language models write mathematical proofs in algebra,
combinatorics, geometry and number theory. We use
[Qwen2.5-Math-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct/tree/aafeb0fc6f22cbf0eaeed126eff8be45b0360a35)
to test training methods that could later be repeated on larger models.
The primary measure is **how many unfamiliar problems the model solves
unaided with a complete, valid proof**.

The **E** stands for *Experimental*. [Research development](https://github.com/OlympiadMathAI/MTAI/tree/EMTAI)
covers the code, model experiments, evaluation reports and Lean integration. Earlier
reports retain their MTAI names and identifiers. The Python package and
commands still use `mtai`.

## Current study · One changed hypothesis

In triangle $ABC$ with $AB > AC$, an angle bisector through $A$ meets
the line $BC$ at $D$. For either bisector, the angle bisector theorem gives
$BD/CD = AB/AC$. What follows?

| Hypothesis | Where is $D$? | Valid next step |
| --- | --- | --- |
| Internal bisector | Between $B$ and $C$ | $BD + CD = BC$ |
| External bisector | Beyond $C$, since $BD > CD$ | $BD - CD = BC$ |

The same deduction can be right in one proof and wrong in the other.
[Step 001](evaluations/step-001.md) asks whether learning this distinction
at the first mistake helps Qwen finish a new proof. We plan to compare the
original model, a model trained on correct next steps, and a model trained
to prefer a valid step over a specific mistake using
[Step-DPO](https://arxiv.org/abs/2406.18629).

**In preparation.** We have 12 proposed ideas across 24 training questions.
The next step is to collect Qwen’s own attempts. The example above illustrates
the method. We have no Step 001 training or evaluation results yet.

[Read the design](evaluations/step-001.md#proposed-comparison) ·
[Explore eight worked examples](../examples/step001.jsonl) ·
[Propose a mathematical idea](https://github.com/OlympiadMathAI/MTAI/issues/new?template=math-idea.yml)

## Where the project stands

Compare each adapter with the original Qwen **within its row**.
The two studies used different problems. A win means only the adapter
completed the proof. A loss means only the base did.

| Study | Panel | Base | Adapter | Wins / losses | Decision |
| --- | --- | ---: | ---: | ---: | --- |
| [Proof 001](evaluations/proof-001.md#locked-results) · 116 training proofs | Locked test | 2/100 | 3/100 | 2 / 1 | Missed the promotion threshold, paired $p = 0.50$ |
| [Proof 002](evaluations/proof-002.md#development-results) · 2,240 training proofs | Development | 25/100 | 1/100 | 0 / 24 | Stopped before the locked test |

Neither adapter earned promotion. **Run 001 remains the default solver.**
In Proof 002, 21 of the 24 lost proofs ended with tokens left in the budget.
Of 2,240 training problems, 2,112 came from 60 synthetic families. The [failure analysis](evaluations/proof-002.md#what-broke)
explains why these observations leave the cause open.

AI reviewers graded English proofs with model identities hidden. Reviewers
from the same model family may share blind spots. We score conclusions
and style separately. Lean checks formal proofs against the statement provided to it.

### What changes when tools help?

On a small set of integer steps, the [finite checker](evaluations/mixed-030.md)
blocked 19 wrong values and kept all five correct ones. It needed explicit
constraints for each problem. In [a separate comparison](evaluations/mixed-033.md),
writing an expression for a calculator recovered 8 of 18 errors. Guessing another
integer recovered none. These measurements cover individual steps and stay
separate from the unaided proof totals.

## Quick start

### Check the published results

From the repository root with Python 3.11–3.13, run the following offline check.
It uses the standard library and the public aggregate tables.

```sh
python scripts/check_proof_results.py
```

The command checks paired counts, checkpoint choices and the decisions above.
Regrading individual proofs would require the private questions, generations
and reviews. The reports document the scoring rules and their limitations.

[Proof 001 protocol](evaluations/proof-001-protocol.md) ·
[Locked counts](evaluations/proof-001-locked-aggregate.json) ·
[Proof 002 protocol](evaluations/proof-002-protocol.md) ·
[Development counts](evaluations/proof-002-dev-aggregate.json)

### Run the solver

[Get started locally](getting-started.md) with a small Lean proof,
run Qwen without an API key or add optional Gemini ideas. The default
adapter was trained on 405 examples using Soup 0.78 and rank-16 LoRA on
a free Kaggle T4. We keep weights, private panels and run archives out of Git.

## Three components, distinct jobs

```mermaid
flowchart LR
    P[Problem] --> Q[Qwen drafts a solution]
    P -. optional .-> G[Gemini suggests an idea]
    G --> Q
    S[Reviewed Lean statement] --> F[Qwen proposes a formal proof]
    Q --> F
    F --> L[Lean kernel and axiom audit]
    L --> R[Check result]
    L -. bounded repair .-> F
    L -. optional replan .-> G
```

A person must check that the Lean statement matches the original problem.
The [formal demonstration](formal-demo.md) distinguishes the verifier’s
performance on supplied examples from Qwen’s ability to generate Lean proofs.

[Architecture](architecture.md) · [Lean verifier](lean-verifier.md) ·
[Model and training](training.md) · [Project status](STATUS.md)

## Measured progress

![Matched comparisons from EMTAI studies, with changes relative to each baseline](assets/run-history.svg)

The charts group comparable runs. For example, [Pilot 004](evaluations/report-005.md)
gained 13 complete solutions on a broader set of 173 questions, while its
level-5 score fell from 22/40 to 19/40. This is a separate task from the
proof trials above.

[All reports](evaluations/README.md) · [Run names and exact scores](evaluations/run-history.md) ·
[How charts update](evaluations/progress.md#run-history)

<details>
<summary>Training sizes, individual runs and diagnostic charts</summary>

![Run register with training sizes, comparisons and a worked example](assets/run-register.svg)

![Complete solutions grouped by test](assets/evaluation-progress.svg)

![Reference and candidate scores for individual diagnostic tasks](assets/training-diagnostics.svg)

[Original model and pilot scores](evaluations/progress-table.md)

</details>

## Contribute and cite

An especially useful contribution is a tempting deduction and the exact
condition it needs. [Share an Olympiad idea](../CONTRIBUTING.md#share-an-olympiad-idea)
or [report a reproducibility issue](../CONTRIBUTING.md#report-a-reproducibility-issue).
Public examples stay outside the held-out panels.

For software citations, use [CITATION.cff](../CITATION.cff). When quoting a result,
also link the study report at the commit you used and identify the panel and metric.
