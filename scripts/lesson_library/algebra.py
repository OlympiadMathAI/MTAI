"""English algebra lessons. Each topic supplies 500 deterministic worked questions."""

from fractions import Fraction
from itertools import combinations
from math import gcd, isqrt


def _digits(i):
    """Interleave three parameters so neighboring questions use different inputs."""
    if not 0 <= i < 500:
        raise ValueError("Choose an index from 0 through 499.")
    n = (137 * i + 23) % 500
    return n % 10, n // 10 % 10, n // 100


def _pair(i):
    a, b, c = _digits(i)
    return a + 10 * (c % 2), b + 10 * (c // 2)


def _power(base, exponent):
    return str(base) + str(exponent).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))


def _reverse(i):
    a, b, c = _digits(i)
    m, offset, x = a + 2, b + 3, 4 * c + a + 2
    total = m * (x + offset)
    assert total // m - offset == x and total % m == 0
    return (
        f"I add {offset} to a number, then multiply the result by {m}. "
        f"The final value is {total}. What was the original number? Why is it unique?",
        "Which operation happened last? Undo that operation first.",
        f"Dividing {total} by {m} gives {x + offset}, the value just after the addition. "
        f"Subtracting {offset} leaves {x}. Indeed, {m} × ({x} + {offset}) = {total}. "
        "Both operations have unique inverses, so no second starting value can work.",
    )


def _squares(i):
    p, q = _pair(i)
    mid, step = 50 * (p + 2), q + 1
    a, b = mid + step, mid - step
    answer = (a - b) * (a + b)
    assert a > b > 0 and a * a - b * b == answer
    return (
        f"Evaluate {a}² − {b}² without squaring either number. Explain the shortcut.",
        "Multiply the difference of the numbers by their sum. What cancels?",
        f"Expanding (u − v)(u + v) gives u² + uv − vu − v² = u² − v². "
        f"Here the difference is {a - b} and the sum is {a + b}. "
        f"The required value is {a - b} × {a + b} = {answer}.",
    )


def _progression(i):
    a, b, c = _digits(i)
    start, step, count = a + 1, c + 2, b + 11
    end = start + step * (count - 1)
    answer = count * (start + end) // 2
    assert sum(range(start, end + 1, step)) == answer
    return (
        f"A sequence starts at {start} and increases by {step} each time, ending at {end}. "
        "Find its sum without adding the terms one by one.",
        "Write a second copy in reverse order. Add the two rows column by column.",
        f"There are ({end} − {start})/{step} = {count - 1} jumps and hence {count} terms. "
        f"In the reversed copy each term decreases by {step} as its partner increases by {step}. "
        f"Every column therefore sums to {start} + {end} = {start + end}. "
        f"We counted the sequence twice, so its sum is {count} × {start + end}/2 = {answer}.",
    )


def _eliminate(i):
    a, b, c = _digits(i)
    red, blue, k = a + 3, b + 2, c + 2
    first = 2 * red + blue
    second = 2 * k * red + (k + 1) * blue
    assert second - k * first == blue and (first - blue) == 2 * red
    return (
        f"Two red tiles and one blue tile weigh {first} g together. "
        f"Another set of {2 * k} red tiles and {k + 1} blue tiles weighs {second} g. "
        "Tiles of the same color have equal mass. Find the mass of each kind.",
        "How many copies of the first set contain exactly as many red tiles as the second set?",
        f"Taking {k} copies of the first set gives {2 * k} red and {k} blue tiles, "
        f"weighing {k * first} g. The only extra tile in the second set is blue. "
        f"It weighs {second} − {k * first} = {blue} g. The two red tiles in the first set "
        f"weigh {first} − {blue} = {2 * red} g, so a red tile weighs {red} g.",
    )


def _averages(i):
    a, b, c = _digits(i)
    m, n, low, high = a + 2, a + c + 3, b + 3, b + 10 + c
    total = m * low + n * high
    answer = Fraction(total, m + n)
    assert low < answer < high and m * (answer - low) == n * (high - answer)
    return (
        f"The first {m} entries of a list have mean {low}. Its remaining {n} entries have "
        f"mean {high}. Find the mean of all the entries as an exact number.",
        "Recover the sum of each group from its size and mean.",
        f"The first group sums to {m} × {low} = {m * low}. The rest sum to "
        f"{n} × {high} = {n * high}. Together the {m + n} entries sum to {total}. "
        f"Their mean is {total} divided by {m + n}, which equals {answer}.",
    )


