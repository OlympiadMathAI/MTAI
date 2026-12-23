"""Assisted retry with a qualitative explanation at calculation time only."""
from __future__ import annotations

import re

from .fresh_retry import fresh_gate, generate_fresh
from .hint_retry import _EXCLUDED, generate_plans, planned_problem as phrase_problem, validate_hint
from .integer_step import gate

_BLOCKED = _EXCLUDED | {"answer", "answers", "formula", "solution", "equals"}


def validate_concept(text):
    """Check form only. Review the meaning of evaluator-supplied hints separately."""
    if (not isinstance(text, str) or len(text) > 240
            or not re.fullmatch(r"[A-Za-z]+(?:,? [A-Za-z]+){7,23}\.", text)
            or _BLOCKED.intersection(re.findall(r"[a-z]+", text.lower()))):
        raise ValueError("Use one English sentence of 8 to 24 words without numbers or operations")
    return text


def planned_problem(problem, plan, hint, concept):
    """Keep the complete supplied-phrase plan and append one explanation."""
    return (phrase_problem(problem, plan, hint)
            + "\n\nConceptual hint: " + validate_concept(concept))


def concept_once(model, tokenizer, problem, quantity, spec, initial, mode="concept", *, hint, concept):
    if mode != "concept":
        raise ValueError("Expected concept mode")
    if gate(spec, initial)["verdict"]["status"] != "refuted":
        return None
    validate_hint(problem, hint)
    validate_concept(concept)
    plan, = generate_plans(model, tokenizer, [(problem, quantity)], [hint])
    request = (planned_problem(problem, plan, hint, concept), quantity)
    proposal, = generate_fresh(model, tokenizer, [request], "expression")
    return {"mode": mode, "assisted": True, "plan": plan, "concept": concept,
            "proposal": proposal, **fresh_gate(spec, proposal, "expression")}
