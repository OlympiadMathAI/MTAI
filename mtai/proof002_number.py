"""Deterministic number theory exercises with checked arithmetic certificates.

Each builder checks its certificate before writing the proof. The independent
checks use complete finite domains, coefficient identities or exact integers.
Matching the resulting text binds each step to the checked certificate. This
does not purport to parse or formally verify arbitrary English proofs.
"""

from functools import lru_cache
from itertools import product
from math import comb, gcd, isqrt


def _check(condition):
    if not condition:
        raise ValueError("Invalid number theory certificate")


def _divisors(n):
    small = [d for d in range(1, isqrt(n) + 1) if n % d == 0]
    return small + [n // d for d in reversed(small) if d * d < n]


def _prime(p):
    return p >= 2 and all(p % d for d in range(2, isqrt(p) + 1))


def _show(values):
    return ", ".join(map(str, values))


def _gap(n):
    pairs = [(d, n // d) for d in _divisors(n) if d * d <= n]
    valid = [(a, b) for a, b in pairs if a < b and (b - a) % 2 == 0]
    solutions = sorted(((a + b) // 2, (b - a) // 2) for a, b in valid)
    _check(pairs == [(a, n // a) for a in range(1, isqrt(n) + 1) if n % a == 0])
    # x+y divides n, so the direct search in x < n is exhaustive.
    direct = []
    for x in range(isqrt(n) + 1, n):
        y = isqrt(x * x - n)
        if x * x - y * y == n:
            direct.append((x, y))
    _check(solutions == direct)
    return (
        f"Determine all ordered pairs of positive integers (x,y) with x² − y² = {n}. "
        "Prove that your list is exhaustive.",
        [
            f"Since {n} is positive, x > y. Put a = x − y and b = x + y. Then "
            f"ab = {n}, 0 < a < b and b − a = 2y is even.",
            f"The smaller factor cannot exceed √{n}. Testing the integers from 1 "
            f"through {isqrt(n)} gives all factor pairs in increasing order of a, "
            f"allowing ties for the moment. They are {_show(pairs)}.",
            f"Discard equal factors since they give y = 0. Opposite parities also "
            f"fail, leaving precisely {_show(valid)}.",
            "Conversely, for each remaining pair the half-sum x = (a + b)/2 and "
            "half-difference y = (b − a)/2 are positive integers. Their difference "
            f"and sum are a and b, so their squares differ by ab = {n}.",
            f"The full list of (x,y), in order of increasing x, is {_show(solutions)}.",
        ],
    )


def _common(a, b):
    c = a * a + b
    values = _divisors(c)
    least = c - a
    period = [gcd(n + a, n * n + b) for n in range(1, c + 1)]
    _check(sorted(set(period)) == values and period.index(c) + 1 == least)
    for d in values:
        n = d * (c + 1) - a
        _check(n > 0 and gcd(n + a, n * n + b) == d)
    _check(all(n * n + b == (n - a) * (n + a) + c for n in (-1, 0, 1)))
    return (
        f"As n ranges over the positive integers, which values can "
        f"gcd(n + {a}, n² + {b}) take? Find the first n giving its maximum. "
        "Prove both claims.",
        [
            f"Subtract (n − {a})(n + {a}) from n² + {b}. The remainder is "
            f"{a}² + {b} = {c}. A divisor of n + {a} divides either of these "
            f"second entries exactly when it divides the other.",
            f"The gcd therefore equals gcd(n + {a}, {c}). Its possible values "
            f"are among the positive divisors {_show(values)}, obtained by pairing "
            f"each divisor up to √{c} with its quotient.",
            f"To realize any such d take n = {c + 1}d − {a}, which is positive "
            f"even at d = 1. Factoring d out of the gcd leaves gcd({c + 1}, {c}/d) "
            f"= 1 since {c} and {c + 1} are consecutive. Thus every listed value occurs.",
            f"The maximum {c} requires n + {a} to be a multiple of {c}. The first "
            f"such multiple above {a} is {c} itself, so the least n is {least}.",
        ],
    )


def _period(a, b, m):
    g = gcd(2 * a, m)
    stride = m // g
    offsets = list(range(stride, m + 1, stride))
    residues = [(a * h * h + b * h) % m for h in offsets]
    first = offsets[residues.index(0)]

    def f(n):
        return a * n * n + b * n

    # Integers modulo m form a complete domain for both n and h.
    periods = []
    for h in range(1, m + 1):
        _check(all(f(n + h) - f(n) == 2 * a * h * n + f(h) for n in (-1, 0, 1)))
        if all((f(n + h) - f(n)) % m == 0 for n in range(m)):
            periods.append(h)
    _check(periods == [h for h, r in zip(offsets, residues) if not r])
    return (
        f"For n ≥ 0 let u(n) be the remainder of {a}n² + {b}n on division "
        f"by {m}. Find the least positive period of this sequence and prove minimality.",
        [
            f"Write f(n) = {a}n² + {b}n. A shift h works precisely when "
            f"f(n + h) − f(n) = {2 * a}hn + f(h) is divisible by {m} for every n ≥ 0.",
            f"At n = 0 we need {m} to divide f(h). Subtracting this case from n = 1 "
            f"shows that {m} must also divide {2 * a}h. Together these conditions "
            "suffice because every difference is an integer combination of those terms.",
            f"Since gcd({2 * a}, {m}) = {g}, cancellation leaves the requirement "
            f"that {stride} divide h, as the reduced coefficient is coprime to {stride}. "
            f"The shift {m} certainly satisfies both conditions.",
            f"Thus we need only test h = {_show(offsets)}. The corresponding residues "
            f"of f(h) are {_show(residues)}. The first zero occurs at h = {first}, "
            "which proves both periodicity and minimality.",
        ],
    )


def _differences(a, b, c):
    def f(n):
        return a * n**3 + b * n**2 + c * n

    sample = [f(i) for i in (1, 2, 3)]
    d = gcd(*sample)
    # Both sides have degree at most three. Four equalities prove the identity.
    _check(all(f(i + 3) - 3 * f(i + 2) + 3 * f(i + 1) - f(i) == 6 * a
               for i in range(4)))
    _check(f(0) == 0 and 6 * a % d == 0)
    _check(all(f(i) % d == 0 for i in range(d)))
    return (
        f"Find the largest positive integer dividing {a}n³ + {b}n² + {c}n for "
        "every positive integer n. Prove by induction that it works.",
        [
            f"Denote the polynomial by F. Its first three positive inputs give "
            f"{_show(sample)}. Any universal divisor divides their gcd, which is {d}. "
            "It remains to prove that this bound works for every input.",
            f"Expanding the cubes gives F(t + 3) − 3F(t + 2) + 3F(t + 1) − F(t) "
            f"= 6·{a} = {6 * a}. Indeed the quadratic and linear terms have zero "
            "third difference and the third difference of t³ is 6.",
            f"The three initial values are multiples of {d}, as is {6 * a} = "
            f"{d}·{6 * a // d}. If F(t), F(t + 1), F(t + 2) are multiples of {d}, "
            f"then F(t + 3) = 3F(t + 2) − 3F(t + 1) + F(t) + {6 * a} is one too.",
            f"Induction on the starting index of the triple covers every n ≥ 1. "
            f"The initial gcd bound is attained, so the largest divisor is {d}.",
        ],
    )


def _fractions(p, q):
    square = q * q
    small = [d for d in _divisors(square) if d <= q]
    keep = [d for d in small if (d + q) % p == 0]
    answers = [((d + q) // p, (square // d + q) // p) for d in keep]
    _check(gcd(p, q) == 1 and small == [d for d in range(1, q + 1) if square % d == 0])
    _check(all((square // d + q) % p == 0 and gcd(d, p) == 1 for d in keep))
    # x <= y implies q/p < x <= 2q/p. Solve the original equation for y.
    direct = []
    for x in range(q // p + 1, 2 * q // p + 1):
        y, r = divmod(q * x, p * x - q)
        if not r and y >= x:
            direct.append((x, y))
    _check(answers == direct)
    return (
        f"Find all positive integers x ≤ y for which 1/x + 1/y = {p}/{q}. "
        "Prove that every solution is included.",
        [
            f"Clearing denominators gives {p}xy = {q}(x + y). Multiplying by "
            f"{p} and completing the product gives ({p}x − {q})({p}y − {q}) "
            f"= {square}. Both factors are positive since 1/x and 1/y are each "
            f"strictly below {p}/{q}.",
            f"Write the factors as d ≤ e. Then d ≤ √{square} = {q}, so the full "
            f"list of candidate divisors is {_show(small)}. The requirement that "
            f"{p} divide d + {q} leaves {_show(keep)}.",
            f"For any survivor set e = {square}/d. Reducing de = {square} modulo "
            f"{p} gives −{q}e ≡ {square}. Because gcd({q}, {p}) = 1, cancellation "
            f"gives e ≡ −{q} too.",
            f"Thus x = (d + {q})/{p} and y = (e + {q})/{p} are positive integers "
            f"in the required order. Reversing the product identity verifies the original "
            f"equation for each pair. The solutions are {_show(answers)}.",
        ],
    )


def _cycle(a, b, m, t):
    x, y = 1, t
    cycle = []
    for _ in range(m * m):
        cycle.append(x)
        x, y = y, (a * y + b * x) % m
        if (x, y) == (1, t):
            return cycle
    raise ValueError("Initial pair did not return")


def _recurrence(a, b, m, t, limit):
    cycle = _cycle(a, b, m, t)
    k = len(cycle)
    hits = [i for i, x in enumerate(cycle) if x == 0]
    blocks, end = divmod(limit + 1, k)
    extra = sum(i < end for i in hits)
    answer = blocks * len(hits) + extra
    # Generate the full unabridged prefix independently of any cycle detection.
    terms = [1, t]
    while len(terms) <= limit:
        terms.append((a * terms[-1] + b * terms[-2]) % m)
    _check(terms[k:k + 2] == [1, t] and all(v == cycle[i % k] for i, v in enumerate(terms)))
    _check(terms.count(0) == answer)
    return (
        f"Let u(0) = 1, u(1) = {t}, and u(n + 2) = {a}·u(n + 1) + {b}·u(n) "
        f"for n ≥ 0. How many indices 0 ≤ n ≤ {limit} have {m} dividing u(n)? "
        "Prove your count.",
        [
            f"Reduce each term modulo {m} as soon as it is formed. This preserves "
            "all subsequent residues since the recurrence uses only integer products "
            "and sums.",
            f"Starting at index 0, the residues through index {k - 1} are "
            f"{_show(cycle)}. The next two terms reduce to 1 and {t}, in that order, "
            "restoring the entire initial pair.",
            f"If two successive residues agree with those {k} places later, applying "
            "the recurrence gives agreement of the next residues too. Induction from "
            f"the repeated pair gives a period of {k}. Minimality is unnecessary.",
            f"Within a full block the zero offsets are {_show(hits)}, counting from 0. "
            f"There are {limit + 1} = {blocks}·{k} + {end} terms including index 0.",
            f"The last partial block uses offsets below {end}, contributing {extra} "
            f"more zeros. Altogether the count is {blocks}·{len(hits)} + {extra} = {answer}.",
        ],
    )


def _lattice(a, b):
    g = gcd(a, b)
    step = b // g
    total = (a - 1) * (b - 1)
    answer = (total + g - 1) // 2
    # Direct enumeration also checks the diagonal and reflection counts.
    signs = [a * x - b * y for x in range(1, b) for y in range(1, a)]
    _check(signs.count(0) == g - 1 and sum(s >= 0 for s in signs) == answer)
    _check(sum(s > 0 for s in signs) == sum(s < 0 for s in signs))
    _check(answer == sum((a * x) // b for x in range(1, b)))
    return (
        f"Evaluate the sum of floor({a}k/{b}) over k = 1, …, {b - 1} by "
        "counting lattice points. Show how terms with integral arguments contribute.",
        [
            f"Use the rectangle of integer points 1 ≤ x < {b}, 1 ≤ y < {a}. At "
            f"x = k the number with {b}y ≤ {a}k is exactly floor({a}k/{b}), since "
            f"the upper bound for y is below {a}.",
            f"The map (x,y) ↦ ({b} − x, {a} − y) preserves this rectangle and is "
            f"its own inverse. It negates {a}x − {b}y, pairing the points strictly "
            "below the diagonal with those strictly above it.",
            f"On the diagonal cancellation by gcd({a},{b}) = {g} gives "
            f"{a // g}x = {step}y. The reduced coefficients are coprime, so the "
            f"points are exactly ({step}t, {a // g}t) with 1 ≤ t < {g}.",
            f"All {g - 1} diagonal points count in the sum, along with half the "
            f"remaining points. Out of {a - 1}·{b - 1} = {total} points this gives "
            f"({total} − {g - 1})/2 + {g - 1} = {answer}.",
        ],
    )


def _geometric(p, e, s):
    m = p**e
    h = p**((e + 1) // 2) * s
    a = 1 + h
    _check(_prime(p) and p > 2 and h % p == 0 and h * h % m == 0)
    # Verify both the power and the doubled sum inductive invariants over a
    # full residue system for their polynomial right hand sides.
    term, total = 1, 0
    for n in range(1, m + 1):
        total = (total + term) % m
        term = (a * term) % m
        factor = 2 + (n - 1) * h
        _check(term == (1 + n * h) % m and (2 * total - n * factor) % m == 0)
        _check(gcd(m, factor) == 1 and (total == 0) == (n == m))
    return (
        f"Find the least positive n such that {m} divides the sum of {a}^j "
        "over j = 0, …, n − 1. Prove exactly which n work.",
        [
            f"Set h = {a} − 1 = {h}. Since {m} = {p}^{e} and h is a multiple of "
            f"{p}^{(e + 1) // 2}, h² vanishes modulo {m}.",
            f"I claim {a}^j ≡ 1 + jh modulo {m} for every j ≥ 0. This holds at "
            "j = 0. Multiplying by 1 + h gives 1 + (j + 1)h + jh², which proves "
            "the next case after reduction.",
            f"Write S for the sum. Adding the congruences and doubling gives "
            f"2S ≡ 2n + n(n − 1)h = n(2 + (n − 1)h) modulo {m}, using "
            "twice the sum of the first n nonnegative integers.",
            f"The parenthesis is 2 modulo the odd prime {p}, so both it and 2 "
            f"are coprime to {p}^{e}. Cancelling these units shows that S is divisible "
            f"by {m} exactly when n is. Hence the minimum positive n is {m}.",
        ],
    )


def _signed_gcd(a, m, n):
    d = gcd(m, n)
    r, s = m // d, n // d
    u, v = a**m - 1, a**n + 1
    g = gcd(u, v)
    _check(gcd(r, s) == 1 and (a**d)**r == u + 1 and (a**d)**s == v - 1)
    steps = [
        f"Put G equal to the desired gcd. Since gcd({m}, {n}) = {d}, set "
        f"X = {a}^{d}. Then G divides both X^{r} − 1 and X^{s} + 1, with "
        f"gcd({r},{s}) = 1.",
        f"Working modulo G we therefore have X^{r} ≡ 1 and X^{s} ≡ −1. "
        "We need an upper bound on G as well as a common divisor attaining it.",
    ]
    if r % 2:
        parity = "odd" if a % 2 else "even"
        _check(r * n == s * m and pow(a, r * n, g) == 1 % g == (-1) % g)
        _check(g == gcd(2, a - 1))
        steps.extend([
            f"Raise the first congruence to power {s} and the second to power "
            f"{r}. Because {r} is odd, the same power X^{r * s} is congruent "
            "to both 1 and −1. Thus G divides their difference 2.",
            f"The two integers are both even if the base is odd and both odd "
            f"if the base is even, since taking a positive power preserves parity. "
            f"Our base {a} is {parity}, so among 1 and 2 the largest possible "
            f"common divisor is {g}. This determines G.",
        ])
    else:
        beta = next(i for i in range(1, r) if (s * i - 1) % r == 0)
        alpha = (s * beta - 1) // r
        _check(s % 2 == beta % 2 == 1 and s * beta == r * alpha + 1)
        _check(g == a**d + 1 and pow(a, s * beta * d, g) == (-1) % g)
        steps.extend([
            f"The identity {s}·{beta} = {r}·{alpha} + 1 links these congruences. "
            f"On one hand (X^{s})^{beta} ≡ −1 because {beta} is odd. On the "
            f"other it equals X(X^{r})^{alpha} ≡ X. Hence G divides X + 1.",
            f"Conversely, modulo X + 1 we have X ≡ −1. Since {r} is even "
            f"and {s} is odd, X^{r} − 1 and X^{s} + 1 both vanish. This makes "
            f"X + 1 a common divisor and proves G = {a}^{d} + 1 = {g}.",
        ])
    return (
        f"Determine gcd({a}^{m} − 1, {a}^{n} + 1) without expanding either large power. "
        "Prove that your value is exact.",
        steps,
    )


def _binomial(p, a, b, c):
    n = a * p * p + b * p + c
    counts = [sum(0 <= i + j - k <= b for j in range(c + 1) for k in (0, p + 1))
              for i in range(a + 1)]
    answer = sum(counts)
    _check(_prime(p) and 0 < a < p and 0 <= b < p and 0 <= c < p)
    _check(all(comb(p, i) % p == 0 for i in range(1, p)))
    # Compare every coefficient with the digit product, including the zeros.
    direct = [0] * (a + 1)
    for k in range(n + 1):
        i, rem = divmod(k, p * p)
        h, j = divmod(rem, p)
        coefficient = comb(n, k)
        _check((comb(a, i) * comb(b, h) * comb(c, j) - coefficient) % p == 0)
        if coefficient % p and k % (p + 1) == 0:
            direct[i] += 1
    _check(direct == counts)
    return (
        f"How many multiples k of {p + 1} with 0 ≤ k ≤ {n} have the binomial "
        f"coefficient C({n},k) indivisible by {p}? Prove your count.",
        [
            f"Since {p} is prime it divides C({p},r) for 0 < r < {p}, appearing "
            f"in the numerator but neither factorial in the denominator. Thus "
            f"(1 + z)^{p} ≡ 1 + z^{p} modulo {p}. Applying this twice gives the "
            f"same rule for exponent {p * p}.",
            f"Write {n} = {a}·{p * p} + {b}·{p} + {c}. The generating polynomial "
            f"(1 + z)^{n} reduces to (1 + z^{p * p})^{a}(1 + z^{p})^{b}(1 + z)^{c}.",
            f"In that product each exponent k = {p * p}i + {p}h + j occurs at "
            f"most once by uniqueness of base-{p} digits. It has nonzero coefficient "
            f"exactly for 0 ≤ i ≤ {a}, 0 ≤ h ≤ {b}, 0 ≤ j ≤ {c}. Indeed all three "
            f"small binomial coefficients then have factorials prime to {p}.",
            f"Modulo {p + 1}, k reduces to i − h + j, which lies between −{b} "
            f"and {a + c}. The only multiples to consider are 0 and possibly {p + 1}.",
            f"For i = 0 through {a}, test j = 0 through {c} and count h = i + j "
            f"or i + j − {p + 1} within [0,{b}]. This gives {_show(counts)} choices "
            f"respectively, hence {answer} indices in all.",
        ],
    )


def _quadratic_solutions(c, n):
    answers = []
    for y in range(1, isqrt((n - 1) // c) + 1):
        x = isqrt(n - c * y * y)
        if x * x + c * y * y == n:
            answers.append((x, y))
    return answers


def _descent(p, c, t, e):
    scale = p**e
    n = scale * scale * t
    squares = sorted({x * x % p for x in range((p + 1) // 2)})
    seeds = _quadratic_solutions(c, t)
    answers = [(scale * x, scale * y) for x, y in seeds]
    _check(_prime(p) and t % p != 0 and sorted({x * x % p for x in range(p)}) == squares)
    _check((-c) % p not in squares)
    _check([(x, y) for x, y in product(range(p), repeat=2)
            if (x * x + c * y * y) % p == 0] == [(0, 0)])
    # Independently eliminate y from the unscaled equation, testing each x.
    direct = []
    for x in range(1, isqrt(n - 1) + 1):
        y = isqrt((n - x * x) // c)
        if x * x + c * y * y == n:
            direct.append((x, y))
    _check(sorted(answers) == direct)
    return (
        f"Find all positive integer solutions of x² + {c}y² = {n}. "
        "Prove that there are no other pairs.",
        [
            f"Factor the right side as {p}^{2 * e}·{t}. The square residues modulo "
            f"the prime {p} are {_show(squares)}, by squaring 0 through {(p - 1) // 2} "
            f"and using that opposite residues have equal squares. They exclude "
            f"−{c} ≡ {(-c) % p}.",
            f"If {p} divides x² + {c}y² but does not divide y, then y has an "
            f"inverse modulo {p}. This would give (x/y)² ≡ −{c}, a contradiction. "
            f"So {p} divides y and hence also x, since it divides x².",
            f"Divide both variables by {p}. This removes a factor {p * p} from "
            f"the right side. At each of the first {e} stages the right side is "
            f"still divisible by {p * p} before division, so repeating gives "
            f"x = {scale}u, y = {scale}v and u² + {c}v² = {t}.",
            f"Positivity forces 1 ≤ v ≤ {isqrt((t - 1) // c)}. Checking which "
            f"values make {t} − {c}v² a positive square gives exactly {_show(seeds)} "
            f"for (u,v). Scaling back gives {_show(answers)}, and each satisfies "
            f"the original equation since scaling multiplies the form by {scale}².",
        ],
    )


def _linear(a, b, p, q):
    n = p * q
    counts, details = [], []
    _check(gcd(a, b) == 1 and _prime(p) and _prime(q) and p != q)
    for t in (n, p, q, 1):
        upper = (t - b) // a
        first, = (x for x in range(1, b + 1) if (a * x - t) % b == 0)
        count = max(0, 1 + (upper - first) // b)
        _check(count == sum((t - b * y) % a == 0 for y in range(1, (t - 1) // b + 1)))
        counts.append(count)
        if t > 1:
            details.append((t, first, upper, count))
    answer = counts[0] - counts[1] - counts[2] + counts[3]
    _check(counts[-1] == 0 and answer == sum(
        (n - a * x) % b == 0 and gcd(x, (n - a * x) // b) == 1
        for x in range(1, (n - 1) // a + 1)
    ))
    return (
        f"Count ordered pairs of coprime positive integers (x,y) satisfying "
        f"{a}x + {b}y = {n}. Prove your count.",
        [
            f"Let C(t) count all positive solutions with right side t, before "
            f"requiring coprimality. Any prime dividing both x and y divides "
            f"{n} = {p}·{q}, so only {p} and {q} can obstruct coprimality.",
            f"Pairs divisible in both entries by {q} correspond bijectively to "
            f"solutions counted by C({p}) after division by {q}. Likewise the "
            f"pairs divisible by {p} contribute C({q}). Their intersection has "
            f"size C(1) = 0 since {a} + {b} > 1.",
            f"For C(t) we need {a}x ≡ t modulo {b} and 1 ≤ x ≤ floor((t − {b})/{a}). "
            f"These conditions make y = (t − {a}x)/{b} integral and positive. "
            f"Since gcd({a},{b}) = 1, x occupies exactly one residue class.",
            f"Testing 1 through {b} for the first positive representative r, then "
            f"counting r, r + {b}, … up to the bound gives (t, r, bound, count) "
            f"equal to {_show(details)}.",
            f"Inclusion and exclusion now gives {counts[0]} − {counts[1]} − "
            f"{counts[2]} + 0 = {answer} coprime pairs.",
        ],
    )


def _seeds(a, t):
    cutoff = isqrt(t // (a - 2))
    deltas = [(a * a - 4) * x * x - 4 * t for x in range(1, cutoff + 1)]
    seeds = []
    for x, delta in enumerate(deltas, 1):
        if delta < 0 or isqrt(delta)**2 != delta:
            continue
        for twice_y in sorted({a * x - isqrt(delta), a * x + isqrt(delta)}):
            if twice_y % 2 == 0 and twice_y >= 2 * x:
                seeds.append((x, twice_y // 2))
    return cutoff, deltas, seeds


def _vieta(a, t):
    cutoff, deltas, seeds = _seeds(a, t)

    def f(x, y):
        return x * x + y * y + t - a * x * y

    # Each polynomial has degree at most two in each variable. A 3-by-3
    # interpolation grid verifies the jump, the discriminant and the sign test.
    _check(a >= 3 and (a - 2) * cutoff**2 <= t < (a - 2) * (cutoff + 1)**2)
    _check(deltas == [(a * x)**2 - 4 * (x * x + t) for x in range(1, cutoff + 1)])
    for x, y in product(range(3), repeat=2):
        _check(f(x, y) == f(y, a * y - x) == f(a * x - y, x))
        _check((2 * y - a * x)**2 - ((a * a - 4) * x * x - 4 * t) == 4 * f(x, y))
        _check(f(x, x) == t - (a - 2) * x * x)
        _check(y * (a * x - y) == x * x + t - f(x, y))
    # Positive solutions always have y < ax. Check every seed directly.
    _check(seeds == [(x, y) for x in range(1, cutoff + 1)
                     for y in range(x, a * x) if f(x, y) == 0])
    return (
        f"Describe all positive integer solutions x ≤ y of x² + y² + {t} = "
        f"{a}xy by starting pairs and a recurrence. Prove completeness.",
        [
            f"Fix x and put F(Y) = Y² − {a}xY + x² + {t}. Besides y the other "
            f"root is z = {a}x − y by the sum of the roots. It is integral and "
            f"positive because yz = x² + {t} > 0.",
            f"For x > {cutoff} we have F(x) = {t} − ({a} − 2)x² < 0. Since F "
            f"opens upwards, x lies strictly between the roots. As y ≥ x, this "
            f"forces z < x < y. Symmetry now gives the smaller solution (z,x).",
            f"Repeating strictly decreases the first positive coordinate, so we "
            f"reach x ≤ {cutoff}. In order from x = 1 the discriminants "
            f"{a * a - 4}x² − {4 * t} are {_show(deltas)}.",
            f"For each nonnegative square discriminant D, test both values "
            f"({a}x ± √D)/2 and retain integers at least x. This gives exactly "
            f"the starting pairs {_show(seeds)}.",
            f"From each start iterate (u,v) ↦ (v,{a}v − u). This replaces u by "
            f"the other root with v fixed, and {a}v − u ≥ {a - 1}v > v. Thus each "
            f"iterate is valid. It takes (z,x) back to (x,y), reversing every "
            "descent, so even zero iterations are allowed and the list is complete.",
        ],
    )


def _local_sum(p, e):
    size = p**e
    layers = [p**(2 * e - (j + 1) // 2 - j) for j in range(1, e + 1)]
    total = size * size + sum((p**j - p**(j - 1)) * count
                              for j, count in enumerate(layers, 1))
    _check(_prime(p))
    values = [gcd(x * x, y, size) for x, y in product(range(size), repeat=2)]
    _check(total == sum(values))
    _check(layers == [sum(v % (p**j) == 0 for v in values) for j in range(1, e + 1)])
    return layers, total


def _weighted_gcd(p, q, a, b):
    u, v = p**a, q**b
    n = u * v
    left, s = _local_sum(p, a)
    right, t = _local_sum(q, b)
    _check(gcd(u, v) == 1 and len({(i % u, i % v) for i in range(1, n + 1)}) == n)
    _check(s * t == sum(gcd(x * x, y, n) for x, y in product(range(1, n + 1), repeat=2)))
    return (
        f"Evaluate the sum of gcd(x²,y,{n}) over all ordered pairs 1 ≤ x,y ≤ {n}. "
        "Prove your formula without listing the pairs.",
        [
            f"Factor {n} = {p}^{a}·{q}^{b} = {u}·{v}. Since the factors are "
            f"coprime, the gcd in each summand is the product of the two gcds "
            f"with {u} and {v} separately, by comparing prime exponents.",
            f"Each x determines residues modulo {u} and {v}. Equal residue pairs "
            f"imply a difference divisible by {n}, hence equality in our interval. "
            f"With {n} possibilities on both sides this is bijective. The same "
            "holds independently for y, so summing the products gives the product "
            "of the two local sums over complete residue systems.",
            "For a prime power p^e start every pair with weight 1. For each j "
            "from 1 to e add p^j − p^(j−1) if p^j divides both x² and y. "
            "These increments telescope to the gcd because the successful levels "
            "are consecutive starting at 1, or empty.",
            "At level j we need x divisible by p^ceil(j/2) and y by p^j, by "
            "prime factorization. Thus the count is p^(e−ceil(j/2)) times p^(e−j).",
            f"Modulo {u} the counts are {_show(left)}, giving {s} after weighting "
            f"and adding {u}². Modulo {v} they are {_show(right)}, giving {t} "
            f"including {v}². The sum is {s}·{t} = {s * t}.",
        ],
    )


def _strong(a, b, m, n):
    d = gcd(m, n)
    terms = [0, 1]
    for _ in range(m + 1):
        terms.append(a * terms[-1] + b * terms[-2])
    _check(gcd(a, b) == 1 and m > n >= 2)
    _check(all(terms[j] % b == pow(a, j - 1, b) for j in range(1, m + 1)))
    _check(all(gcd(terms[i], b * terms[i - 1]) == 1 for i in range(1, m + 1)))
    _check(all(terms[j + k] == terms[j] * terms[k + 1] + b * terms[j - 1] * terms[k]
               for j in range(1, m + 1) for k in range(m - j + 1)))
    _check(gcd(terms[m], terms[n]) == terms[d])
    x, y = m, n
    remainders = []
    while y:
        _check(gcd(terms[x], terms[y]) == gcd(terms[y], terms[x % y]))
        x, y = y, x % y
        remainders.append(y)
    return (
        f"Define U(0) = 0, U(1) = 1, U(k + 2) = {a}U(k + 1) + {b}U(k) "
        f"for k ≥ 0. Find gcd(U({m}),U({n})) and prove the index reduction you use.",
        [
            f"Write U_j for U(j). Modulo {b} the recurrence yields U_j ≡ "
            f"{a}^(j−1) by induction for j ≥ 1. As gcd({a},{b}) = 1, every "
            f"positive-index term is coprime to {b}.",
            f"Consecutive terms are also coprime. Indeed gcd(U_(j+1),U_j) = "
            f"gcd({b}U_(j−1),U_j) = gcd(U_(j−1),U_j), using that coprimality "
            "to cancel. The process reaches gcd(0,1) = 1.",
            f"For j ≥ 1 and k ≥ 0 we have U_(j+k) = U_j U_(k+1) + "
            f"{b}U_(j−1) U_k. This is immediate at k = 0 and is the defining "
            "recurrence at k = 1. Both sides obey that same recurrence in k, "
            "proving the identity by induction.",
            f"Modulo U_j the first product disappears. The factor {b}U_(j−1) "
            "in the second is coprime to U_j by both preceding claims. Thus "
            "gcd(U_(j+k),U_j) = gcd(U_k,U_j).",
            f"Repeated subtraction therefore permits Euclidean division on the "
            f"indices. Starting with {m},{n}, the remainders are {_show(remainders)}. "
            f"Ending at gcd(U_{d},0) gives U_{d} = {terms[d]} by the recurrence.",
        ],
    )


def _triangles(perimeter):
    half = perimeter // 2
    candidates = [(m, half // m) for m in _divisors(half) if m * m < half < 2 * m * m]
    valid = [(m, v) for m, v in candidates if v % 2 and gcd(m, v) == 1]
    answers = []
    for m, v in valid:
        k = v - m
        x, y = sorted([m * m - k * k, 2 * m * k])
        answers.append((x, y, m * m + k * k))
    answers.sort()
    # Eliminate z = perimeter - x - y directly from x² + y² = z².
    direct = []
    for x in range(1, perimeter // 3 + 1):
        y, rem = divmod(perimeter * (perimeter - 2 * x), 2 * (perimeter - x))
        z = perimeter - x - y
        if rem == 0 and x <= y < z and gcd(x, y, z) == 1 and x * x + y * y == z * z:
            direct.append((x, y, z))
    _check(answers == direct and perimeter == 2 * half)
    # Degree at most four in m and k, so interpolation verifies the identity.
    _check(all((m * m - k * k)**2 + (2 * m * k)**2 == (m * m + k * k)**2
               for m, k in product(range(5), repeat=2)))
    _check(candidates == [(m, half // m) for m in range(1, isqrt(half) + 1)
                          if half % m == 0 and m < half // m < 2 * m])
    return (
        f"Find all right triangles with positive integral sides of gcd 1 and "
        f"perimeter {perimeter}, up to congruence. Prove your parametrization.",
        [
            "Write x² + y² = z². Any prime dividing two sides divides the third "
            "by the equation, so the sides are pairwise coprime. Both legs cannot "
            "be odd since 2 is no square modulo 4. Take y even, making x and z odd.",
            "The positive integers (z + x)/2 and (z − x)/2 multiply to (y/2)². "
            "A common divisor divides their sum z and difference x, so they are "
            "coprime. Each prime exponent must therefore be even in its own factor. "
            "Write them as m² and k² with coprime m > k > 0.",
            "Thus x = m² − k², y = 2mk, z = m² + k². Since x is odd the parameters "
            "have opposite parity. Conversely these formulas give a right triangle "
            "by expansion. No odd prime divides both legs since dividing mk and "
            "m² − k² would force it to divide m and k, and x excludes 2.",
            f"Set v = m + k. Half the perimeter is mv = {half}, with m < v < 2m. "
            f"Testing divisors m between √({half}/2) and √{half} gives {_show(candidates)}. "
            f"Requiring odd v and gcd(m,v) = 1 leaves {_show(valid)}.",
            f"These conditions give exactly opposite parity and coprimality for "
            f"m and k = v − m. Substitution gives the side triples {_show(answers)}.",
        ],
    )


def _cycle_params():
    for a, b in ((1, 1), (1, 2), (2, 1), (3, 1)):
        for m in range(3, 16):
            if gcd(b, m) > 1:
                continue
            for t in range(m):
                cycle = _cycle(a, b, m, t)
                if 5 <= len(cycle) <= 22 and 0 in cycle:
                    yield (a, b, m, t, 2000 + 17 * m + 11 * t + a * b)


def _families():
    """Keep the ranges small enough to display complete finite case lists."""
    yield 2, _gap, "n", (
        (n,) for n in range(18, 202)
        if 2 <= sum((n // d - d) % 2 == 0 and d * d < n for d in _divisors(n)) <= 5
    )
    yield 2, _common, "a b", (
        (a, b) for a, b in product(range(2, 14), range(2, 23))
        if 4 <= len(_divisors(a * a + b)) <= 10
    )
    yield 2, _period, "a b m", (
        (a, b, m) for m, a, b in product(range(6, 26), range(2, 7), range(2, 6))
        if 1 < gcd(2 * a, m) <= 6 and gcd(a, b, m) == 1 and 2 * a < m
    )
    yield 2, _differences, "a b c", (
        (a, b, c) for a, b, c in product(range(2, 10), repeat=3)
        if gcd(a, b, c) == 1 and gcd(a + b + c, 8 * a + 4 * b + 2 * c, 6 * a) > 1
    )
    yield 3, _fractions, "p q", (
        (p, q) for p, q in product(range(2, 11), range(5, 61))
        if p < q and gcd(p, q) == 1 and len(_divisors(q * q)) <= 19
        and 1 <= sum(d <= q and (d + q) % p == 0 for d in _divisors(q * q)) <= 4
    )
    yield 3, _recurrence, "a b m t limit", _cycle_params()
    yield 3, _lattice, "a b", (
        (a, b) for a, b in product(range(12, 43), range(19, 54))
        if a < b and 1 < gcd(a, b) < a
    )
    yield 3, _geometric, "p e s", (
        (p, e, s) for p, e, s in product((3, 5, 7, 11), range(2, 7), range(1, 25))
        if p**e <= 1500 and s % p and s < p**(e // 2)
    )
    yield 4, _signed_gcd, "a m n", (
        (a, d * r, d * s)
        for a, d, r, s in product(range(2, 10), range(3, 9), range(4, 10), range(3, 9))
        if gcd(r, s) == 1 and (r % 2 == 0 or s % 2 == 0)
    )
    yield 4, _binomial, "p a b c", (
        (p, a, b, c) for p in (3, 5, 7) for a, b, c in product(range(1, p), repeat=3)
        if a * p * p + b * p + c < 300
    )
    yield 4, _descent, "p c t e", (
        (p, c, t, e) for p, c, t, e in product((3, 5, 7, 11, 13), range(2, 10),
                                               range(5, 66), (2, 3))
        if t % p and all((x * x + c) % p for x in range(p)) and _quadratic_solutions(c, t)
    )
    yield 4, _linear, "a b p q", (
        (a, b, p, q) for p, q in ((5, 11), (7, 13), (11, 17), (13, 19), (17, 29))
        for a in range(2, 8) for b in range(a + 1, 10) if gcd(a, b) == 1
    )
    yield 5, _vieta, "a t", (
        (a, t) for a, t in product(range(3, 10), range(2, 180))
        if isqrt(t // (a - 2)) <= 7 and _seeds(a, t)[-1]
    )
    yield 5, _weighted_gcd, "p q a b", (
        (p, q, a, b) for p, q in product((2, 3, 5), (3, 5, 7, 11)) if p < q
        for a, b in product(range(1, 6), repeat=2) if a + b >= 3 and p**a * q**b <= 275
    )
    yield 5, _strong, "a b m n", (
        (a, b, r * d, s * d)
        for a, b, d, r, s in product(range(2, 6), range(2, 6), range(4, 9),
                                     range(5, 11), range(3, 9))
        if gcd(a, b) == 1 and r > s and gcd(r, s) == 1
    )
    perimeters = sorted({2 * m * v for m in range(2, 46) for v in range(m + 1, 2 * m)
                         if v % 2 and gcd(m, v) == 1})
    yield 5, _triangles, "perimeter", ((n,) for n in perimeters)


@lru_cache(maxsize=1)
def _catalog():
    result = {}
    for level, builder, keys, candidates in _families():
        pool = list(candidates)
        size = {2: 45, 3: 60, 4: 45, 5: 30}[level]
        _check(len(pool) >= size)
        # Spread examples across the whole parameter range, without RNG state.
        for i in range(size):
            params = pool[i * (len(pool) - 1) // (size - 1)]
            _check(len(params) == len(keys.split()))
            uid = f"N2{len(result) + 1:04d}"
            result[uid] = (level, builder, keys, params)
    return result


def _make(uid):
    level, builder, keys, params = _catalog()[uid]
    question, steps = builder(*params)
    return {
        "id": uid,
        "topic": "number_theory",
        "level": level,
        "family": builder.__name__.lstrip("_"),
        "params": dict(zip(keys.split(), params)),
        "problem": question,
        "steps": steps,
    }


def rows():
    """Yield fresh JSON-compatible rows in stable family and parameter order."""
    for uid in _catalog():
        yield _make(uid)


def validate(row):
    """Check schema, assigned parameters, arithmetic certificate and exact proof."""
    _check(type(row) is dict and type(row.get("id")) is str and row["id"] in _catalog())
    _check(type(row.get("level")) is int and type(row.get("params")) is dict)
    _check(all(type(v) is int for v in row["params"].values()))
    _check(type(row.get("steps")) is list and all(type(s) is str for s in row["steps"]))
    _check(all(type(row.get(k)) is str for k in ("topic", "family", "problem")))
    _check(row == _make(row["id"]))
    return True
