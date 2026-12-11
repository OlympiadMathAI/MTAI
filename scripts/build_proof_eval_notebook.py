"""Build a private development-proof notebook; keep reference proofs local."""
from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import run_kaggle_proof_eval as runtime

DEFAULT_ADAPTER = ROOT / "outputs/report005-kaggle-20261208/staged-inputs/inputs/report005/candidate"
DEFAULT_SELECTION = ROOT / "reports/pilot-004-20261205/development-selection.json"


def zip_payloads(payloads: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in sorted(payloads.items()):
            if not runtime.common.safe_member(name):
                raise ValueError("Unsafe bundle member")
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, content)
    return buffer.getvalue()


def private_payloads(suite_dir: Path, adapter_dir: Path, receipt: dict, suite_hash: str) -> dict[str, bytes]:
    """Explicit upload projection: references, review packets and tests omitted."""
    manifest, _ = runtime.validate_suite(suite_dir, suite_hash, with_references=True)
    runtime.validate_adapter(adapter_dir, receipt)
    marker = {"bundle": "proof-development-evaluation", "suite_id": manifest["suite_id"],
              "suite_manifest_sha256": suite_hash, "reference_policy": "local_only"}
    payloads = {runtime.MARKER: json.dumps(marker, sort_keys=True).encode("utf-8"),
                runtime.RECEIPT: (json.dumps(receipt, indent=2) + "\n").encode("utf-8")}
    payloads.update({runtime.SUITE_REL + "/" + name: (suite_dir / name).read_bytes()
                     for name in ("manifest.json", "questions.jsonl")})
    payloads.update({runtime.ADAPTER_REL + "/" + name: (adapter_dir / name).read_bytes()
                     for name in runtime.common.ADAPTER_NAMES})
    if set(payloads) != set(runtime.DATA_FILES):
        raise ValueError("Unexpected proof upload allowlist")
    return payloads


def bootstrap(source_zip: bytes, request: dict, entrypoint: str = "scripts/run_kaggle_proof_eval.py") -> str:
    code = '''from pathlib import Path, PurePosixPath
import base64, hashlib, io, json, os, runpy, stat, sys, zipfile

if not Path("/kaggle/working").is_dir():
    raise RuntimeError("Select a free Kaggle T4 allocation before running.")
project = Path("/kaggle/working/MTAI/math-core-solver")
request = json.loads(__REQUEST__)
source = base64.b64decode(__SOURCE__, validate=True)
if hashlib.sha256(source).hexdigest() != request["source_zip_sha256"]:
    raise ValueError("Source ZIP checksum mismatch")
with zipfile.ZipFile(io.BytesIO(source)) as archive:
    entries = archive.infolist()
    if sorted(i.filename for i in entries) != sorted(request["source_files"]) or any(stat.S_ISLNK(i.external_attr >> 16) for i in entries):
        raise ValueError("Unexpected, duplicate or symlink source member")
    checked = {}
    for name, expected in request["source_files"].items():
        relative = PurePosixPath(name)
        target = project / name
        if relative.is_absolute() or ".." in relative.parts or "\\\\" in name or ":" in name or str(relative) != name or target.is_symlink() or not target.resolve().is_relative_to(project.resolve()):
            raise ValueError("Unsafe source member")
        raw = archive.read(name)
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("Source file checksum mismatch")
        if target.exists() and target.read_bytes() != raw:
            raise FileExistsError("Different source already exists; preserve this session")
        checked[target] = raw
    for target, raw in checked.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            with target.open("xb") as handle:
                handle.write(raw)
request_path = project / "proof-eval-input.json"
request_text = json.dumps(request, indent=2) + "\\n"
if request_path.is_symlink() or (request_path.exists() and request_path.read_text(encoding="utf-8") != request_text):
    raise FileExistsError("Different proof request already exists; preserve this session")
if not request_path.exists():
    request_path.write_text(request_text, encoding="utf-8")
os.chdir(project)
notebook_argv = sys.argv
try:
    sys.argv = [str(project / __ENTRYPOINT__)]
    runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    sys.argv = notebook_argv
'''.replace("__ENTRYPOINT__", repr(entrypoint)).replace("__REQUEST__", repr(json.dumps(request, separators=(",", ":")))).replace(
        "__SOURCE__", repr(base64.b64encode(source_zip).decode("ascii")))
    ast.parse(code)
    return code


