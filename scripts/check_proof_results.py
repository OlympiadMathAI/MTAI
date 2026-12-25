"""Recompute complete-proof totals and decisions from the public counts, without regrading."""

from fractions import Fraction
import json
from math import comb
from pathlib import Path


DATA = Path(__file__).resolve().parents[1] / "docs" / "evaluations"
TOPICS = ("algebra", "combinatorics", "geometry", "number_theory")
LEVELS = (2, 3, 4, 5)
FIELDS = ("base", "candidate", "wins", "losses", "delta")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(name):
    return json.loads((DATA / f"proof-{name}-aggregate.json").read_text(encoding="utf-8"))


def recount(report, panel_size):
    """Check the four possible paired outcomes in each cell and sum the margins."""
    groups = {"all": []}
    baseline = []
    for topic in TOPICS:
        for level in LEVELS:
            key = f"{topic}/{level}"
            row = report[key]
            n, m = row["n"], row["complete"]
            require(type(n) is int and n > 0 and all(type(m[k]) is int for k in FIELDS),
                    f"{key} needs integer counts")
            wins, losses = m["wins"], m["losses"]
            both = m["base"] - losses
            neither = n - both - wins - losses
            require(min(both, neither, wins, losses) >= 0 and m["candidate"] == both + wins
                    and m["delta"] == wins - losses, f"Impossible paired counts in {key}")
            baseline.append((n, m["base"]))
            for group in ("all", f"topic/{topic}", f"level/{level}"):
                groups.setdefault(group, []).append(row)

    for group, rows in groups.items():
        counts = {k: sum(row["complete"][k] for row in rows) for k in FIELDS}
        require(report[group]["n"] == sum(row["n"] for row in rows)
                and report[group]["complete"] == counts, f"Totals disagree in {group}")
    require(report["all"]["n"] == panel_size, "Unexpected panel size")
    return baseline


def select(dev, steps, panel_size, level_five_tiebreak):
    reports = dev["reports"]
    require(dev["phase"] == "dev" and set(reports) == set(map(str, steps)), "Wrong checkpoint schedule")
    baseline = None
    ranks = {}
    for step in steps:
        report = reports[str(step)]
        current = recount(report, panel_size)
        require(baseline is None or baseline == current, "Base counts changed between checkpoints")
        baseline = current
        tie = report["level/5"]["complete"]["candidate"] if level_five_tiebreak else 0
        ranks[step] = (report["all"]["complete"]["candidate"], tie, -step)
    selected = max(ranks, key=ranks.get)
    require(dev["step"] == selected, "Selected checkpoint disagrees with development scores")
    return selected


def summary(name, step, row):
    m = row["complete"]
    return (f"{name} step {step} on {row['n']} problems | base {m['base']}, adapter {m['candidate']} "
            f"| paired wins {m['wins']}, losses {m['losses']}")


def proof001(dev, locked):
    step = select(dev, (10, 20, 29), 50, level_five_tiebreak=True)
    require(locked["phase"] == "locked" and locked["step"] == step
            and dev["registration"] == locked["registration"], "Locked record disagrees with selection")
    report = locked["report"]
    recount(report, 100)
    m = report["all"]["complete"]
    n = m["wins"] + m["losses"]
    p = Fraction(sum(comb(n, k) for k in range(m["wins"], n + 1)), 2 ** n)
    require(locked["paired_p"] == str(p) and locked["p_value"] == float(p), "Incorrect paired p-value")
    gates = {
        "gain_at_least_five": m["delta"] >= 5,
        "paired_one_sided": p <= Fraction(1, 20),
        "level_5": report["level/5"]["complete"]["delta"] >= 0,
    }
    for topic in TOPICS:
        gates[f"{topic}_level_5"] = report[f"{topic}/5"]["complete"]["delta"] >= 0
    promote = all(gates.values())
    require(gates == locked["gates"] and locked["eligible"] is promote, "Incorrect promotion decision")
    decision = "eligible" if promote else "no promotion"
    return summary("Proof 001 locked", step, report["all"]) + f" | one-sided p={p} | {decision}"


def proof002(dev):
    step = select(dev, range(140, 1121, 140), 100, level_five_tiebreak=False)
    row = dev["reports"][str(step)]["all"]
    proceed = row["complete"]["delta"] >= 4
    require(dev["proceed"] is proceed, "Incorrect development decision")
    decision = "proceed to locked" if proceed else "stop before locked"
    return summary("Proof 002 development", step, row) + f" | {decision}"


if __name__ == "__main__":
    print(proof001(load("001-dev"), load("001-locked")))
    print(proof002(load("002-dev")))
    print("Public aggregate arithmetic only. No responses were regenerated or graded.")
