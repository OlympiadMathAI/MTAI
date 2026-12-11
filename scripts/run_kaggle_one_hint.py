"""Run the four prepared, hint-assisted Pilot 004 development prompts."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import run_kaggle_proof_eval as proof

SUITE = "olympiad-proof-dev-001-one-hint"
PROMPTS = "inputs/one-hint/prompts.jsonl"
ENTRYPOINT = "scripts/run_kaggle_one_hint.py"
SOURCES = (*proof.SOURCE_FILES, ENTRYPOINT, PROMPTS)


def validate_inputs(root: Path, request: dict) -> list[dict]:
    proof.verify_files(root, request["source_files"], SOURCES)
    proof.verify_files(root, request["data_files"], proof.DATA_FILES)
    if (request["suite_id"], request["phase"], request["model"], request["revision"],
        request["generation"], request["baseline_runtime"]) != (
        SUITE, "one_hint_development", proof.MODEL, proof.REVISION, proof.GENERATION, proof.BASELINE_RUNTIME
    ):
        raise ValueError("Hint run differs from the frozen Pilot 004 configuration")
    selection = proof.validate_adapter(root / proof.ADAPTER_REL, proof.read_json(root / proof.RECEIPT))
    if selection != request["selection"]:
        raise ValueError("Adapter differs from the selected Pilot 004 checkpoint")
    _, original = proof.validate_suite(root / proof.SUITE_REL, request["original_manifest_sha256"])
    original_by_id = {q["id"]: q for q in original}
    rows = proof.read_jsonl(root / PROMPTS)
    checks = request["cases"]
    if len(rows) != 4 or len(checks) != 4 or len({row["id"] for row in rows}) != 4:
        raise ValueError("Expected four distinct hinted development prompts")
    for row, expected in zip(rows, checks):
        if set(row) != {"id", "messages"} or row["id"] != expected["id"] or row["id"] not in original_by_id:
            raise ValueError("Unexpected hinted case or prompt schema")
        messages = row["messages"]
        orig_system, orig_user = proof.proof_messages(original_by_id[row["id"]])
        prefix = orig_user["content"] + "\n\nHint: "
        if (len(messages) != 2 or messages[0] != orig_system or set(messages[1]) != {"role", "content"}
                or messages[1]["role"] != "user" or not messages[1]["content"].startswith(prefix)
                or not messages[1]["content"][len(prefix):].strip()
                or proof.object_hash(messages) != expected["hinted_messages_sha256"]):
            raise ValueError("The original problem, system prompt or frozen hint changed")
    return rows


def main(request: dict, base_path: Path | None) -> None:
    if not Path("/kaggle/working").is_dir():
        raise RuntimeError("Run this notebook on a free Kaggle T4")
    proof.common.configure_environment()
    if base_path is not None:
        rows = validate_inputs(ROOT, request)
        proof.generate_responses(request, "candidate", base_path, rows,
                                 [row["messages"] for row in rows], request["cases"])
        return
    reports, logs, status_path = proof.paths(request)
    if any(p.exists() for p in (reports, logs, status_path)):
        raise FileExistsError("A run already exists in this session")
    logs.mkdir(parents=True)
    status = {"suite_id": SUITE, "status": "preparing", "expected_generations": 4,
              "model": proof.MODEL, "revision": proof.REVISION, "training": False}
    proof.save_json(status_path, status)
    completed = False
    try:
        proof.restore_data(Path("/kaggle/input"), ROOT, request)
        rows = validate_inputs(ROOT, request)
        status["runtime"], pinned_path = proof.prepare_inference_runtime(logs)
        status["status"] = "generating"
        proof.save_json(status_path, status)
        proof.run_stage([sys.executable, ENTRYPOINT, "--base-path", str(pinned_path)], logs / "candidate.log")
        records = proof.read_jsonl(reports / "candidate/generations.jsonl")
        if [r["case_id"] for r in records] != [r["id"] for r in rows]:
            raise ValueError("Generated rows differ from the four prepared cases")
        status.update(status="completed_pending_review", generated=len(records))
        completed = True
    except BaseException as error:
        status.update(status="failed", error_type=type(error).__name__, message=str(error))
        raise
    finally:
        proof.save_json(status_path, status)
        archive = proof.archive_result(request, completed, source_files=SOURCES)
        print(f"ONE_HINT_ARCHIVE {archive} bytes={archive.stat().st_size} sha256={proof.sha256(archive)}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-path", type=Path)
    args = parser.parse_args()
    main(proof.read_json(ROOT / proof.REQUEST_NAME), args.base_path)
