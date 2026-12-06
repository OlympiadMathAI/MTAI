"""Evaluate a frozen Pilot 004 selection against the base on the locked test."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"
SUITE_SHA256 = "8672748e805dd845a3c6932333fbc4c21db659bda5af7fbac479efeb2f2add2d"
DEVELOPMENT_SELECTION_SHA256 = "d3d61e6ed256b1ed65fef20a697ea76957caf0a4d2048475b5c9df0e2c74b545"
SUITE_REL = "inputs/pilot004-test"
ADAPTER_REL = SUITE_REL + "/candidate"
RECEIPT = SUITE_REL + "/selection-receipt.json"
MARKER = "pilot004-test-bundle-marker.json"
SOURCE_FILES = ("scripts/run_kaggle_pilot004_test.py", "mtai/__init__.py", "mtai/evaluation.py",
                "solver_prompt.py", "requirements-inference.txt")
ADAPTER_NAMES = ("adapter_config.json", "adapter_model.safetensors", "pilot-checkpoint.json")
DATA_FILES = (MARKER, RECEIPT, *(SUITE_REL + "/" + n for n in ("manifest.json", "questions.jsonl", "references.jsonl")),
              *(ADAPTER_REL + "/" + n for n in ADAPTER_NAMES))
PINS = {"transformers": "5.20.2", "peft": "0.21.2", "accelerate": "1.15.0"}
REQUEST = ROOT / "pilot004-test-input.json"
REPORTS = ROOT / "reports/pilot004-test"
LOGS = ROOT / "logs/pilot004-test"
STATUS = ROOT / "outputs/pilot004-test-status.json"


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def read_jsonl(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or any(not line.strip() for line in lines):
        raise ValueError("Empty JSONL input or row")
    return [json.loads(line) for line in lines]


def safe_member(name: str) -> bool:
    p = PurePosixPath(name)
    return bool(name) and not p.is_absolute() and ".." not in p.parts and "\\" not in name and ":" not in name and all(
        s not in ("", ".") and not s.endswith((" ", ".")) for s in p.parts)


def validate_selection(selection: dict) -> dict:
    if selection.get("status") != "frozen" or selection.get("experiment") != "pilot-004":
        raise ValueError("A frozen development selection must exist before test access")
    variant = selection.get("selected_variant")
    if variant == "base":
        raise ValueError("The base was selected; do not run a redundant base-versus-base test")
    match = re.fullmatch(r"(lr1e-4)-step(14|27|40)", variant or "")
    identity = selection.get("checkpoint_identity", {})
    if not match or identity.get("model") != MODEL or identity.get("revision") != REVISION or identity.get("step") != int(match[2]):
        raise ValueError("Selection must identify one of the three original pilot checkpoints")
    if set(identity) != {"model", "revision", "step", "adapter_sha256", "config_sha256"} or any(
            not re.fullmatch(r"[0-9a-f]{64}", identity.get(k, "")) for k in ("adapter_sha256", "config_sha256")):
        raise ValueError("Selection checkpoint identity is incomplete")
    return {"selected_variant": variant, "checkpoint_identity": identity}


def restore_data(input_root: Path, destination: Path, expected: dict, zip_hash: str) -> None:
    if set(expected) != set(DATA_FILES) or not all(safe_member(n) for n in expected):
        raise ValueError("Unexpected locked-test allowlist")
    if any((destination / n).exists() for n in expected):
        raise FileExistsError("Existing test inputs; preserve this session before any separate run")
    archives = [p for p in input_root.rglob("mtai-pilot004-test-data.zip") if sha256(p) == zip_hash]
    if len(archives) > 1:
        raise ValueError("Attach exactly one matching private test dataset")
    if archives:
        with zipfile.ZipFile(archives[0]) as z:
            entries = z.infolist()
            if sorted(i.filename for i in entries) != sorted(expected) or any(stat.S_ISLNK(i.external_attr >> 16) for i in entries):
                raise ValueError("Unexpected, duplicated or symlink ZIP member")
            if sum(i.file_size for i in entries) > 30 * 1024**2:
                raise ValueError("Test bundle exceeds expected size")
            contents = {name: z.read(name) for name in expected}
    else:
        matches = [p.parent for p in input_root.rglob(MARKER) if sha256(p) == expected[MARKER] and all(
            (p.parent / n).is_file() and not (p.parent / n).is_symlink() and sha256(p.parent / n) == h for n, h in expected.items())]
        if len(matches) != 1:
            raise ValueError("Attach one matching private ZIP or expanded test dataset")
        contents = {n: (matches[0] / n).read_bytes() for n in expected}
    for name, content in contents.items():
        if hashlib.sha256(content).hexdigest() != expected[name] or not (destination / name).resolve().is_relative_to(destination.resolve()):
            raise ValueError("Input hash or path mismatch: " + name)
    for name, content in contents.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as f:
            f.write(content)


def validate_inputs(root: Path, request: dict) -> tuple[list[dict], dict]:
    if request.get("experiment") != "pilot-004" or request.get("phase") != "locked_test" or request.get("variants") != ["base", "candidate"] or request.get("expected_generations") != 64:
        raise ValueError("Unexpected test request")
    if request.get("development_selection_sha256") != DEVELOPMENT_SELECTION_SHA256:
        raise ValueError("Only the frozen Pilot 004 development selection may be tested")
    if (request.get("model"), request.get("revision"), request.get("questions")) != (MODEL, REVISION, 32) or request.get("generation") != {
            "dtype": "float16", "seed": 42, "max_new_tokens": 1536, "do_sample": False, "num_beams": 1}:
        raise ValueError("Test model or generation settings differ from the frozen development comparison")
    if request.get("suite_manifest_sha256") != SUITE_SHA256 or sha256(root / SUITE_REL / "manifest.json") != SUITE_SHA256:
        raise ValueError("The originally locked test manifest has changed")
    if set(request["data_files"]) != set(DATA_FILES) or set(request["source_files"]) != set(SOURCE_FILES):
        raise ValueError("Unexpected source or input members")
    for name, digest in {**request["data_files"], **request["source_files"]}.items():
        if not safe_member(name) or sha256(root / name) != digest:
            raise ValueError("Changed test input or source: " + name)
    receipt = json.loads((root / RECEIPT).read_text(encoding="utf-8"))
    if set(receipt) != {"experiment", "status", "selected_variant", "checkpoint_identity", "development_selection_sha256"}:
        raise ValueError("Selection receipt must not contain development grades")
    selected = validate_selection(receipt)
    if receipt["development_selection_sha256"] != request["development_selection_sha256"] or not re.fullmatch(r"[0-9a-f]{64}", receipt["development_selection_sha256"]):
        raise ValueError("Frozen selection hash differs")
    if selected != request["selection"]:
        raise ValueError("Candidate differs from the frozen selection")
    identity = json.loads((root / ADAPTER_REL / "pilot-checkpoint.json").read_text(encoding="utf-8"))
    if identity != selected["checkpoint_identity"] or identity["adapter_sha256"] != sha256(root / ADAPTER_REL / "adapter_model.safetensors") or identity["config_sha256"] != sha256(root / ADAPTER_REL / "adapter_config.json"):
        raise ValueError("Selected checkpoint bytes changed")
    cfg = json.loads((root / ADAPTER_REL / "adapter_config.json").read_text(encoding="utf-8"))
    if (cfg.get("base_model_name_or_path"), cfg.get("revision"), cfg.get("peft_type"), cfg.get("r"), cfg.get("lora_alpha")) != (MODEL, REVISION, "LORA", 16, 32):
        raise ValueError("Wrong adapter base or LoRA configuration")
    suite = json.loads((root / SUITE_REL / "manifest.json").read_text(encoding="utf-8"))
    if suite["status"] != "locked_before_pilot_generation" or suite["counts"] != {"questions": 32}:
        raise ValueError("Unexpected locked suite")
    for name, info in suite["files"].items():
        if name not in ("questions.jsonl", "references.jsonl") or sha256(root / SUITE_REL / name) != info["sha256"] or (root / SUITE_REL / name).stat().st_size != info["bytes"]:
            raise ValueError("Locked suite bytes changed")
    questions = read_jsonl(root / SUITE_REL / "questions.jsonl")
    refs = read_jsonl(root / SUITE_REL / "references.jsonl")
    allowed = {"id", "problem", "type", "topic", "difficulty", "problem_sha256", "source_id"}
    if len(questions) != 32 or len(refs) != 32 or len({q["id"] for q in questions}) != 32 or {r["id"] for r in refs} != {q["id"] for q in questions}:
        raise ValueError("Test must contain 32 distinct aligned questions and references")
    if any(set(q) - allowed or q.get("type") != "exact_answer" or not q.get("problem", "").strip() for q in questions):
        raise ValueError("Question-only schema violation")
    return questions, {r["id"]: r for r in refs}


def configure_environment() -> None:
    os.environ.update(CUDA_VISIBLE_DEVICES="0", PYTHONUNBUFFERED="1", HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false", WANDB_DISABLED="true")
    for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        os.environ.pop(key, None)
    for key, suffix in {"HF_HOME": "huggingface", "HF_HUB_CACHE": "huggingface/hub", "PIP_CACHE_DIR": "pip", "TORCH_HOME": "torch", "TMPDIR": "tmp", "TEMP": "tmp", "TMP": "tmp"}.items():
        p = ROOT / ".cache" / suffix
        p.mkdir(parents=True, exist_ok=True)
        os.environ[key] = str(p)


def run_stage(command: list[str], name: str) -> None:
    with (LOGS / (name + ".log")).open("x", encoding="utf-8") as log:
        log.write("COMMAND: " + repr(command) + "\n")
        with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1) as process:
            try:
                for line in process.stdout:
                    print(line, end="", flush=True)
                    log.write(line); log.flush()
                code = process.wait()
            except BaseException:
                process.terminate()
                raise
        if code:
            raise subprocess.CalledProcessError(code, command)


def evaluate_worker(variant: str, base_path: Path) -> None:
    """Same FP16 generation procedure as the frozen Pilot004 development worker."""
    configure_environment()
    sys.path.insert(0, str(ROOT))
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig, set_seed
    from mtai.evaluation import automatic_answer, object_hash, model_messages
    if base_path.resolve().name != REVISION or not base_path.resolve().is_relative_to((ROOT / ".cache").resolve()):
        raise ValueError("Evaluation requires the pinned base snapshot directory")
    if variant not in ("base", "candidate") or not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0):
        raise ValueError("A valid comparison variant and the selected free T4 are required")
    request = json.loads(REQUEST.read_text(encoding="utf-8"))
    questions, references = validate_inputs(ROOT, request)
    set_seed(42); torch.set_num_threads(4)
    directory = REPORTS / variant
    directory.mkdir(parents=True, exist_ok=False)
    tokenizer = AutoTokenizer.from_pretrained(str(base_path), local_files_only=True, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(str(base_path), local_files_only=True, trust_remote_code=False, torch_dtype=torch.float16, device_map={"": 0})
    identity = None
    if variant == "candidate":
        from peft import PeftModel
        identity = request["selection"]["checkpoint_identity"]
        model = PeftModel.from_pretrained(model, str(ROOT / ADAPTER_REL), is_trainable=False)
    model.eval(); model.config.use_cache = True
    eos = tokenizer.eos_token_id
    pad = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else eos
    settings = dict(max_new_tokens=1536, do_sample=False, num_beams=1, eos_token_id=eos, pad_token_id=pad, use_cache=True)
    generation = GenerationConfig(**settings)
    manifest = {"phase": "locked_test", "variant": variant, "model": MODEL, "revision": REVISION, "dtype": "float16", "seed": 42, "settings": settings, "adapter": identity,
                "development_selection_sha256": request["development_selection_sha256"], "selection": request["selection"], "gpu": torch.cuda.get_device_name(0),
                "data_files": request["data_files"], "source_files": request["source_files"], "case_ids": [q["id"] for q in questions],
                "scope": "One locked-test comparison after frozen development selection. Automatic answers are diagnostic; reasoning requires independent review. No training or automatic promotion."}
    save_json(directory / "run-manifest.json", manifest)
    previous = object_hash(manifest); counts = Counter()
    with (directory / "generations.jsonl").open("x", encoding="utf-8") as handle:
        for index, question in enumerate(questions, 1):
            messages = model_messages(question)
            tokens = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_dict=False)
            if len(tokens) + 1536 > model.config.max_position_embeddings:
                raise ValueError("Test prompt exceeds context with the full output budget")
            started = time.monotonic()
            inputs = torch.tensor([tokens], device="cuda")
            with torch.inference_mode():
                result = model.generate(input_ids=inputs, attention_mask=torch.ones_like(inputs), generation_config=generation)
            generated = result[0, len(tokens):].tolist()
            response = tokenizer.decode(generated, skip_special_tokens=True)
            if not generated or not response.strip():
                raise ValueError("Empty locked-test generation")
            ending = "eos" if generated[-1] == eos else ("token_limit" if len(generated) >= 1536 else "other")
            record = {"case_id": question["id"], "variant": variant, "status": "generated", "response": response, "end_condition": ending, "generated_tokens": len(generated), "input_ids": tokens,
                      "generated_ids": generated, "input_token_sha256": object_hash(tokens), "prompt_sha256": object_hash(messages), "seconds": time.monotonic() - started, "previous_sha256": previous}
            record["automatic_answer"] = automatic_answer(record, references[question["id"]])
            counts[record["automatic_answer"]["status"]] += 1
            record["record_sha256"] = object_hash(record); previous = record["record_sha256"]
            handle.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n"); handle.flush()
            print(f"PILOT_TEST {variant} {index}/32 {record['automatic_answer']['status']} {record['seconds']:.1f}s", flush=True)
    save_json(directory / "summary.json", {"variant": variant, "denominator": 32, "counts": dict(counts), "final_record_sha256": previous, "generations_sha256": sha256(directory / "generations.jsonl"), "scope": manifest["scope"]})


def make_archive(completed: bool, request: dict) -> Path:
    target = ROOT.parent / ("mtai-pilot004-test-result.zip" if completed else "mtai-pilot004-test-partial.zip")
    files = {REQUEST, STATUS, ROOT / "pilot004-test-runtime-constraints.txt"}
    files.update(ROOT / n for n in (*SOURCE_FILES, *DATA_FILES))
    for directory in (LOGS, REPORTS):
        if directory.exists():
            files.update(p for p in directory.rglob("*") if p.is_file())
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(files):
            if path.exists():
                if path.is_symlink() or not path.resolve().is_relative_to(ROOT.resolve()):
                    raise ValueError("Unsafe result archive member")
                z.write(path, path.relative_to(ROOT).as_posix())
    return target


def main() -> None:
    if not Path("/kaggle/working").is_dir() or not (3, 11) <= sys.version_info[:2] < (3, 14):
        raise RuntimeError("Use Kaggle's free T4 with Python 3.11-3.13")
    if STATUS.exists() or REPORTS.exists() or LOGS.exists():
        raise FileExistsError("A test run already exists; download it instead of starting a duplicate")
    request = json.loads(REQUEST.read_text(encoding="utf-8"))
    if set(request["source_files"]) != set(SOURCE_FILES):
        raise ValueError("Unexpected source allowlist")
    for name, digest in request["source_files"].items():
        if sha256(ROOT / name) != digest:
            raise ValueError("Source checksum mismatch")
    configure_environment(); LOGS.mkdir(parents=True, exist_ok=False)
    status = {"phase": "locked_test", "status": "preparing", "started_unix": time.time(), "automatic_promotion": False, "training": False, "expected_generations": 64, "development_selection_sha256": request["development_selection_sha256"]}
    save_json(STATUS, status); completed = False
    try:
        if shutil.disk_usage(ROOT).free < 8 * 1024**3:
            raise RuntimeError("At least 8 GiB free workspace is required")
        restore_data(Path("/kaggle/input"), ROOT, request["data_files"], request["data_zip_sha256"])
        validate_inputs(ROOT, request)
        probe = subprocess.run([sys.executable, "-c", "import torch,json; assert torch.cuda.is_available(); name=torch.cuda.get_device_name(0); assert 'T4' in name; x=torch.ones((32,32),device='cuda'); assert (x@x).sum().item()>0; print(json.dumps({'torch':torch.__version__,'gpu':name,'cuda':torch.version.cuda}))"], capture_output=True, text=True, check=True)
        runtime = json.loads(probe.stdout.strip().splitlines()[-1])
        if tuple(int(v) for v in runtime["torch"].split("+")[0].split(".")[:2]) < (2, 6):
            raise RuntimeError("CUDA PyTorch 2.6 or later is required")
        status["runtime"] = runtime; save_json(STATUS, status)
        constraints = ["torch==" + runtime["torch"]] + [f"{name}=={version}" for name, version in PINS.items()]
        (ROOT / "pilot004-test-runtime-constraints.txt").write_text("\n".join(constraints) + "\n", encoding="utf-8")
        run_stage([sys.executable, "-m", "pip", "install", "-c", "pilot004-test-runtime-constraints.txt", "-r", "requirements-inference.txt"], "01-install")
        run_stage([sys.executable, "-m", "pip", "uninstall", "-y", "torchao"], "02-remove-torchao")
        check = "import json,torch; from importlib.metadata import version; expected=" + repr(PINS) + "; actual={k:version(k) for k in expected}; assert actual==expected; assert torch.__version__==" + repr(runtime["torch"]) + "; print(json.dumps(actual))"
        versions = subprocess.run([sys.executable, "-c", check], capture_output=True, text=True, check=True)
        status["inference_dependencies"] = json.loads(versions.stdout); save_json(STATUS, status)
        from huggingface_hub import snapshot_download
        base_path = snapshot_download(MODEL, revision=REVISION, allow_patterns=["*.json", "*.safetensors", "*.txt", "*.tiktoken"])
        summaries = []; tokens = None
        for variant in ("base", "candidate"):
            status.update(status="generating", current_variant=variant); save_json(STATUS, status)
            run_stage([sys.executable, "scripts/run_kaggle_pilot004_test.py", "--evaluate", variant, "--base-path", str(base_path)], variant + "-generate")
            records = read_jsonl(REPORTS / variant / "generations.jsonl")
            current = {r["case_id"]: r["input_token_sha256"] for r in records}
            if len(records) != 32 or len(current) != 32 or (tokens is not None and tokens != current):
                raise ValueError("Locked-test coverage or prompt tokens differ")
            tokens = current
            summaries.append(json.loads((REPORTS / variant / "summary.json").read_text(encoding="utf-8")))
        save_json(REPORTS / "summary.json", {"status": "completed_pending_reasoning_review", "variants": summaries, "total_generations": 64, "development_selection_sha256": request["development_selection_sha256"], "selection": request["selection"], "automatic_promotion": False})
        status.update(status="completed_pending_reasoning_review", completed_unix=time.time()); save_json(STATUS, status)
        completed = True
    except BaseException as error:
        status.update(status="failed", error_type=type(error).__name__, message=str(error), stopped_unix=time.time()); save_json(STATUS, status)
        raise
    finally:
        archive = make_archive(completed, request)
        print(f"PILOT_TEST_ARCHIVE {archive} bytes={archive.stat().st_size} sha256={sha256(archive)}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluate", choices=("base", "candidate"))
    parser.add_argument("--base-path", type=Path)
    args = parser.parse_args()
    if args.evaluate:
        if args.base_path is None:
            parser.error("Evaluation requires the pinned local base snapshot")
        evaluate_worker(args.evaluate, args.base_path)
    else:
        main()
