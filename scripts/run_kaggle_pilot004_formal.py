"""Generate six informal candidates and fixed-statement Lean proposals on a free T4."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"
PINS = {"transformers": "5.20.2", "peft": "0.21.2", "accelerate": "1.15.0"}
SOURCE_FILES = ("scripts/run_kaggle_pilot004_formal.py", "mtai/__init__.py", "mtai/providers.py",
                "solver_prompt.py", "requirements-inference.txt")
INPUT = "inputs/pilot004-formal-requests.json"
REQUEST = "pilot004-formal-input.json"
STATUS = "outputs/pilot004-formal-status.json"
REPORTS = "reports/pilot004-formal"
LOGS = "logs/pilot004-formal"
CONSTRAINTS = "pilot004-formal-runtime-constraints.txt"
FORMAL_CONTEXT = ("\nThe checker elaborates the supplied proposition as a definition named MTAI.statement. "
    "The theorem goal is this definition. If a tactic such as decide needs the visible proposition, "
    "you may first use change with the exact original proposition, or unfold MTAI.statement. "
    "This must preserve all variables, conditions and the conclusion. No proof or answer is supplied.")


def sha(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def object_hash(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def save(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def safe_member(name: str) -> bool:
    p = PurePosixPath(name)
    return bool(name) and not p.is_absolute() and ".." not in p.parts and "\\" not in name and ":" not in name


def validate_inputs(root: Path, request: dict) -> list[dict]:
    if request.get("phase") != "pilot004_formal_demo" or request.get("model") != MODEL or request.get("revision") != REVISION:
        raise ValueError("Unexpected demonstration identity")
    if request.get("adapter") is not None or request.get("cases") != 6 or request.get("expected_generations") != 12:
        raise ValueError("Expected six cases, twelve generations and no adapter")
    if request.get("generation") != {"dtype": "float16", "seed": 42, "max_new_tokens": 1536, "do_sample": False, "num_beams": 1}:
        raise ValueError("Changed inference settings")
    if set(request.get("source_files", {})) != set(SOURCE_FILES) or set(request.get("data_files", {})) != {INPUT}:
        raise ValueError("Unexpected source/input allowlist")
    for name, digest in {**request["source_files"], **request["data_files"]}.items():
        path = root / name
        if not safe_member(name) or path.is_symlink() or sha(path) != digest:
            raise ValueError("Changed demonstration file: " + name)
    rows = json.loads((root / INPUT).read_text(encoding="utf-8"))
    if len(rows) != 6 or len({r.get("id") for r in rows}) != 6:
        raise ValueError("Expected six distinct requests")
    for row in rows:
        if set(row) != {"id", "problem", "statement", "statement_sha256"}:
            raise ValueError("Only problem and reviewed proposition may enter inference")
        if not all(isinstance(row[k], str) and row[k].strip() for k in row):
            raise ValueError("Invalid request text")
        if len(row["statement"].encode()) > 32768 or hashlib.sha256(row["statement"].encode()).hexdigest() != row["statement_sha256"]:
            raise ValueError("Formal statement hash differs")
    return rows


def configure_environment():
    os.environ.update(CUDA_VISIBLE_DEVICES="0", PYTHONUNBUFFERED="1", HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false", WANDB_DISABLED="true")
    for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        os.environ.pop(key, None)
    for key, suffix in {"HF_HOME": "huggingface", "HF_HUB_CACHE": "huggingface/hub", "PIP_CACHE_DIR": "pip", "TORCH_HOME": "torch", "TMPDIR": "tmp", "TEMP": "tmp", "TMP": "tmp"}.items():
        p = ROOT / ".cache" / suffix
        p.mkdir(parents=True, exist_ok=True)
        os.environ[key] = str(p)


def run_stage(command, name):
    with (ROOT / LOGS / (name + ".log")).open("x", encoding="utf-8") as f:
        f.write("COMMAND: " + repr(command) + "\n")
        with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, encoding="utf-8", errors="replace", bufsize=1) as p:
            try:
                for line in p.stdout:
                    print(line, end="", flush=True)
                    f.write(line); f.flush()
                code = p.wait()
            except BaseException:
                p.terminate()
                raise
        if code:
            raise subprocess.CalledProcessError(code, command)


def generate_worker(base_path: Path):
    configure_environment()
    sys.path.insert(0, str(ROOT))
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig, set_seed
    from mtai.providers import qwen_messages
    from importlib.metadata import version
    if base_path.name != REVISION or not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0):
        raise ValueError("Pinned base snapshot and selected free T4 required")
    request = json.loads((ROOT / REQUEST).read_text(encoding="utf-8"))
    rows = validate_inputs(ROOT, request)
    dependencies = {key: version(key) for key in PINS}
    if dependencies != PINS:
        raise ValueError("Inference dependency pins differ")
    out = ROOT / REPORTS
    out.mkdir(parents=True, exist_ok=False)
    set_seed(42); torch.set_num_threads(4)
    tokenizer = AutoTokenizer.from_pretrained(str(base_path), local_files_only=True, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(str(base_path), local_files_only=True, trust_remote_code=False,
                                               torch_dtype=torch.float16, device_map={"": 0})
    model.eval(); model.config.use_cache = True
    eos = tokenizer.eos_token_id
    settings = dict(max_new_tokens=1536, do_sample=False, num_beams=1, eos_token_id=eos,
                    pad_token_id=tokenizer.pad_token_id if tokenizer.pad_token_id is not None else eos, use_cache=True)
    generation = GenerationConfig(**settings)
    manifest = {"phase": "pilot004_formal_demo", "model": MODEL, "revision": REVISION, "adapter": None,
                "dtype": "float16", "seed": 42, "settings": settings, "gpu": torch.cuda.get_device_name(0),
                "torch": torch.__version__, "cuda": torch.version.cuda, "dependencies": dependencies,
                "source_files": request["source_files"], "data_files": request["data_files"],
                "cases": [r["id"] for r in rows], "scope": "Demonstration only; no training, Gemini, reference proofs, Lean execution, or model promotion."}
    save(out / "run-manifest.json", manifest)
    previous = object_hash(manifest)
    responses = []
    with (out / "generations.jsonl").open("x", encoding="utf-8") as handle:
        for row in rows:
            response = {"id": row["id"], "statement_sha256": row["statement_sha256"]}
            for phase in ("solution", "proof"):
                messages = qwen_messages(row["problem"]) if phase == "solution" else qwen_messages(
                    row["problem"], statement=row["statement"], solution=response["solution"])
                if phase == "proof":
                    messages[0]["content"] += FORMAL_CONTEXT
                tokens = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_dict=False)
                if not isinstance(tokens, list) or not all(isinstance(t, int) for t in tokens) or len(tokens) + 1536 > model.config.max_position_embeddings:
                    raise ValueError("Full prompt plus output budget must fit context")
                started = time.monotonic()
                inputs = torch.tensor([tokens], device="cuda")
                with torch.inference_mode():
                    result = model.generate(input_ids=inputs, attention_mask=torch.ones_like(inputs), generation_config=generation)
                ids = result[0, len(tokens):].tolist()
                text = tokenizer.decode(ids, skip_special_tokens=True)
                if not ids or not text.strip():
                    raise ValueError("Empty demonstration response")
                response[phase] = text
                record = {"id": row["id"], "phase": phase, "statement_sha256": row["statement_sha256"],
                          "messages": messages, "input_ids": tokens, "generated_ids": ids, "response": text,
                          "prompt_sha256": object_hash(messages), "input_token_sha256": object_hash(tokens),
                          "generated_tokens": len(ids), "end_condition": "eos" if ids[-1] == eos else "token_limit" if len(ids) >= 1536 else "other",
                          "seconds": time.monotonic() - started, "previous_sha256": previous}
                record["record_sha256"] = object_hash(record); previous = record["record_sha256"]
                handle.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n"); handle.flush()
                print(f"FORMAL_DEMO {row['id']} {phase} {record['seconds']:.1f}s", flush=True)
            responses.append(response)
    save(out / "responses.json", {"schema_version": 1, "phase": "pilot004_formal_demo", "model": MODEL,
         "revision": REVISION, "adapter": None, "responses": responses})
    save(out / "summary.json", {"status": "completed_awaiting_local_lean", "cases": 6, "generations": 12,
         "final_record_sha256": previous, "generations_sha256": sha(out / "generations.jsonl"),
         "responses_sha256": sha(out / "responses.json"), "model_accuracy_benchmark": False})


def make_archive(completed: bool):
    target = ROOT.parent / ("mtai-pilot004-formal-result.zip" if completed else "mtai-pilot004-formal-partial.zip")
    names = {*SOURCE_FILES, INPUT, REQUEST, STATUS, CONSTRAINTS}
    names.update(LOGS + "/" + n for n in ("01-install.log", "02-remove-torchao.log", "generate.log"))
    names.update(REPORTS + "/" + n for n in ("run-manifest.json", "generations.jsonl", "responses.json", "summary.json"))
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for name in sorted(names):
            p = ROOT / name
            if p.exists():
                if not safe_member(name) or p.is_symlink() or not p.resolve().is_relative_to(ROOT.resolve()):
                    raise ValueError("Unsafe result archive member")
                z.write(p, name)
    return target


def main():
    if not Path("/kaggle/working").is_dir() or not (3, 11) <= sys.version_info[:2] < (3, 14):
        raise RuntimeError("Use Kaggle's free T4 with Python 3.11-3.13")
    if any((ROOT / n).exists() for n in (STATUS, REPORTS, LOGS)):
        raise FileExistsError("Existing demonstration run; preserve output instead of rerunning")
    request = json.loads((ROOT / REQUEST).read_text(encoding="utf-8"))
    validate_inputs(ROOT, request)
    configure_environment(); (ROOT / LOGS).mkdir(parents=True, exist_ok=False)
    status = {"phase": "pilot004_formal_demo", "status": "preparing", "started_unix": time.time(),
              "training": False, "gemini": False, "lean_cloud": False, "expected_generations": 12}
    save(ROOT / STATUS, status); completed = False
    try:
        if shutil.disk_usage(ROOT).free < 8 * 1024**3:
            raise RuntimeError("At least 8 GiB free workspace required")
        probe = subprocess.run([sys.executable, "-c", "import torch,json; assert torch.cuda.is_available(); name=torch.cuda.get_device_name(0); assert 'T4' in name; x=torch.ones((32,32),device='cuda'); assert (x@x).sum().item()>0; print(json.dumps({'torch':torch.__version__,'gpu':name,'cuda':torch.version.cuda}))"], capture_output=True, text=True, check=True)
        runtime = json.loads(probe.stdout.strip().splitlines()[-1])
        if tuple(int(v) for v in runtime["torch"].split("+")[0].split(".")[:2]) < (2, 6):
            raise RuntimeError("CUDA PyTorch 2.6 or later required")
        status["runtime"] = runtime; save(ROOT / STATUS, status)
        constraints = ["torch==" + runtime["torch"]] + [f"{k}=={v}" for k,v in PINS.items()]
        (ROOT / CONSTRAINTS).write_text("\n".join(constraints) + "\n", encoding="utf-8")
        run_stage([sys.executable,"-m","pip","install","-c",CONSTRAINTS,"-r","requirements-inference.txt"],"01-install")
        run_stage([sys.executable,"-m","pip","uninstall","-y","torchao"],"02-remove-torchao")
        check = "import json,torch; from importlib.metadata import version; expected=" + repr(PINS) + "; actual={k:version(k) for k in expected}; assert actual==expected; assert torch.__version__==" + repr(runtime["torch"]) + "; print(json.dumps(actual))"
        checked = subprocess.run([sys.executable,"-c",check],capture_output=True,text=True,check=True)
        status["inference_dependencies"] = json.loads(checked.stdout); save(ROOT / STATUS,status)
        from huggingface_hub import snapshot_download
        base = snapshot_download(MODEL,revision=REVISION,allow_patterns=["*.json","*.safetensors","*.txt","*.tiktoken"])
        status["status"] = "generating"; save(ROOT / STATUS,status)
        run_stage([sys.executable,"scripts/run_kaggle_pilot004_formal.py","--generate","--base-path",str(base)],"generate")
        summary = json.loads((ROOT / REPORTS / "summary.json").read_text(encoding="utf-8"))
        if summary["generations"] != 12 or summary["cases"] != 6:
            raise ValueError("Incomplete demonstration")
        status.update(status="completed_awaiting_local_lean",completed_unix=time.time()); save(ROOT / STATUS,status)
        completed = True
    except BaseException as error:
        status.update(status="failed",error_type=type(error).__name__,message=str(error),stopped_unix=time.time()); save(ROOT / STATUS,status)
        raise
    finally:
        archive = make_archive(completed)
        print(f"FORMAL_DEMO_ARCHIVE {archive} bytes={archive.stat().st_size} sha256={sha(archive)}",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate",action="store_true")
    parser.add_argument("--base-path",type=Path)
    args = parser.parse_args()
    if args.generate:
        if args.base_path is None:
            parser.error("Pinned snapshot path required")
        generate_worker(args.base_path)
    else:
        main()
