"""Finite combinatorics proofs for Proof 002.

Each authoring function returns a statement, its proof and the numerical
certificate used in the proof. A second calculation checks the certificate
against the finite objects in the question. Canonical text checks bind every
statement and deduction to that calculation. The checkers do not grade prose
written by a model.
"""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from math import comb, factorial, gcd
from typing import Callable, NamedTuple


class _Proof(NamedTuple):
    problem: str
    steps: list[str]
    certificate: tuple


def _require(condition: bool) -> None:
    if not condition:
        raise ValueError("Invalid combinatorics proof or certificate")


def _numbers(values) -> str:
    return ", ".join(map(str, values))


def _quantity(n, noun):
    return f"{n} {noun}" + ("" if n == 1 else "s")


# Level 2. Cutting a path at a specified vertex.
def _detour(w, h, x, y):
    total = comb(w + h, w)
    left = comb(x + y, x)
    right = comb(w + h - x - y, w - x)
    hit = left * right
    answer = total - hit
    return _Proof(
        f"A path starts at (0,0) and ends at ({w},{h}). Each move adds either "
        f"(1,0) or (0,1). How many such paths avoid ({x},{y})? Prove your count.",
        [
            f"First allow every vertex. Each path has {w} horizontal moves and "
            f"{h} vertical moves. Choosing the positions of the horizontal moves "
            f"among the {w+h} steps fixes all the other moves, so there are "
            f"C({w+h},{w}) = {total} paths, where C denotes a binomial coefficient.",
            f"At each move the sum of the coordinates increases by one. Hence a path "
            f"visiting ({x},{y}) does so exactly once, immediately after step {x+y}. "
            f"Cutting there gives a unique initial path and a unique remaining path.",
            f"The first part needs {_quantity(x, 'horizontal move')} in {x+y} steps, giving "
            f"C({x+y},{x}) = {left} choices. The second needs {w-x} in "
            f"{w+h-x-y} steps, giving C({w+h-x-y},{w-x}) = {right}.",
            f"Every pair of these parts joins at the specified vertex and reaches "
            f"the required endpoint. Thus exactly {left} times {right} = {hit} paths "
            f"are forbidden. The remaining {total} - {hit} = {answer} paths avoid it.",
        ],
        (total, left, right, hit, answer),
    )


def _detour_check(w, h, x, y):
    # Propagate path counts through the grid, with a second state for a visit.
    grid = {(0, 0): (1, 0)}
    for i, j in product(range(w + 1), range(h + 1)):
        if i == j == 0:
            continue
        a, b = grid.get((i - 1, j), (0, 0))
        c, d = grid.get((i, j - 1), (0, 0))
        grid[i, j] = (0, a + c) if (i, j) == (x, y) else (a + c, b + d)
    allowed, hit = grid[w, h]
    return allowed + hit, grid[x, y][1], sum(grid[w - x, h - y]), hit, allowed


# Level 2. A reversible compression.
def _spacing(n, k, gap):
    shift = (k - 1) * gap
    m = n - shift
    count = comb(m, k)
    return _Proof(
        f"A row has {n} numbered seats. Choose {k} seats with at least "
        f"{_quantity(gap, 'empty seat')} between consecutive chosen seats. There is no restriction "
        "at the ends. Determine the number of choices and prove it.",
        [
            f"Write the chosen positions in increasing order as x_1 through x_{k}. "
            f"Each difference x_(i+1) - x_i is at least {gap+1}, since only the "
            "positions strictly between the two seats count as empty seats.",
            f"Set g = {gap} and y_i = x_i - g(i-1). Now y_1 is at least 1 and each successive "
            f"difference is at least {gap+1} - {gap} = 1. The last value is at most "
            f"{n} - {shift} = {m}. Thus the y values form a set of {k} distinct "
            f"integers from 1 through {m}.",
            "Conversely, sort any such set increasingly and put x_i = y_i + g(i-1). "
            f"The first position stays positive and the last is at most {m} + {shift} "
            f"= {n}. Each difference grows by {gap}, leaving at least "
            f"{_quantity(gap, 'empty place')} between successive positions.",
            f"The two rules undo each other index by index. Since the sorting order "
            f"is unique, we count each choice once. The answer is the binomial "
            f"coefficient C({m},{k}) = {count}.",
        ],
        (shift, m, count),
    )


