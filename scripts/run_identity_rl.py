"""Continue a verified Identity 004 adapter and compare both wordings of each equation."""

from collections import defaultdict
from pathlib import Path
import argparse
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.factor_identity import messages
from scripts.run_planner_rl import BASE, REV, OUT, digest, generate, load, read, record

START = ROOT / "identity004"
CONFIG_SHA = "d71f70bcede6ffc02141c24a81c59eac0c21d89a6a8a78a8bcaf87abe0b1f261"
WEIGHT_SHA = "ceab0ecc733668ee25643495f89604dd06bc9be176eff7880403369656fbedf9"
LIMIT = 24
COUNTS = dict(train=96, valid=24, test=128)


def check(rows, size):
    if len(rows) != size or len({r["id"] for r in rows}) != size:
        raise ValueError("Unexpected size or duplicate ID")
    matched = defaultdict(list)
    for case in rows:
        if set(case) != {"id", "p", "q", "r", "s", "alternate"}:
            raise ValueError("Only the equation, wording and identifier are allowed")
        messages(case)
        key = tuple(case[k] for k in ("p", "q", "r", "s"))
        matched[key].append(case["alternate"])
    if any(sorted(flags) != [False, True] for flags in matched.values()):
        raise ValueError("Each equation needs both wordings once")


def check_start(path):
    expected = dict(model=BASE, revision=REV, step=64, config_sha256=CONFIG_SHA, adapter_sha256=WEIGHT_SHA)
    if (read(path / "pilot-checkpoint.json") != expected
            or digest(path / "adapter_config.json") != CONFIG_SHA
            or digest(path / "adapter_model.safetensors") != WEIGHT_SHA):
        raise ValueError("Identity 004 starting checkpoint mismatch")


def train():
    from scripts.identity_soup import train as update

    cases = read(ROOT / "train.json")
    check(cases, COUNTS["train"])
    rows = [dict(id=r["id"], case=r, messages=messages(r)) for r in cases]
    record("training-ids.json", [r["id"] for r in cases])
    model, tok = load(START, training=True)
    stats = update(model, tok, rows, OUT)
    path = OUT / "adapter"
    receipt = dict(model=BASE, revision=REV, step=stats["steps"],
                   adapter_sha256=digest(path / "adapter_model.safetensors"),
                   config_sha256=digest(path / "adapter_config.json"))
    if (stats["changed_tensors"] < 1 or stats["mixed_groups"] < 1 or stats["steps"] != 24
            or stats["optimizer_steps"] != 24 or receipt["adapter_sha256"] != stats["adapter_sha256"]
            or receipt["config_sha256"] != stats["config_sha256"]):
        raise ValueError("Unverified GRPO update")
    record("adapter/pilot-checkpoint.json", receipt)
    record("training.json", stats)
    print("Saved candidate", stats, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("baseline", "train", "candidate"))
    stage = parser.parse_args().stage
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "0":
        raise RuntimeError("Use only the first free T4")
    for name, expected in read(ROOT / "inputs.json").items():
        if digest(ROOT / name) != expected:
            raise ValueError("Experiment inputs changed")
    check_start(START)
    OUT.mkdir(exist_ok=True)
    if stage == "train":
        train()
        return
    model, tok = load(START if stage == "baseline" else OUT / "adapter")
    for split in ("valid", "test"):
        cases = read(ROOT / f"{split}.json")
        check(cases, COUNTS[split])
        result = generate(model, tok, [(r["id"], messages(r)) for r in cases], LIMIT)
        record(f"{stage}-{split}.json", result)


if __name__ == "__main__":
    main()