def build(suite_dir: Path, output_dir: Path, suite_sha256: str, adapter_dir: Path = DEFAULT_ADAPTER,
          selection_path: Path = DEFAULT_SELECTION) -> dict:
    suite_dir, output_dir, adapter_dir, selection_path = (Path(p).resolve() for p in (suite_dir, output_dir, adapter_dir, selection_path))
    if any(not p.is_relative_to(ROOT.resolve()) or p == ROOT.resolve() for p in (suite_dir, output_dir, adapter_dir, selection_path)):
        raise ValueError("Retain all preparation inputs and outputs under the repository")
    if output_dir.exists():
        raise FileExistsError("Use a new output directory; preserve existing proof bundles")
    if any(output_dir.is_relative_to(p) or p.is_relative_to(output_dir) for p in (suite_dir, adapter_dir)):
        raise ValueError("Bundle output must not overlap source data or adapters")
    if runtime.sha256(selection_path) != runtime.DEVELOPMENT_SELECTION_SHA256:
        raise ValueError("The original frozen development selection changed")
    selection = runtime.common.validate_selection(runtime.read_json(selection_path))
    receipt = {"experiment": "pilot-004", "status": "frozen", **selection,
               "development_selection_sha256": runtime.DEVELOPMENT_SELECTION_SHA256}
    data = private_payloads(suite_dir, adapter_dir, receipt, suite_sha256)
    manifest = runtime.read_json(suite_dir / "manifest.json")
    count = manifest["counts"]["questions"]
    sources = {name: (ROOT / name).read_bytes() for name in runtime.SOURCE_FILES}
    data_zip, source_zip = zip_payloads(data), zip_payloads(sources)
    request = {"suite_id": manifest["suite_id"], "phase": runtime.PHASE, "model": runtime.MODEL, "revision": runtime.REVISION,
               "variants": ["base", "candidate"], "questions": count, "expected_generations": 2 * count,
               "generation": runtime.GENERATION, "baseline_runtime": runtime.BASELINE_RUNTIME,
               "selection": selection, "development_selection_sha256": runtime.DEVELOPMENT_SELECTION_SHA256,
               "suite_manifest_sha256": suite_sha256, "reference_policy": "local_only",
               "data_files": {name: hashlib.sha256(raw).hexdigest() for name, raw in data.items()},
               "source_files": {name: hashlib.sha256(raw).hexdigest() for name, raw in sources.items()},
               "data_zip_sha256": hashlib.sha256(data_zip).hexdigest(), "source_zip_sha256": hashlib.sha256(source_zip).hexdigest(),
               "assessment": runtime.ASSESSMENT, "training": False, "automatic_promotion": False,
               "privacy": "Private development questions only. Reference proofs, reviewer packets and reserved test content stay local."}
    code = bootstrap(source_zip, request)
    overview = f'''# MTAI development proof evaluation: {manifest['suite_id']}

Compare the original Qwen base with unchanged Pilot 004 step 14 on **{count} proofs**: **{2 * count} responses**.
Both use FP16, greedy decoding, seed 42 and up to 2,048 new tokens within a 4,096-token context.
This independent development comparison does not reuse Report 005 scores or its output budget.
Complete-proof correctness requires subsequent blinded assistant review. There is no exact-answer credit, training or automatic promotion.

1. Upload `{runtime.DATA_ARCHIVE}` as a new **private** Kaggle dataset and attach it here.
   Both the original ZIP and Kaggle's expanded layout are supported, with exact file hashes.
2. Enable Internet and select the **free GPU T4 x2** allocation; only device 0 is used.
3. Use **Save Version > Save & Run All** once; preserve an existing run instead of launching a duplicate.
4. Download `MTAI/mtai-{manifest['suite_id']}-result.zip` into the local project workspace.
   A caught failure retains `mtai-{manifest['suite_id']}-partial.zip` for inspection.

The runtime is pinned to PyTorch 2.11.0+cu130 / CUDA 13.0. Changed runtime versions fail before generation.
Reference proofs and reserved test contents are not in the upload. Keep this notebook and dataset private.
'''
    notebook = {"nbformat": 4, "nbformat_minor": 5,
                "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
                "cells": [{"cell_type": "markdown", "id": "proof-eval-overview", "metadata": {}, "source": overview.splitlines(keepends=True)},
                          {"cell_type": "code", "id": "proof-eval-run", "metadata": {"jupyter": {"source_hidden": True}}, "execution_count": None, "outputs": [], "source": code.splitlines(keepends=True)}]}
    output_dir.mkdir(parents=True, exist_ok=False)
    stage = output_dir / "staged-inputs"
    for name, raw in {**sources, **data}.items():
        path = stage / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(raw)
    runtime.validate_inputs(stage, request)
    artifacts = {runtime.DATA_ARCHIVE: data_zip, "proof-eval-source.zip": source_zip,
                 "proof-eval-kaggle.py": code.encode("utf-8"),
                 runtime.REQUEST_NAME: (json.dumps(request, indent=2) + "\n").encode("utf-8"),
                 "evaluate_proof_eval_kaggle.ipynb": (json.dumps(notebook, indent=2, ensure_ascii=False) + "\n").encode("utf-8")}
    for name, raw in artifacts.items():
        with (output_dir / name).open("xb") as handle:
            handle.write(raw)
    summary = {"suite_id": manifest["suite_id"], "questions": count, "generations": 2 * count,
               "notebook": str(output_dir / "evaluate_proof_eval_kaggle.ipynb"), "references_uploaded": False,
               "suite_manifest_sha256": suite_sha256, "artifact_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in artifacts.items()}}
    with (output_dir / "build-summary.json").open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite-dir", type=Path, required=True)
    parser.add_argument("--suite-sha256", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--adapter-dir", type=Path, default=DEFAULT_ADAPTER)
    parser.add_argument("--selection", type=Path, default=DEFAULT_SELECTION)
    args = parser.parse_args()
    print(json.dumps(build(args.suite_dir, args.output_dir, args.suite_sha256, args.adapter_dir, args.selection), indent=2))
