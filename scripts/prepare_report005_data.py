"""Freeze the fully reviewed Report 005 suite from retained local evidence.

This command does not download data, load a model, train, generate, or repair a
reference. It accepts every eligible final-accepted row, preserving source text.
Detailed decisions stay in the local review directory, outside the upload suite.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from prepare_data import problem_id
from scripts.prepare_pilot004_data import formal_demo_exclusions, known_exclusions, lexical_fingerprint

DEFAULT_REVIEW_DIR = ROOT / "outputs/report005-preparation-20261208"
DEFAULT_SELECTION = ROOT / "reports/pilot-004-20261205/development-selection.json"
DEVELOPMENT_SELECTION_SHA256 = "d3d61e6ed256b1ed65fef20a697ea76957caf0a4d2048475b5c9df0e2c74b545"
EXPORT_SHA256 = "846cef9425cdd276a338c663570e485d6860252211afd9f0c025100e5ab18bf1"
SOURCE_SHA256 = "b22ec7690e99e0764c6d3de8f10e07b727dc20a6cab7cb3eab6fdb5cfb0dab0d"
PILOT_MANIFEST_SHA256 = "f7adddf7eabb5c848238e27727699fb0600e403efd5ef40538b41e1f989237a4"
LOCKED_MANIFEST_SHA256 = "8672748e805dd845a3c6932333fbc4c21db659bda5af7fbac479efeb2f2add2d"
MATH_REVISION = "7ecc794703b2877f63226f2477a49b34f9b25163"
CHECKPOINT = {
    "model": "Qwen/Qwen2.5-Math-1.5B-Instruct",
    "revision": "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35",
    "step": 14,
    "adapter_sha256": "2a027677fc30609fe4b8432c9b6b9f5987b9ffa0a579791a38ef0a293156e432",
    "config_sha256": "b3cfed67ecedb12776f36ae2a8f68a129b573413762bcc8e05f02c3cd8269035",
}
GENERATION = {"dtype": "float16", "seed": 42, "max_new_tokens": 1536,
              "do_sample": False, "num_beams": 1}
PACKET_FIELDS = {"id", "problem", "solution", "answer", "subject", "level", "unique_id",
                 "problem_sha256", "solution_sha256"}
REVIEW_FIELDS = {"id", "problem_sha256", "solution_sha256", "status", "rationale",
                 "flags", "read_full_reference"}
SECONDARY_COUNTS = {1: 42, 2: 40, 3: 39}
FINAL_DECISIONS = "final-reference-decisions.jsonl"


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def file_hash(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def checked_hash(path: Path, expected: str) -> None:
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected) or file_hash(path) != expected:
        raise ValueError("Changed or invalid evidence hash: " + str(path))


def unique_object(pairs: list[tuple]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field: " + key)
        result[key] = value
    return result


def parse_json(text: str):
    def invalid_constant(value: str):
        raise ValueError("Non-finite JSON constant: " + value)
    return json.loads(text, object_pairs_hook=unique_object, parse_constant=invalid_constant)


def read_json(path: Path) -> dict:
    value = parse_json(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object: " + str(path))
    return value


def read_jsonl(path: Path, *, allow_empty: bool = False) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if (not lines and not allow_empty) or any(not line.strip() for line in lines):
        raise ValueError("Empty JSONL input or row: " + str(path))
    rows = [parse_json(line) for line in lines]
    if any(not isinstance(row, dict) for row in rows):
        raise ValueError("Expected JSONL objects: " + str(path))
    return rows


def index_rows(rows: list[dict], label: str) -> dict[str, dict]:
    indexed = {}
    for row in rows:
        identity = row.get("id")
        if not isinstance(identity, str) or not re.fullmatch(r"[0-9a-f]{64}", identity) or identity in indexed:
            raise ValueError("Invalid or duplicate identity in " + label)
        indexed[identity] = row
    return indexed


def local_path(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative or "\\" in relative or ":" in relative:
        raise ValueError("Invalid local evidence path")
    path = (root / relative).resolve()
    if Path(relative).is_absolute() or ".." in Path(relative).parts or not path.is_relative_to(root.resolve()):
        raise ValueError("Evidence path escapes the repository")
    return path


def validate_selection(path: Path) -> None:
    checked_hash(path, DEVELOPMENT_SELECTION_SHA256)
    selection = read_json(path)
    if (selection.get("status"), selection.get("experiment"), selection.get("selected_variant")) != (
            "frozen", "pilot-004", "lr1e-4-step14") or selection.get("checkpoint_identity") != CHECKPOINT:
        raise ValueError("Only the unchanged frozen Pilot 004 step-14 selection is eligible")


def validate_packet(rows: list[dict], sources: dict[str, dict], label: str) -> dict[str, dict]:
    indexed = index_rows(rows, label)
    if len(rows) != 64:
        raise ValueError("Each primary reference packet must contain exactly 64 rows")
    for row in rows:
        if set(row) != PACKET_FIELDS or row["id"] not in sources:
            raise ValueError("Unexpected reference packet schema or source identity")
        if any(not isinstance(row[k], str) or not row[k].strip() for k in (
                "problem", "solution", "answer", "subject", "unique_id")):
            raise ValueError("Empty or invalid original reference field")
        if type(row["level"]) is not int or not 1 <= row["level"] <= 5:
            raise ValueError("Invalid source difficulty")
        if any(row[k] != sources[row["id"]].get(k) for k in PACKET_FIELDS):
            raise ValueError("Reference packet differs from retained source")
        if row["id"] != problem_id(row["problem"]) or row["problem_sha256"] != digest(row["problem"].encode("utf-8")) or row["solution_sha256"] != digest(row["solution"].encode("utf-8")):
            raise ValueError("Reference text or normalized identity hash differs")
    return indexed


def validate_reviews(rows: list[dict], cases: dict[str, dict], expected: set[str], label: str,
                     *, adjudications: bool = False) -> dict[str, dict]:
    indexed = index_rows(rows, label)
    if set(indexed) != expected:
        raise ValueError("Review coverage differs: " + label)
    statuses = {"accepted", "rejected"} if adjudications else {"accepted", "rejected", "needs_review"}
    for identity, review in indexed.items():
        optional = {"reviewer", "policy"} if adjudications else set()
        if not REVIEW_FIELDS <= set(review) or set(review) - REVIEW_FIELDS - optional or review["status"] not in statuses:
            raise ValueError("Invalid review schema or status: " + label)
        if review["read_full_reference"] is not True or not isinstance(review["rationale"], str) or not review["rationale"].strip():
            raise ValueError("Review lacks full-reference attestation or rationale: " + label)
        flags = review["flags"]
        if not isinstance(flags, list) or any(not isinstance(flag, str) or not flag.strip() for flag in flags) or len(set(flags)) != len(flags):
            raise ValueError("Invalid review flags: " + label)
        if any(review[k] != cases[identity][k] for k in ("problem_sha256", "solution_sha256")):
            raise ValueError("Review does not bind the original reference bytes: " + label)
    return indexed


def verify_exclusions(root: Path, export: dict) -> tuple[set[str], set[str], dict]:
    excluded, fingerprints, evidence = known_exclusions(root)
    if evidence != export.get("prior_exclusion_evidence"):
        raise ValueError("Retained prior-exclusion files or row counts changed")
    formal_ids, formal_fingerprints, formal_evidence = formal_demo_exclusions(root)
    if formal_evidence != export.get("formal_exclusion_evidence"):
        raise ValueError("The six formal-control exclusion sources changed")
    excluded.update(formal_ids)
    fingerprints.update(formal_fingerprints)
    pilot_dir = root / "data/pilot-004-20261205"
    locked_dir = root / "data/evaluation/pilot-004-locked-20261205"
    checked_hash(pilot_dir / "manifest.json", PILOT_MANIFEST_SHA256)
    checked_hash(locked_dir / "manifest.json", LOCKED_MANIFEST_SHA256)
    pilot, locked = read_json(pilot_dir / "manifest.json"), read_json(locked_dir / "manifest.json")
    if pilot["files"]["train.jsonl"]["sha256"] != export.get("pilot004_training_sha256"):
        raise ValueError("Pilot 004 training identity differs from the review export")
    added_evidence = []
    for directory, manifest, names in (
            (pilot_dir, pilot, ("train.jsonl", "validation.jsonl", "dev-questions.jsonl")),
            (locked_dir, locked, ("questions.jsonl",))):
        for name in names:
            path, info = directory / name, manifest["files"][name]
            checked_hash(path, info["sha256"])
            rows = read_jsonl(path)
            if len(rows) != info["rows"] or path.stat().st_size != info["bytes"]:
                raise ValueError("Pilot 004 exclusion size or row count differs")
            for row in rows:
                text = row.get("problem")
                if not isinstance(text, str) or not text.strip():
                    raise ValueError("Missing Pilot 004 exclusion problem")
                excluded.add(problem_id(text))
                fingerprints.add(lexical_fingerprint(text))
            added_evidence.append({"path": path.relative_to(root).as_posix(), **info})
    return excluded, fingerprints, {
        "prior_files": evidence, "pilot004_files": added_evidence, "formal_controls": formal_evidence,
        "pilot004_manifest_sha256": PILOT_MANIFEST_SHA256,
        "pilot004_locked_manifest_sha256": LOCKED_MANIFEST_SHA256,
    }


def load_reviews(review_dir: Path, root: Path) -> tuple[list[dict], dict[str, dict], dict]:
    export_path = review_dir / "reference-review-export.json"
    checked_hash(export_path, EXPORT_SHA256)
    export = read_json(export_path)
    if export.get("candidates") != 192 or export.get("harder_candidates") != 92 or export.get("gpu_run_launched") is not False:
        raise ValueError("Unexpected pre-generation review export")
    source_path = local_path(root, export["source"])
    if export.get("source_sha256") != SOURCE_SHA256:
        raise ValueError("Unexpected original reference source")
    checked_hash(source_path, SOURCE_SHA256)
    source_index = index_rows(read_jsonl(source_path), "original source")
    cases, primary, secondary, evidence = [], {}, {}, {export_path.name: EXPORT_SHA256}
    expected_packet_names = {f"reference-packet-{i}.jsonl" for i in (1, 2, 3)}
    if set(export.get("packets", {})) != expected_packet_names:
        raise ValueError("Unexpected primary reference packet allowlist")
    for number in (1, 2, 3):
        packet_path = review_dir / f"reference-packet-{number}.jsonl"
        primary_path = review_dir / f"primary-{number}.jsonl"
        secondary_path = review_dir / f"secondary-{number}.jsonl"
        plan_path = review_dir / f"secondary-plan-{number}.json"
        secondary_packet_path = review_dir / f"secondary-packet-{number}.jsonl"
        checked_hash(packet_path, export["packets"][packet_path.name])
        packet = read_jsonl(packet_path)
        indexed = validate_packet(packet, source_index, packet_path.name)
        if set(primary) & set(indexed):
            raise ValueError("Duplicate case across primary packets")
        first = validate_reviews(read_jsonl(primary_path), indexed, set(indexed), primary_path.name)
        plan = read_json(plan_path)
        if set(plan) != {"required_ids", "extra_ids", "total", "primary_sha256", "packet_sha256"}:
            raise ValueError("Unexpected secondary review plan schema")
        checked_hash(primary_path, plan["primary_sha256"])
        checked_hash(secondary_packet_path, plan["packet_sha256"])
        required = {r["id"] for r in packet if r["level"] >= 4 or first[r["id"]]["status"] != "accepted" or first[r["id"]]["flags"]}
        extras = sorted((r["id"] for r in packet if r["id"] not in required),
                        key=lambda identity: digest(("report005-secondary-v1:" + identity).encode("utf-8")))[:8]
        selected = required | set(extras)
        if plan["required_ids"] != sorted(required) or plan["extra_ids"] != extras or type(plan["total"]) is not int or plan["total"] != len(selected) or len(selected) != SECONDARY_COUNTS[number]:
            raise ValueError("Secondary plan omits required or predetermined sampled references")
        second_packet = read_jsonl(secondary_packet_path)
        second_index = index_rows(second_packet, secondary_packet_path.name)
        if set(second_index) != selected or second_packet != [r for r in packet if r["id"] in selected]:
            raise ValueError("Secondary packet changes source text, ordering, or coverage")
        second = validate_reviews(read_jsonl(secondary_path), indexed, selected, secondary_path.name)
        cases.extend(packet)
        primary.update(first)
        secondary.update(second)
        for path in (packet_path, primary_path, secondary_path, plan_path, secondary_packet_path):
            evidence[path.name] = file_hash(path)
    case_index = index_rows(cases, "all primary packets")
    if len(cases) != 192 or sum(row["level"] >= 4 for row in cases) != 92 or len(secondary) != sum(SECONDARY_COUNTS.values()):
        raise ValueError("Incomplete final primary/secondary review coverage")
    needs_adjudication = {identity for identity, first in primary.items()
                          if first["status"] != "accepted" or first["flags"] or
                          (identity in secondary and (secondary[identity]["status"] != "accepted" or secondary[identity]["flags"]))}
    adjudication_path = review_dir / "adjudications.jsonl"
    adjudications = validate_reviews(read_jsonl(adjudication_path, allow_empty=True), case_index,
                                    needs_adjudication, adjudication_path.name, adjudications=True)
    evidence[adjudication_path.name] = file_hash(adjudication_path)
    decisions = {}
    for row in cases:
        identity = row["id"]
        final = adjudications.get(identity, primary[identity])
        decisions[identity] = {**final, "decision_source": "adjudication" if identity in adjudications else "unflagged_review",
                               "review_evidence": {"primary": primary[identity], "secondary": secondary.get(identity),
                                                   "adjudication": adjudications.get(identity)}}
        if final["status"] not in {"accepted", "rejected"}:
            raise ValueError("Unresolved reference decision")
    return cases, decisions, {"export": export, "evidence_sha256": evidence,
                              "primary": len(primary), "secondary": len(secondary), "adjudications": len(adjudications)}


def jsonl_bytes(rows: list[dict]) -> bytes:
    return "".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n" for row in rows).encode("utf-8")


def write_new(path: Path, content: bytes) -> None:
    with path.open("xb") as handle:
        handle.write(content)


def freeze(review_dir: Path, output_dir: Path, selection_path: Path = DEFAULT_SELECTION, *, root: Path = ROOT) -> dict:
    root, review_dir, output_dir, selection_path = (Path(p).resolve() for p in (root, review_dir, output_dir, selection_path))
    if any(not p.is_relative_to(root) or p == root for p in (review_dir, output_dir, selection_path)):
        raise ValueError("Inputs and retained outputs must stay under the repository")
    if output_dir.is_relative_to(review_dir) or review_dir.is_relative_to(output_dir):
        raise ValueError("Upload suite and private review directory must remain separate")
    decision_path = review_dir / FINAL_DECISIONS
    if output_dir.exists() or decision_path.exists():
        raise FileExistsError("Preserve the existing suite or final reference decisions; refusing overwrite")
    validate_selection(selection_path)  # Before opening any broader reference.
    cases, decisions, review = load_reviews(review_dir, root)
    excluded, fingerprints, exclusion_evidence = verify_exclusions(root, review["export"])
    seen_ids, seen_fingerprints, case_ids = set(), set(), set()
    questions, references = [], []
    for row in cases:
        identity, fingerprint = problem_id(row["problem"]), lexical_fingerprint(row["problem"])
        if identity in excluded or fingerprint in fingerprints:
            raise ValueError("A reviewed candidate overlaps retained training, evaluation, or formal controls")
        if identity in seen_ids or fingerprint in seen_fingerprints:
            raise ValueError("Duplicate normalized or lexical reference across packets")
        seen_ids.add(identity)
        seen_fingerprints.add(fingerprint)
        final = decisions[row["id"]]
        if final["status"] != "accepted":
            continue
        case_id = "math500-" + identity[:16]
        if case_id in case_ids:
            raise ValueError("Truncated public case identity collision")
        case_ids.add(case_id)
        questions.append({"id": case_id, "problem": row["problem"], "type": "exact_answer", "topic": row["subject"],
                          "difficulty": row["level"], "problem_sha256": row["problem_sha256"], "source_id": row["unique_id"]})
        references.append({"id": case_id, "answer": row["answer"], "solution": row["solution"],
                           "reference_status": "assistant_reviewed_not_formally_verified", "review_rationale": final["rationale"],
                           "source_id": row["unique_id"]})
    if not 1 <= len(questions) <= 192:
        raise ValueError("No accepted references to freeze")
    payloads = {"questions.jsonl": jsonl_bytes(questions), "references.jsonl": jsonl_bytes(references)}
    decision_bytes = jsonl_bytes([decisions[row["id"]] for row in cases])
    manifest = {
        "report": "005", "status": "frozen_before_report005_generation",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "counts": {"questions": len(questions),
                   "by_topic": dict(sorted(Counter(q["topic"] for q in questions).items())),
                   "by_difficulty": dict(sorted(Counter(str(q["difficulty"]) for q in questions).items())),
                   "harder_level4_5": sum(q["difficulty"] >= 4 for q in questions)},
        "files": {name: {"sha256": digest(content), "bytes": len(content), "rows": len(questions)} for name, content in payloads.items()},
        "review": {"unresolved": 0, "primary": review["primary"], "secondary": review["secondary"],
                   "adjudications": review["adjudications"], "final_status_counts": dict(Counter(r["status"] for r in decisions.values())),
                   "evidence_sha256": review["evidence_sha256"], "final_reference_decisions_sha256": digest(decision_bytes),
                   "scope": "Assistant reference review, not human or formal certification; detailed decisions remain local."},
        "development_selection_sha256": DEVELOPMENT_SELECTION_SHA256,
        "selection": {"selected_variant": "lr1e-4-step14", "checkpoint_identity": CHECKPOINT},
        "protocol": {"variants": ["base", "candidate"], "generation": GENERATION,
                     "baseline_runtime": {"torch": "2.11.0+cu130", "cuda": "13.0"},
                     "expected_generations": 2 * len(questions), "training": False, "automatic_promotion": False,
                     "selection_rule": "Every final-accepted candidate; no post-generation filtering or reselection.",
                     "grading": {"primary": "Every full response, with model identity hidden.",
                                 "answer_and_complete_solution_separate": True,
                                 "complete_solution": "A complete valid argument for the requested conclusion, including necessary domain, existence and case coverage; a correct answer alone is insufficient.",
                                 "denominator": "All accepted questions for each variant; missing/unassessable answers and unsuccessful responses earn zero credit and remain in the denominator.",
                                 "secondary": "All level-4/5 responses and all primary flags, plus a deterministic 10 percent sample (rounded up) of other responses, selected before identity joining.",
                                 "secondary_sample_seed": "report005-response-secondary-v1",
                                 "adjudication": "Third review resolves correctness disagreements; freeze anonymous grades before joining model identities.",
                                 "automation": "Automatic answer matches are diagnostic only, never complete-reasoning grades.",
                                 "certification": "Assistant review, not human or Lean certification."},
                     "reporting": "Separate from Report 004; automatic answer matches do not establish correct reasoning."},
        "source": {"dataset": "openai/prm800k MATH-500 test", "revision": MATH_REVISION,
                   "candidate_source_sha256": SOURCE_SHA256, "review_export_sha256": EXPORT_SHA256},
        "exclusion_evidence": exclusion_evidence,
        "limitations": ["Exact normalization and conservative lexical comparisons do not exclude every semantic paraphrase or pretraining overlap.",
                        "Conservative reference filtering also excludes correct-answer references with transcription errors, missing assumptions or incomplete arguments; this selected suite is not the full MATH-500 benchmark.",
                        "No source problem, answer, or solution has been repaired or rewritten."],
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
    # Validation above is read-only. Exclusive creates preserve existing evidence;
    # writing the manifest last prevents a partial write from looking frozen.
    output_dir.mkdir(parents=True, exist_ok=False)
    for name, content in payloads.items():
        write_new(output_dir / name, content)
    write_new(decision_path, decision_bytes)
    write_new(output_dir / "manifest.json", manifest_bytes)
    return {"status": manifest["status"], "questions": len(questions), "generations": 2 * len(questions),
            "reviewed_candidates": len(cases), "rejected": len(cases) - len(questions),
            "manifest_sha256": digest(manifest_bytes), "output_dir": str(output_dir)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review-dir", type=Path, default=DEFAULT_REVIEW_DIR)
    parser.add_argument("--selection", type=Path, default=DEFAULT_SELECTION)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(freeze(args.review_dir, args.output_dir, args.selection), indent=2))


if __name__ == "__main__":
    main()
