"""Integrity and conservative grading helpers for the frozen Report 002 suite.

Only ``model_messages`` builds model input. Reference solutions belong to the
separate grading path and must never be added to that prompt.
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re

from solver_prompt import format_messages


VARIANTS = ("base", "run001", "run002")


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def object_hash(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def save_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                         encoding="utf-8")
    temporary.replace(path)


def read_jsonl(path: Path) -> list[dict]:
    result = []
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            raise ValueError(f"Blank JSONL row: {path.name}:{number}")
        try:
            item = json.loads(line)
        except ValueError as error:
            raise ValueError(f"Incomplete or invalid JSONL row: {path.name}:{number}") from error
        if not isinstance(item, dict):
            raise ValueError("Each JSONL row must be an object")
        result.append(item)
    return result


def load_suite(directory: Path, *, with_references: bool = False) -> tuple[dict, list[dict], dict]:
    """Verify frozen bytes and load question fields, optionally grading references."""
    manifest_path = directory / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1 or not isinstance(manifest.get("suite_id"), str):
        raise ValueError("Unsupported suite manifest")
    if not {"questions.jsonl", "references.jsonl"} <= set(manifest.get("files", {})):
        raise ValueError("Suite manifest is missing required files")
    for name, info in manifest["files"].items():
        if Path(name).name != name:
            raise ValueError("Suite files must be direct children of the frozen directory")
        path = directory / name
        if sha256(path) != info["sha256"] or path.stat().st_size != info["bytes"]:
            raise ValueError(f"Frozen suite checksum differs: {name}")
    questions = read_jsonl(directory / "questions.jsonl")
    if not questions or len(questions) != manifest["files"]["questions.jsonl"]["rows"]:
        raise ValueError("Question count differs from manifest")
    identities = set()
    # Reject answer-bearing fields in the model-input file rather than relying
    # solely on callers remembering not to serialize them into a prompt.
    allowed = {"id", "problem", "topic", "difficulty", "type", "source_id", "problem_sha256"}
    for question in questions:
        if set(question) - allowed or not isinstance(question.get("problem"), str) or not question["problem"].strip():
            raise ValueError("Question file must contain only the allowed question fields")
        identity = question.get("id")
        if not isinstance(identity, str) or not identity or identity in identities:
            raise ValueError("Question IDs must be nonempty and unique")
        if question.get("type") not in {"exact_answer", "proof"}:
            raise ValueError("Unknown question type")
        identities.add(identity)
    references = {}
    if with_references:
        rows = read_jsonl(directory / "references.jsonl")
        for row in rows:
            if row.get("id") in references or row.get("id") not in identities:
                raise ValueError("Duplicate or unknown reference ID")
            question = next(q for q in questions if q["id"] == row["id"])
            if question.get("type") == "proof":
                if row.get("answer") is not None:
                    raise ValueError("Proof cases use a null final-answer field")
            elif not isinstance(row.get("answer"), str) or not row["answer"].strip():
                raise ValueError("Missing reference answer")
            if not isinstance(row.get("solution"), str) or not row["solution"].strip():
                raise ValueError("Missing reference solution")
            references[row["id"]] = row
        if set(references) != identities or len(rows) != manifest["files"]["references.jsonl"]["rows"]:
            raise ValueError("References must cover every question exactly once")
    return manifest, questions, references


def model_messages(question: dict) -> list[dict[str, str]]:
    return format_messages(question["problem"])


def adapter_identity(directory: Path, expected_model: str, expected_revision: str) -> dict:
    """Require explicit matching provenance before loading either adapter."""
    configuration = json.loads((directory / "adapter_config.json").read_text(encoding="utf-8"))
    training = json.loads((directory / "training_manifest.json").read_text(encoding="utf-8"))
    if (configuration.get("base_model_name_or_path") != expected_model
            or configuration.get("revision") != expected_revision
            or training.get("model") != expected_model
            or training.get("model_revision") != expected_revision):
        raise ValueError("Adapter does not identify the pinned comparison base")
    if (configuration.get("peft_type") != "LORA" or configuration.get("bias", "none") != "none"
            or configuration.get("modules_to_save") or configuration.get("lora_bias")
            or configuration.get("trainable_token_indices") or configuration.get("layer_replication")):
        raise ValueError("Adapter cannot safely participate in a disabled-adapter base comparison")
    return {"directory": str(directory.resolve()), "files": {
        name: sha256(directory / name) for name in
        ("adapter_config.json", "adapter_model.safetensors", "training_manifest.json")}}


def initialize_run(directory: Path, manifest: dict, suite_dir: Path) -> None:
    """A resume is allowed only for the exact same experiment contract."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "run-manifest.json"
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != manifest:
            raise ValueError("Run settings or input bytes changed; use a new output directory")
        if sha256(directory / "questions.jsonl") != manifest["suite_files"]["questions.jsonl"]:
            raise ValueError("Retained question copy changed")
        if sha256(directory / "suite-manifest.json") != manifest["suite_manifest_sha256"]:
            raise ValueError("Retained suite manifest changed")
    else:
        if any(directory.iterdir()):
            raise ValueError("New run requires an empty output directory")
        (directory / "questions.jsonl").write_bytes((suite_dir / "questions.jsonl").read_bytes())
        (directory / "suite-manifest.json").write_bytes((suite_dir / "manifest.json").read_bytes())
        save_json(path, manifest)


