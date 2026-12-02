"""Prepare a bounded, deduplicated Hugging Face math dataset for fine-tuning.

Only the dataset's training split is used by default. The generated validation
split measures adaptation to this dataset; it is not a clean olympiad benchmark.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys
import unicodedata


DEFAULT_DATASET = "project-numina/NuminaMath-1.5"
IMAGE_PATTERN = re.compile(r"!\[|<img\b|\\includegraphics\b", re.IGNORECASE)


def normalize_problem(problem: str) -> str:
    """Normalize Unicode and whitespace, preserving case-sensitive math names."""
    return " ".join(unicodedata.normalize("NFKC", problem).split())


def problem_id(problem: str) -> str:
    return hashlib.sha256(normalize_problem(problem).encode("utf-8")).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_jsonl(path: Path) -> Iterator[dict]:
    with path.open(encoding="utf-8-sig") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {error.msg}") from error
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_number}: expected a JSON object")
            yield row


def load_exclusions(paths: Iterable[Path]) -> set[str]:
    excluded: set[str] = set()
    for path in paths:
        for row in read_jsonl(path):
            # Many public evaluation sets use 'question' rather than 'problem'.
            problem = row.get("problem", row.get("question"))
            if not isinstance(problem, str) or not problem.strip():
                raise ValueError(f"{path}: exclusion rows need a nonempty problem or question")
            excluded.add(problem_id(problem))
    return excluded


def collect_examples(
    rows: Iterable[Mapping],
    *,
    max_samples: int = 2000,
    max_scanned: int = 50000,
    require_validity: bool = True,
    proof_only: bool = False,
    sources: set[str] | None = None,
    excluded_ids: set[str] | None = None,
) -> tuple[list[dict[str, str]], dict]:
    """Take the first eligible unique examples, without reading beyond the cap.

    HF inputs must contain both validity flags. For custom JSONL inputs these
    flags may be absent, but an explicit negative/incomplete flag is rejected.
    """
    if max_samples < 2 or max_scanned < 2:
        raise ValueError("max_samples and max_scanned must both be at least 2")
    examples: list[dict[str, str]] = []
    seen: set[str] = set()
    excluded_ids = excluded_ids or set()
    rejected: Counter = Counter()
    scanned = 0
    for row in itertools.islice(rows, max_scanned):
        scanned += 1
        if not isinstance(row, Mapping):
            rejected["invalid_schema"] += 1
            continue
        problem, solution = row.get("problem"), row.get("solution")
        if not isinstance(problem, str) or not isinstance(solution, str):
            rejected["invalid_schema"] += 1
            continue
        problem, solution = problem.strip(), solution.strip()
        if not problem or not solution:
            rejected["empty_text"] += 1
            continue
        bad_flag = next(
            (
                name for name in ("problem_is_valid", "solution_is_valid")
                if (require_validity or name in row)
                and str(row.get(name, "")).strip().casefold() != "yes"
            ),
            None,
        )
        if bad_flag:
            rejected[bad_flag] += 1
            continue
        if IMAGE_PATTERN.search(problem) or IMAGE_PATTERN.search(solution):
            rejected["image_reference"] += 1
            continue
        if proof_only and str(row.get("question_type", "")).strip().casefold() != "proof":
            rejected["not_proof"] += 1
            continue
        source = str(row.get("source") or "custom").strip() or "custom"
        if sources and source not in sources:
            rejected["source_filter"] += 1
            continue
        identity = problem_id(problem)
        if identity in excluded_ids:
            rejected["excluded_problem"] += 1
            continue
        if identity in seen:
            rejected["duplicate_problem"] += 1
            continue
        seen.add(identity)
        examples.append({"problem": problem, "solution": solution, "id": identity, "source": source})
        if len(examples) >= max_samples:
            break
    return examples, {
        "scanned": scanned,
        "accepted": len(examples),
        "rejected": dict(sorted(rejected.items())),
        "sources": dict(sorted(Counter(row["source"] for row in examples).items())),
        "reached_sample_limit": len(examples) == max_samples,
        "reached_scan_limit": scanned == max_scanned,
    }


def split_examples(
    examples: list[dict], validation_fraction: float = 0.1, seed: int = 42
) -> tuple[list[dict], list[dict]]:
    if len(examples) < 2:
        raise ValueError("At least two eligible unique examples are needed for train/validation splits")
    if not 0 < validation_fraction < 1:
        raise ValueError("validation_fraction must be strictly between 0 and 1")
    ids = [problem_id(row["problem"]) for row in examples]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate problems must be removed before splitting")
    shuffled = list(examples)
    random.Random(seed).shuffle(shuffled)
    validation_count = max(1, min(len(shuffled) - 1, round(len(shuffled) * validation_fraction)))
    return shuffled[validation_count:], shuffled[:validation_count]


def require_empty_output(path: Path) -> None:
    if path.exists() and (not path.is_dir() or any(path.iterdir())):
        raise ValueError(f"Output directory must be absent or empty: {path}")


def write_outputs(output_dir: Path, train: list[dict], validation: list[dict], manifest: dict) -> None:
    require_empty_output(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in (("train.jsonl", train), ("validation.jsonl", validation)):
        with (output_dir / name).open("x", encoding="utf-8", newline="\n") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    with (output_dir / "manifest.json").open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def load_huggingface_rows(args: argparse.Namespace) -> tuple[Iterable, dict]:
    try:
        from datasets import load_dataset
        from huggingface_hub import HfApi
    except ImportError as error:
        raise RuntimeError("Install the training dependencies before downloading Hugging Face data") from error
    info = HfApi(token=False).dataset_info(args.dataset, revision=args.revision)
    if not info.sha:
        raise RuntimeError("Hugging Face did not return an immutable dataset revision")
    card = info.card_data.to_dict() if info.card_data is not None else {}
    rows = load_dataset(
        info.id,
        name=args.config,
        split=args.split,
        revision=info.sha,
        streaming=True,
        token=False,
        cache_dir=str(args.cache_dir),
    )
    return rows, {
        "kind": "huggingface",
        "dataset": info.id,
        "requested_revision": args.revision,
        "resolved_revision": info.sha,
        "config": args.config,
        "split": args.split,
        "declared_license": card.get("license", "not specified in dataset card"),
        "dataset_url": f"https://huggingface.co/datasets/{info.id}/tree/{info.sha}",
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default=DEFAULT_DATASET)
    parser.add_argument("--revision", default="main", help="Resolved to an immutable commit before loading")
    parser.add_argument("--config", default=None, help="Optional Hugging Face dataset configuration")
    parser.add_argument("--split", default="train")
    parser.add_argument("--input-jsonl", type=Path, help="Use local problem/solution rows instead of the Hub")
    parser.add_argument("--output-dir", type=Path, default=Path("data/math"))
    parser.add_argument("--cache-dir", type=Path, default=Path(".cache/huggingface/datasets"))
    parser.add_argument("--max-samples", type=int, default=2000)
    parser.add_argument("--max-scanned", type=int, default=50000)
    parser.add_argument("--validation-fraction", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--proof-only", action="store_true", help="Require question_type=proof")
    parser.add_argument("--sources", nargs="+", help="Keep only these exact source labels")
    parser.add_argument(
        "--exclude-jsonl", type=Path, action="append", default=[],
        help="Exclude normalized problem/question strings from an evaluation JSONL (repeatable)",
    )
    return parser


def run(args: argparse.Namespace) -> dict:
    if args.max_samples < 2 or args.max_scanned < 2:
        raise ValueError("--max-samples and --max-scanned must both be at least 2")
    if not 0 < args.validation_fraction < 1:
        raise ValueError("--validation-fraction must be strictly between 0 and 1")
    require_empty_output(args.output_dir)
    excluded_ids = load_exclusions(args.exclude_jsonl)
    if args.input_jsonl:
        rows = read_jsonl(args.input_jsonl)
        origin = {
            "kind": "local_jsonl",
            "path": str(args.input_jsonl.resolve()),
            "sha256": file_sha256(args.input_jsonl),
            "declared_license": "supplied by the user; not inferred",
        }
    else:
        rows, origin = load_huggingface_rows(args)
    examples, counts = collect_examples(
        rows,
        max_samples=args.max_samples,
        max_scanned=args.max_scanned,
        require_validity=not bool(args.input_jsonl),
        proof_only=args.proof_only,
        sources=set(args.sources or []),
        excluded_ids=excluded_ids,
    )
    train, validation = split_examples(examples, args.validation_fraction, args.seed)
    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "origin": origin,
        "sampling": "first eligible unique examples within a bounded source prefix, then seeded split",
        "seed": args.seed,
        "limits": {"max_samples": args.max_samples, "max_scanned": args.max_scanned},
        "filters": {
            "require_validity_labels": not bool(args.input_jsonl),
            "reject_explicit_non_yes_labels": True,
            "reject_image_references": True,
            "proof_only": args.proof_only,
            "sources": args.sources,
            "excluded_unique_problems": len(excluded_ids),
            "exclusion_files": [str(path.resolve()) for path in args.exclude_jsonl],
        },
        "normalization": "NFKC Unicode normalization and whitespace collapse; case preserved",
        "counts": {**counts, "train": len(train), "validation": len(validation)},
        "validation_fraction": args.validation_fraction,
        "limitations": [
            "Source validity labels are filters, not independent proof verification.",
            "Only normalized exact duplicates are removed; paraphrases may overlap.",
            "The validation split is not a contamination-free olympiad benchmark.",
            "Source-prefix sampling is bounded, not representative of the entire dataset.",
        ],
    }
    write_outputs(args.output_dir, train, validation, manifest)
    print(f"Prepared {len(train)} training and {len(validation)} validation examples in {args.output_dir}")
    print(f"Scanned {counts['scanned']} rows; details and provenance are in manifest.json")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        run(args)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
