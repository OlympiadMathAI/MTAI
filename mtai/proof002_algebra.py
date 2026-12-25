"""Deterministic algebra training problems and their exact arithmetic certificates.

Each constructor checks the identities and side conditions used in its proof.
Validation replays those checks from an enumerated case, then binds the English
statement, ordered proof and metadata to that case. This is a closed collection,
not a parser or a general verifier for arbitrary English deductions.
"""

from fractions import Fraction
from itertools import combinations, product
from math import comb, gcd, isqrt, prod


def _require(condition):
    if not condition:
        raise ValueError("invalid algebra proof certificate")


class _Poly(tuple):
    """Univariate polynomial, constant coefficient first, over the rationals."""

    def __new__(cls, *coefficients):
        end = len(coefficients)
        while end and not coefficients[end - 1]:
            end -= 1
        return super().__new__(cls, coefficients[:end])

    def __add__(self, other):
        if not isinstance(other, _Poly):
            other = _Poly(other)
        values = [0] * max(len(self), len(other))
        for poly in (self, other):
            for i, c in enumerate(poly):
                values[i] += c
        return _Poly(*values)

    __radd__ = __add__

    def __neg__(self):
        return _Poly(*(-c for c in self))

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        if not isinstance(other, _Poly):
            return _Poly(*(c * other for c in self))
        values = [0] * (len(self) + len(other))
        for i, a in enumerate(self):
            for j, b in enumerate(other):
                values[i + j] += a * b
        return _Poly(*values)

    __rmul__ = __mul__

    def __pow__(self, exponent):
        _require(type(exponent) is int and exponent >= 0)
        result = _Poly(1)
        for _ in range(exponent):
            result *= self
        return result

    def __call__(self, point):
        result = 0
        for c in reversed(self):
            result = result * point + c
        return result

    def derivative(self):
        return _Poly(*(i * c for i, c in enumerate(self) if i))

    def integral(self):
        return _Poly(0, *(Fraction(c, i + 1) for i, c in enumerate(self)))

    def text(self, var="x"):
        terms = []
        for i in reversed(range(len(self))):
            c = self[i]
            if c:
                sign = (" - " if terms else "-") if c < 0 else (" + " if terms else "")
                factor = "" if i and abs(c) == 1 else str(abs(c))
                power = "" if not i else var if i == 1 else f"{var}^{i}"
                terms.append(sign + factor + power)
        return "".join(terms) or "0"


_X = _Poly(0, 1)
_CASES = {}


def _family(level, name, labels, pairs):
    def register(constructor):
        for a, b in pairs:
            key = f"A2{len(_CASES) + 1:04d}"
            _CASES[key] = level, name, labels, a, b, constructor
        return constructor

    return register


def _coprime_pairs(limit):
    return ((a, b) for a, b in combinations(range(1, limit + 1), 2) if gcd(a, b) == 1)


def _coefficient(n):
    return "" if n == 1 else str(n)


def _make(key):
    level, family, labels, a, b, constructor = _CASES[key]
    problem, steps = constructor(a, b)
    return {
        "id": key,
        "topic": "algebra",
        "level": level,
        "family": family,
        "params": {labels[0]: a, labels[1]: b},
        "problem": problem,
        "steps": steps,
    }


def rows():
    """Yield fresh, JSON-compatible training records in deterministic order."""
    for key in _CASES:
        yield _make(key)


def validate(row):
    """Replay the exact certificate and reject edits, including JSON type changes."""
    if type(row) is not dict or type(row.get("id")) is not str or row["id"] not in _CASES:
        raise ValueError("unknown algebra case")
    if (type(row.get("level")) is not int or type(row.get("params")) is not dict
            or any(type(v) is not int for v in row["params"].values())
            or row != _make(row["id"])):
        raise ValueError("algebra training record does not match its certificate")
    return True


@_family(2, "radical_roots", ("larger", "other"),
         ((p, s * q) for q, p in _coprime_pairs(11) for s in (-1, 1)))
