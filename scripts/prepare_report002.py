"""Freeze Report 002 questions and separate references before model generation.

Uses the official PRM800K MATH-500 test split, never its training split. The
public benchmark can have appeared in model pretraining; this script excludes
known normalized exact fine-tuning matches, not every semantic paraphrase.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from prepare_data import file_sha256, problem_id

REVISION = "7ecc794703b2877f63226f2477a49b34f9b25163"
SOURCE_PATH = "prm800k/math_splits/test.jsonl"
SOURCE_SHA256 = "35dc41080a3680858b27fa7e0533d2d547825316fc5dafe5d316f4ccc5a06132"
SOURCE_BYTES = 446564
LICENSE_SHA256 = "22d61a2226e035da51c56149c3358c36d1f61716435866bc6e6fe0e54c7270db"
README_SHA256 = "a721d8d35cd77c128352acb3378dd32c223a41b5d0f6ca2e8b85fb4bfe88b5fe"
LFS_SHA256 = "bf4bf2b73edea199aed01c5b3bdc90404d7f2419daf6931fc9a79622fcbf0cf2"
REVIEWED_PROOF_SOURCE_SHA256 = "6e7de04a3349d4d42015fd3b01b9d114cd82f4a517d6fd559e1454861cda7196"
SEED = "mtai-report002-20261202-v1"
SUBJECTS = (
    "Algebra", "Counting & Probability", "Geometry", "Intermediate Algebra",
    "Number Theory", "Prealgebra", "Precalculus",
)
CONTEXT_PATTERN = re.compile(
    r"\[asy\]|!\[|<img\b|\\includegraphics\b|\bdiagram\b|\bfigure\b", re.IGNORECASE,
)
EXCLUSION_FILES = (
    "outputs/kaggle-run-20261123/extracted/data/math/train.jsonl",
    "outputs/kaggle-run-20261123/extracted/data/math/validation.jsonl",
    "data/math-run-002-20261202/train.jsonl",
    "data/math-run-002-20261202/validation.jsonl",
    "reports/report-001-2026-11-30/problems.json",
)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def source_files(cache: Path, *, download: bool = False) -> dict:
    """Verify each immutable source, fetching only explicitly requested misses."""
    raw = f"https://raw.githubusercontent.com/openai/prm800k/{REVISION}"
    files = {
        "test.jsonl": (f"https://media.githubusercontent.com/media/openai/prm800k/{REVISION}/{SOURCE_PATH}", SOURCE_SHA256),
        "test.lfs": (f"{raw}/{SOURCE_PATH}", LFS_SHA256),
        "LICENSE": (f"{raw}/LICENSE", LICENSE_SHA256),
        "README.md": (f"{raw}/README.md", README_SHA256),
    }
    cache.mkdir(parents=True, exist_ok=True)
    evidence = {}
    for name, (url, expected) in files.items():
        path = cache / name
        if not path.exists():
            if not download:
                raise FileNotFoundError(f"Missing pinned source {path}; use --download once.")
            with urllib.request.urlopen(url, timeout=60) as response:
                content = response.read(2_000_001)
            if len(content) > 2_000_000 or hashlib.sha256(content).hexdigest() != expected:
                raise ValueError(f"Pinned source checksum or size mismatch: {name}")
            path.write_bytes(content)
        if file_sha256(path) != expected:
            raise ValueError(f"Existing pinned source differs: {name}; preserve and investigate it.")
        evidence[name] = {"url": url, "sha256": expected, "bytes": path.stat().st_size}
    if (cache / "test.jsonl").stat().st_size != SOURCE_BYTES:
        raise ValueError("Unexpected source data size")
    pointer = (cache / "test.lfs").read_text(encoding="utf-8")
    if f"oid sha256:{SOURCE_SHA256}\n" not in pointer or f"size {SOURCE_BYTES}\n" not in pointer:
        raise ValueError("Official LFS pointer does not identify the pinned dataset")
    return evidence


def exclusion_ids(root: Path = ROOT) -> tuple[set[str], list[dict]]:
    excluded, evidence = set(), []
    for name in EXCLUSION_FILES:
        path = root / name
        if path.suffix == ".jsonl":
            rows = read_jsonl(path)
        else:
            rows = json.loads(path.read_text(encoding="utf-8-sig"))["problems"]
        for row in rows:
            text = row.get("problem")
            if not isinstance(text, str) or not text.strip():
                raise ValueError(f"Missing exclusion question: {name}")
            excluded.add(problem_id(text))
        evidence.append({"path": name, "sha256": file_sha256(path), "rows": len(rows)})
    prior_exclusions = root / "data/math-run-002-20261202/exclusions.sha256.txt"
    extra = prior_exclusions.read_text(encoding="ascii").splitlines()
    if any(not re.fullmatch(r"[0-9a-f]{64}", identity) for identity in extra):
        raise ValueError("Malformed recorded Run 002 exclusion ID")
    excluded.update(extra)
    evidence.append({"path": prior_exclusions.relative_to(root).as_posix(),
                     "sha256": file_sha256(prior_exclusions), "rows": len(extra)})
    return excluded, evidence


def select_math(rows: list[dict], excluded: set[str], *, per_subject: int = 20) -> tuple[list[dict], dict]:
    """Select by a frozen hash order, without looking at any model predictions."""
    if per_subject < 1:
        raise ValueError("per_subject must be positive")
    pools = defaultdict(list)
    counts = Counter()
    seen_ids, seen_questions = set(), set()
    for row in rows:
        for field in ("problem", "solution", "answer", "unique_id"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"Source row is missing {field}")
        if row.get("subject") not in SUBJECTS or type(row.get("level")) is not int or not 1 <= row["level"] <= 5:
            raise ValueError("Unrecognized source topic or difficulty")
        identity = problem_id(row["problem"])
        if row["unique_id"] in seen_ids or identity in seen_questions:
            raise ValueError("Source contains duplicate IDs or normalized questions")
        seen_ids.add(row["unique_id"])
        seen_questions.add(identity)
        counts["source_rows"] += 1
        if identity in excluded:
            counts["known_exact_overlap"] += 1
            continue
        if row["level"] < 3:
            counts["difficulty_below_3"] += 1
            continue
        if CONTEXT_PATTERN.search(row["problem"]):
            counts["image_or_figure_context"] += 1
            continue
        order = hashlib.sha256((SEED + "\n" + identity).encode()).hexdigest()
        pools[row["subject"]].append((order, row))
    selected = []
    for subject in SUBJECTS:
        if len(pools[subject]) < per_subject:
            raise ValueError(f"Insufficient eligible {subject} rows; refusing to relax the frozen rule")
        selected.extend(row for _, row in sorted(pools[subject])[:per_subject])
    selected.sort(key=lambda row: hashlib.sha256((SEED + "-order\n" + problem_id(row["problem"])).encode()).hexdigest())
    return selected, {"filtered_counts": dict(counts),
                      "eligible_by_topic": {subject: len(pools[subject]) for subject in SUBJECTS},
                      "selected_by_topic": dict(Counter(row["subject"] for row in selected)),
                      "selected_by_difficulty": dict(Counter(str(row["level"]) for row in selected))}


def separate_cases(math_rows: list[dict], proof_rows: list[dict], excluded: set[str]) -> tuple[list[dict], list[dict]]:
    questions, references = [], []
    for row in math_rows:
        identity = problem_id(row["problem"])
        case_id = "math500-" + identity[:16]
        questions.append({"id": case_id, "problem": row["problem"], "topic": row["subject"],
                          "difficulty": row["level"], "type": "exact_answer",
                          "source_id": row["unique_id"], "problem_sha256": identity})
        references.append({"id": case_id, "answer": row["answer"], "solution": row["solution"],
                           "source": {"dataset": "openai/prm800k MATH-500 test", "revision": REVISION,
                                      "path": SOURCE_PATH, "original_id": row["unique_id"]},
                           "reference_status": "upstream_reference_not_independently_verified",
                           "scoring_rubric": ["Score final answer separately from mathematical reasoning.",
                                              "A correct answer with an invalid or missing derivation is not a complete solution.",
                                              "Accept equivalent valid derivations; record ambiguity or reference errors for adjudication."]})
    for row in proof_rows:
        for field in ("id", "problem", "topic", "reference_solution"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"Proof case missing {field}")
        if row.get("type", "proof") != "proof":
            raise ValueError("Locally authored extra cases must be proof problems")
        identity = problem_id(row["problem"])
        questions.append({"id": row["id"], "problem": row["problem"], "topic": row["topic"],
                          "difficulty": row.get("difficulty", "unrated"), "type": "proof",
                          "source_id": row["id"], "problem_sha256": identity})
        references.append({"id": row["id"], "answer": row.get("expected_answer"),
                           "solution": row["reference_solution"],
                           "source": row.get("origin", {"kind": "locally_authored_proof_case"}),
                           "reference_status": row.get("reference_status", "assistant_authored_requires_independent_review"),
                           "scoring_rubric": row.get("grading_rubric", ["Require a complete valid proof; correct assertions alone receive no proof credit."])})
    ids, hashes = set(), set()
    for question in questions:
        if question["id"] in ids or question["problem_sha256"] in hashes:
            raise ValueError("Duplicate case ID or normalized question across the combined suite")
        if question["problem_sha256"] in excluded:
            raise ValueError("Evaluation question overlaps a prior selected/training/report question")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", question["id"]):
            raise ValueError("Case IDs must be portable letters, digits, underscores, or hyphens")
        ids.add(question["id"])
        hashes.add(question["problem_sha256"])
    return questions, references


def write_jsonl(path: Path, rows: list[dict]) -> dict:
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8", newline="\n")
    return {"sha256": file_sha256(path), "bytes": path.stat().st_size, "rows": len(rows)}


def proof_review(source_sha256: str, proof_rows: list[dict]) -> dict:
    reviewed = source_sha256 == REVIEWED_PROOF_SOURCE_SHA256
    return {
        "source_sha256": source_sha256,
        "status": "independently_assistant_reviewed_not_formally_verified" if reviewed else "review_required_for_changed_source",
        "date": "2026-12-02" if reviewed else None,
        "reviewed_case_ids": [row["id"] for row in proof_rows] if reviewed else [],
        "findings": "All20reference arguments reviewed; no substantive mathematical error found." if reviewed else None,
        "scope": "Independent second assistant mathematical review of reference arguments, not model outputs, human grading, or Lean certification.",
    }


def prepare(output: Path, cache: Path, proof_cases: Path, *, download: bool = False) -> dict:
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("The suite is frozen; use a new output directory instead of overwriting it")
    provenance = source_files(cache, download=download)
    rows = read_jsonl(cache / "test.jsonl")
    if len(rows) != 500:
        raise ValueError("Expected exactly 500 official MATH test rows")
    excluded, exclusion_evidence = exclusion_ids()
    selected, selection = select_math(rows, excluded)
    proof_data = json.loads(proof_cases.read_text(encoding="utf-8-sig"))
    proof_rows = proof_data["problems"] if isinstance(proof_data, dict) else proof_data
    if len(proof_rows) != 20:
        raise ValueError("Report 002 requires exactly 20 locally authored proof cases")
    questions, references = separate_cases(selected, proof_rows, excluded)
    reference_review = proof_review(file_sha256(proof_cases), proof_rows)
    for reference in references:
        if reference["id"] in reference_review["reviewed_case_ids"]:
            reference["reference_status"] = reference_review["status"]
    output.mkdir(parents=True, exist_ok=True)
    files = {"questions.jsonl": write_jsonl(output / "questions.jsonl", questions),
             "references.jsonl": write_jsonl(output / "references.jsonl", references)}
    exclusion_path = output / "excluded-question-hashes.txt"
    exclusion_path.write_text("".join(identity + "\n" for identity in sorted(excluded)), encoding="ascii", newline="\n")
    files[exclusion_path.name] = {"sha256": file_sha256(exclusion_path), "bytes": exclusion_path.stat().st_size, "rows": len(excluded)}
    license_path = output / "UPSTREAM_LICENSE.txt"
    license_path.write_bytes((cache / "LICENSE").read_bytes())
    files[license_path.name] = {"sha256": file_sha256(license_path), "bytes": license_path.stat().st_size}
    review_path = output / "proof-reference-review.json"
    review_path.write_text(json.dumps(reference_review, indent=2) + "\n", encoding="utf-8", newline="\n")
    files[review_path.name] = {"sha256": file_sha256(review_path), "bytes": review_path.stat().st_size}
    manifest = {
        "schema_version": 1, "suite_id": "mtai-report002-20261202-v1", "status": "prepared_not_evaluated",
        "frozen_at_utc": datetime.now(timezone.utc).isoformat(), "files": files,
        "counts": {"total": len(questions), "by_type": dict(Counter(q["type"] for q in questions)),
                   "by_topic": dict(Counter(q["topic"] for q in questions))},
        "selection": {"seed": SEED, "math_rule": "20 per MATH subject; levels 3-5; text-only problem; lowest seeded normalized-question hashes",
                      "math_count": len(selected), "proof_count": len(proof_rows), **selection,
                      "proof_cases_source": proof_cases.relative_to(ROOT).as_posix() if proof_cases.is_relative_to(ROOT) else proof_cases.name,
                      "proof_cases_sha256": file_sha256(proof_cases)},
        "provenance": {"dataset": "openai/prm800k", "revision": REVISION, "split": "MATH-500 test",
                       "license_declared_by_source": "MIT", "source_files": provenance,
                       "upstream_math": "https://github.com/hendrycks/math",
                       "source_repository": "https://github.com/openai/prm800k"},
        "exclusions": {"unique_normalized_ids": len(excluded), "overlap_count": 0, "sources": exclusion_evidence,
                       "normalization": "NFKC and whitespace collapse; case-sensitive SHA256, matching prepare_data.problem_id"},
        "protocol": {"questions_only_to_generator": True, "references_never_to_generator": True,
                     "variants": ["base", "run001", "run002"], "sampling": "greedy; one first response per variant and case",
                     "answer_and_reasoning_separate": True, "proofs_require_complete_valid_argument": True,
                     "no_accuracy_claim_until_generations_and_grades_complete": True},
        "proof_reference_review": reference_review,
        "limitations": [
            "Public MATH problems may have appeared in base pretraining or other training data; this is not a contamination-free benchmark.",
            "Exact exclusions cover known local fine-tuning selections and Report001, not semantic paraphrases or unrecorded data.",
            "Balanced harder-subset results are not comparable to standard full MATH-500 benchmark scores.",
            "Upstream reference answers and solutions can contain errors; ambiguous cases require recorded adjudication, not silent deletion.",
            "Locally authored proof cases use assistant-written references and are not automatically Lean-verified.",
            "Any proof-case checks during preparation precede model generation; never revise questions based on model responses.",
            "Automatic answer agreement is not proof correctness; grade reasoning and complete proofs independently.",
        ],
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "data/evaluation/report-002-20261202")
    parser.add_argument("--cache", type=Path, default=ROOT / ".cache/report002-prm800k")
    parser.add_argument("--proof-cases", type=Path, default=ROOT / "evaluation/proof_cases_v1.json")
    parser.add_argument("--download", action="store_true", help="Fetch missing checksum-pinned public source files")
    args = parser.parse_args()
    manifest = prepare(args.output.resolve(), args.cache.resolve(), args.proof_cases.resolve(), download=args.download)
    print(json.dumps({"output": str(args.output), "counts": manifest["counts"], "files": manifest["files"]}, indent=2))


if __name__ == "__main__":
    main()
