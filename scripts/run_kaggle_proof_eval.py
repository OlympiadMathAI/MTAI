"""Generate a frozen development proof comparison; grading remains a local task.

Only questions are uploaded. Reference proofs and reserved tests stay local.
Pure identity, runtime, hashing and environment helpers reuse the audited 005
runner; that source is itself included in the validated execution allowlist.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import run_kaggle_report005 as common
from mtai.evaluation import model_messages, object_hash

MODEL, REVISION = common.MODEL, common.REVISION
DEVELOPMENT_SELECTION_SHA256 = common.DEVELOPMENT_SELECTION_SHA256
BASELINE_RUNTIME, PINS = dict(common.BASELINE_RUNTIME), dict(common.PINS)
GENERATION = {"dtype": "float16", "seed": 42, "max_new_tokens": 2048, "do_sample": False, "num_beams": 1}
MAX_CONTEXT = 4096
PHASE = "proof_development_evaluation"
SUITE_REL = "inputs/proof-eval"
ADAPTER_REL = SUITE_REL + "/candidate"
RECEIPT = SUITE_REL + "/selection-receipt.json"
MARKER = "proof-eval-bundle-marker.json"
REQUEST_NAME = "proof-eval-input.json"
DATA_ARCHIVE = "mtai-proof-eval-data.zip"
SOURCE_FILES = ("scripts/run_kaggle_proof_eval.py", "scripts/run_kaggle_report005.py",
                "mtai/__init__.py", "mtai/evaluation.py", "solver_prompt.py", "requirements-inference.txt")
DATA_FILES = (MARKER, RECEIPT, SUITE_REL + "/manifest.json", SUITE_REL + "/questions.jsonl",
              *(ADAPTER_REL + "/" + name for name in common.ADAPTER_NAMES))
QUESTION_FIELDS = {"id", "problem", "type", "topic", "difficulty", "problem_sha256", "source_id"}
REFERENCE_FIELDS = {"id", "solution", "reference_status", "review_rationale", "source_id"}
ASSESSMENT = {"status": "pending_blind_assistant_review", "rubric": "complete_proof_only",
              "exact_answer_credit": False, "certification": "not_human_or_formal_certification"}
sha256, save_json = common.sha256, common.save_json


def parse_json(text: str):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate JSON key: " + key)
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("Non-finite JSON constant: " + value)
    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)


def read_json(path: Path) -> dict:
    result = parse_json(path.read_text(encoding="utf-8"))
    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object")
    return result


def read_jsonl(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or any(not line.strip() for line in lines):
        raise ValueError("Empty JSONL input or blank row")
    result = [parse_json(line) for line in lines]
    if any(not isinstance(row, dict) for row in result):
        raise ValueError("Expected JSONL objects")
    return result


def is_digest(value) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def validate_question(question: dict) -> None:
    if set(question) != QUESTION_FIELDS or question.get("type") != "proof":
        raise ValueError("Question-only proof schema violation; answers, hints and solutions are forbidden")
    if any(not isinstance(question[k], str) or not question[k].strip() for k in ("id", "problem", "topic", "source_id")):
        raise ValueError("Missing proof question identity or text")
    difficulty = question["difficulty"]
    if not ((type(difficulty) is int and 1 <= difficulty <= 5) or
            (isinstance(difficulty, str) and difficulty.strip() and len(difficulty) <= 64)):
        raise ValueError("Invalid difficulty label")
    if question["problem_sha256"] != hashlib.sha256(question["problem"].encode("utf-8")).hexdigest():
        raise ValueError("Question text hash changed")


def proof_messages(question: dict) -> list[dict]:
    validate_question(question)
    return model_messages(question)


def check_token_budget(tokens: list[int], model_context: int = MAX_CONTEXT, *, output_tokens: int = GENERATION["max_new_tokens"]) -> None:
    if not isinstance(tokens, list) or not tokens or any(type(token) is not int or token < 0 for token in tokens):
        raise ValueError("Invalid prompt token IDs")
    if type(output_tokens) is not int or output_tokens < 1 or type(model_context) is not int or model_context <= 0 or len(tokens) + output_tokens > min(MAX_CONTEXT, model_context):
        raise ValueError(f"Prompt exceeds context with the full {output_tokens}-token output budget")


def validate_suite(directory: Path, expected_hash: str, *, with_references: bool = False) -> tuple[dict, list[dict]]:
    if not is_digest(expected_hash) or sha256(directory / "manifest.json") != expected_hash:
        raise ValueError("Frozen proof manifest hash changed")
    manifest = read_json(directory / "manifest.json")
    count = manifest.get("counts", {}).get("questions")
    if not isinstance(manifest.get("suite_id"), str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", manifest["suite_id"]):
        raise ValueError("Invalid suite_id")
    if (manifest.get("phase"), manifest.get("split"), manifest.get("status")) != (PHASE, "development", "frozen_before_generation"):
        raise ValueError("Only a frozen development proof suite may be uploaded")
    unresolved = manifest.get("review", {}).get("unresolved")
    if type(count) is not int or count < 1 or type(unresolved) is not int or unresolved != 0:
        raise ValueError("Invalid count or unresolved reference review")
    if manifest.get("development_selection_sha256") != DEVELOPMENT_SELECTION_SHA256 or object_hash(manifest.get("protocol", {}).get("generation")) != object_hash(GENERATION) or manifest.get("protocol", {}).get("grading") != "complete_proof_only":
        raise ValueError("Proof selection, generation settings or grading protocol differs")
    if "reserved_test_manifest_sha256" in manifest and not is_digest(manifest["reserved_test_manifest_sha256"]):
        raise ValueError("Reserved test may be identified only by its manifest hash")
    if set(manifest.get("files", {})) != {"questions.jsonl", "references.jsonl"}:
        raise ValueError("Suite file allowlist must exclude reserved tests and all other files")
    for name, info in manifest["files"].items():
        if not isinstance(info, dict) or set(info) != {"sha256", "bytes", "rows"} or not is_digest(info.get("sha256")) or type(info.get("bytes")) is not int or info["bytes"] <= 0 or type(info.get("rows")) is not int or info["rows"] != count:
            raise ValueError("Invalid frozen file hash/size/count")
        if name == "questions.jsonl" or with_references:
            path = directory / name
            if path.is_symlink() or sha256(path) != info["sha256"] or path.stat().st_size != info["bytes"]:
                raise ValueError("Frozen proof file bytes changed: " + name)
    questions = read_jsonl(directory / "questions.jsonl")
    for question in questions:
        validate_question(question)
    if len(questions) != count or len({q["id"] for q in questions}) != count or len({q["problem_sha256"] for q in questions}) != count:
        raise ValueError("Question coverage or uniqueness differs")
    if with_references:
        refs = read_jsonl(directory / "references.jsonl")
        if len(refs) != count or len({r.get("id") for r in refs}) != count or {r.get("id") for r in refs} != {q["id"] for q in questions}:
            raise ValueError("Reference coverage must match each proof once")
        by_id = {q["id"]: q for q in questions}
        for reference in refs:
            if set(reference) != REFERENCE_FIELDS or reference["reference_status"] != "assistant_reviewed_not_formally_verified" or any(not isinstance(reference[k], str) or not reference[k].strip() for k in ("solution", "review_rationale", "source_id")) or reference["source_id"] != by_id[reference["id"]]["source_id"]:
                raise ValueError("Invalid assistant-reviewed proof reference; no exact-answer grading field")
    return manifest, questions


def validate_adapter(directory: Path, receipt: dict) -> dict:
    selection = common.validate_selection(receipt)
    if receipt.get("development_selection_sha256") != DEVELOPMENT_SELECTION_SHA256:
        raise ValueError("Frozen original selection hash changed")
    identity = read_json(directory / "pilot-checkpoint.json")
    if identity != selection["checkpoint_identity"] or any(sha256(directory / filename) != identity[key] for filename, key in (("adapter_model.safetensors", "adapter_sha256"), ("adapter_config.json", "config_sha256"))):
        raise ValueError("Original step-14 adapter bytes changed")
    return selection


def verify_files(root: Path, expected: dict, allowlist: tuple[str, ...]) -> None:
    if set(expected) != set(allowlist):
        raise ValueError("Unexpected source/data allowlist")
    for name, checksum in expected.items():
        path = root / name
        if not common.safe_member(name) or not path.resolve().is_relative_to(root.resolve()) or path.is_symlink() or not is_digest(checksum) or sha256(path) != checksum:
            raise ValueError("Changed or unsafe source/input: " + name)


def validate_inputs(root: Path, request: dict) -> tuple[dict, list[dict]]:
    if request.get("phase") != PHASE or request.get("variants") != ["base", "candidate"] or request.get("reference_policy") != "local_only" or object_hash(request.get("generation")) != object_hash(GENERATION) or request.get("baseline_runtime") != BASELINE_RUNTIME or (request.get("model"), request.get("revision")) != (MODEL, REVISION):
        raise ValueError("Proof execution request differs from the pinned protocol")
    if request.get("development_selection_sha256") != DEVELOPMENT_SELECTION_SHA256 or object_hash(request.get("assessment")) != object_hash(ASSESSMENT) or request.get("training") is not False or request.get("automatic_promotion") is not False:
        raise ValueError("Proof identity, review-only assessment or no-training policy differs")
    verify_files(root, request["source_files"], SOURCE_FILES)
    verify_files(root, request["data_files"], DATA_FILES)
    if (root / SUITE_REL / "references.jsonl").exists():
        raise ValueError("Reference proofs must remain local and outside the execution workspace")
    receipt = read_json(root / RECEIPT)
    if set(receipt) != {"experiment", "status", "selected_variant", "checkpoint_identity", "development_selection_sha256"} or validate_adapter(root / ADAPTER_REL, receipt) != request.get("selection"):
        raise ValueError("Unexpected selection receipt or candidate")
    manifest, questions = validate_suite(root / SUITE_REL, request["suite_manifest_sha256"])
    if request.get("suite_id") != manifest["suite_id"] or type(request.get("questions")) is not int or request["questions"] != len(questions) or type(request.get("expected_generations")) is not int or request["expected_generations"] != 2 * len(questions):
        raise ValueError("Frozen proof coverage or generation count differs")
    return manifest, questions


def restore_data(input_root: Path, destination: Path, request: dict) -> None:
    expected = request["data_files"]
    if set(expected) != set(DATA_FILES) or not is_digest(request.get("data_zip_sha256")) or any((destination / name).exists() or (destination / name).is_symlink() for name in DATA_FILES):
        raise ValueError("Unexpected bundle members or existing evaluation inputs")
    archives = [p for p in input_root.rglob(DATA_ARCHIVE) if not p.is_symlink() and sha256(p) == request["data_zip_sha256"]]
    if len(archives) > 1:
        raise ValueError("Attach exactly one matching private proof dataset")
    if archives:
        with zipfile.ZipFile(archives[0]) as archive:
            entries = archive.infolist()
            if sorted(i.filename for i in entries) != sorted(DATA_FILES) or any(stat.S_ISLNK(i.external_attr >> 16) for i in entries) or sum(i.file_size for i in entries) > 30 * 1024**2:
                raise ValueError("Unexpected, duplicate, symlink or oversized data ZIP member")
            content = {name: archive.read(name) for name in DATA_FILES}
    else:
        matches = [p.parent for p in input_root.rglob(MARKER) if p.is_file() and not p.is_symlink() and sha256(p) == expected[MARKER]]
        if len(matches) != 1:
            raise ValueError("Attach exactly one matching private ZIP or expanded proof dataset")
        source = matches[0]
        entries = list(source.rglob("*"))
        if not source.resolve().is_relative_to(input_root.resolve()) or any(p.is_symlink() for p in entries) or {p.relative_to(source).as_posix() for p in entries if p.is_file()} != set(DATA_FILES):
            raise ValueError("Unexpected or symlink expanded data member")
        verify_files(source, expected, DATA_FILES)
        if sum((source / name).stat().st_size for name in DATA_FILES) > 30 * 1024**2:
            raise ValueError("Oversized expanded data bundle")
        content = {name: (source / name).read_bytes() for name in DATA_FILES}
    for name, raw in content.items():
        if not (destination / name).resolve().is_relative_to(destination.resolve()) or hashlib.sha256(raw).hexdigest() != expected[name]:
            raise ValueError("Data ZIP hash/path mismatch")
    for name, raw in content.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as handle:
            handle.write(raw)


def paths(request: dict) -> tuple[Path, Path, Path]:
    suite_id = request["suite_id"]
    if not isinstance(suite_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", suite_id):
        raise ValueError("Invalid output suite identity")
    return ROOT / "reports/proof-eval" / suite_id, ROOT / "logs/proof-eval" / suite_id, ROOT / "outputs/proof-eval" / (suite_id + "-status.json")


def evaluate_worker(request: dict, variant: str, base_path: Path) -> None:
    common.configure_environment()
    _, questions = validate_inputs(ROOT, request)
    generate_responses(request, variant, base_path, questions, [proof_messages(q) for q in questions])


def generate_responses(request: dict, variant: str, base_path: Path, questions: list[dict],
                       messages: list[list[dict]], expected_inputs: list[dict] | None = None, *,
                       output_tokens: int = GENERATION["max_new_tokens"], assessment: dict | None = None) -> None:
    if variant not in ("base", "candidate") or base_path.resolve().name != REVISION or not base_path.resolve().is_relative_to((ROOT / ".cache").resolve()):
        raise ValueError("Worker requires a valid variant and pinned local base snapshot")
    import torch
    from importlib.metadata import version
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig, set_seed
    assessment = ASSESSMENT if assessment is None else assessment
    protocol = dict(GENERATION, max_new_tokens=output_tokens)
    common.validate_runtime({"torch": torch.__version__, "cuda": torch.version.cuda, "gpu": torch.cuda.get_device_name(0)})
    if {name: version(name) for name in PINS} != PINS:
        raise RuntimeError("Inference dependency versions changed")
    set_seed(42)
    torch.set_num_threads(4)
    tokenizer = AutoTokenizer.from_pretrained(str(base_path), local_files_only=True, trust_remote_code=False)
    prompts = [tokenizer.apply_chat_template(m, tokenize=True, add_generation_prompt=True, return_dict=False) for m in messages]
    if expected_inputs is not None:
        if len(expected_inputs) != len(prompts):
            raise ValueError("Prompt count differs from the frozen comparison")
        for tokens, expected in zip(prompts, expected_inputs):
            if len(tokens) != expected["input_tokens"] or object_hash(tokens) != expected["input_token_sha256"]:
                raise ValueError("Prompt tokenization differs from the frozen comparison")
    for tokens in prompts:
        check_token_budget(tokens, output_tokens=output_tokens)
    model = AutoModelForCausalLM.from_pretrained(str(base_path), local_files_only=True, trust_remote_code=False, torch_dtype=torch.float16, device_map={"": 0})
    for tokens in prompts:
        check_token_budget(tokens, model.config.max_position_embeddings, output_tokens=output_tokens)
    if variant == "candidate":
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, str(ROOT / ADAPTER_REL), is_trainable=False)
    model.eval()
    model.config.use_cache = True
    eos = tokenizer.eos_token_id
    settings = {k: v for k, v in protocol.items() if k not in ("dtype", "seed")}
    settings.update(eos_token_id=eos, pad_token_id=tokenizer.pad_token_id if tokenizer.pad_token_id is not None else eos, use_cache=True)
    generation = GenerationConfig(**settings)
    directory = paths(request)[0] / variant
    directory.mkdir(parents=True, exist_ok=False)
    manifest = {"suite_id": request["suite_id"], "phase": request["phase"], "variant": variant, "model": MODEL, "revision": REVISION,
                "generation": protocol, "settings": settings, "selection": request["selection"], "adapter": request["selection"]["checkpoint_identity"] if variant == "candidate" else None,
                "baseline_runtime": BASELINE_RUNTIME, "dependencies": PINS, "gpu": torch.cuda.get_device_name(0), "assessment": assessment,
                "context_guard": MAX_CONTEXT, "request_sha256": object_hash(request),
                "case_ids": [q["id"] for q in questions], "source_files": request["source_files"], "data_files": request["data_files"], "suite_manifest_sha256": request["suite_manifest_sha256"]}
    save_json(directory / "run-manifest.json", manifest)
    previous = object_hash(manifest)
    with (directory / "generations.jsonl").open("x", encoding="utf-8") as handle:
        for index, (question, message, tokens) in enumerate(zip(questions, messages, prompts), 1):
            started = time.monotonic()
            inputs = torch.tensor([tokens], device="cuda")
            with torch.inference_mode():
                result = model.generate(input_ids=inputs, attention_mask=torch.ones_like(inputs), generation_config=generation)
            generated = result[0, len(tokens):].tolist()
            response = tokenizer.decode(generated, skip_special_tokens=True)
            if not generated or not response.strip():
                raise ValueError("Empty proof generation; preserve partial evidence")
            record = {"case_id": question["id"], "variant": variant, "status": "generated", "response": response,
                      "input_ids": tokens, "generated_ids": generated, "generated_tokens": len(generated),
                      "end_condition": "eos" if generated[-1] == eos else ("token_limit" if len(generated) >= output_tokens else "other"),
                      "input_token_sha256": object_hash(tokens), "prompt_sha256": object_hash(message),
                      "seconds": time.monotonic() - started, "previous_sha256": previous, "assessment": assessment}
            record["record_sha256"] = object_hash(record)
            previous = record["record_sha256"]
            handle.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
            handle.flush()
            print(f"PROOF_EVAL {variant} {index}/{len(questions)} generated; assistant review pending", flush=True)
    save_json(directory / "summary.json", {"variant": variant, "denominator": len(questions), "responses": len(questions), "assessment": assessment,
                                           "final_record_sha256": previous, "generations_sha256": sha256(directory / "generations.jsonl")})


def run_stage(command: list[str], log_path: Path) -> None:
    with log_path.open("x", encoding="utf-8") as log, subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") as process:
        try:
            for line in process.stdout:
                print(line, end="", flush=True)
                log.write(line)
                log.flush()
            if process.wait():
                raise subprocess.CalledProcessError(process.returncode, command)
        except BaseException:
            process.terminate()
            raise


def archive_result(request: dict, completed: bool, *, source_files: tuple[str, ...] = SOURCE_FILES) -> Path:
    reports, logs, status = paths(request)
    target = ROOT.parent / ("mtai-" + request["suite_id"] + ("-result.zip" if completed else "-partial.zip"))
    files = {ROOT / REQUEST_NAME, status, ROOT / "proof-eval-runtime-constraints.txt", *(ROOT / n for n in (*source_files, *DATA_FILES))}
    for directory in (reports, logs):
        if directory.exists():
            files.update(p for p in directory.rglob("*") if p.is_file())
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            if path.exists():
                if path.is_symlink() or not path.resolve().is_relative_to(ROOT.resolve()):
                    raise ValueError("Unsafe result archive path")
                archive.write(path, path.relative_to(ROOT).as_posix())
    return target


def prepare_inference_runtime(logs: Path) -> tuple[dict, str]:
    probe = subprocess.run([sys.executable, "-c", "import torch,json; assert torch.cuda.is_available(); x=torch.ones((32,32),device='cuda'); assert (x@x).sum().item()>0; print(json.dumps({'torch':torch.__version__,'cuda':torch.version.cuda,'gpu':torch.cuda.get_device_name(0)}))"], capture_output=True, text=True, check=True)
    runtime = parse_json(probe.stdout.strip().splitlines()[-1])
    common.validate_runtime(runtime)
    constraints = ROOT / "proof-eval-runtime-constraints.txt"
    constraints.write_text("\n".join(["torch==" + BASELINE_RUNTIME["torch"], *(f"{name}=={value}" for name, value in PINS.items())]) + "\n", encoding="utf-8")
    run_stage([sys.executable, "-m", "pip", "install", "-c", str(constraints), "-r", "requirements-inference.txt"], logs / "install.log")
    run_stage([sys.executable, "-m", "pip", "uninstall", "-y", "torchao"], logs / "remove-torchao.log")
    from huggingface_hub import snapshot_download
    base_path = snapshot_download(MODEL, revision=REVISION, allow_patterns=["*.json", "*.safetensors", "*.txt", "*.tiktoken"])
    return runtime, base_path


def main(request: dict) -> None:
    if not Path("/kaggle/working").is_dir() or not (3, 11) <= sys.version_info[:2] < (3, 14):
        raise RuntimeError("Use free Kaggle T4 and Python 3.11-3.13")
    verify_files(ROOT, request["source_files"], SOURCE_FILES)
    reports, logs, status_path = paths(request)
    if any(p.exists() for p in (reports, logs, status_path)):
        raise FileExistsError("A proof run already exists; preserve it instead of repeating it")
    common.configure_environment()
    logs.mkdir(parents=True, exist_ok=False)
    status = {"suite_id": request["suite_id"], "status": "preparing", "training": False, "automatic_promotion": False,
              "expected_generations": request["expected_generations"], "started_unix": time.time(), "assessment": ASSESSMENT}
    save_json(status_path, status)
    completed = False
    try:
        if shutil.disk_usage(ROOT).free < 8 * 1024**3:
            raise RuntimeError("At least 8 GiB free workspace is required")
        restore_data(Path("/kaggle/input"), ROOT, request)
        _, questions = validate_inputs(ROOT, request)
        status["runtime"], base_path = prepare_inference_runtime(logs)
        token_hashes, summaries = None, []
        for variant in ("base", "candidate"):
            status.update(status="generating", current_variant=variant)
            save_json(status_path, status)
            run_stage([sys.executable, "scripts/run_kaggle_proof_eval.py", "--evaluate", variant, "--base-path", str(base_path)], logs / (variant + ".log"))
            records = read_jsonl(reports / variant / "generations.jsonl")
            current = {r["case_id"]: r["input_token_sha256"] for r in records}
            if len(records) != len(questions) or set(current) != {q["id"] for q in questions} or (token_hashes is not None and token_hashes != current):
                raise ValueError("Variant coverage or prompt tokens differ")
            token_hashes = current
            summaries.append(read_json(reports / variant / "summary.json"))
        save_json(reports / "summary.json", {"suite_id": request["suite_id"], "status": "completed_pending_blind_assistant_review", "variants": summaries,
                                            "total_generations": 2 * len(questions), "assessment": ASSESSMENT, "training": False, "automatic_promotion": False})
        status.update(status="completed_pending_blind_assistant_review", completed_unix=time.time())
        completed = True
    except BaseException as error:
        status.update(status="failed", error_type=type(error).__name__, message=str(error), stopped_unix=time.time())
        raise
    finally:
        save_json(status_path, status)
        archive = archive_result(request, completed)
        print(f"PROOF_EVAL_ARCHIVE {archive} bytes={archive.stat().st_size} sha256={sha256(archive)}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluate", choices=("base", "candidate"))
    parser.add_argument("--base-path", type=Path)
    args = parser.parse_args()
    request = read_json(ROOT / REQUEST_NAME)
    if args.evaluate:
        if args.base_path is None:
            parser.error("The worker requires --base-path")
        evaluate_worker(request, args.evaluate, args.base_path)
    else:
        main(request)
