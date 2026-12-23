"""Plan a fresh calculation using a quoted phrase without digits."""
from __future__ import annotations

from . import condition_retry as control
from .condition_retry import PLAN_LIMIT, _follow, plan_ids
from .fresh_retry import fresh_gate, generate_fresh
from .integer_step import gate


def _digit_free(phrase):
    return isinstance(phrase, str) and not any(char.isdigit() for char in phrase)


def _plan_grammar(tokenizer, problem):
    """Retain exactly the control paths whose complete source quote has no digits."""
    tree = control._plan_grammar(tokenizer, problem)

    def prune(node):
        if None in node:
            phrase, _ = node[None]
            return _digit_free(phrase)
        for token in list(node):
            if not prune(node[token]):
                del node[token]
        return bool(node)

    if not prune(tree):
        raise ValueError("The problem has no encodable condition phrase without digits")
    return tree


def planned_problem(problem, plan):
    """Validate the quote separately before sending the full problem to the calculator prompt."""
    if not _digit_free(plan.get("condition")):
        raise ValueError("Expected a condition phrase without digits")
    return control.planned_problem(problem, plan)


def generate_plans(model, tokenizer, requests):
    """Keep the control prompts and greedy decoding, restricting only the quoted phrase."""
    import torch

    if model.training or not requests:
        raise ValueError("Expected an evaluation model and a nonempty batch")
    inputs = [plan_ids(tokenizer, *request) for request in requests]
    width = max(map(len, inputs))
    pad, eos = tokenizer.pad_token_id, tokenizer.eos_token_id
    if width + PLAN_LIMIT > model.config.max_position_embeddings or any(pad in seq for seq in inputs):
        raise ValueError("Invalid planning prompt or context overflow")
    choices = [_plan_grammar(tokenizer, q) for q, _ in requests]

    def allowed(batch_index, sequence):
        suffix = sequence[width:].tolist()
        if eos in suffix:
            return [eos]
        return list(_follow(choices[batch_index], suffix))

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
            raise ValueError("Incomplete planning output")
        tail = tail[:tail.index(eos) + 1]
        phrase, op = _follow(tree, tail)[None]
        plans.append({"condition": phrase, "operation": op, "ids": tail, "stopped": True})
    return plans


def words_once(model, tokenizer, problem, quantity, spec, initial, mode="words"):
    if mode != "words":
        raise ValueError("Expected words mode")
    if gate(spec, initial)["verdict"]["status"] != "refuted":
        return None
    plan, = generate_plans(model, tokenizer, [(problem, quantity)])
    request = (planned_problem(problem, plan), quantity)
    proposal, = generate_fresh(model, tokenizer, [request], "expression")
    return {"mode": mode, "plan": plan, "proposal": proposal,
            **fresh_gate(spec, proposal, "expression")}