def _spacing_check(n, k, gap):
    shifts = tuple(range(0, k * gap, gap))
    images = set()
    for seats in combinations(range(1, n + 1), k):
        if all(b - a > gap for a, b in zip(seats, seats[1:])):
            compressed = tuple(x - s for x, s in zip(seats, shifts))
            _require(compressed not in images)
            images.add(compressed)
    last = max(images)[-1]
    _require(images == set(combinations(range(1, last + 1), k)))
    return shifts[-1], last, len(images)


# Level 2. A sharp guarantee requires both an upper bound and a witness.
def _pairs(colors, need):
    p = need - 1
    first, second = colors + 2 * p, 2 * colors + p
    if p <= colors:
        witness = (3,) * p + (1,) * (colors - p)
        allocation = (
            f"select {_quantity(p, 'color')}, take three balls of each selected "
            "color and one of each remaining color"
        )
    else:
        witness = (4,) * (p - colors) + (3,) * (2 * colors - p)
        allocation = (
            f"select {_quantity(p-colors, 'color')}, take all four balls of "
            "each selected color and three of each remaining color"
        )
    limit = min(first, second)
    return _Proof(
        f"A bag contains four balls of each of {colors} colors. Balls are drawn "
        f"without replacement. What is the least number of draws guaranteeing "
        f"{need} disjoint pairs of matching colors? Different pairs may have the "
        "same color. Prove minimality.",
        [
            "For a color drawn x times, write r = floor(x/2). Pairing its balls "
            "arbitrarily until at most one remains gives exactly r pairs, and each "
            "pair consumes two balls. Summing r over colors therefore gives the "
            "maximum possible number P of disjoint matching pairs.",
            "We have x <= 2r + 1. Also x <= r + 2, since the unpaired ball and "
            "one ball from each pair together number ceil(x/2), at most two for x <= 4.",
            f"If the guarantee fails then P <= {p}. Summing the two bounds separately "
            f"gives at most 2 times {p} + {colors} = {first} draws and at most "
            f"{p} + 2 times {colors} = {second} draws. The tighter limit is {limit}.",
            f"To attain that limit, {allocation}. This uses {sum(witness)} balls. "
            "A group of three gives one pair, a group of four gives two, and a "
            f"singleton gives none. Thus P = {p}. Any shorter draw can be a prefix of this "
            f"one, so the least sufficient number is {limit+1}.",
        ],
        (first, second, witness, limit + 1),
    )


def _pairs_check(colors, need):
    # All achievable (draws, maximum pairs) states, keeping a witness for each.
    states = {(0, 0): ()}
    for _ in range(colors):
        states = {
            (draws + x, pairs + r): (x,) + counts
            for (draws, pairs), counts in states.items()
            for x, r in enumerate((0, 0, 1, 1, 2))
        }
    a = max(d - 2 * p for d, p in states) + 2 * (need - 1)
    b = max(d - p for d, p in states) + need - 1
    bad = max((d, p) for d, p in states if p < need)
    _require(bad[0] < 4 * colors and bad[1] == need - 1)
    return a, b, tuple(sorted(states[bad], reverse=True)), bad[0] + 1


# Level 3. Two independent choices encode a word.
def _runs(n, k, r):
    zero = n - k
    cuts = comb(k - 1, r - 1)
    slots = comb(zero + 1, r)
    return _Proof(
        f"Find the number of binary strings of length {n} with exactly {k} ones "
        f"and exactly {r} maximal consecutive blocks of ones. Prove your formula. "
        "A block can contain a single digit.",
        [
            f"First erase the {zero} zeros but remember where one block of ones "
            f"ends and the next begins. The resulting row of {k} ones has {k-1} "
            f"internal gaps. Marking {r-1} of them specifies the {r} block lengths "
            "in left-to-right order.",
            f"Every length is positive since the cuts are distinct and internal. "
            f"Conversely the successive partial sums of any such lengths, excluding "
            f"the full sum, recover the cuts. Hence there are C({k-1},{r-1}) = "
            f"{cuts} length lists, using C for binomial coefficients.",
            f"Line up the {zero} zeros. There are {zero+1} slots, including the two "
            f"outside slots. Choose {r} distinct slots in C({zero+1},{r}) = {slots} "
            "ways and put the blocks into them in order. A zero separates any two "
            "used slots, so no blocks merge.",
            "In a finished string, the number of preceding zeros identifies each "
            "block's slot, and counting its ones gives its length. This recovers "
            f"both choices uniquely. They were independent, so the count is "
            f"{cuts} times {slots} = {cuts*slots}.",
        ],
        (cuts, slots, cuts * slots),
    )


