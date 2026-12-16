"""Generate one guided factorization certificate locally. Only render verified steps."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.factor_proof import grade, messages
from scripts.evaluate_calculator import batch
from scripts.evaluate_local import save_json
from scripts.run_factor_proof import LIMIT
from scripts.run_planner_rl import SHA, CONFIG
from scripts.sample_finite_rewards import load_checkpoint
from scripts.solve_planner import verify


def explain(row, raw, eos):
    """Expand the model's accepted rows into a short proof. Never fill in a missing row."""
    if not grade(row, raw, eos)["valid"]:
        raise ValueError("An incomplete certificate cannot be rendered as a proof")
    first, *lines = raw.strip().splitlines()
    a, b, c, d, n = map(int, first.split()[1:])
    factors = lambda t, h, z: ("" if t == 1 else str(t)) + z + (f" - {h}" if h else "")
    left, right = factors(a, b, "x"), factors(c, d, "y")
    pairs, solutions = [], []
    for line in lines:
        u, v, *values = line.split()
        pairs.append(f"({u}, {v})")
        if values != ["-"]:
            solutions.append(f"({values[0]}, {values[1]})")
    text = [
        f"Factoring the equation gives ({left})({right}) = {n}.",
        "Both factors are positive for positive integers x and y.",
        f"Writing them as u and v, the positive divisors of {n} give every ordered pair (u, v).",
        ", ".join(pairs) + ".",
        f"Each pair determines x = (u + {b})/{a} and y = (v + {d})/{c}.",
        f"Keep only integer values with x >= {row['L']} and y >= {row['M']}.",
        ("The solutions are " + ", ".join(solutions) + ".") if solutions
        else "No ordered pair meets all the conditions.",
    ]
    return "\n".join(text)


def solve(row, adapter, output, threads):
    if threads < 1 or not 1 <= row["L"] <= 4 or not 1 <= row["M"] <= 4:
        raise ValueError("Use a positive thread count and lower bounds from 1 to 4")
    chat = messages(row)
    receipt = verify(adapter, "factorization")
    step = receipt.get("step")
    if type(step) is not int or step not in (14, 32):
        raise ValueError("Expected Pilot 004 step 14 or the step 32 factorization adapter")
    if step == 14 and (receipt["adapter_sha256"], receipt["config_sha256"]) != (SHA, CONFIG):
        raise ValueError("Pilot 004 files differ from the pinned checkpoint")
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Use a new or empty output directory")
    model, tok = load_checkpoint(adapter, receipt, threads)
    result, = batch(output / "completion.json", model, tok, [(row["id"], row)], [chat], LIMIT)
    raw, eos = result["raw"], result["eos"]
    checks = grade(row, raw, eos)
    proof = explain(row, raw, eos) if checks["valid"] else None
    saved = dict(prompt=chat[-1]["content"], problem=row, adapter=receipt,
                 raw=raw, eos=eos, checks=checks, rendered_proof=proof)
    save_json(output / "result.json", saved)
    return saved


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--equation", required=True, nargs=4, type=int,
                        metavar=("P", "Q", "R", "S"), help="Pxy - Qx - Ry = S")
    parser.add_argument("--bounds", nargs=2, type=int, default=[1, 1], metavar=("L", "M"))
    parser.add_argument("--alternate", action="store_true")
    parser.add_argument("--threads", type=int, default=5)
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    p, q, r, s = args.equation
    row = dict(id="local", p=p, q=q, r=r, s=s, L=args.bounds[0], M=args.bounds[1],
               alternate=args.alternate)
    try:
        result = solve(row, args.adapter, args.output, args.threads)
    except (OSError, ValueError, RuntimeError, ImportError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(result["prompt"])
    if result["checks"]["valid"]:
        print("Certificate verified by the arithmetic checker. The following text is templated.")
        print(result["rendered_proof"])
    else:
        print("No verified proof. Check failed at", result["checks"]["reason"])
    print("Saved in", args.output.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
