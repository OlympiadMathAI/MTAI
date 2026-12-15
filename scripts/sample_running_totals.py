"""Compare immediate sums with left-to-right running totals on two checkpoints."""
from __future__ import annotations

from array import array
from itertools import accumulate
import json
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import sample_addition_format as formats
from scripts import sample_divisor_skills as skills
from scripts import sample_finite_rewards as sampler
from scripts.evaluate_local import save_json

ARMS = ("base-direct", "base-running", "pilot-direct", "pilot-running")


def messages(case, mode):
    if mode == "direct":
        return skills.messages(case, "sum")
    if mode != "running":
        raise ValueError("Unknown calculation mode")
    terms = skills.proper(case)
    expression = " + ".join(map(str, terms))
    question = (f"Calculate {expression}. Add from left to right. "
                "Start the array with the sum of the first two numbers. "
                "Then add each remaining number to the previous total and append the new total. "
                f"Return exactly {len(terms) - 1} running totals, ending with the final sum.")
    return [{"role": "system", "content": skills.SYSTEM}, {"role": "user", "content": question}]


def validate_cases(cases):
    skills.validate_cases(cases)
    for case in cases:
        values = list(accumulate(skills.proper(case)))[1:]
        if len(values) < 2:
            raise ValueError("Use at least three addends for a multi-step comparison")
        if len(json.dumps(values, separators=(",", ":"))) + 1 > sampler.finite.LIMIT:
            raise ValueError("A complete running calculation exceeds the token budget")


def grade(case, mode, text, *, eos):
    """Check the final result, the true prefix sums and each local addition separately."""
    if mode == "direct":
        result = skills.grade(case, "sum", text, eos=eos)
        return dict(**result, strict=result["reward"], step_correct=None, addition_correct=None)
    if mode != "running":
        raise ValueError("Unknown calculation mode")
    terms = skills.proper(case)
    count = len(terms) - 1
    invalid = dict(correct_length=False, reward=0, strict=0,
                   step_correct=[False] * count, addition_correct=[False] * count)
    if eos is not True or not isinstance(text, str) or len(text) > 8192 or "-" in text:
        return invalid
    try:
        values = json.loads(text)
    except (ValueError, RecursionError):
        return invalid
    if (not isinstance(values, list) or len(values) != count
            or any(type(x) is not int for x in values)):
        return invalid
    truth = list(accumulate(terms))[1:]
    steps = [x == y for x, y in zip(values, truth, strict=True)]
    previous = [terms[0], *values[:-1]]
    additions = [prev + term == value
                 for prev, term, value in zip(previous, terms[1:], values, strict=True)]
    return dict(correct_length=True, reward=int(steps[-1]), strict=int(all(steps)),
                step_correct=steps, addition_correct=additions)


def constraint(tok, width, kinds):
    """Allow exactly the requested entry count without providing any answer digits."""
    limit = sampler.finite.LIMIT
    if not kinds or any(type(n) is not int or n < 1 or 2 * n + 2 > limit for n in kinds):
        raise ValueError("Invalid number of output entries")
    ordinary = sampler.finite.array_constraint(tok, width, ["iterate"] * len(kinds))
    vocab = tok.get_vocab()
    empty, comma, close = (vocab[t] for t in ("[]", ",", "]"))

    def allowed(index, prefix):
        choices = ordinary(index, prefix)
        if close not in choices:
            return [v for v in choices if v != empty]
        # Each future entry requires at least a comma and one digit.
        generated = prefix[width:].tolist()
        remaining = kinds[index] - 1 - generated.count(comma)
        delimiter = comma if remaining else close
        if len(generated) + 2 * remaining + 2 >= limit:
            return [delimiter]
        blocked = close if remaining else comma
        return [v for v in choices if v != blocked]

    return allowed


def run_batch(model, tok, batch, arm, start, path):
    if arm not in ARMS:
        raise ValueError("Unknown condition")
    mode = arm.split("-")[1]
    chats = [messages(c, mode) for c in batch]
    prompts = [tok.apply_chat_template(chat, tokenize=True, add_generation_prompt=True,
                                       return_dict=False) for chat in chats]
    kinds = [1 if mode == "direct" else len(skills.proper(c)) - 1 for c in batch]
    saved = None
    if path.exists():
        saved = json.loads(path.read_bytes())
        ids = [a["tokens"] for row in saved for a in row["attempts"]]
    else:
        ids = sampler.sample_tokens(model, tok, prompts, kinds, start,
                                    constraint=constraint, compact=True)
    count = sampler.ATTEMPTS
    if len(ids) != len(batch) * count:
        raise ValueError("Incomplete batch")
    allowed = constraint(tok, 0, kinds)
    rows = []
    for i, case in enumerate(batch):
        attempts = []
        for tokens in ids[i * count:(i + 1) * count]:
            if (not 0 < len(tokens) <= sampler.finite.LIMIT
                    or tokens[-1] != tok.eos_token_id or tok.eos_token_id in tokens[:-1]):
                raise ValueError("Expected one terminal stop token")
            prefix = array("q")
            for token in tokens:
                if type(token) is not int or token not in allowed(i, prefix):
                    raise ValueError("Invalid answer token")
                prefix.append(token)
            text = tok.decode(tokens[:-1], skip_special_tokens=False)
            scores = grade(case, mode, text, eos=True)
            if not scores["correct_length"]:
                raise ValueError("The output grammar failed to enforce the requested length")
            attempts.append(dict(tokens=tokens, text=text, eos=True, **scores))
        rows.append(dict(case=case, arm=arm, messages=chats[i], input_ids=prompts[i], attempts=attempts))
    if saved is None:
        save_json(path, rows)
    elif json.dumps(saved, sort_keys=True) != json.dumps(rows, sort_keys=True):
        raise ValueError("Saved responses or grades differ from replay")
    return rows


def summarize(rows):
    totals = skills.summarize(rows)
    totals["strict"] = sum(a["strict"] for r in rows for a in r["attempts"])
    return totals


def main():
    args = sampler.parse_args(__doc__)
    validate_cases(json.loads(args.suite.read_bytes()))
    cases, receipt = sampler.prepare(
        args.suite, args.adapter, args.output, args.threads,
        extra_sources=("scripts/sample_divisor_skills.py", "scripts/sample_addition_format.py",
                       "scripts/sample_running_totals.py"),
        study={"arms": list(ARMS), "paired_seeds": True, "compact": True},
    )
    model, tok = sampler.load_base(receipt, args.threads)
    groups = {arm: [] for arm in ARMS}
    for name in ("base", "pilot"):
        if name == "pilot":
            model = sampler.attach_checkpoint(model, args.adapter)
        formats.record_state(model, name, receipt, args.output)
        for start in range(0, len(cases), sampler.BATCH):
            batch = cases[start:start + sampler.BATCH]
            for arm in (name + "-direct", name + "-running"):
                path = args.output / f"{arm}-{start:03d}.json"
                print("Starting", arm, start, flush=True)
                before = monotonic()
                result = run_batch(model, tok, batch, arm, start, path)
                groups[arm].extend(result)
                print(arm, start, summarize(result), f"{monotonic() - before:.1f}s", flush=True)
    totals = {arm: summarize(rows) for arm, rows in groups.items()}
    save_json(args.output / "summary.json", totals)
    print(totals)


if __name__ == "__main__":
    main()