def validate_records(records: list[dict], manifest: dict) -> dict[tuple[str, str], dict]:
    expected = {(case, variant) for case in manifest["case_ids"] for variant in manifest["variants"]}
    result, token_hashes = {}, {}
    previous = object_hash(manifest)
    for record in records:
        key = (record.get("case_id"), record.get("variant"))
        payload = {k: v for k, v in record.items() if k != "record_sha256"}
        if key not in expected or key in result:
            raise ValueError("Duplicate or unknown generation record")
        if record.get("previous_sha256") != previous or record.get("record_sha256") != object_hash(payload):
            raise ValueError("Generation evidence hash chain changed or is incomplete")
        if record.get("prompt_sha256") != manifest["prompt_sha256"][key[0]]:
            raise ValueError("Generation prompt differs from frozen question-only input")
        status = record.get("status")
        if status not in {"generated", "error"}:
            raise ValueError("Unknown generation status")
        if status == "generated":
            if not isinstance(record.get("response"), str) or not record["response"].strip():
                raise ValueError("Completed generation has no response")
            count = record.get("generated_tokens")
            if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= manifest["max_new_tokens"]:
                raise ValueError("Invalid generated token count")
            if record.get("end_condition") not in {"eos", "token_limit", "other"}:
                raise ValueError("Unknown generation end condition")
            digest = record.get("input_token_sha256", "")
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError("Invalid input token checksum")
            if key[0] in token_hashes and token_hashes[key[0]] != digest:
                raise ValueError("Models received different input tokens for the same question")
            token_hashes[key[0]] = digest
        result[key] = record
        previous = record["record_sha256"]
    return result


def load_run(directory: Path, suite_dir: Path) -> tuple[dict, list[dict], list[dict], dict]:
    suite, questions, references = load_suite(suite_dir, with_references=True)
    manifest = json.loads((directory / "run-manifest.json").read_text(encoding="utf-8"))
    if (manifest.get("suite_manifest_sha256") != sha256(suite_dir / "manifest.json")
            or manifest.get("suite_files") != {name: suite["files"][name]["sha256"]
                for name in ("questions.jsonl", "references.jsonl")}
            or manifest.get("case_ids") != [q["id"] for q in questions]
            or manifest.get("variants") != list(VARIANTS)):
        raise ValueError("Run does not match the frozen three-model suite")
    path = directory / "generations.jsonl"
    records = read_jsonl(path) if path.exists() else []
    validate_records(records, manifest)
    return manifest, questions, records, references


def last_boxed_answer(text: str) -> str | None:
    """Accept one unambiguous final boxed answer; no arbitrary expression eval."""
    # Envelope markers do not affect mathematical answer extraction.
    text = text.replace("<<<END_SOLUTION>>>", "").strip()
    matches = list(re.finditer(r"\\boxed\s*\{", text))
    if not matches:
        return None
    values, ends = [], []
    for match in matches:
        depth, end = 1, match.end()
        start = end
        while end < len(text) and depth:
            if text[end] == "{" and (end == 0 or text[end - 1] != "\\"):
                depth += 1
            elif text[end] == "}" and (end == 0 or text[end - 1] != "\\"):
                depth -= 1
            end += 1
        if depth:
            return None
        values.append(text[start:end - 1].strip())
        ends.append(end)
    if not values[-1] or len(set(values)) != 1:
        return None
    tail = text[ends[-1]:].strip()
    if re.sub(r"[\s.$\\\[\]()!]*", "", tail):
        return None
    return values[-1]


def normalized_answer(text: str) -> str:
    text = text.strip().strip("$").strip()
    text = text.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    # Whitespace can separate numeric tokens or words inside \text{...}; never
    # turn an ambiguous "1 2" into the integer 12.
    return re.sub(r"\s+", " ", text)


def rational_answer(text: str) -> Fraction | None:
    text = normalized_answer(text)
    match = re.fullmatch(r"([+-]?)\\frac\s*\{\s*([+-]?\d+)\s*\}\s*\{\s*([+-]?\d+)\s*\}", text)
    if match:
        try:
            numerator = int(match[2]) * (-1 if match[1] == "-" else 1)
            denominator = int(match[3])
            return Fraction(numerator, denominator) if denominator else None
        except ValueError:
            return None
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d+)?|\d+/\d+)", text):
        return None
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        return None