def _radical(p, q):
    rad = _Poly(-p * q, p + q)
    square = _X**2 - rad
    _require(p > abs(q) > 0 and square == (_X - p) * (_X - q))
    _require(all(rad(t) == t * t and isqrt(rad(t)) == abs(t) for t in (p, q)))
    if q < 0:
        end = (f"At x = {q} the radical is {abs(q)}, so this negative root fails the sign "
               f"condition. At x = {p} the radical is {p}. Thus {p} is the only solution.")
    else:
        end = (f"Both candidates are positive. Their radicands are {p*p} and {q*q}, "
               f"respectively, giving the required square roots {p} and {q}. "
               f"The full solution set is {{{q}, {p}}}.")
    return f"Solve sqrt({rad.text()}) = x over the reals and prove your list is complete.", [
        "The principal square root is nonnegative. Thus every solution has x >= 0. "
        "We retain this condition because squaring can introduce negative candidates.",
        f"Moving all terms to the left after squaring gives {square.text()} = 0. "
        f"The numbers {p} and {q} have sum {p+q} and product {p*q}, so this factors "
        f"as (x - {p})({(_X-q).text()}) = 0. Hence x must be {p} or {q}.",
        "Conversely, at either root the radicand equals x^2 and is therefore in the "
        "domain of the square root. The left side becomes |x|, which is x exactly when x >= 0.",
        end,
    ]


@_family(2, "weighted_square", ("a", "b"), _coprime_pairs(13))
def _weighted_square(a, b):
    s, c = a + b, a * b
    x, y = Fraction(b, s), Fraction(a, s)
    # Substitute y = 1 - x throughout the proposed identity.
    _require(0 < a < b and s * (a * _X**2 + b * (1 - _X)**2) - c == (s * _X - b)**2)
    _require(x + y == 1 and a * x == b * y and a * x**2 + b * y**2 == Fraction(c, s))
    return (f"Real x and y satisfy x + y = 1. Find the minimum of {_coefficient(a)}x^2 + {b}y^2, "
            "prove the bound and determine every equality case."), [
        f"Eliminate y by setting y = 1 - x. This gives every feasible pair exactly once, "
        f"with x unrestricted. The objective becomes F(x) = {_Poly(b, -2*b, s).text()}.",
        f"To complete the square without fractions, multiply by {s}. The square "
        f"({s}x - {b})^2 has the same quadratic and linear terms as {s}F(x). "
        f"The constant left over is {s*b} - {b*b} = {c}.",
        f"Thus F(x) = {c}/{s} + ({s}x - {b})^2/{s}. The denominator is positive "
        f"and the numerator of the second term is a real square. This proves F(x) >= {c}/{s}.",
        f"Equality forces {s}x = {b}, hence y = 1 - {b}/{s} = {a}/{s}. "
        f"Conversely, ({x}, {y}) has sum 1 and makes the square zero. "
        f"Therefore the bound is attained there and nowhere else.",
    ]


@_family(2, "linear_remainder", ("degree", "node"), product(range(3, 10), range(1, 8)))
def _remainder(d, b):
    p = _X**d + _X + 1
    l, r = (-1)**d, b**d + b + 1
    m = Fraction(r - l, b + 1)
    rem = _Poly(m + l, m)
    divisor = (_X + 1) * (_X - b)
    _require(b > 0 and len(rem) <= 2 and p(-1) == rem(-1) == l and p(b) == rem(b) == r)
    residual = p - rem
    while len(residual) >= 3:
        residual -= residual[-1] * _X**(len(residual) - 3) * divisor
    _require(not residual)
    return (f"Find the remainder when P(x) = {p.text()} is divided by {divisor.text()}. "
            "Prove your answer without doing long division."), [
        f"The divisor is (x + 1)(x - {b}). A remainder must have degree less than 2 "
        f"or be zero, so write it as R(x) = mx + c. At either root of the divisor "
        f"we must have R(x) = P(x).",
        f"At -1 the linear and constant terms of P cancel, giving -m + c = (-1)^{d} = {l}. "
        f"At {b} we get {_coefficient(b)}m + c = {r}. Subtracting gives {b+1}m = {r-l}, "
        f"so m = {m} and c = {m+l}.",
        f"Now R(x) = {rem.text()} has precisely these two prescribed values. "
        f"By the factor theorem P - R is divisible by x + 1. At x = {b} this factor "
        f"is nonzero, so the quotient still vanishes there and has factor x - {b}.",
        "Consequently the full divisor divides P - R. Since the two equations gave "
        "only one possible R of the allowed degree, this is the required remainder.",
    ]


@_family(2, "quadratic_sum", ("a", "b"),
         ((a, b) for a, b in product(range(1, 10), repeat=2) if gcd(a, b) == 1))
