"""Research only. Rank two supplied arithmetic expressions offline in both orders."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.calculator_tool import handle_request
from mtai.selector_policy import choice, messages
from scripts.evaluate_calculator import batch
from scripts.evaluate_local import save_json
from scripts.run_planner_rl import CONFIG, SHA
from scripts.sample_finite_rewards import load_checkpoint
from scripts.solve_planner import verify


def select(*, problem, a, b, adapter, output, threads=5):
    problem, a, b = problem.strip(), a.strip(), b.strip()
    if threads < 1:
        raise ValueError("Use a positive thread count")
    if "".join(a.split()) == "".join(b.split()):
        raise ValueError("Supply two distinct expressions")
    # messages checks both expressions with the bounded calculator before model loading.
    chats = [messages(problem, a, b), messages(problem, b, a)]
    receipt = verify(adapter, "selector")
    step = receipt.get("step")
    if type(step) is not int or step not in (14, 96):
        raise ValueError("Expected Pilot 004 step 14 or the step 96 selector")
    if step == 14 and (receipt["adapter_sha256"], receipt["config_sha256"]) != (SHA, CONFIG):
        raise ValueError("Pilot 004 files differ from the pinned checkpoint")
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Use a new or empty output directory")

    model, tok = load_checkpoint(adapter, receipt, threads)
    items = [("AB", problem), ("BA", problem)]
    rows = batch(output / "orders.json", model, tok, items, chats, 3)
    orders = {}
    for (order, _), row, chat in zip(items, rows, chats, strict=True):
        if row["id"] != order:
            raise ValueError("Unexpected candidate order")
        label = choice(row["raw"], row["eos"])
        original = order["AB".index(label)] if label else None
        orders[order] = dict(raw=row["raw"], eos=row["eos"], displayed_choice=label,
                             original_choice=original, messages=chat)

    first, second = (orders[k]["original_choice"] for k in ("AB", "BA"))
    reason = None
    if first is None or second is None:
        reason = "invalid_or_incomplete"
    elif first != second:
        reason = "order_disagreement"
    candidates = {"A": a, "B": b}
    selection = first if reason is None else None
    expression = candidates.get(selection)
    value = handle_request(f"calc({expression})")["value"] if selection else None
    result = dict(status="selected" if selection else "abstained", reason=reason,
                  selection=selection, expression=expression, value=value, verified=False,
                  problem=problem, candidates=candidates, selector=receipt, orders=orders,
                  run_dir=str(output.resolve()))
    save_json(output / "result.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem", required=True)
    parser.add_argument("--a", required=True, help="First expression, e.g. 8+3")
    parser.add_argument("--b", required=True, help="Second expression, e.g. 8-3")
    parser.add_argument("--adapter", type=Path, required=True, help="Pilot 004 or selector RL 002 directory")
    parser.add_argument("--output", type=Path, required=True, help="New or empty directory")
    parser.add_argument("--threads", type=int, default=5)
    try:
        result = select(**vars(parser.parse_args(argv)))
    except (OSError, ValueError, RuntimeError, ImportError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    keys = ("status", "reason", "selection", "expression", "value", "verified", "run_dir")
    print(json.dumps({k: result[k] for k in keys}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
