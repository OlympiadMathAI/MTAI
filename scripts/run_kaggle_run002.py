"""Run the private, prefiltered MTAI experiment 002 on one free Kaggle T4.

Invoked only by the generated notebook/script, whose run-input.json pins the
exact source and input bytes. Never starts a paid provider or publishes outputs.
"""

from __future__ import annotations

import hashlib
from contextlib import closing
import json
import math
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import time
import zipfile


ROOT = Path(__file__).resolve().parents[1]
MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"
DATA_REVISION = "1b05109f9e5c1ad06c0663519502416c30b300f8"
DATA_NAMES = ("train.jsonl", "validation.jsonl", "manifest.json", "exclusions.sha256.txt")
DEPENDENCY_PINS = {
    "transformers": "5.20.2", "trl": "0.29.1", "peft": "0.21.2",
    "bitsandbytes": "0.50.2", "accelerate": "1.15.0",
}
DATA_DIR = ROOT / "data" / "math-run-002"
SOUP_DIR = ROOT / "data" / "soup-run-002"
ADAPTER = ROOT / "outputs" / "math-soup-run-002"
LOGS = ROOT / "logs" / "run-002"
RESULT = ROOT / "outputs" / "run-002-status.json"


def file_hash(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def restore_data(input_root: Path, destination: Path, expected: dict[str, str], zip_hash: str) -> None:
    """Handle both Kaggle preserved ZIPs and automatically extracted datasets."""
    if set(expected) != set(DATA_NAMES):
        raise ValueError("Unexpected input file allowlist")
    if destination.exists() and any(destination.iterdir()):
        raise FileExistsError("Run002 data already exists; do not start the notebook twice")
    archives = [path for path in input_root.rglob("mtai-run002-data.zip") if file_hash(path) == zip_hash]
    payloads = {}
    if len(archives) > 1:
        raise ValueError("Multiple matching Run002 data archives were attached")
    if archives:
        with zipfile.ZipFile(archives[0]) as archive:
            if sorted(archive.namelist()) != sorted(expected):
                raise ValueError("Unexpected data archive members")
            for name in expected:
                payloads[name] = archive.read(name)
    else:
        candidates = []
        for manifest in input_root.rglob("manifest.json"):
            if file_hash(manifest) != expected["manifest.json"]:
                continue
            directory = manifest.parent
            if all((directory / name).is_file() and file_hash(directory / name) == digest
                   for name, digest in expected.items()):
                candidates.append(directory)
        if len(candidates) != 1:
            raise ValueError("Attach exactly one matching private Run002 dataset; expected ZIP or its extracted files")
        payloads = {name: (candidates[0] / name).read_bytes() for name in expected}
    for name, content in payloads.items():
        if hashlib.sha256(content).hexdigest() != expected[name]:
            raise ValueError(f"Input checksum mismatch: {name}")
    destination.mkdir(parents=True, exist_ok=True)
    for name, content in payloads.items():
        (destination / name).write_bytes(content)


def validate_data(directory: Path) -> dict:
    sys.path.insert(0, str(ROOT))
    from prepare_data import problem_id
    from train import read_training_splits

    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if manifest["origin"]["resolved_revision"] != DATA_REVISION:
        raise ValueError("Unexpected dataset revision")
    tokenizer = manifest["tokenizer"]
    if tokenizer["model"] != MODEL or tokenizer["revision"] != REVISION or tokenizer["max_length"] != 2048:
        raise ValueError("Unexpected tokenizer/model preparation")
    training, validation = read_training_splits(directory)
    exclusions = set((directory / "exclusions.sha256.txt").read_text(encoding="ascii").splitlines())
    ids = set()
    for row in training + validation:
        identity = problem_id(row["problem"])
        if row["id"] != identity or identity in exclusions or identity in ids:
            raise ValueError("Duplicate, excluded, or incorrectly identified question")
        if not isinstance(row["token_count"], int) or not 1 <= row["token_count"] <= 2048:
            raise ValueError("Invalid complete-conversation token count")
        ids.add(identity)
    expected_optimizer = int(len(training) * (1 - 0.1))
    if expected_optimizer < 10000 or len(validation) < 1000:
        raise ValueError("Prepared data does not satisfy the 10k+ training target")
    for name, expected_rows in (("train", len(training)), ("validation", len(validation))):
        if manifest["counts"][name] != expected_rows:
            raise ValueError("Prepared data count does not match manifest")
    if manifest["counts"]["expected_soup_optimizer_train"] != expected_optimizer:
        raise ValueError("Soup optimizer count does not match the manifest")
    return {"external_train": len(training), "external_validation": len(validation),
            "optimizer_train": expected_optimizer, "internal_validation": len(training) - expected_optimizer,
            "expected_optimizer_steps": math.ceil(expected_optimizer / 8)}


def configure_environment() -> None:
    os.environ.update(CUDA_VISIBLE_DEVICES="0", PYTHONUNBUFFERED="1", WANDB_DISABLED="true",
                      HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false",
                      SOUP_DB_PATH=str(LOGS / "soup-experiments.db"))
    for variable, suffix in {"HF_HOME": "huggingface", "HF_HUB_CACHE": "huggingface/hub",
                             "HF_DATASETS_CACHE": "huggingface/datasets", "PIP_CACHE_DIR": "pip",
                             "TORCH_HOME": "torch", "TMPDIR": "tmp", "TEMP": "tmp", "TMP": "tmp"}.items():
        directory = ROOT / ".cache" / suffix
        directory.mkdir(parents=True, exist_ok=True)
        os.environ[variable] = str(directory)


def run_stage(command: list[str], name: str) -> None:
    with (LOGS / (name + ".log")).open("a", encoding="utf-8") as log:
        log.write("COMMAND: " + repr(command) + "\n")
        with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, encoding="utf-8", errors="replace", bufsize=1) as process:
            try:
                for line in process.stdout:
                    print(line, end="", flush=True)
                    log.write(line)
                    log.flush()
                code = process.wait()
            except BaseException:
                process.terminate()
                raise
        if code:
            raise subprocess.CalledProcessError(code, command)


