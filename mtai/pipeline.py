"""Artifact-preserving orchestration with explicit verification boundaries."""

from contextlib import contextmanager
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

from mtai.calculator_tool import REQUEST_TOKENS, generate_request, handle_request, with_calculation
from mtai.providers import MAX_REPAIR_DIAGNOSTIC_CHARS, ProviderError, generate_ideas, generate_qwen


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
    proof_repair_attempts: int = 0
    use_calculator: bool = False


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
    if config.use_calculator and config.solution is not None:
        raise ValueError("Calculator assistance requires a new candidate. Omit --solution-file.")
    if (isinstance(config.proof_repair_attempts, bool) or not isinstance(config.proof_repair_attempts, int)
            or not 0 <= config.proof_repair_attempts <= 3):
        raise ValueError("--proof-repair-attempts must be an integer between 0 and 3.")
    if config.proof_repair_attempts and config.statement is None:
        raise ValueError("Proof repair requires a reviewed formal statement (--statement-file).")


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


def _run_proof_attempts(config: SolveConfig, *, directory: Path, result: dict,
                        solution: str, qwen_kwargs: dict, qwen_generator: Callable,
                        verifier: Callable | None) -> None:
    """Keep the theorem fixed and retain every bounded attempt before moving on."""
    statement = config.statement
    statement_hash = hashlib.sha256(statement.encode("utf-8")).hexdigest()
    result["statement_sha256"] = statement_hash
    repair = result["proof_repair"]
    attempts = result["proof_attempts"]
    seen = set()
    previous_proof, feedback = None, None
    for index in range(config.proof_repair_attempts + 1):
        attempt_id = f"attempt-{index + 1:03d}"
        relative = Path("proof-attempts") / attempt_id
        attempt_dir = directory / relative
        attempt_dir.mkdir(parents=True)
        source = "supplied" if index == 0 and config.proof is not None else "qwen"
        attempt = {"attempt_id": attempt_id, "repair_index": index, "source": source,
                   "statement_sha256": statement_hash, "status": "generating",
                   "artifacts": {"directory": relative.as_posix()}}
        attempts.append(attempt)
        _save_result(attempt_dir, attempt)
        _save_result(directory, result)
        try:
            if index:
                repair["attempts_used"] = index
                result["qwen"]["proof_repair"] = _model_metadata(config)
                _save_text(attempt_dir, "feedback.txt", feedback)
                attempt["artifacts"]["feedback"] = "feedback.txt"
                proof_raw = qwen_generator(config.problem, statement=statement,
                                           previous_proof=previous_proof, diagnostics=feedback,
                                           **qwen_kwargs)
            elif config.proof is not None:
                proof_raw = config.proof
            else:
                proof_raw = qwen_generator(config.problem, statement=statement, solution=solution,
                                           **qwen_kwargs)
        except Exception as error:
            attempt["status"] = "generation_error"
            attempt["error"] = {"type": type(error).__name__, "message": str(error)
                                if isinstance(error, ProviderError) else "Qwen proof generation failed."}
            repair["stop_reason"] = "generation_error"
            _save_result(attempt_dir, attempt)
            result["status"] = "error"
            result["error"] = {"stage": "proof_repair" if index else "formalization", **attempt["error"]}
            return

        # Provider output is data: no generated theorem or compiler command is used.
        if not isinstance(proof_raw, str):
            attempt["status"] = "invalid_output"
            attempt["output_type"] = type(proof_raw).__name__
            verification = {"status": "invalid_output", "diagnostics": "Expected a nonempty Lean proof body as text."}
            proof_raw = ""
            proof = None
        else:
            _save_text(attempt_dir, "proof.raw.txt", proof_raw)
            attempt["artifacts"]["proof_raw"] = "proof.raw.txt"
            try:
                proof = extract_proof_body(proof_raw)
            except ValueError as error:
                proof = None
                verification = {"status": "invalid_output", "diagnostics": str(error)}
        proposal = proof if proof is not None else proof_raw.strip()
        identity = hashlib.sha256(proposal.replace("\r\n", "\n").encode("utf-8")).hexdigest()
        attempt["proposal_sha256"] = identity
        attempt["proof_extracted"] = proof is not None
        if proof is not None:
            _save_text(attempt_dir, "proof.lean.txt", proof)
            attempt["artifacts"]["proof"] = "proof.lean.txt"
        if identity in seen:
            verification = {"status": "repeated_proposal",
                            "diagnostics": "Qwen repeated an earlier proposal; no additional Lean check was run."}
            repair["stop_reason"] = "repeated_proposal"
        else:
            seen.add(identity)
            if proof is not None:
                try:
                    verification = _verify(statement, proof, directory=attempt_dir,
                                           lean_command=config.lean_command,
                                           timeout_seconds=config.timeout_seconds, verifier=verifier)
                except Exception as error:
                    verification = {"status": "error", "diagnostics": "The local verifier failed.",
                                    "error_type": type(error).__name__}
        attempt["status"] = verification.get("status", "error")
        attempt["verification"] = verification
        _save_result(attempt_dir, attempt)
        result["formal_verification"] = verification
        result["proof_source"] = source
        # Compatibility aliases always identify the most recent proposal. The
        # immutable per-attempt files retain earlier proofs, feedback, and output.
        _save_text(directory, "proof.raw.txt", proof_raw)
        result["artifacts"]["proof_raw"] = "proof.raw.txt"
        if proof is not None:
            _save_text(directory, "proof.lean.txt", proof)
            result["artifacts"]["proof"] = "proof.lean.txt"
        else:
            result["artifacts"].pop("proof", None)
            (directory / "proof.lean.txt").unlink(missing_ok=True)
        result["status"] = ("formal_statement_verified" if attempt["status"] == "verified"
                            else "verification_failed")
        if attempt["status"] == "verified":
            repair["stop_reason"] = "verified"
        elif attempt["status"] not in ("rejected", "invalid_output"):
            repair["stop_reason"] = attempt["status"]
        elif index == config.proof_repair_attempts:
            repair["stop_reason"] = "budget_exhausted" if config.proof_repair_attempts else "disabled"
        _save_result(directory, result)
        if repair["stop_reason"] is not None:
            break
        previous_proof = proof if proof is not None else proof_raw
        feedback = _redact(str(verification.get("diagnostics", "Lean rejected the proof.")))
        if len(feedback) > MAX_REPAIR_DIAGNOSTIC_CHARS:
            marker = "\n[Diagnostic feedback truncated]"
            feedback = feedback[:MAX_REPAIR_DIAGNOSTIC_CHARS - len(marker)] + marker


