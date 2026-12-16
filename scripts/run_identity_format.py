"""Learn matched factorization prompts, then measure five wordings of each held-out equation."""

import argparse
from collections import defaultdict
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai import factor_identity as task
from mtai.identity_format import FORMATS, normalize, render
from scripts.run_factor_proof import check, identity_study, sample
from scripts.run_planner_rl import BASE, REV, OUT, digest, generate, load, read, record

START = ROOT / "identity005"
WEIGHTS = "be0d7042a28fb39473e59525516fb6beb597230caf98a63ba2983434467d8bb9"
CONFIG = "6551398a6b154f47ef2596622beabfd6fbdd7bf5476632ed4077ac5bf9434d31"
START_TENSORS = "b08b9d14649fa96c9ac94a649b1bde0e9333e671d6995943fe7b59da40b677c2"
SIZES = dict(train=128, probe=16, cases=24)


def check_start(path):
    required = dict(model=BASE, revision=REV, step=24, adapter_sha256=WEIGHTS, config_sha256=CONFIG)
    if (read(path / "pilot-checkpoint.json") != required
            or digest(path / "adapter_model.safetensors") != WEIGHTS
            or digest(path / "adapter_config.json") != CONFIG):
        raise ValueError("Expected the verified Identity RL 005 parent")


def check_splits(splits):
    validate_groups(splits, SIZES)


def validate_groups(splits, sizes):
    """Check the fixed study counts and keep each equation family in one split."""
    if splits.keys() != sizes.keys():
        raise ValueError("Missing or extra splits")
    families, ids = set(), set()
    for name, size in sizes.items():
        rows = splits[name]
        check(rows, size, identity_study())
        groups = defaultdict(list)
        for row in rows:
            if row["id"] in ids:
                raise ValueError("Repeated ID")
            ids.add(row["id"])
            groups[tuple(row[k] for k in "pqrs")].append(row["alternate"])
        expected = {"train": [False, True], "probe": [True], "cases": [False]}[name]
        for (p, q, r, _), forms in groups.items():
            if sorted(forms) != expected:
                raise ValueError("Missing or repeated wording")
            family = p, min(q, r), max(q, r)
            if family in families:
                raise ValueError("Reused equation family, including variable swaps")
            families.add(family)


def evaluation_inputs(cases):
    """Deduplicate normalized requests by reusing their exact ordinary prompt."""
    result = []
    seen = set()
    for row in cases:
        chat = task.messages(row)
        ordinary = chat[-1]["content"]
        for form in FORMATS:
            text = render(row, form)
            if text in seen or normalize(text) != ordinary:
                raise ValueError("Duplicate input or failed normalization")
            seen.add(text)
            result.append((row["id"] + "-" + form, [chat[0], dict(role="user", content=text)]))
    return result


def train(rows):
    from scripts.factor_soup import train as update

    examples = [dict(prompt=task.messages(r), answer=task.solution(r)) for r in rows]
    record("training-ids.json", [r["id"] for r in rows])
    model, tok = load(START, training=True)
    # This existing schedule runs 128 supervised examples for two epochs.
    stats = update(model, tok, examples, OUT, schedule="certificate")
    path = OUT / "adapter"
    receipt = dict(model=BASE, revision=REV, step=stats["steps"],
                   adapter_sha256=digest(path / "adapter_model.safetensors"),
                   config_sha256=digest(path / "adapter_config.json"))
    if (stats["steps"] != 32 or stats["optimizer_steps"] != 32 or stats["changed_tensors"] < 1
            or stats["before_sha256"] != START_TENSORS
            or receipt["adapter_sha256"] != stats["adapter_sha256"]
            or receipt["config_sha256"] != stats["config_sha256"]):
        raise ValueError("Unverified paired training update")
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
    if stage == "candidate":
        sample(model, tok, splits["probe"], identity_study())


if __name__ == "__main__":
    main()
