"""Compare raw exact rewards with accepting a tool's repaired factor-pair list."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai.finite_checks import reference
from mtai.finite_rewards import exact_reward
from scripts.evaluate_local import digest, save_json
from scripts.replay_pair_repair import replay


def audit_row(case, draft, result):
    if case["kind"] != "pairs" or {"case": case, **replay(case, draft)} != result:
        raise ValueError("Repair replay differs from saved result")
    params = tuple(case["params"])
    n, lo, hi = params
    expected = set(map(tuple, reference("pairs", params)))
    raw = exact_reward("pairs", params, draft["text"], eos=draft["eos"])
    returned = result["status"] != "abstained"
    if raw != int(result["status"] == "kept"):
        raise ValueError("Raw reward differs from the original check")
    parsed = draft["check"]["parsed"]
    counts = Counter(cases=1, raw_reward=raw, accepted=int(returned),
                     extra_credit_if_repaired=int(returned and not raw))
    if parsed is not None:
        offered = set(map(tuple, parsed))
        counts["complete_after_filtering"] = int(expected <= offered)
        if returned and not raw:
            counts["repaired_with_invalid_extras"] = int(bool(offered - expected))
            counts["repaired_with_wrong_product"] = int(any(x*y != n for x, y in offered))
            counts["repaired_with_bound_violation"] = int(any(x < lo or y < hi for x, y in offered))
    return "nonempty" if expected else "empty", counts


def audit(run):
    manifest = json.loads((run / "manifest.json").read_bytes())
    replay_path = run / "pair-replay.json"
    saved = json.loads(replay_path.read_bytes())
    if saved["manifest_sha256"] != digest(run / "manifest.json"):
        raise ValueError("Manifest changed after replay")
    cases = manifest["cases"]
    size = manifest["batch"]
    report = {"replay_sha256": digest(replay_path)}
    for name in ("pilot", "base"):
        rows = []
        for start in range(0, len(cases), size):
            path = run / f"{name}-{start:03d}.json"
            if digest(path) != saved["inputs"][path.name]:
                raise ValueError("Batch changed after replay")
            batch = json.loads(path.read_bytes())
            if [r["case"] for r in batch] != cases[start:start+size]:
                raise ValueError("Unexpected batch contents")
            rows.extend(r for r in batch if r["case"]["kind"] == "pairs")
        groups = {"nonempty": Counter(), "empty": Counter()}
        for row, result in zip(rows, saved[name]["rows"], strict=True):
            group, counts = audit_row(row["case"], row["draft"], result)
            groups[group].update(counts)
        report[name] = groups
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Run directory containing pair-replay.json")
    directory = parser.parse_args().run
    report = audit(directory)
    save_json(directory / "pair-rewards.json", report)
    print(json.dumps(report, indent=2))