def _runs_check(n, k, r):
    lengths, slots, words = set(), set(), 0
    for ones in combinations(range(n), k):
        positions = Counter(x - i for i, x in enumerate(ones))
        if len(positions) == r:
            words += 1
            lengths.add(tuple(positions.values()))
            slots.add(tuple(positions))
    return len(lengths), len(slots), words


# Level 3. Induction with two base cases.
def _tiles(n, a, b):
    counts = [1, a]
    for _ in range(2, n + 1):
        counts.append(a * counts[-1] + b * counts[-2])
    return _Proof(
        f"A strip of {n} unit cells is tiled with pieces of length one or two. "
        f"The numbers of available colors for short and long pieces are {a} and {b}, respectively. "
        "Colors may repeat. Count the colored tilings and prove the result. "
        "The left and right ends are distinguished.",
        [
            "Let T(j) count tilings of j cells. The empty strip has exactly one "
            f"tiling, so T(0) = 1. One cell can hold only a short piece, giving "
            f"T(1) = {a}. These are the two starting values.",
            "For j >= 2, assume the counts for shorter strips are correct. Every "
            "tiling has a unique piece covering the leftmost cell. If it is short, "
            f"removing it leaves j-1 cells. Its color contributes a factor of {a} "
            "independently of the remaining tiling.",
            "If the first piece is long, it covers the first two cells and its "
            f"color contributes a factor of {b}. Any tiling of the remaining j-2 cells fits, even "
            "when none remain. In either case reattaching the colored piece reverses "
            "the removal. The two cases are disjoint and exhaustive.",
            f"Thus T(j) = {a} T(j-1) + {b} T(j-2), proving the rule by induction. "
            f"Starting at j = 0 and ending at j = {n}, it gives {_numbers(counts)}. "
            f"Hence there are {counts[-1]} colored tilings.",
        ],
        tuple(counts),
    )


