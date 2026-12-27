# EMTAI · Training and local model guide

[Research overview](EMTAI.md) · [Research plan](EMTAI-ROADMAP.md) · [MTAI darslari](../lessons/README.md)

This guide covers the experimental solver. The lessons run directly on GitHub. The existing scripts, Python package and artifact paths keep their original names.

**Current base model:** [Qwen/Qwen2.5-Math-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct),
an instruction-tuned math model with approximately **1.5 billion parameters**.
Our local solver uses this base together with our **Soup-trained LoRA adapter**.

Fine-tune an open math model on public Hugging Face data, save your adapter, and
run locally without a Gemini API key. This is fine-tuning an existing Qwen model,
not training a foundation model from scratch. Fine-tuning does not guarantee
better mathematical accuracy; compare held-out outputs and review proofs.

## Calculator planner experiment

[Planner RL 001](evaluations/planner-rl-001-before.md) starts with a copy
of Pilot 004 step 14 and updates the LoRA weights used to request one
calculation. [Results and decision](evaluations/planner-rl-001-after.md)
compare the new adapter against the original and planned prompts.
The writer stays at Pilot 004. This experiment uses private synthetic
arithmetic problems and a separate [Soup GRPO runner](../scripts/planner_soup.py).

To try the [offline runner](../scripts/solve_planner.py) with the two
local adapter directories, activate the inference environment and run
the following from the repository root. It requires the cached base and
each adapter's weights, configuration and `pilot-checkpoint.json`.

```sh
python scripts/solve_planner.py --writer PATH_TO_PILOT004_STEP14 --planner PATH_TO_PLANNER_RL_001 --policy planned --problem "YOUR_PROBLEM" --output outputs/new-planner-answer
```

Choose a new output directory for each answer. Add `--request-only` to
inspect the proposed calculation without running the writer. To try
planning alone, pass the Pilot 004 step 14 path to both `--writer` and
`--planner` and keep `--policy planned`. Private
checkpoints and evaluation records are excluded from this repository.

## Current model and results

