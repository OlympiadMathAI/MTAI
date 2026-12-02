"""Check a restricted Lean proof of a separately supplied formal statement.

This is a local compiler boundary, not an operating-system sandbox. Only the
fixed Lean/Std toolchain is trusted; arbitrary Lean source files are not accepted.
"""

from __future__ import annotations

import hashlib
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import textwrap
import time
import unicodedata


LEAN_VERSION = "4.36.0"
THEOREM = "MTAI.candidate"
ALLOWED_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})
REPOSITORY = Path(__file__).resolve().parents[1]
MAX_INPUT_BYTES = 32_768
MAX_DIAGNOSTIC_CHARS = 16_000

# This intentionally supports a smaller language than unrestricted Lean. In
# particular, declarations, elaborator execution, quotations, and native
# evaluation are outside the verifier's proof-body interface.
FORBIDDEN_WORDS = frozenset("""
sorry sorryAx admit axiom axioms opaque unsafe partial extern implemented_by
initialize builtin_initialize run_tac run_elab run_meta run_cmd elab elab_rules macro
macro_rules syntax declare_syntax_cat notation infix infixl infixr prefix postfix
import prelude namespace section end open export attribute set_option
theorem lemma example def abbrev instance inductive structure class mutual
deriving where include omit variable universe universes local scoped
native native_decide native_cast native_eval nativeEqTrue bv_decide eval eval_expr elabTermElabM
by_elab unhygienic quotation quote do IO EIO BaseIO Lean
trace trace_state trace_term dbg_trace logInfo logWarning logError
ofReduceBool ofReduceNat ofReduceInt ofReduceUInt64 ofReduceUInt32
""".split())


def _strip_comments(text: str) -> str:
    """Remove nested Lean comments without joining identifiers across them."""
    result: list[str] = []
    index, depth = 0, 0
    while index < len(text):
        if text.startswith("/-", index):
            depth += 1
            result.extend("  ")
            index += 2
        elif text.startswith("-/", index):
            if not depth:
                raise ValueError("Unmatched block-comment terminator.")
            depth -= 1
            result.extend("  ")
            index += 2
        elif depth:
            result.append("\n" if text[index] == "\n" else " ")
            index += 1
        elif text.startswith("--", index):
            end = text.find("\n", index)
            if end == -1:
                result.extend(" " * (len(text) - index))
                break
            result.extend(" " * (end - index))
            index = end
        else:
            result.append(text[index])
            index += 1
    if depth:
        raise ValueError("Unclosed block comment.")
    return "".join(result)


def _validate_fragment(text: str, label: str) -> str:
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"The {label} cannot be empty.")
    if len(text.encode("utf-8")) > MAX_INPUT_BYTES:
        raise ValueError(f"The {label} exceeds the {MAX_INPUT_BYTES}-byte limit.")
    if any(unicodedata.category(char).startswith("C") and char not in "\n\r\t" for char in text):
        raise ValueError(f"The {label} contains control or formatting characters.")
    clean = _strip_comments(text).strip()
    if not clean:
        raise ValueError(f"The {label} contains only comments.")
    if any(char in clean for char in '#"`«»'):
        raise ValueError("Commands, strings, quotations, and escaped identifiers are not supported.")
    # Include qualified identifier components, so e.g. Lean.Elab.runTactic is
    # blocked just like a plain Lean identifier. Unicode identifiers remain
    # available for ordinary mathematical variables.
    words = re.findall(r"[^\W\d]\w*", clean, flags=re.UNICODE)
    forbidden = sorted({word for word in words if word in FORBIDDEN_WORDS or word.startswith("native_")})
    if forbidden:
        raise ValueError("Unsupported proof construct: " + ", ".join(forbidden))
    stack: list[str] = []
    brackets = {"(": ")", "[": "]", "{": "}", "⟨": "⟩"}
    for char in clean:
        if char in brackets:
            stack.append(brackets[char])
        elif char in brackets.values():
            if not stack or stack.pop() != char:
                raise ValueError(f"Unbalanced delimiters in the {label}.")
    if stack:
        raise ValueError(f"Unbalanced delimiters in the {label}.")
    return clean


def render_source(statement: str, proof: str) -> str:
    """Build a single closed declaration, rejecting unsupported input syntax."""
    statement = _validate_fragment(statement, "formal statement")
    if "?" in statement or re.search(r"(?<![\w'])_(?![\w'])", statement):
        raise ValueError("The formal statement must be explicit; placeholders and metavariables are not accepted.")
    proof = textwrap.dedent(_validate_fragment(proof, "proof body"))
    if not re.match(r"by\b", proof):
        proof = "by\n" + textwrap.indent(proof, "  ")
    indented_statement = "\n".join("  " + line for line in statement.splitlines())
    indented_proof = "\n".join("  " + line for line in proof.splitlines())
    return (
        "import Std\n\n"
        "set_option autoImplicit false\n"
        "set_option maxHeartbeats 200000\n"
        "set_option maxRecDepth 1024\n\n"
        # Make the independently elaborated proposition explicit in retained
        # source; no unresolved statement types may be deferred to proof search.
        "def MTAI.statement : Prop := (\n" + indented_statement + "\n)\n\n"
        "theorem MTAI.candidate : MTAI.statement := (\n"
        + indented_proof + "\n)\n\n"
        "#print axioms MTAI.candidate\n"
    )


