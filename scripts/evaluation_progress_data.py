"""Load chart rows exclusively from registered public evaluation aggregates."""

from __future__ import annotations

import json
from pathlib import Path, PurePosixPath
import re


REGISTRY = "docs/evaluations/progress-series.json"
COMPLETED_STATUSES = frozenset({
    "graded",
    "completed_assistant_review",
    "completed_blinded_assistant_review",
    "development_and_locked_test_complete",
    "complete_development_and_locked_test_reviewed",
    "completed_reviewed",
    "complete_reviewed",
})


class EvaluationProgressError(ValueError):
    """A public aggregate or its explicit chart registration is invalid."""


def _read_json(path: Path) -> dict:
    try:
        result = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise EvaluationProgressError(f"Cannot read public evaluation JSON {path}: {exc}") from exc
    if not isinstance(result, dict):
        raise EvaluationProgressError(f"{path}: expected a JSON object")
    return result


def _text(value: object, context: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise EvaluationProgressError(f"{context}: expected a nonempty string")
    return value


def _public_file(root: Path, value: object, *, result: bool) -> Path:
    relative = _text(value, "Public evaluation path")
    parts = PurePosixPath(relative).parts
    suffix = "-results.json" if result else ".md"
    if (
        "\\" in relative
        or len(parts) != 3
        or parts[:2] != ("docs", "evaluations")
        or relative != "/".join(parts)
        or not parts[2].endswith(suffix)
        or parts[2] in (".", "..")
    ):
        raise EvaluationProgressError(
            f"Invalid public evaluation path {relative!r}; expected docs/evaluations/*{suffix}"
        )
    path = (root / relative).resolve()
    public = (root / "docs/evaluations").resolve()
    if not public.is_relative_to(root) or not path.is_relative_to(public):
        raise EvaluationProgressError(f"Public evaluation path escapes docs/evaluations: {relative}")
    if not path.is_file():
        raise EvaluationProgressError(f"Missing public evaluation file: {relative}")
    return path


def _pointer(document: dict, pointer: object, context: str) -> object:
    pointer = _text(pointer, context)
    if not pointer.startswith("/"):
        raise EvaluationProgressError(f"{context}: expected a JSON Pointer starting with '/'")
    current = document
    for part in pointer[1:].split("/"):
        if re.search(r"~(?![01])", part):
            raise EvaluationProgressError(f"{context}: invalid JSON Pointer escape in {pointer!r}")
        key = part.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict) and key in current:
            current = current[key]
        elif isinstance(current, list) and re.fullmatch(r"0|[1-9][0-9]*", key):
            index = int(key)
            if index >= len(current):
                raise EvaluationProgressError(f"{context}: missing JSON Pointer {pointer!r}")
            current = current[index]
        else:
            raise EvaluationProgressError(f"{context}: missing JSON Pointer {pointer!r}")
    return current


def _counts(document: dict, specification: object, context: str) -> tuple[int, int]:
    if not isinstance(specification, dict):
        raise EvaluationProgressError(f"{context}: expected correct/total JSON Pointer fields")
    values = []
    for field in ("correct", "total"):
        value = _pointer(document, specification.get(field), f"{context}.{field}")
        if type(value) is not int:
            raise EvaluationProgressError(f"{context}.{field}: expected an integer count, not {value!r}")
        values.append(value)
    correct, total = values
    if total <= 0 or not 0 <= correct <= total:
        raise EvaluationProgressError(
            f"{context}: require a positive denominator and 0 <= correct <= total; got {correct}/{total}"
        )
    return correct, total


def _check_status(document: dict, conditions: object, context: str) -> None:
    if not isinstance(conditions, list) or not conditions:
        raise EvaluationProgressError(f"{context}: declare completed status checks")
    checked_paths = set()
    for condition in conditions:
        if not isinstance(condition, dict):
            raise EvaluationProgressError(f"{context}: status checks must be objects")
        expected = condition.get("equals")
        if not isinstance(expected, str) or expected not in COMPLETED_STATUSES:
            raise EvaluationProgressError(f"{context}: status {expected!r} is not a declared completed status")
        pointer = condition.get("path")
        actual = _pointer(document, pointer, f"{context}.status")
        if actual != expected:
            raise EvaluationProgressError(
                f"{context}: status at {pointer} must be {expected!r}, found {actual!r}; only completed results may be charted"
            )
        checked_paths.add(pointer)
    if "/status" not in checked_paths:
        raise EvaluationProgressError(f"{context}: a top-level /status completion check is required")


def load_series(root: Path) -> list[dict]:
    """Return ordered chart rows, failing on incomplete, missing or unregistered results.

    Registry rows hold display metadata and JSON Pointers, never duplicated scores.
    Percentages and percentage-point differences are computed from integer counts.
    No model, private archive, network service or third-party package is accessed.
    """
    root = Path(root).resolve()
    registry_path = (root / REGISTRY).resolve()
    public = (root / "docs/evaluations").resolve()
    if not public.is_relative_to(root) or not registry_path.is_relative_to(public):
        raise EvaluationProgressError("The chart registry must remain inside docs/evaluations")
    registry = _read_json(registry_path)
    if type(registry.get("schema_version")) is not int or registry["schema_version"] != 1:
        raise EvaluationProgressError(f"{REGISTRY}: unsupported or missing schema_version; expected 1")
    specifications = registry.get("rows")
    if not isinstance(specifications, list) or not specifications:
        raise EvaluationProgressError(f"{REGISTRY}: rows must be a nonempty list")

    rows = []
    identifiers = set()
    registered_sources = set()
    documents = {}
    for specification in specifications:
        if not isinstance(specification, dict):
            raise EvaluationProgressError(f"{REGISTRY}: each row must be an object")
        identifier = _text(specification.get("id"), "Row id")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", identifier):
            raise EvaluationProgressError(f"Invalid row id: {identifier!r}")
        if identifier in identifiers:
            raise EvaluationProgressError(f"Duplicate row id: {identifier}")
        identifiers.add(identifier)
        row = {key: _text(specification.get(key), f"{identifier}.{key}")
               for key in ("id", "label", "scope", "candidate_label", "report")}
        _public_file(root, row["report"], result=False)
        source = specification.get("source")
        source_path = _public_file(root, source, result=True)
        registered_sources.add(source)
        if source not in documents:
            documents[source] = _read_json(source_path)
        document = documents[source]
        _check_status(document, specification.get("status"), identifier)
        base_correct, base_total = _counts(document, specification.get("base"), f"{identifier}.base")
        candidate_correct, candidate_total = _counts(document, specification.get("candidate"), f"{identifier}.candidate")
        if base_total != candidate_total:
            raise EvaluationProgressError(
                f"{identifier}: base and candidate denominators must be equal; got {base_total} and {candidate_total}"
            )
        row.update(
            base_correct=base_correct,
            candidate_correct=candidate_correct,
            total=base_total,
            base_percent=100 * base_correct / base_total,
            candidate_percent=100 * candidate_correct / base_total,
            delta_pp=100 * (candidate_correct - base_correct) / base_total,
        )
        rows.append(row)

    available_sources = {f"docs/evaluations/{path.name}" for path in public.glob("*-results.json")}
    unregistered = available_sources - registered_sources
    if unregistered:
        raise EvaluationProgressError(
            "Unregistered public evaluation results: " + ", ".join(sorted(unregistered))
            + f". Add explicit completed comparison rows to {REGISTRY}; new reports must not be silently omitted."
        )
    return rows