def automatic_answer(record: dict | None, reference: dict) -> dict:
    if reference.get("answer") is None:
        return {"status": "not_applicable", "answer": None}
    if record is None:
        return {"status": "missing", "answer": None}
    if record["status"] != "generated":
        return {"status": "generation_error", "answer": None}
    if record.get("end_condition") == "token_limit":
        return {"status": "review_required", "answer": None, "reason": "token_limit"}
    answer = last_boxed_answer(record["response"])
    if answer is None:
        return {"status": "review_required", "answer": None, "reason": "ambiguous_or_missing_final_box"}
    expected = reference["answer"]
    if normalized_answer(answer) == normalized_answer(expected):
        status = "match"
    else:
        left, right = rational_answer(answer), rational_answer(expected)
        status = ("match" if left == right else "mismatch") if left is not None and right is not None else "review_required"
    return {"status": status, "answer": answer,
            "scope": "final_answer_only; no proof or reasoning correctness established"}


def grade_summary(questions: list[dict], records: list[dict], references: dict,
                  manual: dict[tuple[str, str], dict] | None = None) -> dict:
    """Every variant always has the full frozen denominator, even for partial runs."""
    manual = manual or {}
    indexed = {(row["case_id"], row["variant"]): row for row in records}
    expected = {(q["id"], variant) for q in questions for variant in VARIANTS}
    for key, grade in manual.items():
        if key not in expected or key not in indexed or indexed[key]["status"] != "generated":
            raise ValueError("Manual grade has no matching generated response")
        question = next(q for q in questions if q["id"] == key[0])
        is_proof = question.get("type") == "proof"
        if (is_proof and grade.get("answer") is not None) or (not is_proof and grade.get("answer") not in {"correct", "incorrect", "unassessable"}):
            raise ValueError("Invalid manual answer grade (proof cases require null)")
        if grade.get("solution") not in {"correct", "incorrect", "incomplete", "unassessable"}:
            raise ValueError("Invalid manual solution grade")
        if not is_proof and grade["solution"] == "correct" and grade["answer"] != "correct":
            raise ValueError("A complete correct solution needs a correct final answer")
        if not isinstance(grade.get("rationale"), str) or not grade["rationale"].strip():
            raise ValueError("Manual grades require a rationale")
        proof = grade.get("proof", "not_applicable")
        if not is_proof and proof != "not_applicable":
            raise ValueError("An answer problem must not be presented as a proof benchmark")
        if proof not in {"valid", "invalid", "incomplete", "unassessable", "not_applicable"}:
            raise ValueError("Invalid proof grade")
        if is_proof and (proof == "not_applicable" or (grade["solution"] == "correct") != (proof == "valid")):
            raise ValueError("Proof validity must agree with complete-solution correctness")
    output = {"status": "grading_pending", "scope": "final answers and complete reasoning separately",
              "formal_verification": "not_performed_by_this_evaluator", "variants": {}}
    all_finished = True
    for variant in VARIANTS:
        statuses, answer_correct, solution_correct, graded, missing, errors, truncated = {}, 0, 0, 0, 0, 0, 0
        proof_total = sum(q.get("type") == "proof" for q in questions)
        answer_total = len(questions) - proof_total
        proof_valid, proof_graded, answer_graded, answer_errors, proof_errors = 0, 0, 0, 0, 0
        for question in questions:
            key = (question["id"], variant)
            row = indexed.get(key)
            score = automatic_answer(row, references[question["id"]])
            statuses[score["status"]] = statuses.get(score["status"], 0) + 1
            missing += row is None
            errors += row is not None and row["status"] == "error"
            if row is not None and row["status"] == "error":
                if question.get("type") == "proof":
                    proof_errors += 1
                else:
                    answer_errors += 1
            truncated += row is not None and row.get("end_condition") == "token_limit"
            if key in manual:
                grade = manual[key]
                graded += 1
                answer_correct += grade["answer"] == "correct"
                answer_graded += question.get("type") != "proof"
                solution_correct += grade["solution"] == "correct"
                if question.get("type") == "proof":
                    proof_graded += grade.get("proof") != "not_applicable"
                    proof_valid += grade.get("proof") == "valid"
        count = len(questions)
        finished = graded + errors == count and missing == 0
        all_finished &= finished
        output["variants"][variant] = {
            "denominator": count, "missing": missing, "generation_errors": errors,
            "token_limit_outputs": truncated, "automatic_final_answer": statuses,
            "manually_graded": graded, "answer_correct": answer_correct,
            "complete_solution_correct": solution_correct,
            "answer_denominator": answer_total, "answer_manually_graded": answer_graded,
            "answer_accuracy": answer_correct / answer_total if answer_total and answer_graded + answer_errors == answer_total else None,
            "complete_solution_accuracy": solution_correct / count if finished else None,
            "answer_confirmed_correct_fraction": answer_correct / answer_total if answer_total else None,
            "complete_solution_confirmed_correct_fraction": solution_correct / count,
            "proof_denominator": proof_total, "proof_graded": proof_graded,
            "proof_valid": proof_valid, "proof_accuracy": proof_valid / proof_total if proof_total and proof_graded + proof_errors == proof_total else None,
        }
    output["status"] = "graded" if all_finished else "grading_pending"
    return output
