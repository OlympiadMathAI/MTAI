"""Complete a checked one-line identity by exact positive divisor enumeration."""

from .factor_identity import grade


def _proof(row, factors, min_x, min_y, pairs):
    a, b, c, d, n = factors
    p, q, r, s = (row[key] for key in "pqrs")
    divisors = ", ".join(str(pair["u"]) for pair in pairs)
    lines = [
        rf"For integers $x\ge {min_x}$ and $y\ge {min_y}$, add ${b*d}$ to both sides "
        rf"of ${p}xy-{q}x-{r}y={s}$ to obtain",
        "",
        rf"$$({a}x-{b})({c}y-{d})={n}.$$",
        "",
        rf"Since $x,y\ge 1$, we have $u={a}x-{b}\ge {a-b}$ and $v={c}y-{d}\ge {c-d}$. "
        rf"Thus $u$ is a positive divisor of ${n}$ and $v={n}/u$. "
        rf"We recover $x=(u+{b})/{a}$ and $y=(v+{d})/{c}$.",
        "",
        rf"The positive divisors of ${n}$ are ${divisors}$.",
        "",
    ]
    # One decisive obstruction per rejected pair keeps the proof short.
    tests = {
        "nonintegral_x": rf"${a}\nmid (u+{b})$",
        "nonintegral_y": rf"${c}\nmid (v+{d})$",
        "below_min_x": rf"$x<{min_x}$",
        "below_min_y": rf"$y<{min_y}$",
    }
    for code, reason in tests.items():
        rejected = [str(pair["u"]) for pair in pairs if pair["reasons"][:1] == [code]]
        if len(rejected) == 1:
            lines.append(rf"- For $u={rejected[0]}$, {reason}.")
        elif rejected:
            lines.append(rf"- For $u\in\{{{', '.join(rejected)}\}}$, {reason}.")
    answers = []
    for pair in pairs:
        if pair["accepted"]:
            x, y = pair["x"], pair["y"]
            answers.append(f"({x},{y})")
            lines.append(
                rf"- For $u={pair['u']}$, $(x,y)=({x},{y})$ meets both bounds and "
                rf"${p}\cdot {x}\cdot {y}-{q}\cdot {x}-{r}\cdot {y}={s}$."
            )
    lines += ["", rf"The solution set is $\{{{', '.join(answers)}\}}$."
              if answers else "There are no solutions under these bounds."]
    return "\n".join(lines)


def positive_solutions(row: dict, certificate: str, min_x=1, min_y=1) -> dict:
    """Enumerate solutions only for a valid canonical F line in the supplied orientation.

    The caller checks completion of the model response. Here the input is a
    finished certificate. A nonintegral coordinate is recorded as None and
    its remainder is retained. All arithmetic uses integers.
    """
    if any(type(bound) is not int or not 1 <= bound <= 999 for bound in (min_x, min_y)):
        raise ValueError("Expected integer lower bounds from 1 to 999")
    if (not grade(row, certificate, eos=True)["valid"]
            or certificate != " ".join(certificate.split())):
        raise ValueError("Expected a correct canonical factor identity")
    factors = tuple(map(int, certificate.split()[1:]))
    a, b, c, d, n = factors
    pairs, solutions = [], []
    for u in range(1, n + 1):
        v, remainder = divmod(n, u)
        if remainder:
            continue
        x, rx = divmod(u + b, a)
        y, ry = divmod(v + d, c)
        reasons = []
        if rx:
            reasons.append("nonintegral_x")
        if ry:
            reasons.append("nonintegral_y")
        if not rx and x < min_x:
            reasons.append("below_min_x")
        if not ry and y < min_y:
            reasons.append("below_min_y")
        lhs = None
        if not reasons:
            lhs = row["p"]*x*y - row["q"]*x - row["r"]*y
            if lhs != row["s"]:
                raise ValueError("Substitution into the original equation failed")
            solutions.append([x, y])
        pairs.append(dict(u=u, v=v, x=None if rx else x, y=None if ry else y,
                          x_remainder=rx, y_remainder=ry, accepted=not reasons,
                          reasons=reasons, lhs=lhs))
    return dict(method="exact_divisors", certificate=certificate, min_x=min_x, min_y=min_y,
                pairs=pairs, solutions=solutions, proof=_proof(row, factors, min_x, min_y, pairs))
