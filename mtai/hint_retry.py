"""Assisted diagnostic. Supply a source quote and leave the calculation to Qwen."""
from __future__ import annotations

import re

from . import words_retry
from .condition_retry import OPERATIONS, PLAN_LIMIT, SEPARATOR, _follow, _spans, plan_ids
from .fresh_retry import fresh_gate, generate_fresh
from .integer_step import gate

# A lexical guard for English hints. Review the mathematical meaning before use.
_EXCLUDED = frozenset("""
    zero one two three four five six seven eight nine ten eleven twelve thirteen
    fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty
    sixty seventy eighty ninety hundred thousand million billion trillion
    add adds added adding addition plus sum subtract subtracts subtracting subtracted
    subtraction minus difference multiply multiplies multiplying multiplied
    multiplication times product divide divides dividing divided division quotient
    double twice triple half
""".split())


def validate_hint(problem, hint):
    """Require a short verbatim phrase. This cannot detect all semantic hints."""
    if (not isinstance(hint, str) or not re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+){0,5}", hint)
            or _EXCLUDED.intersection(hint.casefold().split()) or hint not in _spans(problem)):
        raise ValueError("Supply a short English phrase from the problem without numbers or operations")
    return hint


def _plan_grammar(tokenizer, problem, hint):
    """Restrict the existing planner to one quote, retaining all four operations."""
    validate_hint(problem, hint)
    tree = words_retry._plan_grammar(tokenizer, problem)
    prefix = (tokenizer.encode(hint, add_special_tokens=False)
              + tokenizer.encode(SEPARATOR, add_special_tokens=False))
    try:
        suffixes = _follow(tree, prefix)
        for op in OPERATIONS:
            ids = tokenizer.encode(op, add_special_tokens=False) + [tokenizer.eos_token_id]
            if _follow(suffixes, ids)[None] != (hint, op):
                raise ValueError("Unexpected hint path")
    except KeyError as exc:
        raise ValueError("Hint is outside the planner token budget") from exc
    for token in reversed(prefix):
        suffixes = {token: suffixes}
    return suffixes


def generate_plans(model, tokenizer, requests, hints):
    """Use the same prompts and decoding limits as the self-selected planner."""
    import torch

    if model.training or not requests or len(requests) != len(hints):
        raise ValueError("Expected an evaluation model and one hint per request")
    inputs = [plan_ids(tokenizer, *item) for item in requests]
    width = max(map(len, inputs))
    pad, eos = tokenizer.pad_token_id, tokenizer.eos_token_id
    if width + PLAN_LIMIT > model.config.max_position_embeddings or any(pad in seq for seq in inputs):
        raise ValueError("Invalid planning prompt or context overflow")
    choices = [_plan_grammar(tokenizer, problem, hint)
               for (problem, _), hint in zip(requests, hints, strict=True)]

    def allowed(batch_index, sequence):
        tail = sequence[width:].tolist()
        return [eos] if eos in tail else list(_follow(choices[batch_index], tail))

    ids = torch.tensor([[pad] * (width - len(seq)) + seq for seq in inputs],
                       device=model.get_input_embeddings().weight.device)
    with torch.inference_mode():
        output = model.generate(input_ids=ids, attention_mask=ids.ne(pad).long(),
                                prefix_allowed_tokens_fn=allowed, max_new_tokens=PLAN_LIMIT,
                                do_sample=False, num_beams=1, eos_token_id=eos,
                                pad_token_id=pad, use_cache=True)
    if not torch.equal(output[:, :width], ids) or not 0 < output.shape[1] - width <= PLAN_LIMIT:
        raise ValueError("Unexpected planning output")

    plans = []
    for tree, tail in zip(choices, output[:, width:].tolist(), strict=True):
        if eos not in tail:
            raise ValueError("Incomplete assisted plan")
        tail = tail[:tail.index(eos) + 1]
        phrase, op = _follow(tree, tail)[None]
        plans.append(dict(condition=phrase, operation=op, ids=tail, stopped=True))
    return plans


def planned_problem(problem, plan, hint):
    if plan.get("condition") != validate_hint(problem, hint):
        raise ValueError("Selected phrase does not match the supplied hint")
    return words_retry.planned_problem(problem, plan)


def hint_once(model, tokenizer, problem, quantity, spec, initial, mode="hint", *, hint):
    if mode != "hint":
        raise ValueError("Expected hint mode")
    if gate(spec, initial)["verdict"]["status"] != "refuted":
        return None
    plan, = generate_plans(model, tokenizer, [(problem, quantity)], [hint])
    request = (planned_problem(problem, plan, hint), quantity)
    proposal, = generate_fresh(model, tokenizer, [request], "expression")
    return {"mode": mode, "assisted": True, "plan": plan, "proposal": proposal,
            **fresh_gate(spec, proposal, "expression")}