_RATIOS = [(m, n) for n in range(2, 8) for m in range(1, 9) if gcd(m, n) == 1]


def _ratios(i):
    a, b, c = _digits(i)
    u, v = _RATIOS[a]
    w, t = _RATIOS[b + 10]
    unit = c + 1
    x, y, z = u * w * unit, v * w * unit, v * t * unit
    total = x + y + z
    assert x * v == y * u and y * t == z * w and total * v * w == y * (u*w + v*w + v*t)
    return (
        f"Positive numbers x, y and z satisfy x/y = {u}/{v}, y/z = {w}/{t} "
        f"and x + y + z = {total}. Find y.",
        "Choose the same number of parts for y in both fractions.",
        f"Use {v} × {w} = {v * w} parts for y. The first ratio gives {u * w} parts for x, "
        f"and the second gives {v * t} parts for z. The total of {u*w + v*w + v*t} parts "
        f"has value {total}, so each part has value {unit}. Hence y = {v * w} × {unit} = {y}.",
    )


def _minimum(i):
    p, q = _pair(i)
    r, floor = p + 2, q + 1
    constant = r * r + floor
    assert all(x*x - 2*r*x + constant == (x-r)**2 + floor for x in (0, 1, r))
    return (
        f"Find the minimum of x² − {2*r}x + {constant} for real x. Determine every x attaining it.",
        "Half the coefficient of x tells you how to turn the first two terms into a square.",
        f"Expanding (x − {r})² gives x² − {2*r}x + {r*r}. "
        f"The original expression is therefore (x − {r})² + {floor}. "
        f"The square is nonnegative for every real x, and it vanishes exactly when x = {r}. "
        f"The minimum is {floor}, attained only there.",
    )


def _rectangle(i):
    p, q = _pair(i)
    s, gap = p + 36, q + 1
    d = gap + (s - gap) % 2
    short, long = (s - d) // 2, (s + d) // 2
    area = short * long
    parity = "even" if s % 2 == 0 else "odd"
    assert area == max(x * (s - x) for x in range(1, s) if s - 2 * x >= gap)
    assert 4 * area == s*s - d*d and short > 0
    return (
        f"A rectangle has integer side lengths in centimeters and perimeter {2*s} cm. "
        f"One side must be at least {gap} cm longer than the other. Find the largest possible area.",
        "Express four times the area using the sum and difference of the sides. Which differences are possible?",
        f"Write x for the longer side and y for the shorter, in centimeters. Then x + y = {s}. "
        f"Since 4xy = (x + y)² − (x − y)², we want the smallest possible difference. "
        f"The sum and difference differ by 2y, so the difference must be {parity}. "
        f"The smallest {parity} integer at least {gap} is {d}. Solving x + y = {s} and "
        f"x − y = {d} gives x = {long} and y = {short}. Both are positive integers, "
        f"so the upper bound of {area} cm² is attained.",
    )


def _distances(i):
    a, b, c = _digits(i)
    left, right = a + 4, a + b + 12
    gap = right - left
    extra = 2 * (c - 1)
    total = gap + extra
    def distance(x):
        return abs(x - left) + abs(x - right)
    assert min(distance(x) for x in range(left - 4, right + 5)) == gap
    if extra < 0:
        end = f"The target {total} is smaller than this minimum, so there is no solution."
    elif extra == 0:
        end = f"Hence the solutions are exactly the real x with {left} ≤ x ≤ {right}."
    else:
        shift = extra // 2
        assert distance(left - shift) == distance(right + shift) == total
        units = 'unit' if shift == 1 else 'units'
        end = (f"We need {extra} extra units, so x lies {shift} {units} outside the interval. "
               f"The only possibilities are {left} − {shift} = {left-shift} and "
               f"{right} + {shift} = {right+shift}, and both work.")
    return (
        f"Find all real x satisfying |x − {left}| + |x − {right}| = {total}.",
        "Mark both fixed numbers on a line. What happens to the sum of the distances as you leave the interval?",
        f"The left side is the sum of distances from x to {left} and {right}. "
        f"Between those points, including both endpoints, this sum equals {right} − {left} = {gap}. "
        f"Outside, each unit beyond the nearer endpoint adds one unit to each distance, "
        f"so the sum increases by twice the distance to the interval. {end}",
    )


