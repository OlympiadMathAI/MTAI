"""Proof 002. Fixed stratified exposures and two one-way decision gates."""
from collections import Counter
from fractions import Fraction
from math import comb
import secrets

from mtai.proof_data import TOPICS, encode, fingerprints, require, sha
from mtai.proof_trial import METRICS, summarize

LEVELS = (2, 3, 4, 5)
QUARTER = (35, 49, 35, 21)  # per topic
N = 4 * len(TOPICS) * sum(QUARTER)
STEPS = tuple(range(140, 1121, 140))
PANEL = {
    "dev": ((7, 8, 6, 4), (6, 9, 6, 4), (6, 9, 7, 3), (6, 9, 6, 4)),
    "locked": ((8, 11, 11, 8), (8, 11, 12, 7), (7, 12, 11, 7), (7, 11, 11, 8)),
}


def distinct(rows):
    """Compare both exact screens independently, including across splits."""
    seen = set()
    screens = (set(), set())
    for r in rows:
        require(r["id"] not in seen, "Repeated ID")
        seen.add(r["id"])
        for values, key in zip(screens, fingerprints(r["problem"])):
            require(key not in values, "Repeated statement")
            values.add(key)


def panel_check(rows, phase):
    require(phase in PANEL, "Unknown panel")
    expected = {(t, level): n for t, counts in zip(TOPICS, PANEL[phase])
                for level, n in zip(LEVELS, counts)}
    require(Counter((r["topic"], r["level"]) for r in rows.values()) == expected,
            "Incomplete panel or stratum")
    require(all(k == r["id"] for k, r in rows.items()), "Panel identity mismatch")
    distinct(rows.values())


def curriculum(rows):
    """Use a separate reproducible permutation per epoch and per joint stratum."""
    require(len(rows) == N, "Wrong training size")
    distinct(rows)
    orders = []
    for epoch in (1, 2):
        quarters = [[] for _ in range(4)]
        prefix = f"proof002/42/{epoch}/"
        for topic in TOPICS:
            for level, need in zip(LEVELS, QUARTER):
                pool = [i for i, r in enumerate(rows) if (r["topic"], r["level"]) == (topic, level)]
                require(len(pool) == 4 * need, "Wrong joint exposure")
                pool.sort(key=lambda i: sha(prefix + "stratum/" + rows[i]["id"]))
                for part, quarter in enumerate(quarters):
                    quarter.extend(pool[part * need:(part + 1) * need])
        orders.append([i for quarter in quarters
                       for i in sorted(quarter, key=lambda i: sha(prefix + "mix/" + rows[i]["id"]))])
    return orders


def audit_order(rows, orders):
    require(len(orders) == 2 and orders[0] != orders[1], "Need two different permutations")
    require(len(rows) == N and all(sorted(o) == list(range(N)) for o in orders), "Epoch coverage")
    seq = orders[0] + orders[1]
    table = []
    for k, step in enumerate(STEPS, 1):
        prefix = [rows[i] for i in seq[:4 * step]]
        counts = Counter((r["topic"], r["level"]) for r in prefix)
        require(all(counts[t, level] == n * k for t in TOPICS for level, n in zip(LEVELS, QUARTER)),
                "Unbalanced checkpoint")
        table.append(dict(step=step, seen=len(prefix), unique=len(set(seq[:4 * step])),
                          levels=[sum(counts[t, level] for t in TOPICS) for level in LEVELS],
                          topics=[sum(counts[t, level] for level in LEVELS) for t in TOPICS],
                          digest=sha(encode([r["id"] for r in prefix]))))
    return table


def blind(questions, predictions, arms, phase):
    """Send identical outputs to the same two reviewers once, hiding multiplicity and source."""
    panel_check(questions, phase)
    require(len(arms) == len(set(arms)) == (9 if phase == "dev" else 2)
            and arms[0] == "base" and set(arms) == predictions.keys(), "Bad arms")
    packet, key, repeats = {}, {}, {}
    for arm in arms:
        require(questions.keys() == predictions[arm].keys(), "Unpaired responses")
        for uid, row in questions.items():
            pred = predictions[arm][uid]
            text, capped = pred["text"], pred["limited"]
            require(isinstance(text, str) and type(capped) is bool, "Bad prediction")
            group = uid, text, capped
            if group not in repeats:
                tag = secrets.token_hex(16)
                require(tag not in packet, "Random ID collision")
                repeats[group] = tag
                item = dict(id=tag, problem=row["problem"], reference=row["steps"],
                            response=text, limited=capped)
                packet[tag] = item
                key[tag] = dict(uid=uid, arms=[], digest=sha(encode(item)))
            key[repeats[group]]["arms"].append(arm)
    return dict(sorted(packet.items())), key


def unblind(questions, arms, key, packet, approved):
    require(approved.keys() == packet.keys() == key.keys(), "Missing grades")
    scores = {a: {} for a in arms}
    seen = set()
    for tag, meta in key.items():
        item, uid = packet[tag], meta["uid"]
        require(sha(encode(item)) == meta["digest"] and tag == item["id"]
                and item["problem"] == questions[uid]["problem"]
                and item["reference"] == questions[uid]["steps"], "Mapping changed")
        group = uid, item["response"], item["limited"]
        require(group not in seen and meta["arms"], "Uncollapsed duplicate")
        seen.add(group)
        for arm in meta["arms"]:
            require(uid not in scores[arm], "Duplicate vote")
            scores[arm][uid] = approved[tag]
    require(all(row.keys() == questions.keys() for row in scores.values()), "Missing pairs")
    return scores


def select(questions, scores, schedule=STEPS):
    panel_check(questions, "dev")
    require(tuple(schedule) == STEPS and set(scores) == {"base", *map(str, STEPS)}, "Missing checkpoint")
    reports = {str(k): summarize(questions, scores["base"], scores[str(k)]) for k in STEPS}
    step = max(STEPS, key=lambda k: (reports[str(k)]["all"]["complete"]["candidate"], -k))
    delta = reports[str(step)]["all"]["complete"]["delta"]
    return dict(step=step, reports=reports, proceed=delta >= 4)


def gates(report):
    m = report["all"]["complete"]
    n = m["wins"] + m["losses"]
    p = Fraction(sum(comb(n, i) for i in range(m["wins"], n + 1)), 2 ** n)
    tests = dict(gain_at_least_eight=m["delta"] >= 8, paired_one_sided=p <= Fraction(1, 20))
    for k in [f"topic/{t}" for t in TOPICS] + [f"level/{i}" for i in LEVELS]:
        tests[k] = report[k]["complete"]["delta"] >= (0 if k in ("level/4", "level/5") else -2)
    return dict(gates=tests, eligible=all(tests.values()), paired_p=str(p), p_value=float(p))


def decide(questions, scores, selection):
    panel_check(questions, "locked")
    step = selection["step"]
    require(selection["proceed"] is True and step in STEPS and scores.keys() == {"base", str(step)}
            and selection["reports"][str(step)]["all"]["complete"]["delta"] >= 4, "Dev gate closed")
    report = summarize(questions, scores["base"], scores[str(step)])
    return dict(step=step, report=report, **gates(report))
