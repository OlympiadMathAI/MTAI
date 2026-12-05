"""Freeze assistant-reviewed pilot data; never train or download a model.

The retained review decisions are required inputs, not automatic quality labels.
The locked test is written separately and is never included in the hosted bundle.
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
from prepare_data import file_sha256, problem_id
from solver_prompt import format_messages
from train import read_training_splits
from scripts.prepare_report002 import exclusion_ids, source_files, REVISION as MATH_REVISION

MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"
NUMINA_REVISION = "1b05109f9e5c1ad06c0663519502416c30b300f8"
TRAIN_SOURCE = ROOT / "data/math-run-002-20261202/train.jsonl"
TRAIN_SHA256 = "630a741eff6323c8d67362a2a8aa151f989e8d2103718a9ca63dd2b349748546"
PREP = ROOT / "outputs/pilot003-preparation-20261205"
OUTPUT = ROOT / "data/pilot-003-20261205"
LOCKED = ROOT / "data/evaluation/pilot-003-locked-20261205"
SEED = "pilot003-train-v1"
CONTEXT = re.compile(r"\[asy\]|diagram|figure|as shown|shown below|illustrat|\\includegraphics|!\[", re.I)
RATIONAL = re.compile(r"^-?\d+$|^-?\\(?:d?frac)\{[-+]?\d+\}\{\d+\}$|^-?\d+/\d+$")
UPLOADED_NAMES = (
    "train.jsonl", "validation.jsonl", "dev-questions.jsonl", "dev-references.jsonl",
    "manifest.json", "exclusions.sha256.txt", "training-review.jsonl",
)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def text_hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def encode_example(row: dict, tokenizer, max_length: int) -> dict | None:
    """Explicit list return supports both Transformers 4 and 5 defaults."""
    prefix = tokenizer.apply_chat_template(format_messages(row["problem"]), tokenize=True,
                                           add_generation_prompt=True, return_dict=False)
    full = tokenizer.apply_chat_template(format_messages(row["problem"], row["solution"]), tokenize=True,
                                         add_generation_prompt=False, return_dict=False)
    if full[:len(prefix)] != prefix or len(full) <= len(prefix):
        raise ValueError("Chat template does not preserve the assistant-prefix boundary")
    if len(full) > max_length:
        return None
    return {"input_ids": full, "labels": [-100] * len(prefix) + full[len(prefix):]}


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> dict:
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    return {"sha256": file_sha256(path), "rows": len(rows), "bytes": path.stat().st_size}


def candidate_pools() -> tuple[list[dict], list[dict], set[str], list[dict]]:
    if file_sha256(TRAIN_SOURCE) != TRAIN_SHA256:
        raise ValueError("Pinned Run 002 training pool differs; preserve it and investigate.")
    training = [row for row in read_jsonl(TRAIN_SOURCE)
                if 150 <= len(row["solution"]) <= 600 and len(row["problem"]) < 650
                and not CONTEXT.search(row["problem"])
                and not re.search(r"prove|show that|which.*following|A\.|\\textbf\{\(A\)|\\mathrm\{A\}", row["problem"], re.I)
                and row["source"] in ("cn_k12", "orca_math", "cn_contest", "amc_aime")]
    training.sort(key=lambda row: text_hash(SEED + "\n" + row["id"]))
    cache = ROOT / ".cache/report002-prm800k"
    source_files(cache)
    excluded, evidence = exclusion_ids(ROOT)
    report002 = ROOT / "data/evaluation/report-002-20261202/questions.jsonl"
    excluded.update(problem_id(row["problem"]) for row in read_jsonl(report002))
    evidence.append({"path": report002.relative_to(ROOT).as_posix(), "sha256": file_sha256(report002)})
    eligible = [row for row in read_jsonl(cache / "test.jsonl")
                if problem_id(row["problem"]) not in excluded and not CONTEXT.search(row["problem"])
                and RATIONAL.fullmatch(row["answer"]) and len(row["problem"]) < 1300
                and len(row["solution"]) < 3000]
    eligible.sort(key=lambda row: text_hash("pilot003-dev-v1\n" + problem_id(row["problem"])))
    by_topic = {}
    for row in eligible:
        by_topic.setdefault(row["subject"], []).append(row)
    math_rows = []
    while any(by_topic.values()):
        for topic in sorted(by_topic):
            if by_topic[topic]:
                math_rows.append(by_topic[topic].pop(0))
    return training, math_rows, excluded, evidence


def bind_review(review: dict, row: dict, identity: str) -> None:
    if review.get("id", review.get("unique_id")) != identity:
        raise ValueError("Reviewed source identity differs")
    if review.get("problem_sha256") != text_hash(row["problem"]) or review.get("solution_sha256") != text_hash(row["solution"]):
        raise ValueError("Reviewed problem/solution bytes differ")
    if not isinstance(review.get("rationale"), str) or len(review["rationale"].strip()) < 5:
        raise ValueError("Missing individual mathematical review rationale")


def cases(rows: list[dict], reviews: dict[str, dict]) -> tuple[list[dict], list[dict]]:
    questions, references = [], []
    for row in rows:
        identity = problem_id(row["problem"])
        case_id = "math500-" + identity[:16]
        review = reviews[row["unique_id"]]
        questions.append({"id": case_id, "problem": row["problem"], "type": "exact_answer",
                          "topic": row["subject"], "difficulty": row["level"],
                          "problem_sha256": identity, "source_id": row["unique_id"]})
        references.append({"id": case_id, "answer": row["answer"], "solution": row["solution"],
                           "reference_status": "assistant_reviewed_not_formally_verified",
                           "review_rationale": review["rationale"], "source_id": row["unique_id"]})
    return questions, references


def prepare(output: Path = OUTPUT, locked: Path = LOCKED, count: int = 160) -> dict:
    for path in (output, locked):
        if path.exists() and any(path.iterdir()):
            raise FileExistsError(f"Refusing to overwrite frozen data: {path}")
    if count < 64 or count > 160:
        raise ValueError("Pilot size must be between 64 and 160 reviewed training-side rows")
    training_pool, math_pool, excluded, exclusion_sources = candidate_pools()
    primary_path = PREP / "training-review-working.jsonl"
    primary = read_jsonl(primary_path)
    if len({review["candidate_index"] for review in primary}) != len(primary):
        raise ValueError("Duplicate training review")
    second_path = PREP / "training-second-review.jsonl"
    secondary = read_jsonl(second_path) if second_path.exists() else []
    rejected_by_second = {review["candidate_index"] for review in secondary if review["status"] in ("reject", "rejected")}
    for review in secondary:
        row = training_pool[review["candidate_index"]]
        if review["id"] != row["id"] or review["solution_sha256"] != text_hash(row["solution"]):
            raise ValueError("Independent review refers to another normalized problem or solution")
    accepted = []
    for review in sorted(primary, key=lambda item: item["candidate_index"]):
        row = training_pool[review["candidate_index"]]
        bind_review(review, row, row["id"])
        if review["status"] == "accepted" and review["candidate_index"] not in rejected_by_second:
            accepted.append((row, review))
    if len(accepted) < count:
        raise ValueError("Not enough explicitly accepted training examples")
    selected = accepted[:count]
    selected.sort(key=lambda pair: text_hash("pilot003-soup-order-v1\n" + pair[0]["id"]))
    development_review_path = PREP / "dev-review.jsonl"
    locked_review_path = PREP / "locked-test-review.jsonl"
    review_sets, math_sets = [], []
    for path, required in ((development_review_path, 24), (locked_review_path, 32)):
        review_map, kept = {}, []
        for review in read_jsonl(path):
            row = math_pool[review["candidate_index"]]
            bind_review(review, row, row["unique_id"])
            if review["status"] == "accepted":
                if row["unique_id"] in review_map:
                    raise ValueError("Duplicate math review")
                kept.append(row)
                review_map[row["unique_id"]] = review
        if len(kept) != required:
            raise ValueError(f"Expected {required} reviewed math cases: {path}")
        review_sets.append(review_map)
        math_sets.append(kept)
    development, test = math_sets
    if any(problem_id(row["problem"]) in excluded for row in development + test):
        raise ValueError("Evaluation question overlaps prior training/evaluation")
    all_ids = [row["id"] for row, _ in selected] + [problem_id(row["problem"]) for row in development + test]
    if len(all_ids) != len(set(all_ids)):
        raise ValueError("Question overlap within or between pilot splits")
    report002_ids = {problem_id(row["problem"]) for row in read_jsonl(ROOT / "data/evaluation/report-002-20261202/questions.jsonl")}
    prior_ids = set((ROOT / "data/math-run-002-20261202/exclusions.sha256.txt").read_text(encoding="ascii").splitlines())
    forbidden_training = prior_ids | report002_ids | {problem_id(row["problem"]) for row in development + test}
    if any(row["id"] in forbidden_training for row, _ in selected):
        raise ValueError("Forbidden training question selected")
    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, local_files_only=True, trust_remote_code=False)
    train_rows, train_reviews = [], []
    mask_checks = []
    for original, review in selected:
        row = dict(original)
        encoded = encode_example(row, tokenizer, 2048)
        if encoded is None:
            raise ValueError("Reviewed full conversation exceeds training budget; no truncation allowed")
        row["token_count"] = len(encoded["input_ids"])
        row["quality_review"] = "assistant_reviewed_not_formally_verified"
        train_rows.append(row)
        train_reviews.append({**review, "problem_sha256": text_hash(row["problem"]),
                              "normalized_problem_sha256": row["id"],
                              "solution_sha256": text_hash(row["solution"])})
        mask_checks.append({"id": row["id"], "tokens": row["token_count"],
                            "masked_prompt_tokens": sum(token == -100 for token in encoded["labels"]),
                            "assistant_tokens": sum(token != -100 for token in encoded["labels"])})
    validation_rows = []
    for row in development:
        converted = {"id": problem_id(row["problem"]), "problem": row["problem"], "solution": row["solution"],
                     "source": "openai/prm800k MATH-500 test", "source_id": row["unique_id"]}
        encoded = encode_example(converted, tokenizer, 2048)
        if encoded is None:
            raise ValueError("External validation reference exceeds full-chat budget")
        converted["token_count"] = len(encoded["input_ids"])
        validation_rows.append(converted)
    output.mkdir(parents=True, exist_ok=True)
    locked.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, rows in (("train.jsonl", train_rows), ("validation.jsonl", validation_rows),
                       ("training-review.jsonl", train_reviews)):
        files[name] = write_jsonl(output / name, rows)
    dev_questions, dev_references = cases(development, review_sets[0])
    for name, rows in (("dev-questions.jsonl", dev_questions), ("dev-references.jsonl", dev_references)):
        files[name] = write_jsonl(output / name, rows)
    (output / "exclusions.sha256.txt").write_text("\n".join(sorted(forbidden_training)) + "\n", encoding="ascii")
    files["exclusions.sha256.txt"] = {"sha256": file_sha256(output / "exclusions.sha256.txt"), "rows": len(forbidden_training)}
    test_questions, test_references = cases(test, review_sets[1])
    test_files = {"questions.jsonl": write_jsonl(locked / "questions.jsonl", test_questions),
                  "references.jsonl": write_jsonl(locked / "references.jsonl", test_references)}
    write_json(locked / "manifest.json", {"status": "locked_before_pilot_generation", "purpose": "Final comparison only after checkpoint selection; do not upload to pilot runtime",
                                         "counts": {"questions": 32}, "files": test_files,
                                         "review_sha256": file_sha256(locked_review_path)})
    optimizer_count = int(len(train_rows) * 0.9)
    manifest = {
        "experiment": "pilot-003", "status": "reviewed_and_frozen", "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "model": MODEL, "model_revision": REVISION, "max_length": 2048,
        "tokenizer": {"model": MODEL, "revision": REVISION, "max_length": 2048,
                      "chat_template_sha256": text_hash(tokenizer.chat_template)},
        "origin": {"dataset": "project-numina/NuminaMath-1.5", "resolved_revision": NUMINA_REVISION,
                   "declared_license": "apache-2.0", "source_file": TRAIN_SOURCE.relative_to(ROOT).as_posix(), "source_sha256": TRAIN_SHA256},
        "evaluation_origin": {"dataset": "openai/prm800k MATH-500 test", "revision": MATH_REVISION,
                              "declared_license": "MIT", "source_sha256": file_sha256(ROOT / ".cache/report002-prm800k/test.jsonl")},
        "counts": {"external_train": len(train_rows), "optimizer_train": optimizer_count,
                   "internal_validation": len(train_rows) - optimizer_count, "development": 24,
                   "external_validation": 24, "locked_test": 32},
        "review_counts": {"training": len(train_reviews), "development": 24, "locked_test": 32,
                          "training_candidates_reviewed": len(primary), "training_candidates_accepted": len(accepted),
                          "training_secondary_candidates": len(secondary)},
        "optimizer_ids": [row["id"] for row in train_rows[:optimizer_count]],
        "internal_validation_ids": [row["id"] for row in train_rows[optimizer_count:]],
        "training_by_source": dict(Counter(row["source"] for row in train_rows)),
        "training_by_question_type": dict(Counter(row.get("question_type", "unknown") for row in train_rows)),
        "development_by_topic": dict(Counter(row["subject"] for row in development)),
        "development_by_difficulty": dict(Counter(str(row["level"]) for row in development)),
        "files": files, "upload_allowlist": list(UPLOADED_NAMES),
        "review_inputs": {str(path.relative_to(ROOT)): file_sha256(path) for path in (primary_path, development_review_path, locked_review_path)},
        "known_exclusion_sources": exclusion_sources,
        "locked_test_manifest_sha256": file_sha256(locked / "manifest.json"),
        "validation_policy": "Soup's final10% of deterministically shuffled training-side rows is internal token-loss validation. validation.jsonl and dev questions are external mathematical development only; never optimizer inputs. Locked test remains local.",
        "length_policy": "Complete chat-template tokenization; reject overlength, never truncate.",
        "limitations": ["Assistant mathematical reviews can miss errors; no human or Lean certification.",
                        "This tractable short-solution pilot is not a representative olympiad curriculum; training intentionally reuses selected Run002 examples with fresh base initialization.",
                        "Multiple-choice training and numeric-only development styles differ; data is fixed across learning-rate arms.",
                        "Normalized exact exclusions do not rule out semantic paraphrases or public benchmark pretraining overlap.",
                        "Development scores tune checkpoint selection; only a later locked-test comparison measures held-out pilot performance."]}
    write_json(output / "manifest.json", manifest)
    read_training_splits(output)
    write_json(PREP / "preparation-verification.json", {"status": "PASS", "training_rows": len(train_rows), "development_rows": 24,
                                                       "locked_test_rows": 32, "unique_normalized_ids": len(all_ids),
                                                       "training_mask_checks": mask_checks,
                                                       "manifest_sha256": file_sha256(output / "manifest.json")})
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--locked-test-output", type=Path, default=LOCKED)
    parser.add_argument("--count", type=int, default=160)
    args = parser.parse_args()
    result = prepare(args.output, args.locked_test_output, args.count)
    print(json.dumps({"status": result["status"], "counts": result["counts"], "output": str(args.output)}))