def _roots(i):
    p, q = _pair(i)
    a, b = p + 2, p + q + 2
    s, t = a + b, a * b
    roots = f"x = {a}" if a == b else f"x = {a} or x = {b}"
    assert s*s - 4*t == (a-b)**2 and a*a - s*a + t == b*b - s*b + t == 0
    return (
        f"Solve x² − {s}x + {t} = 0 over the real numbers. Explain why your list is complete.",
        "Look for two positive integers whose sum matches the magnitude of the middle coefficient and whose product is the constant.",
        f"The numbers {a} and {b} add to {s} and multiply to {t}. "
        f"Expanding (x − {a})(x − {b}) gives exactly the given quadratic. "
        f"A product of real numbers is zero exactly when at least one factor is zero. "
        f"The complete answer is {roots}.",
    )


def _domain(i):
    a, b, c = _digits(i)
    hole, second, target = a + 12, b + 1, a + c + 12
    middle, constant = hole + second, hole * second
    answer = target - second
    assert target*target - middle*target + constant == answer * (target - hole)
    if target == hole:
        end = f"But {target} is excluded by the original denominator. There is no solution."
    else:
        end = f"This differs from {hole}, so reversing the cancellation confirms the unique solution x = {target}."
    return (
        f"Find all real x for which (x² − {middle}x + {constant})/(x − {hole}) = {answer}.",
        "Note the excluded value before canceling. Which factor of the numerator matches the denominator?",
        f"The denominator requires x ≠ {hole}. The numerator factors as (x − {hole})(x − {second}) "
        f"because {hole} + {second} = {middle} and {hole} × {second} = {constant}. "
        f"Canceling on the allowed domain gives x − {second} = {answer}, so x = {target}. {end}",
    )


def _fractions(i):
    p, q = _pair(i)
    start, end = p + 1, p + q + 8
    result = Fraction(1, start) - Fraction(1, end + 1)
    assert sum(Fraction(1, k * (k + 1)) for k in range(start, end + 1)) == result
    return (
        f"For every integer k from {start} through {end}, take the fraction 1/(k(k + 1)). "
        "Find the exact sum of these fractions.",
        "Put 1/k and 1/(k + 1) over a common denominator and subtract.",
        f"Since (k + 1) − k = 1, each term is 1/k − 1/(k + 1). "
        f"The negative fraction at the end of each term except the last cancels the positive "
        f"fraction in the next term. Only 1/{start} − 1/{end + 1} remains. "
        f"Combining these fractions gives {result}.",
    )


def _geometric(i):
    a, b, c = _digits(i)
    initial, ratio, count = a + 2, c + 2, b + 4
    result = initial * (ratio**count - 1) // (ratio - 1)
    assert result == sum(initial * ratio**j for j in range(count))
    return (
        f"The first term of a sequence is {initial}. Each later term is {ratio} times the previous one. "
        f"Find the sum of the first {count} terms without listing them all.",
        "Multiply the entire sum by the common ratio. Which terms does the new sum share with the original?",
        f"Let S be the sum. Its last term is {initial} × {_power(ratio, count-1)} "
        f"because there are {count-1} multiplications. Multiplying S by {ratio} shifts each term "
        f"forward one place. Subtracting S cancels the shared terms, leaving "
        f"({ratio} − 1)S = {initial} × {_power(ratio, count)} − {initial} = {result*(ratio-1)}. "
        f"Dividing by {ratio-1} gives S = {result}.",
    )


def _cubes(i):
    p, q = _pair(i)
    x, y = p + 1, p + q + 1
    s, product = x + y, x * y
    answer = s**3 - 3 * product * s
    assert answer == x**3 + y**3 and s*s >= 4*product
    return (
        f"Two real numbers satisfy x + y = {s} and xy = {product}. "
        "Find x³ + y³ without solving for either number.",
        "Expand (x + y)³. Which two terms share a factor of xy?",
        "The expansion gives (x + y)³ = x³ + 3x²y + 3xy² + y³. "
        "The middle two terms together equal 3xy(x + y). Subtracting them gives "
        f"x³ + y³ = {s}³ − 3 × {product} × {s} = {s**3} − {3*product*s} = {answer}. "
        "Only the given sum and product enter the calculation, so every allowed pair gives this value.",
    )