def _quadratic_sum(a, b):
    u, v = 2 * a, a + 3 * b
    f = _X * (_X + 1) * (u * _X + v)
    summand = a * _X**2 + b * _X
    _require(f(1) == 6 * summand(1) and f(_X + 1) - f == 6 * summand(_X + 1))
    _require((_X + 2) * (u * (_X + 1) + v) - _X * (u * _X + v) == 6 * (a * (_X + 1) + b))
    return (f"Prove by induction that the sum of {summand.text('k')} from k = 1 to n "
            f"equals n(n + 1)({u}n + {v})/6 for every positive integer n."), [
        f"Let S(n) denote the sum. At n = 1 its single term is {a+b}, and the proposed "
        f"formula gives 2({u} + {v})/6 = {a+b}. Thus the base case holds.",
        f"Assume 6S(n) = n(n + 1)({u}n + {v}) for some integer n >= 1. "
        f"The next term is (n + 1)({(a*_X+a+b).text('n')}). "
        f"To pass from 6S(n) to 6S(n + 1), add six times this term.",
        f"Factoring out n + 1 gives 6S(n + 1) = (n + 1)[n({u}n + {v}) + {6*a}(n + 1) + {6*b}]. "
        f"The bracket expands to {_Poly(6*(a+b), v+6*a, u).text('n')}, "
        f"which factors as (n + 2)({u}(n + 1) + {v}).",
        "After division by 6 this is exactly the proposed expression with n replaced by "
        "n + 1. The induction proves the formula for all positive integers.",
    ]


@_family(3, "reciprocal_quartic", ("u", "v"), product(range(-4, 5), range(5, 12)))
def _quartic(u, v):
    p = _Poly(1, -u - v, u * v + 2, -u - v, 1)
    t = _Poly(u * v, -u - v, 1)
    first, second = _Poly(1, -u, 1), _Poly(1, -v, 1)
    d, e = u * u - 4, v * v - 4
    count = 2 + (d >= 0) + (d > 0)
    _require(p(0) != 0 and p == first * second and t == (_X - u) * (_X - v))
    _require(first - second == (v - u) * _X and u != v and e > 0)
    _require(count == sum(1 + (a[1]**2 > 4) for a in (first, second) if a[1]**2 >= 4))
    kind = ("negative, so there are no real roots" if d < 0 else
            "zero, so there is one repeated real root" if d == 0 else
            "positive, so there are two distinct real roots")
    return f"How many distinct real roots does {p.text()} = 0 have? Prove your count.", [
        "The constant term is 1, so zero cannot be a root. Divide by x^2 and set "
        "t = x + 1/x. Since x^2 + 1/x^2 = t^2 - 2, the equation becomes "
        f"{t.text('t')} = 0.",
        f"This is ({(_X-u).text('t')})(t - {v}) = 0, so t must be {u} or {v}. "
        "For any such t, the equation for x is x^2 - tx + 1 = 0. Each root is nonzero "
        "and recovers the specified t, so the substitution works in both directions.",
        f"When t = {u} the discriminant is {d}. It is {kind}. "
        f"When t = {v} the discriminant is {e} > 0, yielding two distinct real roots.",
        f"The two groups are disjoint since any nonzero x determines just one t. "
        f"Counting a repeated root only once, the total is {count}.",
    ]


@_family(3, "alternating_recurrence", ("q", "p"), _coprime_pairs(15))
def _alternating(q, p):
    a, b, s = p - q, p * q, p + q
    _require(0 < q < p and s > 0 and _Poly(-b, -a, 1) == (_X - p) * (_X + q))
    _require(Fraction(p + q, s) == 1 and Fraction(1 - 1, s) == 0)
    ratio = Fraction(q, p)
    _require(0 < ratio < 1 and (1 + ratio) / s == Fraction(1, p))
    return (f"Let u_0 = 0, u_1 = 1 and u_(n+2) = {_coefficient(a)}u_(n+1) + {b}u_n for n >= 0. "
            f"For integers n >= 1, prove exactly when u_n/{p}^n exceeds 1/{s}, "
            "and find its maximum and all maximizing indices."), [
        f"The characteristic polynomial {(_Poly(-b, -a, 1)).text()} factors as "
        f"(x - {p})(x + {q}). For either root r, multiplying r^2 = {_coefficient(a)}r + {b} by "
        "r^n shows that the powers r^n obey the recurrence.",
        f"Linearity implies v_n = ({p}^n - (-{q})^n)/{s} also obeys it. "
        f"We have v_0 = 0 and v_1 = ({p} + {q})/{s} = 1. Agreement at two consecutive "
        "indices forces agreement at the next, so induction gives u_n = v_n for all n >= 0.",
        f"Write h = {q}/{p}, which lies strictly between 0 and 1. Dividing by {p}^n gives "
        f"(1 - (-h)^n)/{s}. For even n this lies below 1/{s}. For odd n it lies "
        f"above 1/{s}. Neither case allows equality because h is positive.",
        f"On odd indices the value is (1 + h^n)/{s}, strictly decreasing since each "
        f"advance by two multiplies h^n by h^2 < 1. Thus n = 1 alone attains the "
        f"maximum u_1/{p} = 1/{p}.",
    ]