def validate_completion(evidence: dict, counts: dict) -> None:
    """Do not turn a partial run or a merely saved adapter into completion."""
    if evidence.get("status") != "optimizer_completed":
        raise ValueError("Trainer did not finish normally")
    if evidence.get("training_rows") != counts["optimizer_train"]:
        raise ValueError("Actual optimizer training count differs from the prepared target")
    if evidence.get("validation_rows") != counts["internal_validation"]:
        raise ValueError("Actual internal validation count differs from the prepared target")
    if evidence.get("global_step") != counts["expected_optimizer_steps"]:
        raise ValueError("Actual optimizer step count differs from a complete one-epoch run")
    if not isinstance(evidence.get("epoch"), (int, float)) or evidence["epoch"] < 0.999:
        raise ValueError("Trainer did not complete one epoch")
    if not math.isfinite(float(evidence.get("metrics", {}).get("train_loss", float("nan")))):
        raise ValueError("Final train loss is missing or non-finite")


def native_completion(adapter: Path, prepared: Path, db_path: Path, counts: dict) -> dict:
    provenance = json.loads((adapter / "soup_run.json").read_text(encoding="utf-8"))
    if provenance.get("base_revision") != REVISION or provenance.get("training_data_sha256") != file_hash(prepared / "train.jsonl"):
        raise ValueError("Final Soup provenance does not match prepared training input")
    with closing(sqlite3.connect(db_path)) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute("SELECT run_id,status,total_steps,duration_secs,output_dir FROM runs WHERE run_id=?",
                                 (provenance["run_id"],)).fetchone()
    if row is None or row["status"] != "completed" or row["total_steps"] != counts["expected_optimizer_steps"]:
        raise ValueError("Soup native run record is not a completed full run")
    if Path(row["output_dir"]).resolve() != adapter.resolve():
        raise ValueError("Soup native run record refers to another model output")
    return dict(row)