def _remainder(i):
    a, b, c = _digits(i)
    first, last = a + 1, a + c + 3
    slope, offset = b + 2, a + b + c + 1
    y, z = slope * first + offset, slope * last + offset
    assert (z-y) == slope * (last-first) and z - slope*last == offset
    return (
        f"A real polynomial P satisfies P({first}) = {y} and P({last}) = {z}. "
        f"Find its remainder on division by (x − {first})(x − {last}).",
        "The remainder has degree less than two. At which inputs does the entire multiple of the divisor vanish?",
        f"Write P(x) = (x − {first})(x − {last})Q(x) + mx + b. "
        f"At both given inputs the product vanishes, leaving {first} × m + b = {y} "
        f"and {last} × m + b = {z}. Subtraction yields {last-first} × m = {z-y}, so "
        f"m = {slope}. Substitution gives b = {y} − {first} × {slope} = {offset}. "
        f"The unique remainder is {slope}x + {offset}.",
    )


def _quartic(i):
    a, b, c = _digits(i)
    shift, r, s = a + 1, b + 1, b + c + 2
    u, v = r*r, s*s
    roots = [shift-s, shift-r, shift+r, shift+s]
    assert len(set(roots)) == 4
    assert all((x-shift)**4 - (u+v)*(x-shift)**2 + u*v == 0 for x in roots)
    return (
        f"Find all real roots of (x − {shift})⁴ − {u+v}(x − {shift})² + {u*v} = 0.",
        "Treat the repeated square as a single variable. After factoring, reverse the substitution.",
        f"Put t = (x − {shift})². The equation becomes t² − {u+v}t + {u*v} = 0. "
        f"Since {u} + {v} = {u+v} and {u} × {v} = {u*v}, this is (t − {u})(t − {v}) = 0. "
        f"Thus x − {shift} equals ±{r} or ±{s}. Each choice produces one of the two required squares. "
        f"Adding {shift} gives precisely the four roots {roots[0]}, {roots[1]}, {roots[2]} and {roots[3]}.",
    )


def _reciprocal(i):
    p, q = _pair(i)
    a, b = p + 2, q + 2
    x = Fraction(b, a)
    bound = 2 * a * b
    assert x > 0 and a*a*x + b*b/x == bound
    assert all(a*a*t + Fraction(b*b, t) - bound == Fraction((a*t-b)**2, t) for t in (1, 2, 3))
    return (
        f"For x positive, find the least possible value of {a*a}x + {b*b}/x. When is it attained?",
        "Put the expression over a common denominator. What middle term would complete a square in the numerator?",
        f"Combining the terms gives ({a*a}x² + {b*b})/x. "
        f"Since ({a}x − {b})² = {a*a}x² − {bound}x + {b*b}, "
        f"the expression equals {bound} + ({a}x − {b})²/x. "
        f"The last term is nonnegative because x is positive. It vanishes exactly when {a}x = {b}, "
        f"so the minimum is {bound}, attained at x = {x}.",
    )


def _weighted(i):
    a, b, c = _digits(i)
    m, n, total = a + 2, a + c + 3, b + 11
    x, y = Fraction(m * total, m+n), Fraction(n * total, m+n)
    answer = Fraction(total*total, m+n)
    assert x + y == total and n*x == m*y and x*x/m + y*y/n == answer
    assert all((m+n)*(n*u*u + m*v*v) - m*n*(u+v)**2 == (n*u-m*v)**2
               for u, v in ((0, 1), (1, 0), (1, 1)))
    return (
        f"Real numbers x and y have sum {total}. Minimize x²/{m} + y²/{n} "
        "and find every ordered pair giving the minimum.",
        "Multiply the expression by the sum of its denominators. Subtract (x + y)² and look for a square.",
        f"Call the expression S. Expanding gives {m+n}S − (x + y)² = "
        f"({n}x − {m}y)²/{m*n}. The right side is nonnegative, so S ≥ {total}²/{m+n} = {answer}. "
        f"Equality requires {n}x = {m}y. Substituting y = {total} − x gives "
        f"{m+n}x = {m*total}. The pair ({x}, {y}) satisfies both equations and "
        f"attains the minimum {answer}. No other pair can do so.",
    )


def _affine(i):
    a, b, c = _digits(i)
    start, ratio, index = a + 1, c + 2, b + 4
    shift = a + b + 2
    increment = (ratio - 1) * shift
    value = (start + shift) * ratio**(index - 1) - shift
    observed = start
    for _ in range(index - 1):
        observed = ratio * observed + increment
    assert value == observed
    return (
        f"A sequence starts with term 1 equal to {start}. Multiply each term by {ratio} "
        f"and add {increment} to get the next. Find term {index} without computing every earlier term.",
        "Add the same constant to every term. Can the new sequence have a constant multiplication factor?",
        f"If u is followed by v, then v = {ratio}u + {increment}. "
        f"To get v + h = {ratio}(u + h), we need ({ratio} − 1)h = {increment}, so h = {shift}. "
        f"After adding {shift}, the first term becomes {start+shift} and each new term is "
        f"{ratio} times the previous one. There are {index-1} steps to term {index}. "
        f"Removing the shift gives {start+shift} × {_power(ratio,index-1)} − {shift} = {value}.",
    )


