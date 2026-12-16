"""Evaluate one matched GRPO continuation of the paired Identity Format 006 adapter."""

import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.factor_identity import messages
from scripts.run_factor_proof import identity_study
from scripts.run_identity_format import evaluation_inputs
from scripts.run_planner_rl import BASE, REV, OUT, digest, generate, load, read, record

START = ROOT / "identity006"
WEIGHTS = "651384b0960cfbc051b13e5e7e24e5644499eed32cd87d2f3eaa64d94a9da35d"
CONFIG = "599453d6a4e640bb07372e132672ee28e171cb6a7e0a3dd225e4ebca917756c8"
SIZES = dict(train=96, cases=24)


def check_start(path):
    receipt = dict(model=BASE, revision=REV, step=32, adapter_sha256=WEIGHTS, config_sha256=CONFIG)
    if (read(path / "pilot-checkpoint.json") != receipt
            or digest(path / "adapter_model.safetensors") != WEIGHTS
            or digest(path / "adapter_config.json") != CONFIG):
        raise ValueError("Expected the verified Identity Format 006 parent")


def check_splits(splits):
    from scripts.run_identity_format import validate_groups

    validate_groups(splits, SIZES)


def train(cases):
    from scripts.identity_soup import train as update, FORMAT_TENSORS

    rows = [dict(id=r["id"], case=r, messages=messages(r)) for r in cases]
    record("training-ids.json", [row["id"] for row in rows])
    model, tok = load(START, training=True)
    stats = update(model, tok, rows, OUT, parent="identity-format-006")
    path = OUT / "adapter"
    receipt = dict(model=BASE, revision=REV, step=stats["steps"],
                   adapter_sha256=digest(path / "adapter_model.safetensors"),
                   config_sha256=digest(path / "adapter_config.json"))
    if (stats["steps"] != 24 or stats["optimizer_steps"] != 24 or stats["changed_tensors"] < 1
            or stats["before_sha256"] != FORMAT_TENSORS or stats["mixed_groups"] < 1
            or receipt["adapter_sha256"] != stats["adapter_sha256"]
            or receipt["config_sha256"] != stats["config_sha256"]):
        raise ValueError("Unverified reinforcement update")
    record("adapter/pilot-checkpoint.json", receipt)
    record("training.json", stats)
    print("Saved candidate", stats["steps"], stats["adapter_sha256"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("baseline", "train", "candidate"))
    stage = parser.parse_args().stage
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "0":
        raise RuntimeError("Expose only the first free T4")
    for name, expected in read(ROOT / "inputs.json").items():
        if digest(ROOT / name) != expected:
            raise ValueError("Frozen inputs changed")
    check_start(START)
    splits = {name: read(ROOT / f"{name}.json") for name in SIZES}
    check_splits(splits)
    OUT.mkdir(exist_ok=True)
    if stage == "train":
        train(splits["train"])
        return
    items = evaluation_inputs(splits["cases"])
    model, tok = load(START if stage == "baseline" else OUT / "adapter")
    record(f"{stage}-test.json", generate(model, tok, items, identity_study().limit))


if __name__ == "__main__":
    main()
