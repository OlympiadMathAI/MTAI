<div align="center">

# MTAI

**Ideas. Solutions. Checked proofs.**

A math research project connecting Gemini, a locally fine-tuned Qwen model, and Lean 4.

[Project status](docs/STATUS.md) · [Quick start](#quick-start) · [Architecture](docs/architecture.md) · [Training](docs/training.md) · [Evaluation](docs/evaluations/README.md) · [Roadmap](docs/ROADMAP.md)

![Stage: experimental](https://img.shields.io/badge/stage-experimental-6c63ff)
![Qwen2.5-Math 1.5B](https://img.shields.io/badge/Qwen2.5--Math-1.5B-2563eb)
![Lean 4.36.0](https://img.shields.io/badge/Lean-4.36.0-16a34a)

</div>

MTAI separates mathematical exploration, solution generation, and formal checking.
Use all three components together, run Qwen without an API key, or check a supplied
Lean proof without loading either language model.

## Where the project stands

**Pilot 004 training and its separate test are complete.** The selected Qwen
checkpoint solved **26/32 questions completely**, compared with **23/32 for the
original base**. It remains experimental; the default adapter is unchanged.

| Workstream | Current position |
|---|---|
| Training and evaluation | Four reports preserve the initial experiment, the 10,125-problem run, and two controlled pilots. [Read the results](docs/evaluations/README.md). |
| Broader testing · running | [Report 005](docs/evaluations/report-005.md) is running as saved private Kaggle version 1 on free T4 compute: **173 frozen questions**, including 78 labeled level 4/5, for **346 planned responses** from the unchanged step-14 checkpoint and original base. **Results pending.** |
| Lean verification | The checker and bounded repair loop are implemented. Controlled fixtures passed 5/5 true statements; actual Qwen proposals passed 0/5. Valid Lean generation remains open work. |

These are small, assistant-graded math comparisons, not certified general
accuracy. [Completed work and next steps](docs/STATUS.md) ·
[Broader evaluation plan](docs/evaluations/broader-evaluation-plan.md)

## Three components, distinct jobs

| Component | Role | Output |
|---|---|---|
| **Gemini** · optional | Suggest approaches, useful lemmas, and constructions | Ideas for the solver |
| **Qwen** · local | Draft a solution and, when requested, propose a Lean proof | Unverified candidate |
| **Lean 4** · local | Check the proof against an explicit formal statement | Compiler result and axiom audit |

```mermaid
flowchart LR
    P[Problem] --> Q[Qwen solution]
    P -. optional .-> G[Gemini ideas]
    G --> Q
    S[Human-reviewed Lean statement] --> F[Candidate Lean proof]
    Q --> F
    F --> L[Lean kernel + axiom audit]
    L --> R[Verified statement or rejection]
```

**Verification has a precise scope:** Lean checks the supplied formal theorem.
A person must confirm that theorem represents the original problem. An English
answer, a model's confidence, or successful generation alone is never a verified
proof. The current verifier uses Lean's bundled `Std` library; Mathlib integration
and broader automatic formalization are future work.

## Quick start

Clone the repository and use Python 3.11–3.13 in a virtual environment:

```sh
git clone https://github.com/OlympiadMathAI/MTAI.git
cd MTAI
python -m venv .venv
# Activate .venv using your shell's activation command.
```

### 1. Check a proof — no model or API required

Install the pinned Lean toolchain. On Windows x64:

```sh
python scripts/install_lean.py
python -m mtai verify --statement-file lean/examples/add_zero.statement --proof-file lean/examples/add_zero.proof
```

The installer downloads the official release into `.cache/lean/` and checks its
SHA-256. For Linux/macOS, toolchain configuration, supported syntax, and rejected
proof examples, see the [Lean verifier guide](docs/lean-verifier.md).

### 2. Solve with local Qwen

```sh
python -m pip install -r requirements-inference.txt
python -m mtai solve --adapter outputs/math-soup --problem "Prove that the sum of two even integers is even."
```

The trained adapter must already be present at `outputs/math-soup/`; it is not
distributed in Git. Follow the [free-GPU training guide](docs/training.md) to build
your own. The first local inference downloads the pinned base weights; add
`--offline` once they are cached. CPU inference works but can be slow.

To request a formal proof, add `--statement-file` with a reviewed Lean proposition.
To check an existing proof alongside a solution, also add `--proof-file`.
Generated proof attempts can fail: the current Qwen adapter was trained on
natural-language mathematics, not Lean proof data.
Add `--proof-repair-attempts 2` to let Qwen revise rejected proofs using Lean's
diagnostics while keeping the supplied theorem unchanged. Repairs are disabled
by default; see the [bounded repair guide](docs/lean-verifier.md#bounded-proof-repair).

### 3. Add Gemini ideas

```sh
python -m pip install -r requirements.txt
# Set GEMINI_API_KEY and GEMINI_MODEL in your environment or local .env.
python -m mtai solve --gemini --adapter outputs/math-soup --problem "Your math problem"
```

Choose a Gemini model available to your account using `GEMINI_MODEL` or
`--gemini-model`. Gemini is explicitly enabled per run; the local Qwen and Lean
paths do not need its key. Keep API use within your account's free quota. MTAI
does not buy compute, start training, or enable billing.

Each run saves its inputs, candidate text, verification evidence, and `result.json`
in a new directory under `outputs/mtai/`. See [architecture and result semantics](docs/architecture.md).

## The current model

| Item | Configuration |
|---|---|
| Base | [`Qwen/Qwen2.5-Math-1.5B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct) · approximately 1.5B parameters |
| Revision | [`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct/tree/aafeb0fc6f22cbf0eaeed126eff8be45b0360a35) |
| Fine-tuning | Soup 0.78.0 · LoRA rank 16 · one epoch on a free Kaggle T4 |
| Initial data | NuminaMath-1.5 · 405 optimizer examples, 45 internal validation, 50 held out |
| Run 002 | [Completed: 10,125 training problems, 1,266 steps](docs/training-run-002.md) on a free T4; separate adapter, [evaluated in Report 002](docs/evaluations/report-002.md) |
| Pilot 003 | [Locked test complete](docs/evaluations/report-003.md); 27/32 complete solutions versus 28/32 for base; adapter remains experimental |
| Pilot 004 | [Locked test complete](docs/evaluations/report-004.md): selected step 14 completed **26/32 solutions versus 23/32 for base**; 315 training examples, 35 internal validation; adapter remains experimental |
| Report 005 | [Broader evaluation running](docs/evaluations/report-005.md): 173 frozen questions for the same base and step-14 adapter; no new training, results pending |

This is a fine-tuned Qwen model. Gemini is a separate idea provider, and Lean is
a proof assistant; neither is part of the saved LoRA weights.

## Measured progress

Report 002 compares all three variants on the same 160 questions with a fixed
inference budget. These are assistant-graded English solutions, not Lean proofs.

| Report 002 | Base Qwen | Run 001 · 405 examples | Run 002 · 10,125 examples |
|---|---:|---:|---:|
| Correct final answers | 85/140 (60.7%) | 89/140 (63.6%) | 64/140 (45.7%) |
| Complete solutions | **87/160 (54.4%)** | **84/160 (52.5%)** | **61/160 (38.1%)** |
| Valid complete proofs | 11/20 | 1/20 | 5/20 |

**Run 002 regressed overall despite more training data.** It improved proof
performance over Run 001 but remained below base Qwen. The two adapters were
trained independently from the base. One missing-diagram item remains in the
frozen denominators without credit; the report documents this and other grading
limitations. [Read Report 002 →](docs/evaluations/report-002.md)

[Report 003](docs/evaluations/report-003.md) found **27/32 complete solutions for
the selected Pilot 003 checkpoint versus 28/32 for base** on a separate locked
test; both gave 29/32 correct final answers. The earlier development gain of
16/24 versus 14/24 complete solutions was not confirmed. On the 12 harder
level-4/5 test questions, complete solutions were 8/12 versus 9/12. This small,
assistant-reviewed comparison does not establish broad performance; no checkpoint
was reselected and the adapter was not promoted.

[Report 004](docs/evaluations/report-004.md) found **26/32 complete solutions for
Pilot 004 step 14 versus 23/32 for base** on its separate locked test. Correct
answers were 27/32 versus 23/32; complete solutions on 13 harder level-4/5
questions were 8/13 versus 7/13. The checkpoint gained three complete solutions
and lost none. It was selected before testing from a three-way development tie
(27/32 versus 26/32 for base). This small assistant-reviewed result is promising;
no checkpoint was reselected and the default model remains unchanged.

[Report 005](docs/evaluations/report-005.md) is running as saved private Kaggle version 1.
Reference review retained 173 of 192 candidates for a separate broader test.
The 19 exclusions include correct-answer references with source typos, domain
ambiguities or incomplete arguments; they are not 19 incorrect final answers.
Preparation establishes no model accuracy result.

[Report 001](docs/evaluations/report-001.md) is preserved separately: 3/8 complete
solutions for Run 001 versus 2/8 for base on an earlier eight-question diagnostic.
Its questions and inference settings differ, so the percentages are not directly
comparable across reports.

## Explore the project

| Guide | Contents |
|---|---|
| [Project status](docs/STATUS.md) | Completed work, current focus, and pending decisions |
| [Architecture](docs/architecture.md) | Component boundaries and result states |
| [Lean verifier](docs/lean-verifier.md) | Installation, proof format, and trust boundary |
| [Qwen to Lean demonstration](docs/formal-demo.md) | Controlled checks and saved model proposals against fixed statements |
| [Training & inference](docs/training.md) | Soup, Kaggle/Colab notebooks, local model export |
| [Evaluation reports](docs/evaluations/README.md) | Preserved results and comparisons |
| [Broader evaluation plan](docs/evaluations/broader-evaluation-plan.md) | Frozen Report 005 suite and the running comparison |
| [Roadmap](docs/ROADMAP.md) | Larger datasets, proof training, and future evaluations |
| [Contributing](CONTRIBUTING.md) | Development checks and useful contributions |
| [Project references](docs/project-inspiration.md) | Projects that informed this presentation |

```text
mtai/          CLI, model providers, orchestration, Lean verifier
lean/          pinned toolchain and small proof examples
notebooks/     free Kaggle and Colab training workflows
tests/         regression and optional real-Lean integration checks
docs/          architecture, training, roadmap, evaluation summaries
```

Weights, datasets, credentials, generated runs, and full private report archives
are excluded from Git. In the original Windows workspace, files remain under
`D:\MTAI\math-core-solver`; run `. D:\MTAI\Set-MtaiEnvironment.ps1` before local
commands to keep caches and temporary files there. The GitHub rename does not
change this local folder.