@_family(3, "constrained_reciprocal", ("d", "k"),
         ((d, k) for d, k in product(range(2, 23), range(2, 7))
          if (d, k) == (4, 2) or (isqrt(d) <= k and gcd(d, k) == 1)))
def _reciprocal(d, k):
    _require(k > 0 and d > 0 and (isqrt(d) >= k) == (d >= k * k))
    # Normalize by x = z sqrt(d), so no rounded square roots enter the identity.
    _require(d * _X**2 + d - 2 * d * _X == d * (_X - 1)**2)
    if d >= k * k:
        answer = f"2sqrt({d})"
        point = f"sqrt({d})"
        steps = [
            f"Put t = sqrt({d}). Both t and {k} are positive and t^2 = {d} >= {k*k}, "
            f"so t >= {k}. The candidate x = t is therefore allowed.",
            f"Since t^2 = {d}, we have x + {d}/x - 2t = (x - t)^2/x. "
            "The denominator is positive throughout our domain. This difference is "
            "nonnegative, and vanishes precisely for x = t.",
        ]
    else:
        endpoint = Fraction(k * k + d, k)
        _require(k * (_X**2 + d - endpoint * _X) == (_X - k) * (k * _X - d))
        _require(k * k - d > 0 and k * k + d == endpoint * k)
        answer = str(endpoint)
        point = str(k)
        steps = [
            f"The identity x + {d}/x - 2sqrt({d}) = (x - sqrt({d}))^2/x would give "
            f"equality only at sqrt({d}), which is below {k} since {d} < {k*k}. "
            f"Instead compare with the left endpoint.",
            f"Subtracting the endpoint value gives x + {d}/x - ({k} + {d}/{k}) "
            f"= (x - {k})({k}x - {d})/({k}x). Here x - {k} >= 0, "
            f"{k}x - {d} >= {k*k-d} > 0 and {k}x > 0. Hence the difference "
            f"is nonnegative, vanishing exactly at x = {k}.",
        ]
    return (f"Find the largest real C such that x^2 + {d} >= Cx for every real x >= {k}. "
            "Prove optimality and identify the equality cases."), [
        f"Every allowed x is positive, so division by x preserves the inequality. "
        f"The requirement is C <= x + {d}/x for all x >= {k}. We need the least "
        "possible value of the right side, provided it is attained.",
        *steps,
        f"Consequently C = {answer} works. At x = {point} equality holds, so increasing "
        f"C at all would violate the inequality there. This proves maximality and also "
        f"shows x = {point} is the unique equality case.",
    ]


@_family(3, "reflection_equation", ("coefficient", "degree"),
         product((*range(-6, -1), *range(2, 7)), range(2, 9)))
def _reflection(a, d):
    p = _X**d + _X
    flip = 1 - _X
    denominator = 1 - a * a
    _require(abs(a) > 1 and denominator != 0 and flip(flip) == _X)
    f = (p - a * p(flip)) * Fraction(1, denominator)
    _require(f + a * f(flip) == p and f(flip) + a * f == p(flip))
    op = f"+ {a}" if a > 0 else f"- {-a}"
    rev = f"- {a}" if a > 0 else f"+ {-a}"
    eliminate = f"Subtract {a} times this new identity from" if a > 0 else f"Add {-a} times this new identity to"
    return (f"Find all functions f from the reals to the reals satisfying "
            f"f(x) {op}f(1 - x) = {p.text()} for every real x. Prove completeness."), [
        f"Write P(x) = {p.text()}. The map x -> 1 - x sends reals to reals and applying "
        f"it twice gives x. Substituting 1 - x in the original identity therefore gives "
        f"f(1 - x) {op}f(x) = P(1 - x).",
        f"{eliminate} the original. The f(1 - x) terms "
        f"cancel, leaving (1 - {a*a})f(x) = P(x) {rev}P(1 - x). "
        f"Since {denominator} is nonzero, the only possible answer is "
        f"f(x) = [P(x) {rev}P(1 - x)]/({denominator}).",
        f"Define f by this formula on all reals. In f(x) {op}f(1 - x), "
        f"the numerator over the common denominator {denominator} is "
        f"P(x) {rev}P(1 - x) {op}P(1 - x) - {a*a}P(x) = {denominator}P(x).",
        "Division gives precisely P(x). Thus the candidate works everywhere, including "
        "the fixed point x = 1/2, and the elimination proves uniqueness.",
    ]


