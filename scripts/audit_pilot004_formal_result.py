"""Check the completed formal-demo archive against its frozen launch, then replay Lean."""
from __future__ import annotations

import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"
LAUNCH = ROOT / "outputs/pilot004-formal-kaggle-20261205/launched-version-378490489"
NOTEBOOK = "evaluate_pilot004_formal_kaggle.ipynb"
NOTEBOOK_SHA = "f101c979bc5dafb09a87ae7832005318133f8f11825f252746d0bf8753f57a35"
BUNDLE = "pilot004-formal-bundle.zip"
BUNDLE_SHA = "d60792afe876336869079ff85d3b262a6f868d5561a9588b3f9d76f8955c30ee"
INPUT = "inputs/pilot004-formal-requests.json"
REQUEST = "pilot004-formal-input.json"
STATUS = "outputs/pilot004-formal-status.json"
REPORTS = "reports/pilot004-formal"
CONSTRAINTS = "pilot004-formal-runtime-constraints.txt"
SOURCE_FILES = {"scripts/run_kaggle_pilot004_formal.py", "mtai/__init__.py", "mtai/providers.py",
                "solver_prompt.py", "requirements-inference.txt"}
MEMBERS = SOURCE_FILES | {INPUT, REQUEST, STATUS, CONSTRAINTS} | {
    "logs/pilot004-formal/" + n for n in ("01-install.log", "02-remove-torchao.log", "generate.log")} | {
    REPORTS + "/" + n for n in ("run-manifest.json", "generations.jsonl", "responses.json", "summary.json")}
PINS = {"transformers": "5.20.2", "peft": "0.21.2", "accelerate": "1.15.0"}
SCOPE = ("Byte-contract and retained-record consistency checks against the independently frozen launch. "
         "These are not cryptographic proof that the declared computation occurred, proof of service origin, "
         "or evidence excluding unrecorded runs. No downloaded Python or model-written code is executed. "
         "Tokenization/decoding uses the cached tokenizer only; no model weights are loaded.")


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def object_hash(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def strict_json(text: str):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate JSON key: " + key)
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("Nonfinite JSON value: " + value)
    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)


def read(path: Path):
    return strict_json(path.read_text(encoding="utf-8"))


def safe_member(name: str) -> bool:
    p = PurePosixPath(name)
    parts = name.split("/")
    reserved = {"CON", "PRN", "AUX", "NUL", *("COM" + str(i) for i in range(1, 10)), *("LPT" + str(i) for i in range(1, 10))}
    return bool(name) and not p.is_absolute() and "\\" not in name and ":" not in name and all(
        x not in ("", ".", "..") and not x.endswith((" ", ".")) and x.split(".")[0].upper() not in reserved
        for x in parts)


class Audit:
    def __init__(self):
        self.checks = []
        self.details = {}

    def check(self, name, condition):
        self.checks.append({"name": name, "passed": bool(condition)})
        if not condition:
            raise ValueError(name)

    def report(self, error=None):
        return {"status": "PASS" if error is None else "FAIL", "scope": SCOPE,
                "verified_at_utc": datetime.now(timezone.utc).isoformat(),
                "checks_passed": sum(c["passed"] for c in self.checks), "checks_total": len(self.checks),
                "error": error, "details": self.details, "checks": self.checks}


def checked_zip(raw: bytes, expected_members: set[str], audit: Audit, label: str) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        names = [i.filename for i in entries]
        audit.check(label + " exact member allowlist", sorted(names) == sorted(expected_members))
        audit.check(label + " no duplicate or case-colliding members", len(names) == len(set(names)) == len({n.casefold() for n in names}))
        audit.check(label + " bounded uncompressed size", sum(i.file_size for i in entries) <= 4_000_000 and all(i.file_size <= 2_000_000 for i in entries))
        for info in entries:
            audit.check(label + " safe regular member " + info.filename,
                        safe_member(info.filename) and not info.is_dir() and not stat.S_ISLNK(info.external_attr >> 16)
                        and not (info.flag_bits & 1))
        audit.check(label + " CRC", archive.testzip() is None)
        return {name: archive.read(name) for name in names}


