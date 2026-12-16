"""Check one proposed factorization and optionally recalculate only its constant."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.calculator_tool import handle_request
from mtai.factor_identity import grade, messages
from mtai.identity_format import normalize
from scripts.evaluate_calculator import batch
from scripts.evaluate_local import save_json
from scripts.run_factor_proof import identity_study
from scripts.run_identity_rl import CONFIG_SHA, WEIGHT_SHA
from scripts.run_planner_rl import SHA, CONFIG
from scripts.sample_finite_rewards import load_checkpoint
from scripts.solve_planner import verify

RL_WEIGHTS = "be0d7042a28fb39473e59525516fb6beb597230caf98a63ba2983434467d8bb9"
RL_CONFIG = "6551398a6b154f47ef2596622beabfd6fbdd7bf5476632ed4077ac5bf9434d31"
FORMAT_WEIGHTS = "651384b0960cfbc051b13e5e7e24e5644499eed32cd87d2f3eaa64d94a9da35d"
FORMAT_CONFIG = "599453d6a4e640bb07372e132672ee28e171cb6a7e0a3dd225e4ebca917756c8"
PAIRED_RL_WEIGHTS = "976b02af95e33e02e1d6f569f1111d83fcc6656a6e96ea7175ecd2e7a8a0f8a6"
PAIRED_RL_CONFIG = "a24de040a3ee2a002181f1cadfa36b29b6ae83cf8e7610f7c957cf1729b9f161"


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


def solve(row, adapter, output, threads=5, calculator=False, *, normalize_input=False):
    if threads < 1:
        raise ValueError("Expected a positive number of threads")
    chat = messages(row)
    original = chat[-1]["content"]
    if normalize_input:
        rewritten = normalize(original)
        if rewritten != messages(dict(row, alternate=False))[-1]["content"]:
            raise ValueError("The normalized equation differs from the input")
        chat[-1]["content"] = rewritten
    receipt = verify(adapter, "factor identity")
    step = receipt.get("step")
    pinned = {
        14: {(SHA, CONFIG)},
        identity_study().steps: {(WEIGHT_SHA, CONFIG_SHA)},
        24: {(RL_WEIGHTS, RL_CONFIG), (PAIRED_RL_WEIGHTS, PAIRED_RL_CONFIG)},
        32: {(FORMAT_WEIGHTS, FORMAT_CONFIG)},
    }
    if type(step) is not int or step not in pinned:
        raise ValueError("Expected a supported factor identity checkpoint")
    if (receipt["adapter_sha256"], receipt["config_sha256"]) not in pinned[step]:
        raise ValueError(f"Unexpected step {step} identity adapter")
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Use an empty output directory")
    model, tok = load_checkpoint(adapter, receipt, threads)
    generated, = batch(output / "completion.json", model, tok, [(row["id"], row)], [chat],
                       identity_study().limit)
    result = check_identity(row, generated["raw"], generated["eos"], calculator=calculator)
    result.update(problem=row, original_prompt=original, prompt=chat[-1]["content"],
                  normalization_requested=normalize_input, rewritten=original != chat[-1]["content"],
                  adapter=receipt)
    save_json(output / "result.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--equation", required=True, type=int, nargs=4, metavar=("P", "Q", "R", "S"),
                        help="Pxy - Qx - Ry = S")
    parser.add_argument("--calculator", action="store_true", help="Allow recalculation of the constant")
    parser.add_argument("--alternate", action="store_true")
    parser.add_argument("--normalize", action="store_true", help="Rewrite to ordinary form before generation")
    parser.add_argument("--threads", type=int, default=5)
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    p, q, r, s = args.equation
    row = dict(id="local", p=p, q=q, r=r, s=s, alternate=args.alternate)
    try:
        result = solve(row, args.adapter, args.output, args.threads, args.calculator,
                       normalize_input=args.normalize)
    except (OSError, ValueError, RuntimeError, ImportError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if result["rewritten"]:
        print("Original", result["original_prompt"])
        print("Rewritten", result["prompt"])
    else:
        print(result["prompt"])
    print("Before calculator", result["model"]["reason"])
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
