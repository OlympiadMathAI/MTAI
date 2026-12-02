"""Build the private-data Kaggle notebook/script for MTAI's 10k+ experiment."""

from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import io
import json
from pathlib import Path
import shutil
import zipfile

from run_kaggle_run002 import DATA_NAMES, validate_data


ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILES = (
    "prepare_data.py", "prepare_soup.py", "train.py", "solver_prompt.py", "solve_local.py", "export_model.py",
    "requirements-soup.txt", "requirements-inference.txt", "scripts/run_kaggle_run002.py",
    "scripts/capture_run002_training.py",
)


def zip_files(directory: Path, names: tuple[str, ...]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name in names:
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 2, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, (directory / name).read_bytes())
    return buffer.getvalue()


def build(data_dir: Path, output_dir: Path) -> dict:
    counts = validate_data(data_dir)
    data_files = {name: hashlib.sha256((data_dir / name).read_bytes()).hexdigest() for name in DATA_NAMES}
    dataset_zip = zip_files(data_dir, DATA_NAMES)
    source_zip = zip_files(ROOT, SOURCE_FILES)
    source_files = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in SOURCE_FILES}
    run_input = {"experiment": "002", "data_files": data_files,
                 "data_zip_sha256": hashlib.sha256(dataset_zip).hexdigest(),
                 "source_files": source_files, "source_zip_sha256": hashlib.sha256(source_zip).hexdigest(),
                 "planned_counts": counts, "epochs": 1, "selected_gpu": "one NVIDIA T4",
                 "privacy": "Private dataset and private notebook; no automatic publication"}
    bootstrap = '''from pathlib import Path
import base64, hashlib, io, json, os, runpy, zipfile

if not Path("/kaggle/working").is_dir():
    raise RuntimeError("This notebook runs only on Kaggle, with the free GPU T4 option selected.")
project = Path("/kaggle/working/MTAI/math-core-solver")
source = base64.b64decode(__SOURCE_BASE64__, validate=True)
request = json.loads(__REQUEST_JSON__)
if hashlib.sha256(source).hexdigest() != request["source_zip_sha256"]:
    raise ValueError("Embedded source archive checksum failed")
with zipfile.ZipFile(io.BytesIO(source)) as archive:
    if sorted(archive.namelist()) != sorted(request["source_files"]):
        raise ValueError("Unexpected embedded source files")
    for name, digest in request["source_files"].items():
        target = (project / name).resolve()
        if not target.is_relative_to(project.resolve()):
            raise ValueError("Unexpected embedded source path")
        content = archive.read(name)
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError("Embedded source checksum mismatch: " + name)
        if target.exists() and target.read_bytes() != content:
            raise FileExistsError("Existing source differs; preserve this session before importing another notebook")
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_bytes(content)
request_path = project / "run-input.json"
request_text = json.dumps(request, indent=2) + "\\n"
if request_path.exists() and request_path.read_text(encoding="utf-8") != request_text:
    raise FileExistsError("A different run is already present")
request_path.write_text(request_text, encoding="utf-8")
os.chdir(project)
runpy.run_path(str(project / "scripts/run_kaggle_run002.py"), run_name="__main__")
'''.replace("__SOURCE_BASE64__", repr(base64.b64encode(source_zip).decode("ascii"))).replace(
        "__REQUEST_JSON__", repr(json.dumps(run_input, separators=(",", ":"))))
    ast.parse(bootstrap)
    overview = f'''# MTAI Run 002 — 10k+ math training on a free T4

This saved run trains a fresh LoRA adapter from the pinned Qwen2.5-Math-1.5B-Instruct base using Soup 0.78.0.
It preserves the first adapter and Report 001. No Gemini API or paid cloud compute is used.

**Prepared data:** {counts['external_train']:,} training-side conversations and {counts['external_validation']:,} external held-out questions.
Soup reserves {counts['internal_validation']:,} internal validation questions, leaving **{counts['optimizer_train']:,} actual optimizer-training questions**.
One epoch is planned, with {counts['expected_optimizer_steps']:,} optimizer updates (batch 1, accumulation 8).
Every complete conversation was filtered to at most 2,048 tokens; excluded evaluation hashes travel with the private dataset.

1. Attach the matching private dataset `mtai-run002-data.zip` (Kaggle may expand the ZIP; both forms are supported).
2. Enable Internet and select the **free GPU T4 x2** option. Only one T4 is used. Do not select paid compute.
3. Use **Save Version → Save & Run All** once to launch a saved background run. Do not also run the cell interactively.
4. The first 100 optimizer updates produce a throughput estimate without restarting training.
5. Native Soup checkpoints are saved every 100 steps (latest three retained). A failed run is marked partial, not complete.
6. Download `/kaggle/working/MTAI/mtai-run002-result.zip` when completed. The failure handler saves `mtai-run002-partial.zip` when it can run;
   abrupt runtime loss can prevent final archiving, so retain available native checkpoints before discarding a session.
   Save downloads under `D:\\MTAI\\math-core-solver`. The adapter is `outputs/math-soup-run-002/` inside the archive.

The source and data checksums are pinned in the cell. It refuses to overwrite an existing run or accept fewer than 10,000 optimizer examples.
Training loss and completion do not establish mathematical accuracy. A new evaluation will be recorded separately.
'''
    notebook = {"cells": [
        {"cell_type": "markdown", "id": "run002-overview", "metadata": {}, "source": overview.splitlines(keepends=True)},
        {"cell_type": "code", "id": "run002-execution", "metadata": {"jupyter": {"source_hidden": True}},
         "source": bootstrap.splitlines(keepends=True), "execution_count": None, "outputs": []}],
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "mtai-run002-data.zip").write_bytes(dataset_zip)
    (output_dir / "run002-kaggle.py").write_text(bootstrap, encoding="utf-8", newline="\n")
    notebook_path = ROOT / "notebooks/train_soup_kaggle_run002.ipynb"
    notebook_path.write_text(json.dumps(notebook, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    shutil.copy2(notebook_path, output_dir / notebook_path.name)
    if ROOT.parent.name.casefold() == "mtai":
        shutil.copy2(notebook_path, ROOT.parent / notebook_path.name)
    (output_dir / "run-input.json").write_text(json.dumps(run_input, indent=2) + "\n", encoding="utf-8")
    summary = {"notebook": str(notebook_path), "standalone_script": str(output_dir / "run002-kaggle.py"),
               "dataset_zip": str(output_dir / "mtai-run002-data.zip"), "dataset_zip_bytes": len(dataset_zip),
               "data_zip_sha256": run_input["data_zip_sha256"], "source_zip_sha256": run_input["source_zip_sha256"],
               "counts": counts}
    (output_dir / "build-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data/math-run-002-20261202")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "outputs/experiment-002-20261202/kaggle")
    args = parser.parse_args()
    print(json.dumps(build(args.data_dir, args.output_dir), indent=2))


if __name__ == "__main__":
    main()
