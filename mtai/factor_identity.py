"""Exact one-line certificates for the factorization step of a Diophantine equation."""

from math import gcd
import re


_INSTRUCTION = """Rewrite p*x*y - q*x - r*y = s as (a*x-b)*(c*y-d) = N.
Match p=a*c, q=a*d for x, r=b*c for y, and N=s+b*d.
Use 0<b<a, 0<d<c and gcd(a,b)=gcd(c,d)=1.
Return only F a b c d N on one line with positive decimal integers.
Example
6*x*y - 4*x - 3*y = 33 -> F 2 1 3 2 35"""

_LINE = re.compile(r"[ \t]*F" + r"[ \t]+([1-9][0-9]*)" * 5 + r"[ \t]*(?:\r?\n)?")


def _coefficients(row, a, b, c, d):
    return (2 <= a <= 9 and 2 <= c <= 9 and max(a, c) >= 5
            and 1 <= b < a and 1 <= d < c and gcd(a, b) == gcd(c, d) == 1
            and a*c == row["p"] and a*d == row["q"] and b*c == row["r"])


def _identity(row):
    if (not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"]
            or type(row.get("alternate")) is not bool
            or any(type(row.get(k)) is not int for k in ("p", "q", "r", "s"))):
        raise ValueError("Invalid identity problem fields")
    p, q, r, s = (row[k] for k in ("p", "q", "r", "s"))
    if not (10 <= p <= 81 and 0 < q < p and 0 < r < p and 100 <= s < 999):
        raise ValueError("Equation outside the identity family")

    # Primitivity gives gcd(ac,ad)=a and gcd(ac,bc)=c, fixing both scales.
    a, c = gcd(p, q), gcd(p, r)
    b, d = r // c, q // a
    n = s + b*d
    if not _coefficients(row, a, b, c, d) or not s < n <= 999:
        raise ValueError("No permitted primitive identity")
    return a, b, c, d, n


def messages(row: dict) -> list[dict]:
    """Expose only the equation and one fixed example outside this family."""
    _identity(row)
    if row["alternate"]:
        question = "Put {s} + {r}*y + {q}*x = {p}*x*y in product form."
    else:
        question = "Factor {p}*x*y - {q}*x - {r}*y = {s}."
    return [{"role": "system", "content": _INSTRUCTION},
            {"role": "user", "content": question.format_map(row)}]


def solution(row: dict) -> str:
    """Derive the unique normalized identity from the equation."""
    return "F " + " ".join(map(str, _identity(row)))


def grade(row: dict, raw: str, eos: bool) -> dict:
    """Check the expansion and true shifted constant independently.

    A completed certificate must be a single ASCII line with five positive
    decimal integers without leading zeros. Horizontal spaces and one final
    line ending are optional. Capped and malformed outputs earn no credit.
    For a parsed line, product_ok compares N to the true s+b*d even when
    the submitted b or d is wrong. Coefficient errors take precedence.
    """
    if type(eos) is not bool:
        raise TypeError("Expected a boolean EOS flag")
    *_, expected_n = _identity(row)
    result = dict(valid=False, format_ok=False, coefficients_ok=False, product_ok=False, reason="no_eos")
    if not eos:
        return result
    # Bound work before converting untrusted decimal strings to integers.
    match = _LINE.fullmatch(raw) if isinstance(raw, str) and len(raw) <= 256 else None
    if not match:
        return dict(result, reason="format")
    a, b, c, d, n = map(int, match.groups())
    coefficients_ok = _coefficients(row, a, b, c, d)
    product_ok = n == expected_n
    reason = "coefficients" if not coefficients_ok else "product" if not product_ok else "ok"
    return dict(valid=coefficients_ok and product_ok, format_ok=True,
                coefficients_ok=coefficients_ok, product_ok=product_ok, reason=reason)
