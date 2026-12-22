"""Check a single integer claim against trusted, explicitly bounded premises.

No statement is inferred from prose. Only the supplied finite model is checked.
A value must hold on every feasible assignment. A count is over assignments,
so the author must ensure that these correspond one-to-one to the objects.
"""
from __future__ import annotations

import ast
from itertools import product
from math import prod
import operator
import re

MAX_ASSIGNMENTS = 100_000
MAX_DIGITS = 9
_CLAIM = re.compile(r"t[ \t]*=[ \t]*(0|-?[1-9][0-9]{0," + str(MAX_DIGITS - 1) + r"})")
_ARITHMETIC = {ast.Add: operator.add, ast.Sub: operator.sub,
               ast.Mult: operator.mul, ast.Mod: operator.mod}
_COMPARISON = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
               ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge}


def parse_claim(text):
    """Accept only a whole signed decimal assignment. Never extract a plausible substring."""
    if not isinstance(text, str) or len(text) > 64:
        return None
    match = _CLAIM.fullmatch(text.strip(" \t"))
    return int(match[1]) if match else None


def _bounded(n):
    return type(n) is int and abs(n) <= 10_000


def _formula(source, names, *, constraint):
    if (not isinstance(source, str) or len(source) > 128 or
            not re.fullmatch(r"[a-z0-9+*() %<>=!\t-]+", source)):
        raise ValueError("Invalid expression")
    try:
        tree = ast.parse(source.strip(), mode="eval").body
    except (SyntaxError, ValueError) as exc:
        raise ValueError("Malformed expression") from exc
    if sum(1 for _ in ast.walk(tree)) > 48:
        raise ValueError("Expression too complex")

    def arithmetic(node):
        if isinstance(node, ast.Name) and node.id in names:
            return operator.itemgetter(node.id)
        if isinstance(node, ast.Constant) and _bounded(node.value):
            return lambda row: node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            child = arithmetic(node.operand)
            return lambda row: -child(row)
        if isinstance(node, ast.BinOp) and type(node.op) in _ARITHMETIC:
            if isinstance(node.op, ast.Mod) and not (
                    isinstance(node.right, ast.Constant) and _bounded(node.right.value)
                    and node.right.value > 0):
                raise ValueError("Use a positive literal modulus")
            left, right = arithmetic(node.left), arithmetic(node.right)
            op = _ARITHMETIC[type(node.op)]
            return lambda row: op(left(row), right(row))
        raise ValueError("Unknown variable or unsupported operation")

    if not constraint:
        return arithmetic(tree)
    if (not isinstance(tree, ast.Compare) or len(tree.ops) != 1
            or type(tree.ops[0]) not in _COMPARISON):
        raise ValueError("Each constraint needs one comparison")
    left, right = arithmetic(tree.left), arithmetic(tree.comparators[0])
    op = _COMPARISON[type(tree.ops[0])]
    return lambda row: op(left(row), right(row))


def _prepare(spec):
    if not isinstance(spec, dict) or set(spec) != {"domains", "mode", "constraints", "target"}:
        raise ValueError("Expected domains, mode, constraints and target")
    domains, rules = spec["domains"], spec["constraints"]
    if not isinstance(domains, dict) or not 1 <= len(domains) <= 5:
        raise ValueError("Expected between one and five variables")
    ranges = []
    for name, bounds in domains.items():
        if (not isinstance(name, str) or not re.fullmatch("[a-su-z]", name)
                or not isinstance(bounds, list) or len(bounds) != 2
                or not all(map(_bounded, bounds)) or bounds[0] > bounds[1]):
            raise ValueError("Invalid variable or inclusive bounds")
        ranges.append(range(bounds[0], bounds[1] + 1))
    if prod(map(len, ranges)) > MAX_ASSIGNMENTS:
        raise ValueError("Too many possible assignments")
    if not isinstance(rules, list) or len(rules) > 12:
        raise ValueError("Expected up to twelve constraints")
    predicates = [_formula(s, domains, constraint=True) for s in rules]
    if spec["mode"] == "value":
        target = _formula(spec["target"], domains, constraint=False)
    elif spec["mode"] == "count" and spec["target"] is None:
        target = None
    else:
        raise ValueError("Use value with a target expression, or count with null")
    return tuple(domains), ranges, predicates, target


def check_relation(spec, claim):
    """Return an exact conditional verdict. Unknown and refuted must block continuation."""
    names, ranges, predicates, target = _prepare(spec)
    proposed = parse_claim(claim)
    if proposed is None:
        return {"status": "unknown", "reason": "Expected a complete integer relation"}
    feasible = 0
    witness = None
    for values in product(*ranges):
        row = dict(zip(names, values))
        if all(test(row) for test in predicates):
            feasible += 1
            if target is not None and witness is None and target(row) != proposed:
                witness = row
    report = {"claim": proposed, "feasible": feasible, "checked": prod(map(len, ranges))}
    if feasible == 0:
        return dict(report, status="unknown", reason="No feasible assignment")
    if target is None:
        return dict(report, status="verified" if feasible == proposed else "refuted",
                    basis="exhaustive count")
    if witness is not None:
        return dict(report, status="refuted", witness=witness, observed=target(witness),
                    basis="counterexample")
    return dict(report, status="verified", basis="all feasible substitutions")
