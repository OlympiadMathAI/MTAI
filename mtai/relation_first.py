"""Generate a short mathematical relation directly from a problem, without an adapter."""
from __future__ import annotations

from .condition_check import LIMIT, observation_chat

PREFIX = r"\("
INSTRUCTION = (
    r"Write one useful mathematical relation that follows from the decisive condition. "
    r"Start with the calculation, not an introduction. Use the given values. "
    r"Give a single inline LaTeX formula ending in \) and stop. "
    r"Use synthetic reasoning in geometry."
)
EXAMPLES = (
    ("An arithmetic sequence starts 4, 9. Find the sixth term.",
     r"\(d=9-4=5,\quad a_6=4+5d=29\)"),
    ("Triangle PQR has angles P and Q of 48 and 64 degrees. Find angle R.",
     r"\(\angle R=180^\circ-48^\circ-64^\circ=68^\circ\)"),
    ("Eight runners compete without ties. How many ways can gold and silver be awarded?",
     r"\(N=8\cdot 7=56\)"),
    ("Find the greatest common divisor of 56 and 42.",
     r"\(\gcd(56,42)=\gcd(42,14)=14\)"),
)


def relation_chat(problem):
    """Four fixed demonstrations, then only the new problem."""
    chat = [{"role": "system", "content": INSTRUCTION}]
    for example, formula in EXAMPLES:
        chat.extend([{"role": "user", "content": "Problem\n" + example},
                     {"role": "assistant", "content": formula}])
    chat.append(observation_chat(problem)[1])
    return chat


def relation_input(tokenizer, problem):
    """Append the opening math delimiter as a prefix, without supplying any values."""
    prefix = tokenizer.encode(PREFIX, add_special_tokens=False)
    if not prefix:
        raise ValueError("Expected a nonempty math delimiter")
    return tokenizer.apply_chat_template(
        relation_chat(problem), tokenize=True, add_generation_prompt=True, return_dict=False
    ) + prefix


def generate_relations(model, tokenizer, problems):
    """Greedy CPU-compatible decoding with the original observation budget.

    Return all generated text, even when it includes prose, goes wrong or
    reaches the cap. The opening delimiter is input, never a generated token.
    """
    import torch

    if model.training or isinstance(problems, (str, bytes)) or not problems:
        raise ValueError("Expected an evaluation model and a batch of problems")
    pad, eos = tokenizer.pad_token_id, tokenizer.eos_token_id
    if pad is None or eos is None or pad == eos:
        raise ValueError("Need distinct padding and stop tokens")
    inputs = [relation_input(tokenizer, q) for q in problems]
    width = max(map(len, inputs))
    if width + LIMIT > model.config.max_position_embeddings or any(pad in seq for seq in inputs):
        raise ValueError("Invalid prompt or context overflow")
    ids = torch.tensor([[pad] * (width - len(seq)) + seq for seq in inputs],
                       device=model.get_input_embeddings().weight.device)
    with torch.inference_mode():
        output = model.generate(input_ids=ids, attention_mask=ids.ne(pad).long(),
                                max_new_tokens=LIMIT, do_sample=False, num_beams=1,
                                eos_token_id=eos, pad_token_id=pad, use_cache=True)
    if not torch.equal(output[:, :width], ids) or not 0 < output.shape[1] - width <= LIMIT:
        raise ValueError("Unexpected generation output")
    notes = []
    for tail in output[:, width:].tolist():
        stopped = eos in tail
        if stopped:
            tail = tail[:tail.index(eos) + 1]
        elif len(tail) != LIMIT:
            raise ValueError("Short generation without a stop token")
        body = tokenizer.decode(tail, skip_special_tokens=True).strip()
        notes.append(dict(text=PREFIX + body if body else "", ids=tail, stopped=stopped))
    return notes
