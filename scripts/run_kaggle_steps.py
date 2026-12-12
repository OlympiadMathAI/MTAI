"""Run the two conditions of the frozen single-step Olympiad diagnostic."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import run_kaggle_proof_eval as proof

SUITE = "olympiad-step-dev-001"
PHASE = "single_step_development"
PROMPTS = "inputs/step-eval/prompts.jsonl"
ENTRYPOINT = "scripts/run_kaggle_steps.py"
SOURCES = (*proof.SOURCE_FILES, ENTRYPOINT, PROMPTS)
OUTPUT_TOKENS = 256
GENERATION = dict(proof.GENERATION, max_new_tokens=OUTPUT_TOKENS)
ASSESSMENT = {"status": "pending_local_review", "rubric": "justified_target_deduction"}


def validate_pairs(rows: list[dict]) -> None:
    if len(rows) != 16:
        raise ValueError("Expected sixteen prompt rows")
    cases = {}
    ids = set()
    system = None
    for row in rows:
        if set(row) != {"id", "case_id", "condition", "messages"}:
            raise ValueError("Unexpected prompt fields")
        prompt_id, case, condition = row["id"], row["case_id"], row["condition"]
        if (not isinstance(prompt_id, str) or not prompt_id.strip() or prompt_id in ids
                or not isinstance(case, str) or not case.strip() or condition not in ("hinted", "unaided")):
            raise ValueError("Invalid prompt identity or condition")
        ids.add(prompt_id)
        messages = row["messages"]
        if (not isinstance(messages, list) or len(messages) != 2 or
                any(not isinstance(m, dict) or set(m) != {"role", "content"} or m["role"] != role
                    or not isinstance(m["content"], str) or not m["content"].strip()
                    for m, role in zip(messages, ("system", "user")))):
            raise ValueError("Expected one system and one user message")
        if system is None:
            system = messages[0]
        if messages[0] != system:
            raise ValueError("System prompt differs across cases or conditions")
        pair = cases.setdefault(case, {})
        if condition in pair:
            raise ValueError("Duplicate condition for a case")
        pair[condition] = messages[1]["content"]
    if len(cases) != 8 or any(set(pair) != {"unaided", "hinted"} for pair in cases.values()):
        raise ValueError("Expected eight pairs")
    if len({pair["unaided"] for pair in cases.values()}) != 8:
        raise ValueError("Duplicate underlying question")
    for pair in cases.values():
        prefix = pair["unaided"] + "\n\nHint: "
        if "\n\nHint: " in pair["unaided"] or not pair["hinted"].startswith(prefix) or not pair["hinted"][len(prefix):].strip():
            raise ValueError("A pair must differ only by its appended hint")


def validate_inputs(root: Path, request: dict) -> list[dict]:
    proof.verify_files(root, request["source_files"], SOURCES)
    proof.verify_files(root, request["data_files"], proof.DATA_FILES)
    selection = proof.validate_adapter(root / proof.ADAPTER_REL, proof.read_json(root / proof.RECEIPT))
    if (request["suite_id"], request["phase"], request["model"], request["revision"], request["selection"],
        request["generation"], request["assessment"], request["baseline_runtime"], request["expected_generations"],
        request["training"]) != (SUITE, PHASE, proof.MODEL, proof.REVISION, selection, GENERATION, ASSESSMENT,
                                 proof.BASELINE_RUNTIME, 16, False):
        raise ValueError("Mismatch with frozen single-step protocol")
    rows = proof.read_jsonl(root / PROMPTS)
    validate_pairs(rows)
    if len(request["cases"]) != len(rows) or request["suite_manifest_sha256"] != proof.sha256(root / PROMPTS):
        raise ValueError("Frozen prompt file mismatch")
    for row, check in zip(rows, request["cases"]):
        if any(row[k] != check[k] for k in ("id", "case_id", "condition")) or proof.object_hash(row["messages"]) != check["prompt_sha256"]:
            raise ValueError("Frozen prompt identity mismatch")
    return rows


def main(request: dict, base_path: Path | None) -> None:
    if not Path("/kaggle/working").is_dir():
        raise RuntimeError("Use the free Kaggle T4 allocation")
    proof.common.configure_environment()
    if base_path is not None:
        rows = validate_inputs(ROOT, request)
        proof.generate_responses(request, "candidate", base_path, rows, [row["messages"] for row in rows],
                                 request["cases"], output_tokens=OUTPUT_TOKENS, assessment=ASSESSMENT)
        return
    reports, logs, status_path = proof.paths(request)
    if any(p.exists() for p in (reports, logs, status_path)):
        raise FileExistsError("This session already contains a run")
    logs.mkdir(parents=True)
    status = {"suite_id": SUITE, "status": "preparing", "expected_generations": 16, "model": proof.MODEL,
              "revision": proof.REVISION, "training": False}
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
            raise ValueError("Generated rows differ from submitted prompts")
        status.update(status="completed_pending_review", generated=len(records))
        completed = True
    except BaseException as error:
        status.update(status="failed", error_type=type(error).__name__, message=str(error))
        raise
    finally:
        proof.save_json(status_path, status)
        archive = proof.archive_result(request, completed, source_files=SOURCES)
        print(f"STEP_ARCHIVE {archive} bytes={archive.stat().st_size} sha256={proof.sha256(archive)}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-path", type=Path)
    main(proof.read_json(ROOT / proof.REQUEST_NAME), parser.parse_args().base_path)