def frozen_launch(launch: Path, audit: Audit) -> tuple[dict, dict[str, bytes]]:
    audit.check("fixed launch notebook SHA256", sha(launch / NOTEBOOK) == NOTEBOOK_SHA)
    audit.check("fixed launch bundle SHA256", sha(launch / BUNDLE) == BUNDLE_SHA)
    notebook = read(launch / NOTEBOOK)
    audit.check("notebook output-free", all(c.get("execution_count") is None and not c.get("outputs") for c in notebook["cells"] if c["cell_type"] == "code"))
    code = "".join("".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "code")
    audit.check("retained bootstrap matches notebook text", (launch / "pilot004-formal-kaggle.py").read_text(encoding="utf-8") == code)
    literals = {}
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in ("request", "payload"):
                    audit.check("single embedded " + target.id, target.id not in literals)
                    literals[target.id] = ast.literal_eval(node.value.args[0])
    audit.check("embedded request and payload present", set(literals) == {"request", "payload"})
    request = read(launch / REQUEST)
    audit.check("embedded frozen request", strict_json(literals["request"]) == request)
    bundle = base64.b64decode(literals["payload"], validate=True)
    audit.check("embedded payload exact retained bytes", bundle == (launch / BUNDLE).read_bytes())
    audit.check("bundle identity bound by request", request["bundle_sha256"] == BUNDLE_SHA)
    audit.check("strict source/input request allowlist", set(request["source_files"]) == SOURCE_FILES and set(request["data_files"]) == {INPUT})
    contents = checked_zip(bundle, SOURCE_FILES | {INPUT}, audit, "frozen bundle")
    for name, digest in {**request["source_files"], **request["data_files"]}.items():
        audit.check("frozen member hash " + name, hashlib.sha256(contents[name]).hexdigest() == digest)
    build = read(launch / "build-summary.json")
    audit.check("retained build summary identity", build["notebook_sha256"] == NOTEBOOK_SHA and build["bundle_sha256"] == BUNDLE_SHA
                and build["bundle_bytes"] == len(bundle) and build["input_sha256"] == request["data_files"][INPUT]
                and build["cases"] == 6 and build["generations"] == 12)
    return request, contents


def load_cached_tokenizer():
    from transformers import AutoTokenizer
    from huggingface_hub import try_to_load_from_cache
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, local_files_only=True, trust_remote_code=False)
    config_path = try_to_load_from_cache(MODEL, "config.json", revision=REVISION)
    if not isinstance(config_path, str):
        raise ValueError("Pinned model config must already be cached; no download is permitted")
    config = read(Path(config_path))
    return tokenizer, config["max_position_embeddings"], {"cached_config_sha256": sha(Path(config_path)), "model": MODEL, "revision": REVISION}


