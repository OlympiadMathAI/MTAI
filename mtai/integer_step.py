"""Generate one integer relation. The language model never receives the finite model."""
from __future__ import annotations

from .finite_relation import MAX_DIGITS, check_relation, parse_claim

START = "t = "
BUDGET = MAX_DIGITS + 2  # optional sign, digits and stop
SYSTEM = ("Find only the requested intermediate integer t. Reply with t = followed by "
          "one base-ten integer. Do not give the final solution or any explanation.")
EXAMPLES = (
    ("A cube has edge length 3. Find its volume.", "the area of one face", 9),
    ("A sequence starts at 17 and decreases by 5 each turn. Find the tenth term.",
     "the second term", 12),
    ("How many pairs of dice show a total of 7?", "the second die if the first is 4", 3),
)


def _question(problem, quantity):
    if any(not isinstance(s, str) or not s.strip() or "<|" in s for s in (problem, quantity)):
        raise ValueError("Expected problem and intermediate quantity without control tokens")
    return {"role": "user", "content": f"Problem\n{problem}\n\nLet t be {quantity}. Find t only."}


def proposal_chat(problem, quantity):
    chat = [{"role": "system", "content": SYSTEM}]
    for q, item, n in EXAMPLES:
        chat.extend([_question(q, item), {"role": "assistant", "content": START + str(n)}])
    return chat + [_question(problem, quantity)]


def proposal_ids(tokenizer, problem, quantity):
    ids = tokenizer.apply_chat_template(proposal_chat(problem, quantity), tokenize=True,
                                        add_generation_prompt=True, return_dict=False)
    return ids + tokenizer.encode(START, add_special_tokens=False)


def _grammar(tokenizer, width):
    """Restrict notation only. Bounds, valid assignments and answers stay hidden."""
    tokens = [tokenizer.encode(c, add_special_tokens=False) for c in "0123456789-"]
    if any(len(seq) != 1 for seq in tokens):
        raise ValueError("Expected single-token decimal digits and minus sign")
    *digits, minus = [seq[0] for seq in tokens]
    stop, pad = tokenizer.eos_token_id, tokenizer.pad_token_id
    if stop is None or pad is None or len({*digits, minus, stop, pad}) != 13:
        raise ValueError("Expected distinct digit, sign, stop and pad tokens")

    def allowed(batch_index, sequence):
        suffix = sequence[width:].tolist()
        if not suffix:
            return digits + [minus]
        if stop in suffix:
            return [stop]
        if suffix == [minus]:
            return digits[1:]
        size = len(suffix) - int(suffix[0] == minus)
        if suffix[0] == digits[0] or size >= MAX_DIGITS:
            return [stop]
        return digits + [stop]

    return allowed


def propose(model, tokenizer, requests):
    """Greedily decode exactly one signed integer for each (problem, quantity)."""
    import torch

    if model.training or not requests:
        raise ValueError("Expected a model in evaluation mode and a nonempty batch")
    inputs = [proposal_ids(tokenizer, q, item) for q, item in requests]
    width = max(map(len, inputs))
    allowed = _grammar(tokenizer, width)
    pad, eos = tokenizer.pad_token_id, tokenizer.eos_token_id
    if width + BUDGET > model.config.max_position_embeddings or any(pad in seq for seq in inputs):
        raise ValueError("Invalid input or context overflow")
    ids = torch.tensor([[pad] * (width - len(seq)) + seq for seq in inputs],
                       device=model.get_input_embeddings().weight.device)
    with torch.inference_mode():
        output = model.generate(input_ids=ids, attention_mask=ids.ne(pad).long(),
                                prefix_allowed_tokens_fn=allowed, max_new_tokens=BUDGET,
                                do_sample=False, num_beams=1, eos_token_id=eos, pad_token_id=pad,
                                use_cache=True)
    if not torch.equal(output[:, :width], ids) or not 0 < output.shape[1] - width <= BUDGET:
        raise ValueError("Unexpected decoder output")
    proposals = []
    for tail in output[:, width:].tolist():
        stopped = eos in tail
        if stopped:
            tail = tail[:tail.index(eos) + 1]
        text = START + tokenizer.decode(tail, skip_special_tokens=True)
        # Never turn a truncated numeric prefix into a verified relation.
        proposals.append({"text": text, "ids": tail, "stopped": stopped})
    return proposals


def gate(spec, proposal):
    """Release a canonical relation only after it passes the independent check."""
    text = proposal["text"] if proposal["stopped"] is True else None
    verdict = check_relation(spec, text)
    passed = f"t = {parse_claim(text)}" if verdict["status"] == "verified" else None
    return {"verdict": verdict, "released": passed}
