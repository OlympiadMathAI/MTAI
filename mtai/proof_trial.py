"""Proof 001. Blind review, deterministic selection and one paired decision."""
from collections import Counter
from fractions import Fraction
import math
import secrets

from mtai.proof_data import TOPICS, encode, require, sha


METRICS = ("answer", "complete", "style")
DEV_SIZE = 50
TEST_SIZE = 100


def thirds(steps):
    require(type(steps) is int and steps >= 3, "Need three distinct optimizer steps")
    return [(steps + 2) // 3, (2 * steps + 2) // 3, steps]


def once(path, payload):
    """Create a durable one-use receipt. Never recycle a failed or interrupted attempt."""
    import os
    data = encode(payload)
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    return sha(data)


def panel_check(questions, phase):
    require(phase in ("dev", "locked"), "Bad phase")
    require(len(questions) == (DEV_SIZE if phase == "dev" else TEST_SIZE), "Incomplete panel")
    for row in questions.values():
        require(row["topic"] in TOPICS and row["level"] in (2, 3, 4, 5), "Unknown stratum")
    for topic in TOPICS:
        levels = Counter(q["level"] for q in questions.values() if q["topic"] == topic)
        if phase == "locked":
            require(levels == {2: 3, 3: 6, 4: 8, 5: 8}, "Locked strata changed")
        else:
            expected = 4 if topic in ("algebra", "number_theory") else 3
            require(levels == {2: 2, 3: 3, 4: 4, 5: expected}, "Dev strata changed")


def blind(questions, predictions, arms, phase):
    """Keep the key private. Reviewers see neither checkpoint nor source labels."""
    panel_check(questions, phase)
    require(len(arms) == len(set(arms)) == (4 if phase == "dev" else 2)
            and arms[0] == "base", "Unexpected arms")
    require(predictions.keys() == set(arms), "Missing arm")
    packet, key = {}, {}
    for arm in arms:
        require(predictions[arm].keys() == questions.keys(), "Unpaired outputs")
        for uid, row in questions.items():
            result = predictions[arm][uid]
            require(isinstance(result["text"], str) and type(result["limited"]) is bool, "Bad output")
            tag = secrets.token_hex(16)
            require(tag not in key, "Repeated blind ID")
            item = {"id": tag, "problem": row["problem"], "response": result["text"],
                    "limited": result["limited"], "reference": row["steps"]}
            packet[tag] = item
            key[tag] = {"arm": arm, "uid": uid, "digest": sha(encode(item))}
    return dict(sorted(packet.items())), key


def check_vote(item, vote):
    require(vote["id"] == item["id"] and vote["digest"] == sha(encode(item)), "Stale grade")
    require(all(type(vote[k]) is bool for k in METRICS), "Non-binary grade")
    require(isinstance(vote["reason"], str) and vote["reason"].strip(), "No grade rationale")
    require(not vote["complete"] or (vote["answer"] and not item["limited"]
                                     and item["response"].strip()), "Impossible complete grade")
    require(item["response"].strip() or not any(vote[k] for k in METRICS), "Blank response")
    return tuple(vote[k] for k in METRICS)


def resolve(packet, a, b, adjudications):
    """Resolve all disagreements on anonymous records before joining to any model."""
    require(packet.keys() == a.keys() == b.keys(), "Missing or extra grade")
    approved, conflicts = {}, set()
    for tag, item in packet.items():
        left, right = check_vote(item, a[tag]), check_vote(item, b[tag])
        if left != right:
            conflicts.add(tag)
        else:
            approved[tag] = left
    require(adjudications.keys() == conflicts, "Require exactly the disputed grades")
    for tag, ruling in adjudications.items():
        approved[tag] = check_vote(packet[tag], ruling)
    return {tag: dict(zip(METRICS, vote)) for tag, vote in approved.items()}


def unblind(questions, arms, key, packet, approved):
    require(approved.keys() == key.keys() == packet.keys(), "Incomplete blind key")
    scores = {arm: {} for arm in arms}
    for tag, meta in key.items():
        arm, uid = meta["arm"], meta["uid"]
        item = packet[tag]
        require(tag == item["id"] and sha(encode(item)) == meta["digest"]
                and item["problem"] == questions[uid]["problem"], "Key mismatch")
        require(uid not in scores[arm], "Repeated response")
        scores[arm][uid] = approved[tag]
    require(all(s.keys() == questions.keys() for s in scores.values()), "Missing pairs")
    return scores


def summarize(questions, base, other):
    require(base.keys() == questions.keys() == other.keys(), "Missing or extra grade")
    groups = {"all": list(questions)}
    for field in ("topic", "level"):
        for value in sorted({q[field] for q in questions.values()}):
            groups[f"{field}/{value}"] = [k for k, q in questions.items() if q[field] == value]
    for topic in TOPICS:
        for level in range(2, 6):
            groups[f"{topic}/{level}"] = [k for k, q in questions.items()
                                          if q["topic"] == topic and q["level"] == level]
    report = {}
    for group, ids in groups.items():
        counts = {"n": len(ids)}
        for metric in METRICS:
            before = sum(base[i][metric] for i in ids)
            after = sum(other[i][metric] for i in ids)
            wins = sum(other[i][metric] and not base[i][metric] for i in ids)
            losses = sum(base[i][metric] and not other[i][metric] for i in ids)
            counts[metric] = dict(base=before, candidate=after, delta=after - before,
                                  wins=wins, losses=losses)
        report[group] = counts
    return report


def select(questions, scores, steps):
    panel_check(questions, "dev")
    require(steps == thirds(steps[-1]), "Wrong checkpoint schedule")
    require(scores.keys() == {"base", *map(str, steps)}, "All thirds required")
    reports = {str(step): summarize(questions, scores["base"], scores[str(step)]) for step in steps}

    def order(step):
        report = reports[str(step)]
        return report["all"]["complete"]["candidate"], report["level/5"]["complete"]["candidate"], -step

    return {"step": max(steps, key=order), "reports": reports}


def decide(questions, scores, selected_step):
    panel_check(questions, "locked")
    require(scores.keys() == {"base", str(selected_step)}, "Only frozen pair allowed")
    report = summarize(questions, scores["base"], scores[str(selected_step)])
    totals = report["all"]["complete"]
    n = totals["wins"] + totals["losses"]
    p = Fraction(sum(math.comb(n, i) for i in range(totals["wins"], n + 1)), 2 ** n)
    gates = {"gain_at_least_five": totals["delta"] >= 5, "paired_one_sided": p <= Fraction(1, 20),
             "level_5": report["level/5"]["complete"]["delta"] >= 0}
    for topic in TOPICS:
        gates[topic + "_level_5"] = report[topic + "/5"]["complete"]["delta"] >= 0
    return dict(step=selected_step, paired_p=str(p), p_value=float(p), gates=gates,
                eligible=all(gates.values()), report=report)
