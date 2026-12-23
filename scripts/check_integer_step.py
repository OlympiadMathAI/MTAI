"""Check one intermediate integer before optionally continuing a solution offline."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.concept_retry import concept_once, validate_concept
from mtai.condition_retry import condition_once
from mtai.finite_relation import check_relation
from mtai.fresh_retry import MODES as FRESH_MODES, fresh_once
from mtai.hint_retry import hint_once, validate_hint
from mtai.integer_retry import MODES, retry_once
from mtai.integer_step import gate, proposal_chat, propose
from mtai.words_retry import words_once


def _load(threads):
    from scripts.compare_steps import MODEL, REVISION
    from scripts.sample_finite_rewards import load_base

    return load_base({"model": MODEL, "revision": REVISION}, threads)


def continue_solution(model, tokenizer, problem, quantity, released):
    import torch

    chat = [
        {"role": "system", "content": "Solve the problem using the checked intermediate value. "
         "Explain the remaining steps. Use synthetic reasoning in geometry."},
        {"role": "user", "content": f"Problem\n{problem}\n\nLet t be {quantity}. "
         f"The supplied finite constraints establish {released}."},
    ]
    ids = tokenizer.apply_chat_template(chat, tokenize=True, add_generation_prompt=True,
                                        return_dict=False)
    budget = 384
    if len(ids) + budget > model.config.max_position_embeddings:
        raise ValueError("Continuation exceeds context limit")
    tokens = torch.tensor([ids], device=model.get_input_embeddings().weight.device)
    with torch.inference_mode():
        output = model.generate(input_ids=tokens, attention_mask=torch.ones_like(tokens),
                                max_new_tokens=budget, do_sample=False, num_beams=1,
                                pad_token_id=tokenizer.pad_token_id,
                                eos_token_id=tokenizer.eos_token_id)
    tail = output[0, len(ids):].tolist()
    return {"text": tokenizer.decode(tail, skip_special_tokens=True),
            "hit_limit": tokenizer.eos_token_id not in tail}


RETRIES = {**dict.fromkeys(MODES, retry_once), **dict.fromkeys(FRESH_MODES, fresh_once),
           "condition": condition_once, "words": words_once, "hint": hint_once, "concept": concept_once}


def check(case, *, claim=None, threads=4, continue_solution_if_verified=False, retry=None,
          hint=None, concept=None):
    if not isinstance(case, dict) or set(case) != {"problem", "quantity", "spec"}:
        raise ValueError("Supply a problem, an intermediate quantity and a finite spec")
    if threads < 1:
        raise ValueError("Expected a positive CPU thread count")
    if retry is not None and retry not in RETRIES:
        raise ValueError("Unknown retry mode")
    problem, quantity, spec = case["problem"], case["quantity"], case["spec"]
    proposal_chat(problem, quantity)
    options = {}
    if retry in ("hint", "concept"):
        options["hint"] = validate_hint(problem, hint)
    elif hint is not None:
        raise ValueError("A supplied phrase requires --retry hint or --retry concept")
    if retry == "concept":
        options["concept"] = validate_concept(concept)
    elif concept is not None:
        raise ValueError("A conceptual hint requires --retry concept")
    check_relation(spec, None)  # Validate the trusted specification before loading weights.
    loaded = None
    if claim is None:
        loaded = _load(threads)
        proposal, = propose(*loaded, [(problem, quantity)])
    else:
        proposal = {"text": claim, "stopped": True}
    decision = gate(spec, proposal)
    result = {"source": "model" if claim is None else "supplied", "proposal": proposal,
              **decision, "unchecked_continuation": None,
              "scope": "Only the intermediate value under the supplied constraints is checked."}
    if retry is not None and decision["verdict"]["status"] == "refuted":
        if loaded is None:
            loaded = _load(threads)
        attempt = RETRIES[retry]
        revision = attempt(*loaded, problem, quantity, spec, proposal, retry, **options)
        if revision is None:
            raise RuntimeError("Refutation changed on recheck")
        # Preserve the initial evidence. Only the final proposal may reach the solver.
        result["initial"] = {"source": result["source"], "proposal": proposal, **decision}
        result.update(revision, source="model retry")
    if continue_solution_if_verified and result["released"] is not None:
        model, tokenizer = loaded if loaded is not None else _load(threads)
        result["unchecked_continuation"] = continue_solution(
            model, tokenizer, problem, quantity, result["released"])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, required=True, help="Trusted problem and finite constraints in JSON")
    parser.add_argument("--claim", help="Check a supplied relation such as 't = 4' instead of generating one")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--retry", choices=tuple(RETRIES),
                        help="Retry a refutation once. Blind and feedback show the old number. "
                             "The other modes start fresh. Condition and words select a phrase "
                             "and operation before calculation. Words excludes digits from the "
                             "quoted phrase. Hint uses a supplied phrase. Concept also supplies "
                             "an explanation when writing the calculation.")
    parser.add_argument("--hint", help="With hint or concept, quote up to six words from the problem "
                        "without numbers or operations. The full problem stays visible.")
    parser.add_argument("--concept", help="With --retry concept, supply one English sentence of "
                        "8 to 24 words explaining a relation without numbers, formulas or answers.")
    parser.add_argument("--continue", action="store_true", dest="continue_solution_if_verified",
                        help="Only after verification, ask cached Qwen for an unchecked solution")
    args = vars(parser.parse_args())
    case = json.loads(args.pop("case").read_text(encoding="utf-8"))
    print(json.dumps(check(case, **args), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
