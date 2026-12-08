"""Build a private broader-evaluation bundle for unchanged Pilot 004 step 14."""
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

from run_kaggle_report005 import (ADAPTER_NAMES, ADAPTER_REL, DATA_FILES, DEVELOPMENT_SELECTION_SHA256, MARKER,
    MODEL, RECEIPT, REVISION, SOURCE_FILES, SUITE_REL, BASELINE_RUNTIME, safe_member,
    sha256, validate_inputs, validate_selection)

ROOT = Path(__file__).resolve().parents[1]


def zip_payloads(payloads: dict[str, bytes]) -> bytes:
    if not all(safe_member(name) for name in payloads):
        raise ValueError("Unsafe archive member")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, content in sorted(payloads.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, content)
    return buffer.getvalue()


def bootstrap(source_zip: bytes, request: dict) -> str:
    code = '''from pathlib import Path
import base64, hashlib, io, json, os, runpy, stat, sys, zipfile

if not Path("/kaggle/working").is_dir():
    raise RuntimeError("Use Kaggle with its free T4 GPU selected.")
project = Path("/kaggle/working/MTAI/math-core-solver")
request = json.loads(__REQUEST__)
source = base64.b64decode(__SOURCE__, validate=True)
if hashlib.sha256(source).hexdigest() != request["source_zip_sha256"]:
    raise ValueError("Source archive checksum mismatch")
with zipfile.ZipFile(io.BytesIO(source)) as archive:
    if sorted(archive.namelist()) != sorted(request["source_files"]) or any(stat.S_ISLNK(i.external_attr >> 16) for i in archive.infolist()):
        raise ValueError("Unexpected, duplicate or symlink source member")
    checked = {}
    for name, expected in request["source_files"].items():
        target = (project / name).resolve()
        if not target.is_relative_to(project.resolve()):
            raise ValueError("Source path escapes project")
        content = archive.read(name)
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError("Source checksum differs: " + name)
        if target.exists() and target.read_bytes() != content:
            raise FileExistsError("Different source already exists; preserve this session")
        checked[target] = content
    for target, content in checked.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_bytes(content)
request_path = project / "report005-input.json"
request_text = json.dumps(request, indent=2) + "\\n"
if request_path.exists() and request_path.read_text(encoding="utf-8") != request_text:
    raise FileExistsError("A different frozen test request already exists")
request_path.write_text(request_text, encoding="utf-8")
os.chdir(project)
notebook_argv = sys.argv
try:
    sys.argv = [str(project / "scripts/run_kaggle_report005.py")]
    runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    sys.argv = notebook_argv
'''.replace("__REQUEST__", repr(json.dumps(request, separators=(",", ":")))).replace(
        "__SOURCE__", repr(base64.b64encode(source_zip).decode("ascii")))
    ast.parse(code)
    return code


