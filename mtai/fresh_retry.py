"""Retry a refuted step in a new conversation, without showing the old number."""
from __future__ import annotations

import re

from .calculator_tool import handle_request
from .finite_relation import MAX_DIGITS, parse_claim
from .integer_step import EXAMPLES, START, _grammar, _question, gate

MODES = ("direct", "expression")
LIMIT = 32
_FORMULAS = ("3*3", "17-5", "7-4")
_INSTRUCTION = (
    "A previous attempt failed. Start from the problem alone. Check which conditions "
    "determine the requested intermediate integer t. Ignore the final question. "
    "Reply only with t = followed by "
)


def fresh_chat(problem, quantity, mode):
    """Only the public question, quantity and output format enter the new chat."""
    if mode not in MODES:
        raise ValueError("Expected direct or expression")
    form = ("one signed base-ten integer." if mode == "direct" else
            "one unevaluated arithmetic expression. Use integers, + - * / and parentheses. "
            "Include a binary operation. Use * for multiplication. Omit spaces.")
    chat = [{"role": "system", "content": _INSTRUCTION + form}]
    for (q, item, value), formula in zip(EXAMPLES, _FORMULAS, strict=True):
        answer = str(value) if mode == "direct" else formula
        chat.extend([_question(q, item), {"role": "assistant", "content": START + answer}])
    return chat + [_question(problem, quantity)]


def fresh_ids(tokenizer, problem, quantity, mode):
    ids = tokenizer.apply_chat_template(fresh_chat(problem, quantity, mode), tokenize=True,
                                        add_generation_prompt=True, return_dict=False)
    return ids + tokenizer.encode(START, add_special_tokens=False)


def _expression_grammar(tokenizer, width):
    """Constrain notation, never the choice of operands or their values."""
    chars = "0123456789+-*/()"
    tokens = [tokenizer.encode(c, add_special_tokens=False) for c in chars]
    if any(len(ids) != 1 for ids in tokens):
        raise ValueError("Expected single-token arithmetic symbols")
    code = {c: ids[0] for c, ids in zip(chars, tokens)}
    symbols = {v: k for k, v in code.items()}
    stop, pad = tokenizer.eos_token_id, tokenizer.pad_token_id
    if stop is None or pad is None or len({*symbols, stop, pad}) != len(chars) + 2:
        raise ValueError("Expected distinct symbols, stop and padding")

    def allowed(batch_index, sequence):
        ids = sequence[width:].tolist()
        if stop in ids:
            return [stop]
        text = "".join(symbols[i] for i in ids)
        digits = "0123456789"
        if not text or text[-1] in "(+-*/":
            options = digits + "("
            if not text or text[-1] == "(":
                options += "-"
            return [code[c] for c in options]
        # At the end of a number or a closed group, allow an operator,
        # a matching parenthesis, or a stop after a complete calculation.
        depth = text.count("(") - text.count(")")
        options = "+-*/" + (")" if depth else "")
        tail = re.search(r"[0-9]+$", text)
        if tail and tail[0] != "0" and len(tail[0]) < MAX_DIGITS:
            options += digits
        choices = [code[c] for c in options]
        if not depth and re.search(r"[0-9)][+*/-]", text):
            choices.append(stop)
        return choices

    return allowed


def generate_fresh(model, tokenizer, requests, mode):
    """One greedy response per (problem, quantity), with no history from other attempts."""
    import torch

    if model.training or not requests:
        raise ValueError("Expected an evaluation model and a nonempty batch")
    inputs = [fresh_ids(tokenizer, q, t, mode) for q, t in requests]
    width = max(map(len, inputs))
    grammar = _grammar if mode == "direct" else _expression_grammar
    allowed = grammar(tokenizer, width)
    pad, eos = tokenizer.pad_token_id, tokenizer.eos_token_id
    if width + LIMIT > model.config.max_position_embeddings or any(pad in seq for seq in inputs):
        raise ValueError("Invalid retry prompt or context overflow")
    ids = torch.tensor([[pad] * (width - len(seq)) + seq for seq in inputs],
                       device=model.get_input_embeddings().weight.device)
    with torch.inference_mode():
        output = model.generate(input_ids=ids, attention_mask=ids.ne(pad).long(),
                                prefix_allowed_tokens_fn=allowed, max_new_tokens=LIMIT,
                                do_sample=False, num_beams=1, eos_token_id=eos,
                                pad_token_id=pad, use_cache=True)
    if not torch.equal(output[:, :width], ids) or not 0 < output.shape[1] - width <= LIMIT:
        raise ValueError("Unexpected decoder output")
    proposals = []
    for tail in output[:, width:].tolist():
        stopped = eos in tail
        if stopped:
            tail = tail[:tail.index(eos) + 1]
        text = START + tokenizer.decode(tail, skip_special_tokens=True)
        proposals.append({"text": text, "ids": tail, "stopped": stopped})
    return proposals


def fresh_gate(spec, proposal, mode):
    """Only independently verified integers may pass. Never round or repair a prefix."""
    if mode not in MODES:
        raise ValueError("Expected direct or expression")
    if mode == "direct":
        return {"calculation": None, **gate(spec, proposal)}
    text = proposal["text"]
    claim = None
    if proposal["stopped"] is not True:
        calculation = {"status": "rejected", "reason": "truncated"}
    elif (not isinstance(text, str) or len(text) >= len(START) + LIMIT
          or not re.fullmatch(r"t = [0-9()+*/-]+", text)):
        calculation = {"status": "rejected", "reason": "invalid_format"}
    else:
        calculation = handle_request("calc(" + text[len(START):] + ")")
        if calculation["status"] == "computed":
            candidate = START + calculation["value"]
            if parse_claim(candidate) is not None:
                claim = candidate
    checked = gate(spec, {"text": claim, "stopped": claim is not None})
    return {"calculation": calculation, **checked}


def fresh_once(model, tokenizer, problem, quantity, spec, initial, mode):
    if mode not in MODES:
        raise ValueError("Expected direct or expression")
    if gate(spec, initial)["verdict"]["status"] != "refuted":
        return None
    revision, = generate_fresh(model, tokenizer, [(problem, quantity)], mode)
    return {"mode": mode, "proposal": revision, **fresh_gate(spec, revision, mode)}