def validate_records(contents: dict[str, bytes], request: dict, audit: Audit, tokenizer, context_limit: int):
    def obj(name):
        return strict_json(contents[name].decode("utf-8"))
    questions = obj(INPUT)
    audit.check("six distinct problem/proposition pairs", len(questions) == 6 and len({q["id"] for q in questions}) == 6)
    for q in questions:
        audit.check("proof-free request schema " + q["id"], set(q) == {"id", "problem", "statement", "statement_sha256"})
        audit.check("request text and statement hash " + q["id"], all(isinstance(q[k], str) and q[k].strip() for k in q)
                    and hashlib.sha256(q["statement"].encode()).hexdigest() == q["statement_sha256"])
    audit.check("fixed generation identity", request["phase"] == "pilot004_formal_demo" and request["model"] == MODEL
                and request["revision"] == REVISION and request["adapter"] is None and request["cases"] == 6 and request["expected_generations"] == 12)
    audit.check("fixed generation settings", request["generation"] == {"dtype": "float16", "seed": 42, "max_new_tokens": 1536, "do_sample": False, "num_beams": 1})
    status = obj(STATUS)
    audit.check("successful hosted completion", status["phase"] == "pilot004_formal_demo" and status["status"] == "completed_awaiting_local_lean"
                and status["expected_generations"] == 12 and status["training"] is False and status["gemini"] is False and status["lean_cloud"] is False)
    audit.check("finite ordered hosted timestamps", all(isinstance(status[k], (int, float)) and not isinstance(status[k], bool) and math.isfinite(status[k]) for k in ("started_unix", "completed_unix")) and status["completed_unix"] >= status["started_unix"])
    runtime = status["runtime"]
    audit.check("reported free T4 and CUDA PyTorch", isinstance(runtime["gpu"], str) and "T4" in runtime["gpu"]
                and isinstance(runtime["cuda"], str) and bool(runtime["cuda"])
                and tuple(int(v) for v in runtime["torch"].split("+")[0].split(".")[:2]) >= (2, 6))
    audit.check("pinned reported dependencies", status["inference_dependencies"] == PINS)
    constraints = "\n".join(["torch==" + runtime["torch"]] + [f"{k}=={v}" for k,v in PINS.items()]) + "\n"
    audit.check("CUDA PyTorch preservation constraints", contents[CONSTRAINTS] == constraints.encode())
    manifest = obj(REPORTS + "/run-manifest.json")
    audit.check("run manifest model/dtype/seed identity", all(manifest[k] == request[k] for k in ("phase", "model", "revision", "adapter"))
                and manifest["dtype"] == "float16" and manifest["seed"] == 42)
    settings = {"max_new_tokens": 1536, "do_sample": False, "num_beams": 1, "eos_token_id": tokenizer.eos_token_id,
                "pad_token_id": tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id, "use_cache": True}
    audit.check("manifest exact decoding settings", manifest["settings"] == settings)
    audit.check("manifest reported runtime matches status", manifest["gpu"] == runtime["gpu"] and manifest["torch"] == runtime["torch"]
                and manifest["cuda"] == runtime["cuda"] and manifest["dependencies"] == PINS)
    audit.check("manifest exact source/input binding", manifest["source_files"] == request["source_files"] and manifest["data_files"] == request["data_files"])
    audit.check("manifest ordered cases", manifest["cases"] == [q["id"] for q in questions])
    # Import only existing trusted repository helpers after exact frozen hashes matched.
    for name in SOURCE_FILES:
        audit.check("trusted local helper matches frozen source " + name, sha(ROOT / name) == request["source_files"][name])
    from mtai.providers import qwen_messages
    from scripts.run_kaggle_pilot004_formal import FORMAL_CONTEXT
    lines = contents[REPORTS + "/generations.jsonl"].decode("utf-8").splitlines()
    audit.check("twelve complete generation lines", len(lines) == 12 and all(lines))
    records = [strict_json(line) for line in lines]
    previous = object_hash(manifest)
    responses = []
    allowed = {"id", "phase", "statement_sha256", "messages", "input_ids", "generated_ids", "response", "prompt_sha256",
               "input_token_sha256", "generated_tokens", "end_condition", "seconds", "previous_sha256", "record_sha256"}
    for index, question in enumerate(questions):
        bound = {"id": question["id"], "statement_sha256": question["statement_sha256"]}
        for offset, phase in enumerate(("solution", "proof")):
            r = records[2 * index + offset]
            label = f"{question['id']} {phase}"
            audit.check(label + " exact record schema", set(r) == allowed)
            audit.check(label + " ordered coverage and statement", r["id"] == question["id"] and r["phase"] == phase and r["statement_sha256"] == question["statement_sha256"])
            audit.check(label + " chain and record hash", r["previous_sha256"] == previous and r["record_sha256"] == object_hash({k:v for k,v in r.items() if k != "record_sha256"}))
            previous = r["record_sha256"]
            messages = qwen_messages(question["problem"]) if phase == "solution" else qwen_messages(question["problem"], statement=question["statement"], solution=bound["solution"])
            if phase == "proof":
                messages[0]["content"] += FORMAL_CONTEXT
            audit.check(label + " exact problem/proposition prompt", r["messages"] == messages and r["prompt_sha256"] == object_hash(messages))
            tokens = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_dict=False)
            audit.check(label + " exact input tokenization", r["input_ids"] == tokens and r["input_token_sha256"] == object_hash(tokens)
                        and all(isinstance(t, int) and not isinstance(t, bool) for t in r["input_ids"]))
            audit.check(label + " full context fits", len(tokens) + 1536 <= context_limit)
            generated = r["generated_ids"]
            audit.check(label + " bounded valid generated tokens", isinstance(generated, list) and 0 < len(generated) <= 1536
                        and len(generated) == r["generated_tokens"] and all(isinstance(t, int) and not isinstance(t, bool) and 0 <= t < len(tokenizer) for t in generated))
            audit.check(label + " exact decoded response", isinstance(r["response"], str) and bool(r["response"].strip())
                        and tokenizer.decode(generated, skip_special_tokens=True) == r["response"])
            ending = "eos" if generated[-1] == tokenizer.eos_token_id else "token_limit" if len(generated) >= 1536 else "other"
            audit.check(label + " stopping condition", r["end_condition"] == ending and ending in ("eos", "token_limit") and tokenizer.eos_token_id not in generated[:-1])
            audit.check(label + " finite elapsed time", isinstance(r["seconds"], (int, float)) and not isinstance(r["seconds"], bool) and math.isfinite(r["seconds"]) and r["seconds"] >= 0)
            bound[phase] = r["response"]
        responses.append(bound)
    summary = obj(REPORTS + "/summary.json")
    audit.check("completed summary counts and chain", summary["status"] == "completed_awaiting_local_lean" and summary["cases"] == 6
                and summary["generations"] == 12 and summary["final_record_sha256"] == previous and summary["model_accuracy_benchmark"] is False)
    audit.check("summary exact generations and response hashes", summary["generations_sha256"] == hashlib.sha256(contents[REPORTS + "/generations.jsonl"]).hexdigest()
                and summary["responses_sha256"] == hashlib.sha256(contents[REPORTS + "/responses.json"]).hexdigest())
    expected = {"schema_version": 1, "phase": "pilot004_formal_demo", "model": MODEL, "revision": REVISION, "adapter": None, "responses": responses}
    audit.check("all six saved response bindings", obj(REPORTS + "/responses.json") == expected)
    audit.details.update({"cases": 6, "generation_records": 12, "completed_at_utc": datetime.fromtimestamp(status["completed_unix"],timezone.utc).isoformat(),
                          "recorded_runner_seconds": status["completed_unix"] - status["started_unix"], "response_file_sha256": summary["responses_sha256"]})


