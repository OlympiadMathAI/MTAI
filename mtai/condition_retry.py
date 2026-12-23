"""One fresh arithmetic retry with a short, model-selected plan."""
from __future__ import annotations

import re

from .fresh_retry import fresh_gate, generate_fresh
from .integer_step import EXAMPLES, _question, gate

PREFIX = "Condition: "
SEPARATOR = "\nFinal operation: "
OPERATIONS = ("add", "subtract", "multiply", "divide")
MAX_WORDS = 6
SPAN_TOKENS = 12
PLAN_LIMIT = 24
_DEMOS = (("cube", "multiply"), ("decreases by 5", "subtract"),
          ("total of 7", "subtract"))
_INSTRUCTION = (
    "A previous attempt failed. Plan how to compute only the requested intermediate integer t. "
    "Quote the short phrase from the problem that determines the calculation. "
    "Choose the final arithmetic operation after any preliminary steps. "
    "Use exactly two lines: Condition: <one to six consecutive words> and "
    "Final operation: <add, subtract, multiply or divide>. Do not calculate a result."
)


def _plan_question(problem, quantity):
    turn = _question(problem, quantity)
    turn["content"] = turn["content"].removesuffix(" Find t only.") + " Plan the calculation for t."
    return turn


def plan_chat(problem, quantity):
    """The planner has no input for the rejected value, constraints or target."""
    messages = [{"role": "system", "content": _INSTRUCTION}]
    for (q, item, _), (phrase, op) in zip(EXAMPLES, _DEMOS, strict=True):
        messages.extend([_plan_question(q, item),
                         {"role": "assistant", "content": PREFIX + phrase + SEPARATOR + op}])
    return messages + [_plan_question(problem, quantity)]


def plan_ids(tokenizer, problem, quantity):
    ids = tokenizer.apply_chat_template(plan_chat(problem, quantity), tokenize=True,
                                        add_generation_prompt=True, return_dict=False)
    return ids + tokenizer.encode(PREFIX, add_special_tokens=False)


def _spans(problem):
    """All short contiguous word sequences within one clause, in source order."""
    for clause in re.split(r"[,.;:!?\n]", problem):
        words = list(re.finditer(r"\w+(?:[-'’]\w+)*", clause))
        for i, first in enumerate(words):
            for last in words[i:i + MAX_WORDS]:
                phrase = clause[first.start():last.end()]
                if re.fullmatch(r"[\w'’ -]+", phrase):
                    yield phrase


def planned_problem(problem, plan):
    """Allow only a source phrase and an operation to reach the expression prompt."""
    phrase, op = plan.get("condition"), plan.get("operation")
    if (plan.get("stopped") is not True or op not in OPERATIONS or
            not isinstance(phrase, str) or phrase not in _spans(problem)):
        raise ValueError("Expected a complete plan with a quoted condition and a known operation")
    return (problem + "\n\nYour preliminary plan (check against the problem):\n"
            + PREFIX + phrase + SEPARATOR + op)


def _plan_grammar(tokenizer, problem):
    """Build a token trie. No label from the evaluator selects a path."""
    def encode(text):
        return tokenizer.encode(text, add_special_tokens=False)

    stop, pad = tokenizer.eos_token_id, tokenizer.pad_token_id
    if stop is None or pad is None or stop == pad:
        raise ValueError("Expected distinct stop and padding tokens")
    endings = {op: encode(SEPARATOR) + encode(op) + [stop] for op in OPERATIONS}
    root = {}
    for phrase in dict.fromkeys(_spans(problem)):
        ids = encode(phrase)
        if not ids or len(ids) > SPAN_TOKENS:
            continue
        for op, suffix in endings.items():
            path = ids + suffix
            if len(path) > PLAN_LIMIT or pad in path or stop in path[:-1]:
                raise ValueError("Invalid plan token encoding")
            node = root
            for token in path:
                node = node.setdefault(token, {})
            if node.setdefault(None, (phrase, op)) != (phrase, op):
                raise ValueError("Ambiguous plan token encoding")
    if not root:
        raise ValueError("The problem has no encodable condition phrase")
    return root


def _follow(tree, ids):
    for token in ids:
        tree = tree[token]
    return tree


def generate_plans(model, tokenizer, requests):
    """Greedily select one phrase and one final operation for each question."""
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


def condition_once(model, tokenizer, problem, quantity, spec, initial, mode="condition"):
    if mode != "condition":
        raise ValueError("Expected condition mode")
    if gate(spec, initial)["verdict"]["status"] != "refuted":
        return None
    plan, = generate_plans(model, tokenizer, [(problem, quantity)])
    request = (planned_problem(problem, plan), quantity)
    proposal, = generate_fresh(model, tokenizer, [request], "expression")
    return {"mode": mode, "plan": plan, "proposal": proposal,
            **fresh_gate(spec, proposal, "expression")}
