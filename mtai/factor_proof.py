"""Exact certificates for bounded positive integer solutions of pxy - qx - ry = s.

The header asserts (ax-b)(cy-d) = N. Since a>b>=0 and c>d>=0, the
factors are positive for positive x and y. Every solution therefore occurs
among the positive ordered factor pairs of N, each with at most one preimage.
"""

from math import gcd
import re


_INSTRUCTION = """Give only a proof certificate in decimal integers. No prose or code fences.
First write F a b c d N to turn the equation into (a*x-b)*(c*y-d)=N.
Use 1<=a,c<=4, 0<=b<a, 0<=d<c and gcd(a,b)=gcd(c,d)=1.
Then list every positive divisor u of N in increasing order, with v=N/u.
For each pair compute x=(u+b)/a and y=(v+d)/c.
Write one line "u v x y" if both are positive integers meeting the bounds.
Otherwise write "u v -". Include every rejected pair too.

Example for x*y=4 with x>=2 and y>=1
F 1 0 1 0 4
1 4 -
2 2 2 2
4 1 4 1"""


def _instance(row):
    if (not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"]
            or type(row.get("alternate")) is not bool
            or any(type(row.get(k)) is not int for k in ("p", "q", "r", "s", "L", "M"))):
        raise ValueError("Invalid problem fields")
    p, q, r, s = (row[k] for k in ("p", "q", "r", "s"))
    if not (1 <= p <= 16 and 0 <= q < p and 0 <= r < p and (q or r) and 1 <= s <= 100):
        raise ValueError("Coefficients outside the problem family")
    # gcd(ac,ad) = a because gcd(c,d) = 1. This fixes the factor scaling.
    a = gcd(p, q)
    c, d = p // a, q // a
    b, remainder = divmod(r, c)
    n = s + b*d
    if remainder or a > 4 or c > 4 or gcd(a, b) != 1 or not 2 <= n <= 100:
        raise ValueError("No permitted primitive factorization")
    pairs = [(u, n // u) for u in range(1, n + 1) if n % u == 0]
    if len(pairs) > 8:
        raise ValueError("Too many positive divisors")
    return (a, b, c, d, n), pairs


def messages(row: dict) -> list[dict]:
    """Return the problem and one fixed demonstration. Never include the row ID."""
    _instance(row)
    if row["alternate"]:
        problem = ("Which positive integers x and y satisfy {s} + {r}*y + {q}*x = {p}*x*y? "
                   "Find all ordered pairs with y >= {M} and x >= {L}.")
    else:
        problem = ("Find all ordered pairs of positive integers (x,y) with x >= {L} and y >= {M} "
                   "such that {p}*x*y - {q}*x - {r}*y = {s}.")
    return [{"role": "system", "content": _INSTRUCTION},
            {"role": "user", "content": problem.format_map(row)}]


def solution(row: dict) -> str:
    """Derive a compact target directly from the displayed coefficients and bounds."""
    (a, b, c, d, n), pairs = _instance(row)
    lines = [f"F {a} {b} {c} {d} {n}"]
    for u, v in pairs:
        x, rx = divmod(u + b, a)
        y, ry = divmod(v + d, c)
        ok = not rx and not ry and x >= max(1, row["L"]) and y >= max(1, row["M"])
        lines.append(f"{u} {v} " + (f"{x} {y}" if ok else "-"))
    return "\n".join(lines)


# Valid numbers need at most three digits. Permit ordinary arithmetic mistakes
# while bounding work before converting any untrusted text to integers.
_INT = re.compile(r"0|-?[1-9][0-9]{0,5}")


def _parse(raw):
    if not isinstance(raw, str) or len(raw) > 2048:
        return None
    text = raw.replace("\r\n", "\n").strip(" \t\n")
    if not re.fullmatch(r"[F0-9 \t\n-]+", text):
        return None
    first, *body = text.split("\n")
    header = first.split()
    if (len(header) != 6 or header[0] != "F" or not body
            or not all(_INT.fullmatch(n) for n in header[1:])):
        return None
    entries = []
    for line in body:
        fields = line.split()
        if len(fields) == 3 and fields[2] == "-":
            fields.pop()
        elif len(fields) != 4:
            return None
        if not all(_INT.fullmatch(n) for n in fields):
            return None
        entries.append(tuple(map(int, fields)))
    return tuple(map(int, header[1:])), entries


def _classified(row, factors, entry):
    a, b, c, d, n = factors
    u, v, *answer = entry
    if u <= 0 or v <= 0 or u*v != n:
        return False
    low_x, low_y = max(1, row["L"]), max(1, row["M"])
    if not answer:
        # Rejection requires a failed congruence or a failed lower bound.
        return ((u+b) % a != 0 or (v+d) % c != 0
                or (u+b) // a < low_x or (v+d) // c < low_y)
    x, y = answer
    return (x >= low_x and y >= low_y and a*x-b == u and c*y-d == v
            and row["p"]*x*y - row["q"]*x - row["r"]*y == row["s"])


def grade(row: dict, raw: str, eos: bool) -> dict:
    """Check the submitted proof without comparing it to generated target text.

    A stopped response passes format_ok if its entire text parses as one F
    header and one or more numeric rows or rejections. factor_ok then checks
    the primitive factor constraints, positivity and coefficient identities.
    For a valid factorization, exhaustive checks the exact ordered pair list.
    Independently, classification_ok checks each listed pair, its submitted
    solution or the impossibility of one. A missing or duplicated row can
    therefore pass classification but fails coverage. valid requires all
    checks and EOS. A capped response gets no credit, even for a valid prefix.
    Invalid problem data or a non-boolean EOS flag raises an exception.
    """
    if type(eos) is not bool:
        raise TypeError("Expected a boolean EOS flag")
    _, pairs = _instance(row)
    result = dict(valid=False, reason="no_eos", format_ok=False, factor_ok=False,
                  exhaustive=False, classification_ok=False)
    if not eos:
        return result
    parsed = _parse(raw)
    if parsed is None:
        return dict(result, reason="format")
    result["format_ok"] = True
    factors, entries = parsed
    a, b, c, d, n = factors
    if not (0 <= b < a <= 4 and 0 <= d < c <= 4 and gcd(a, b) == gcd(c, d) == 1
            and a*c == row["p"] and a*d == row["q"] and b*c == row["r"]
            and n == row["s"] + b*d):
        return dict(result, reason="factor")
    result["factor_ok"] = True
    result["exhaustive"] = [entry[:2] for entry in entries] == pairs
    result["classification_ok"] = all(_classified(row, factors, entry) for entry in entries)
    if not result["exhaustive"]:
        return dict(result, reason="coverage")
    if not result["classification_ok"]:
        return dict(result, reason="classification")
    return dict(result, valid=True, reason="ok")
