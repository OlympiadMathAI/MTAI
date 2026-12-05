"""Run the reviewed targeted-data Soup pilot on one free Kaggle T4.

The single arm starts a fresh adapter from the original base. Only development questions are evaluated; the
locked test is deliberately absent. Final-answer matches are diagnostics, never
automatic proof grades or permission to replace the default model.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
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
DATA_NAMES = ("train.jsonl", "validation.jsonl", "dev-questions.jsonl", "dev-references.jsonl",
              "manifest.json", "exclusions.sha256.txt", "training-review.jsonl")
SOURCE_FILES = ("scripts/run_kaggle_pilot004.py", "scripts/capture_pilot004_training.py",
                "scripts/run_kaggle_run002.py", "prepare_soup.py", "prepare_data.py", "train.py",
                "solver_prompt.py", "mtai/__init__.py", "mtai/evaluation.py", "requirements-soup.txt")
PINS = {"transformers": "5.20.2", "trl": "0.29.1", "peft": "0.21.2",
        "bitsandbytes": "0.50.2", "accelerate": "1.15.0"}
ARMS = {"lr1e-4": 1e-4}
EXPECTED_COUNTS = {"external_train": 350, "external_validation": 32, "optimizer_train": 315,
                   "internal_validation": 35, "dev_questions": 32,
                   "expected_optimizer_steps": 40, "checkpoint_steps": [14, 27, 40]}
VARIANTS = ["base", "lr1e-4-step14", "lr1e-4-step27", "lr1e-4-step40"]
DATA = ROOT / "data/pilot-004-20261205"
OUTPUT = ROOT / "outputs/pilot-004"
LOGS = ROOT / "logs/pilot-004"
REPORTS = ROOT / "reports/pilot-004"
REQUEST = ROOT / "pilot004-run-input.json"
STATUS = OUTPUT / "status.json"


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def save_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def read_jsonl(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or any(not line.strip() for line in lines):
        raise ValueError("Empty JSONL input or row: " + str(path))
    return [json.loads(line) for line in lines]


def validate_request(request: dict) -> None:
    """Reject protocol drift before restoring inputs or starting dependencies."""
    fixed = {"experiment": "pilot-004", "model": MODEL, "revision": REVISION,
             "planned_counts": EXPECTED_COUNTS, "learning_rates": [1e-4],
             "epochs": 1, "seed": 42, "max_new_tokens": 1536,
             "base_initialization": "fresh_original_base", "variants": VARIANTS}
    for name, value in fixed.items():
        if request.get(name) != value:
            raise ValueError("Pilot 004 request changed the frozen protocol: " + name)
    for name, allowed in (("source_files", SOURCE_FILES), ("data_files", DATA_NAMES)):
        values = request.get(name, {})
        if set(values) != set(allowed):
            raise ValueError("Unexpected runtime " + name + " allowlist; no locked test or old adapters")
        if any(not isinstance(h, str) or not re.fullmatch(r"[0-9a-f]{64}", h) for h in values.values()):
            raise ValueError("Malformed artifact checksum")
    for name in ("data_zip_sha256", "source_zip_sha256"):
        if not re.fullmatch(r"[0-9a-f]{64}", request.get(name, "")):
            raise ValueError("Malformed archive checksum")


def restore_data(input_root: Path, destination: Path, expected: dict, zip_hash: str) -> None:
    if set(expected) != set(DATA_NAMES):
        raise ValueError("Pilot input allowlist differs; locked test must not be uploaded")
    if destination.exists() and any(destination.iterdir()):
        raise FileExistsError("Existing pilot inputs; refusing duplicate launch")
    archives = [p for p in input_root.rglob("mtai-pilot004-data.zip") if sha256(p) == zip_hash]
    if len(archives) > 1:
        raise ValueError("Multiple matching private pilot datasets")
    if archives:
        with zipfile.ZipFile(archives[0]) as archive:
            info = archive.infolist()
            if sorted(i.filename for i in info) != sorted(expected):
                raise ValueError("Unexpected, missing or duplicated pilot ZIP members")
            if any(stat.S_ISLNK(i.external_attr >> 16) for i in info) or sum(i.file_size for i in info) > 20 * 1024**2:
                raise ValueError("Unsafe pilot ZIP metadata")
            payloads = {name: archive.read(name) for name in expected}
    else:
        matches = [p.parent for p in input_root.rglob("manifest.json") if sha256(p) == expected["manifest.json"]
                   and all((p.parent / name).is_file() and sha256(p.parent / name) == digest for name, digest in expected.items())]
        if len(matches) != 1:
            raise ValueError("Attach exactly one matching private pilot dataset")
        payloads = {name: (matches[0] / name).read_bytes() for name in expected}
    for name, payload in payloads.items():
        if hashlib.sha256(payload).hexdigest() != expected[name]:
            raise ValueError("Pilot data checksum differs: " + name)
    destination.mkdir(parents=True, exist_ok=True)
    for name, payload in payloads.items():
        with (destination / name).open("xb") as handle:
            handle.write(payload)


def validate_data(directory: Path) -> dict:
    sys.path.insert(0, str(ROOT))
    from prepare_data import problem_id
    from train import read_training_splits
    from scripts.capture_pilot004_training import checkpoint_steps
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "reviewed_and_frozen":
        raise ValueError("Every pilot training solution must be reviewed before freezing")
    if (manifest.get("experiment"), manifest.get("model"), manifest.get("model_revision")) != ("pilot-004", MODEL, REVISION):
        raise ValueError("Pilot 004 requires its own frozen data and the original pinned base")
    tokenizer = manifest["tokenizer"]
    if (tokenizer["model"], tokenizer["revision"], tokenizer["max_length"]) != (MODEL, REVISION, 2048):
        raise ValueError("Incorrect pilot tokenizer/model")
    training, validation = read_training_splits(directory)
    if len(training) != 350 or len(validation) != 32:
        raise ValueError("Pilot 004 requires exactly 350 training-side rows and 32 development rows")
    optimizer = len(training) * 9 // 10
    schedule = checkpoint_steps(optimizer)
    reviews = read_jsonl(directory / "training-review.jsonl")
    accepted = {r["id"]: r for r in reviews if r.get("status") == "accepted"}
    if len(accepted) != len(training) or len(reviews) != len(training):
        raise ValueError("Training review does not cover every row once")
    train_ids = []
    exclusions = set((directory / "exclusions.sha256.txt").read_text(encoding="ascii").splitlines())
    for row in training:
        identity = problem_id(row["problem"])
        if row["id"] != identity or identity in train_ids or identity in exclusions:
            raise ValueError("Duplicate, excluded or incorrectly identified training question")
        review = accepted.get(identity, {})
        if review.get("read_full_response") is not True or review.get("category_confirmed") is not True:
            raise ValueError("Training needs a complete solution review and confirmed target category")
        if review.get("category") != row.get("category"):
            raise ValueError("Training category differs from its accepted review")
        if (review.get("problem_sha256") != hashlib.sha256(row["problem"].encode()).hexdigest() or not review.get("rationale")
                or review.get("solution_sha256") != hashlib.sha256(row["solution"].encode()).hexdigest()):
            raise ValueError("Accepted review not bound to exact problem/solution")
        if not isinstance(row.get("token_count"), int) or not 1 <= row["token_count"] <= 2048:
            raise ValueError("Invalid complete-chat token count")
        train_ids.append(identity)
    for key, rows, expected in (
        ("training_by_category", training, {"cases": 100, "bounds": 100, "counting": 100, "general": 50}),
        ("optimizer_by_category", training[:optimizer], {"cases": 90, "bounds": 90, "counting": 90, "general": 45}),
        ("internal_validation_by_category", training[optimizer:], {"cases": 10, "bounds": 10, "counting": 10, "general": 5}),
    ):
        actual = dict(Counter(r.get("category") for r in rows))
        if actual != expected or manifest.get(key) != actual:
            raise ValueError("Frozen targeted category counts differ: " + key)
    questions = read_jsonl(directory / "dev-questions.jsonl")
    references = read_jsonl(directory / "dev-references.jsonl")
    allowed = {"id", "problem", "type", "topic", "difficulty", "problem_sha256", "source_id"}
    qids, hashes = set(), set(train_ids)
    for q in questions:
        digest = problem_id(q["problem"])
        if set(q) - allowed or q.get("type") != "exact_answer" or not q.get("id"):
            raise ValueError("Development prompt contains reference fields or unsupported type")
        if q["id"] in qids or digest in hashes or digest != q["problem_sha256"]:
            raise ValueError("Development duplicate or training overlap")
        qids.add(q["id"])
        hashes.add(digest)
    refs = {r["id"]: r for r in references}
    if len(questions) != 32 or len(references) != 32 or set(refs) != qids:
        raise ValueError("Pilot requires exactly 32 aligned development questions")
    if any(not isinstance(r.get("answer"), str) or not r["answer"].strip() or not r.get("solution") for r in references):
        raise ValueError("Development references must have explicit answers and solutions")
    if any(r.get("reference_status") != "assistant_reviewed_not_formally_verified" or not r.get("review_rationale") for r in references):
        raise ValueError("Development references require retained individual review")
    if {problem_id(r["problem"]) for r in validation} != {problem_id(q["problem"]) for q in questions}:
        raise ValueError("External validation must match the development set")
    dev_by_hash = {problem_id(q["problem"]): q for q in questions}
    for row in validation:
        q = dev_by_hash[problem_id(row["problem"])]
        if row["problem"] != q["problem"] or row["solution"] != refs[q["id"]]["solution"]:
            raise ValueError("External validation bytes must match reviewed development references")
    if manifest.get("optimizer_ids") != train_ids[:optimizer] or manifest.get("internal_validation_ids") != train_ids[optimizer:]:
        raise ValueError("Prespecified Soup split IDs differ")
    expected_manifest_counts = {"external_train": 350, "optimizer_train": 315, "internal_validation": 35,
                                "development": 32, "external_validation": 32, "locked_test": 32}
    if manifest.get("counts") != expected_manifest_counts:
        raise ValueError("Frozen manifest counts differ from the Pilot 004 protocol")
    result = {"external_train": len(training), "external_validation": len(validation), "optimizer_train": optimizer,
              "internal_validation": len(training) - optimizer, "dev_questions": len(questions),
              "expected_optimizer_steps": schedule[-1], "checkpoint_steps": schedule}
    if result != EXPECTED_COUNTS:
        raise ValueError("Actual Pilot 004 data or checkpoint counts differ")
    return result


def configure_environment() -> None:
    os.environ.update(CUDA_VISIBLE_DEVICES="0", PYTHONUNBUFFERED="1", WANDB_DISABLED="true",
                      HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false",
                      SOUP_DB_PATH=str(LOGS / "soup-experiments.db"))
    for variable, suffix in {"HF_HOME": "huggingface", "HF_HUB_CACHE": "huggingface/hub",
            "HF_DATASETS_CACHE": "huggingface/datasets", "PIP_CACHE_DIR": "pip", "TORCH_HOME": "torch",
            "TMPDIR": "tmp", "TEMP": "tmp", "TMP": "tmp"}.items():
        path = ROOT / ".cache" / suffix
        path.mkdir(parents=True, exist_ok=True)
        os.environ[variable] = str(path)


def run_stage(command: list[str], name: str, extra_env: dict | None = None) -> None:
    LOGS.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.update(extra_env or {})
    with (LOGS / (name + ".log")).open("x", encoding="utf-8") as log:
        log.write("COMMAND: " + repr(command) + "\n")
        with subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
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


def portable_checkpoint(directory: Path, preparation: dict, step: int) -> dict:
    from safetensors.torch import load_file
    import torch
    cfg_path = directory / "adapter_config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    if Path(cfg.get("base_model_name_or_path", "")).resolve() != Path(preparation["base"]["local_snapshot"]).resolve():
        raise ValueError("Checkpoint base snapshot differs")
    if cfg.get("peft_type") != "LORA" or cfg.get("r") != 16 or cfg.get("lora_alpha") != 32:
        raise ValueError("Checkpoint LoRA configuration differs")
    weights = load_file(str(directory / "adapter_model.safetensors"), device="cpu")
    if len(weights) != 224 or sum(t.numel() for t in weights.values()) != 4358144:
        raise ValueError("Checkpoint parameter dimensions differ")
    if not all(torch.isfinite(t).all().item() for t in weights.values()):
        raise ValueError("Nonfinite checkpoint tensor")
    if not any(torch.count_nonzero(t).item() for k, t in weights.items() if "lora_B" in k):
        raise ValueError("Checkpoint contains no trained LoRA update")
    cfg.update(base_model_name_or_path=MODEL, revision=REVISION)
    save_json(cfg_path, cfg)
    identity = {"model": MODEL, "revision": REVISION, "step": step,
                "adapter_sha256": sha256(directory / "adapter_model.safetensors"),
                "config_sha256": sha256(cfg_path)}
    save_json(directory / "pilot-checkpoint.json", identity)
    return identity


def evaluate_worker(variant: str, base_path: Path, adapter: Path | None) -> None:
    """One fresh FP16 process per variant, with no reference text in prompts."""
    if variant not in VARIANTS or (variant == "base") != (adapter is None):
        raise ValueError("Only the base and three prespecified checkpoints may be evaluated")
    if base_path.resolve().name != REVISION or not base_path.resolve().is_relative_to((ROOT / ".cache").resolve()):
        raise ValueError("Evaluation requires the pinned downloaded base snapshot")
    configure_environment()
    sys.path.insert(0, str(ROOT))
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig, set_seed
    from mtai.evaluation import automatic_answer, object_hash, model_messages
    if not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0):
        raise ValueError("Development evaluation requires the selected free T4")
    set_seed(42)
    torch.set_num_threads(4)
    questions = read_jsonl(DATA / "dev-questions.jsonl")
    references = {r["id"]: r for r in read_jsonl(DATA / "dev-references.jsonl")}
    directory = REPORTS / variant
    directory.mkdir(parents=True, exist_ok=False)
    tokenizer = AutoTokenizer.from_pretrained(str(base_path), local_files_only=True, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(str(base_path), local_files_only=True, trust_remote_code=False,
                                              torch_dtype=torch.float16, device_map={"": 0})
    adapter_identity = None
    if adapter:
        from peft import PeftModel
        adapter_identity = json.loads((adapter / "pilot-checkpoint.json").read_text(encoding="utf-8"))
        if (adapter_identity["adapter_sha256"] != sha256(adapter / "adapter_model.safetensors")
                or adapter_identity["config_sha256"] != sha256(adapter / "adapter_config.json")):
            raise ValueError("Checkpoint changed before evaluation")
        model = PeftModel.from_pretrained(model, str(adapter), is_trainable=False)
    model.eval()
    model.config.use_cache = True
    eos = tokenizer.eos_token_id
    pad = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else eos
    settings = dict(max_new_tokens=1536, do_sample=False, num_beams=1, eos_token_id=eos, pad_token_id=pad,
                    use_cache=True)
    generation = GenerationConfig(**settings)
    manifest = {"variant": variant, "model": MODEL, "revision": REVISION, "dtype": "float16", "seed": 42,
                "settings": settings, "adapter": adapter_identity, "gpu": torch.cuda.get_device_name(0),
                "data_files": {n: sha256(DATA / n) for n in ("manifest.json", "dev-questions.jsonl", "dev-references.jsonl")},
                "source_files": {n: sha256(ROOT / n) for n in SOURCE_FILES},
                "case_ids": [q["id"] for q in questions],
                "scope": "Development final-answer diagnostic; all reasoning needs independent review. No locked test or default promotion."}
    save_json(directory / "run-manifest.json", manifest)
    previous = object_hash(manifest)
    counts = Counter()
    with (directory / "generations.jsonl").open("x", encoding="utf-8") as handle:
        for index, question in enumerate(questions, 1):
            messages = model_messages(question)
            tokens = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_dict=False)
            if len(tokens) + 1536 > model.config.max_position_embeddings:
                raise ValueError("Development prompt exceeds model context with full output budget")
            started = time.monotonic()
            inputs = torch.tensor([tokens], device="cuda")
            with torch.inference_mode():
                result = model.generate(input_ids=inputs, attention_mask=torch.ones_like(inputs), generation_config=generation)
            generated = result[0, len(tokens):].tolist()
            response = tokenizer.decode(generated, skip_special_tokens=True)
            if not generated or not response.strip():
                raise ValueError("Empty development generation")
            ending = "eos" if generated[-1] == eos else ("token_limit" if len(generated) >= 1536 else "other")
            record = {"case_id": question["id"], "variant": variant, "status": "generated", "response": response,
                      "end_condition": ending, "generated_tokens": len(generated), "input_ids": tokens,
                      "generated_ids": generated, "input_token_sha256": object_hash(tokens), "prompt_sha256": object_hash(messages),
                      "seconds": time.monotonic() - started, "previous_sha256": previous}
            record["automatic_answer"] = automatic_answer(record, references[question["id"]])
            counts[record["automatic_answer"]["status"]] += 1
            record["record_sha256"] = object_hash(record)
            previous = record["record_sha256"]
            handle.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
            handle.flush()
            print(f"PILOT_DEV {variant} {index}/{len(questions)} {record['automatic_answer']['status']} {record['seconds']:.1f}s", flush=True)
    save_json(directory / "summary.json", {"variant": variant, "denominator": len(questions), "counts": dict(counts),
                "final_record_sha256": previous, "generations_sha256": sha256(directory / "generations.jsonl"),
                "scope": manifest["scope"]})


def make_archive(completed: bool) -> Path:
    target = ROOT.parent / ("mtai-pilot004-result.zip" if completed else "mtai-pilot004-partial.zip")
    if target.exists():
        raise FileExistsError("Existing pilot archive")
    files = set()
    for directory in (OUTPUT, LOGS, REPORTS, ROOT / "data/soup-pilot-004", DATA):
        if directory.is_dir():
            files.update(p for p in directory.rglob("*") if p.is_file())
    files.update(ROOT / n for n in SOURCE_FILES)
    files.update(p for p in (REQUEST, ROOT / "pilot004-runtime-constraints.txt") if p.is_file())
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT.resolve()):
                raise ValueError("Output archive encountered unsafe path")
            if "__pycache__" not in path.parts:
                archive.write(path, path.relative_to(ROOT).as_posix())
    return target


def main() -> None:
    if not Path("/kaggle/working").is_dir() or not (3, 11) <= sys.version_info[:2] < (3, 14):
        raise RuntimeError("Pilot runs only on Kaggle with Python 3.11-3.13")
    if any(p.exists() and any(p.iterdir()) for p in (OUTPUT, LOGS, REPORTS)):
        raise FileExistsError("Existing pilot outputs; download before any separate run")
    configure_environment()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    request = json.loads(REQUEST.read_text(encoding="utf-8"))
    validate_request(request)
    if set(request["source_files"]) != set(SOURCE_FILES):
        raise ValueError("Unexpected runtime source allowlist")
    for name, expected in request["source_files"].items():
        if sha256(ROOT / name) != expected:
            raise ValueError("Source checksum differs: " + name)
    status = {"experiment": "pilot-004", "status": "preparing", "arms": ARMS, "started_unix": time.time(),
              "model": MODEL, "revision": REVISION, "locked_test_uploaded": False, "automatic_promotion": False}
    save_json(STATUS, status)
    completed = False
    try:
        if shutil.disk_usage(ROOT).free < 10 * 1024**3:
            raise RuntimeError("Pilot needs at least 10 GiB free workspace")
        restore_data(Path("/kaggle/input"), DATA, request["data_files"], request["data_zip_sha256"])
        counts = validate_data(DATA)
        if counts != request["planned_counts"]:
            raise ValueError("Restored counts differ from the launch request")
        status["counts"] = counts
        probe = subprocess.run([sys.executable, "-c", "import torch,json; assert torch.cuda.is_available(); "
            "name=torch.cuda.get_device_name(0); assert 'T4' in name; "
            "print(json.dumps({'torch':torch.__version__,'gpu':name,'cuda':torch.version.cuda}))"],
            capture_output=True, text=True, check=True)
        runtime = json.loads(probe.stdout.strip().splitlines()[-1])
        status["runtime"] = runtime
        save_json(STATUS, status)
        constraints = ["torch==" + runtime["torch"]] + [name + "==" + version for name, version in PINS.items()]
        (ROOT / "pilot004-runtime-constraints.txt").write_text("\n".join(constraints) + "\n", encoding="utf-8")
        run_stage([sys.executable, "-m", "pip", "install", "-c", "pilot004-runtime-constraints.txt", "-r", "requirements-soup.txt"], "01-install")
        run_stage([sys.executable, "-m", "pip", "uninstall", "-y", "torchao"], "02-remove-torchao")
        run_stage([sys.executable, "-c", "from importlib.metadata import version; expected=" + repr({**PINS, "soup-cli": "0.78.0"})
                   + "; actual={n:version(n) for n in expected}; assert actual==expected,actual; print(actual)"], "03-pins")
        nf4 = "import torch,bitsandbytes as bnb; layer=bnb.nn.Linear4bit(64,32,bias=False,compute_dtype=torch.float16,quant_type='nf4',compress_statistics=True).to('cuda'); x=torch.randn(2,64,device='cuda',dtype=torch.float16,requires_grad=True); y=layer(x); assert torch.isfinite(y).all(); y.float().square().mean().backward(); assert torch.isfinite(x.grad).all(); print('NF4 forward/backward passed')"
        run_stage([sys.executable, "-c", nf4], "04-nf4")
        import yaml
        sys.path.insert(0, str(ROOT))
        from scripts.run_kaggle_run002 import native_completion, validate_completion
        prepared, adapters = {}, {}
        for arm, lr in ARMS.items():
            soup_dir = ROOT / "data/soup-pilot-004" / arm
            adapter = OUTPUT / arm
            run_stage([sys.executable, "prepare_soup.py", "--data-dir", str(DATA), "--output-dir", str(soup_dir),
                       "--model-output", str(adapter), "--model", MODEL, "--revision", REVISION, "--max-length", "2048"], arm + "-prepare")
            preparation = json.loads((soup_dir / "manifest.json").read_text(encoding="utf-8"))
            if (preparation["base"]["model"], preparation["base"]["model_revision"], preparation["base"]["requested_revision"]) != (MODEL, REVISION, REVISION):
                raise ValueError("Soup preparation did not initialize the original pinned base")
            if preparation["counts"] != {"training": counts["external_train"], "heldout": counts["external_validation"],
                                         "training_dropped_overlength": 0, "heldout_dropped_overlength": 0}:
                raise ValueError("Remote preparation changed frozen row counts")
            data_manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
            if preparation["base"]["chat_template_sha256"] != data_manifest["tokenizer"]["chat_template_sha256"]:
                raise ValueError("Remote chat template changed")
            config = yaml.safe_load((soup_dir / "soup.yaml").read_text(encoding="utf-8"))
            config["training"].update(lr=lr, seed=42, data_seed=42, logging_steps=1,
                                      save_steps=counts["expected_optimizer_steps"] + 1)
            (soup_dir / "soup.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
            preparation["generated_files"]["soup.yaml"] = sha256(soup_dir / "soup.yaml")
            save_json(soup_dir / "manifest.json", preparation)
            prepared[arm] = preparation
            adapters[arm] = adapter
        base_path = Path(prepared["lr1e-4"]["base"]["local_snapshot"])
        worker = [sys.executable, "scripts/run_kaggle_pilot004.py", "--evaluate", "--base-path", str(base_path)]
        run_stage(worker + ["--variant", "base"], "05-eval-base")
        summaries = [json.loads((REPORTS / "base/summary.json").read_text(encoding="utf-8"))]
        for arm, lr in ARMS.items():
            soup_dir = ROOT / "data/soup-pilot-004" / arm
            adapter = adapters[arm]
            contract = {**counts, "learning_rate": lr, "prepared_chats": str(soup_dir / "train.jsonl")}
            contract_path = soup_dir / "pilot-contract.json"
            save_json(contract_path, contract)
            run_stage(["soup", "train", "--config", str(soup_dir / "soup.yaml"), "--dry-run"], arm + "-dry-run")
            status.update(status="training", current_arm=arm)
            save_json(STATUS, status)
            run_stage([sys.executable, "scripts/capture_pilot004_training.py", "train", "--config", str(soup_dir / "soup.yaml"), "--yes"],
                      arm + "-train", {"MTAI_PILOT004_CONTRACT": str(contract_path)})
            evidence = json.loads((adapter / "training-observer.json").read_text(encoding="utf-8"))
            validate_completion(evidence, counts)
            native = native_completion(adapter, soup_dir, LOGS / "soup-experiments.db", counts)
            save_json(adapter / "native-completion.json", native)
            run_stage([sys.executable, "prepare_soup.py", "--output-dir", str(soup_dir), "--finalize-adapter", str(adapter)], arm + "-finalize")
            for step in counts["checkpoint_steps"]:
                checkpoint = adapter / f"checkpoint-{step}"
                portable_checkpoint(checkpoint, prepared[arm], step)
                variant = arm + f"-step{step}"
                status.update(status="development_evaluation", current_variant=variant)
                save_json(STATUS, status)
                run_stage(worker + ["--variant", variant, "--adapter", str(checkpoint)], variant + "-eval")
                summaries.append(json.loads((REPORTS / variant / "summary.json").read_text(encoding="utf-8")))
        # Verify every variant received exactly the same tokenized questions.
        if [s["variant"] for s in summaries] != VARIANTS:
            raise ValueError("Evaluation variants differ from the frozen protocol")
        reference_inputs = None
        for summary in summaries:
            rows = read_jsonl(REPORTS / summary["variant"] / "generations.jsonl")
            tokens = {r["case_id"]: r["input_token_sha256"] for r in rows}
            if len(tokens) != counts["dev_questions"] or (reference_inputs is not None and tokens != reference_inputs):
                raise ValueError("Development coverage or prompt-token identity differs across variants")
            reference_inputs = tokens
        save_json(REPORTS / "summary.json", {"status": "completed_pending_reasoning_review", "variants": summaries,
                  "total_generations": len(summaries) * counts["dev_questions"], "automatic_promotion": False,
                  "next_step": "Independently review development reasoning, choose base or a checkpoint, then evaluate once on the separately locked test."})
        status.update(status="completed_pending_reasoning_review", completed_unix=time.time(),
                      development_summary=str((REPORTS / "summary.json").relative_to(ROOT)))
        save_json(STATUS, status)
        completed = True
    except BaseException as error:
        status.update(status="failed", error_type=type(error).__name__, message=str(error), stopped_unix=time.time())
        save_json(STATUS, status)
        raise
    finally:
        archive = make_archive(completed)
        print(f"PILOT_ARCHIVE {archive} bytes={archive.stat().st_size} sha256={sha256(archive)}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluate", action="store_true")
    parser.add_argument("--variant")
    parser.add_argument("--base-path", type=Path)
    parser.add_argument("--adapter", type=Path)
    args = parser.parse_args()
    if args.evaluate:
        if not args.variant or args.base_path is None or "/" in args.variant or "\\" in args.variant or ".." in args.variant:
            parser.error("Evaluation requires a safe variant and pinned base path")
        evaluate_worker(args.variant, args.base_path, args.adapter)
    else:
        main()
