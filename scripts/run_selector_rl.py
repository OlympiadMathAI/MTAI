"""Run a private, paired A/B selection experiment in isolated GPU stages."""

import argparse
from collections import Counter
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.quantity_reward import score_request
from mtai.selector_policy import messages
from scripts.run_planner_rl import BASE, REV, OUT, PILOT, digest, generate, load, read, record

LIMIT = 3


def validate_keys(rows, expected):
    if len(rows) != expected or len({r["id"] for r in rows}) != expected:
        raise ValueError("Unexpected dataset size or duplicate ID")
    combinations = Counter()
    for r in rows:
        valid = [k for k in ("A", "B")
                 if score_request(r, "calc(" + r[k.lower()] + ")")["selection_correct"]]
        if valid != [r["label"]]:
            raise ValueError("Expected one correct expression matching the label")
        combinations[r["pair"], r["variant"], r["label"]] += 1
    pairs = {r["pair"] for r in rows}
    if combinations != Counter((p, v, label) for p in pairs
                               for v in ("before", "after") for label in ("A", "B")):
        raise ValueError("Expected four counterbalanced questions per story")


def chat(row):
    return messages(row["problem"], row["a"], row["b"])


def train():
    from scripts.selector_soup import train as update

    rows = read(ROOT / "train.json")
    validate_keys(rows, 384)
    examples = [dict(id=r["id"], messages=chat(r), label=r["label"]) for r in rows]
    record("training-ids.json", [r["id"] for r in rows])
    model, tok = load(PILOT, training=True)
    stats = update(model, tok, examples, OUT)
    path = OUT / "adapter"
    receipt = dict(model=BASE, revision=REV, step=stats["steps"],
                   adapter_sha256=digest(path / "adapter_model.safetensors"),
                   config_sha256=digest(path / "adapter_config.json"))
    if (stats["changed_tensors"] < 1 or stats["mixed_groups"] < 1
            or stats["steps"] != 96 or receipt["adapter_sha256"] != stats["adapter_sha256"]):
        raise ValueError("Unverified selector update")
    record("adapter/pilot-checkpoint.json", receipt)
    record("training.json", stats)
    print("Saved candidate", stats, flush=True)


def evaluate(stage):
    valid = read(ROOT / "valid.json")
    validate_keys(valid, 96)
    test = read(ROOT / "test-questions.json")
    transfer = read(ROOT / "transfer-questions.json")
    if (len(transfer) != 96 or len({r["id"] for r in transfer}) != 96
            or any(set(r) != {"id", "problem", "a", "b"} for r in transfer)):
        raise ValueError("Expected only questions and paired choices in the transfer file")
    if (len(test) != 192 or len({r["id"] for r in test}) != len(test)
            or any(set(r) != {"id", "problem", "a", "b"} for r in test)):
        raise ValueError("Expected only questions and paired choices in the test file")
    model, tok = load(PILOT if stage == "baseline" else OUT / "adapter")
    generate(model, tok, [("warm", messages("What is two plus three?", "2+3", "2+4"))], LIMIT)
    for split, rows in (("valid", valid), ("test", test), ("transfer", transfer)):
        result = generate(model, tok, [(r["id"], chat(r)) for r in rows], LIMIT)
        record(f"{stage}-{split}.json", result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("baseline", "train", "candidate"))
    args = parser.parse_args()
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "0":
        raise RuntimeError("Use only the first free T4")
    for name, expected in read(ROOT / "inputs.json").items():
        if digest(ROOT / name) != expected:
            raise ValueError("Frozen input changed")
    OUT.mkdir(exist_ok=True)
    if args.stage == "train":
        train()
    else:
        evaluate(args.stage)


if __name__ == "__main__":
    main()