@contextmanager
def _offline_model_files(offline: bool):
    # Some adapter metadata lookups ignore local_files_only. The Hub caches
    # flags at first import. Preserve its previous state across Python solves.
    if not offline:
        yield
        return
    try:
        from huggingface_hub import constants as hub
    except ImportError:
        hub = None  # Model dependencies are optional for replay and test doubles.
    keys = ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE", "HF_HUB_DISABLE_TELEMETRY")
    original = {key: os.environ.get(key) for key in keys}
    flags = {key: getattr(hub, key) for key in keys if hasattr(hub, key)}
    try:
        os.environ.update(dict.fromkeys(keys, "1"))
        for key in flags:
            setattr(hub, key, True)
        yield
    finally:
        for key, value in flags.items():
            setattr(hub, key, value)
        for key, value in original.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def run_solve(config: SolveConfig, *, idea_generator: Callable = generate_ideas,
              qwen_generator: Callable = generate_qwen, verifier: Callable | None = None,
              calculator_generator: Callable = generate_request) -> dict:
    """Run optional ideas and arithmetic, a local/saved candidate, and optional formal checking."""
    _validate(config)
    needs_model = (config.solution is None or config.proof_repair_attempts > 0
                   or (config.statement is not None and config.proof is None))
    with _offline_model_files(config.offline and needs_model):
        return _solve(config, idea_generator, qwen_generator, verifier, calculator_generator)


def _solve(config, idea_generator, qwen_generator, verifier, calculator_generator):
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
                 "proof_generation": model_metadata if proof_generated else None,
                 "proof_repair": None},
        "formal_verification": {"status": "not_requested"},
        "proof_repair": {"enabled": bool(config.proof_repair_attempts),
                         "max_additional_attempts": config.proof_repair_attempts,
                         "attempts_used": 0, "stop_reason": None},
        "proof_attempts": [],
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
        qwen_kwargs = {"adapter": config.adapter, "base_model": config.base_model,
                       "revision": config.revision, "offline": config.offline,
                       "device": config.device, "max_new_tokens": config.max_new_tokens,
                       "threads": config.threads}
        candidate_problem = config.problem
        if config.use_calculator:
            stage = "calculator"
            result["qwen"]["calculator_request"] = {**model_metadata, "max_new_tokens": REQUEST_TOKENS}
            request = calculator_generator(config.problem, **{**qwen_kwargs, "max_new_tokens": REQUEST_TOKENS})
            _save_text(directory, "calculator-request.txt", request)
            result["artifacts"]["calculator_request"] = "calculator-request.txt"
            result["calculator"] = handle_request(request)
            candidate_problem = with_calculation(config.problem, result["calculator"])
            _save_result(directory, result)
        stage = "candidate"
        solution = config.solution if config.solution is not None else qwen_generator(
            candidate_problem, ideas=ideas, **qwen_kwargs,
        )
        if not isinstance(solution, str) or not solution.strip():
            raise ValueError("The candidate is empty.")
        _save_text(directory, "solution.txt", solution)
        result["artifacts"]["solution"] = "solution.txt"
        result["status"] = "unverified"
        if config.statement is not None:
            stage = "formalization"
            _run_proof_attempts(config, directory=directory, result=result, solution=solution,
                                qwen_kwargs=qwen_kwargs, qwen_generator=qwen_generator,
                                verifier=verifier)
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
