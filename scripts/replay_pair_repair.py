"""Replay a deterministic factor-pair repair on saved first drafts, without new inference."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai.finite_checks import check
from scripts.evaluate_local import digest, save_json
from scripts.evaluate_finite_revision import score


def repair_pairs(params, pairs):
    """Use only factors the draft supplied. Either order may satisfy the bounds."""
    product, min_x, min_y = params
    valid = set()
    for a, b in pairs:
        if a * b != product:
            continue
        for x, y in ((a, b), (b, a)):
            if x >= min_x and y >= min_y:
                valid.add((x, y))
    return [list(pair) for pair in sorted(valid)]


def replay(case, draft):
    if case["kind"] != "pairs":
        raise ValueError("Expected an ordered factor-pair task")
    original = score(case, draft)
    if original != draft["check"]:
        raise ValueError("Draft grade differs from the saved result")
    if original["verdict"] == "unknown":
        return {"status": "abstained", "reason": original["feedback"]}
    if original["verdict"] == "pass":
        return {"status": "kept", "answer": original["parsed"]}
    params = tuple(case["params"])
    proposed = repair_pairs(params, original["parsed"])
    checked = check("pairs", params, json.dumps(proposed))
    if checked["verdict"] != "pass":
        return {"status": "abstained", "reason": checked["feedback"]}
    return {"status": "repaired", "answer": proposed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Completed evaluate_finite_revision.py output directory")
    args = parser.parse_args()
    manifest = json.loads((args.run / "manifest.json").read_bytes())
    cases = manifest["cases"]
    size = manifest["batch"]
    result = {"manifest_sha256": digest(args.run / "manifest.json"), "inputs": {}}
    for model in ("pilot", "base"):
        rows = []
        for start in range(0, len(cases), size):
            path = args.run / f"{model}-{start:03d}.json"
            batch = json.loads(path.read_bytes())
            if [row["case"] for row in batch] != cases[start:start + size]:
                raise ValueError("Unexpected batch contents")
            result["inputs"][path.name] = digest(path)
            for row in batch:
                if row["case"]["kind"] == "pairs":
                    rows.append({"case": row["case"], **replay(row["case"], row["draft"])})
        if not rows:
            raise ValueError("This run has no pair tasks")
        counts = {key: sum(row["status"] == key for row in rows)
                  for key in ("kept", "repaired", "abstained")}
        print(model, counts)
        result[model] = {"counts": counts, "rows": rows}
    save_json(args.run / "pair-replay.json", result)


if __name__ == "__main__":
    main()
