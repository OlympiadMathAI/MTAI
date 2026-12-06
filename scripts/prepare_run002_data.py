"""Prepare the pinned, complete-example NuminaMath corpus for experiment 002."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import heapq
import importlib.metadata
import json
from pathlib import Path
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from prepare_data import IMAGE_PATTERN, file_sha256, problem_id, require_empty_output, split_examples
from solver_prompt import format_messages

DATASET = "project-numina/NuminaMath-1.5"
DATA_REVISION = "1b05109f9e5c1ad06c0663519502416c30b300f8"
MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
MODEL_REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"
DEFAULT_OUTPUT = ROOT / "data" / "math-run-002-20261202"
DEFAULT_CACHE = ROOT / ".cache" / "run002-numina"
SEED = 20261202
NUMBERED_REFERENCE = re.compile(r"\b(?:by|from|using|see|according to|as in|apply|applying)\s+(?:the\s+)?(?:theorem|lemma|proposition|corollary|equation)\s+\d+(?:\.\d+)*|\bsection\s+\d+(?:\.\d+)*", re.IGNORECASE)
FOOTNOTE_REFERENCE = re.compile(r"\[\^[^\]]+\]")
DIAGRAM_REFERENCE = re.compile(r"\b(?:following|shown|given|adjacent|right|left)\s+(?:figure|diagram)\b|\b(?:figure|diagram)\s+(?:below|above|shows|\d+)\b|\bshown\s+in\s+(?:the\s+)?(?:figure|diagram)\b", re.IGNORECASE)
META_SOLUTION = re.compile(r"translate (?:the|this) text|translation result|meta-instruction|text to be translated|as an ai language model", re.IGNORECASE)
ALLOWED_SOURCES = frozenset({"amc_aime", "cn_contest", "cn_k12", "number_theory", "olympiads", "olympiads_ref", "orca_math"})
# Rejected during the fixed experiment-002 spot-check: ambiguous incomplete
# ordering argument, missing theorem context, corrupt footnotes, wrong arithmetic.
QUALITY_REJECTED_IDS = frozenset({
    "56ed1d1ec3e216dcabc88811f0486e7d36dcec869098a7728399c4b6409cb3b8",
    "2bafa8d5f465eb452b55d5dc3afa3744949ff6e60ed826c1aac96e6f922b00f9",
    "5ca5feaa0610b50f78c372083c6a36363c388ea61980388fc4ef0bde07f06b99",
    "29b917ef49fc555ec14115bb529083204cd77dea0a8b97e588ee0a4355d6976c",
    "ff7856c3132aa0efdc861be63038f4f34158fd18e42300eee9f126df4c7e9d67",
    "f34ddfa8198ceba3e74efe14fd35cf3ba6bc44c40786e0e57833d4be7f6ccc39",
    "812b007c43ddb70c481bb5ecd1bad78d6472ac1df753a20633200dbc5c542e3a",
    "5824e1afe4d32bbb8282c69a202874a5509418b7c100bc7a4df10bbe9a0959f2",
    "a24800157055886c698a50fc4c3d2293e8ff02a6cb3f2623f5522e90c65ffd90",
    "ab387315d5a856e7a534c06398f214fafa36f43e791b0c3d9d72f521ab953154",
    "3153d45ef71ee17cbdfd453ef8a2c764e5fe49e9a3d6e8b7e2a580a6fca5bdad",
    "c0fcef46216a29e471b6c0a04a1a869d5e17200c1b753ab3e12acdb54a1c735e",
    "67c835d667902d49774808a874ca18756609b631800f08c2083e814898bc9408",
    "b6b48d4c3e3315ecc8af943448694ee2ada0756e9ab95f65e95167e07d1c2fb0",
})


def fetch_json(url: str):
    with urllib.request.urlopen(url, timeout=60) as response:
        return json.load(response)


def download_shards(cache: Path) -> tuple[list[Path], dict]:
    cache.mkdir(parents=True, exist_ok=True)
    listing = fetch_json(f"https://huggingface.co/api/datasets/{DATASET}/tree/{DATA_REVISION}/data?expand=true")
    entries = sorted((entry for entry in listing if entry["path"].endswith(".parquet")), key=lambda entry: entry["path"])
    if len(entries) != 3:
        raise ValueError("The pinned dataset was expected to have exactly three parquet shards")

    def download(entry):
        target = cache / Path(entry["path"]).name
        expected = entry["lfs"]["oid"]
        if target.is_file() and target.stat().st_size == entry["size"] and file_sha256(target) == expected:
            print(f"Verified cached shard: {target.name}", flush=True)
            return target
        if target.exists():
            raise ValueError(f"Existing shard does not match pinned provenance: {target}")
        partial = target.with_suffix(".parquet.partial")
        url = f"https://huggingface.co/datasets/{DATASET}/resolve/{DATA_REVISION}/{entry['path']}"
        print(f"Downloading {entry['path']} ({entry['size']:,} bytes)", flush=True)
        with urllib.request.urlopen(url, timeout=90) as response, partial.open("wb") as output:
            while block := response.read(1024 * 1024):
                output.write(block)
        if partial.stat().st_size != entry["size"] or file_sha256(partial) != expected:
            raise ValueError(f"Downloaded shard checksum mismatch: {target.name}")
        partial.replace(target)
        print(f"Verified downloaded shard: {target.name}", flush=True)
        return target

    with ThreadPoolExecutor(max_workers=3) as executor:
        paths = list(executor.map(download, entries))
    card_url = f"https://huggingface.co/datasets/{DATASET}/raw/{DATA_REVISION}/README.md"
    with urllib.request.urlopen(card_url, timeout=60) as response:
        card = response.read().decode("utf-8")
    if not re.search(r"(?m)^license:\s*apache-2\.0\s*$", card):
        raise ValueError("Pinned dataset card does not declare the expected Apache-2.0 license")
    (cache / "README.md").write_text(card, encoding="utf-8", newline="\n")
    provenance = {"dataset": DATASET, "resolved_revision": DATA_REVISION,
                  "declared_license": "apache-2.0", "dataset_url": f"https://huggingface.co/datasets/{DATASET}/tree/{DATA_REVISION}",
                  "files": [{"path": entry["path"], "sha256": entry["lfs"]["oid"], "bytes": entry["size"]} for entry in entries]}
    (cache / "source-manifest.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    return paths, provenance


def load_exclusion_ids() -> tuple[set[str], list[dict]]:
    old = ROOT / "outputs/kaggle-run-20261123/extracted/data/math"
    sources = [old / "train.jsonl", old / "validation.jsonl", ROOT / "reports/report-001-2026-11-30/problems.json"]
    identities, evidence = set(), []
    for path in sources:
        if path.suffix == ".jsonl":
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        else:
            rows = json.loads(path.read_text(encoding="utf-8-sig"))["problems"]
        for row in rows:
            problem = row.get("problem", row.get("question"))
            if not isinstance(problem, str) or not problem.strip():
                raise ValueError(f"Exclusion input has no problem: {path}")
            identities.add(problem_id(problem))
        evidence.append({"path": path.relative_to(ROOT).as_posix(), "sha256": file_sha256(path), "rows": len(rows)})
    identities.update(QUALITY_REJECTED_IDS)
    evidence.append({"kind": "spot_check_rejections", "ids": sorted(QUALITY_REJECTED_IDS), "rows": len(QUALITY_REJECTED_IDS)})
    return identities, evidence


def candidate_pools(rows, excluded: set[str], *, per_source_pool: int = 8000, seed: int = SEED,
                    allowed_sources: set[str] | frozenset[str] | None = None):
    """Retain the lowest seeded question hashes per source across the full corpus."""
    pools = defaultdict(list)
    seen: set[str] = set()
    rejected, eligible_sources, types = Counter(), Counter(), Counter()
    scanned = 0
    for row in rows:
        scanned += 1
        source = str(row.get("source") or "unknown").strip()
        if allowed_sources is not None and source not in allowed_sources:
            rejected["excluded_source"] += 1
            continue
        problem, solution = row.get("problem"), row.get("solution")
        if not isinstance(problem, str) or not isinstance(solution, str) or not problem.strip() or not solution.strip():
            rejected["empty_or_invalid_text"] += 1
            continue
        problem, solution = problem.strip(), solution.strip()
        text = problem + "\n" + solution
        if solution.casefold() in {"none", "null", "n/a", "notfound", "not found", "no solution provided"} or META_SOLUTION.search(text):
            rejected["meta_or_missing_solution"] += 1
            continue
        flag = next((name for name in ("problem_is_valid", "solution_is_valid") if str(row.get(name, "")).strip().casefold() != "yes"), None)
        if flag:
            rejected[flag] += 1
            continue
        if IMAGE_PATTERN.search(problem) or IMAGE_PATTERN.search(solution):
            rejected["image_reference"] += 1
            continue
        if NUMBERED_REFERENCE.search(text):
            rejected["external_numbered_reference"] += 1
            continue
        if FOOTNOTE_REFERENCE.search(text):
            rejected["footnote_reference"] += 1
            continue
        if DIAGRAM_REFERENCE.search(text):
            rejected["diagram_reference"] += 1
            continue
        identity = problem_id(problem)
        if identity in excluded:
            rejected["excluded_problem"] += 1
            continue
        if identity in seen:
            rejected["duplicate_problem"] += 1
            continue
        seen.add(identity)
        question_type = str(row.get("question_type") or "unknown").strip()
        eligible_sources[source] += 1
        types[question_type] += 1
        priority = int(hashlib.sha256(f"{seed}:{identity}".encode()).hexdigest(), 16)
        value = {"problem": problem, "solution": solution, "id": identity,
                 "source": source, "question_type": question_type,
                 "problem_type": str(row.get("problem_type") or "unknown").strip(),
                 "source_answer_unverified": str(row.get("answer") or "notfound")}
        entry = (-priority, identity, value)
        pool = pools[source]
        if len(pool) < per_source_pool:
            heapq.heappush(pool, entry)
        elif priority < -pool[0][0]:
            heapq.heapreplace(pool, entry)
        if scanned % 100000 == 0:
            print(f"Scanned {scanned:,} rows; {len(seen):,} eligible unique", flush=True)
    ordered = {source: [entry[2] for entry in sorted(pool, key=lambda item: (-item[0], item[1]))]
               for source, pool in sorted(pools.items())}
    return ordered, {"scanned": scanned, "eligible_unique": len(seen), "rejected": dict(rejected),
                     "eligible_source_counts": dict(eligible_sources), "eligible_question_types": dict(types),
                     "candidate_pool_counts": {source: len(pool) for source, pool in ordered.items()}}


def select_complete(pools: dict[str, list[dict]], tokenizer, *, target=12500, max_length=2048, max_per_source=4000):
    """Round-robin sources, checking exact full-chat token lengths before selection."""
    accepted, retained, rejected = [], Counter(), Counter()
    iterators = {source: iter(pool) for source, pool in pools.items()}
    active = list(sorted(iterators))
    while active and len(accepted) < target:
        remaining = []
        for source in active:
            if retained[source] >= max_per_source:
                continue
            row = next(iterators[source], None)
            if row is None:
                continue
            remaining.append(source)
            tokens = tokenizer.apply_chat_template(format_messages(row["problem"], row["solution"]),
                        tokenize=True, add_generation_prompt=False, return_dict=False)
            if not isinstance(tokens, list) or not tokens or not isinstance(tokens[0], int):
                raise ValueError("Unexpected tokenizer result; expected full flat token ID list")
            if len(tokens) > max_length:
                rejected["overlength"] += 1
                continue
            accepted.append({**row, "token_count": len(tokens)})
            retained[source] += 1
            if len(accepted) % 1000 == 0:
                print(f"Retained {len(accepted):,} complete examples", flush=True)
            if len(accepted) == target:
                break
        active = remaining
    if len(accepted) != target:
        raise ValueError(f"Only {len(accepted)} complete examples fit the source cap; need {target}. Adjust candidate pool after review.")
    return accepted, {"retained_source_counts": dict(retained), "length_filter_rejected": dict(rejected)}


def parquet_rows(paths):
    import pyarrow.parquet as pq
    for path in paths:
        parquet = pq.ParquetFile(path)
        for batch in parquet.iter_batches(batch_size=2048):
            yield from batch.to_pylist()


def write_jsonl(path: Path, rows: list[dict]) -> dict:
    with path.open("x", encoding="utf-8", newline="\n") as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")
    return {"sha256": file_sha256(path), "rows": len(rows), "bytes": path.stat().st_size}


def run(args):
    require_empty_output(args.output)
    paths, origin = download_shards(args.cache)
    if args.download_only:
        return origin
    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=MODEL_REVISION, local_files_only=True, trust_remote_code=False)
    if not tokenizer.chat_template:
        raise ValueError("Pinned tokenizer has no chat template")
    excluded, exclusion_evidence = load_exclusion_ids()
    print(f"Excluded {len(excluded)} original/evaluation question identities", flush=True)
    pools, scanned = candidate_pools(parquet_rows(paths), excluded, per_source_pool=args.per_source_pool,
                                    allowed_sources=ALLOWED_SOURCES)
    print(json.dumps(scanned, indent=2), flush=True)
    rows, selection = select_complete(pools, tokenizer, target=args.target, max_per_source=args.max_per_source)
    train, validation = split_examples(rows, 0.1, SEED)
    expected_internal = (len(train) + 9) // 10
    optimizer_count = len(train) - expected_internal
    if optimizer_count < 10000:
        raise ValueError("Retained corpus would not yield at least 10,000 optimizer examples")
    args.output.mkdir(parents=True, exist_ok=True)
    file_info = {"train.jsonl": write_jsonl(args.output / "train.jsonl", train),
                 "validation.jsonl": write_jsonl(args.output / "validation.jsonl", validation)}
    exclusion_path = args.output / "exclusions.sha256.txt"
    exclusion_path.write_text("\n".join(sorted(excluded)) + "\n", encoding="utf-8", newline="\n")
    file_info[exclusion_path.name] = {"sha256": file_sha256(exclusion_path), "rows": len(excluded), "bytes": exclusion_path.stat().st_size}
    lengths = sorted(row["token_count"] for row in rows)
    manifest = {
        "experiment": "002", "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "origin": origin,
        "tokenizer": {"model": MODEL, "revision": MODEL_REVISION, "max_length": 2048,
                      "chat_template_sha256": hashlib.sha256(tokenizer.chat_template.encode()).hexdigest(),
                      "transformers_version": importlib.metadata.version("transformers")},
        "counts": {"accepted": len(rows), "train": len(train), "validation": len(validation),
                   "expected_soup_optimizer_train": optimizer_count,
                   "expected_soup_internal_validation": expected_internal},
        "files": file_info,
        "selection": {"method": "Full pinned corpus scan; per-source lowest seeded question hashes; source round-robin after full-chat length filtering",
                      "seed": SEED, "per_source_candidate_pool": args.per_source_pool,
                      "source_allowlist": sorted(ALLOWED_SOURCES),
                      "source_exclusion_reason": "Repeated wrong arithmetic, incomplete arguments or corrupted proof text in fixed spot samples: aops_forum, inequalities, metamath, synthetic_math are excluded for this run.",
                      "max_selected_per_source": args.max_per_source, **scanned, **selection,
                      "selected_question_types": dict(Counter(row["question_type"] for row in rows)),
                      "selected_problem_types": dict(Counter(row["problem_type"] for row in rows))},
        "token_lengths": {"min": lengths[0], "max": lengths[-1], "mean": round(sum(lengths)/len(lengths),2),
                          "median": lengths[len(lengths)//2], "p90": lengths[int(len(lengths)*0.9)],
                          "train_total": sum(row["token_count"] for row in train)},
        "exclusions": {"unique_ids": len(excluded), "sources": exclusion_evidence,
                       "policy": "Exclude all 500 original-run questions (covers internal/external validation), Report001 questions, and recorded spot-check rejections; normalized exact matches only"},
        "validation_fraction": 0.1,
        "limitations": ["Validity flags are not independent proof verification.",
                       "source_answer_unverified is retained raw metadata and can be incorrect; it is not used as a training target or verified evaluation answer.",
                       "A small spot-check found incorrect or context-dependent records despite positive labels. Known defects and conservative artifact patterns were removed; unreviewed errors may remain.",
                       "Source balancing is not a guarantee of topic or difficulty balance.",
                       "Exact question exclusions do not rule out paraphrases or pretraining exposure.",
                       "Expected Soup counts must be checked against actual prepared/trainer split sizes before training."]}
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"output": str(args.output), "counts": manifest["counts"], "token_lengths": manifest["token_lengths"],
                      "sources": selection["retained_source_counts"]}, indent=2), flush=True)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--target", type=int, default=12500)
    parser.add_argument("--per-source-pool", type=int, default=8000)
    parser.add_argument("--max-per-source", type=int, default=4000)
    parser.add_argument("--download-only", action="store_true")
    args = parser.parse_args()
    if args.target < 12347 or args.per_source_pool < 1 or args.max_per_source < 1:
        parser.error("target must permit 10k optimizer examples; source capacities must be positive")
    run(args)


if __name__ == "__main__":
    main()
