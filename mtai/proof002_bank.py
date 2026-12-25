"""Source-neutral admission checks. No private questions or review ballots are distributed."""
from collections import Counter, defaultdict
import importlib

from mtai.proof_data import TOPICS, candidate, encode, fingerprints, require, sha
from mtai.proof002_trial import N, LEVELS, QUARTER, curriculum, audit_order


def core(row):
    return {k: row[k] for k in ("id", "topic", "level", "problem", "steps")}


def admission(row, digest, first, second):
    """Require full, independently recorded prompt and step decisions on the same content."""
    require(row["origin"]["question_type"] == "proof" and sha(encode(row)[:-1]) == digest,
            "Wrong label or source digest")
    for role, vote in zip(("a", "b"), (first, second)):
        require(vote["id"] == row["id"] and vote["reviewer"] == role and vote["digest"] == digest,
                "Unbound review")
        require(type(vote["level"]) is int and vote["level"] in LEVELS
                and len(vote["steps"]) == len(row["steps"]), "Missing judgment")
        notes = [vote["prompt"], *vote["steps"]]
        require(all(isinstance(s, str) and len(s.strip()) > 4 and s[0] in "+-" for s in notes),
                "Unsigned note")
        require(vote["accepted"] is all(s.startswith("+") for s in notes), "Inconsistent decision")
    if not first["accepted"] or not second["accepted"]:
        return None
    if first["steps"] == second["steps"] and first["prompt"] == second["prompt"]:
        return None
    if abs(first["level"] - second["level"]) > 1:
        return None
    data = dict(row, level=min(first["level"], second["level"]))
    candidate(core(data), data["topic"])
    return data


def mix(reviewed, exclusions):
    """Prefer admitted source proofs. Fill each cell evenly across available certificate families."""
    seen, lexical = set(exclusions), set(exclusions.values())
    keys = set()
    selected = []
    certificates = []
    filtered = Counter()

    def distinct(r):
        candidate(core(r), r["topic"])
        exact, lex = fingerprints(r["problem"])
        if exact in seen or lex in lexical:
            filtered[r["topic"]] += 1
            return False
        require(r["id"] not in keys, "Duplicate ID")
        seen.add(exact)
        lexical.add(lex)
        keys.add(r["id"])
        return True

    for r in reviewed:
        require(distinct(r), "Numina overlap")
        selected.append(r)
    for topic in TOPICS:
        name = "proof002_" + ("number" if topic == "number_theory" else topic)
        mod = importlib.import_module("mtai." + name)
        strata = defaultdict(lambda: defaultdict(list))
        for r in mod.rows():
            require(r["topic"] == topic and isinstance(r["params"], dict) and mod.validate(r) is True,
                    "Invalid certificate")
            if distinct(r):
                strata[r["level"]][r["family"]].append(r)
        for level, target in zip(LEVELS, QUARTER):
            need = 4 * target - sum(r["topic"] == topic and r["level"] == level for r in selected)
            order = []
            for family, items in sorted(strata[level].items()):
                for j, r in enumerate(sorted(items, key=lambda item: sha("proof002/sample/" + item["id"]))):
                    order.append((j, sha("proof002/balance/" + r["id"]), r))
            require(0 <= need <= len(order), f"{topic} L{level} needs {need}, got {len(order)}")
            for _, _, r in sorted(order)[:need]:
                require(mod.validate(r) is True, "Invalid selection")
                certificates.append(dict(id=r["id"], family=r["family"], params=r["params"],
                                         digest=sha(encode(r)), validator="mtai/" + name + ".py"))
                selected.append(r)

    rows = sorted(map(core, selected), key=lambda r: r["id"])
    require(len(certificates) >= N // 4 and reviewed, "Both sources and synthetic floor required")
    orders = curriculum(rows)
    exposure = audit_order(rows, orders)
    return rows, certificates, filtered, orders, exposure
