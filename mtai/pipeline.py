"""Artifact-preserving orchestration with explicit verification boundaries."""

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import tempfile
from typing import Callable

from mtai.providers import ProviderError, generate_ideas, generate_qwen


@dataclass(frozen=True)
class SolveConfig:
    problem: str
    output_root: Path = Path("outputs/mtai")
    adapter: Path | None = Path("outputs/math-soup")
    base_model: str | None = None
    revision: str | None = None
    offline: bool = False
    device: str = "auto"
    max_new_tokens: int = 1024
    threads: int | None = min(6, os.cpu_count() or 1)
    use_gemini: bool = False
    gemini_model: str | None = None
    gemini_max_tokens: int = 768
    statement: str | None = None
    proof: str | None = None
    solution: str | None = None
    lean_command: list[str] | None = None
    timeout_seconds: float = 30


def _redact(text: str) -> str:
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "HF_TOKEN", "HUGGING_FACE_HUB_TOKEN"):
        secret = os.environ.get(name)
        if secret:
            text = text.replace(secret, "[REDACTED]")
    return text


def _save_text(directory: Path, name: str, text: str) -> None:
    (directory / name).write_text(_redact(text), encoding="utf-8")


def _save_result(directory: Path, result: dict) -> dict:
    safe_result = json.loads(_redact(json.dumps(result, ensure_ascii=False)))
    (directory / "result.json").write_text(
        json.dumps(safe_result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
    )
    return safe_result


def _new_run(output_root: Path) -> Path:
    output_root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-")
    return Path(tempfile.mkdtemp(prefix=stamp, dir=output_root)).resolve()


def _validate(config: SolveConfig) -> None:
    if not config.problem.strip():
        raise ValueError("The problem statement cannot be empty.")
    if config.offline and config.use_gemini:
        raise ValueError("--offline cannot be combined with --gemini.")
    if config.proof is not None and config.statement is None:
        raise ValueError("A proof requires a reviewed formal statement (--statement-file).")
    if config.statement is not None and not config.statement.strip():
        raise ValueError("The formal statement cannot be empty.")
    if config.proof is not None and not config.proof.strip():
        raise ValueError("The proof cannot be empty.")
    if config.solution is not None and not config.solution.strip():
        raise ValueError("The saved candidate cannot be empty.")
    if not 1 <= config.max_new_tokens <= 4096:
        raise ValueError("--max-new-tokens must be between 1 and 4096.")
    if not 1 <= config.gemini_max_tokens <= 4096:
        raise ValueError("--gemini-max-tokens must be between 1 and 4096.")
    if config.threads is not None and config.threads < 1:
        raise ValueError("--threads must be positive.")
    if not math.isfinite(config.timeout_seconds) or not 0 < config.timeout_seconds <= 300:
        raise ValueError("--lean-timeout must be greater than 0 and at most 300 seconds.")
    if config.base_model and config.adapter:
        raise ValueError("Choose an adapter or a base model, not both.")
    if config.device not in ("auto", "cpu", "cuda"):
        raise ValueError("The device must be auto, cpu, or cuda.")
    if config.use_gemini and config.solution is not None:
        raise ValueError("Gemini ideas are not used when replaying --solution-file; omit --gemini.")


def _model_metadata(config: SolveConfig) -> dict:
    """Record known local model provenance without loading ML libraries or weights."""
    metadata = {"adapter": str(config.adapter) if config.adapter else None,
                "base_model": config.base_model, "revision": config.revision,
                "offline": config.offline, "device": config.device,
                "max_new_tokens": config.max_new_tokens, "threads": config.threads}
    if config.adapter is not None:
        try:
            adapter = json.loads((config.adapter / "adapter_config.json").read_text(encoding="utf-8"))
            metadata["base_model"] = adapter.get("base_model_name_or_path")
            metadata["revision"] = adapter.get("revision") or config.revision
            manifest_path = config.adapter / "training_manifest.json"
            if manifest_path.is_file():
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                metadata["revision"] = manifest.get("model_revision") or metadata["revision"]
        except (OSError, ValueError, TypeError, AttributeError):
            # The actual model loader reports invalid adapters. Saved replay can still run.
            metadata["provenance_available"] = False
        else:
            metadata["provenance_available"] = True
    return metadata


def extract_proof_body(text: str) -> str:
    """Accept a whole proof or one fenced block, never select a hidden partial block."""
    text = text.strip()
    if "```" in text:
        match = re.fullmatch(r"```(?:lean|lean4)?\s*\n(.*?)\n```", text, flags=re.DOTALL)
        if not match or "```" in match.group(1):
            raise ValueError("Expected only one Lean proof body, without surrounding prose.")
        text = match.group(1).strip()
    if not text:
        raise ValueError("The Lean proof body is empty.")
    return text


def _verify(statement: str, proof: str, *, directory: Path, lean_command: list[str] | None,
            timeout_seconds: float, verifier: Callable | None) -> dict:
    if verifier is None:
        from mtai.lean_verifier import verify_proof
        verifier = verify_proof
    return verifier(statement, proof, lean_command=lean_command,
                    timeout_seconds=timeout_seconds, work_dir=directory / "lean")


def run_solve(config: SolveConfig, *, idea_generator: Callable = generate_ideas,
              qwen_generator: Callable = generate_qwen, verifier: Callable | None = None) -> dict:
    """Run optional ideas, a local/saved candidate, and optional formal checking."""
    _validate(config)
    directory = _new_run(config.output_root)
    candidate_generated = config.solution is None
    proof_generated = config.statement is not None and config.proof is None
    model_metadata = _model_metadata(config) if candidate_generated or proof_generated else None
    result = {
        "schema_version": 1, "mode": "solve", "status": "running", "run_dir": str(directory),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "original_problem_verified": False,
        "verification_scope": "supplied_formal_statement_only" if config.statement else "none",
        "gemini": {"enabled": config.use_gemini, "model": config.gemini_model},
        "candidate": {"source": "generated" if candidate_generated else "saved",
                      "model": model_metadata if candidate_generated else None,
                      "provenance": "configured_local_model" if candidate_generated else "unknown"},
        "qwen": {"candidate_generation": model_metadata if candidate_generated else None,
                 "proof_generation": model_metadata if proof_generated else None},
        "formal_verification": {"status": "not_requested"},
        "artifacts": {"problem": "problem.txt"},
    }
    _save_text(directory, "problem.txt", config.problem)
    if config.statement is not None:
        _save_text(directory, "statement.lean.txt", config.statement)
        result["artifacts"]["statement"] = "statement.lean.txt"
    stage = "ideas"
    try:
        ideas = None
        if config.use_gemini:
            ideas = idea_generator(config.problem, model=config.gemini_model,
                                   max_tokens=config.gemini_max_tokens)
            _save_text(directory, "ideas.txt", ideas)
            result["artifacts"]["ideas"] = "ideas.txt"
            result["gemini"]["model"] = config.gemini_model or os.environ.get("GEMINI_MODEL")
        stage = "candidate"
        qwen_kwargs = {"adapter": config.adapter, "base_model": config.base_model,
                       "revision": config.revision, "offline": config.offline,
                       "device": config.device, "max_new_tokens": config.max_new_tokens,
                       "threads": config.threads}
        solution = config.solution if config.solution is not None else qwen_generator(
            config.problem, ideas=ideas, **qwen_kwargs,
        )
        if not isinstance(solution, str) or not solution.strip():
            raise ValueError("The candidate is empty.")
        _save_text(directory, "solution.txt", solution)
        result["artifacts"]["solution"] = "solution.txt"
        result["status"] = "unverified"
        if config.statement is not None:
            stage = "formalization"
            proof_raw = config.proof if config.proof is not None else qwen_generator(
                config.problem, statement=config.statement, solution=solution, **qwen_kwargs,
            )
            _save_text(directory, "proof.raw.txt", proof_raw)
            result["artifacts"]["proof_raw"] = "proof.raw.txt"
            proof = extract_proof_body(proof_raw)
            _save_text(directory, "proof.lean.txt", proof)
            result["artifacts"]["proof"] = "proof.lean.txt"
            result["proof_source"] = "supplied" if config.proof is not None else "qwen"
            stage = "verification"
            verification = _verify(config.statement, proof, directory=directory,
                                   lean_command=config.lean_command,
                                   timeout_seconds=config.timeout_seconds, verifier=verifier)
            result["formal_verification"] = verification
            result["status"] = ("formal_statement_verified" if verification.get("status") == "verified"
                                else "verification_failed")
    except Exception as error:
        result["status"] = "error"
        # Only ProviderError messages are explicitly written for safe display.
        result["error"] = {"stage": stage, "type": type(error).__name__,
                           "message": str(error) if isinstance(error, ProviderError) else
                           f"The {stage} stage failed; inspect saved inputs and setup instructions."}
    return _save_result(directory, result)


def run_verify(statement: str, proof: str, *, output_root: Path = Path("outputs/mtai"),
               lean_command: list[str] | None = None, timeout_seconds: float = 30,
               verifier: Callable | None = None) -> dict:
    """Check a supplied formal statement/proof without importing model dependencies."""
    _validate(SolveConfig(problem="Formal verification", statement=statement, proof=proof,
                          timeout_seconds=timeout_seconds))
    directory = _new_run(output_root)
    result = {"schema_version": 1, "mode": "verify", "run_dir": str(directory),
              "created_at_utc": datetime.now(timezone.utc).isoformat(),
              "original_problem_verified": False,
              "verification_scope": "supplied_formal_statement_only",
              "statement_sha256": hashlib.sha256(statement.encode()).hexdigest(),
              "artifacts": {"statement": "statement.lean.txt", "proof_raw": "proof.raw.txt"}}
    _save_text(directory, "statement.lean.txt", statement)
    _save_text(directory, "proof.raw.txt", proof)
    try:
        body = extract_proof_body(proof)
        _save_text(directory, "proof.lean.txt", body)
        result["artifacts"]["proof"] = "proof.lean.txt"
        verification = _verify(statement, body, directory=directory, lean_command=lean_command,
                               timeout_seconds=timeout_seconds, verifier=verifier)
        result["formal_verification"] = verification
        result["status"] = verification.get("status", "error")
    except Exception as error:
        result["status"] = "error"
        result["error"] = {"stage": "verification", "type": type(error).__name__,
                           "message": "Verification failed; inspect saved inputs and setup instructions."}
    return _save_result(directory, result)