def _command(lean_command: list[str] | None) -> list[str] | None:
    if lean_command is not None:
        if not lean_command or any(not isinstance(part, str) or not part for part in lean_command):
            raise ValueError("lean_command must be a nonempty list of command arguments.")
        return list(lean_command)
    configured = os.environ.get("MTAI_LEAN")
    if configured:
        return [configured]
    for platform, executable in (("windows", "lean.exe"), ("linux", "lean"), ("darwin", "lean")):
        candidate = REPOSITORY / ".cache" / "lean" / f"lean-{LEAN_VERSION}-{platform}" / "bin" / executable
        if candidate.is_file():
            return [str(candidate)]
    found = shutil.which("lean")
    return [found] if found else None


def _audit_axioms(output: str) -> list[str]:
    empty = re.findall(r"^'MTAI\.candidate' does not depend on any axioms\s*$", output, re.MULTILINE)
    nonempty = re.findall(r"^'MTAI\.candidate' depends on axioms:\s*\[([^\]]*)\]\s*$", output, re.MULTILINE)
    if len(empty) + len(nonempty) != 1:
        raise ValueError("Lean did not emit exactly one recognizable axiom audit for MTAI.candidate.")
    axioms = [] if empty else [item.strip() for item in nonempty[0].split(",") if item.strip()]
    unexpected = sorted(set(axioms) - ALLOWED_AXIOMS)
    if unexpected:
        raise ValueError("Proof depends on disallowed axioms: " + ", ".join(unexpected))
    return sorted(set(axioms))


def verify_proof(
    statement: str,
    proof: str,
    *,
    lean_command: list[str] | None = None,
    timeout_seconds: float = 30,
    work_dir: Path | None = None,
) -> dict:
    """Run pinned Lean and audit the exact theorem's transitive axiom set.

    A verified result certifies only the supplied formal statement. Its match to
    an English problem must be reviewed separately. Compiler installation is an
    explicit setup step; no package manager is invoked by this function.
    """
    started = time.monotonic()
    result = {
        "status": "error", "theorem": THEOREM,
        "scope": "supplied_formal_statement_only", "assumptions": [],
        "diagnostics": "", "lean_version": LEAN_VERSION,
        "formal_statement": statement,
    }

    def finish(status: str, diagnostics: str) -> dict:
        result["status"] = status
        result["diagnostics"] = diagnostics[:MAX_DIAGNOSTIC_CHARS]
        result["diagnostics_truncated"] = len(diagnostics) > MAX_DIAGNOSTIC_CHARS
        result["elapsed_seconds"] = round(time.monotonic() - started, 3)
        return result

    try:
        if not isinstance(timeout_seconds, (int, float)) or not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be a finite positive number.")
        source = render_source(statement, proof)
        command = _command(lean_command)
    except (ValueError, UnicodeError) as error:
        return finish("rejected", str(error))
    if command is None:
        return finish("unavailable", f"Lean {LEAN_VERSION} is not installed. See docs/lean-verifier.md; set MTAI_LEAN to its executable.")

    try:
        parent = Path(work_dir) if work_dir is not None else REPOSITORY / "outputs" / "lean-checks"
        parent.mkdir(parents=True, exist_ok=True)
        directory = Path(tempfile.mkdtemp(prefix="check-", dir=parent)).resolve()
        source_path = directory / "Candidate.lean"
        source_path.write_text(source, encoding="utf-8", newline="\n")
        result["source_path"] = str(source_path)
        result["source_sha256"] = hashlib.sha256(source.encode("utf-8")).hexdigest()
        env = os.environ.copy()
        # External search paths must not replace the trusted bundled Std import.
        for key in ("LEAN_PATH", "LEAN_SRC_PATH", "LEAN_SYSROOT"):
            env.pop(key, None)
        run_options = dict(cwd=directory, env=env, text=True, encoding="utf-8", errors="replace",
                           capture_output=True, shell=False)
        version = subprocess.run(command + ["--version"], timeout=timeout_seconds, **run_options)
        version_text = version.stdout + version.stderr
        if version.returncode != 0 or not re.search(r"\bversion\s+" + re.escape(LEAN_VERSION) + r"(?=[,)\s])", version_text):
            return finish("unavailable", f"Expected Lean {LEAN_VERSION}; compiler version check failed.\n" + version_text)
        remaining = timeout_seconds - (time.monotonic() - started)
        if remaining <= 0:
            return finish("timeout", "Lean version check consumed the verification time limit.")
        compiled = subprocess.run(
            command + ["--memory=1024", "--threads=1", str(source_path)],
            timeout=remaining, **run_options,
        )
        output = compiled.stdout + compiled.stderr
        (directory / "lean-output.txt").write_text(output, encoding="utf-8")
        result["returncode"] = compiled.returncode
        if compiled.returncode != 0:
            return finish("rejected", output or "Lean rejected the proof without diagnostics.")
        try:
            result["assumptions"] = _audit_axioms(output)
        except ValueError as error:
            return finish("rejected", str(error) + "\n" + output)
        return finish("verified", output)
    except FileNotFoundError:
        return finish("unavailable", f"Lean executable was not found. Install Lean {LEAN_VERSION} and set MTAI_LEAN.")
    except subprocess.TimeoutExpired:
        return finish("timeout", f"Lean exceeded the {timeout_seconds:g}-second verification limit.")
    except OSError as error:
        return finish("error", f"Could not run the local Lean verifier: {error}")
