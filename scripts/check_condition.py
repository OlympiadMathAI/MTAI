"""Check two proposed steps independently, with and without a Qwen observation."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.condition_check import generate_observations, verdict_chats
from mtai.paired_step_checker import digit_scorer
from mtai.relation_first import generate_relations
from scripts.compare_steps import MODEL, REVISION, check_export
from scripts.sample_finite_rewards import attach_checkpoint, load_base


def check(adapter, problem, first, second, threads=4, *, relation_first=False):
    if threads < 1 or first.split() == second.split():
        raise ValueError("Use a positive thread count and two distinct proposals")
    steps = (first, second)
    plain = [verdict_chats(problem, step, "")[0] for step in steps]
    check_export(adapter)
    base, tokenizer = load_base({"model": MODEL, "revision": REVISION}, threads)
    generate = generate_relations if relation_first else generate_observations
    note, = generate(base, tokenizer, [problem])
    augmented = [verdict_chats(problem, step, note["text"])[1] for step in steps]
    model = attach_checkpoint(base, adapter)
    scorer = digit_scorer(model.get_base_model(), tokenizer)
    scores = scorer(plain + augmented)

    def verdict(x):
        return "accept" if x > 0 else "reject" if x < 0 else "abstain"

    return {
        "observation_prompt": "relation-first" if relation_first else "original",
        "unverified_observation": note["text"],
        "hit_limit": not note["stopped"],
        "used_observation": bool(note["text"].strip()),
        "plain": [verdict(x) for x in scores[:2]],
        "with_observation": [verdict(x) for x in scores[2:]],
        "logit_differences": {"plain": scores[:2], "with_observation": scores[2:]},
        "scope": "Both steps may be valid or invalid. Neither method certifies a proof.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter", type=Path, required=True, help="Trusted Mixed 025 digit export directory")
    parser.add_argument("--problem", required=True)
    parser.add_argument("--first", required=True)
    parser.add_argument("--second", required=True)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--relation-first", action="store_true",
                        help="Try the experimental formula prompt before judging each proposal")
    print(json.dumps(check(**vars(parser.parse_args())), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