@_family(4, "sharp_power_gap", ("q", "p"),
         ((q, p) for q, p in _coprime_pairs(15) if q >= 2))
def _power_gap(q, p):
    gap = q * _X**p - p * _X**q + p - q
    coeff = _Poly(*(min((i + 1) * (p - q), q * (p - i - 1)) for i in range(p - 1)))
    slopes = (1 - _X) * coeff
    _require(p > q >= 2 and gap == (_X - 1)**2 * coeff)
    _require(slopes == _Poly(*([p-q] * q + [-q] * (p-q))))
    _require(len(coeff) >= 2 and min(coeff) > 0 and coeff(0) == gap(0) == p - q and gap(1) == 0)
    return (f"Determine the largest real C with {gap.text()} >= C(x - 1)^2 for all "
            "x >= 0. Prove sharpness and find all equality cases."), [
        f"At x = 0 the inequality requires C <= {p-q}. To prove this value works, "
        "we seek a factorization of the left side that keeps the signs visible at x >= 0.",
        f"Set c_i = min({_coefficient(p-q)}(i + 1), {q}({p-1} - i)) for 0 <= i <= {p-2}, "
        f"and set c_i = 0 outside this range. Write H(x) for the polynomial with "
        f"coefficients c_i in increasing powers of x.",
        f"The two lines in the minimum meet at i = {q-1}. Thus the coefficient "
        f"c_i - c_(i-1) in (1 - x)H(x) is {p-q} for 0 <= i < {q}, "
        f"then -{q} for {q} <= i < {p}, and zero thereafter.",
        f"Multiplying by 1 - x again takes successive differences. Only the jumps at "
        f"0, {q}, {p} survive, with sizes {p-q}, -{p}, {q}. Hence "
        f"(x - 1)^2 H(x) = {gap.text()}.",
        f"Now c_0 = {p-q} and every coefficient through degree {p-2} is positive. "
        f"Thus H(x) >= {p-q} for x >= 0, strictly for x > 0 since c_1 > 0. "
        f"Multiplying by the nonnegative square proves the bound with C = {p-q}. "
        f"Equality holds precisely at x = 0 or when the square vanishes at x = 1.",
    ]


@_family(4, "difference_inverse", ("degree", "coefficient"), product(range(4, 9), range(2, 11)))
def _difference(d, a):
    r = d - 2
    delta = _Poly(*(comb(d, i) + (a * comb(r, i) if i < r else 0) for i in range(d)))
    candidate = _X**d + a * _X**r
    remainder = delta - ((_X + 1)**d - _X**d)
    _require(d > r >= 2 and len(delta) == d and delta[-1] == d)
    _require(len(remainder) == r and remainder[-1] == r * a)
    _require(candidate(0) == 0 and candidate(_X + 1) - candidate == delta)
    return (f"Find every real polynomial P with P(0) = 0 and P(x + 1) - P(x) = "
            f"{delta.text()} for all real x. Prove that your list is complete."), [
        "Write DQ(x) = Q(x + 1) - Q(x). If Q has degree m >= 1 with leading "
        "coefficient c, the binomial theorem gives leading term mc x^(m-1) in DQ. "
        "Indeed the x^m terms cancel and all lower monomials contribute only smaller "
        "powers or zero. Constants have zero difference.",
        f"The given difference has degree {d-1} and leading coefficient {d}. "
        f"Thus P must have degree {d} with leading coefficient 1. Subtract x^{d} "
        "from P and use linearity of D.",
        f"Subtracting (x + 1)^{d} - x^{d} from the right side leaves {remainder.text()}. "
        f"This has degree {r-1} and leading coefficient {r*a}, suggesting a term {a}x^{r}. "
        f"Indeed, by binomial expansion the remainder is exactly {a}[(x + 1)^{r} - x^{r}].",
        f"It follows that Q(x) = P(x) - x^{d} - {a}x^{r} has DQ = 0. "
        f"The leading-term calculation excludes every nonconstant Q. Since Q(0) = 0, "
        f"we have Q = 0. Conversely {candidate.text()} vanishes at zero and the two "
        f"difference expansions give the required right side, proving existence and uniqueness.",
    ]