def _radical(i):
    a, b, c = _digits(i)
    offset, root, other = a + 1, b + 6, c + 1
    if (a + b + c) % 2:
        root, other = other, root
    coef = root - other
    const = root * other
    sign = '+' if coef > 0 else '−'
    factor = '' if abs(coef) == 1 else str(abs(coef))
    radicand = f"{const} {sign} {factor}(x − {offset})"
    right = f"{const} {sign} {factor}t"
    assert const + coef * root == root**2 and const - coef * other == other**2
    assert root > 0 and -other < 0
    return (
        f"Solve √({radicand}) = x − {offset} over the real numbers.",
        "A square root cannot be negative. Record the sign of the right side before squaring.",
        f"Put t = x − {offset}. The equation forces t ≥ 0. Squaring gives "
        f"t² = {right}. Moving everything to the left and factoring gives "
        f"(t − {root})(t + {other}) = 0 because {root} × {other} = {const} and "
        f"{root} − {other} = {coef}. The negative root fails the sign condition. "
        f"At t = {root} the radicand is {root*root}, whose square root is {root}. "
        f"The only solution is x = {root} + {offset} = {root+offset}.",
    )


def _conjugates(i):
    a, b, c = _digits(i)
    m, r, n = a + 7, b + 1, c + 2
    d = m*m - r
    multiplier = '' if r == 1 else str(r)
    sums = [2, 2*m]
    while len(sums) <= n:
        sums.append(2*m*sums[-1] - r*sums[-2])
    # Compute (m + √d)^n exactly as x + y√d and bound its floor independently.
    x, y = 1, 0
    for _ in range(n):
        x, y = m*x + d*y, x + m*y
    answer = sums[-1] - 1
    assert (m-1)**2 < d < m*m and x + isqrt(d*y*y) == answer
    assert x*x - d*y*y == r**n
    return (
        f"Find the greatest integer no larger than {_power(f'({m} + √{d})', n)}. Avoid decimal approximations.",
        "Pair the base with its conjugate. How large is the conjugate, and how can you compute sums of powers?",
        f"Let u = {m} + √{d} and v = {m} − √{d}. Since {m-1}² < {d} < {m}², "
        f"we have 0 < v < 1. Also u + v = {2*m} and uv = {r}. Let S(k) denote the sum "
        f"of their kth powers. For k ≥ 2, expanding (u + v)S(k − 1) introduces two extra "
        f"terms whose sum is uvS(k − 2). Thus S(k) = {2*m}S(k − 1) − {multiplier}S(k − 2). "
        f"Starting at k = 0, the successive sums are {', '.join(map(str, sums))}. "
        f"Subtracting {_power('v',n)}, strictly between 0 and 1, from {sums[-1]} "
        f"puts {_power('u',n)} strictly between {answer} and {sums[-1]}. The answer is {answer}.",
    )


def _functional(i):
    a, b, c = _digits(i)
    initial, k, target = a + 2, c + 2, b + 8
    offset = b + 1

    def value(t):
        return initial*t + offset*(t-1) + k*t*(t-1)//2

    answer = value(target)
    assert value(1) == initial
    assert all(value(x+y) == value(x) + value(y) + k*x*y + offset
               for x in range(1, target) for y in range(1, target-x+1))
    return (
        f"A real-valued function on the positive integers satisfies f(1) = {initial} and "
        f"f(m + n) = f(m) + f(n) + {k}mn + {offset} for every positive m and n. "
        f"Determine f({target}) and prove that the conditions are consistent.",
        "Set one input equal to 1. Sum the resulting differences and check your formula for two arbitrary inputs.",
        f"With n = 1 we get f(m + 1) − f(m) = {initial+offset} + {k}m. Summing from m = 1 "
        f"through t − 1 gives f(t) = {initial} + {initial+offset}(t − 1) + {k} × t(t − 1)/2, "
        f"using the sum of the first t − 1 integers. This also gives f(1) = {initial}. "
        f"In f(m + n) − f(m) − f(n), the linear terms cancel, the constants leave {offset}, "
        f"and the squares contribute {k} × ((m + n)² − m² − n²)/2 = {k}mn. "
        f"The formula therefore works for every pair and forces f({target}) = {answer}.",
    )


