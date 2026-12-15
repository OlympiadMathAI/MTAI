"""One optional arithmetic request from the local solver before it drafts an answer."""

import argparse
import re

from mtai.calculator import calculate
from mtai.providers import ProviderError


REQUEST_TOKENS = 96
INSTRUCTION = """Choose one exact numerical expression that helps solve the problem.
Reply with only calc(expression) or SKIP. Use SKIP for proofs, symbolic problems,
or when no calculation is useful. Do not evaluate the expression yourself.
Use digits, decimal points, parentheses and + - * / ^ % only. Use * for multiplication.
Choose the relevant quantities, ignoring unrelated numbers."""

EXAMPLES = (
    ("Box 6 holds 37 red, 14 blue and 25 green beads. How many beads are inside?", "calc(37+14+25)"),
    ("How many pages remain after reading 39 pages of a 142 page book?", "calc(142-39)"),
    ("Prove that every multiple of 4 is even.", "SKIP"),
    ("Find the area of a rectangle of width 23 and length 51.", "calc(23*51)"),
    ("Share 144 counters equally among 8 teams. How many per team?", "calc(144/8)"),
)


def request_messages(problem: str) -> list[dict[str, str]]:
    messages = [{"role": "system", "content": INSTRUCTION}]
    for question, response in EXAMPLES:
        messages.append({"role": "user", "content": question})
        messages.append({"role": "assistant", "content": response})
    messages.append({"role": "user", "content": problem.strip()})
    return messages


def generate_request(problem: str, *, threads: int | None, **options) -> str:
    """Use the ordinary pinned loader with a separate, short planning prompt."""
    from solve_local import generate
    try:
        if threads is not None:
            import torch
            torch.set_num_threads(threads)
        return generate(argparse.Namespace(**options), problem, messages=request_messages(problem))
    except ImportError:
        raise ProviderError("Install requirements-inference.txt to run Qwen.") from None
    except Exception:
        raise ProviderError("Calculator request generation failed. Check the local model and context budget.") from None


def handle_request(text: str) -> dict:
    """Accept one complete request. No partial matches or execution of model code."""
    text = text.strip()
    if text == "SKIP":
        return {"status": "skipped"}
    match = re.fullmatch(r"calc\((.+)\)", text)
    if not match:
        return {"status": "rejected", "reason": "invalid_format"}
    expression = match[1]
    # A lone predicted answer is not a request to perform arithmetic.
    if not re.search(r"[0-9.)][ \t]*[+*/%^-]", expression):
        return {"status": "rejected", "reason": "missing_operation"}
    try:
        value = calculate(expression)
    except ValueError:
        return {"status": "rejected", "reason": "invalid_expression"}
    return {"status": "computed", "expression": expression, "value": value}


def with_calculation(problem: str, calculation: dict) -> str:
    if calculation["status"] != "computed":
        return problem
    return (problem.strip() + "\n\nExact local calculation for your proposed expression (check that it "
            "uses the right quantities and operation before using it):\n"
            + calculation["expression"] + " = " + calculation["value"])
