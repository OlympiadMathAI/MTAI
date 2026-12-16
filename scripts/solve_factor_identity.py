"""Check one proposed factorization and optionally recalculate only its constant."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.calculator_tool import handle_request
from mtai.factor_identity import grade, messages
from scripts.evaluate_calculator import batch
from scripts.evaluate_local import save_json
from scripts.run_factor_proof import identity_study
from scripts.run_identity_rl import CONFIG_SHA, WEIGHT_SHA
from scripts.run_planner_rl import SHA, CONFIG
from scripts.sample_finite_rewards import load_checkpoint
from scripts.solve_planner import verify

RL_WEIGHTS = "be0d7042a28fb39473e59525516fb6beb597230caf98a63ba2983434467d8bb9"
RL_CONFIG = "6551398a6b154f47ef2596622beabfd6fbdd7bf5476632ed4077ac5bf9434d31"


def check_identity(row, raw, eos, *, calculator=False):
    """Keep the model's score separate from any verified arithmetic correction."""
    checks = grade(row, raw, eos)
    result = dict(raw=raw, eos=eos, model=checks, calculator=None, identity=None, source=None)
    if not checks["coefficients_ok"]:
        return result
    a, b, c, d, n = map(int, raw.split()[1:])
    if calculator:
        request = handle_request(f"calc({row['s']}+{b}*{d})")
        if request["status"] != "computed":
            raise ValueError("Unexpected arithmetic failure")
        n = int(request["value"])
        result["calculator"] = request
    elif not checks["valid"]:
        return result
    if (a*c, a*d, b*c, n-b*d) != (row["p"], row["q"], row["r"], row["s"]):
        raise ValueError("The expanded expression does not match the problem")
    result["source"] = "model" if checks["valid"] else "calculator_correction"
    result["identity"] = f"({a}x - {b})({c}y - {d}) = {n}"
    return result


def solve(row, adapter, output, threads=5, calculator=False):
    if threads < 1:
        raise ValueError("Expected a positive number of threads")
    chat = messages(row)
    receipt = verify(adapter, "factor identity")
    step = receipt.get("step")
    pinned = {
        14: (SHA, CONFIG),
        identity_study().steps: (WEIGHT_SHA, CONFIG_SHA),
        24: (RL_WEIGHTS, RL_CONFIG),
    }
    if type(step) is not int or step not in pinned:
        raise ValueError("Use Pilot 004, Identity 004 or Identity RL 005")
    if (receipt["adapter_sha256"], receipt["config_sha256"]) != pinned[step]:
        raise ValueError(f"Unexpected step {step} identity adapter")
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Use an empty output directory")
    model, tok = load_checkpoint(adapter, receipt, threads)
    generated, = batch(output / "completion.json", model, tok, [(row["id"], row)], [chat],
                       identity_study().limit)
    result = check_identity(row, generated["raw"], generated["eos"], calculator=calculator)
    result.update(problem=row, prompt=chat[-1]["content"], adapter=receipt)
    save_json(output / "result.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--equation", required=True, type=int, nargs=4, metavar=("P", "Q", "R", "S"),
                        help="Pxy - Qx - Ry = S")
    parser.add_argument("--calculator", action="store_true", help="Allow recalculation of the constant")
    parser.add_argument("--alternate", action="store_true")
    parser.add_argument("--threads", type=int, default=5)
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    p, q, r, s = args.equation
    row = dict(id="local", p=p, q=q, r=r, s=s, alternate=args.alternate)
    try:
        result = solve(row, args.adapter, args.output, args.threads, args.calculator)
    except (OSError, ValueError, RuntimeError, ImportError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(result["prompt"])
    print("Unassisted check", result["model"]["reason"])
    if result["identity"]:
        print("Verified identity", result["identity"])
        if result["source"] == "calculator_correction":
            print("The calculator corrected the constant. The model-only answer failed.")
    else:
        print("No verified identity.")
    print("Saved in", args.output.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
