"""One optional, independently checked retry for a rejected integer step.

The caller supplies a trusted check from integer_step.gate. No witness, feasible
count, constraint, or proposed replacement is placed in the feedback message.
"""
from __future__ import annotations

from .finite_relation import parse_claim
from .integer_step import BUDGET, START, _grammar, gate, proposal_chat

MODES = ("blind", "feedback")
_HINTS = ("not right", "too low", "too high")


def retry_hint(verdict, mode):
    """Return only the direction of one mismatch, or no direction for the control."""
    if mode not in MODES or verdict.get("status") != "refuted":
        raise ValueError("Only refuted values can be retried with a supported mode")
    if verdict.get("basis") == "counterexample":
        observed = verdict.get("observed")
    elif verdict.get("basis") == "exhaustive count":
        observed = verdict.get("feasible")
    else:
        raise ValueError("Unknown refutation basis")
    claim = verdict.get("claim")
    if (type(claim) is not int or type(observed) is not int or observed == claim
            or parse_claim(START + str(claim)) != claim):
        raise ValueError("Expected a concrete integer mismatch")
    if mode == "blind":
        return _HINTS[0]
    return _HINTS[1] if claim < observed else _HINTS[2]


def retry_chat(problem, quantity, previous, hint):
    """Build a new chat without access to any other attempt or reference answer."""
    if type(previous) is not int or parse_claim(START + str(previous)) != previous or hint not in _HINTS:
        raise ValueError("Expected a prior integer and an allowed hint")
    request = (f"The verifier rejected your proposal. The integer was {hint}. "
               "Recheck the conditions and try again. Reply with t = followed by one integer only.")
    return proposal_chat(problem, quantity) + [
        {"role": "assistant", "content": START + str(previous)},
        {"role": "user", "content": request},
    ]


def retry_ids(tokenizer, problem, quantity, previous, hint):
    tokens = tokenizer.apply_chat_template(
        retry_chat(problem, quantity, previous, hint), tokenize=True,
        add_generation_prompt=True, return_dict=False)
    return tokens + tokenizer.encode(START, add_special_tokens=False)


def revise(model, tokenizer, requests):
    """Decode each (problem, quantity, rejected integer, hint) once, independently."""
    import torch

    if model.training or not requests:
        raise ValueError("Expected an evaluation model and a nonempty retry batch")
    inputs = [retry_ids(tokenizer, *args) for args in requests]
    width = max(map(len, inputs))
    allowed = _grammar(tokenizer, width)
    pad, eos = tokenizer.pad_token_id, tokenizer.eos_token_id
    if width + BUDGET > model.config.max_position_embeddings or any(pad in seq for seq in inputs):
        raise ValueError("Invalid retry prompt or context overflow")
    ids = torch.tensor([[pad] * (width - len(seq)) + seq for seq in inputs],
                       device=model.get_input_embeddings().weight.device)
    with torch.inference_mode():
        output = model.generate(input_ids=ids, attention_mask=ids.ne(pad).long(),
                                prefix_allowed_tokens_fn=allowed, max_new_tokens=BUDGET,
                                do_sample=False, num_beams=1, eos_token_id=eos,
                                pad_token_id=pad, use_cache=True)
    if not torch.equal(output[:, :width], ids) or not 0 < output.shape[1] - width <= BUDGET:
        raise ValueError("Unexpected decoder output")
    revisions = []
    for tail in output[:, width:].tolist():
        stopped = eos in tail
        if stopped:
            tail = tail[:tail.index(eos) + 1]
        text = START + tokenizer.decode(tail, skip_special_tokens=True)
        revisions.append({"text": text, "ids": tail, "stopped": stopped})
    return revisions


def retry_once(model, tokenizer, problem, quantity, spec, initial, mode):
    """Retry only after a fresh refutation. Never substitute the checker's answer."""
    if mode not in MODES:
        raise ValueError("Expected blind or feedback")
    verdict = gate(spec, initial)["verdict"]
    if verdict["status"] != "refuted":
        return None
    hint = retry_hint(verdict, mode)
    revision, = revise(model, tokenizer, [(problem, quantity, verdict["claim"], hint)])
    return {"mode": mode, "hint": hint, "proposal": revision, **gate(spec, revision)}