def _rational_bound(i):
    p, q = _pair(i)
    t, bound = p + 2, q + 2
    m, b = 2*t*bound, (t*t-1)*bound
    assert all(bound*(x*x+1) - (m*x-b) == bound*(x-t)**2 for x in (0, 1, t))
    assert m*t-b == bound*(t*t+1) and m*m + b*b == (2*bound+b)**2
    return (
        f"Determine the maximum of ({m}x − {b})/(x² + 1) for real x and find the equality case.",
        "Call a possible upper bound M. Clear the positive denominator and try to make the resulting quadratic in x a perfect square times a constant.",
        f"The fraction is positive at x = {b+1}, so any upper bound M is positive. "
        f"Since x² + 1 is positive, we need M(x² + 1) − ({m}x − {b}) ≥ 0. To write this as "
        f"M(x − t)², match coefficients to get 2Mt = {m} and Mt² = M + {b}. "
        f"Eliminating t gives 4M(M + {b}) = {m}². Completing the square yields "
        f"(2M + {b})² = {m}² + {b}² = {2*bound+b}², giving M = {bound} and t = {t}. "
        f"Indeed, {bound} minus the original fraction equals {bound}(x − {t})²/(x² + 1), "
        f"which is nonnegative and vanishes only at x = {t}. Thus {bound} is the maximum.",
    )


_WEIGHTS = tuple(combinations(range(2, 18), 3))


def _three_terms(i):
    a, b, c = _digits(i)
    u, v, w = _WEIGHTS[a + 10*b + 100*c]
    t = u*v*w
    x, y, z = v*w, u*w, u*v
    assert x*y*z == t*t and u*x == v*y == w*z == t
    assert 2*(u**3 + v**3 + w**3 - 3*u*v*w) == (u+v+w)*((u-v)**2+(v-w)**2+(w-u)**2)
    return (
        f"Positive real numbers x, y and z satisfy xyz = {t*t}. "
        f"Minimize {u}x + {v}y + {w}z and give every minimizing triple.",
        "The three summands have a fixed product. Take their positive cube roots and factor a sum of cubes minus three times a product.",
        f"Let a³ = {u}x, b³ = {v}y and c³ = {w}z with positive a, b and c. "
        f"Then (abc)³ = {t} × {t*t} = {t}³, so abc = {t}. "
        "Expanding shows that 2(a³ + b³ + c³ − 3abc) equals "
        "(a + b + c)((a − b)² + (b − c)² + (c − a)²). This is nonnegative, "
        f"so the sum is at least 3abc = {3*t}. Equality requires a = b = c because "
        f"the first factor is positive. Thus {u}x = {v}y = {w}z = {t}, forcing "
        f"(x, y, z) = ({x}, {y}, {z}). Its product is {t*t}, so it attains the minimum.",
    )


def _transform(i):
    a, b, c = _digits(i)
    start, index, k = a + 2, b + 4, c + 2
    factor = Fraction(k-1, k+1)
    ratio = Fraction(start-1, start+1) * factor**(index-1)
    answer = (1 + ratio) / (1 - ratio)
    observed = Fraction(start)
    for _ in range(index - 1):
        observed = (k*observed + 1) / (observed + k)
    assert 0 < ratio < 1 and observed == answer
    return (
        f"Term 1 is {start}. After any term x, the next term is ({k}x + 1)/(x + {k}). "
        f"Find term {index} as a reduced fraction without computing every preceding term.",
        "The rule leaves 1 and −1 fixed. Compare the next term minus 1 with the next term plus 1.",
        f"The first term is positive, and the rule preserves positivity. Thus every term is positive. "
        f"If y follows x, subtract and add 1 to get y − 1 = ({k} − 1)(x − 1)/(x + {k}) "
        f"and y + 1 = ({k} + 1)(x + 1)/(x + {k}). Thus R(x) = (x − 1)/(x + 1) "
        f"satisfies R(y) = ({factor})R(x). At term {index} the ratio is "
        f"r = ({Fraction(start-1, start+1)}) × {_power(f'({factor})', index-1)} = {ratio}. "
        f"Since r is less than 1, solving r = (x − 1)/(x + 1) gives x = (1 + r)/(1 − r) = {answer}.",
    )


