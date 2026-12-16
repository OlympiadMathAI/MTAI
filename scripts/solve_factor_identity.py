"""Check a proposed factorization with optional arithmetic help and a variable-swap retry."""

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


def _certificate(attempt, *, swap=False):
    """Use the checked values from this attempt, including any corrected constant."""
    if attempt["identity"] is None:
        raise ValueError("A verified identity is required")
    a, b, c, d, n = attempt["raw"].split()[1:]
    if attempt["calculator"] is not None:
        n = int(attempt["calculator"]["value"])
    return f"F {c} {d} {a} {b} {n}" if swap else f"F {a} {b} {c} {d} {n}"


def _mirror_attempt(row, model, tok, output, calculator):
    """Ask a fresh question with x and y swapped, then check both orientations."""
    mirror = dict(row, q=row["r"], r=row["q"])
    chat = messages(mirror)
    generated, = batch(output / "mirror-completion.json", model, tok, [(mirror["id"], mirror)],
                       [chat], identity_study().limit)
    retry = check_identity(mirror, generated["raw"], generated["eos"], calculator=calculator)
    retry.update(problem=mirror, prompt=chat[-1]["content"], status="failed", mapped_identity=None)
    if retry["identity"] is None:
        return retry

    # Swap both factors back, carrying forward only the verified constant.
    mapped = check_identity(row, _certificate(retry, swap=True), retry["eos"])
    if mapped["identity"] is None:
        raise ValueError("The mirrored answer failed verification in the original variables")
    retry.update(status="verified", mapped_identity=mapped["identity"])
    return retry


def _complete(row, result, bounds):
    from mtai.identity_solutions import positive_solutions

    retry = result.get("mirror_retry", {})
    swapped = result["identity"] is None
    if swapped and retry.get("status") != "verified":
        return None
    attempt = retry if swapped else result
    certificate = _certificate(attempt, swap=swapped)
    answer = positive_solutions(row, certificate, *bounds)
    answer.update(identity_attempt="mirror" if swapped else "primary", identity_source=attempt["source"])
    return answer


def solve(row, adapter, output, threads=5, calculator=False, *, normalize_input=False, mirror_retry=False,
          solution_bounds=None, lean=False):
    if threads < 1:
        raise ValueError("Expected a positive number of threads")
    if solution_bounds is not None and (
            not isinstance(solution_bounds, (list, tuple)) or len(solution_bounds) != 2
            or any(type(bound) is not int or not 1 <= bound <= 999 for bound in solution_bounds)):
        raise ValueError("Expected two positive lower bounds from 1 to 999")
    if lean and solution_bounds is None:
        raise ValueError("--lean requires --positive-solutions MIN_X MIN_Y")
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
    if mirror_retry:
        if result["identity"] is not None:
            result["mirror_retry"] = {"status": "primary_verified"}
        elif row["q"] == row["r"]:
            result["mirror_retry"] = {"status": "symmetric"}
        else:
            effective = dict(row, alternate=False) if normalize_input else row
            result["mirror_retry"] = _mirror_attempt(effective, model, tok, output, calculator)
    if solution_bounds is not None:
        result["solution_bounds"] = list(solution_bounds)
        result["exact_completion"] = _complete(row, result, solution_bounds)
        if result["exact_completion"] is not None:
            (output / "proof.md").write_text(result["exact_completion"]["proof"], encoding="utf-8")
        if lean:
            answer = result["exact_completion"]
            if answer is None:
                result["lean"] = {"status": "skipped", "reason": "no_verified_identity"}
            else:
                from mtai.identity_lean import render_solution_set
                from mtai.lean_verifier import verify_proof

                statement, proof = render_solution_set(row, answer["certificate"], *solution_bounds,
                                                       answer["solutions"])
                result["lean"] = verify_proof(statement, proof, work_dir=output / "lean")
    save_json(output / "result.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--equation", required=True, type=int, nargs=4, metavar=("P", "Q", "R", "S"),
                        help="Pxy - Qx - Ry = S")
    parser.add_argument("--calculator", action="store_true", help="Allow recalculation of the constant")
    parser.add_argument("--alternate", action="store_true")
    parser.add_argument("--normalize", action="store_true", help="Rewrite to ordinary form before generation")
    parser.add_argument("--mirror-retry", action="store_true",
                        help="Retry a failed identity once with x and y exchanged")
    parser.add_argument("--positive-solutions", type=int, nargs=2, metavar=("MIN_X", "MIN_Y"),
                        help="Use exact divisor enumeration after verification, with inclusive lower bounds")
    parser.add_argument("--lean", action="store_true",
                        help="Check the complete solution set in Lean 4. Requires --positive-solutions")
    parser.add_argument("--threads", type=int, default=5)
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    p, q, r, s = args.equation
    row = dict(id="local", p=p, q=q, r=r, s=s, alternate=args.alternate)
    try:
        result = solve(row, args.adapter, args.output, args.threads, args.calculator,
                       normalize_input=args.normalize, mirror_retry=args.mirror_retry,
                       solution_bounds=args.positive_solutions, lean=args.lean)
    except (OSError, ValueError, RuntimeError, ImportError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if result["rewritten"]:
        print("Original", result["original_prompt"])
        print("Rewritten", result["prompt"])
    else:
        print(result["prompt"])
    if args.mirror_retry:
        print("First response", ascii(result["raw"]))
    print("Before calculator", result["model"]["reason"])
    if result["identity"]:
        print("Verified identity", result["identity"])
        if result["source"] == "calculator_correction":
            print("The calculator corrected the constant. The model-only answer failed.")
    elif args.mirror_retry and result["mirror_retry"]["status"] == "symmetric":
        print("No verified identity. Swapping x and y would repeat the same prompt.")
    elif args.mirror_retry:
        retry = result["mirror_retry"]
        print("First answer failed. Retried with x and y exchanged.")
        print(retry["prompt"])
        print("Retry response", ascii(retry["raw"]))
        print("Retry before calculator", retry["model"]["reason"])
        if retry["mapped_identity"]:
            print("Verified retry in original variables", retry["mapped_identity"])
            if retry["source"] == "calculator_correction":
                print("The calculator corrected the retry constant.")
        else:
            print("No verified identity.")
    else:
        print("No verified identity.")
    if args.positive_solutions:
        answer = result["exact_completion"]
        if answer is None:
            print("Divisor check skipped because no identity passed.")
        else:
            print("Solutions from exact divisor enumeration", answer["solutions"])
            print("The arithmetic checker wrote proof.md.")
    print("Saved in", args.output.resolve())
    if args.lean:
        print("Lean solution set check", result["lean"]["status"])
        if result["lean"]["status"] != "verified":
            print("No formal verification. See result.json for details.")
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