@_family(4, "fractional_iteration", ("k", "r"), product(range(2, 9), repeat=2))
def _iteration(k, r):
    num = _Poly(r * (k - 1), k + r)
    den = _Poly(k * r + 1, k - 1)
    _require(r > 0 and k > 1 and min(num) > 0 and min(den) > 0)
    _require(den - num == (r + 1) * (1 - _X) and num + r * den == k * (r + 1) * (_X + r))
    # The variable is now k^n. Verify inversion of the cross ratio and the error formula.
    top, bottom = r * (_X - 1), r * _X + 1
    _require(top(1) == 0 and bottom(1) > 0 and bottom - top == _Poly(r + 1))
    _require(r * _X * (bottom - top) == top + r * bottom)
    return (f"Start at x_0 = 0 and iterate x_(n+1) = ({num.text('x_n')})/({den.text('x_n')}) "
            "for n >= 0. Prove that the sequence is well-defined, give a closed form, "
            "and establish strict monotonicity and the limit."), [
        f"Write N(x) = {num.text()} and D(x) = {den.text()}. "
        f"For 0 <= x < 1 both are positive, with D(x) - N(x) = {r+1}(1 - x) > 0. "
        "Thus 0 < N(x)/D(x) < 1. Starting at zero, induction proves all iterates "
        "exist and lie in [0, 1).",
        f"Also N(x) + {r}D(x) = {k*(r+1)}(x + {r}). Set y_n = (1 - x_n)/(x_n + {r}), "
        "whose denominator is positive. Substituting the recurrence and cancelling D(x_n) "
        f"gives y_(n+1) = [D(x_n) - N(x_n)]/[N(x_n) + {r}D(x_n)] = y_n/{k}.",
        f"From y_0 = 1/{r}, induction gives y_n = 1/({r} * {k}^n). "
        f"Cross multiplication and collection of the x_n terms now yield "
        f"x_n = {r}({k}^n - 1)/({r} * {k}^n + 1). The divisor is positive for every n.",
        f"Consequently 1 - x_n = {r+1}/({r} * {k}^n + 1). Its denominator increases "
        f"strictly without bound since {k} > 1. The error therefore decreases strictly "
        "to zero, so x_n increases strictly to 1.",
    ]


@_family(4, "plane_extrema", ("a", "b"), _coprime_pairs(13))
def _plane(a, b):
    s, disc = a + b, a * a - a * b + b * b
    # The indeterminate is t. Verify the square completion and the signs at its two roots.
    determinant = _Poly(a * b, -2 * s, 3)
    _require(0 < a < b and disc > 0 and 2 * b - a > 0)
    _require(4 * disc - (2 * b - a)**2 == 3 * a * a > 0)
    _require(3 * determinant == (3 * _X - s)**2 - disc)
    _require((2 * _X - a) * (2 * _X - b) - _X**2 == determinant)
    _require(_X**2 + 1 + (_X + 1)**2 == 2 * (_X**2 + _X + 1))
    return (f"For nonzero real triples with x + y + z = 0, determine both extrema of "
            f"R = ({_coefficient(a)}x^2 + {b}y^2)/(x^2 + y^2 + z^2). Prove your bounds and "
            "describe every extremizer."), [
        f"Substitute z = -x - y. The denominator D = 2(x^2 + xy + y^2) is positive "
        f"as the original sum of squares of a nonzero triple. For a real t put "
        f"A = 2t - {a} and B = 2t - {b}. Then D(t - R) = A x^2 + 2txy + B y^2.",
        f"Multiplication by A completes a square, giving A D(t - R) = "
        f"(Ax + ty)^2 + (AB - t^2)y^2. Choose AB - t^2 = {determinant.text('t')} = 0. "
        f"Equivalently (3t - {s})^2 = {disc}, so t_- = ({s} - sqrt({disc}))/3 "
        f"and t_+ = ({s} + sqrt({disc}))/3.",
        f"At these two roots 3A = {2*b-a} plus or minus 2sqrt({disc}) with matching sign. "
        f"Since 4 * {disc} - {2*b-a}^2 = {3*a*a} > 0, A is negative at t_- and "
        "positive at t_+. The nonnegative square therefore gives t_- <= R <= t_+.",
        "For either endpoint t equality holds exactly if Ax + ty = 0. Since A is nonzero, "
        "the triples are precisely the nonzero multiples of (-t, A, t - A). Each such "
        "triple has sum zero and kills the square, so the two bounds are attained.",
    ]