def make_result_archive(completed: bool) -> Path:
    """Retain useful outputs without copying base weights or caches into the ZIP."""
    filename = "mtai-run002-result.zip" if completed else "mtai-run002-partial.zip"
    archive_path = ROOT.parent / filename
    if archive_path.exists():
        raise FileExistsError(f"Result archive already exists: {archive_path}")
    roots = [LOGS, ADAPTER]
    singles = [RESULT, ROOT / "run-input.json", ROOT / "runtime-constraints.txt",
               DATA_DIR / "manifest.json", DATA_DIR / "validation.jsonl", DATA_DIR / "exclusions.sha256.txt",
               SOUP_DIR / "manifest.json", SOUP_DIR / "soup.yaml", SOUP_DIR / "validation.jsonl"]
    if (LOGS / "soup-experiments.db").exists():
        with closing(sqlite3.connect(LOGS / "soup-experiments.db")) as source:
            with closing(sqlite3.connect(LOGS / "soup-experiments-snapshot.db")) as target:
                source.backup(target)
    with zipfile.ZipFile(archive_path, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for root in roots:
            if root.is_dir():
                for path in sorted(root.rglob("*")):
                    if path.is_file():
                        archive.write(path, str(path.relative_to(ROOT)))
        for path in singles:
            if path.is_file():
                archive.write(path, str(path.relative_to(ROOT)))
    return archive_path


def main() -> None:
    if not Path("/kaggle/working").is_dir():
        raise RuntimeError("This training entry point runs only on Kaggle")
    if not (3, 11) <= sys.version_info[:2] < (3, 14):
        raise RuntimeError("The pinned Soup setup requires Python 3.11-3.13")
    if RESULT.exists() or (ADAPTER.exists() and any(ADAPTER.iterdir())):
        raise FileExistsError("Existing Run002 output found. Download it; do not launch a duplicate training run")
    LOGS.mkdir(parents=True, exist_ok=True)
    configure_environment()
    os.chdir(ROOT)
    request = json.loads((ROOT / "run-input.json").read_text(encoding="utf-8"))
    status = {"experiment": "002", "status": "preparing", "base_model": MODEL, "base_revision": REVISION,
              "epochs": 1, "minimum_optimizer_examples": 10000, "started_unix": time.time()}
    save_json(RESULT, status)
    completed = False
    try:
        if shutil.disk_usage(ROOT).free < 10 * 1024**3:
            raise RuntimeError("Run002 needs at least 10 GiB free workspace space before setup")
        restore_data(Path("/kaggle/input"), DATA_DIR, request["data_files"], request["data_zip_sha256"])
        counts = validate_data(DATA_DIR)
        status["counts"] = counts
        save_json(RESULT, status)
        probe = subprocess.run([sys.executable, "-c", "import torch,json; assert torch.cuda.is_available(); "
            "name=torch.cuda.get_device_name(0); assert 'T4' in name, 'Run002 requires the selected free T4'; "
            "x=torch.ones((32,32),device='cuda'); assert (x@x).sum().item()>0; "
            "print(json.dumps({'torch':torch.__version__,'gpu':name,'cuda':torch.version.cuda}))"],
            capture_output=True, text=True, check=True)
        runtime = json.loads(probe.stdout.strip().splitlines()[-1])
        if tuple(int(v) for v in runtime["torch"].split("+")[0].split(".")[:2]) < (2, 6):
            raise RuntimeError("A CUDA PyTorch 2.6+ runtime is required")
        status["runtime"] = runtime
        save_json(RESULT, status)
        print(json.dumps({"runtime": runtime, "counts": counts}), flush=True)
        constraints = ["torch==" + runtime["torch"]] + [name + "==" + version for name, version in DEPENDENCY_PINS.items()]
        (ROOT / "runtime-constraints.txt").write_text("\n".join(constraints) + "\n", encoding="utf-8")
        run_stage([sys.executable, "-m", "pip", "install", "-c", "runtime-constraints.txt", "-r", "requirements-soup.txt"], "01-install")
        run_stage([sys.executable, "-m", "pip", "uninstall", "-y", "torchao"], "01-remove-torchao")
        version_probe = "import json; from importlib.metadata import version; expected=" + repr(DEPENDENCY_PINS) + "; " \
                        "actual={name:version(name) for name in expected}; assert actual==expected, actual; " \
                        "print(json.dumps(actual))"
        installed = subprocess.run([sys.executable, "-c", version_probe], capture_output=True, text=True, check=True)
        status["training_dependencies"] = json.loads(installed.stdout)
        save_json(LOGS / "dependency-versions.json", status["training_dependencies"])
        save_json(RESULT, status)
        nf4 = "import torch,bitsandbytes as bnb; from importlib.metadata import version; " \
              "assert version('soup-cli')=='0.78.0'; " \
              "layer=bnb.nn.Linear4bit(64,32,bias=False,compute_dtype=torch.float16,quant_type='nf4',compress_statistics=True).to('cuda'); " \
              "x=torch.randn(2,64,device='cuda',dtype=torch.float16,requires_grad=True); y=layer(x); " \
              "assert torch.isfinite(y).all(); y.float().square().mean().backward(); " \
              "assert x.grad is not None and torch.isfinite(x.grad).all(); print('NF4 forward/backward passed')"
        run_stage([sys.executable, "-c", nf4], "02-gpu-check")
        run_stage([sys.executable, "prepare_soup.py", "--data-dir", str(DATA_DIR), "--output-dir", str(SOUP_DIR),
                   "--model-output", str(ADAPTER), "--model", MODEL, "--revision", REVISION, "--max-length", "2048"], "03-prepare-soup")
        import yaml
        preparation = json.loads((SOUP_DIR / "manifest.json").read_text(encoding="utf-8"))
        if preparation["counts"]["training"] != counts["external_train"] or preparation["counts"]["heldout"] != counts["external_validation"]:
            raise ValueError("Remote tokenizer changed retained counts; refusing a smaller or changed training run")
        input_manifest = json.loads((DATA_DIR / "manifest.json").read_text(encoding="utf-8"))
        if preparation["base"]["chat_template_sha256"] != input_manifest["tokenizer"]["chat_template_sha256"]:
            raise ValueError("Remote tokenizer chat template differs from the prepared input")
        configuration = yaml.safe_load((SOUP_DIR / "soup.yaml").read_text(encoding="utf-8"))
        configuration["training"].update(save_steps=100, logging_steps=10)
        (SOUP_DIR / "soup.yaml").write_text(yaml.safe_dump(configuration, sort_keys=False), encoding="utf-8")
        preparation["generated_files"]["soup.yaml"] = file_hash(SOUP_DIR / "soup.yaml")
        save_json(SOUP_DIR / "manifest.json", preparation)
        run_stage(["soup", "train", "--config", str(SOUP_DIR / "soup.yaml"), "--dry-run"], "04-validate")
        os.environ["MTAI_EXPECTED_TRAIN_COUNT"] = str(counts["optimizer_train"])
        os.environ["MTAI_EXPECTED_EVAL_COUNT"] = str(counts["internal_validation"])
        status["status"] = "training"
        save_json(RESULT, status)
        run_stage([sys.executable, "scripts/capture_run002_training.py", "train", "--config", str(SOUP_DIR / "soup.yaml"), "--yes"], "05-train")
        evidence = json.loads((ADAPTER / "training-observer.json").read_text(encoding="utf-8"))
        validate_completion(evidence, counts)
        native = native_completion(ADAPTER, SOUP_DIR, LOGS / "soup-experiments.db", counts)
        run_stage([sys.executable, "prepare_soup.py", "--output-dir", str(SOUP_DIR), "--finalize-adapter", str(ADAPTER)], "06-finalize")
        status.update(status="completed", completed_unix=time.time(), trainer=evidence, soup_run=native,
                      adapter_sha256=file_hash(ADAPTER / "adapter_model.safetensors"))
        save_json(RESULT, status)
        completed = True
    except BaseException as error:
        status.update(status="failed", failed_stage_error=type(error).__name__, message=str(error), stopped_unix=time.time())
        save_json(RESULT, status)
        raise
    finally:
        archive = make_result_archive(completed)
        print("Download this retained result:", archive, "bytes:", archive.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