def units():
    """Yield each lesson's reading material and worked question builder in study order."""
    yield (
        "Undoing a chain of operations", 1, "Whole numbers and division",
        "A machine can hide its input by adding and then multiplying. Trace one output back "
        "through the machine. At each stage, ask which single operation produced the current number.",
        "Subtracting the original addition from the final output ignores that the machine "
        "multiplied that addition too.", _reverse,
    )
    yield (
        "A shortcut for two squares", 1, "Expanding brackets",
        "Two squares can each be awkward to calculate. Their difference is often easier because "
        "the sum of their bases may be a round number. Try expanding a sum times a difference.",
        "Squaring the difference introduces a cross term. For example, 5² − 3² = 16 "
        "while (5 − 3)² = 4.", _squares,
    )
    yield (
        "Adding a sequence in reverse", 1, "Counting equal steps",
        "In a list with a constant step, the first and last terms have the same sum as the "
        "second and next-to-last. Pair two full copies to make the method work for odd lengths too.",
        "The number of jumps is one less than the number of terms. Include the starting term.",
        _progression,
    )
    yield (
        "Canceling a shared quantity", 1, "Multiplication and subtraction",
        "Two groups may be hard to compare because both colors occur in different amounts. "
        "Make equal numbers of one color, then subtract to remove its contribution.",
        "When you copy a group, every item and the total mass must be multiplied by the same factor.",
        _eliminate,
    )
    yield (
        "Rebuilding a mean from totals", 1, "The arithmetic mean and fractions",
        "A mean describes what each entry would be if a total were shared equally. "
        "To combine groups, recover the totals before sharing the sum across all entries.",
        "Averaging two group means gives each group equal influence even when one contains more entries.",
        _averages,
    )
    yield (
        "Joining two ratios", 1, "Equivalent fractions",
        "Imagine each amount as a stack of equal blocks. Two ratios can use different block sizes. "
        "Rescale both until they assign the same number of blocks to the shared amount.",
        "The middle variable must represent one quantity in both ratios. Simply reading off three "
        "numbers from the two fractions can assign it two different values.", _ratios,
    )

    yield (
        "The lowest value of a quadratic", 2, "Expanding (x − a)²",
        "A square of a real number has a known least value. Match the first two terms of a "
        "quadratic to a square, then use the remaining constant to locate the lowest point.",
        "When inserting a missing square term, compensate for it so the expression keeps its original value.",
        _minimum,
    )
    yield (
        "An integer rectangle with a required gap", 2, "Perimeter, parity and square identities",
        "For a fixed sum, a smaller gap between the two sides gives a larger product. "
        "The sum and difference together determine both sides, so check which gaps give integers.",
        "An allowed gap may give sides ending in half a centimeter. Check the parity of the gap "
        "against the sum of the sides.", _rectangle,
    )
    yield (
        "Distances on a line", 2, "Absolute value as distance",
        "An expression such as |x − a| measures how far x lies from a. "
        "Draw the fixed points, move x across them and ask which distances grow together.",
        "The whole interval between two points can solve a single equation. Testing just the "
        "endpoints can miss infinitely many solutions.", _distances,
    )
    yield (
        "Factoring by sum and product", 2, "Expanding two linear factors",
        "Expanding (x − a)(x − b) gives x² − (a + b)x + ab. Match the opposite of the "
        "linear coefficient to a + b and the constant to ab.",
        "Repeated factors give a single distinct root. Count different values of x only once.", _roots,
    )
    yield (
        "A missing point after cancellation", 2, "Factoring a quadratic",
        "A denominator removes inputs from the domain before any simplification. Make a note of "
        "them, simplify where division is allowed, then test every candidate against that note.",
        "A canceled factor can still make the original fraction undefined. Even 0/0 has no defined value.",
        _domain,
    )
    yield (
        "Fractions that cancel in a chain", 2, "Adding and subtracting fractions",
        "Neighboring denominators suggest writing a term as a difference. Write out the first "
        "two such differences and the final one to see what will survive in the full sum.",
        "The negative fraction in the final term can have a denominator one higher than the last index.",
        _fractions,
    )
    yield (
        "A sum that shifts when multiplied", 2, "Powers and multiplication",
        "Multiplying a geometric sequence by its common ratio shifts every term into the next position. "
        "Subtract the two sums so only the two unmatched terms remain.",
        "The first term already counts as one term. Reaching the nth term requires n − 1 multiplications.",
        _geometric,
    )

    yield (
        "The sum of two cubes", 3, "Expanding a cube",
        "If the data treat two variables symmetrically, look for a calculation that preserves "
        "that symmetry. Express the requested quantity using only their sum and product.",
        "Cubing a sum also produces mixed terms. Their coefficients come from three choices "
        "of which bracket contributes the different variable.", _cubes,
    )
    yield (
        "A polynomial remainder from two values", 3, "Polynomial division and linear equations",
        "At a root of the divisor, the multiple of that divisor disappears. Two distinct roots "
        "give exactly enough information to reconstruct a remainder of degree at most one.",
        "A quadratic divisor allows a linear remainder. Assuming the remainder is constant "
        "can discard information from one of the given values.", _remainder,
    )
    yield (
        "A quadratic hidden in a fourth power", 3, "Factoring and square roots",
        "A fourth power is the square of a square. If the same shifted square appears throughout, "
        "give it a name and solve for it before returning to the original variable.",
        "A positive square has two possible real bases. Include both signs before undoing the shift.",
        _quartic,
    )
    yield (
        "Balancing a number and its reciprocal", 3, "Positive fractions and completing the square",
        "As a positive number grows, its reciprocal shrinks. Seek a sharp lower bound by writing "
        "the difference from a proposed minimum as a square over a positive denominator.",
        "Dropping a nonnegative term gives a lower bound. You must also exhibit an allowed input "
        "where that term vanishes.", _reciprocal,
    )
    yield (
        "Sharing a sum between unequal weights", 3, "Squaring a sum and clearing denominators",
        "For equal weights, splitting a total evenly often minimizes a sum of squares. With "
        "different denominators, compare the expression to the square of the total and locate "
        "the square that measures how far the split is from the minimizing ratio.",
        "Equal x and y need not minimize a weighted expression. Read the equality condition "
        "from the square left over after subtraction.", _weighted,
    )
    yield (
        "Shifting a recursive sequence", 3, "Geometric sequences and linear equations",
        "Adding a constant at every step spoils a simple geometric pattern. Try shifting every "
        "term by a carefully chosen amount so the new rule is multiplication alone.",
        "The shifted sequence has a different starting term. Reverse the shift after computing the "
        "required term.", _affine,
    )
    yield (
        "Which roots survive squaring?", 3, "Principal square roots and quadratic equations",
        "The principal square root is always nonnegative. Keep this information when you square "
        "both sides, then check prospective solutions in the original equation.",
        "Opposite numbers have the same square. A value that solves the squared equation may "
        "give a negative right side in the original one.", _radical,
    )

    yield (
        "Locating a power between integers", 4, "Conjugates, powers and inequalities",
        "Pair a large irrational number with a small positive conjugate. A recurrence can make "
        "the sum of their powers an exact integer, while the smaller power controls the gap.",
        "An integer minus a tiny positive quantity lies strictly below that integer. Rounding "
        "to the nearest integer can give the wrong floor.", _conjugates,
    )
    yield (
        "A function determined by its differences", 4, "Arithmetic sums and substitution",
        "A rule for two arbitrary inputs often hides a simpler rule for consecutive inputs. "
        "Derive the only possible formula from those consecutive values, then prove it works in full.",
        "The special case with one input fixed gives a necessary condition. Checking all pairs "
        "is essential to prove the original conditions can hold.", _functional,
    )
    yield (
        "A sharp bound for a fraction", 4, "Comparing quadratic coefficients",
        "Call the unknown maximum M. If the denominator stays positive, an upper bound becomes "
        "a quadratic inequality. Seek a square that vanishes at the maximizing input.",
        "A candidate obtained by matching coefficients still needs a proof of the bound for "
        "every real input and an example giving equality.", _rational_bound,
    )
    yield (
        "Three terms with a fixed product", 4, "Cube roots and expanding products",
        "For three positive terms with a fixed product, try making the terms equal. "
        "To prove this minimizes their sum, take cube roots and express the excess as a "
        "positive factor times a sum of squares.",
        "The weighted terms are the quantities to equalize. Check that the corresponding "
        "variables actually have the required product.", _three_terms,
    )
    yield (
        "Turning a fractional rule into multiplication", 4, "Fractions and geometric sequences",
        "A fixed point stays unchanged by a rule. If a fractional rule has two fixed points, "
        "subtract each one from the output. The ratio of the resulting expressions may cancel "
        "the shared denominator and reveal a geometric sequence.",
        "The ratio belongs to a transformed sequence. Invert the transformation and check that "
        "the final division is defined.", _transform,
    )