def _weights(nodes):
    """Differentiate the Lagrange basis at the node 1 by the product rule."""
    result = []
    for t in nodes:
        others = [s for s in nodes if s != t]
        if t == 1:
            result.append(sum(Fraction(1, 1 - s) for s in others))
        else:
            result.append(Fraction(prod(1 - s for s in others if s != 1),
                                   prod(t - s for s in others)))
    return result


@_family(5, "interpolation_extremum", ("fourth", "fifth"), combinations(range(4, 14), 2))
def _interpolation(a, b):
    nodes = (0, 1, 3, a, b)
    _require(len(set(nodes)) == 5 and 1 in nodes)
    weights = _weights(nodes)
    # Independently verify the derivative functional on a basis of the full space.
    _require(len(weights) == 5 and all(sum(w * t**j for t, w in zip(nodes, weights)) == j
                                       for j in range(5)))
    best = sum(map(abs, weights))
    signs = [(w > 0) - (w < 0) for w in weights]
    extremal = _Poly()
    for t, sign in zip(nodes, signs):
        base = prod((_X - v for v in nodes if v != t), start=_Poly(1))
        _require(base(t) != 0)
        extremal += base * Fraction(sign, base(t))
    _require(len(extremal) <= 5 and [extremal(t) for t in nodes] == signs)
    _require(extremal.derivative()(1) == best)
    labels = ", ".join("1" if w > 0 else "-1" if w < 0 else "any value in [-1, 1]" for w in weights)
    return (f"Let T = {{0, 1, 3, {a}, {b}}}. Among real polynomials of degree at most four "
            "with |P(t)| <= 1 for each t in T, determine the maximum of P'(1). "
            "Prove it is attainable and characterize all maximizing polynomials."), [
        "For each t in T let L_t(x) be the product of (x - s)/(t - s) over the other "
        "four nodes s. The nodes are distinct, so each denominator is nonzero. "
        "L_t is 1 at t and 0 at the remaining nodes.",
        "Hence P(x) = sum over t of P(t)L_t(x). The difference has five distinct zeros "
        "and degree at most four, so vanishes identically. Conversely this construction "
        "interpolates any five assigned real values with degree at most four.",
        "Write w_t = L_t'(1). For t = 1 the product rule gives the sum of 1/(1 - s) "
        "over the other nodes. For t different from 1 only differentiating the factor "
        "(x - 1)/(t - 1) contributes, since all other terms still vanish at 1.",
        f"In the displayed order the weights are {', '.join(map(str, weights))}. "
        f"Thus P'(1) = sum of w_t P(t) <= sum of |w_t| = {best}.",
        f"Every term must attain its bound for equality. The node values in order must be "
        f"({labels}), since each nonzero weight requires its own sign and a zero weight "
        "imposes no extra restriction. Interpolating exactly these choices gives all "
        "maximizers and proves attainability.",
    ]


