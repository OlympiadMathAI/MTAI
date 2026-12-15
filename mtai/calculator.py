"""Bounded exact arithmetic for expressions chosen by the local solver."""

from fractions import Fraction
import re


MAX_CHARS = 512
MAX_DEPTH = 32
MAX_BITS = 1024
MAX_EXPONENT = 100

_NUMBER = r"[0-9]+(?:\.[0-9]*)?|\.[0-9]+"
_PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "^": 4}


def _bounded(value: Fraction) -> Fraction:
    if max(value.numerator.bit_length(), value.denominator.bit_length()) > MAX_BITS:
        raise ValueError("Calculator intermediate value is too large.")
    return value


def _apply(left: Fraction, op: str, right: Fraction) -> Fraction:
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    if op == "*":
        return left * right
    if op == "^":
        if right.denominator != 1 or abs(right) > MAX_EXPONENT:
            raise ValueError("Power requires a small integer exponent.")
        if not left and right <= 0:
            raise ValueError("Zero requires a positive exponent.")
        # Reject powers guaranteed to exceed the limit before computing them.
        bits = max(left.numerator.bit_length(), left.denominator.bit_length())
        if (bits - 1) * abs(right.numerator) >= MAX_BITS:
            raise ValueError("Calculator power is too large.")
        return left ** right.numerator
    if not right:
        raise ValueError("Division by zero.")
    if op == "%":
        if left.denominator != 1 or right.denominator != 1:
            raise ValueError("Remainder requires integer operands.")
        return Fraction(left.numerator % right.numerator)
    if op == "/":
        return left / right
    raise ValueError("Unknown calculator operation.")


def calculate(expression: str) -> str:
    """Return an integer or reduced fraction. Invalid or oversized inputs raise ValueError."""
    if not isinstance(expression, str) or len(expression) > MAX_CHARS:
        raise ValueError("Expected a short calculator expression.")
    # Consume every character except horizontal whitespace. Any unrecognized
    # token must fail parsing, including text following an otherwise valid sum.
    tokens = iter(re.findall(_NUMBER + r"|[^ \t]", expression))
    current = next(tokens, None)

    def parse(min_precedence: int, depth: int) -> Fraction:
        nonlocal current
        if depth > MAX_DEPTH:
            raise ValueError("Calculator expression is too deeply nested.")
        first = current
        current = next(tokens, None)
        if first == "(":
            value = parse(1, depth + 1)
            if current != ")":
                raise ValueError("Missing closing parenthesis.")
            current = next(tokens, None)
        elif first in ("+", "-"):
            # A leading sign binds more tightly than multiplication but less
            # tightly than exponentiation, so -2^2 equals -(2^2).
            value = parse(3, depth + 1)
            if first == "-":
                value = -value
        elif first and re.fullmatch(_NUMBER, first):
            value = _bounded(Fraction(first))
        else:
            raise ValueError("Expected a number or parenthesized expression.")

        while (precedence := _PRECEDENCE.get(current, 0)) >= min_precedence:
            op = current
            current = next(tokens, None)
            # Only exponentiation associates to the right.
            right = parse(precedence if op == "^" else precedence + 1, depth + 1)
            value = _bounded(_apply(value, op, right))
        return value

    result = parse(1, 0)
    if current is not None:
        raise ValueError("Unexpected token after calculator expression.")
    return str(result)
