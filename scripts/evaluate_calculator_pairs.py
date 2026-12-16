"""Collect independent unaided and calculator responses on matched word problems."""

import argparse
from importlib.metadata import version
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import evaluate_calculator as base
from scripts.evaluate_local import digest, save_json
from scripts.sample_finite_rewards import load_checkpoint

ANSWER_TOKENS = 768
SOURCES = (*base.SOURCES, "scripts/evaluate_calculator_pairs.py")


def read(path):
    return json.loads(path.read_bytes())


def read_questions(path):
    rows = read(path)
    if not isinstance(rows, list) or not rows or len(rows) % 2:
        raise ValueError("Expected a nonempty even number of questions")
    items = []
    seen = set()
    for row in rows:
        if (not isinstance(row, dict) or set(row) != {"id", "problem"}
                or any(not isinstance(v, str) or not v.strip() for v in row.values())
                or row["id"] in seen):
            raise ValueError("Provide only a unique id and a nonempty problem")
        seen.add(row["id"])
        items.append((row["id"], row["problem"]))
    return items


def prepare(study, adapter, threads):
    if threads < 1:
        raise ValueError("Expected a positive thread count")
    questions = study / "questions.json"
    items = read_questions(questions)
    receipt = read(adapter / "pilot-checkpoint.json")
    config = read(adapter / "adapter_config.json")
    if (digest(adapter / "adapter_model.safetensors") != receipt["adapter_sha256"]
            or digest(adapter / "adapter_config.json") != receipt["config_sha256"]
            or config["base_model_name_or_path"] != receipt["model"]
            or config["revision"] != receipt["revision"]):
        raise ValueError("Unexpected checkpoint")
    manifest = {
        "suite": digest(questions), "references": digest(study / "cases.json"),
        "protocol": digest(study / "protocol.md"), "checkpoint": receipt,
        "batch": base.BATCH, "request_tokens": base.REQUEST_TOKENS, "answer_tokens": ANSWER_TOKENS,
        "generation": "CPU FP32 greedy", "threads": threads,
        "source": {p: digest(ROOT / p) for p in SOURCES},
        "packages": {p: version(p) for p in ("torch", "transformers", "peft")},
    }
    output = study / "run"
    output.mkdir(exist_ok=True)
    path = output / "manifest.json"
    if not any(output.iterdir()):
        save_json(path, manifest)
    elif not path.is_file() or read(path) != manifest:
        raise ValueError("Existing run does not match the study or checkpoint")
    return items, receipt


def plan(items):
    batches = [(i, items[i:i + base.BATCH]) for i in range(0, len(items), base.BATCH)]
    for i, group in batches:
        yield "request", i, group, base.REQUEST_TOKENS
    for i, group in batches:
        for arm in ("direct", "assisted"):
            yield arm, i, group, ANSWER_TOKENS


def collect(output, items, model, tokenizer):
    requests, hashes = {}, {}
    summary = output / "summary.json"
    existing = read(summary) if summary.exists() else None
    jobs = list(plan(items))
    names = {f"{arm}-{i:03d}.json" for arm, i, _, _ in jobs}
    if existing is not None and (set(existing) != names or any(
            not (output / n).is_file() or digest(output / n) != existing[n] for n in names)):
        raise ValueError("Saved batch hashes differ from completed run")
    for arm, i, group, limit in jobs:
        path = output / f"{arm}-{i:03d}.json"
        print("Checking" if path.exists() else "Generating", path.name, flush=True)
        chats = base.prompts(arm, group, requests)
        rows = base.batch(path, model, tokenizer, group, chats, limit)
        hashes[path.name] = digest(path)
        if arm == "request":
            requests.update((r["id"], r["raw"]) for r in rows)
        print(path.name, len(rows), "responses,", sum(r["eos"] for r in rows), "finished", flush=True)
    if existing is None:
        save_json(summary, hashes)
    print("Verified", len(hashes), "batches", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, required=True)
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=5)
    args = parser.parse_args()
    items, receipt = prepare(args.study, args.adapter, args.threads)
    model, tokenizer = load_checkpoint(args.adapter, receipt, args.threads)
    collect(args.study / "run", items, model, tokenizer)


if __name__ == "__main__":
    main()
