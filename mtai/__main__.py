"""Command-line entry point for the MTAI workflow."""

import argparse
import json
import os
from pathlib import Path
import sys

from mtai.arithmetic import check_sum
from mtai.calculator import calculate
from mtai.pipeline import SolveConfig, run_solve, run_verify


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="MTAI: generate candidates and check explicit Lean propositions.")
    commands = parser.add_subparsers(dest="command", required=True)
    calculator = commands.add_parser("calculate", help="Evaluate an exact arithmetic expression offline")
    calculator.add_argument("expression", help="Quoted expression using + - * / ^ %% and parentheses")
    arithmetic = commands.add_parser("check-sum", help="Calculate or check an integer sum locally")
    arithmetic.add_argument("--terms", type=int, nargs="+", required=True, help="Integers to add in order")
    claim = arithmetic.add_mutually_exclusive_group()
    claim.add_argument("--total", type=int, help="Check a proposed final sum")
    claim.add_argument("--totals", type=int, nargs="+",
                       help="Check running totals starting with the sum of the first two terms")
    solve = commands.add_parser("solve", help="Use local Qwen, optionally guided by Gemini ideas")
    problem = solve.add_mutually_exclusive_group(required=True)
    problem.add_argument("--problem")
    problem.add_argument("--problem-file", type=Path)
    model = solve.add_mutually_exclusive_group()
    model.add_argument("--adapter", type=Path)
    model.add_argument("--base-model")
    solve.add_argument("--revision")
    solve.add_argument("--offline", action="store_true", help="Cached local models only; excludes Gemini")
    solve.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    solve.add_argument("--threads", type=int, default=min(6, os.cpu_count() or 1),
                       help="CPU threads (default: up to 6)")
    solve.add_argument("--max-new-tokens", type=int, default=1024)
    solve.add_argument("--calculator", action="store_true",
                       help="Let Qwen request one exact local calculation before writing its answer")
    solve.add_argument("--gemini", action="store_true", help="Enable Gemini ideas (one request by default)")
    solve.add_argument("--gemini-replans", type=int, default=0,
                       help="Extra Gemini strategies after failed local repairs (0-3). Requires --gemini "
                            "and --statement-file. Sends the problem, previous ideas and a failure category.")
    solve.add_argument("--gemini-model", help="Available model ID, or set GEMINI_MODEL")
    solve.add_argument("--gemini-max-tokens", type=int, default=768)
    solve.add_argument("--solution-file", type=Path, help="Replay an existing informal candidate instead of generating one")
    solve.add_argument("--proof-repair-attempts", type=int, default=0,
                       help="Additional local Qwen repairs per strategy after rejection (0-3, default 0)")
    verify = commands.add_parser("verify", help="Check supplied Lean statement and proof without model/API use")
    for command in (solve, verify):
        command.add_argument("--statement-file", type=Path, required=command is verify,
                             help="User-reviewed Lean proposition expression, without a theorem declaration")
        command.add_argument("--proof-file", type=Path, required=command is verify,
                             help="Lean proof body; solve asks Qwen for a body if omitted")
        command.add_argument("--lean-executable", type=Path, help="Path to installed Lean executable")
        command.add_argument("--lean-timeout", type=float, default=30)
        command.add_argument("--output-root", type=Path, default=Path("outputs/mtai"))
    return parser


def _read(path: Path | None) -> str | None:
    if path is None:
        return None
    if path.stat().st_size > 1_000_000:
        raise ValueError("Input files must be at most 1 MB.")
    return path.read_text(encoding="utf-8-sig")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "calculate":
            print(json.dumps({"expression": args.expression, "value": calculate(args.expression)}, indent=2))
            return 0
        if args.command == "check-sum":
            result = check_sum(args.terms, total=args.total, totals=args.totals)
            print(json.dumps(result, indent=2))
            return 1 if result["status"] == "mismatch" else 0
        statement, proof = _read(args.statement_file), _read(args.proof_file)
        command = [str(args.lean_executable.resolve())] if args.lean_executable else None
        if args.command == "verify":
            result = run_verify(statement, proof, output_root=args.output_root,
                                lean_command=command, timeout_seconds=args.lean_timeout)
        else:
            result = run_solve(SolveConfig(
                problem=args.problem if args.problem is not None else _read(args.problem_file),
                output_root=args.output_root,
                adapter=args.adapter or (None if args.base_model else Path("outputs/math-soup")),
                base_model=args.base_model, revision=args.revision, offline=args.offline,
                device=args.device, max_new_tokens=args.max_new_tokens, threads=args.threads,
                use_calculator=args.calculator,
                use_gemini=args.gemini, gemini_model=args.gemini_model,
                gemini_replans=args.gemini_replans,
                gemini_max_tokens=args.gemini_max_tokens, statement=statement, proof=proof,
                solution=_read(args.solution_file), lean_command=command,
                timeout_seconds=args.lean_timeout,
                proof_repair_attempts=args.proof_repair_attempts,
            ))
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    # JSON escapes keep mathematical Unicode portable on legacy Windows consoles.
    # The saved result.json remains UTF-8 with readable mathematical symbols.
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return 0 if result["status"] in ("verified", "formal_statement_verified", "unverified") else 1


if __name__ == "__main__":
    raise SystemExit(main())
