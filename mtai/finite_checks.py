"""Exact checks of three finite answer formats for the revision experiment."""

from __future__ import annotations

import json
from math import isqrt
import re


def _divisors(n: int) -> list[int]:
    if not 1 <= n <= 10**9:
        raise ValueError("The experiment requires positive inputs up to 10^9")
    factors = set()
    for x in range(1, isqrt(n) + 1):
        if n % x == 0:
            factors.update((x, n // x))
    return sorted(factors)


def _minimum(count: int) -> list[int]:
    if count not in {*range(2, 13), 14, 15, 16, 18, 20, 24}:
        raise ValueError("Unsupported divisor count")
    # The largest minimum in this task set is 2**10 for eleven divisors.
    for number in range(2, 1025):
        divisors = _divisors(number)
        if len(divisors) == count:
            break
    else:
        raise ValueError("Exhaustive search bound exceeded")

    # Replacing a larger prime by a skipped smaller prime would
    # preserve the divisor count and reduce n.
    result = [number]
    for prime in divisors[1:]:
        # Smaller primes already removed all their composite multiples.
        if number % prime == 0:
            exponent = 0
            while number % prime == 0:
                number //= prime
                exponent += 1
            result.append(exponent)
    return result


def reference(kind: str, params: tuple[int, ...]) -> list:
    """Compute a complete certificate from the original task parameters."""
    if any(type(value) is not int or value <= 0 for value in params):
        raise ValueError("Expected positive integer parameters")
    if kind == "iterate":
        start, steps = params
        if steps > 32:
            raise ValueError("At most 32 iterations supported")
        trace = []
        number = start
        for _ in range(steps):
            number = sum(_divisors(number)) - number
            trace.append(number)
        return trace
    if kind == "pairs":
        product, min_x, min_y = params
        return [[x, product // x] for x in _divisors(product)
                if x >= min_x and product // x >= min_y]
    if kind == "minimum":
        count, = params
        return _minimum(count)
    raise ValueError(f"Unknown task {kind!r}")


def _parse(kind: str, text: str) -> list | None:
    """Accept one array, with an optional whole-answer presentation wrapper."""
    if len(text) > 8192:
        return None
    raw = text.strip()
    fence = re.fullmatch(r"```(?:json)?(.*)```", raw, re.DOTALL | re.IGNORECASE)
    if fence:
        raw = fence.group(1).strip()
    else:
        for left, right in (("$$", "$$"), ("$", "$"), (r"\[", r"\]"), (r"\(", r"\)")):
            if raw.startswith(left) and raw.endswith(right):
                raw = raw[len(left):-len(right)].strip()
                break
        boxed = re.fullmatch(r"\\boxed\{(.*)\}", raw, re.DOTALL)
        if boxed:
            raw = boxed.group(1)
    try:
        answer = json.loads(raw)
    except (ValueError, RecursionError):
        return None
    if not isinstance(answer, list):
        return None
    if kind == "pairs":
        for pair in answer:
            if not isinstance(pair, list) or len(pair) != 2 or any(type(x) is not int for x in pair):
                return None
    elif not all(type(x) is int for x in answer) or (kind == "minimum" and not answer):
        return None
    return answer


def _error(kind: str, params: tuple[int, ...], answer: list, expected: list) -> str | None:
    if kind == "iterate":
        if len(answer) != len(expected):
            return "Give one result per requested operation. Exclude the starting value."
        for step, (actual, correct) in enumerate(zip(answer, expected), start=1):
            if actual != correct:
                return f"Recompute step {step}. Sum all positive divisors except the number itself."
    elif kind == "pairs":
        product, min_x, min_y = params
        for index, (x, y) in enumerate(answer, start=1):
            if x < min_x or y < min_y:
                return f"Pair {index} violates a lower bound. Check each coordinate separately."
            if x * y != product:
                return f"Pair {index} has the wrong product. Recheck its factors."
        if len(set(map(tuple, answer))) != len(answer):
            return "Remove duplicate ordered pairs."
        if len(answer) != len(expected):
            return "An admissible pair is missing. Check every divisor in the first position."
    else:
        if answer[0] > expected[0]:
            return "A smaller integer has the required divisor count. Check other exponent patterns."
        if answer[0] < expected[0]:
            return "Your integer has the wrong number of positive divisors. Recheck its factorization."
        if answer != expected:
            return "Recheck the prime exponents of your integer in increasing prime order. Omit trailing zeros."
    return None


def check(kind: str, params: tuple[int, ...], text: str) -> dict:
    """Grade only the requested finite result and give answer-free revision feedback."""
    expected = reference(kind, params)
    answer = _parse(kind, text)
    if answer is None:
        return {
            "verdict": "unknown",
            "feedback": "Return only one JSON array in the requested format.",
            "parsed": None,
        }
    error = _error(kind, params, answer, expected)
    return {
        "verdict": "fail" if error else "pass",
        "feedback": error or "Your result satisfies the requested checks.",
        "parsed": answer,
    }