def _tiles_check(n, a, b):
    # Choose the positions of all long tiles in the ordered list of tiles.
    return tuple(
        sum(comb(j - d, d) * a ** (j - 2 * d) * b**d for d in range(j // 2 + 1))
        for j in range(n + 1)
    )


# Level 3. Removing a specified symbol from a cycle.
def _fixed(n, k):
    m = n - k
    choose = comb(n, k)
    d = [1, 0]
    for j in range(2, m + 1):
        d.append((j - 1) * (d[-2] + d[-1]))
    return _Proof(
        f"How many permutations of the integers 1 through {n} have exactly {k} "
        f"fixed {'point' if k == 1 else 'points'}? Prove your count, including any recurrence you use.",
        [
            f"Choose the full set of fixed points in C({n},{k}) = {choose} ways. "
            f"Their images are already used, so the remaining {m} symbols must "
            "permute among themselves without fixed points. Conversely any such "
            "permutation extends uniquely by fixing the chosen symbols.",
            "Let D(j) count fixed-point-free permutations on j symbols. There is "
            "one empty permutation and the only permutation on one symbol fixes it. "
            "Thus D(0) = 1 and D(1) = 0.",
            "For j >= 2 fix a symbol a. Its image b has j-1 choices. If b maps "
            "back to a, remove this two-cycle. The remaining permutation has "
            "D(j-2) possibilities, each reversible by restoring the cycle.",
            "Otherwise the cycle containing a has length at least three. Deleting "
            "a joins its predecessor to b and leaves no fixed point. Any of the "
            "D(j-1) smaller permutations works, since inserting a just before b "
            "in its cycle restores a cycle of length at least three.",
            f"The cases give D(j) = (j-1)(D(j-2) + D(j-1)). For j from 0 to "
            f"{m} we obtain {_numbers(d)}. Thus the count is {choose} times "
            f"{d[-1]} = {choose*d[-1]}.",
        ],
        (choose, tuple(d), choose * d[-1]),
    )


@lru_cache(maxsize=None)
def _fixed_histogram(n):
    # Fill the image of each symbol, tracking used images and fixed points.
    states = Counter({(0, 0): 1})
    for i in range(n):
        more = Counter()
        for (mask, fixed), ways in states.items():
            for j in range(n):
                if not mask & (1 << j):
                    more[mask | (1 << j), fixed + (i == j)] += ways
        states = more
    return tuple(states[(1 << n) - 1, k] for k in range(n + 1))


def _fixed_check(n, k):
    subsets = sum(1 for _ in combinations(range(n), k))
    return subsets, tuple(_fixed_histogram(j)[0] for j in range(n - k + 1)), _fixed_histogram(n)[k]


# Level 4. Inclusion-exclusion with a verified bound on the overlap order.
def _capacity(n, cap, total):
    threshold = cap + 1
    counts = tuple(comb(total - j * threshold + n - 1, n - 1) for j in range(3))
    both = comb(n, 2)
    bad = n * counts[1]
    restore = both * counts[2]
    result = counts[0] - bad + restore
    return _Proof(
        f"Distribute {total} identical counters among {n} labeled boxes. A box "
        f"may be empty and can hold at most {cap} counters. How many distributions "
        "are there? Give a proof that accounts for overlaps.",
        [
            f"Ignore capacities for the moment. Encode t counters in {n} boxes by "
            f"t dots and {n-1} separators, with each group of dots giving a box size. "
            "Consecutive separators and separators at either end allow empty boxes. "
            f"Choosing separator positions gives C(t+{n-1},{n-1}) distributions, "
            f"where C denotes a binomial coefficient. For t = {total} this is {counts[0]}.",
            f"A box violates its capacity if it holds at least {threshold}. For one "
            f"specified violation, remove {threshold} counters there. This is reversible "
            f"by putting them back, leaving {counts[1]} unrestricted distributions "
            f"of {total-threshold} counters. Subtracting over all boxes removes {bad}.",
            "For each pair of specified violations the same removal leaves "
            f"{_quantity(total-2*threshold, 'counter')}, giving a count of {counts[2]}. Add back "
            f"C({n},2) times this number, or {both} times {counts[2]} = {restore}.",
            f"Three violations would need at least {3*threshold} counters, more "
            f"than {total}. A single violation therefore has weight 1 - 1 = 0 "
            "and a double violation has weight 1 - 2 + 1 = 0. Every valid allocation "
            f"retains weight one. The answer is {counts[0]} - {bad} + {restore} = {result}.",
        ],
        (counts, both, bad, restore, result),
    )


def _capacity_check(n, cap, total):
    # Direct convolution by box. Track all violating boxes as a bit mask.
    states = Counter({(0, 0): 1})
    for i in range(n):
        more = Counter()
        for (used, mask), ways in states.items():
            for x in range(total - used + 1):
                more[used + x, mask | ((x > cap) << i)] += ways
        states = more
    end = {mask: w for (t, mask), w in states.items() if t == total}
    _require(all(mask.bit_count() <= 2 for mask in end))
    singles = [sum(w for m, w in end.items() if m & (1 << i)) for i in range(n)]
    doubles = [end[(1 << i) | (1 << j)] for i, j in combinations(range(n), 2)]
    _require(len(set(singles)) == len(set(doubles)) == 1)
    return (sum(end.values()), singles[0], doubles[0]), len(doubles), sum(singles), sum(doubles), end[0]


# Level 4. Recursive decomposition of a drawing.
def _chords(n, p):
    values = [1]
    for j in range(1, n):
        values.append(sum(values[i] * values[j - 1 - i] for i in range(j)))
    terms = tuple(values[i] * values[n - 1 - i] for i in range(p))
    return _Proof(
        f"Mark {2*n} points on a circle, labeled 1 through {2*n} clockwise. Pair "
        "all points by straight chords with no intersections. How many such pairings "
        f"have the partner of point 1 among points 2 through {2*p}, inclusive? "
        "Prove the count.",
        [
            "Let A(j) count unrestricted noncrossing pairings on 2j points in convex "
            "position. Only their circular order matters, since two chords with four "
            "distinct ends cross exactly when their endpoints alternate. The empty "
            "pairing gives A(0) = 1.",
            "For j >= 1, consider the chord from the first point. No other pair can "
            "have ends on opposite sides of it, so each side has even size. Its other "
            "endpoint must therefore have index 2i for some i from 1 through j.",
            "There are 2i-2 points between its ends on one side and 2j-2i on the "
            "other. Any two noncrossing pairings of these sides combine uniquely with "
            "this chord, since their interiors lie on different sides of its line.",
            f"Thus A(j) is the sum of A(i-1) A(j-i) for i = 1 through j. All "
            f"indices on the right are smaller, so induction gives A(0) through "
            f"A({n-1}) as {_numbers(values)}.",
            f"Only the outermost choice is restricted in our problem. Taking j = {n} "
            f"and i = 1 through {p} gives the disjoint counts {_numbers(terms)}. "
            f"They sum to {sum(terms)} pairings.",
        ],
        (tuple(values), terms, sum(terms)),
    )


@lru_cache(maxsize=None)
def _first_returns(n):
    # Scan labels. Open a chord or close the most recently opened chord.
    # Closing an earlier one first would force the two chords to cross.
    states = Counter({(0, 0): 1})
    for step in range(1, 2 * n + 1):
        more = Counter()
        for (open_count, first), ways in states.items():
            more[open_count + 1, first] += ways
            if open_count:
                close = step if open_count == 1 and not first else first
                more[open_count - 1, close] += ways
        states = more
    return tuple(states[0, i] for i in range(2 * n + 1))


def _chords_check(n, p):
    ends = _first_returns(n)
    _require(not any(ends[1::2]))
    return tuple(sum(_first_returns(j)) for j in range(n)), ends[2:2*p+1:2], sum(ends[:2*p+1])


# Level 4. Colorings constrained by the two vertices shared by three paths.
def _theta(q, a, b, c):
    same = [1]
    other = [0]
    for _ in range(c):
        same.append((q - 1) * other[-1])
        other.append(same[-2] + (q - 2) * other[-1])
    equal = q * same[a] * same[b] * same[c]
    different = q * (q - 1) * other[a] * other[b] * other[c]
    return _Proof(
        f"A graph consists of three paths from u to v of lengths {a}, {b} and "
        f"{c} edges. Their interiors are pairwise disjoint, and all vertices "
        f"are distinguished. Count its proper vertex colorings with {q} named "
        "colors and prove the count. Adjacent vertices must have different colors.",
        [
            "Fix the color at u. On a path of j edges starting there, let S(j) "
            "count proper colorings ending in that same color. Let D(j) count those "
            "ending in one specified different color. Permuting the other colors "
            "gives a bijection between any two choices for that different color.",
            f"At length zero S(0) = 1 and D(0) = 0. To end in the starting color "
            f"at length j+1, the previous color has {q-1} alternatives. To end in a "
            f"specified different color, the previous one is either the starting "
            f"color or one of {q-2} others. Appending the required last color is "
            "unique in every allowed case.",
            f"Hence S(j+1) = {q-1} D(j) and D(j+1) = S(j) + {q-2} D(j). "
            f"Through length {c}, the S values are {_numbers(same)} and the D "
            f"values are {_numbers(other)}.",
            "Once both endpoint colors are fixed the interiors can be colored "
            "independently, since there are no edges between them. Each whole "
            "coloring recovers all three choices by restriction.",
            f"Equal endpoints give {q} times {same[a]} times {same[b]} times "
            f"{same[c]} = {equal} colorings. Unequal endpoints give {q*(q-1)} "
            f"ordered color pairs and hence {q*(q-1)} times {other[a]} times "
            f"{other[b]} times {other[c]} = {different}. In total there are "
            f"{equal+different} colorings.",
        ],
        (tuple(same), tuple(other), equal, different, equal + different),
    )


@lru_cache(maxsize=None)
def _path_matrix(q, length):
    pairs = Counter(
        (word[0], word[-1])
        for word in product(range(q), repeat=length + 1)
        if all(x != y for x, y in zip(word, word[1:]))
    )
    return tuple(tuple(pairs[i, j] for j in range(q)) for i in range(q))


def _theta_check(q, a, b, c):
    matrices = [_path_matrix(q, length) for length in range(c + 1)]
    same = tuple(m[0][0] for m in matrices)
    other = tuple(m[0][1] for m in matrices)
    counts = [0, 0]
    for i, j in product(range(q), repeat=2):
        _require(tuple(m[i][j] for m in matrices) == (same if i == j else other))
        counts[i != j] += matrices[a][i][j] * matrices[b][i][j] * matrices[c][i][j]
    return same, other, *counts, sum(counts)


# Level 5. Minimal period, primitive roots and rotation classes.
def _necklace(n, k):
    divisors = [d for d in range(1, gcd(n, k) + 1) if n % d == k % d == 0]
    primitive = {}
    table = []
    for d in reversed(divisors):
        size, weight = n // d, k // d
        total = comb(size, weight)
        repeated = sum(p for e, p in primitive.items() if e % d == 0)
        primitive[d] = total - repeated
        table.append((size, weight, total, repeated, primitive[d]))
    return _Proof(
        f"Arrange {k} black beads and {n-k} white beads on a ring. Rotations "
        "are identified, but no reflection is identified unless it is also obtainable "
        "by rotation. How many arrangements have no rotational symmetry other than "
        "the identity? Prove your answer.",
        [
            "First distinguish a starting position and read clockwise. For a word "
            "of length m with t black beads let p be the least positive shift fixing "
            "it. Such a shift exists since m works. Differences of fixing shifts "
            "also fix the word, so the remainder of m on division by p fixes it. "
            "Minimality forces this remainder to be zero.",
            "The word therefore repeats its first p letters d = m/p times. That "
            "block is primitive, meaning no smaller positive shift fixes it, since "
            "such a shift would fix the whole word. Conversely repeating a primitive "
            "block gives least shift equal to its length, by restricting any smaller "
            "fixing shift to one copy read cyclically.",
            "Thus d divides both m and t, and the primitive block is unique with "
            "the chosen start. If P(m,t) counts primitive words, subtract from "
            "C(m,t) the sum of P(m/d,t/d) over common divisors d > 1. This counts "
            "each nonprimitive word once and gives P(m,t), even when the sum is empty.",
            f"For ({n},{k}) the common divisors are {_numbers(divisors)}. In order "
            f"of increasing length, the rows (m, t, all, subtracted, primitive) are "
            + ", ".join(map(str, table)) + ".",
            f"Each primitive ring gives {n} different words by choosing its start, "
            "since a repetition would give a smaller fixing shift. These exhaust "
            f"its rotations. Hence there are {primitive[1]}/{n} = {primitive[1]//n} rings.",
        ],
        (tuple(divisors), tuple(table), primitive[1] // n),
    )


@lru_cache(maxsize=None)
def _rotations(n, k):
    # Test every word and every possible starting position. Count an orbit
    # separately via its least rotation, without dividing the word count.
    all_words = periodic = representatives = 0
    for ones in combinations(range(n), k):
        all_words += 1
        word = sum(1 << j for j in ones)
        rotation = word
        least = True
        for _ in range(1, n):
            rotation = (rotation >> 1) | ((rotation & 1) << (n - 1))
            if rotation == word:
                periodic += 1
                break
            if rotation < word:
                least = False
        else:
            representatives += least
    return all_words, periodic, all_words - periodic, representatives


def _necklace_check(n, k):
    allowed = tuple(i for i in range(1, k + 1) if n % i == 0 and k % i == 0)
    table = tuple((n // i, k // i, *_rotations(n // i, k // i)[:3]) for i in reversed(allowed))
    return allowed, table, _rotations(n, k)[-1]


# Level 5. Isolate a distinguished component and use induction on its size.
def _graphs(n, k):
    @lru_cache(maxsize=None)
    def connected(v, e):
        if v == 1:
            return int(e == 0)
        return comb(comb(v, 2), e) - sum(component(v, e, j) for j in range(1, v))

    def component(v, e, j):
        ways = sum(
            connected(j, i) * comb(comb(v - j, 2), e - i)
            for i in range(min(e, comb(j, 2)) + 1)
        )
        return comb(v - 1, j - 1) * ways

    all_edges = comb(n, 2)
    total = comb(all_edges, k)
    terms = tuple(component(n, k, j) for j in range(1, n))
    result = connected(n, k)
    return _Proof(
        f"On vertices labeled 1 through {n}, count the connected simple undirected "
        f"graphs with exactly {k} edges. Give a proof of your count, including how you "
        "avoid overcounting graphs with several components.",
        [
            "Write E(v) = C(v,2) for the number of possible edges, with C a binomial "
            "coefficient taken as zero for an impossible choice. All graphs with v "
            "vertices and e edges number C(E(v),e), since each unordered pair can "
            "be included at most once. Let F(v,e) count the connected ones.",
            "In a disconnected graph the component containing vertex 1 has a unique "
            "size j from 1 through v-1. Choose its other vertices in C(v-1,j-1) ways. "
            "If this component has i edges, its internal graph has F(j,i) choices "
            "by relabeling.",
            "No edge can join the two parts. The remaining e-i edges may be any "
            "subset of the E(v-j) pairs outside. Conversely these choices make "
            "the selected set exactly the component of 1, by internal connectivity "
            "and absence of outgoing edges. The graph recovers every choice.",
            "For each j subtract C(v-1,j-1) times the sum of F(j,i) C(E(v-j),e-i) "
            "over i = 0 through min(e,E(j)) from the total. This determines F(v,e) "
            "by induction since j < v and a single vertex is connected with zero "
            "edges only.",
            f"Here E({n}) = {all_edges} and C({all_edges},{k}) = {total}. The "
            f"subtractions in order of j are {_numbers(terms)}. Their sum is "
            f"{sum(terms)}, leaving {total} - {sum(terms)} = {result} connected graphs.",
        ],
        (all_edges, total, terms, sum(terms), result),
    )


@lru_cache(maxsize=None)
def _partitions(n):
    # One entry per set partition. Insert the next labeled vertex into any
    # existing block, including equal-sized ones, or start a new block.
    if not n:
        return ((),)
    rows = []
    for blocks in _partitions(n - 1):
        rows.append(blocks + (1,))
        for i, size in enumerate(blocks):
            rows.append(blocks[:i] + (size + 1,) + blocks[i + 1:])
    return tuple(rows)


def _graphs_check(n, k):
    # Independent partition inversion. For a fixed j-set containing vertex 1,
    # sum over partitions of that set into b blocks with no cross edges.
    # Weight (-1)^(b-1)(b-1)! sums to 1 for one component, 0 for more.
    # Edges outside the j-set are free and chosen together with internal ones.
    edges = [sum(1 for _ in combinations(range(i), 2)) for i in range(n + 1)]
    sizes = []
    for j in range(1, n + 1):
        ways = 0
        for blocks in _partitions(j):
            free = edges[n - j] + sum(edges[b] for b in blocks)
            weight = (-1) ** (len(blocks) - 1) * factorial(len(blocks) - 1)
            ways += weight * comb(free, k)
        choices = sum(1 for _ in combinations(range(1, n), j - 1))
        sizes.append(choices * ways)
    _require(all(x >= 0 for x in sizes) and sum(sizes) == comb(edges[n], k))
    return edges[n], sum(sizes), tuple(sizes[:-1]), sum(sizes[:-1]), sizes[-1]


# Level 5. Two separate involutions, first for the floor and then for collisions.
def _walks(n, a, b):
    data = []
    for x, y in product((0, 2), (a, b)):
        up = (n + y - x) // 2
        reflected = (n + y + x + 2) // 2
        all_paths = comb(n, up)
        hit = comb(n, reflected)
        data.append((x, y, all_paths, hit, all_paths - hit))
    ordered = data[0][-1] * data[3][-1]
    swapped = data[1][-1] * data[2][-1]
    return _Proof(
        f"Two walkers on the integers start at 0 and 2. At each of {n} simultaneous "
        f"steps each moves by +1 or -1. They must remain nonnegative and never "
        f"occupy the same position at the same time. The first finishes at {a} and "
        f"the second at {b}. Count the pairs of walks and prove your result.",
        [
            f"For one walk from x to y there must be ({n}+y-x)/2 up steps. All "
            f"our endpoints have the required parity. Choosing their positions gives "
            f"C({n},({n}+y-x)/2) walks without the floor, with impossible binomial "
            "choices counted as zero.",
            "A walk going negative first hits -1. Reflect the part up to that visit "
            "across -1, sending each position z to -2-z. This preserves unit steps "
            "and produces a walk from -2-x to y. Every such walk must hit -1 to "
            "reach y >= 0. Reflecting to its first hit reverses the construction.",
            f"Subtract C({n},({n}+y+x+2)/2) for those bad walks. The rows "
            "(start, end, unrestricted, bad, allowed) are " + ", ".join(map(str, data)) + ".",
            f"Independent nonnegative walks to the assigned ends give {ordered} "
            f"pairs. Those to the exchanged ends give {swapped}. Every exchanged "
            "pair meets, since the second position minus the first starts at 2, "
            "ends negative and changes by 0 or two in either direction.",
            "For any meeting pair, swap the two tails after the first meeting. "
            "This preserves step sizes and nonnegativity and exchanges endpoints. "
            "The first meeting stays unchanged, so repeating the swap is the inverse. "
            f"Consequently exactly {swapped} assigned pairs meet, leaving "
            f"{ordered} - {swapped} = {ordered-swapped} valid pairs.",
        ],
        (tuple(data), ordered, swapped, ordered - swapped),
    )


@lru_cache(maxsize=None)
def _single_walks(n, x):
    paths = Counter()
    for moves in product((-1, 1), repeat=n):
        pos, low = x, x
        for move in moves:
            pos += move
            low = min(pos, low)
        paths[pos, low >= 0] += 1
    return paths


@lru_cache(maxsize=None)
def _joint_walks(n):
    states = Counter({(0, 2, False): 1})
    for _ in range(n):
        more = Counter()
        for (x, y, met), ways in states.items():
            for u, v in product((x - 1, x + 1), (y - 1, y + 1)):
                if min(u, v) >= 0:
                    more[u, v, met or u == v] += ways
        states = more
    return states


def _walks_check(n, a, b):
    data = []
    for x, y in product((0, 2), (a, b)):
        paths = _single_walks(n, x)
        good, bad = paths[y, True], paths[y, False]
        data.append((x, y, good + bad, bad, good))
    pairs = _joint_walks(n)
    _require(pairs[a, b, True] == pairs[b, a, True] and pairs[b, a, False] == 0)
    good, bad = pairs[a, b, False], pairs[a, b, True]
    return tuple(data), good + bad, pairs[b, a, True], good


class _Family(NamedTuple):
    level: int
    keys: str
    cases: tuple[tuple[int, ...], ...]
    render: Callable[..., _Proof]
    check: Callable[..., tuple]


# Restrict symmetric parameters (e.g. interchanging the colors of a necklace
# or permuting the three paths) so those relabelings do not add examples.
_FAMILIES = {
    "detour": _Family(
        2, "width height x y",
        tuple((w, h, x, y) for w in range(5, 8) for h in range(4, w)
              for x in range(1, (w + 1) // 2) for y in range(1, h)),
        _detour, _detour_check,
    ),
    "spacing": _Family(
        2, "seats chosen gap",
        tuple((n, k, g) for n in range(8, 18) for k in range(3, 6)
              for g in range(1, 4) if n - k - (k - 1) * g >= 2),
        _spacing, _spacing_check,
    ),
    "pairs": _Family(
        2, "colors need",
        tuple((c, p) for c in range(3, 10) for p in range(2, 2 * c + 1)),
        _pairs, _pairs_check,
    ),
    "runs": _Family(
        3, "length ones runs",
        tuple((n, k, r) for n in range(7, 15) for k in range(3, n - 1)
              for r in range(2, min(n - k, k - 1) + 1)),
        _runs, _runs_check,
    ),
    "tiles": _Family(
        3, "length short long",
        tuple((n, a, b) for n in range(6, 13) for a in range(1, 5)
              for b in range(1, 5) if gcd(a, b) == 1),
        _tiles, _tiles_check,
    ),
    "fixed": _Family(
        3, "symbols fixed",
        tuple((n, k) for n in range(6, 14) for k in range(1, n - 2)),
        _fixed, _fixed_check,
    ),
    "capacity": _Family(
        4, "boxes cap total",
        tuple((n, b, s) for n in range(5, 9) for b in range(2, 8)
              for s in range(2 * (b + 1), min(3 * (b + 1), n * b // 2 + 1))),
        _capacity, _capacity_check,
    ),
    "chords": _Family(
        4, "pairs cutoff",
        tuple((n, p) for n in range(5, 13) for p in range(2, n)),
        _chords, _chords_check,
    ),
    "theta": _Family(
        4, "colors a b c",
        tuple((q, a, b, c) for q in range(3, 6) for a in range(2, 7)
              for b in range(a, 7) for c in range(b, 7) if a + b + c <= 13),
        _theta, _theta_check,
    ),
    "necklace": _Family(
        5, "length black",
        tuple((n, k) for n in range(8, 21) for k in range(2, n // 2 + 1) if gcd(n, k) > 1),
        _necklace, _necklace_check,
    ),
    "graphs": _Family(
        5, "vertices edges",
        tuple((n, k) for n in range(5, 9) for k in range(n - 1, comb(n - 1, 2) + 1)),
        _graphs, _graphs_check,
    ),
    "walks": _Family(
        5, "steps lower upper",
        tuple((n, a, b) for n in range(5, 11) for a in range(n % 2, n, 2)
              for b in range(a + 2, n + 1, 2)),
        _walks, _walks_check,
    ),
}


def _row(name, family, args, proof):
    return {
        "id": "C2-" + name + "-" + "-".join(map(str, args)),
        "topic": "combinatorics",
        "level": family.level,
        "family": name,
        "params": dict(zip(family.keys.split(), args)),
        "problem": proof.problem,
        "steps": proof.steps,
    }


def rows():
    """Yield fresh JSON-compatible examples in reproducible order."""
    for name, family in _FAMILIES.items():
        for args in family.cases:
            yield _row(name, family, args, family.render(*args))


def validate(row: dict) -> bool:
    """Check the complete row and its mathematical certificate or raise ValueError."""
    _require(type(row) is dict and type(row.get("level")) is int)
    name = row.get("family")
    _require(type(name) is str and name in _FAMILIES)
    family = _FAMILIES[name]
    params = row.get("params")
    keys = family.keys.split()
    _require(type(params) is dict and params.keys() == set(keys))
    args = tuple(params[key] for key in keys)
    _require(all(type(x) is int for x in args) and args in family.cases)
    proof = family.render(*args)
    _require(row == _row(name, family, args, proof))
    _require(proof.certificate == family.check(*args))
    return True
