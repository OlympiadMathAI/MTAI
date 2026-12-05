"""Build the private Kaggle pilot; never package the locked test or old adapters."""
from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

from run_kaggle_pilot003 import DATA_NAMES, MODEL, REVISION, SOURCE_FILES, validate_data

ROOT = Path(__file__).resolve().parents[1]
def zip_files(root: Path, names: tuple[str, ...]) -> bytes:
    result = io.BytesIO()
    with zipfile.ZipFile(result, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(names):
            if name.startswith("/") or ".." in Path(name).parts or "\\" in name:
                raise ValueError("Unsafe package member")
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 5, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, (root / name).read_bytes())
    return result.getvalue()


def build(data_dir: Path, output_dir: Path) -> dict:
    counts = validate_data(data_dir)
    data_files = {name: hashlib.sha256((data_dir / name).read_bytes()).hexdigest() for name in DATA_NAMES}
    source_files = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in SOURCE_FILES}
    data_zip, source_zip = zip_files(data_dir, DATA_NAMES), zip_files(ROOT, SOURCE_FILES)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip())
    request = {
        "experiment": "pilot-003", "model": MODEL, "revision": REVISION,
        "data_files": data_files, "data_zip_sha256": hashlib.sha256(data_zip).hexdigest(),
        "source_files": source_files, "source_zip_sha256": hashlib.sha256(source_zip).hexdigest(),
        "source_commit": commit, "source_worktree_dirty": dirty,
        "source_identity": "Exact source_files hashes bind the executed code; commit is contextual.",
        "planned_counts": counts, "learning_rates": [0.0001, 0.00003],
        "epochs": 1, "seed": 42, "max_new_tokens": 1536,
        "comparison": "Fresh independent adapters from the same pinned base; identical data and settings except learning rate.",
        "selection": "No automatic promotion. Review validation reasoning and compare with baseline before choosing a checkpoint.",
        "test_policy": "Locked test stays local and is excluded from this upload and runtime.",
        "privacy": "Private dataset and private notebook; only free Kaggle T4 compute.",
    }
    bootstrap = '''from pathlib import Path
import base64, hashlib, io, json, os, runpy, sys, zipfile

if not Path("/kaggle/working").is_dir():
    raise RuntimeError("This notebook requires Kaggle's free T4 runtime.")
project = Path("/kaggle/working/MTAI/math-core-solver")
source = base64.b64decode(__SOURCE__, validate=True)
request = json.loads(__REQUEST__)
if hashlib.sha256(source).hexdigest() != request["source_zip_sha256"]:
    raise ValueError("Embedded source archive checksum mismatch")
with zipfile.ZipFile(io.BytesIO(source)) as archive:
    if sorted(archive.namelist()) != sorted(request["source_files"]):
        raise ValueError("Unexpected or duplicate source members")
    checked = {}
    for name, digest in request["source_files"].items():
        target = (project / name).resolve()
        if not target.is_relative_to(project.resolve()):
            raise ValueError("Source path escapes project")
        content = archive.read(name)
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError("Source checksum mismatch: " + name)
        if target.exists() and target.read_bytes() != content:
            raise FileExistsError("Existing source differs; preserve this session first")
        checked[target] = content
    for target, content in checked.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_bytes(content)
request_path = project / "pilot003-run-input.json"
request_text = json.dumps(request, indent=2) + "\\n"
if request_path.exists() and request_path.read_text(encoding="utf-8") != request_text:
    raise FileExistsError("A different pilot request is already present")
request_path.write_text(request_text, encoding="utf-8")
os.chdir(project)
notebook_argv = sys.argv
try:
    sys.argv = [str(project / "scripts/run_kaggle_pilot003.py")]
    runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    sys.argv = notebook_argv
'''.replace("__SOURCE__", repr(base64.b64encode(source_zip).decode("ascii"))).replace(
        "__REQUEST__", repr(json.dumps(request, separators=(",", ":"))))
    ast.parse(bootstrap)
    overview = f'''# MTAI Pilot 003 — controlled training and checkpoint validation

Compare learning rates **0.0001** and **0.00003** on the same reviewed NuminaMath subset.
Each Soup 0.78.0 run starts a fresh LoRA adapter from **Qwen2.5-Math-1.5B-Instruct**.
Run 001, Run 002, and their reports are preserved.

Prepared training-side rows: **{counts['external_train']}**. Actual optimizer rows per arm: **{counts['optimizer_train']}**.
Soup internal validation: **{counts['internal_validation']}**. One epoch with **{counts['expected_optimizer_steps']}** optimizer steps per arm.
The baseline and three checkpoints per arm answer the same separate development questions.
Full reasoning is retained. Automatic final-answer matches are a preliminary screen, not proof verification.
The fresh locked test is kept locally and is not included in this notebook or dataset.

1. Attach the matching **private** dataset `mtai-pilot003-data.zip` (expanded ZIPs also work).
2. Enable Internet and select the **free GPU T4 x2** option. Only device 0 is used.
3. Use **Save Version → Save & Run All** once. Do not start a second interactive copy.
4. When finished, download `/kaggle/working/MTAI/mtai-pilot003-result.zip` into `D:\\MTAI\\math-core-solver`.
5. Review validation solutions before selecting any adapter. The base remains a candidate; no model is automatically promoted.

No paid compute, Gemini API, or Lean proof-checking is used. A failed run retains a partial archive when possible.
This small pilot investigates training behavior; it cannot establish broad olympiad accuracy or isolate every cause of Run 002's regression.
'''
    notebook = {
        "cells": [
            {"cell_type": "markdown", "id": "pilot003-overview", "metadata": {}, "source": overview.splitlines(keepends=True)},
            {"cell_type": "code", "id": "pilot003-run", "metadata": {"jupyter": {"source_hidden": True}},
             "source": bootstrap.splitlines(keepends=True), "execution_count": None, "outputs": []},
        ],
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5,
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "mtai-pilot003-data.zip").write_bytes(data_zip)
    (output_dir / "pilot003-source.zip").write_bytes(source_zip)
    (output_dir / "pilot003-kaggle.py").write_text(bootstrap, encoding="utf-8", newline="\n")
    notebook_path = ROOT / "notebooks/train_soup_kaggle_pilot003.ipynb"
    notebook_path.write_text(json.dumps(notebook, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    shutil.copy2(notebook_path, output_dir / notebook_path.name)
    if ROOT.parent.name.casefold() == "mtai":
        shutil.copy2(notebook_path, ROOT.parent / notebook_path.name)
    (output_dir / "pilot003-run-input.json").write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8")
    summary = {"notebook": str(notebook_path), "data_zip_bytes": len(data_zip),
               "data_zip_sha256": request["data_zip_sha256"], "source_zip_sha256": request["source_zip_sha256"],
               "notebook_sha256": hashlib.sha256(notebook_path.read_bytes()).hexdigest(), "counts": counts}
    (output_dir / "build-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data/pilot-003-20261205")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs/pilot003-kaggle-20261205")
    args = parser.parse_args()
    print(json.dumps(build(args.data_dir, args.output_dir), indent=2))


if __name__ == "__main__":
    main()
