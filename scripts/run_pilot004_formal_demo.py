"""Replay controlled or saved hosted proposals through the real MTAI Lean pipeline."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai.pipeline import SolveConfig, run_solve

FIXTURES = ROOT / "lean/examples/pilot004"
MODEL = "Qwen/Qwen2.5-Math-1.5B-Instruct"
REVISION = "aafeb0fc6f22cbf0eaeed126eff8be45b0360a35"


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def save(path: Path, obj) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write("\n")


def load_cases(directory: Path = FIXTURES) -> list[dict]:
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    cases = manifest["cases"]
    if len(cases) != 6 or len({c["id"] for c in cases}) != 6:
        raise ValueError("Expected six distinct reviewed demonstration cases")
    result = []
    for case in cases:
        if not re.fullmatch(r"[a-z][a-z0-9_]+", case["id"]):
            raise ValueError("Invalid case identifier")
        row = dict(case)
        for field, suffix in (("problem", "problem.txt"), ("statement", "statement"), ("proof", "proof")):
            raw = (directory / (case["id"] + "." + suffix)).read_bytes()
            if digest(raw) != case["files"][suffix]:
                raise ValueError("Changed reviewed fixture: " + case["id"] + "." + suffix)
            row[field] = raw.decode("utf-8").strip()
        if "initial.proof" in case["files"]:
            raw = (directory / (case["id"] + ".initial.proof")).read_bytes()
            if digest(raw) != case["files"]["initial.proof"]:
                raise ValueError("Changed repair-control fixture")
            row["initial_proof"] = raw.decode("utf-8").strip()
        row["statement_sha256"] = digest(row["statement"].encode())
        result.append(row)
    return result


def request_rows(cases: list[dict]) -> list[dict]:
    """Export only problems and fixed propositions: never reference proofs or results."""
    return [{key: c[key] for key in ("id", "problem", "statement", "statement_sha256")} for c in cases]


def load_responses(path: Path, cases: list[dict]) -> tuple[dict, dict]:
    if path.stat().st_size > 2_000_000:
        raise ValueError("Response bundle exceeds the demonstration size limit")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or data.get("phase") != "pilot004_formal_demo":
        raise ValueError("Wrong response bundle schema or purpose")
    if data.get("model") != MODEL or data.get("revision") != REVISION:
        raise ValueError("Response bundle must identify the pinned original Qwen base")
    if data.get("adapter") is not None:
        raise ValueError("This demonstration compares no adapters")
    records = data.get("responses", [])
    if len(records) != 6 or len({r.get("id") for r in records}) != 6:
        raise ValueError("Expected exactly six distinct saved responses")
    by_id = {r["id"]: r for r in records}
    if set(by_id) != {c["id"] for c in cases}:
        raise ValueError("Response case IDs differ from the reviewed formal statements")
    for case in cases:
        r = by_id[case["id"]]
        if r.get("statement_sha256") != case["statement_sha256"]:
            raise ValueError("Response does not match the exact reviewed proposition")
        for key in ("solution", "proof"):
            if not isinstance(r.get(key), str) or not r[key].strip() or len(r[key].encode()) > 32768:
                raise ValueError("Invalid or overlong saved " + key)
    return by_id, {"model": MODEL, "revision": REVISION, "adapter": None,
                   "response_bundle_sha256": digest(path.read_bytes()),
                   "provenance_scope": "Declared bundle identity; verify generation records separately."}


def run(output: Path, *, responses: Path | None = None, fixtures: Path = FIXTURES,
        lean_command: list[str] | None = None, verifier=None, timeout_seconds: float = 60) -> dict:
    cases = load_cases(fixtures)
    imported, provenance = load_responses(responses, cases) if responses else ({}, None)
    if not output.resolve().is_relative_to((ROOT / "outputs").resolve()):
        raise ValueError("Keep demonstration evidence under repository outputs")
    output.mkdir(parents=True, exist_ok=False)
    (output / "fixture-manifest.json").write_bytes((fixtures / "manifest.json").read_bytes())
    mode = "hosted_model_response_replay" if responses else "controlled_fixture"
    summary = {"schema_version": 1, "phase": "pilot004_formal_demo", "mode": mode,
               "model_inference_performed_here": False, "gemini_enabled": False,
               "verification_scope": "supplied_formal_statement_only",
               "original_problem_verified": False, "model_accuracy_benchmark": False,
               "fixture_manifest_sha256": digest((fixtures / "manifest.json").read_bytes()),
               "hosted_provenance": provenance, "cases": []}

    def no_provider(*args, **kwargs):
        raise AssertionError("Saved replay must never call Qwen or Gemini")

    for case in cases:
        if responses:
            proofs = [imported[case["id"]]["proof"]]
            solution = imported[case["id"]]["solution"]
        else:
            proofs = ([case["initial_proof"]] if case.get("initial_proof") else []) + [case["proof"]]
            solution = "Controlled demonstration fixture; no model-generated English solution."
        checked = {"id": case["id"], "category": case["category"],
                   "statement_sha256": case["statement_sha256"], "attempts": []}
        for proof in proofs:
            result = run_solve(SolveConfig(problem=case["problem"], output_root=output / case["id"],
                adapter=None, offline=True, solution=solution, statement=case["statement"], proof=proof,
                lean_command=lean_command, proof_repair_attempts=0, timeout_seconds=timeout_seconds),
                qwen_generator=no_provider, idea_generator=no_provider, verifier=verifier)
            if result["statement_sha256"] != case["statement_sha256"]:
                raise AssertionError("The formal statement changed during verification")
            checked["attempts"].append({"status": result["formal_verification"]["status"],
                "source": mode, "run_dir": str(Path(result["run_dir"]).relative_to(output.resolve())),
                "assumptions": result["formal_verification"].get("assumptions"),
                "result_sha256": digest((Path(result["run_dir"]) / "result.json").read_bytes())})
            if checked["attempts"][-1]["status"] != "rejected":
                break
        checked["status"] = checked["attempts"][-1]["status"]
        if not responses:
            observed = [a["status"] for a in checked["attempts"]]
            checked["expected_statuses"] = case["expected_statuses"]
            checked["control_passed"] = observed == case["expected_statuses"]
        summary["cases"].append(checked)
    summary["verified_statements"] = sum(c["status"] == "verified" for c in summary["cases"])
    summary["rejected_statements"] = sum(c["status"] == "rejected" for c in summary["cases"])
    summary["all_controls_passed"] = None if responses else all(c["control_passed"] for c in summary["cases"])
    summary["scope_note"] = ("Controlled positive, negative and fixed-repair fixtures test the wiring, not Qwen capability. "
        "Saved hosted responses are separate observed generations, not locally generated proof repairs. "
        "Only the exact supplied proposition is formally checked; this demonstration is not a math benchmark.")
    save(output / "summary.json", summary)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--controlled", action="store_true")
    mode.add_argument("--responses", type=Path)
    mode.add_argument("--export-requests", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--lean-executable", type=Path)
    parser.add_argument("--lean-timeout", type=float, default=60)
    args = parser.parse_args(argv)
    if args.export_requests:
        args.export_requests.parent.mkdir(parents=True, exist_ok=True)
        save(args.export_requests, request_rows(load_cases()))
        print("Exported six problem/proposition requests without proofs or expected results.")
        return 0
    if args.output_dir is None:
        parser.error("--output-dir is required for verification")
    result = run(args.output_dir, responses=args.responses,
                 lean_command=[str(args.lean_executable.resolve())] if args.lean_executable else None,
                 timeout_seconds=args.lean_timeout)
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return 0 if result["all_controls_passed"] is not False and not any(
        c["status"] in ("error", "unavailable", "timeout") for c in result["cases"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
