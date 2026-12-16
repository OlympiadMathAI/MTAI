"""Binary reward for a completed, single-operation calculator request."""

from collections import Counter
from fractions import Fraction
from math import prod
import re

from mtai.calculator_tool import handle_request


def _reference(case):
    """Check the independent integer key before using it to reward a model."""
    op, terms = case.get("op"), case.get("terms")
    answer, extra = case.get("answer"), case.get("distractor")
    if (op not in ("+", "-", "*", "/")
            or not isinstance(terms, (list, tuple)) or len(terms) < 2
            or (op in ("-", "/") and len(terms) != 2)
            or any(type(t) is not int or t <= 0 for t in terms)
            or type(answer) is not int
            or (extra is not None and (type(extra) is not int or extra in terms))):
        raise ValueError("Invalid quantity selection reference")
    first, second = terms[:2]
    expected = {"+": sum(terms), "*": prod(terms),
                "-": first - second, "/": Fraction(first, second)}[op]
    if expected != answer:
        raise ValueError("Reference answer disagrees with operation and quantities")
    return op, list(terms), answer, extra


def score_request(case: dict, raw: str, *, eos: bool = True) -> dict:
    """Score one raw completion. Supply the actual stop flag for generated text.

    Only an accepted expression using the intended binary operation and exact
    integer operands earns reward. A matching value alone is diagnostic.
    A capped completion is ineligible even if its prefix happens to parse.
    """
    if type(eos) is not bool:
        raise TypeError("Expected a boolean end-of-sequence flag")
    op, terms, answer, extra = _reference(case)
    result = dict(reward=0.0, selection_correct=False, operation_correct=False,
                  terms_correct=False, used_distractor=False, value_correct=False,
                  computed=False)
    if not eos or not isinstance(raw, str):
        return result
    request = handle_request(raw)
    if request["status"] != "computed":
        return result

    # The bounded calculator already parsed the entire expression. Its grammar
    # has no implicit multiplication. Each unary sign therefore adds one more
    # operator than an expression tree with just binary operations would have.
    expression = request["expression"]
    literals = re.findall(r"[0-9.]+", expression)
    operators = re.findall(r"[-+*/%^]", expression)
    binary = len(operators) == len(literals) - 1
    operation_ok = binary and set(operators) == {op}
    terms_ok = False
    if binary and all(s.isdigit() for s in literals):
        chosen = [int(s) for s in literals]
        terms_ok = Counter(chosen) == Counter(terms) if op in ("+", "*") else chosen == terms
    used_extra = extra is not None and any(Fraction(s) == extra for s in literals)
    value_ok = request["value"] == str(answer)
    selected = operation_ok and terms_ok and value_ok and not used_extra
    result.update(reward=float(selected), selection_correct=selected, computed=True,
                  operation_correct=operation_ok, terms_correct=terms_ok,
                  used_distractor=used_extra, value_correct=value_ok)
    return result
