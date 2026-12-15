"""Grade repeated proper-divisor sums with or without the intermediate lists."""

from __future__ import annotations

import json

from mtai.finite_checks import _divisors


def reference(start: int, steps: int) -> list[list[int]]:
    """Return one row of proper divisors followed by their sum per step."""
    if type(start) is not int or start < 2 or type(steps) is not int or steps not in (2, 3):
        raise ValueError("Expected a start of at least two and two or three steps")
    rows = []
    current = start
    for _ in range(steps):
        divisors = _divisors(current)[:-1]
        current = sum(divisors)
        if current < 2:
            raise ValueError("Every term in this experiment must be at least two")
        rows.append([*divisors, current])
    return rows


def _parse(text: str, explicit: bool) -> list[list[int]]:
    """Represent direct sums as singleton rows. Reject the whole malformed response."""
    if not isinstance(text, str) or len(text) > 8192 or "-" in text:
        return []
    try:
        data = json.loads(text)
    except (ValueError, RecursionError):
        return []
    if not isinstance(data, list):
        return []
    rows = data if explicit else [[value] for value in data]
    if any(not isinstance(row, list) or not row or any(type(x) is not int for x in row)
           for row in rows):
        return []
    return rows


def grade(start: int, steps: int, arm: str, text: str, *, eos: bool) -> dict:
    """Check every row against the true chain and score only a correct prefix.

    Addition measures consistency with the proposed list, even for an incorrect
    list. Prefix points require the requested length and a stop token. They
    never turn a partial answer into a successful complete answer.
    """
    if arm not in ("direct", "explicit"):
        raise ValueError("Expected direct or explicit")
    if type(eos) is not bool:
        raise TypeError("Expected the generation stop flag")
    truth = reference(start, steps)
    explicit = arm == "explicit"
    rows = _parse(text, explicit) if eos else []
    correct_length = len(rows) == steps
    sums = [False] * steps
    lists = [False] * steps if explicit else None
    addition = [False] * steps if explicit else None
    milestones = []
    for i, (row, expected) in enumerate(zip(rows, truth)):
        if explicit:
            proposed = row[:-1]
            lists[i] = sorted(proposed) == expected[:-1]
            addition[i] = bool(proposed) and min(proposed) > 0 and sum(proposed) == row[-1]
            milestones.append(lists[i])
        sums[i] = row[-1] == expected[-1]
        milestones.append(sums[i])

    points = 0
    if correct_length:
        for verified in milestones:
            if not verified:
                break
            points += 1
    return {
        "lists": lists,
        "addition": addition,
        "sums": sums,
        "correct_length": correct_length,
        "exact_sums": int(correct_length and all(sums)),
        "reward": int(correct_length and all(milestones)),
        "points": points,
    }
