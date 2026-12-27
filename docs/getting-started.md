# EMTAI · Run the solver locally

[MTAI darslari](../lessons/README.md) · [Research overview](EMTAI.md) · [Architecture](architecture.md) · [Training](training.md)

The command-line package retains the name `mtai`. The [Uzbek lessons](../lessons/README.md) require no setup.

Clone the repository and use Python 3.11–3.13 in a virtual environment.

```sh
git clone https://github.com/OlympiadMathAI/MTAI.git
cd MTAI
python -m venv .venv
# Activate .venv using your shell's activation command.
```

## 1. Check a proof — no model or API required

Install the pinned Lean toolchain. The following commands work on Windows x64.

```sh
python scripts/install_lean.py
python -m mtai verify --statement-file lean/examples/add_zero.statement --proof-file lean/examples/add_zero.proof
```

The installer downloads the official release into `.cache/lean/` and checks its
SHA-256. For Linux/macOS, toolchain configuration, supported syntax, and rejected
proof examples, see the [Lean verifier guide](lean-verifier.md).

## 2. Solve with local Qwen

To try the original model without an adapter, install the inference
dependencies and specify the pinned base revision.

```sh
python -m pip install -r requirements-inference.txt
python -m mtai solve --base-model Qwen/Qwen2.5-Math-1.5B-Instruct --revision aafeb0fc6f22cbf0eaeed126eff8be45b0360a35 --problem "Prove that the sum of two even integers is even."
```

The first local inference downloads the base weights. Add `--offline`
once they are cached. CPU inference works but can be slow.

To use a trained adapter, follow the [free GPU training guide](training.md)
or use an existing local export. The following command expects adapter
files at `outputs/math-soup/`. Git contains no weights.

```sh
python -m mtai solve --adapter outputs/math-soup --problem "Prove that the sum of two even integers is even."
```

To request a formal proof, add `--statement-file` with a reviewed Lean proposition.
To check an existing proof alongside a solution, also add `--proof-file`.
The current Qwen adapter was trained on natural-language mathematics and
can struggle to produce valid Lean syntax.
Add `--proof-repair-attempts 2` to let Qwen revise rejected proofs using Lean's
diagnostics while keeping the supplied theorem unchanged. Repairs are disabled
by default. See the [bounded repair guide](lean-verifier.md#bounded-proof-repair).

## 3. Add Gemini ideas

```sh
python -m pip install -r requirements.txt
# Set GEMINI_API_KEY and GEMINI_MODEL in your environment or local .env.
python -m mtai solve --gemini --adapter outputs/math-soup --problem "Your math problem"
```

Choose a Gemini model available to your account using `GEMINI_MODEL` or
`--gemini-model`. The local Qwen and Lean paths work without a Gemini key.
Keep API use within your account's free quota. MTAI
does not buy compute, start training, or enable billing.

## 4. Let Qwen repair a proof and Gemini suggest a new approach

With the dependencies above, try the [addition theorem](../lean/examples/add_zero.statement)
using the pinned Qwen base model. This example works without a trained adapter.

```sh
python -m mtai solve --base-model Qwen/Qwen2.5-Math-1.5B-Instruct --revision aafeb0fc6f22cbf0eaeed126eff8be45b0360a35 --problem "Prove that adding zero to a natural number leaves it unchanged." --statement-file lean/examples/add_zero.statement --gemini --proof-repair-attempts 1 --gemini-replans 1
```

Gemini suggests a strategy. Qwen writes a solution and a proof. If Lean rejects
the proof, Qwen gets one local repair. If that fails or repeats a proposal,
Gemini can suggest a different strategy and Qwen starts over on the same theorem.
This example allows at most **two Gemini requests and four proof attempts**.
With `--gemini` alone, MTAI requests ideas once. See the
[loop diagram](architecture.md) and [what Gemini receives](lean-verifier.md#asking-gemini-for-a-new-plan).

Each run saves its inputs, candidate text, verification evidence, and `result.json`
in a new directory under `outputs/mtai/`. See [architecture and result semantics](architecture.md).

## Model and adapter history

| Item | Configuration |
|---|---|
| Base | [`Qwen/Qwen2.5-Math-1.5B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct) · approximately 1.5B parameters |
| Revision | [`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct/tree/aafeb0fc6f22cbf0eaeed126eff8be45b0360a35) |
| Run 001 fine-tuning | Soup 0.78.0 · LoRA rank 16 · one epoch on a free Kaggle T4 |
| Run 001 data | NuminaMath-1.5 · 405 optimizer examples, 45 internal validation, 50 held out |
| Run 002 | [Completed 10,125 training problems, 1,266 steps](training-run-002.md) on a free T4. Separate adapter, [evaluated in Report 002](evaluations/report-002.md) |
| Pilot 003 | [Locked test complete](evaluations/report-003.md). 27/32 complete solutions versus 28/32 for base. Adapter remains experimental |
| Pilot 004 | [Locked test complete](evaluations/report-004.md). Selected step 14 completed **26/32 solutions versus 23/32 for base**. 315 training examples, 35 internal validation. Adapter remains experimental |
| Report 005 | [Broader evaluation complete](evaluations/report-005.md). Same step-14 adapter **135/173 complete solutions versus 122/173** for base, with level-5 and topic regressions. Default unchanged |

This is a fine-tuned Qwen model. Gemini is a separate idea provider, and Lean is
a proof assistant. Both operate outside the saved LoRA weights.
