# Math Core Solver

**We use [Qwen/Qwen2.5-Math-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct)**,
an instruction-tuned math model with approximately **1.5 billion parameters**,
together with our locally trained **LoRA adapter**.

| Component | Current model |
|---|---|
| Model family | Qwen2.5-Math |
| Exact base model | `Qwen/Qwen2.5-Math-1.5B-Instruct` |
| Pinned base revision | [`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct/tree/aafeb0fc6f22cbf0eaeed126eff8be45b0360a35) |
| Fine-tuning | Soup 0.78.0, LoRA rank 16 |
| Local model | Pinned Qwen base weights plus our saved adapter |

The model training, free-GPU notebooks, offline inference and evaluation tools are
maintained on the **[feature/model-finetuning branch](https://github.com/OlympiadMathAI/math-core-solver/tree/feature/model-finetuning)**.
See its [full setup guide](https://github.com/OlympiadMathAI/math-core-solver/blob/feature/model-finetuning/README.md).
This local model workflow runs without a Gemini API key. The original
Gemini-based `idea-generate.py` CLI remains available separately on this branch.

The first fine-tune used 405 question/solution examples for optimizer training.
Its eight-question diagnostic scored 3/8 complete solutions versus 2/8 for the
base model; this is a small diagnostic, not general accuracy.
[Read Report 001](https://github.com/OlympiadMathAI/math-core-solver/blob/feature/model-finetuning/docs/evaluations/report-001.md).
