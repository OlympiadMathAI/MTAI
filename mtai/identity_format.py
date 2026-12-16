"""Exact user-turn grammar for the factor identity wording study.

Normalization only reorders the displayed terms. It checks the numeric ranges
without establishing that an equation has a permitted factorization.
"""

import re


FORMATS = ("ordinary", "instruction", "order", "moved", "alternate")
_PRODUCT = re.compile(r"([1-9][0-9])\*x\*y")
_LINEAR = re.compile(r"([1-9][0-9]?)\*([xy])")
_CONSTANT = re.compile(r"[1-9][0-9]{2}")


def render(row: dict, form: str) -> str:
    """Render a study prompt using only the four displayed coefficients."""
    if form not in FORMATS:
        raise ValueError("Unknown identity prompt format")
    if not isinstance(row, dict) or any(type(row.get(k)) is not int for k in "pqrs"):
        raise ValueError("Expected integer p, q, r and s")
    p, q, r, s = (row[k] for k in "pqrs")
    if not (10 <= p <= 81 and 0 < q < p and 0 < r < p and 100 <= s < 999):
        raise ValueError("Identity coefficients outside the study ranges")

    first, second = f"{q}*x", f"{r}*y"
    if form in ("order", "alternate"):
        first, second = second, first
    if form in ("moved", "alternate"):
        equation = f"{s} + {first} + {second} = {p}*x*y"
    else:
        equation = f"{p}*x*y - {first} - {second} = {s}"
    if form in ("instruction", "alternate"):
        return f"Put {equation} in product form."
    return f"Factor {equation}."


def normalize(text: str) -> str:
    """Accept either instruction, either linear-term order and either equation layout."""
    if not isinstance(text, str) or len(text) > 80:
        raise ValueError("Expected a single short identity prompt")
    if text.startswith("Factor ") and text.endswith("."):
        equation = text[len("Factor "):-1]
    elif text.startswith("Put ") and text.endswith(" in product form."):
        equation = text[len("Put "):-len(" in product form.")]
    else:
        raise ValueError("Unexpected identity instruction")

    parts = equation.split(" ")
    if len(parts) != 7 or parts[5] != "=":
        raise ValueError("Unexpected identity equation")
    product, op1, first, op2, second, _, constant = parts
    if op1 == op2 == "+":
        product, constant = constant, product
    elif not op1 == op2 == "-":
        raise ValueError("Unexpected signs in identity")

    xy = _PRODUCT.fullmatch(product)
    a, b = _LINEAR.fullmatch(first), _LINEAR.fullmatch(second)
    if not xy or not _CONSTANT.fullmatch(constant) or not a or not b or a[2] == b[2]:
        raise ValueError("Expected one xy product, one x term, one y term and a constant")
    # Bind coefficients to variables, never to the order in which they were written.
    terms = {a[2]: int(a[1]), b[2]: int(b[1])}
    return render(dict(p=int(xy[1]), q=terms["x"], r=terms["y"], s=int(constant)), "ordinary")
