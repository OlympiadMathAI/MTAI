"""Ask for one observation before judging a step. Observations are unverified."""
from __future__ import annotations

from math import isfinite
from numbers import Real

from .paired_step_checker import SINGLE

LIMIT = 64
INSTRUCTION = (
    "State the decisive condition and derive one useful mathematical consequence. "
    "Write just one short sentence with the relation or calculation. "
    "Use synthetic reasoning in geometry. Do not write a full solution."
)


def _text(value, allow_empty=False):
    if not isinstance(value, str) or (not allow_empty and not value.strip()) or "<|" in value:
        raise ValueError("Expected ordinary text without control tokens")
    return value


def observation_chat(problem):
    """No candidate, key, answer or reference appears in the request."""
    return [{"role": "system", "content": INSTRUCTION},
            {"role": "user", "content": "Problem\n" + _text(problem)}]


def verdict_chats(problem, step, observation):
    """Match the original digit prompt and add one explicitly untrusted observation."""
    context = f"Problem\n{_text(problem)}\n\nPrior steps\nNone.\n\n"
    proposal = f"Proposed step\n{_text(step)}"
    observation = " ".join(_text(observation, allow_empty=True).split())
    note = f"Unverified observation (check before using)\n{observation}\n\n" if observation else ""
    return tuple([{"role": "system", "content": SINGLE},
                  {"role": "user", "content": context + extra + proposal}] for extra in ("", note))


def standalone(scores, key):
    """At a fixed zero cutoff, account for each verdict, including ties as misses."""
    if len(scores) != 2 or len(key) != 2 or any(type(y) is not int or y not in (0, 1) for y in key):
        raise ValueError("Expected two scores and two integer labels in {0,1}")
    if any(isinstance(x, bool) or not isinstance(x, Real) or not isfinite(x) for x in scores):
        raise ValueError("Expected finite real scores")
    wrong_yes = sum(x > 0 and y == 0 for x, y in zip(scores, key))
    wrong_no = sum(x < 0 and y == 1 for x, y in zip(scores, key))
    ties = sum(x == 0 for x in scores)
    correct = 2 - wrong_yes - wrong_no - ties
    return dict(correct=correct, pair=correct == 2, false_accepts=wrong_yes,
                false_rejects=wrong_no, ties=ties)


def generate_observations(model, tokenizer, problems):
    """Greedy batched decoder-only inference with a hard cap and no answer selection."""
    import torch

    if model.training or isinstance(problems, (str, bytes)) or not problems:
        raise ValueError("Expected an evaluation model and a nonempty problem batch")
    pad, eos = tokenizer.pad_token_id, tokenizer.eos_token_id
    if pad is None or eos is None or pad == eos:
        raise ValueError("Need distinct padding and stop tokens")
    inputs = [tokenizer.apply_chat_template(observation_chat(q), tokenize=True,
                                           add_generation_prompt=True, return_dict=False)
              for q in problems]
    width = max(map(len, inputs))
    if width + LIMIT > model.config.max_position_embeddings or any(not seq or pad in seq for seq in inputs):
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
        text = tokenizer.decode(tail, skip_special_tokens=True).strip()
        notes.append(dict(text=text, ids=tail, stopped=stopped))
    return notes
