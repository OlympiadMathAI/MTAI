"""Compare repeated divisor sums with and without explicit divisor lists."""
from __future__ import annotations

from array import array
import json
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import sample_finite_rewards as sampler
from scripts.evaluate_local import save_json
from mtai.divisor_steps import grade, reference

ARMS = ("direct", "explicit")
SYSTEM = ("Solve the math problem. Respond with exactly one JSON array "
          "in the requested format. Output the array alone, without an explanation.")


def messages(case, arm):
    start, steps = case["params"]
    question = (
        f"Start with {start}. Replace the current number by the sum of its positive "
        f"divisors strictly smaller than itself. Do this exactly {steps} times. "
    )
    if arm == "direct":
        question += (
            f"List the {steps} successive results in order, excluding the starting term. "
            "For example, from 10 after two steps the output is [8,7]."
        )
    elif arm == "explicit":
        question += (
            f"Give {steps} rows in order. In each row list all the proper divisors "
            "of the current number once each, then append their sum as the last entry. "
            "Use that sum as the next current number. "
            "For example, from 10 after two steps the output is [[1,2,5,8],[1,2,4,7]]."
        )
    else:
        raise ValueError("Unknown answer format")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]


def validate_cases(cases):
    starts = set()
    for case in cases:
        if case["kind"] != "iterate":
            raise ValueError("Only repeated divisor sums are supported")
        start, steps = case["params"]
        rows = reference(start, steps)
        if start in starts or len({start, *(row[-1] for row in rows)}) != steps + 1:
            raise ValueError("Use unique starts and nonrepeating chains")
        starts.add(start)
        # The nested grammar combines both end brackets and each row boundary.
        size = len(json.dumps(rows, separators=(",", ":"))) - 2 * steps + 1
        if size > sampler.finite.LIMIT:
            raise ValueError("A complete worked answer cannot fit the token limit")
    if not starts:
        raise ValueError("Empty task set")


def grammar(arm):
    return "steps" if arm == "explicit" else "iterate"


def score_attempt(case, arm, ids, tokenizer, allowed):
    limit, eos = sampler.finite.LIMIT, tokenizer.eos_token_id
    if (not 0 < len(ids) <= limit or eos in ids[:-1]
            or (ids[-1] != eos and len(ids) != limit)):
        raise ValueError("Invalid termination")
    prefix = array("q")
    for token in ids:
        if type(token) is not int or token not in allowed(0, prefix):
            raise ValueError("Token violates the answer grammar")
        prefix.append(token)
    stopped = ids[-1] == eos
    text = tokenizer.decode(ids[:-1] if stopped else ids, skip_special_tokens=False)
    return dict(tokens=ids, text=text, eos=stopped, **grade(*case["params"], arm, text, eos=stopped))


def build_rows(cases, arm, prompts, tokens, tokenizer):
    count = sampler.ATTEMPTS
    if len(tokens) != len(cases) * count:
        raise ValueError("Incomplete attempts")
    allowed = sampler.finite.array_constraint(tokenizer, 0, [grammar(arm)])
    rows = []
    for i, (case, prompt) in enumerate(zip(cases, prompts, strict=True)):
        attempts = [score_attempt(case, arm, ids, tokenizer, allowed)
                    for ids in tokens[i * count:(i + 1) * count]]
        rows.append(dict(case=case, arm=arm, messages=messages(case, arm),
                         input_ids=prompt, attempts=attempts))
    return rows


def summarize(rows):
    result = sampler.summarize(rows)
    groups = [r["attempts"] for r in rows]
    draws = [a for g in groups for a in g]
    result.update(
        attempts=len(draws),
        correct_length=sum(a["correct_length"] for a in draws),
        first_sum=sum(a["sums"][0] for a in draws),
        exact_sums=sum(a["exact_sums"] for a in draws),
        any_exact_sums=sum(any(a["exact_sums"] for a in g) for g in groups),
        mixed_sums=sum(len({a["exact_sums"] for a in g}) > 1 for g in groups),
        positive_points=sum(a["points"] > 0 for a in draws),
        varying_points=sum(len({a["points"] for a in g}) > 1 for g in groups),
        varying_points_finished=sum(len({a["points"] for a in g if a["eos"]}) > 1 for g in groups),
    )
    if rows[0]["arm"] == "explicit":
        result.update(first_list=sum(a["lists"][0] for a in draws),
                      first_addition=sum(a["addition"][0] for a in draws),
                      first_verified=sum(a["lists"][0] and a["sums"][0] for a in draws))
    return result


def run_batch(model, tok, batch, arm, start, path):
    prompts = [tok.apply_chat_template(messages(case, arm), tokenize=True,
                                       add_generation_prompt=True, return_dict=False)
               for case in batch]
    if path.exists():
        rows = json.loads(path.read_bytes())
        ids = [a["tokens"] for r in rows for a in r["attempts"]]
        if rows != build_rows(batch, arm, prompts, ids, tok):
            raise ValueError("Stored batch differs from reconstructed records")
        return rows
    ids = sampler.sample_tokens(model, tok, prompts, [grammar(arm)] * len(batch), start)
    rows = build_rows(batch, arm, prompts, ids, tok)
    save_json(path, rows)
    return rows


def main():
    args = sampler.parse_args(__doc__)
    validate_cases(json.loads(args.suite.read_bytes()))
    cases, receipt = sampler.prepare(
        args.suite, args.adapter, args.output, args.threads,
        extra_sources=("scripts/sample_divisor_steps.py", "mtai/divisor_steps.py"),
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
