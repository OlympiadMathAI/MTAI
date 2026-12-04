"""Run the frozen three-model Report 002 comparison on one free Kaggle T4."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SUITE_REL = "data/evaluation/report-002-20261202"
GENERATION_REL = "reports/report-002-20261204/generation"
MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"
SUITE_SHA256 = "e8055c740f7946afbc3e022c0248d928ba976cf9e9cda875c437e76ad761a6a9"
PINS = {"transformers": "5.20.2", "peft": "0.21.2", "accelerate": "1.15.0"}
MARKER = "report002-bundle-marker.json"
ADAPTER_NAMES = ("adapter_config.json", "adapter_model.safetensors", "training_manifest.json")
SUITE_NAMES = ("manifest.json", "questions.jsonl", "references.jsonl", "excluded-question-hashes.txt",
               "UPSTREAM_LICENSE.txt", "proof-reference-review.json")
DATA_FILES = tuple([MARKER] + [f"{SUITE_REL}/{name}" for name in SUITE_NAMES] +
                   [f"outputs/{adapter}/{name}" for adapter in ("math-soup", "math-soup-run-002")
                    for name in ADAPTER_NAMES])


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def save_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def safe_member(name: str) -> bool:
    path = PurePosixPath(name)
    return (bool(name) and not path.is_absolute() and ".." not in path.parts
            and "\\" not in name and ":" not in name
            and all(part not in ("", ".") and not part.endswith((" ", ".")) for part in path.parts))


def restore_data(input_root: Path, destination: Path, expected: dict[str, str], zip_hash: str) -> None:
    """Restore exactly the pinned allowlist, validating everything before writing."""
    if set(expected) != set(DATA_FILES) or not all(safe_member(name) for name in expected):
        raise ValueError("Unexpected evaluation data allowlist")
    if any((destination / name).exists() for name in expected):
        raise FileExistsError("Existing evaluation inputs found; refusing to overwrite this session")
    archives = [p for p in input_root.rglob("mtai-report002-data.zip") if sha256(p) == zip_hash]
    if len(archives) > 1:
        raise ValueError("Attach only one matching Report 002 dataset")
    if archives:
        with zipfile.ZipFile(archives[0]) as archive:
            entries = archive.infolist()
            if sorted(i.filename for i in entries) != sorted(expected):
                raise ValueError("Unexpected or duplicate data archive member")
            if any(stat.S_ISLNK(i.external_attr >> 16) for i in entries):
                raise ValueError("Data archive contains a symlink")
            if sum(i.file_size for i in entries) > 100 * 1024**2:
                raise ValueError("Evaluation input archive exceeds the expected size")
            contents = {name: archive.read(name) for name in expected}
    else:
        matches = []
        for marker in input_root.rglob(MARKER):
            if sha256(marker) == expected[MARKER] and all(
                (marker.parent / name).is_file() and sha256(marker.parent / name) == digest
                for name, digest in expected.items()
            ):
                matches.append(marker.parent)
        if len(matches) != 1:
            raise ValueError("Attach exactly one matching private Report 002 ZIP or expanded dataset")
        contents = {name: (matches[0] / name).read_bytes() for name in expected}
    for name, content in contents.items():
        if hashlib.sha256(content).hexdigest() != expected[name]:
            raise ValueError("Evaluation input checksum mismatch: " + name)
        if not (destination / name).resolve().is_relative_to(destination.resolve()):
            raise ValueError("Evaluation input escapes destination")
    for name, content in contents.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as handle:
            handle.write(content)


def configure_environment() -> None:
    os.environ.update(CUDA_VISIBLE_DEVICES="0", PYTHONUNBUFFERED="1", HF_HUB_DISABLE_TELEMETRY="1",
                      TOKENIZERS_PARALLELISM="false", WANDB_DISABLED="true")
    for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        os.environ.pop(key, None)
    for variable, suffix in {"HF_HOME": "huggingface", "HF_HUB_CACHE": "huggingface/hub",
                             "PIP_CACHE_DIR": "pip", "TORCH_HOME": "torch", "TMPDIR": "tmp",
                             "TEMP": "tmp", "TMP": "tmp"}.items():
        directory = ROOT / ".cache" / suffix
        directory.mkdir(parents=True, exist_ok=True)
        os.environ[variable] = str(directory)


def run_stage(command: list[str], log_path: Path) -> None:
    with log_path.open("x", encoding="utf-8") as log:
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


def verify_generation(directory: Path, request: dict) -> dict:
    sys.path.insert(0, str(ROOT))
    from mtai.evaluation import read_jsonl, validate_records
    manifest = json.loads((directory / "run-manifest.json").read_text())
    if (manifest["model"] != MODEL or manifest["revision"] != REVISION
            or manifest["suite_manifest_sha256"] != SUITE_SHA256
            or manifest["variants"] != ["base", "run001", "run002"]
            or manifest["max_new_tokens"] != 1536 or manifest["do_sample"] is not False
            or manifest["device"] != "cuda" or manifest["dtype"] != "torch.float16"
            or "T4" not in manifest["hardware"] or len(manifest["case_ids"]) != 160):
        raise ValueError("Generation settings differ from the frozen comparison")
    for name, digest in manifest["source_sha256"].items():
        if digest != request["source_files"][name]:
            raise ValueError("Generation source differs from the launched bundle")
    for variant, folder in (("run001", "math-soup"), ("run002", "math-soup-run-002")):
        for name, digest in manifest["adapters"][variant]["files"].items():
            if digest != request["data_files"][f"outputs/{folder}/{name}"]:
                raise ValueError("Generation adapter differs from the launched bundle")
    records = read_jsonl(directory / "generations.jsonl")
    indexed = validate_records(records, manifest)
    complete = json.loads((directory / "generation-complete.json").read_text())
    if (len(indexed) != 480 or complete["expected"] != 480 or complete["recorded"] != 480
            or complete["status"] != "all_attempts_recorded"
            or complete["generations_sha256"] != sha256(directory / "generations.jsonl")
            or complete["last_record_sha256"] != records[-1]["record_sha256"]
            or complete["generated"] != sum(r["status"] == "generated" for r in records)
            or complete["errors"] != sum(r["status"] == "error" for r in records)):
        raise ValueError("Generation evidence does not establish all 480 attempts")
    return complete


def make_archive(completed: bool, request: dict) -> Path:
    archive_path = ROOT.parent / ("mtai-report002-result.zip" if completed else "mtai-report002-partial.zip")
    files = {ROOT / "report002-run-input.json", ROOT / "report002-runtime-constraints.txt",
             ROOT / "outputs/report002-status.json"}
    files.update(ROOT / name for name in request["source_files"])
    for relative in ("logs/report002", GENERATION_REL, SUITE_REL):
        directory = ROOT / relative
        if directory.is_dir():
            files.update(p for p in directory.rglob("*") if p.is_file())
    with zipfile.ZipFile(archive_path, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(files):
            if path.is_file():
                archive.write(path, path.relative_to(ROOT).as_posix())
    return archive_path


def main() -> None:
    if not Path("/kaggle/working").is_dir():
        raise RuntimeError("This entry point runs only on Kaggle with its free T4 accelerator")
    if not (3, 11) <= sys.version_info[:2] < (3, 14):
        raise RuntimeError("Use Python 3.11-3.13 for this pinned inference setup")
    result = ROOT / "outputs/report002-status.json"
    generation = ROOT / GENERATION_REL
    if result.exists() or generation.exists():
        raise FileExistsError("Existing evaluation found; download it rather than launching a duplicate run")
    request = json.loads((ROOT / "report002-run-input.json").read_text())
    if request["suite_manifest_sha256"] != SUITE_SHA256 or request["expected_generations"] != 480:
        raise ValueError("Unexpected evaluation request")
    for name, expected in request["source_files"].items():
        if not safe_member(name) or sha256(ROOT / name) != expected:
            raise ValueError("Source checksum failed: " + name)
    configure_environment()
    os.chdir(ROOT)
    logs = ROOT / "logs/report002"
    logs.mkdir(parents=True, exist_ok=True)
    status = {"status": "preparing", "report": "002", "started_unix": time.time(),
              "planned_generations": 480, "mathematical_grading": "pending"}
    save_json(result, status)
    completed = False
    try:
        if shutil.disk_usage(ROOT).free < 8 * 1024**3:
            raise RuntimeError("At least 8 GiB of free workspace disk space is required")
        restore_data(Path("/kaggle/input"), ROOT, request["data_files"], request["data_zip_sha256"])
        sys.path.insert(0, str(ROOT))
        from mtai.evaluation import adapter_identity, load_suite
        suite, questions, _ = load_suite(ROOT / SUITE_REL)
        if len(questions) != 160 or sha256(ROOT / SUITE_REL / "manifest.json") != SUITE_SHA256:
            raise ValueError("Frozen suite differs from the launch request")
        for folder in ("math-soup", "math-soup-run-002"):
            adapter_identity(ROOT / "outputs" / folder, MODEL, REVISION)
        probe = subprocess.run([sys.executable, "-c", "import torch,json; assert torch.cuda.is_available(); "
            "name=torch.cuda.get_device_name(0); assert 'T4' in name, 'Select the free T4 accelerator'; "
            "x=torch.ones((32,32),device='cuda'); assert (x@x).sum().item()>0; "
            "print(json.dumps({'torch':torch.__version__,'gpu':name,'cuda':torch.version.cuda}))"],
            check=True, capture_output=True, text=True)
        runtime = json.loads(probe.stdout.strip().splitlines()[-1])
        if tuple(int(v) for v in runtime["torch"].split("+")[0].split(".")[:2]) < (2, 6):
            raise RuntimeError("CUDA PyTorch 2.6 or later is required")
        status["runtime"] = runtime
        save_json(result, status)
        constraints = ["torch==" + runtime["torch"]] + [f"{name}=={version}" for name, version in PINS.items()]
        (ROOT / "report002-runtime-constraints.txt").write_text("\n".join(constraints) + "\n", encoding="utf-8")
        run_stage([sys.executable, "-m", "pip", "install", "-c", "report002-runtime-constraints.txt",
                   "-r", "requirements-inference.txt"], logs / "01-install.log")
        run_stage([sys.executable, "-m", "pip", "uninstall", "-y", "torchao"], logs / "02-remove-torchao.log")
        check = "import json,torch; from importlib.metadata import version; expected=" + repr(PINS) + "; " \
                "actual={k:version(k) for k in expected}; assert actual==expected; " \
                "assert torch.__version__==" + repr(runtime["torch"]) + "; print(json.dumps(actual))"
        versions = subprocess.run([sys.executable, "-c", check], capture_output=True, text=True, check=True)
        status["inference_dependencies"] = json.loads(versions.stdout)
        save_json(logs / "dependency-versions.json", status["inference_dependencies"])
        status["status"] = "generating"
        save_json(result, status)
        run_stage([sys.executable, "scripts/evaluate_report002.py", "--suite", SUITE_REL,
                   "--output", GENERATION_REL, "--device", "cuda", "--threads", "4",
                   "--max-new-tokens", "1536", "--allow-download"], logs / "03-generate.log")
        evidence = verify_generation(generation, request)
        status.update(status="generation_completed", completed_unix=time.time(), generation=evidence)
        save_json(result, status)
        completed = True
    except BaseException as error:
        status.update(status="failed", error_type=type(error).__name__, message=str(error), stopped_unix=time.time())
        save_json(result, status)
        raise
    finally:
        archive = make_archive(completed, request)
        print("Download retained evaluation:", archive, "bytes:", archive.stat().st_size,
              "SHA256:", sha256(archive), flush=True)


if __name__ == "__main__":
    main()
