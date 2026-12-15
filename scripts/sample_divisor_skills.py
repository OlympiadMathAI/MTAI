"""Test finding proper divisors and adding a supplied list independently."""
from __future__ import annotations

from array import array
import json
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mtai.finite_checks import _divisors
from scripts import sample_finite_rewards as sampler
from scripts.evaluate_local import save_json

ARMS = ("list", "sum")
SYSTEM = ("Solve the math problem. Respond with exactly one JSON array of integers. "
          "Output the array alone, without an explanation.")


def proper(case):
    n, steps = case["params"]
    if (case["kind"] != "iterate" or type(steps) is not int or steps != 1
            or type(n) is not int or n < 4):
        raise ValueError("Expected a one-step task with a composite input")
    divisors = _divisors(n)[:-1]
    if len(divisors) < 2:
        raise ValueError("Use a composite input")
    return divisors


def messages(case, arm):
    if arm == "list":
        n = case["params"][0]
        question = (f"List all positive divisors of {n} that are strictly smaller than {n}. "
                    "Include each divisor exactly once, in any order.")
    elif arm == "sum":
        expression = " + ".join(map(str, proper(case)))
        question = (f"Calculate {expression}. "
                    "Return an array containing only the sum as a single integer.")
    else:
        raise ValueError("Unknown task")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]


def validate_cases(cases):
    seen = set()
    for case in cases:
        divisors = proper(case)
        n = case["params"][0]
        if n in seen:
            raise ValueError("Repeated input")
        seen.add(n)
        # The flat grammar uses one token per digit or delimiter, then EOS.
        for answer in (divisors, [sum(divisors)]):
            if len(json.dumps(answer, separators=(",", ":"))) + 1 > sampler.finite.LIMIT:
                raise ValueError("The answer cannot fit the token limit")
    if not seen:
        raise ValueError("Empty suite")


def grade(case, arm, text, *, eos):
    if arm not in ARMS:
        raise ValueError("Unknown task")
    divisors = proper(case)
    expected = divisors if arm == "list" else [sum(divisors)]
    invalid = {"reward": 0, "correct_length": False}
    if eos is not True or not isinstance(text, str) or len(text) > 8192 or "-" in text:
        return invalid
    try:
        answer = json.loads(text)
    except (ValueError, RecursionError):
        return invalid
    if not isinstance(answer, list) or any(type(x) is not int for x in answer):
        return invalid
    return {"reward": int(sorted(answer) == expected), "correct_length": len(answer) == len(expected)}


def run_batch(model, tok, batch, arm, start, path, *, label=None, kind="iterate",
              constraint=None, compact=False):
    chats = [messages(case, arm) for case in batch]
    prompts = [tok.apply_chat_template(chat, tokenize=True, add_generation_prompt=True,
                                       return_dict=False) for chat in chats]
    saved = None
    count = sampler.ATTEMPTS
    if path.exists():
        saved = json.loads(path.read_bytes())
        ids = [a["tokens"] for r in saved for a in r["attempts"]]
    else:
        ids = sampler.sample_tokens(model, tok, prompts, [kind] * len(batch), start,
                                    constraint=constraint, compact=compact)
    if len(ids) != len(batch) * count:
        raise ValueError("Incomplete batch")

    # Neither the number of terms nor the answer is passed to the grammar.
    allowed = (constraint or sampler.finite.array_constraint)(tok, 0, [kind])
    rows = []
    for i, case in enumerate(batch):
        attempts = []
        for tokens in ids[i * count:(i + 1) * count]:
            limit = sampler.finite.LIMIT
            if (not 0 < len(tokens) <= limit or tok.eos_token_id in tokens[:-1]
                    or (tokens[-1] != tok.eos_token_id and len(tokens) != limit)):
                raise ValueError("Invalid termination")
            prefix = array("q")
            for token in tokens:
                if type(token) is not int or token not in allowed(0, prefix):
                    raise ValueError("Invalid answer token")
                prefix.append(token)
            eos = tokens[-1] == tok.eos_token_id
            text = tok.decode(tokens[:-1] if eos else tokens, skip_special_tokens=False)
            attempts.append(dict(tokens=tokens, text=text, eos=eos, **grade(case, arm, text, eos=eos)))
        rows.append(dict(case=case, arm=label or arm, messages=chats[i],
                         input_ids=prompts[i], attempts=attempts))
    if saved is None:
        save_json(path, rows)
    elif json.dumps(saved, sort_keys=True) != json.dumps(rows, sort_keys=True):
        raise ValueError("Stored batch differs from reconstructed records")
    return rows


def summarize(rows):
    result = sampler.summarize(rows)
    attempts = [a for r in rows for a in r["attempts"]]
    result.update(attempts=len(attempts), correct_length=sum(a["correct_length"] for a in attempts))
    return result


def main():
    args = sampler.parse_args(__doc__)
    validate_cases(json.loads(args.suite.read_bytes()))
    cases, receipt = sampler.prepare(
        args.suite, args.adapter, args.output, args.threads,
        extra_sources=("scripts/sample_divisor_skills.py",),
        study={"arms": list(ARMS), "paired_seeds": True},
    )
    model, tok = sampler.load_checkpoint(args.adapter, receipt, args.threads)
    rows = {arm: [] for arm in ARMS}
    for start in range(0, len(cases), sampler.BATCH):
        batch = cases[start:start + sampler.BATCH]
        for arm in ARMS:
            before = monotonic()
            print("Starting", arm, start, flush=True)
            path = args.output / f"{arm}-{start:03d}.json"
            result = run_batch(model, tok, batch, arm, start, path)
            rows[arm].extend(result)
            print(arm, start, summarize(result), f"{monotonic() - before:.1f}s", flush=True)
    totals = {arm: summarize(group) for arm, group in rows.items()}
    save_json(args.output / "summary.json", totals)
    print(totals)


if __name__ == "__main__":
    main()