| Component | Current configuration |
|---|---|
| Model family | Qwen2.5-Math |
| Exact base model | `Qwen/Qwen2.5-Math-1.5B-Instruct` |
| Pinned base revision | [`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct/tree/aafeb0fc6f22cbf0eaeed126eff8be45b0360a35) |
| Customization | LoRA fine-tuning with Soup 0.78.0 |
| Saved adapter | `outputs/math-soup/` in the local workspace |

The adapter contains our learned updates; local inference also loads the pinned
Qwen base weights. This model path operates without the Gemini API.

The first Soup run selected 500 NuminaMath examples: 405 were used for optimizer
training, 45 for Soup's internal validation and 50 were held out. On the first
eight-question diagnostic, the trained adapter produced **3/8 complete solutions**
versus **2/8 for the original base**; neither produced a valid proof on the two
proof questions. These are small diagnostic results, not general accuracy claims.
See [Report 001](evaluations/report-001.md) and the
[evaluation index](evaluations/README.md).

[Pilot 004](training-pilot-004.md) completed its free-T4 training on a targeted,
individually reviewed 350-example curriculum (315 optimizer, 35 internal validation).
[Report 004](evaluations/report-004.md) selected step 14 on development, then
measured **26/32 complete solutions versus 23/32 for base** on a separate test;
correct answers were 27/32 versus 23/32. The checkpoint remains experimental,
and the saved default adapter above is unchanged. The earlier Pilot 003 adapter
was not promoted after its locked test. Use the dedicated pilot
notebook and frozen bundle for this comparison; the generic instructions below
remain the original introductory workflow.

[Report 005](evaluations/report-005.md) has completed blinded assistant review
of **346 responses on 173 questions**. The unchanged step-14 adapter produced
**135/173 complete solutions versus 122/173 for base**, with **146 versus 131**
correct final answers. This added no training and did not change the default
adapter or promote the checkpoint.

The gain is concentrated in Algebra (**57/75 to 69/75**). Complete solutions
fell on **level 5 (22/40 to 19/40)**, **Number Theory (15/20 to 13/20)** and
**Prealgebra (21/26 to 20/26)**. Analyze these losses and add reviewed coverage
gaps before further training or promotion; the result does not establish a
uniform improvement in harder math.

The [dedicated evaluation notebook](../notebooks/evaluate_report005_kaggle.ipynb)
used free Kaggle T4 device 0, FP16 greedy decoding, seed 42 and 1,536 new tokens,
with PyTorch `2.11.0+cu130` / CUDA `13.0` pinned to Report 004. Keep its private
suite separate from training data. The 19 excluded references include
correct-answer sources with typos, domain ambiguity or incomplete arguments;
assistant reference and response review is not certification. See the
[frozen evaluation protocol](evaluations/broader-evaluation-plan.md) and
[project status](STATUS.md).

The public repository contains source, unexecuted notebooks, tests and concise
evaluation summaries. Downloaded datasets, weights, caches, logs, result ZIPs and
the full numbered report archives stay local and are ignored by Git.

## Repository layout

- `prepare_data.py` selects, deduplicates and splits public or local examples.
- `prepare_soup.py` prepares complete conversations and a pinned Soup configuration.
- `solve_local.py` and `export_model.py` run or merge the trained adapter.
- `notebooks/` contains the free Kaggle and Colab workflows.
- `scripts/` contains notebook/bundle builders, the local evaluator and a tiny
  offline integration check.
- `tests/` contains unit tests; `docs/evaluations/` contains published summaries.
- `train.py` is the optional direct Hugging Face trainer; `idea-generate.py` is
  the separate original Gemini CLI.

## Workspace storage

Keep all local work under `D:\MTAI\math-core-solver`. In a Windows PowerShell
session, run `. D:\MTAI\Set-MtaiEnvironment.ps1` before project commands. It selects
the repository and keeps Hugging Face, PyTorch, pip and temporary-file caches in
the repository's `.cache` directory for that session. Project progress and decisions
are saved in `D:\MTAI\WORK_LOG.md`.

Colab runs remotely in `/content/MTAI/math-core-solver`, and Kaggle uses
`/kaggle/working/MTAI/math-core-solver`. When downloading results,
choose `D:\MTAI\math-core-solver` as the local save/extraction location.

## Free Kaggle GPU + Soup

For the larger 10,125-problem experiment, use the separate
[Run 002 workflow](training-run-002.md) and `train_soup_kaggle_run002.ipynb`.
The instructions below describe the original 500-example workflow.

1. Open a [new Kaggle notebook](https://www.kaggle.com/code/new) after signing in.
2. Choose **File > Import Notebook** and upload `notebooks/train_soup_kaggle.ipynb`.
   It already contains the project source bundle; no separate ZIP upload is needed.
   Use the copy in the repository's `notebooks` directory to avoid stale exports.
3. In **Settings / Session options**, enable **Internet** and select a free
   **GPU T4 x2** if available. Complete Kaggle's phone verification if requested.
   The notebook uses one GPU and checks that its CUDA and 4-bit kernels work.
   P100 availability alone does not guarantee compatibility with current packages.
4. Run cells in order. This initial experiment selects up to **500 proof examples**,
   then filters full chat sequences to 2,048 tokens and trains for one epoch.
5. Download `MTAI/math-model-result.zip` from the notebook's Output files into
   `D:\MTAI\math-core-solver`. A download link is also shown after finalization.
   Stop the session after securing the result. **Save & Run All** starts a new
   execution; it is not needed to download the current session's result.

Kaggle GPU access depends on account verification, quota and availability; see
the [official notebook documentation](https://www.kaggle.com/docs/notebooks).
No paid cloud provider is configured. The notebook pins the runtime's installed
CUDA PyTorch version during package installation and checks Python compatibility.
Training logs and preparation metadata are included in the downloadable result.

The Kaggle setup removes the unused preinstalled `torchao` package because older
versions can block PEFT adapter loading. This workflow uses `bitsandbytes` for
4-bit training and ordinary floating-point base weights for local inference.

The Soup requirements pin `datasets==5.2.0` and `pyarrow==24.0.0` to include the
[Parquet streaming shutdown workaround](https://github.com/huggingface/datasets/pull/8176).
If an older notebook stays busy after printing both completed data-preparation
messages, interrupt that cell without restarting the runtime. In a new cell,
verify the saved splits before continuing:

```python
import json
from pathlib import Path
from train import read_training_splits

train_rows, validation_rows = read_training_splits(Path("data/math"))
counts = json.loads(Path("data/math/manifest.json").read_text())["counts"]
assert len(train_rows) == counts["train"]
assert len(validation_rows) == counts["validation"]
print("Prepared data verified; continue with model preparation.")
```

Continue from the model-preparation cell only after these checks pass. Do not
rerun data preparation over its existing files. This recovery applies only to
completed data preparation, not interrupted model training.

Rebuild the standalone notebook after source changes with
`python scripts/build_kaggle_notebook.py`. The generated notebook embeds only the
allowlisted source files from `scripts/build_training_bundle.py`, with a SHA-256
integrity check. It contains no API keys, local environments, data, or model weights.
The script refreshes the copy directly in `D:\MTAI` when built in this workspace.

## Free Colab GPU + Soup

1. Open `notebooks/train_soup_colab.ipynb` using **File > Upload notebook** in
   [Google Colab](https://colab.research.google.com/).
2. Choose **Runtime > Change runtime type > GPU** using the free tier. If a free
   GPU is unavailable, stop and try later. Do not purchase compute for this workflow.
3. Run the notebook cells. Its upload cell asks for `training-bundle.zip`, included
   in the local workspace. Regenerate it after code changes with
   `python scripts/build_training_bundle.py`.
4. The notebook prepares data, downloads the open base model, validates the Soup
   configuration, and starts one epoch of QLoRA training. Download the result archive
   into `D:\MTAI\math-core-solver` immediately after training; Colab storage
   disappears when its runtime is recycled.

[Soup](https://github.com/MakazhanAlpamys/Soup) is free Apache-2.0 training software.
It does not provide free GPU hardware. [Colab free GPU access is limited and varies](https://research.google.com/colaboratory/faq.html).
The notebook runs on the allocated Colab runtime and does not submit paid cloud jobs.
The initial experiment uses 2,000 eligible examples before token-length filtering;
actual run time and memory usage depend on the allocated GPU and retained lengths.

## Model and data

- Base: [Qwen/Qwen2.5-Math-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct),
  an Apache-2.0 math instruction model. The small model is a practical starting
  point, not a promise of Gemini-level olympiad performance.
- Dataset: [project-numina/NuminaMath-1.5](https://huggingface.co/datasets/project-numina/NuminaMath-1.5),
  whose current card declares Apache-2.0. The preparation manifest records the
  actual dataset revision and declared license. Preserve applicable licenses and
  attribution when distributing model artifacts or source examples.
- Default Colab selection: rows labeled as proofs with both validity fields `Yes`,
  no image references, and nonempty problem/solution text. Labels are not independent
  proof verification.
- Duplicate normalized questions are removed before the seeded 90/10 split.
  `--exclude-jsonl` can remove known evaluation questions. Paraphrases and exposure
  during base-model pretraining remain possible.
- Preparation takes the first eligible unique examples within a bounded source
  prefix, rather than a representative random sample of the whole corpus.
- Soup receives only training rows and holds out 10% of those internally for
  validation loss. The original `validation.jsonl` remains separate for manual
  comparison. Complete chat examples longer than 2,048 tokens are dropped, not
  truncated. This Qwen model's actual context limit is 4,096 tokens.

## Run Soup on a CUDA machine

Use Python 3.11–3.13 and an isolated environment. Install a CUDA-enabled PyTorch
build suitable for your runtime using the [PyTorch installer](https://pytorch.org/get-started/locally/),
then install `requirements-soup.txt`. Colab already supplies CUDA PyTorch.
Soup 0.78 uses Transformers 5 and newer PEFT; do not combine its requirements with
the optional direct trainer's Transformers 4 environment.

```sh
python -m pip install -r requirements-soup.txt
python prepare_data.py --proof-only --max-samples 2000
python prepare_soup.py --data-dir data/math --output-dir data/soup --max-length 2048
soup train --config data/soup/soup.yaml --dry-run
soup train --config data/soup/soup.yaml --yes
python prepare_soup.py --output-dir data/soup --finalize-adapter outputs/math-soup
```

Preparation downloads the base model weights (several GB) at a fixed commit. Use
the **generated** `data/soup/soup.yaml`, which pins the local snapshot, rather than
the editable root template. Finalization replaces the temporary Colab snapshot
path in the saved adapter configuration with the pinned Hugging Face identity.
The adapter then works on other machines. Preparation refuses nonempty prepared-data
and model-output directories, and rejects overlapping output paths. Choose new,
separate destinations for another experiment, for example:

```sh
python prepare_soup.py --data-dir data/math-run-002 --output-dir data/soup-run-002 --model-output outputs/math-soup-run-002 --max-length 2048
```

Supply newly prepared data in `data/math-run-002` first. Training still starts only
when you run Soup with the generated configuration.

## Use the trained model without Gemini

Extract the notebook's result archive in this repository so the adapter is at
`outputs/math-soup/`. Install `requirements-inference.txt` in a separate environment
for the Soup-trained model. CPU inference is supported but slower than GPU inference.
The first run downloads the pinned Qwen base weights; the adapter itself contains
only learned updates.

```sh
python solve_local.py --adapter outputs/math-soup --problem "Prove that the sum of two even integers is even."
```

No Gemini package, key, or API call is used by this command. To create a single
portable local model directory, merge the adapter with the base. This uses CPU
RAM and additional disk space for the full model.

```sh
python export_model.py --adapter outputs/math-soup --output-dir outputs/math-model
python solve_local.py --base-model outputs/math-model --offline --problem "Prove that n(n+1) is even for every integer n."
```

Keep the full model directory, its tokenizer, and relevant license files together.
`--offline` disallows Hub downloads. `solve_local.py` stores raw output in
`debug_local_response.txt` and reports missing completion markers as an error by
default; markers do not verify a proof. Add `--raw` to inspect experimental output
without requiring those markers. This mode labels the text as unverified and
prints it unchanged, including any incomplete or repetitive output; a successful
exit in raw mode means generation finished, not that a complete proof was produced.
Before relying on the model, compare its answers with the original base model on
the separate held-out problems.

```sh
python solve_local.py --adapter outputs/math-soup --raw --problem "Prove that the sum of two even integers is even."
```

For this Windows workspace, after the pinned base weights are fully downloaded,
use the launcher in `D:\MTAI`:

```powershell
& D:\MTAI\Run-MathModel.ps1 -Problem "Prove that the sum of two even integers is even."
& D:\MTAI\Run-MathModel.ps1 -MaxNewTokens 128 -Threads 4
```

The second command accepts a pasted problem; enter `END` on a separate line to
finish. The launcher uses the separate `.venv-inference` environment, cached
weights and the trained adapter in offline CPU mode. It displays unverified raw
output and saves it to `D:\MTAI\math-core-solver\outputs\math-soup\local-response.txt`.
Defaults are 256 new tokens and up to six CPU threads. Both parameters must be
positive integers. Increase `-MaxNewTokens` for longer responses, keeping the
prompt plus requested output within the model's 4,096-token context limit.

## Optional direct Hugging Face trainer

`train.py` offers an alternative LoRA implementation independent of Soup, with
baseline and post-training completion loss on the identical held-out split.
Install `requirements-training.txt` in its own environment. For 4-bit CUDA
training install `requirements-qlora.txt` instead.

```sh
python prepare_data.py --proof-only --max-samples 2000
python train.py --data-dir data/math --output-dir outputs/math-lora --load-in-4bit
python solve_local.py --adapter outputs/math-lora --problem "Prove that n(n+1) is even."
```

CUDA is required by default. `--allow-cpu` explicitly permits slow CPU training;
it is primarily useful for the tiny offline integration test. This trainer saves
adapter weights, tokenizer, metrics, dataset hashes, model revision, and settings.
Neither pipeline automatically publishes a model or enables external experiment logging.

## Verification and original Gemini CLI

```sh
python -m unittest discover -s tests -v
python scripts/smoke_training.py
```

Unit tests run without training packages. The smoke test requires the direct
trainer's dependencies and performs one real optimizer update on a tiny random
model, then checks adapter reload and merged-model equivalence. It does not train
the production math model or establish math performance.

The original `idea-generate.py` remains available separately. Install
`requirements.txt`, set `GEMINI_API_KEY` in `.env`, and run that script. Paste a
problem and enter `END` on a line by itself. That API path does not train Gemini.
