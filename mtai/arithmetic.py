"""Exact integer addition for checking a supplied calculation outside the model."""

from __future__ import annotations


def check_sum(terms: list[int], *, total: int | None = None, totals: list[int] | None = None) -> dict:
    """Calculate a sum, check a final value, or locate the first wrong running total.

    Running total 1 adds the first two terms. Each subsequent addition is also
    checked against the previous reported value, even if that value was wrong.
    """
    if not isinstance(terms, list) or len(terms) < 2 or any(type(t) is not int for t in terms):
        raise ValueError("Supply at least two integer terms")
    if total is not None and (totals is not None or type(total) is not int):
        raise ValueError("Supply one integer total or a list of running totals")
    if totals is not None and (not isinstance(totals, list) or len(totals) != len(terms) - 1
                               or any(type(t) is not int for t in totals)):
        raise ValueError("Supply one integer running total for each addition")

    current = terms[0]
    expected = []
    for term in terms[1:]:
        current += term
        expected.append(current)
    first_error = None
    additions = None
    if totals is not None:
        total = totals[-1]
        additions = []
        previous = terms[0]
        for step, (term, reported, truth) in enumerate(zip(terms[1:], totals, expected, strict=True), 1):
            additions.append(previous + term == reported)
            if first_error is None and reported != truth:
                first_error = step
            previous = reported
    final_correct = None if total is None else total == current
    status = "computed"
    if total is not None:
        status = "match" if final_correct and first_error is None else "mismatch"
    return {"status": status, "sum": current, "running_totals": expected,
            "first_error": first_error, "final_correct": final_correct,
            "addition_correct": additions}
