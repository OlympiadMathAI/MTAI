"""Build a standalone Kaggle notebook from the verified training source bundle."""

from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
import shutil
import textwrap

from build_training_bundle import ROOT, main as build_bundle


def set_cell(notebook: dict, index: int, text: str) -> None:
    notebook["cells"][index]["source"] = textwrap.dedent(text).strip().splitlines(keepends=True)


def build_notebook() -> dict:
    build_bundle()
    bundle = (ROOT / "training-bundle.zip").read_bytes()
    encoded = base64.b64encode(bundle).decode("ascii")
    digest = hashlib.sha256(bundle).hexdigest()
    notebook = json.loads((ROOT / "notebooks/train_soup_colab.ipynb").read_text(encoding="utf-8"))
    if len(notebook["cells"]) != 18:
        raise ValueError("Colab template structure changed; review Kaggle cell mapping before rebuilding")

    set_cell(notebook, 0, r'''
        # Train your independent math model with Soup on a free Kaggle GPU

        This notebook contains all project source code. **No separate ZIP upload or Gemini key is needed.**
        It fine-tunes Qwen2.5-Math-1.5B-Instruct on public NuminaMath-1.5 proof examples.

        1. In **Settings / Session options**, enable **Internet** and choose **GPU T4 x2** if available.
           The notebook uses one GPU. Complete Kaggle's phone verification if requested.
        2. Run cells from top to bottom. If no free GPU is available, stop and try later; do not buy compute.
        3. Start with the configured **500 examples**. This is a small adaptation experiment, not training from scratch.
        4. When training completes, download **MTAI/math-model-result.zip** from Output files to
           **D:\MTAI\math-core-solver**. Download before stopping the session.

        GPU availability and quota vary. A P100 may be incompatible with newer CUDA/4-bit packages;
        the preflight tests real GPU operations before model downloads. Do not use **Save & Run All**
        just to download an existing result, because that starts another execution.

        Sources: [Kaggle](https://www.kaggle.com/docs/notebooks),
        [Soup](https://github.com/MakazhanAlpamys/Soup),
        [model](https://huggingface.co/Qwen/Qwen2.5-Math-1.5B-Instruct),
        [dataset](https://huggingface.co/datasets/project-numina/NuminaMath-1.5).
    ''')
    set_cell(notebook, 1, '''
        import os, subprocess, sys, json
        from pathlib import Path
        import urllib.request

        if not Path("/kaggle/working").is_dir():
            raise RuntimeError("Import and run this notebook on Kaggle.")
        if not (3, 11) <= sys.version_info[:2] < (3, 14):
            raise RuntimeError("Soup 0.78 needs Python 3.11–3.13. Select a compatible Kaggle environment.")
        os.environ["CUDA_VISIBLE_DEVICES"] = "0"
        os.environ["PYTHONUNBUFFERED"] = "1"
        gpu_probe = subprocess.run([sys.executable, "-c",
            "import torch,json; "
            "assert torch.cuda.is_available(), 'No free CUDA GPU connected. Select a GPU in Kaggle settings.'; "
            "x=torch.ones((32,32),device='cuda'); assert (x@x).sum().item()>0; "
            "print(json.dumps({'torch':torch.__version__, 'gpu':torch.cuda.get_device_name(0), 'cuda':torch.version.cuda}))"],
            capture_output=True, text=True)
        if gpu_probe.returncode:
            print(gpu_probe.stdout, end="")
            print(gpu_probe.stderr, file=sys.stderr, end="")
            gpu_probe.check_returncode()
        runtime = json.loads(gpu_probe.stdout.strip().splitlines()[-1])
        if tuple(int(v) for v in runtime["torch"].split("+")[0].split(".")[:2]) < (2, 6):
            raise RuntimeError("The runtime needs CUDA-enabled PyTorch 2.6 or newer. Select a newer Kaggle environment.")
        print(runtime)
        try:
            with urllib.request.urlopen("https://huggingface.co/api/models/Qwen/Qwen2.5-Math-1.5B-Instruct", timeout=20) as response:
                response.read(1)
        except Exception as error:
            raise RuntimeError("Cannot reach Hugging Face. Check Kaggle's Internet setting and the connection error.") from error
        print("GPU computation and internet access are working.")
    ''')
    set_cell(notebook, 2, '''
        ## Restore the embedded project

        Run this cell as supplied. The embedded archive contains only the project's source code and documentation.
        Its checksum is verified before extraction. Re-running this cell keeps matching source files and existing
        outputs; it refuses to replace source files you have changed.
    ''')
    restore_code = '''
import base64, hashlib, io, zipfile

project = Path("/kaggle/working/MTAI/math-core-solver")
BUNDLE_BASE64 = __EMBEDDED_BUNDLE__
bundle = base64.b64decode(BUNDLE_BASE64, validate=True)
if hashlib.sha256(bundle).hexdigest() != "__BUNDLE_HASH__":
    raise RuntimeError("Embedded source bundle failed its checksum.")
with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
    members = []
    for item in archive.infolist():
        target = (project / item.filename).resolve()
        if not target.is_relative_to(project.resolve()) or item.is_dir():
            raise ValueError("Unexpected path in source archive.")
        content = archive.read(item)
        if target.exists() and (not target.is_file() or target.read_bytes() != content):
            raise RuntimeError(f"Source file differs from the supplied notebook: {target}")
        members.append((target, content))
    for target, content in members:
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_bytes(content)
os.chdir(project)
cache = project / ".cache"
for variable, suffix in {
    "HF_HOME": "huggingface", "HF_HUB_CACHE": "huggingface/hub",
    "HF_DATASETS_CACHE": "huggingface/datasets", "PIP_CACHE_DIR": "pip",
    "TORCH_HOME": "torch", "TMPDIR": "tmp",
}.items():
    directory = cache / suffix
    directory.mkdir(parents=True, exist_ok=True)
    os.environ[variable] = str(directory)
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["WANDB_DISABLED"] = "true"
logs = project / "logs"
logs.mkdir(exist_ok=True)

def run_stage(command, name):
    with (logs / (name + ".log")).open("a", encoding="utf-8") as log:
        log.write("\\nCOMMAND: " + repr(command) + "\\n")
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   text=True, bufsize=1)
        try:
            for line in process.stdout:
                print(line, end="", flush=True)
                log.write(line)
                log.flush()
            returncode = process.wait()
        except BaseException:
            process.terminate()
            raise
    if returncode:
        raise subprocess.CalledProcessError(returncode, command)

print("Project restored:", project)
'''
    restore_code = restore_code.replace("__EMBEDDED_BUNDLE__", repr(encoded)).replace("__BUNDLE_HASH__", digest)
    set_cell(notebook, 3, restore_code)
    notebook["cells"][3]["metadata"] = {"jupyter": {"source_hidden": True}, "collapsed": True}
    set_cell(notebook, 4, '''
        ## Install Soup and test the 4-bit GPU backend

        This preserves Kaggle's installed PyTorch build while installing Soup 0.78 and its training dependencies.
        A small CUDA/NF4 forward and backward pass checks compatibility before downloading model weights.
        If it fails, stop and inspect the error; choosing a free T4 runtime may resolve hardware compatibility.
    ''')
    set_cell(notebook, 5, '''
        constraints = project / "runtime-constraints.txt"
        constraints.write_text("torch==" + runtime["torch"] + "\\n", encoding="utf-8")
        run_stage([sys.executable, "-m", "pip", "install", "-c", str(constraints),
                   "-r", "requirements-soup.txt"], "01-install")
        # Unused preinstalled torchao can break plain PEFT adapter loading.
        # This workflow uses bitsandbytes for training and ordinary weights for inference.
        run_stage([sys.executable, "-m", "pip", "uninstall", "-y", "torchao"], "01-remove-unused-torchao")
        nf4_check = """
        import torch
        import bitsandbytes as bnb
        from importlib.metadata import version
        assert torch.cuda.is_available(), 'No CUDA GPU available after installation.'
        layer = bnb.nn.Linear4bit(64, 32, bias=False, compute_dtype=torch.float16,
                                 quant_type='nf4', compress_statistics=True).to('cuda')
        x = torch.randn(2, 64, device='cuda', dtype=torch.float16, requires_grad=True)
        result = layer(x)
        assert torch.isfinite(result).all(), 'Non-finite NF4 output.'
        result.float().square().mean().backward()
        assert x.grad is not None and torch.isfinite(x.grad).all(), 'NF4 backward failed.'
        torch.cuda.synchronize()
        print('Soup:', version('soup-cli'), 'GPU:', torch.cuda.get_device_name(0))
        print('NF4 forward/backward check passed.')
        """
        import textwrap
        run_stage([sys.executable, "-c", textwrap.dedent(nf4_check)], "02-gpu-check")
    ''')
    set_cell(notebook, 6, '''
        ## Prepare an initial public proof subset

        The first experiment requests at most 500 eligible examples before length filtering.
        Both validity labels must be Yes, problems and solutions must be nonempty and contain no image references.
        Duplicate normalized problems are removed before the 90/10 split. This bounded source-prefix sample is
        not representative of the full dataset, and validity labels do not establish mathematical correctness.

        Keep MAX_SAMPLES=500 for the first run. Preparation refuses nonempty output directories, so do not
        re-run this cell after it succeeds unless you deliberately choose new output directories.
    ''')
    set_cell(notebook, 7, '''
        MAX_SAMPLES = 500
        run_stage([sys.executable, "prepare_data.py", "--proof-only",
                   "--max-samples", str(MAX_SAMPLES), "--max-scanned", "50000",
                   "--output-dir", "data/math"], "03-data")
    ''')
    set_cell(notebook, 9, '''
        run_stage([sys.executable, "prepare_soup.py",
                   "--data-dir", "data/math", "--output-dir", "data/soup",
                   "--max-length", "2048"], "04-prepare-soup")
        preparation = json.loads(Path("data/soup/manifest.json").read_text())
        print(json.dumps(preparation["counts"], indent=2))
        print("Pinned model:", preparation["base"]["model"], preparation["base"]["model_revision"])
    ''')
    set_cell(notebook, 11, '''
        run_stage(["soup", "train", "--config", "data/soup/soup.yaml", "--dry-run"], "05-validate")
    ''')
    set_cell(notebook, 13, '''
        run_stage(["soup", "train", "--config", "data/soup/soup.yaml", "--yes"], "06-train")
    ''')
    set_cell(notebook, 14, r'''
        ## Finalize and download your trained adapter

        Run after training succeeds. This fixes temporary runtime references and packages the adapter,
        tokenizer (when saved), prepared datasets, Soup config, manifests, training logs and local inference code.
        The base weights are not included. Local inference downloads the pinned base once; the README explains
        how to merge it into a completely offline model directory. Mathematical quality still needs evaluation.

        Download **MTAI/math-model-result.zip** from the **Output** file list or the link below, and save it to
        **D:\MTAI\math-core-solver** before stopping the session. Do not start another training execution to download it.
    ''')
    set_cell(notebook, 15, '''
        run_stage([sys.executable, "prepare_soup.py", "--output-dir", "data/soup",
                   "--finalize-adapter", "outputs/math-soup"], "07-finalize")
        adapter = project / "outputs/math-soup"
        assert (adapter / "adapter_model.safetensors").is_file(), "Final adapter weights are missing."
        archive_path = Path("/kaggle/working/MTAI/math-model-result.zip")
        if archive_path.exists():
            raise FileExistsError("Result ZIP already exists; download it before creating another archive.")
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in adapter.rglob("*"):
                relative = path.relative_to(project)
                if path.is_file() and not any(part.startswith("checkpoint-") for part in relative.parts):
                    archive.write(path, str(relative))
            for name in ("README.md", "solver_prompt.py", "solve_local.py", "export_model.py",
                         "requirements-inference.txt", "runtime-constraints.txt",
                         "data/math/manifest.json", "data/math/train.jsonl", "data/math/validation.jsonl",
                         "data/soup/manifest.json", "data/soup/train.jsonl", "data/soup/validation.jsonl",
                         "data/soup/validation_chat.jsonl", "data/soup/soup.yaml"):
                archive.write(project / name, name)
            for path in logs.glob("*.log"):
                archive.write(path, str(path.relative_to(project)))
        print("Saved result:", archive_path, "bytes:", archive_path.stat().st_size)
        from IPython.display import FileLink, display
        os.chdir("/kaggle/working")
        try:
            display(FileLink("MTAI/math-model-result.zip"))
        finally:
            os.chdir(project)
    ''')
    notebook["metadata"] = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    }
    for index, cell in enumerate(notebook["cells"]):
        cell["id"] = f"kaggle-{index:02d}"
        if cell["cell_type"] == "code":
            cell["execution_count"] = None
            cell["outputs"] = []
    return notebook


def main() -> None:
    notebook = build_notebook()
    destination = ROOT / "notebooks/train_soup_kaggle.ipynb"
    destination.write_text(json.dumps(notebook, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Created {destination} ({destination.stat().st_size:,} bytes)")
    if ROOT.parent.name.casefold() == "mtai":
        for source in (destination, ROOT / "training-bundle.zip"):
            shutil.copy2(source, ROOT.parent / source.name)
        print(f"Refreshed upload files directly in {ROOT.parent}")


if __name__ == "__main__":
    main()
