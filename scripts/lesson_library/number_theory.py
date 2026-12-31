"""Deterministic, original elementary number theory lessons for MTAI.

Each index selects one mathematical instance. The checks in each constructor
use a second calculation or test the defining conditions of the answer.
"""

from fractions import Fraction
from math import comb, gcd, isqrt, lcm, prod


def _powers(n):
    """Trial division for the small positive integers in these exercises."""
    parts = []
    p = 2
    while p * p <= n:
        e = 0
        while n % p == 0:
            n //= p
            e += 1
        if e:
            parts.append((p, e))
        p += 1
    if n > 1:
        parts.append((n, 1))
    return parts


def _power(p, e):
    return str(p) + ("" if e == 1 else str(e).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")))


def _factors(parts):
    return " × ".join(_power(p, e) for p, e in parts) or "1"


def _divisors(n):
    return sorted({v for k in range(1, isqrt(n) + 1) if n % k == 0 for v in (k, n // k)})


def _terms(values):
    return ", ".join(map(str, values))


# A varied supply of relatively prime side lengths and time intervals.
_PAIRS = [(a, b) for b in range(4, 13) for a in range(2, b) if gcd(a, b) == 1]


def _scaled(i):
    a, b = _PAIRS[i % 25]
    g = 2 + i // 25
    return a * g, b * g, g


def _digit(i):
    tail = 100 + (137 * i) % 500
    total = sum(map(int, str(tail)))
    digit = 9 - total % 9
    result = 1000 * digit + tail
    assert [d for d in range(1, 10) if (1000 * d + tail) % 9 == 0] == [digit]
    return (
        f"Find the unique four-digit multiple of 9 whose last three digits are {tail}.",
        "The first digit can be any integer from 1 to 9. Which one makes the digit sum a multiple of 9?",
        f"Each of 10, 100 and 1000 leaves remainder 1 on division by 9. The number therefore "
        f"has the same remainder as its digit sum. The known digits add to {total}. "
        f"Adding {digit} gives {total + digit}, a multiple of 9. Nine consecutive sums "
        f"contain exactly one multiple of 9, so {result} is the unique answer.",
    )


def _interval(i):
    q, j = divmod(i, 20)
    d = j + 4
    a = 3 * (q + 5) + j
    b = a + 7 * q + 5 * d
    x, y = b // d, (a - 1) // d
    assert sum(k % d == 0 for k in range(a, b + 1)) == x - y
    return (
        f"How many multiples of {d} lie between {a} and {b}, including both endpoints?",
        "Count from 1 up to the upper endpoint. Which smaller numbers should you remove?",
        f"Since {b} = {x} × {d} + {b % d}, there are {x} positive multiples of {d} through {b}. "
        f"The numbers to remove stop at {a - 1} = {y} × {d} + {(a - 1) % d}, "
        f"so the number of multiples to remove is {y}. This leaves {x} − {y} = {x - y}.",
    )


def _walk(i):
    q, j = divmod(i, 25)
    steps, target = 28 + q, 1 + j
    gap = steps - target
    possible = gap % 2 == 0
    assert [k for k in range(steps + 1) if steps - 2 * k == target] == ([gap // 2] if possible else [])
    if possible:
        end = (f"Take {gap // 2} steps to the left and {steps - gap // 2} to the right. "
               f"These give displacement {target} in exactly {steps} steps, so the walk is possible.")
    else:
        end = f"Since {gap} is odd, no integer number of left steps works. The walk is impossible."
    return (
        f"Start at 0 on a number line. Each step moves one unit left or right. "
        f"Can you end at {target} after exactly {steps} steps? Justify your answer.",
        "Imagine walking only to the right. How far does the endpoint move if you reverse one step?",
        f"All rightward steps would end at {steps}. Replacing one with a left step reduces "
        f"the endpoint by 2. With k left steps we therefore need 2k = {steps} − {target} = {gap}. " + end,
    )


def _packs(i):
    x, y, g = _scaled(i)
    a, b = y, x
    trace = []
    while b:
        trace.append(f"{a} = {a // b} × {b} + {a % b}")
        a, b = b, a % b
    assert a == gcd(x, y) == g
    return (
        f"Divide {x} red beads and {y} blue beads into identical bags, using every bead. "
        f"Find the greatest number of bags and describe each bag.",
        "The number of bags must divide both totals. Try replacing the larger total by its remainder.",
        f"An equal split into k bags is possible exactly when k divides both totals. "
        f"Subtracting a multiple of one number from the other preserves all common divisors. "
        f"Euclid’s divisions give {'. '.join(trace)}. The last nonzero remainder is {g}, "
        f"so we can make at most {g} bags. Putting {x // g} red and {y // g} blue beads "
        f"in each of {g} bags achieves this.",
    )


def _bells(i):
    x, y, g = _scaled(i)
    period = x * (y // g)
    limit = period * (1 + i % 4) + (i % 5) * x
    k = limit // period
    answer = (k + 1) * period
    assert period == lcm(x, y) and answer - period <= limit < answer
    return (
        f"Two bells ring together at minute 0. One rings every {x} minutes and the other every "
        f"{y} minutes. At what minute do they first ring together strictly after minute {limit}?",
        "First find the spacing between joint rings. Then locate the required cutoff between two joint rings.",
        f"The intervals are {g} × {x // g} and {g} × {y // g}. After dividing by {g}, the two "
        f"factors have no common prime. A common multiple must therefore contain their product "
        f"after division by {g}. Joint rings occur at multiples of {g} × {x // g} × {y // g} = {period}. "
        f"The last joint ring at or before minute {limit} is at minute {k} × {period} = {k * period}. "
        f"The next joint ring is at minute {answer}.",
    )


def _product(i):
    q, j = divmod(i, 20)
    m = j + 5
    a, b = (q + 6) * m + 2, (j + 3) * m + (q % (m - 1)) + 1
    u, v = a % m, b % m
    r = (u * v) % m
    assert a * b % m == r
    return (
        f"Find the remainder of {a} × {b} upon division by {m} without multiplying the two large numbers.",
        "Separate each factor into a multiple of the divisor and a small remainder. Expand mentally.",
        f"We have {a} = {a // m} × {m} + {u} and {b} = {b // m} × {m} + {v}. "
        f"Every term in the expansion includes a factor {m} except possibly {u} × {v} = {u * v}. "
        f"This last term is {u * v // m} × {m} + {r}. Since {r} is between 0 and {m - 1}, "
        f"the required remainder is {r}.",
    )


def _count(i):
    p, q, r = (
        (2, 3, 5), (2, 3, 7), (2, 3, 11), (2, 3, 13), (2, 5, 7),
        (2, 5, 11), (2, 5, 13), (2, 7, 11), (2, 7, 13), (3, 5, 7),
    )[i % 10]
    a, b, c = 1 + (i // 10) % 5, 1 + (i // 50) % 5, 1 + i // 250
    n = p**a * q**b * r**c
    count = (a + 1) * (b + 1) * (c + 1)
    assert len(_divisors(n)) == count
    return (
        f"How many positive divisors does {n} have? Count 1 and the number itself.",
        f"Try dividing repeatedly by {p} and {q}. For each prime, ask which exponents can appear in a divisor.",
        f"Prime factorization gives {n} = {_factors([(p, a), (q, b), (r, c)])}. A divisor "
        f"may use any exponent from 0 through {a} for {p}, 0 through {b} for {q} and 0 through "
        f"{c} for {r}. Each choice gives a different divisor, and every divisor arises this way. "
        f"The count is {a + 1} × {b + 1} × {c + 1} = {count}.",
    )


def _square(i):
    d = (1, 2, 3, 5, 6, 7, 10, 11, 13, 14, 15, 17, 19, 21, 22, 23, 26, 29, 30, 31)[i % 20]
    k = i // 20 + 2
    n = k * k * d
    parts = _powers(n)
    odd = [p for p, e in parts if e % 2]
    assert prod(odd) == d and isqrt(n * d)**2 == n * d
    assert all(isqrt(n * j)**2 != n * j for j in range(1, d))
    if odd:
        why = (f"Each prime in the list ({_terms(odd)}) has odd exponent, so every suitable multiplier "
               f"must contain all of them. Their product {d} makes each exponent even.")
    else:
        why = "Every exponent is already even, so multiplying by 1 works and no smaller positive integer exists."
    return (
        f"Find the least positive integer m for which {n} × m is a square.",
        "In a perfect square, every prime factor occurs an even number of times.",
        f"Factor {n} = {_factors(parts)}. {why} Indeed, {n} × {d} = {k * d}², "
        f"so the least multiplier is {d}.",
    )


def _remainder(i):
    x, y, g = _scaled(i)
    a = 30 + 3 * (i % 11) + (i // 11) % 7
    b, c = a + x, a + y
    r = a % g
    assert max(m for m in range(1, c + 1) if a % m == b % m == c % m) == g
    return (
        f"What is the largest positive integer that leaves the same remainder when used to divide "
        f"{a}, {b} and {c}? Give the common remainder too.",
        "Subtract the smallest number from each of the others. What happens to the shared remainder?",
        f"A divisor gives equal remainders exactly when it divides both differences {b} − {a} = {x} "
        f"and {c} − {a} = {y}. Their greatest common divisor is {g} because dividing both by {g} "
        f"leaves {x // g} and {y // g}, which are coprime. All three numbers therefore leave "
        f"the same remainder as {a} = {a // g} × {g} + {r}, namely {r}.",
    )


def _one(i):
    a, b = _PAIRS[i % 25]
    factor = i // 25 % 4 + 1
    x, y = a * factor, b * factor
    common = a * b * factor
    n = common * (2 + i // 100) + (i % 9)
    both = n // common
    count = n // x + n // y - 2 * both
    assert sum((k % x == 0) != (k % y == 0) for k in range(1, n + 1)) == count
    return (
        f"How many integers from 1 through {n} are divisible by exactly one of {x} and {y}?",
        "Count the two groups separately. How many times did a number divisible by both get counted?",
        f"Division with remainders gives {n // x} multiples of {x} and {n // y} multiples of {y}. "
        f"Their overlap consists of the {both} multiples of lcm({x}, {y}) = {common}. "
        f"Each overlap was counted twice and must contribute zero. Subtracting twice the overlap "
        f"gives {n // x} + {n // y} − 2 × {both} = {count}.",
    )


def _decimal_cases():
    # Each group has distinct reduced numerators, coprime to 2, 3, 5 and 7.
    groups = (
        (1, 3, (1, 11, 13, 17)),
        (1, 7, (19, 23, 29, 31)),
        (1, 9, (37, 41, 43, 47)),
        (3, 7, (53, 59, 61, 67)),
        (7, 3, (71, 73, 79, 83)),
    )
    for factor, common, numerators in groups:
        for numerator in numerators:
            for b in range(1, 6):
                for a in range(1, 6):
                    denominator = 2**a * 5**b * factor
                    yield numerator, denominator, factor, common, a, b


_DECIMALS = tuple(_decimal_cases())
assert len({Fraction(x, y) for x, y, *_ in _DECIMALS}) == len(_DECIMALS) == 500


def _decimal(i):
    numerator, denominator, factor, common, a, b = _DECIMALS[i]
    x, y = numerator * common, denominator * common
    n = max(a, b)
    assert gcd(x, y) == common
    assert [j for j in range(6) if x * 10**j % y == 0] == (list(range(n, 6)) if factor == 1 else [])
    if factor == 1:
        end = (f"The prime exponents of 2 and 5 in a power of 10 are both k. "
               f"To cover the exponents {a} and {b} we need k ≥ max({a}, {b}). "
               f"The minimum number of decimal places is therefore {n}.")
    else:
        end = (f"The reduced denominator contains the prime {factor}, whereas every power of 10 "
               f"has only 2 and 5 as possible prime factors. The decimal never terminates.")
    return (
        f"Does {x}/{y} have a terminating decimal expansion? If so, give the minimum number of decimal places.",
        "Reduce the fraction first. Could its denominator divide some power of 10?",
        f"Cancel {common} to obtain {numerator}/{denominator} in lowest terms. A decimal with "
        f"k places can represent it precisely when {denominator} divides 10 to the power k. "
        f"Here {denominator} = {_factors(_powers(denominator))}. " + end,
    )


def _cycle(i):
    bases = (2, 3, 4, 7, 8, 9, 12, 13, 14, 17, 18, 19, 22, 23, 24, 27, 28, 29, 32, 33)
    a, n = bases[i % 20], 38 + 9 * (i // 20) + (i % 3)
    digits = [a % 10]
    while digits[-1] * a % 10 != digits[0]:
        digits.append(digits[-1] * a % 10)
    period = len(digits)
    q, j = divmod(n - 1, period)
    assert digits[j] == a**n % 10
    return (
        f"What is the units digit of {_power(a, n)}? Prove the pattern continues.",
        "Keep just the units digit after each multiplication. What determines the next digit?",
        f"Starting with exponent 1 and multiplying repeatedly by {a} gives last digits "
        f"{_terms(digits)}, then {digits[0]} again. The next digit depends only on the current one, "
        f"so this block of {period} repeats forever. Since {n} = {q} × {period} + {j + 1}, "
        f"we need position {j + 1} in the block. The units digit is {digits[j]}.",
    )


def _runs(i):
    n, x = 3 + i % 20, 2 + i // 20
    offset = (i % 3) * (n // 3) if i % 4 else 0
    extra = n * (n - 1) // 2
    s = n * x + extra + offset
    assert [v for v in range(1, s // n + 1) if sum(range(v, v + n)) == s] == ([] if offset else [x])
    if offset:
        end = f"The remainder {offset} is nonzero, so there is no integer starting value."
    else:
        end = (f"The only possible starting value is {x}. This is positive, so the consecutive "
               f"integers from {x} through {x + n - 1} give the required sum.")
    return (
        f"Can {s} be written as the sum of {n} consecutive positive integers? Give the endpoints if possible.",
        "Subtract the first number from each term. Which familiar sum remains?",
        f"Starting at t gives {n} copies of t plus the sum from 0 to {n - 1}. Pairing that list "
        f"with its reverse gives the extra sum {n} × {n - 1} / 2 = {extra}. "
        f"Thus {n}t = {s} − {extra} = {n} × {x} + {offset}. " + end,
    )


def _quotient(i):
    q = i % 20 + 3
    t = 1 + i // 20
    n = t * q * (q + 1) + (2 * t + 1) % q
    lo, hi = n // (q + 1) + 1, n // q
    assert lo <= hi and n // (lo - 1) > q and n // lo == n // hi == q and n // (hi + 1) < q
    answer = (f"Only d = {lo} meets both bounds." if lo == hi else
              f"Exactly the integers from {lo} through {hi} meet both bounds.")
    return (
        f"Find all positive integers d for which dividing {n} by d gives quotient {q} "
        f"with a remainder allowed, including zero.",
        "How many whole copies of d fit? Translate the two neighboring quotients into inequalities.",
        f"Exactly {q} copies fit if {q}d ≤ {n} and {n} is strictly less than {q + 1}d. The first condition gives "
        f"d ≤ {hi} for integer d. The second gives d ≥ {lo} because the integer part of "
        f"{n}/{q + 1} is {lo - 1}. " + answer,
    )


def _power_counts(n, p):
    counts = []
    while n >= p:
        n //= p
        counts.append(n)
    return counts or [0]


def _factorial_count(n, p):
    return sum(_power_counts(n, p))


def _count_sum(n, p):
    return " + ".join(map(str, _power_counts(n, p)))


def _zeros(i):
    a, width = 5 + (i // 20) * 4, 11 + i % 20
    b = a + width - 1
    x, y = (_factorial_count(b, p) - _factorial_count(a - 1, p) for p in (2, 5))
    zeros = min(x, y)
    digits = str(prod(range(a, b + 1)))
    assert zeros == len(digits) - len(digits.rstrip("0"))
    return (
        f"How many zeros end the product of all integers from {a} through {b}? Explain without writing the full product.",
        "Each final zero needs one 2 and one 5. Count multiples of higher powers too.",
        f"For a prime p, count multiples of p, then add multiples of p², p³ and so on. "
        f"A term containing k copies of p is counted exactly k times. Subtract the counts through "
        f"{a - 1} from those through {b}. The exponent of 2 is ({_count_sum(b, 2)}) − "
        f"({_count_sum(a - 1, 2)}) = {x}. The exponent of 5 is ({_count_sum(b, 5)}) − "
        f"({_count_sum(a - 1, 5)}) = {y}. Pairing twos with fives gives exactly {zeros} trailing zeros.",
    )


def _difference(i):
    m = 11 + (i * 127) % 500
    ds = [d for d in _divisors(m) if d * d < m]
    pairs = [(m // d + d, m // d - d) for d in ds]
    assert sorted(pairs) == [(x, isqrt(x*x - 4*m)) for x in range(isqrt(4*m) + 1, m + 2)
                             if isqrt(x*x - 4*m)**2 == x*x - 4*m]
    return (
        f"Find all ordered pairs of positive integers (x, y) with x² − y² = {4 * m}.",
        "Factor the difference. What does the parity of the two factors tell you?",
        f"We need x and y of the same parity because their squares differ by an even number. "
        f"Put u = (x − y)/2 and v = (x + y)/2. These are positive integers with u smaller than v "
        f"and uv = {m}. Testing divisors through {isqrt(m)} and excluding an equal pair gives "
        f"u in the list ({_terms(ds)}). Each gives x = v + u and y = v − u, "
        f"which reverse the construction. The full list is {_terms(pairs)}.",
    )


def _chains(i):
    b = 2 + i % 10
    n = 28 + i // 10
    q = n // b
    chains = set()
    for k in range(1, n + 1):
        while k % b == 0:
            k //= b
        chains.add(k)
    assert len(chains) == n - q and (q + 1) * b > n
    return (
        f"Choose as many distinct integers as possible from 1 through {n} so that no chosen number is "
        f"another chosen number times a positive power of {b}. What is the maximum size?",
        f"Keep dividing each number by {b} as long as the result is an integer. Group equal outcomes.",
        f"Each number ends at a unique root indivisible by {b}. Numbers with the same root differ "
        f"by a factor that is a power of {b}, so at most one can be chosen per root. "
        f"There are {n} − {q} = {n - q} roots, since {q} numbers are divisible by {b}. "
        f"Choosing all roots works because multiplying any by a positive power of {b} produces "
        f"a multiple of {b}. The maximum is {n - q}.",
    )


def _squares(i):
    a = 4 * (1 + i % 20) + 1
    n = 4 * (38 + i // 20) + 3
    assert all((x*x + a*y*y - n) % 4 != 0 for x in range(4) for y in range(4))
    return (
        f"Prove that no integers x and y satisfy x² + {a}y² = {n}.",
        "Separate even and odd inputs. Which remainders can a square have on division by 4?",
        f"Even squares have the form 4k² and odd squares have the form 4k(k + 1) + 1. "
        f"Thus a square leaves 0 or 1 upon division by 4. As {a} = 4 × {a // 4} + 1, "
        f"multiplying y² by {a} preserves its remainder. The left side can only leave "
        f"0, 1 or 2, whereas {n} = 4 × {n // 4} + 3. Equality is impossible.",
    )


def _gcd_lcm(i):
    g, t = i // 25 + 2, i % 25
    a, b = 2**(1 + t % 5), 3**(1 + t // 5)
    c = 5
    n = a * b * c
    block = max(min(d, n // d) for d in (1, a, b, c))
    x, y = g * block, g * (n // block)
    assert gcd(x, y) == g and lcm(x, y) == g * n
    assert y == min(g * (n // d) for d in _divisors(n) if d*d <= n and gcd(d, n // d) == 1)
    return (
        f"Two positive integers have greatest common divisor {g} and least common multiple "
        f"{g * n}. Find the pair with the smallest possible larger member.",
        "Remove the common divisor. Can a whole prime power be split between the remaining numbers?",
        f"Divide both numbers by {g}. Their least common multiple is now {g * n} ÷ {g} = {n}. "
        f"Because the reduced numbers are coprime, their least common multiple equals their product. "
        f"Thus their product is {n} = {a} × {b} × {c}. Each prime power must go wholly to one side. "
        f"Up to order, one side receives either no blocks or one block. The possible larger values "
        f"are therefore {_terms([n] + [max(k, n // k) for k in (a, b, c)])}. The smallest is "
        f"{n // block}, paired with {block}. Multiplying back by {g} gives ({x}, {y}).",
    )


def _moving(i):
    a, b = 2 + i % 20, 1 + i // 20
    k = a * a + b
    valid = [d - a for d in _divisors(k) if d > a]
    assert valid == [n for n in range(1, k + 1) if (n*n + b) % (n + a) == 0]
    return (
        f"Find all positive integers n for which n + {a} divides n² + {b}.",
        f"Multiply n + {a} by n − {a}. What constant remains when you subtract the product from n² + {b}?",
        f"The identity n² + {b} = (n + {a})(n − {a}) + {k} shows that the condition "
        f"is equivalent to n + {a} dividing {k}. Pairing divisors through trial division up to "
        f"{isqrt(k)} gives {_terms(_divisors(k))}. Keep just those greater than {a}, "
        f"then subtract {a} from each. The complete list of n is {_terms(valid)}.",
    )


def _stamps(i):
    a = 3 + i % 20
    b = 2 * a + 1
    s = 2 * a * b + (1 + i // 20) * (a + 3)
    first = s % a or a
    last = (s - a) // b
    count = 1 + (last - first) // a
    assert count == sum((s - b * y) % a == 0 for y in range(1, s // b + 1) if b * y < s)
    return (
        f"How many ordered pairs of positive integers (x, y) solve {a}x + {b}y = {s}?",
        f"Divide both sides by {a} and compare remainders. Then impose x ≥ 1.",
        f"Because {b} = 2 × {a} + 1, the remainder of y on division by {a} must equal "
        f"that of {s}, namely {s % a}. The positive choices begin at {first} and rise in steps "
        f"of {a}. We also need {b}y ≤ {s - a}, so y ≤ {last}. Each such y gives exactly "
        f"one positive integer x = ({s} − {b}y)/{a}. The integer part of ({last} − {first})/{a} "
        f"is {count - 1}. Including the first choice gives {count} pairs.",
    )


def _reciprocal(i):
    k = 6 + (i * 113) % 500
    parts = _powers(k)
    divisor_count = prod(2 * e + 1 for p, e in parts)
    count = (divisor_count + 1) // 2
    assert count == sum((k * x) % (x - k) == 0 for x in range(k + 1, 2 * k + 1))
    return (
        f"How many pairs of positive integers (x, y) with x ≤ y satisfy 1/x + 1/y = 1/{k}?",
        "Clear the denominators and add the same square to both sides to create a product.",
        f"Each fraction is smaller than 1/{k}, so both denominators exceed {k}. "
        f"Multiplication gives xy = {k}(x + y), or (x − {k})(y − {k}) = {k * k}. "
        f"Each positive factor pair in increasing or equal order gives exactly one solution by "
        f"adding {k} to each factor. The square has factorization "
        f"{_factors([(p, 2 * e) for p, e in parts])}. Choosing each exponent from zero through "
        f"its maximum gives {divisor_count} divisors. All pair off except {k}, which pairs "
        f"with itself. Thus there are ({divisor_count} + 1)/2 = {count} pairs.",
    )


def _binomial(i):
    p = (2, 3, 5, 7, 11)[i % 5]
    n = 18 + i // 5
    k = 3 + (i * 7) % (n // 2 - 2)
    values = [_factorial_count(v, p) for v in (n, k, n - k)]
    e = values[0] - sum(values[1:])
    assert comb(n, k) % (p**e) == 0 and comb(n, k) % (p**(e+1)) != 0
    return (
        f"A club of {n} members counts all possible {k}-member teams. Find the largest "
        f"integer e ≥ 0 such that {p} to the power e divides the number of teams.",
        "Write the team count using three factorials. Count copies of the prime in each factorial separately.",
        f"Ordering everyone and ignoring the order within both groups gives {n}! divided by "
        f"({k}! × {n-k}!). In a factorial, count multiples of {p}, then of {p*p}, and continue "
        f"with higher powers until the count is zero. This counts every copy of {p}, including "
        f"repeated ones. Subtracting the denominator exponents gives e = ({_count_sum(n, p)}) − "
        f"({_count_sum(k, p)}) − ({_count_sum(n-k, p)}) = {values[0]} − {values[1]} − {values[2]} = {e}.",
    )


def _descent(i):
    e = 1 + i % 5
    odd = 8 * (1 + i // 5) + 7
    n = 4**e * odd
    assert n // 4**e % 8 == 7 and n % (4**e) == 0
    assert all((x*x + y*y + z*z) % 8 != 7 for x in range(8) for y in range(8) for z in range(8))
    return (
        f"Prove that {n} cannot be expressed as a sum of three integer squares.",
        "What does divisibility by 4 force about the three integers? After division, try remainders modulo 8.",
        f"A square leaves 0 or 1 upon division by 4. If three squares sum to a multiple of 4, "
        f"all three must leave 0. Their roots are even, so dividing the equation by 4 gives "
        f"another sum of three integer squares. Since {n} = {_power(4, e)} × {odd}, repeat "
        f"this division until the sum is {odd}. Squaring the residues 0 through 7 gives only "
        f"0, 1 or 4 modulo 8. To get an odd sum, three ones give 3, or one 1 with two even "
        f"residues gives 1, 5 or 9. None leaves 7, yet {odd} = 8 × {odd // 8} + 7. "
        f"This contradiction rules out the representation.",
    )


def _repeated(i):
    n = [k for k in range(3, 150) if gcd(k, 10) == 1][i // 9]
    d = 1 + i % 9
    r = d % n
    k = 1
    while r and k < n:
        r = (10 * r + d) % n
        k += 1
    assert r == 0 and int(str(d) * k) % n == 0 and gcd(10, n) == 1
    return (
        f"Prove that some positive multiple of {n} has at most {n} decimal digits, "
        f"all equal to {d}. Describe a method for finding a suitable length without writing the full number.",
        f"Consider the first {n} numbers built this way. If none works, subtract two with the same remainder.",
        f"Consider the {n} strings of lengths 1 through {n}. Unless a remainder is zero, "
        f"the pigeonhole principle forces two strings to share one of the {n - 1} nonzero remainders. "
        f"Subtract the shorter number "
        f"from the longer. Matching digits cancel, leaving a shorter run of {d}s followed by zeros, "
        f"divisible by {n}. Since {n} is coprime to 10, removing those zeros preserves "
        f"divisibility. To find a length, start with remainder 0. Appending {d} multiplies "
        f"the number by 10 and adds {d}. Do this to the current remainder, then keep just "
        f"the new remainder modulo {n}. The discarded multiples stay divisible by {n} "
        f"after multiplication by 10. Stop at the first zero after a step. "
        f"The step count is a suitable length, and the proof guarantees at most {n} steps.",
    )


def units():
    """Yield (title, level, prerequisites, idea, common mistake, problem maker)."""
    yield (
        "A missing digit", 1, "Place value and division with remainders",
        "A long decimal number can hide a simple sum. Every place value leaves the same remainder as 1 when divided by 9, so replacing each place value by 1 preserves divisibility by 9.",
        "A leading zero would shorten the number. Check the allowed range of the digit before arguing uniqueness.",
        _digit,
    )
    yield (
        "Multiples in an interval", 1, "Integer division and counting",
        "Counting multiples from 1 to a boundary takes one division. Use two such counts to isolate an interval, even if neither endpoint is a multiple.",
        "Subtracting through the lower endpoint can remove a multiple you were asked to include.",
        _interval,
    )
    yield (
        "Parity on a number line", 1, "Even and odd numbers",
        "Replace a complicated sequence of moves by a single count of left steps. Each reversal changes the final position by two, which puts a restriction on every possible walk.",
        "A parity match alone cannot establish reachability. Build a walk with exactly the required number of moves.",
        _walk,
    )
    yield (
        "Equal groups and common divisors", 1, "Division with remainders",
        "When two supplies must split evenly, every group count is a common divisor. Euclid’s algorithm shrinks the totals while keeping precisely the same common divisors.",
        "Finding one possible split leaves open whether a larger number of groups would work.",
        _packs,
    )
    yield (
        "When cycles meet", 1, "Multiples and common factors",
        "Two repeating schedules meet whenever both have completed whole cycles. The least common multiple gives the spacing between meetings, even when the first few have passed.",
        "If the cutoff itself is a joint ring, the first ring strictly after it is a whole period later.",
        _bells,
    )
    yield (
        "Remainders of products", 1, "Expanding two brackets",
        "A small remainder can stand in for a large factor. Expanding the product shows precisely which terms vanish when you take remainders.",
        "The product of two valid remainders can exceed the divisor. Divide again to get the final remainder.",
        _product,
    )
    yield (
        "Counting divisors", 2, "Prime factorization and powers",
        "List a divisor by the exponent it takes from each prime. Unique factorization makes these independent choices a way to count every divisor exactly once.",
        "A prime can be missing entirely from a divisor. Include zero among the choices for its exponent.",
        _count,
    )
    yield (
        "Completing a square with prime factors", 2, "Prime factorization and squares",
        "Doubling all prime exponents produces a square. When an exponent is odd, one more copy of that prime repairs it. Prove each repair is necessary before multiplying them together.",
        "Multiplying by the original number always makes a square, but may waste factors.",
        _square,
    )
    yield (
        "A shared remainder", 2, "Common divisors and subtraction",
        "Subtracting two numbers with equal remainders cancels the unknown remainder. This turns a search for a divisor and a remainder into one greatest common divisor calculation.",
        "Taking the greatest common divisor of the original numbers forces a zero remainder and can miss larger answers.",
        _remainder,
    )
    yield (
        "Exactly one divisibility condition", 2, "Counting multiples and least common multiples",
        "Track how often a single integer enters your count. A common multiple belongs to both groups, so its contribution needs special care when exactly one condition must hold.",
        "Removing the overlap once still counts each common multiple once.",
        _one,
    )
    yield (
        "Which fractions terminate?", 2, "Reducing fractions and prime factorization",
        "Writing a fraction with finitely many decimal places means giving it a denominator that is a power of 10. Test when the reduced denominator can divide such a power.",
        "A prime in the original denominator can disappear when you cancel common factors.",
        _decimal,
    )
    yield (
        "The last digit of a power", 2, "Powers and remainders",
        "A multiplication needs only the previous units digit to predict the next one. Once a digit repeats, the same rule makes the entire following pattern repeat.",
        "If the exponent is a multiple of the cycle length, use the last digit in the block when counting from exponent 1.",
        _cycle,
    )
    yield (
        "Consecutive sums", 3, "Arithmetic sums and division",
        "Shifting every term of a consecutive list by one changes its sum by the length of the list. Separate this adjustable part from the fixed staircase of differences.",
        "A fractional first term cannot begin a list of consecutive integers. A nonpositive one also fails here.",
        _runs,
    )
    yield (
        "Reversing a quotient", 3, "Integer division and inequalities",
        "A quotient tells you how many full copies of the divisor fit and that one more cannot fit. Translate these facts into two bounds and check whether equality is allowed at each.",
        "Allowing one more full copy makes the quotient too large, even if the new remainder is zero.",
        _quotient,
    )
    yield (
        "Trailing zeros in a product", 3, "Counting multiples and prime factors",
        "Each trailing zero uses a pair of prime factors. Count the supply of each prime across the whole interval. Counting multiples of successive powers catches repeated copies.",
        "A multiple of 25 supplies at least two fives. Counting only multiples of 5 loses the extra copies.",
        _zeros,
    )
    yield (
        "A difference of squares", 3, "Factoring and parity",
        "The factors x − y and x + y have the same parity. When they are both even, halving both gives a smaller factor-pair problem with integer reconstruction formulas.",
        "An equal factor pair would make the smaller original number zero, outside the positive range.",
        _difference,
    )
    yield (
        "Chains of multiples", 3, "Powers and the pigeonhole principle",
        "Repeated division by a fixed base groups numbers into chains. Two different members of a chain always form a forbidden pair. Try selecting one representative per chain.",
        "Counting the chains gives an upper bound. You still need a construction that reaches it.",
        _chains,
    )
    yield (
        "Ruling out quadratic equations", 3, "Even and odd squares",
        "A square has very few possible remainders modulo 4. A coefficient that leaves remainder 1 preserves this restriction and can make an equation impossible for every integer pair.",
        "Testing small values never rules out arbitrarily large solutions. The remainder argument must cover every integer.",
        _squares,
    )
    yield (
        "Balancing coprime factors", 4, "Prime powers, greatest common divisors and least common multiples",
        "Divide out the common factor and view each remaining prime power as one indivisible block. Distributing these blocks lets you compare all pairs while enforcing coprimality.",
        "Splitting one prime power between both sides increases the common divisor beyond its prescribed value.",
        _gcd_lcm,
    )
    yield (
        "A divisor that changes with n", 4, "Difference of squares and positive divisors",
        "When the divisor contains a variable, subtract a multiple that cancels all variable terms in the dividend. This can turn infinitely many possible inputs into a finite list of divisors.",
        "A constant divisor of the leftover term only gives a candidate. Check that subtracting the shift leaves a positive input.",
        _moving,
    )
    yield (
        "Counting positive linear solutions", 4, "Remainders and arithmetic progressions",
        "A linear equation in two integers can restrict one variable to equally spaced choices. Use positivity to find the last admissible choice, then recover the other variable uniquely.",
        "If the required remainder is zero, the first positive choice is a full step above zero.",
        _stamps,
    )
    yield (
        "Splitting a unit fraction", 4, "Clearing denominators and counting divisors",
        "Clearing the fractions leaves a product and two linear terms. Completing the product turns a sum of reciprocals into a question about factor pairs of a square.",
        "The equal factor pair occurs only once. Halving the total number of divisors would mishandle it.",
        _reciprocal,
    )
    yield (
        "Prime factors of team counts", 4, "Factorials, combinations and prime factorization",
        "Count how many times a prime divides the factorials in a combination formula. Subtracting the denominator counts reveals the exact exponent without evaluating a large combination.",
        "Dividing by the team factorial alone leaves the unselected people ordered and overcounts the teams.",
        _binomial,
    )
    yield (
        "Descent with three squares", 4, "Square remainders modulo 4 and 8",
        "Sometimes the original equation hides the obstruction. If all three roots must be even, dividing them by two gives a smaller equation to which a stronger remainder test can apply.",
        "A sum of four odd squares can be divisible by 4. It matters here that there are only three squares.",
        _descent,
    )
    yield (
        "Repeated digits and the pigeonhole principle", 4, "Remainders, coprime cancellation and the pigeonhole principle",
        "Subtracting two strings of the same repeated digit leaves a shorter string followed by zeros. A collision of remainders therefore produces just the kind of multiple we seek.",
        "Deleting final zeros preserves divisibility here because the divisor shares no prime with 10. Check that condition first.",
        _repeated,
    )