def audit_archive(archive: Path, expected_sha256: str, expected_bytes: int, destination: Path,
                  *, launch: Path = LAUNCH, tokenizer_factory=load_cached_tokenizer, verify_lean=False) -> dict:
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha256) or isinstance(expected_bytes, bool) or not 0 < expected_bytes <= 4_000_000:
        raise ValueError("Provide the exact SHA256 and byte count printed by Kaggle")
    if not destination.resolve().is_relative_to((ROOT / "outputs").resolve()) or destination.exists():
        raise ValueError("Use a new destination under repository outputs; existing evidence is preserved")
    destination.mkdir(parents=True, exist_ok=False)
    audit = Audit()
    try:
        audit.check("download byte count matches observed Kaggle log", archive.stat().st_size == expected_bytes)
        audit.check("download SHA256 matches observed Kaggle log", sha(archive) == expected_sha256)
        audit.check("input is a regular non-symlink file", archive.is_file() and not archive.is_symlink())
        contents = checked_zip(archive.read_bytes(), MEMBERS, audit, "result archive")
        request, frozen = frozen_launch(launch, audit)
        for name, raw in frozen.items():
            audit.check("download matches frozen launch member " + name, contents[name] == raw)
        audit.check("exact runtime request serialization", contents[REQUEST] == (json.dumps(request, indent=2) + "\n").encode())
        tokenizer, context_limit, tokenizer_identity = tokenizer_factory()
        audit.details["tokenizer"] = tokenizer_identity
        validate_records(contents, request, audit, tokenizer, context_limit)
        extracted = destination / "extracted"
        extracted.mkdir()
        member_manifest = []
        for name, raw in contents.items():
            path = extracted / name
            audit.check("resolved extraction target stays within destination " + name, path.resolve().is_relative_to(extracted.resolve()))
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
            digest = hashlib.sha256(raw).hexdigest()
            audit.check("extracted file hash " + name, sha(path) == digest)
            member_manifest.append({"path": name, "bytes": len(raw), "sha256": digest})
        retained = destination / "mtai-pilot004-formal-result.zip"
        shutil.copy2(archive, retained)
        audit.check("retained exact downloaded archive", sha(retained) == expected_sha256 and retained.stat().st_size == expected_bytes)
        (destination / "extraction-manifest.json").write_text(json.dumps(member_manifest, indent=2) + "\n", encoding="utf-8")
        audit.details["archive"] = {"bytes": expected_bytes, "sha256": expected_sha256, "members": len(contents)}
        result = audit.report()
    except Exception as error:
        result = audit.report({"type": type(error).__name__, "message": str(error)})
    (destination / "audit.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if result["status"] == "PASS" and verify_lean:
        from scripts.run_pilot004_formal_demo import run
        lean = run(destination / "lean-replay", responses=destination / "extracted" / REPORTS / "responses.json")
        (destination / "lean-outcome.json").write_text(json.dumps({"audit_sha256": sha(destination / "audit.json"),
            "summary_sha256": sha(destination / "lean-replay/summary.json"), "verified_statements": lean["verified_statements"],
            "rejected_statements": lean["rejected_statements"], "scope": lean["scope_note"]}, indent=2) + "\n", encoding="utf-8")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--expected-bytes", type=int, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--launch-dir", type=Path, default=LAUNCH)
    parser.add_argument("--verify-lean", action="store_true", help="Replay saved proof proposals only after all archive checks pass")
    args = parser.parse_args(argv)
    result = audit_archive(args.archive,args.expected_sha256,args.expected_bytes,args.destination,
                           launch=args.launch_dir,verify_lean=args.verify_lean)
    print(json.dumps({k: result[k] for k in ("status", "checks_passed", "checks_total", "error", "details")},indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
