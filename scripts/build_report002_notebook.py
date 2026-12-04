"""Build the checksum-pinned private Report 002 Kaggle evaluation notebook."""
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
import sys
import zipfile

from run_kaggle_report002 import ADAPTER_NAMES, DATA_FILES, MARKER, MODEL, REVISION, SUITE_REL, SUITE_SHA256

ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILES = ("scripts/evaluate_report002.py", "scripts/run_kaggle_report002.py",
                "mtai/__init__.py", "mtai/evaluation.py", "solver_prompt.py", "requirements-inference.txt")


def zip_payloads(payloads: dict[str, bytes]) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name, content in sorted(payloads.items()):
            entry = zipfile.ZipInfo(name, date_time=(2026, 12, 4, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, content)
    return output.getvalue()


def build(output_dir: Path) -> dict:
    sys.path.insert(0, str(ROOT))
    from mtai.evaluation import adapter_identity, load_suite, sha256
    suite, questions, _ = load_suite(ROOT / SUITE_REL, with_references=True)
    if sha256(ROOT / SUITE_REL / "manifest.json") != SUITE_SHA256 or len(questions) != 160:
        raise ValueError("The frozen Report 002 suite was changed")
    identities = {folder: adapter_identity(ROOT / "outputs" / folder, MODEL, REVISION)
                  for folder in ("math-soup", "math-soup-run-002")}
    if identities["math-soup"]["files"]["adapter_model.safetensors"] == identities["math-soup-run-002"]["files"]["adapter_model.safetensors"]:
        raise ValueError("The two comparison adapters must differ")
    marker = json.dumps({"bundle": "mtai-report002-20261204", "suite_manifest_sha256": SUITE_SHA256}, sort_keys=True).encode()
    payloads = {name: marker if name == MARKER else (ROOT / name).read_bytes() for name in DATA_FILES}
    source_payloads = {name: (ROOT / name).read_bytes() for name in SOURCE_FILES}
    data_zip, source_zip = zip_payloads(payloads), zip_payloads(source_payloads)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip())
    request = {"report": "002", "suite_id": suite["suite_id"], "suite_manifest_sha256": SUITE_SHA256,
               "questions": 160, "expected_generations": 480, "variants": ["base", "run001", "run002"],
               "model": MODEL, "revision": REVISION, "max_new_tokens": 1536,
               "data_files": {name: hashlib.sha256(content).hexdigest() for name, content in payloads.items()},
               "data_zip_sha256": hashlib.sha256(data_zip).hexdigest(),
               "source_files": {name: hashlib.sha256(content).hexdigest() for name, content in source_payloads.items()},
               "source_zip_sha256": hashlib.sha256(source_zip).hexdigest(),
               "source_commit": commit, "source_worktree_dirty": dirty,
               "source_identity": "Exact source_files hashes are authoritative, including uncommitted hosted runtime source",
               "privacy": "Private Kaggle dataset and notebook; free T4 only; no automatic publication"}
    bootstrap = '''from pathlib import Path
import base64, hashlib, io, json, os, runpy, zipfile

if not Path("/kaggle/working").is_dir():
    raise RuntimeError("Run this notebook on Kaggle with its free T4 GPU selected.")
project = Path("/kaggle/working/MTAI/math-core-solver")
request = json.loads(__REQUEST__)
source = base64.b64decode(__SOURCE__, validate=True)
if hashlib.sha256(source).hexdigest() != request["source_zip_sha256"]:
    raise ValueError("Embedded source checksum failed")
with zipfile.ZipFile(io.BytesIO(source)) as archive:
    if sorted(archive.namelist()) != sorted(request["source_files"]):
        raise ValueError("Unexpected embedded source members")
    for name, expected in request["source_files"].items():
        target = (project / name).resolve()
        if not target.is_relative_to(project.resolve()):
            raise ValueError("Unexpected embedded source path")
        content = archive.read(name)
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError("Embedded source file mismatch: " + name)
        if target.exists() and target.read_bytes() != content:
            raise FileExistsError("Existing source differs; preserve this session first")
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_bytes(content)
request_path = project / "report002-run-input.json"
request_text = json.dumps(request, indent=2) + "\\n"
if request_path.exists() and request_path.read_text(encoding="utf-8") != request_text:
    raise FileExistsError("A different evaluation request is already present")
request_path.write_text(request_text, encoding="utf-8")
os.chdir(project)
runpy.run_path(str(project / "scripts/run_kaggle_report002.py"), run_name="__main__")
'''.replace("__REQUEST__", repr(json.dumps(request, separators=(",", ":")))).replace(
        "__SOURCE__", repr(base64.b64encode(source_zip).decode("ascii")))
    ast.parse(bootstrap)
    overview = '''# MTAI Report 002 — frozen three-model comparison

Run 160 frozen questions for each of the pinned Qwen base, Run 001, and Run 002: **480 generations**.
All variants use the same question-only prompts, FP16 precision, deterministic decoding and 1,536-token budget.
Gemini and Lean repair are disabled. No training occurs; grading is a separate local step.

1. Attach the matching **private** dataset `mtai-report002-data.zip`. Kaggle may expand it automatically.
2. Enable Internet and select the **free GPU T4 x2** option. The script uses only device 0. Do not purchase compute.
3. Use **Save Version → Save & Run All** once. Do not launch an interactive duplicate.
4. Each attempt is saved immediately with its prompt, model identity and evidence hash chain. Errors are retained, not silently retried.
5. Download `/kaggle/working/MTAI/mtai-report002-result.zip` after success to `D:\\MTAI\\math-core-solver`.
   A caught failure instead saves `mtai-report002-partial.zip`; abrupt runtime loss can prevent final archiving.
   The archive excludes base weights and caches. Raw generation records also remain in the saved notebook output.

The notebook checks exact source, adapter and suite hashes before inference. It refuses to overwrite an existing evaluation.
The public-source benchmark can overlap Qwen pretraining; normalized exclusions cannot rule out paraphrases.
Generation completion does not establish accuracy. Separate final-answer and full-solution/proof grading follows locally.
'''
    notebook = {"cells": [
        {"cell_type": "markdown", "id": "report002-overview", "metadata": {}, "source": overview.splitlines(keepends=True)},
        {"cell_type": "code", "id": "report002-execution", "metadata": {"jupyter": {"source_hidden": True}},
         "source": bootstrap.splitlines(keepends=True), "execution_count": None, "outputs": []}],
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, content in {"mtai-report002-data.zip": data_zip, "report002-kaggle.py": bootstrap.encode(),
                          "report002-run-input.json": (json.dumps(request, indent=2) + "\n").encode()}.items():
        path = output_dir / name
        if path.exists() and path.read_bytes() != content:
            raise FileExistsError("Preserve the existing built bundle before rebuilding: " + str(path))
        path.write_bytes(content)
    notebook_bytes = (json.dumps(notebook, indent=2, ensure_ascii=False) + "\n").encode()
    notebook_path = ROOT / "notebooks/evaluate_report002_kaggle.ipynb"
    notebook_path.write_bytes(notebook_bytes)
    (output_dir / notebook_path.name).write_bytes(notebook_bytes)
    if ROOT.parent.name.casefold() == "mtai":
        shutil.copy2(notebook_path, ROOT.parent / notebook_path.name)
    summary = {"notebook": str(notebook_path), "notebook_sha256": hashlib.sha256(notebook_bytes).hexdigest(),
               "dataset_zip": str(output_dir / "mtai-report002-data.zip"), "dataset_zip_bytes": len(data_zip),
               "data_zip_sha256": request["data_zip_sha256"], "source_zip_sha256": request["source_zip_sha256"],
               "standalone_script": str(output_dir / "report002-kaggle.py"), "questions": 160, "generations": 480,
               "input_files": len(payloads), "source_files": len(source_payloads)}
    (output_dir / "build-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs/report002-kaggle-20261204")
    print(json.dumps(build(parser.parse_args().output_dir), indent=2))


if __name__ == "__main__":
    main()
