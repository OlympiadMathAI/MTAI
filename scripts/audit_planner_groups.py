"""Replay planner rewards and count the negative examples in mixed GRPO groups.

Checks token lengths and stop markers. Reward replay uses the recorded text
without loading a tokenizer or checking its correspondence to the token IDs.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mtai.calculator_tool import handle_request
from mtai.planner_policy import POLICIES, extract, reward
from scripts.planner_soup import GROUP_SIZE, GROUPS_PER_STEP, MAX_TOKENS, STEPS
from scripts.run_planner_rl import training_rows


EOS = 151645  # Qwen2.5-Math-Instruct <|im_end|>


def _replay(row, case, policy):
    tokens, eos, raw = row.get("tokens"), row.get("eos"), row.get("raw")
    if (not isinstance(tokens, list) or not 1 <= len(tokens) <= MAX_TOKENS
            or any(type(t) is not int or t < 0 for t in tokens)
            or EOS in tokens[:-1] or eos is not (tokens[-1] == EOS)
            or (not eos and len(tokens) != MAX_TOKENS)):
        raise ValueError("Invalid completion length or EOS flag")
    if not isinstance(raw, str):
        raise ValueError("Missing completion text")
    score = reward(case, raw, eos=eos, policy=policy)
    if type(row.get("reward")) not in (int, float) or row["reward"] != score["reward"]:
        raise ValueError("Reward mismatch")
    if not eos:
        return "capped", score
    request = handle_request(extract(raw, policy))
    if request["status"] == "rejected":
        malformed = request["reason"] == "invalid_format"
        return ("malformed" if malformed else "rejected_calculation"), score
    return request["status"], score


def audit(train, rollouts):
    """Count disjoint completion outcomes and the composition of mixed groups."""
    groups = STEPS * GROUPS_PER_STEP
    if len(rollouts) != groups * GROUP_SIZE or not all(isinstance(r, dict) for r in rollouts):
        raise ValueError("Expected one complete rollout per sample")
    policy = rollouts[0].get("policy")
    if policy not in POLICIES:
        raise ValueError("Unknown policy")
    selected = training_rows(train, policy)
    if len(selected) != groups or len({s["id"] for s in selected}) != groups:
        raise ValueError("Expected unique training IDs")

    totals = Counter(capped=0, malformed=0, rejected_calculation=0, skipped=0,
                     computed=0, successful=0, computed_wrong=0, distractor_negatives=0,
                     all_zero_groups=0, all_successful_groups=0, mixed_groups=0,
                     mixed_noncomputable_only=0, mixed_with_computable_negative=0,
                     mixed_with_distractor_negative=0)
    seen = set()
    for index in range(groups):
        start = index * GROUP_SIZE
        slot = rollouts[start].get("slot")
        if type(slot) is not int or not 0 <= slot < groups or slot in seen:
            raise ValueError("Invalid or repeated slot")
        seen.add(slot)
        step = 1 + index // GROUPS_PER_STEP
        successes = wrong = distractors = 0
        for row in rollouts[start:start + GROUP_SIZE]:
            if (type(row.get("slot")) is not int or row["slot"] != slot
                    or type(row.get("step")) is not int or row["step"] != step
                    or row.get("policy") != policy or row.get("id") != selected[slot]["id"]):
                raise ValueError(f"Inconsistent group at step {step}, slot {slot}")
            outcome, score = _replay(row, selected[slot]["case"], policy)
            totals[outcome] += 1
            if score["reward"]:
                successes += 1
            elif score["computed"]:
                wrong += 1
                distractors += int(score["used_distractor"])
        totals["successful"] += successes
        totals["computed_wrong"] += wrong
        totals["distractor_negatives"] += distractors
        if 0 < successes < GROUP_SIZE:
            totals["mixed_groups"] += 1
            totals["mixed_noncomputable_only"] += int(not wrong)
            totals["mixed_with_computable_negative"] += int(wrong > 0)
            totals["mixed_with_distractor_negative"] += int(distractors > 0)
        else:
            totals["all_successful_groups" if successes else "all_zero_groups"] += 1
    return dict(policy=policy, steps=STEPS, groups=groups, samples=len(rollouts), **totals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, required=True)
    parser.add_argument("--rollouts", type=Path, required=True)
    args = parser.parse_args()
    train = json.loads(args.train.read_text(encoding="utf-8"))
    with args.rollouts.open(encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream]
    print(json.dumps(audit(train, rows), indent=2))


if __name__ == "__main__":
    main()
