"""Compare two proposed steps, assuming exactly one is valid.

The same frozen digit scorer is used independently and with the pair in
both orders. This is an experimental diagnostic, never a proof certificate.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Iterable, Sequence

SINGLE = ("Check the proposed step using the givens and prior steps. Use synthetic reasoning "
          "in geometry. Reply with 1 if justified or 0 otherwise. Output only the digit.")
DIRECT = ("Check the two proposed steps using the givens and prior steps. Use synthetic "
          "reasoning in geometry. Exactly one step is justified. Reply with 1 if the first "
          "step is justified or 0 if the second is justified. Output only the digit.")


def step_chats(problem: str, first: str, second: str, prior: Sequence[str] = ()):
    """Return four independent conversations in A, B, AB, BA order."""
    if isinstance(prior, (str, bytes)):
        raise ValueError("Prior steps must be a sequence of statements")
    for text in (problem, first, second, *prior):
        if not isinstance(text, str) or not text.strip() or "<|" in text:
            raise ValueError("Expected nonempty text without control tokens")
    if first.split() == second.split():
        raise ValueError("The two steps must be distinct")
    history = "\n".join(prior) or "None."
    context = f"Problem\n{problem}\n\nPrior steps\n{history}\n\n"

    def chat(system, proposal):
        return [{"role": "system", "content": system},
                {"role": "user", "content": context + proposal}]

    return (
        chat(SINGLE, f"Proposed step\n{first}"),
        chat(SINGLE, f"Proposed step\n{second}"),
        chat(DIRECT, f"First step\n{first}\n\nSecond step\n{second}"),
        chat(DIRECT, f"First step\n{second}\n\nSecond step\n{first}"),
    )


def _sign(x):
    return (x > 0) - (x < 0)


@dataclass(frozen=True)
class Comparison:
    """Four logit differences for 1 minus 0, in step_chats order.

    Relative choices are +1 for A, -1 for B, or 0 for abstention.
    Standalone verdicts use +1 for valid and -1 for invalid.
    """

    a: float
    b: float
    ab: float
    ba: float

    def __post_init__(self):
        if not all(isfinite(x) for x in (self.a, self.b, self.ab, self.ba)):
            raise ValueError("Expected finite scores")

    @property
    def rank(self):
        return _sign(self.a - self.b)

    @property
    def direct(self):
        """Only choose a step when both orders select the same content."""
        return _sign(self.ab) if _sign(self.ab) == -_sign(self.ba) else 0

    @property
    def position(self):
        """Return +1/-1 for always choosing first/second, zero otherwise."""
        return _sign(self.ab) if _sign(self.ab) == _sign(self.ba) else 0

    def verdicts(self, cutoff=0.0):
        if not isfinite(cutoff):
            raise ValueError("Expected a finite cutoff")
        return _sign(self.a - cutoff), _sign(self.b - cutoff)


def fit_cutoff(development: Iterable[tuple[Comparison, int]]) -> float:
    """Optimize complete pairs on development only. Keys are +1 for A or -1 for B."""
    rows = tuple(development)
    if not rows or any(type(key) is not int or key not in (-1, 1) for _, key in rows):
        raise ValueError("Expected labeled development pairs")

    def quality(t):
        pairs = correct = 0
        for result, key in rows:
            left, right = result.verdicts(t)
            pairs += left == key and right == -key
            correct += (left == key) + (right == -key)
        # Prefer more correct single verdicts, then smaller magnitude, then lower cutoff.
        return pairs, correct, -abs(t), -t

    return max((i / 4 for i in range(-16, 17)), key=quality)


def digit_scorer(model, tokenizer):
    """Make a batched scorer for a loaded Qwen2-style causal LM in eval mode.

    Supply the underlying Qwen model with the intended adapter already active.
    Never append an answer to a chat. This function does not generate text.
    """
    import torch
    from .step_head import StepHead

    digits = [tokenizer.encode(s, add_special_tokens=False) for s in ("0", "1")]
    if not all(len(tokens) == 1 for tokens in digits) or tokenizer.pad_token_id is None:
        raise ValueError("Need single-token digits and a padding token")
    head = StepHead.from_digits(model.get_output_embeddings(), digits[0][0], digits[1][0], trainable=False)

    @torch.inference_mode()
    def score(chats):
        if model.training or not chats:
            raise ValueError("Expected evaluation mode and nonempty prompts")
        inputs = []
        for chat in chats:
            if [turn["role"] for turn in chat] != ["system", "user"]:
                raise ValueError("Expected an unlabeled step prompt")
            tokens = tokenizer.apply_chat_template(chat, tokenize=True, add_generation_prompt=True,
                                                   return_dict=False)
            if not tokens or tokenizer.pad_token_id in tokens or len(tokens) > model.config.max_position_embeddings:
                raise ValueError("Invalid prompt or context overflow")
            inputs.append(tokens)
        width = max(map(len, inputs))
        pad = tokenizer.pad_token_id
        ids = torch.tensor([[pad] * (width - len(seq)) + seq for seq in inputs],
                           device=model.get_input_embeddings().weight.device)
        values = head.score(model.model, ids, ids.ne(pad).long()).tolist()
        if len(values) != len(chats) or not all(map(isfinite, values)):
            raise ValueError("Invalid digit logits")
        return values

    return score
