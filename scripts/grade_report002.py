"""Export blinded review rows or summarize Report 002 without invented grades.

Reference answers support conservative matching only. Full solutions and proofs
need independent review; this command never treats Lean checks as English grades.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import random
import secrets
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai.evaluation import (automatic_answer, grade_summary, load_run, object_hash,
                             read_jsonl, save_json, sha256)


def export_review(suite_dir: Path, run_dir: Path, output: Path) -> dict:
    manifest, questions, records, references = load_run(run_dir, suite_dir)
    if output.exists() and any(output.iterdir()):
        raise ValueError("Review export requires an empty directory; never overwrite existing grades")
    output.mkdir(parents=True, exist_ok=True)
    by_id = {q["id"]: q for q in questions}
    rows, mapping = [], {}
    for record in records:
        if record["status"] != "generated":
            continue
        review_id = secrets.token_hex(12)
        question = by_id[record["case_id"]]
        reference = references[question["id"]]
        mapping[review_id] = {"case_id": question["id"], "variant": record["variant"],
                              "record_sha256": record["record_sha256"]}
        rows.append({"review_id": review_id, "case_id": question["id"],
            "problem": question["problem"], "type": question["type"], "response": record["response"],
            "end_condition": record["end_condition"], "reference_answer": reference["answer"],
            "reference_solution": reference["solution"], "rubric": reference.get("scoring_rubric"),
            "grade": {"answer": None if question["type"] == "proof" else "pending",
                      "solution": "pending", "proof": "pending" if question["type"] == "proof" else "not_applicable",
                      "rationale": ""}})
    random.SystemRandom().shuffle(rows)
    packet_path = output / "review.jsonl"
    packet_path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    save_json(output / "identity-map.json", mapping)
    metadata = {"schema_version": 1, "run_manifest_sha256": sha256(run_dir / "run-manifest.json"),
                "generations_sha256": sha256(run_dir / "generations.jsonl") if records else None,
                "suite_manifest_sha256": manifest["suite_manifest_sha256"],
                "identity_map_sha256": sha256(output / "identity-map.json"),
                "review_rows": len(rows), "initial_review_sha256": sha256(packet_path),
                "blindness": "Variant names are withheld from review.jsonl; keep identity-map.json away from the reviewer. This is presentation blinding, not a cryptographic protocol.",
                "instructions": "Edit only grade fields in review.jsonl. Answer: correct/incorrect/unassessable (null for proof). Solution: correct/incorrect/incomplete/unassessable. Proof: valid/invalid/incomplete/unassessable, or not_applicable for answer cases. Supply a rationale. Do not infer grades from model confidence or Lean status."}
    save_json(output / "review-manifest.json", metadata)
    return metadata


def load_manual(packet: Path, run_dir: Path, questions: list[dict], records: list[dict], references: dict) -> dict:
    metadata = json.loads((packet / "review-manifest.json").read_text(encoding="utf-8"))
    if metadata["run_manifest_sha256"] != sha256(run_dir / "run-manifest.json"):
        raise ValueError("Review packet belongs to different settings")
    if metadata["identity_map_sha256"] != sha256(packet / "identity-map.json"):
        raise ValueError("Review identity mapping changed")
    mapping = json.loads((packet / "identity-map.json").read_text(encoding="utf-8"))
    rows = read_jsonl(packet / "review.jsonl")
    by_id = {q["id"]: q for q in questions}
    generations = {(r["case_id"], r["variant"]): r for r in records}
    manual, seen = {}, set()
    for row in rows:
        review_id = row.get("review_id")
        if review_id not in mapping or review_id in seen:
            raise ValueError("Duplicate or unknown review identity")
        seen.add(review_id)
        identity = mapping[review_id]
        key = (identity["case_id"], identity["variant"])
        if key in manual:
            raise ValueError("Two review rows refer to the same generation")
        generation = generations.get(key)
        question = by_id.get(identity["case_id"])
        if generation is None or question is None or generation.get("record_sha256") != identity["record_sha256"]:
            raise ValueError("Review response differs from retained generation")
        reference = references[question["id"]]
        frozen = {"case_id": question["id"], "problem": question["problem"], "type": question["type"],
                  "response": generation["response"], "end_condition": generation["end_condition"],
                  "reference_answer": reference["answer"], "reference_solution": reference["solution"],
                  "rubric": reference.get("scoring_rubric")}
        if any(row.get(name) != value for name, value in frozen.items()):
            raise ValueError("Only the grade fields may change in a review packet")
        grade = row.get("grade")
        if not isinstance(grade, dict):
            raise ValueError("Missing review grade object")
        if grade.get("solution") == "pending" or grade.get("answer") == "pending" or grade.get("proof") == "pending":
            continue
        manual[key] = grade
    if seen != set(mapping):
        raise ValueError("Review rows are missing; retain pending rows instead of deleting them")
    return manual


def summarize(suite_dir: Path, run_dir: Path, output: Path, packet: Path | None = None) -> dict:
    manifest, questions, records, references = load_run(run_dir, suite_dir)
    manual = load_manual(packet, run_dir, questions, records, references) if packet else {}
    summary = grade_summary(questions, records, references, manual)
    summary.update(run_manifest_sha256=sha256(run_dir / "run-manifest.json"),
                   generations_sha256=sha256(run_dir / "generations.jsonl") if records else None,
                   suite_manifest_sha256=manifest["suite_manifest_sha256"],
                   grader_source_sha256={"script": sha256(Path(__file__)), "module": sha256(ROOT / "mtai/evaluation.py")},
                   review_sha256=sha256(packet / "review.jsonl") if packet else None,
                   limitations=["Automatic matching checks a final answer only, never the reasoning.",
                                "Differing symbolic expressions and ambiguous/truncated outputs require review.",
                                "Proof grades are manual assessments of English proofs; Lean status is not imported.",
                                "Missing, failed, or unassessable cases remain in the frozen denominator.",
                                "No completed accuracy is reported before all corresponding attempts are graded or recorded as failures."])
    save_json(output, summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("export", "summarize"))
    parser.add_argument("--suite", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--review-packet", type=Path)
    args = parser.parse_args()
    if args.mode == "export":
        if args.review_packet:
            parser.error("--review-packet applies only to summarize")
        result = export_review(args.suite, args.run, args.output)
    else:
        result = summarize(args.suite, args.run, args.output, args.review_packet)
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
