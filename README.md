<div align="center">

# MTAI

**Ideas. Solutions. Checked proofs.**

A math research project connecting Gemini, a locally fine-tuned Qwen model, and Lean 4.

[Project status](docs/STATUS.md) · [Run history](#measured-progress) · [Quick start](#quick-start) · [Architecture](docs/architecture.md) · [Training](docs/training.md) · [Evaluation](docs/evaluations/README.md) · [Roadmap](docs/ROADMAP.md)

![Stage: experimental](https://img.shields.io/badge/stage-experimental-6c63ff)
![Qwen2.5-Math 1.5B](https://img.shields.io/badge/Qwen2.5--Math-1.5B-2563eb)
![Lean 4.36.0](https://img.shields.io/badge/Lean-4.36.0-16a34a)

</div>

MTAI separates mathematical exploration, solution generation, and formal checking.
Use all three components together, run Qwen without an API key, or check a supplied
Lean proof without loading either language model.

## Where the project stands

**[Proof 002](docs/evaluations/proof-002.md) · Stopped at development.**
Across two passes over 2,240 proofs, the best checkpoints tied at
**1/100** complete proofs. Original Qwen earned **25/100** on the same
questions. Step 140, one quarter into the first pass, lost 24 proofs and gained none.
Every model scored 0/40 at levels 4 and 5 combined. The locked test stayed
closed and Run 001 remains the default.
[All paired results](docs/evaluations/proof-002.md#development-results)

**[Proof 001](docs/evaluations/proof-001.md) · Earlier locked comparison.**
On 100 new problems, the selected adapter earned **3 complete proofs**
and the original Qwen model earned **2**. Both scored 0/32 at level 5.
The gain fell short of the five required for promotion. The comparison
used no calculator, checker, exact completion or Lean assistance.

**Did a conceptual hint help Qwen?** In [Mixed 037](docs/evaluations/mixed-037.md),
Qwen verified **10/24** intermediate integers with its own plan, **11/24**
with a supplied phrase and **12/24** with a short explanation added.
The explanation changed nine calculations and fixed one additional step.

**Can Qwen use a supplied hint?** In [Mixed 036](docs/evaluations/mixed-036.md),
Qwen verified **12/24** intermediate integers with its own choice of phrase.
An evaluator-supplied phrase raised the assisted total to **13/24**.
Qwen wrote identical calculations on 14 of 15 retries.

**Did excluding digits help Qwen identify the right condition?** In
[Mixed 035](docs/evaluations/mixed-035.md), Qwen quoted the decisive word
in **2 of 18** retries, up from **0**. Both planners recovered the same
single step, finishing at **7/24** verified integers. Without planning,
Qwen finished at **6/24**.

**Does a short plan help Qwen choose a formula?** In [Mixed 034](docs/evaluations/mixed-034.md),
Qwen recovered **8 of 22** mistakes with a plan and **7 of 22** with the
calculation alone. Every plan quoted a number. None quoted the word that
changed the problem. Planning remains optional.

**Can Qwen adapt a formula when the problem changes?** In [Mixed 033](docs/evaluations/mixed-033.md),
writing an expression recovered **8 of 18** mistakes. A fresh integer guess
recovered **0**. The expression method finished at **14/24** verified steps,
but got all four versions right in just **2 of 6** problem families.

**Does writing the calculation help?** In [Mixed 032](docs/evaluations/mixed-032.md),
Qwen wrote an expression for the exact calculator and recovered **6 of 19**
rejected steps. A fresh integer guess recovered **2 of 19**. Including the
five initial successes, that gives **11/24 vs 7/24** verified intermediate
values. Both methods missed all six number theory steps.

**Can Qwen fix a rejected step with a hint?** In [Mixed 031](docs/evaluations/mixed-031.md),
Qwen got 3 of 24 intermediate integers right. On the other 21, a second
attempt fixed none, even when the verifier said whether the guess was too
high or too low. The verifier blocked every incorrect retry. Retries remain
off by default.

**Can we catch a wrong number before Qwen uses it?** On 24 new
development questions, Qwen got five intermediate values right. A finite
checker kept all five and blocked the other 19. The checker needs
explicit constraints for each problem. It cannot verify an entire proof.
[Mixed 030 results and local example](docs/evaluations/mixed-030.md)

**Does starting with an equation help?** On 24 development questions,
the original prompt produced one useful fact. The new prompt produced
ten, but 13 responses contained a math error. We kept it optional.
[Mixed 029 results](docs/evaluations/mixed-029.md)

**Did a short observation help Qwen check a step?** On 48 new questions,
the checker judged both proposals correctly 19 times on its own and
18 times after reading an observation. It accepted fewer mistakes
(28 → 9) but rejected more valid steps (9 → 33). All 48 observations
hit the token limit. [Mixed 028 results](docs/evaluations/mixed-028.md)

**Does seeing both steps help Qwen choose?** On 48 new questions,
scoring each step separately ranked the valid step higher **35 times**.
Direct comparison picked it in both orders **11 times**. On 29 questions
the model picked the same position after the steps swapped. The checker
remains experimental. [Mixed 027 results](docs/evaluations/mixed-027.md)

**Can Qwen spot a bad step when a given changes?** Three independently
trained checkers each ranked the valid step higher in **30 of 32 pairs**.
When judging steps one at a time, they accepted the valid step and rejected
the mistake in **23, 23 and 19 pairs**. The previous checker got **23**
on the same questions. All three repeated ten mistakes, so we kept the
default solver unchanged.
[Mixed 026 results](docs/evaluations/mixed-026.md) ·
[Binary and digit checkers](docs/evaluations/mixed-025.md)

**Did repair practice help Qwen write proofs?** In Mixed 018, original
Qwen and all four checkpoints completed the same **1 of 24** proofs.
On a different set of 12 problems in Mixed 019, each model repaired one
faulty step and completed zero independent proofs.
[Early proof studies](docs/evaluations/mixed-010-018.md) ·
[Repair and step checks](docs/evaluations/mixed-019-022.md)

**A checked route from factors to integer solutions.** For a narrow
family of equations, Qwen can propose factors, retry once with the
variables exchanged and pass a verified identity to an exact divisor
search. Lean checks whether the resulting list includes every solution.
On 24 fresh equations, 007 gave **10/24** exact first answers in ordinary
form. With the calculator and retry, the system verified **21/24**
solution sets, including **17 empty sets**.
[Results and limitations](docs/evaluations/coefficient-009.md) · [Run locally](docs/architecture.md#complete-and-check-an-integer-solution-set)

**Reinforcement after paired training.** On 24 fresh equations,
unaided factorizations rose from 6 to 7 in rearranged form and
from 8 to 12 in ordinary form. With a consistent prompt and verified
arithmetic the system reached **20/24**. Only four equations passed
in both forms unaided. [Identity RL 007](docs/evaluations/identity-rl-007.md)
· [Why valid divisor pairs still disappear](docs/evaluations/factor-pair-decisions.md)

**Training on two forms of the same equation helped, with a trade-off.**
Qwen solved **5/24** rearranged equations, up from **0/24**. Across
five ways of asking each question, it improved from **22 to 30 correct
answers out of 120**. Reversing just the order of the linear terms
still gave only **2/24**. With ordinary wording and a calculator, the
earlier adapter remains stronger. [Identity Format 006](docs/evaluations/identity-format-006.md)

**Rearranging an equation still trips up Qwen.** On the same 128
prompts, reinforcement learning raised correct factorizations from
**27 to 29**. Qwen solved 28 of 64 equations in ordinary form and
just one in rearranged form. Recalculating the constant after checking
all four coefficients raised the assisted count to **51/128**.
The new adapter remains optional. [Identity RL 005 report](docs/evaluations/identity-rl-005.md)

**Isolating the algebra step.** On new equations, Qwen produced
**8/64** correct factorizations unaided and **11/64** with the
calculator. All eight unaided successes used ordinary wording.
[Identity 004](docs/evaluations/identity-004.md) also shows how
often an earlier adapter could finish a proof when given that step.

**The first proof step still fails.** Pilot 004 and a new supervised
adapter each scored **0/48** on guided factorization proofs. Training
helped all 48 responses finish. Of the 42 that matched the required
format, none gave the right identity. [Proof report and next steps](docs/evaluations/factor-proof-003.md)

**Choosing between two calculations.** After a second reinforcement
learning experiment, Qwen picked the right expression on all four
variants of **20/48 stories**, up from **17/48**. Every changed answer
moved from A to B. The gain may reflect less bias toward the first
option. The default solver is unchanged. [Selector RL 002 report](docs/evaluations/selector-rl-002.md)

**Calculator planning improved, and the first RL run tied the prompt
baseline.** On 72 held-out arithmetic questions, asking Qwen which
inputs belong raised correct requests from **59 to 64**. With the
same prompt, the trained planner scored **64** again. Fully supported
solutions on a 24-question subset went from **17 to 19 to 19**.
The planner adapter is optional. [Before training](docs/evaluations/planner-rl-001-before.md)
· [Results and error analysis](docs/evaluations/planner-rl-001-after.md)
· [Offline use](docs/training.md#calculator-planner-experiment)

**The Olympiad proof comparison is complete: both models scored 0/12 complete
valid proofs.** [Proof evaluation 001](docs/evaluations/olympiad-proof-dev-001.md)
reviewed all 24 responses, with 12 separate test problems still reserved.
On four of the missed problems, Pilot 004 scored **0/4 unaided and 0/4 with
one hint each**. [One-hint follow-up](docs/evaluations/olympiad-proof-dev-001.md#one-hint-follow-up)

**Report 005 remains a separate broader comparison.** The unchanged Pilot
004 step-14 checkpoint produced **135/173 complete solutions (78.03%)**, versus
**122/173 (70.52%) for the original base**. The gain is concentrated: Algebra
accounts for 12 of the 13 net additional solutions, while level 5, Number Theory
and Prealgebra declined. The checkpoint remains experimental; the default
adapter is unchanged.

| Workstream | Current position |
|---|---|
| Training and evaluation | Five reports preserve the initial experiment, the larger run, two controlled pilots and the broader test of unchanged Pilot 004. [Read the results](docs/evaluations/README.md). |
| Broader testing · reviewed | [Report 005](docs/evaluations/report-005.md): **135/173 complete solutions versus 122/173** for base; correct answers **146/173 versus 131/173**. Level-5 complete solutions fell to **19/40 from 22/40**. No promotion or new training. |
| Olympiad proof development | Both models scored **0/12 complete proofs**. Giving Pilot 004 one hint on each of four previously missed problems yielded **0/4 complete proofs**. [Results and feedback](docs/evaluations/olympiad-proof-dev-001.md#one-hint-follow-up) |
| Lean verification | The checker and bounded repair loop are implemented. Controlled fixtures passed 5/5 true statements; actual Qwen proposals passed 0/5. Valid Lean generation remains open work. |

These are small, assistant-graded math comparisons, not certified general
accuracy. [Completed work and next steps](docs/STATUS.md) ·
[Broader evaluation plan](docs/evaluations/broader-evaluation-plan.md)

## Three components, distinct jobs

| Component | Role | Output |
|---|---|---|
| **Gemini** · optional | Suggest an approach and, when enabled, rethink it after a failed proof | Ideas for the solver |
| **Qwen** · local | Draft a solution, propose a Lean proof and use diagnostics to repair it | Unverified candidate |
| **Lean 4** · local | Check the proof against an explicit formal statement | Compiler result and axiom audit |

```mermaid
flowchart LR
    P[Problem] --> Q[Qwen solution]
    P -. optional .-> G[Gemini ideas]
    G --> Q
    S[Human-reviewed Lean statement] --> F[Qwen proposes a Lean proof]
    Q --> F
    F --> L[Lean kernel + axiom audit]
    L --> R[Verification result]
    L -. local repair .-> F
    L -. optional new approach .-> G
```

**Lean checks the supplied formal theorem.** A person must confirm that the
theorem represents the original problem. The English solution remains
unverified. The verifier uses Lean's bundled `Std` library. Mathlib integration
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
The current Qwen adapter was trained on natural-language mathematics and
can struggle to produce valid Lean syntax.
Add `--proof-repair-attempts 2` to let Qwen revise rejected proofs using Lean's
diagnostics while keeping the supplied theorem unchanged. Repairs are disabled
by default. See the [bounded repair guide](docs/lean-verifier.md#bounded-proof-repair).

### 3. Add Gemini ideas

```sh
python -m pip install -r requirements.txt
# Set GEMINI_API_KEY and GEMINI_MODEL in your environment or local .env.
python -m mtai solve --gemini --adapter outputs/math-soup --problem "Your math problem"
```

Choose a Gemini model available to your account using `GEMINI_MODEL` or
`--gemini-model`. The local Qwen and Lean paths work without a Gemini key.
Keep API use within your account's free quota. MTAI
does not buy compute, start training, or enable billing.

### 4. Let Qwen repair a proof and Gemini suggest a new approach

With the dependencies above, try the [addition theorem](lean/examples/add_zero.statement)
using the pinned Qwen base model. This example works without a trained adapter.

```sh
python -m mtai solve --base-model Qwen/Qwen2.5-Math-1.5B-Instruct --revision aafeb0fc6f22cbf0eaeed126eff8be45b0360a35 --problem "Prove that adding zero to a natural number leaves it unchanged." --statement-file lean/examples/add_zero.statement --gemini --proof-repair-attempts 1 --gemini-replans 1
```

Gemini suggests a strategy. Qwen writes a solution and a proof. If Lean rejects
the proof, Qwen gets one local repair. If that fails or repeats a proposal,
Gemini can suggest a different strategy and Qwen starts over on the same theorem.
This example allows at most **two Gemini requests and four proof attempts**.
With `--gemini` alone, MTAI requests ideas once. See the
[loop diagram](docs/architecture.md) and [what Gemini receives](docs/lean-verifier.md#asking-gemini-for-a-new-plan).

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
| Report 005 | [Broader evaluation complete](docs/evaluations/report-005.md): same step-14 adapter **135/173 complete solutions versus 122/173** for base, with level-5 and topic regressions; default unchanged |

This is a fine-tuned Qwen model. Gemini is a separate idea provider, and Lean is
a proof assistant; neither is part of the saved LoRA weights.

## Measured progress

![Four line graphs on matched tests and the change in each study](docs/assets/run-history.svg)

Each line follows the same questions. The marks below show how much each
study gained or lost against its own reference. For example, Pilot 004
gained 13 complete solutions on 173 questions but lost three on the
40 questions labeled level 5.

[**Every run and its source report**](docs/evaluations/run-history.md) ·
[Full-size register](docs/assets/run-register.svg) ·
[How the charts update](docs/evaluations/progress.md#run-history)

<details>
<summary>Run names, training examples, scores and checker variants</summary>

![Training sizes, changes, reference scores, results and a worked step-checking example](docs/assets/run-register.svg)

</details>

<details>
<summary>Complete solutions and targeted experiments by test</summary>

![MTAI evaluation progress by test](docs/assets/evaluation-progress.svg)

[Exact scores for the first runs and pilots](docs/evaluations/progress-table.md)

![Correct answers for the reference and candidate models in each study](docs/assets/training-diagnostics.svg)

Each row uses its own grading rule. The change column counts additional
successes on the same questions. The identity studies score a single
algebra step without calculator corrections. [Mixed 023](docs/evaluations/mixed-023.md)
and [Mixed 024](docs/evaluations/mixed-024.md) compare each checker
with its predecessor on the same evaluation prompts.
[Mixed 025](docs/evaluations/mixed-025.md) compares the learned binary
layer with a frozen layer and with digit prediction on new questions.
[Mixed 026](docs/evaluations/mixed-026.md) compares three new training
seeds with the previous digit checker on the same 32 held-out pairs.
[Mixed 027](docs/evaluations/mixed-027.md) compares two ways of choosing
a step on 48 new questions, then tests a cutoff for standalone decisions.
[Mixed 028](docs/evaluations/mixed-028.md) adds a generated observation
before each verdict. A complete pair means judging both proposals
correctly. In Mixed 028 both can be valid or both can be wrong.
[Mixed 029](docs/evaluations/mixed-029.md) measures the usefulness of the
generated observations themselves on 24 development questions.
[Mixed 030](docs/evaluations/mixed-030.md) tracks correct integer values
passed on and incorrect ones blocked on a separate development set.
[Mixed 031](docs/evaluations/mixed-031.md) compares two kinds of retry
on exactly the same rejected values.
[Mixed 032](docs/evaluations/mixed-032.md) compares fresh attempts with
and without the exact calculator.
[Mixed 033](docs/evaluations/mixed-033.md) checks what happens when the numbers
and the condition change independently.
[Mixed 034](docs/evaluations/mixed-034.md) compares that expression retry
with a short plan before calculation.

[Mixed 035](docs/evaluations/mixed-035.md) tests whether excluding digits
from the quoted phrase helps Qwen identify the condition.

[Mixed 036](docs/evaluations/mixed-036.md) separates Qwen's own choice of
phrase from a retry with a supplied phrase.

[Mixed 037](docs/evaluations/mixed-037.md) holds the supplied plan fixed
and adds a conceptual explanation before calculation.

[Study reports](docs/evaluations/README.md)

</details>

### Complete solutions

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

[Report 005](docs/evaluations/report-005.md) reviewed all 346 responses on 173
questions: **135 complete solutions versus 122 for base**, with 19 paired gains
and 6 losses. Correct answers were **146 versus 131**. Algebra improved from
57/75 to 69/75, accounting for 12 of the 13 net additional complete solutions.
The combined level-4/5 count rose from 45/78 to 49/78, but **level 5 fell from
22/40 to 19/40**, **Number Theory from 15/20 to 13/20**, and **Prealgebra from
21/26 to 20/26**. These are assistant-reviewed results on this suite, not evidence
of improvement across every topic or difficulty. Report 004 remains separate;
no training, reselection or promotion followed this comparison.

Reference review retained 173 of 192 candidates. The 19 exclusions include
correct-answer references with source typos, domain ambiguities or incomplete
arguments; they are not 19 incorrect final answers.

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
| [Broader evaluation protocol](docs/evaluations/broader-evaluation-plan.md) | Frozen Report 005 method and next analysis |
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