def build(selection_path: Path, selection_sha256: str, adapter_dir: Path, suite_dir: Path, suite_sha256: str, output_dir: Path) -> dict:
    # Fail before opening the broader questions/references unless selection exists
    # and exactly matches the immutable development decision supplied by the user.
    if not selection_path.is_file() or selection_path.name != "development-selection.json":
        raise FileNotFoundError("Create and freeze development-selection.json before building the test")
    if sha256(selection_path) != selection_sha256:
        raise ValueError("Development selection changed after its hash was frozen")
    if selection_sha256 != DEVELOPMENT_SELECTION_SHA256:
        raise ValueError("Only the frozen Pilot 004 development selection may be tested")
    full_selection = json.loads(selection_path.read_text(encoding="utf-8"))
    selection = validate_selection(full_selection)
    if output_dir.exists():
        raise FileExistsError("Use a new output directory; preserve any existing test bundle")
    if not output_dir.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError("Retain this private bundle under the repository")
    if sha256(suite_dir / "manifest.json") != suite_sha256:
        raise ValueError("The frozen broader-suite manifest changed")
    suite = json.loads((suite_dir / "manifest.json").read_text(encoding="utf-8"))
    if suite.get("status") != "frozen_before_report005_generation" or suite.get("report") != "005" or suite.get("review", {}).get("unresolved") != 0:
        raise ValueError("Freeze resolved Report 005 reference reviews before building")
    count = suite["counts"]["questions"]
    if type(count) is not int or not 1 <= count <= 192:
        raise ValueError("Invalid reviewed suite size")
    identity = json.loads((adapter_dir / "pilot-checkpoint.json").read_text(encoding="utf-8"))
    if identity != selection["checkpoint_identity"] or sha256(adapter_dir / "adapter_model.safetensors") != identity["adapter_sha256"] or sha256(adapter_dir / "adapter_config.json") != identity["config_sha256"]:
        raise ValueError("Adapter is not the frozen selected checkpoint")
    receipt = {"experiment": "pilot-004", "status": "frozen", **selection, "development_selection_sha256": selection_sha256}
    payloads = {MARKER: json.dumps({"bundle": "report005-broader-evaluation", "selection_sha256": selection_sha256, "suite_manifest_sha256": suite_sha256}, sort_keys=True).encode(),
                RECEIPT: (json.dumps(receipt, indent=2) + "\n").encode()}
    payloads.update({SUITE_REL + "/" + name: (suite_dir / name).read_bytes() for name in ("manifest.json", "questions.jsonl", "references.jsonl")})
    payloads.update({ADAPTER_REL + "/" + name: (adapter_dir / name).read_bytes() for name in ADAPTER_NAMES})
    if set(payloads) != set(DATA_FILES):
        raise ValueError("Test data allowlist changed")
    source_payloads = {name: (ROOT / name).read_bytes() for name in SOURCE_FILES}
    data_zip = zip_payloads(payloads); source_zip = zip_payloads(source_payloads)
    request = {"phase": "broader_evaluation", "experiment": "pilot-004", "report": "005", "model": MODEL, "revision": REVISION,
               "selection": selection, "development_selection_sha256": selection_sha256, "suite_manifest_sha256": suite_sha256,
               "variants": ["base", "candidate"], "questions": count, "expected_generations": 2 * count,
               "generation": {"dtype": "float16", "seed": 42, "max_new_tokens": 1536, "do_sample": False, "num_beams": 1},
               "baseline_runtime": BASELINE_RUNTIME,
               "data_files": {n: hashlib.sha256(v).hexdigest() for n, v in payloads.items()}, "data_zip_sha256": hashlib.sha256(data_zip).hexdigest(),
               "source_files": {n: hashlib.sha256(v).hexdigest() for n, v in source_payloads.items()}, "source_zip_sha256": hashlib.sha256(source_zip).hexdigest(),
               "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
               "source_worktree_dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()),
               "source_identity": "Exact source hashes identify execution; commit is contextual.",
               "privacy": "Private dataset and notebook; only the free T4 option. No development review records uploaded.",
               "policy": "Broader comparison of unchanged Pilot 004 step 14, reported separately from Report 004. No training, Gemini, Lean, automatic promotion or unrecorded retry."}
    code = bootstrap(source_zip, request)
    overview = f'''# MTAI Report 005 - broader evaluation of Pilot 004

Compare the original **Qwen2.5-Math-1.5B-Instruct** with frozen checkpoint **{selection['selected_variant']}**.
Both answer the same **{count} reviewed questions: {2 * count} responses** total.
Generation matches development: FP16, greedy decoding, seed 42 and 1,536 new tokens.
Mathematical grading happens separately; answer matches do not establish valid reasoning.

1. Attach the matching **private** dataset `mtai-report005-data.zip`.
2. Enable Internet and select the **free GPU T4 x2** option; only device 0 is used.
3. Use **Save Version > Save & Run All** once. Do not start an interactive duplicate.
4. Download `MTAI/mtai-report005-result.zip` to `D:\\MTAI\\math-core-solver` after completion. This saved run continues without keeping your laptop on.
   A caught failure retains `mtai-report005-partial.zip`; preserve it before deciding on a retry.

The selection, checkpoint, source and test bytes are pinned by hashes. No training, paid compute,
Gemini, Lean, automatic model promotion or upload of development grades occurs.
'''
    notebook = {"cells": [
        {"cell_type": "markdown", "id": "report005-overview", "metadata": {}, "source": overview.splitlines(keepends=True)},
        {"cell_type": "code", "id": "report005-run", "metadata": {"jupyter": {"source_hidden": True}}, "execution_count": None, "outputs": [], "source": code.splitlines(keepends=True)}],
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    output_dir.mkdir(parents=True, exist_ok=False)
    stage = output_dir / "staged-inputs"
    for name, content in {**source_payloads, **payloads}.items():
        target = stage / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    validate_inputs(stage, request)
    (output_dir / "mtai-report005-data.zip").write_bytes(data_zip)
    (output_dir / "report005-source.zip").write_bytes(source_zip)
    (output_dir / "report005-kaggle.py").write_text(code, encoding="utf-8", newline="\n")
    (output_dir / "report005-input.json").write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8", newline="\n")
    notebook_bytes = (json.dumps(notebook, indent=2, ensure_ascii=False) + "\n").encode()
    notebook_path = ROOT / "notebooks/evaluate_report005_kaggle.ipynb"
    if notebook_path.exists() and notebook_path.read_bytes() != notebook_bytes:
        raise FileExistsError("An existing test notebook differs; preserve it before creating another test")
    notebook_path.write_bytes(notebook_bytes)
    (output_dir / notebook_path.name).write_bytes(notebook_bytes)
    if ROOT.parent.name.casefold() == "mtai":
        shutil.copy2(notebook_path, ROOT.parent / notebook_path.name)
    summary = {"notebook": str(notebook_path), "notebook_sha256": sha256(notebook_path), "data_zip_bytes": len(data_zip),
               "data_zip_sha256": request["data_zip_sha256"], "source_zip_sha256": request["source_zip_sha256"],
               "development_selection_sha256": selection_sha256, "selected_variant": selection["selected_variant"], "questions": count, "generations": 2 * count}
    (output_dir / "build-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--selection-sha256", required=True)
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--suite", type=Path, required=True)
    parser.add_argument("--suite-sha256", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.selection, args.selection_sha256, args.adapter, args.suite, args.suite_sha256, args.output_dir), indent=2))