@_family(5, "moment_envelope", ("r", "degree"), product(range(3, 10), range(3, 9)))
def _moment(r, d):
    u = Fraction(1, r)
    mean, second = Fraction(1, 2), Fraction(r - 1, 2 * r)
    low, high = Fraction(r, 2 * (r - 1)), Fraction(r - 2, 2 * (r - 1))
    _require(d >= 3 and 0 < u < mean < 1 and u == (mean - second) / (1 - mean))
    _require(low > 0 and high > 0 and low + high == 1)
    _require(low * u + high == mean and low * u**2 + high == second)
    s = _Poly(*((d - 1 - i) * u**(d - 2 - i) for i in range(d - 1)))
    tangent = u**d + d * u**(d - 1) * (_X - u)
    envelope = tangent + s(1) * (_X - u)**2
    best = low * u**d + high
    _require(len(s) >= 2 and min(s) > 0 and tangent + s * (_X - u)**2 == _X**d)
    _require(len(envelope) == 3 and envelope(u) == u**d and envelope(1) == 1)
    _require(envelope[0] + mean * envelope[1] + second * envelope[2] == best)
    return ("Consider finite probability distributions on [0, 1] with E[X] = 1/2 and "
            f"E[X^2] = {second}. Find the largest possible E[X^{d}], prove the bound "
            "and identify all distributions attaining it."), [
        "Look for a distribution supported on u and 1. Then X(1 - X) = u(1 - X), "
        f"forcing u = (1/2 - {second})/(1 - 1/2) = {u}. "
        f"Solving for total mass 1 and mean 1/2 gives masses {low} at u and {high} at 1. "
        "Both are positive, and the same identity gives the required second moment.",
        f"To prove optimality let S(x) be the sum of (j + 1)u^j x^({d-2} - j) for "
        f"j = 0 through {d-2}. Multiplying by (x - u)^2 gives "
        f"x^{d} - {d}u^{d-1}x + {d-1}u^{d}. The intermediate coefficients cancel "
        "because successive differences of the linear weights j + 1 are constant.",
        f"All coefficients of S are positive and its degree is {d-2} >= 1. "
        "Thus S(x) <= S(1) on [0, 1], with strict inequality for x < 1. "
        f"Replacing S(x) by S(1) gives x^{d} <= Q(x) = {d}u^{d-1}x - {d-1}u^{d} "
        "+ (x - u)^2 S(1), with equality exactly at u and 1.",
        "As Q is quadratic, E[Q(X)] is fixed by the two moments and total mass. "
        f"The proposed distribution attains this bound, so its value {low} * ({u})^{d} "
        f"+ {high} = {best} is maximal. Any positive mass elsewhere yields strict "
        "inequality, and the two masses were uniquely determined.",
    ]


def _order(poly, point):
    """Multiplicity by successive exact derivatives, for a nonzero polynomial."""
    _require(bool(poly))
    order = 0
    while poly(point) == 0:
        poly = poly.derivative()
        order += 1
    return order


@_family(5, "contact_degree", ("m", "n"), combinations(range(2, 12), 2))
def _contact(m, n):
    degree = m + n - 1
    kernel = (_X - 1)**(m - 1) * (_X + 1)**(n - 1)
    primitive = kernel.integral()
    integral = primitive - primitive(-1)
    value = integral(1)
    _require(m >= 2 and n >= 2 and len(kernel) == degree)
    _require(_order(kernel, 1) == m - 1 and _order(kernel, -1) == n - 1)
    _require(integral(-1) == 0 and value * (-1)**(m - 1) > 0 and integral.derivative() == kernel)
    p = integral * (2 / value) - 1
    _require(len(p) - 1 == degree and p(1) == 1 and p(-1) == -1)
    _require(_order(p**2 - 1, 1) == m and _order(p**2 - 1, -1) == n)
    return (f"Find the least degree of a nonconstant real polynomial P such that "
            f"(x - 1)^{m}(x + 1)^{n} divides P(x)^2 - 1. Prove the minimum "
            "and classify every polynomial of that degree satisfying the condition."), [
        f"At 1 and -1, P takes values in {{-1, 1}}. Differentiating P^2 - 1 gives "
        f"2PP' with zeros of orders at least {m-1} at 1 and {n-1} at -1. "
        "Indeed differentiation reduces each positive multiplicity by one. "
        "Since P is nonzero there, these orders belong to P'.",
        f"Thus K(x) = (x - 1)^{m-1}(x + 1)^{n-1} divides P', as the roots are distinct. "
        f"P is nonconstant, so P' is nonzero and has degree at least {degree-1}. "
        f"This forces degree at least {degree} for P, with equality only if P' = cK "
        "for a nonzero constant c.",
        f"Let I(x) be the integral of K from -1 to x. Then I(1) = {value} is nonzero "
        "since K has constant strict sign on (-1, 1). At minimum possible degree "
        "P(1) - P(-1) = cI(1) cannot vanish. Thus the endpoint signs must be opposite.",
        "Integrating and fixing the endpoint values now leaves only P(x) = 2I(x)/I(1) - 1 "
        "and its negative. Both have the required degree, and P^2 - 1 vanishes at both "
        "endpoints. Its derivative 2PP' has exactly the stated orders there. Hence "
        f"P^2 - 1 has orders {m} and {n}, respectively at 1 and -1, proving divisibility "
        "and attainment for both choices.",
    ]
