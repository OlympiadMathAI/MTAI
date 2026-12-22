"""Generate an experimental first relation with cached base Qwen. No adapter required."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mtai.condition_check import generate_observations
from mtai.relation_first import generate_relations, relation_chat
from scripts.compare_steps import MODEL, REVISION
from scripts.sample_finite_rewards import load_base


def derive(problem, *, threads=4, compare=False):
    if threads < 1:
        raise ValueError("Expected a positive CPU thread count")
    relation_chat(problem)  # Reject blank text and control tokens before loading Qwen.
    base, tokenizer = load_base({"model": MODEL, "revision": REVISION}, threads)

    def observation(generate):
        note, = generate(base, tokenizer, [problem])
        return {"text": note["text"], "hit_limit": not note["stopped"],
                "tokens_including_stop": len(note["ids"])}

    result = {"scope": "Check each claim independently. Generated observations are unverified."}
    if compare:
        result["original"] = observation(generate_observations)
    result["relation_first"] = observation(generate_relations)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem", required=True, help="Problem only, without proposed answers")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--compare", action="store_true", help="Also show the original observation")
    print(json.dumps(derive(**vars(parser.parse_args())), indent=2, allow_nan=False, ensure_ascii=False))


if __name__ == "__main__":
    main()
