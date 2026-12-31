"""Original English combinatorics problems, hints, proofs and arithmetic checks."""

from bisect import bisect_left
from math import comb, factorial


def _three(i):
    """Give 500 different triples, changing all coordinates in short practice sets."""
    if not 0 <= i < 500:
        raise ValueError(i)
    return 2 + i % 10, 2 + (i // 10 + 3*i + 1) % 10, 2 + (i // 100 + i + 2) % 5


def _two(i):
    """Give 500 different ordered pairs."""
    if not 0 <= i < 500:
        raise ValueError(i)
    return 2 + i % 20, 2 + (i // 20 + 4*(i % 20) + 2) % 25


def _product(i):
    a, b, c = _three(i)
    total = a * b * c
    assert total == sum(c for _ in range(a) for _ in range(b))
    return (
        f"A school badge has one of {a} shapes, one of {b} colors and one of {c} symbols. "
        "Every combination is allowed. How many different badges can the school make?",
        "Fix the shape. Make one row for each color and one column for each symbol.",
        f"For a fixed shape, each of the {b} colors goes with each of the {c} symbols. "
        f"This gives {b} × {c} = {b*c} designs. The {a} shapes give disjoint lists, "
        f"so there are {a} × {b*c} = {total} badges. Each badge occurs once because "
        "its shape, color and symbol identify exactly one entry.",
    )


def _roles(i):
    a, b, t = _three(i)
    total = (a+t)*(b+t) - t
    assert total == a*(b+t) + t*(b+t-1)
    return (
        f"A club has {a} students eligible only to present, {b} eligible only to write "
        f"and {t} eligible for both roles. How many ways can it appoint a presenter "
        "and a different student as writer?",
        "Allow one person to take both roles for a moment. Which assignments need to go?",
        f"There are {a+t} potential presenters and {b+t} potential writers. "
        f"Choosing independently gives {a+t} × {b+t} = {(a+t)*(b+t)} assignments. "
        f"Each of the {t} students eligible for both roles creates exactly one invalid "
        f"assignment by taking both. Removing them leaves {(a+t)*(b+t)} − {t} = {total}. "
        "Switching two eligible students changes who does each job.",
    )


def _intervals(i):
    k, gap = _two(i)
    n = k + gap
    total = (gap+1)*(gap+2)//2
    assert total == sum(n-length+1 for length in range(k, n+1))
    return (
        f"A festival lasts {n} days. A visitor attends a single block of at least {k} "
        "consecutive days. How many possible attendance schedules are there?",
        "Group schedules by duration. What is the last possible first day for a given duration?",
        f"A block of {k} days can start on any day from 1 through {n} − {k} + 1 = {gap+1}. "
        f"Each extra day of attendance removes one possible start. A full visit has just one. "
        f"Thus the total is 1 + 2 + … + {gap+1}. Adding a reversed copy gives {gap+1} "
        f"pairs of sum {gap+2}, so the answer is {gap+1} × {gap+2} ÷ 2 = {total}.",
    )


def _both_colors(i):
    x, y = _two(i)
    a, b = x+2, y+2
    total = comb(a+b, 3)-comb(a, 3)-comb(b, 3)
    assert total == comb(a, 2)*b + comb(b, 2)*a
    return (
        f"A box holds {a} red and {b} green pencils. All pencils carry distinct numbers. "
        "How many sets of three pencils contain both colors?",
        "Count all triples first. What colors can appear in a rejected triple?",
        "For m pencils there are m(m − 1)(m − 2) ordered triples of distinct pencils. "
        "Each set has six orders, so divide by six. "
        f"From {a+b} pencils this gives {comb(a+b,3)} sets. The {comb(a,3)} all-red "
        f"and {comb(b,3)} all-green sets are disjoint and exhaust the failures. "
        f"Subtracting both gives {comb(a+b,3)} − {comb(a,3)} − {comb(b,3)} = {total}.",
    )


def _bins(i):
    n, k = _two(i)
    k += 1
    threshold = n*(k-1)+1
    assert (threshold+n-1)//n == k and (threshold-1)//n == k-1
    return (
        f"Each student picks exactly one of {n} clubs. Clubs have unlimited room. "
        f"What is the smallest number of students that guarantees at least {k} "
        "students in some club? Prove minimality.",
        "Try keeping every club one student below the target.",
        f"If every club has at most {k-1} students then the total is at most "
        f"{n} × {k-1} = {threshold-1}. With {threshold} students one club must therefore "
        f"reach {k}. Putting exactly {k-1} students in each club shows that {threshold-1} "
        f"can fail. Removing students preserves that failure, so the minimum is {threshold}.",
    )


def _pairs(i):
    offset, width = _two(i)
    width += 2
    n = offset + width
    target = n + 1 + offset
    pairs = width//2
    threshold = n-pairs+1
    assert pairs == sum(1 for x in range(1,n+1) if x < target-x <= n)
    assert 2*(n-pairs)-1 < target <= 2*(n-pairs+1)-1
    return (
        f"Cards are numbered from 1 through {n}, once each. How many must you take "
        f"without replacement to guarantee two distinct cards summing to {target}? "
        "Give an example showing why one fewer can fail.",
        "Find the smallest possible partner of a card. Pair the two ends of the remaining interval.",
        f"The smallest possible partner is {target} − {n} = {offset+1}. Pair the "
        f"ends of the interval from {offset+1} through {n}, then work inward. Its {width} "
        f"cards form {pairs} disjoint pairs with sum {target}. "
        + ("The middle card would need a second copy of itself. " if width%2 else "")
        + f"To avoid every pair, omit at least {pairs} cards. Hence {threshold} suffice. "
        f"Cards 1 through {threshold-1} avoid the sum since their largest pair adds to "
        f"{threshold-2} + {threshold-1} = {2*threshold-3}. This proves minimality.",
    )


def _grid(i):
    h, extra, minimum = _three(i)
    width = minimum+extra
    horizontal = comb(h+1,2)
    intervals = comb(extra+2,2)
    total = horizontal*intervals
    assert total == sum((width-w+1)*(h-r+1) for w in range(minimum,width+1)
                        for r in range(1,h+1))
    return (
        f"A rectangular grid is {width} cells wide and {h} cells high. How many "
        f"rectangles with sides along grid lines have width at least {minimum} cells? "
        "Include squares meeting the condition.",
        "Choose the left and right sides first. Then count pairs of horizontal lines.",
        f"Widths {minimum} through {width} give {extra+1} down to 1 possible left edges. "
        f"Their sum is {extra+1} × {extra+2} ÷ 2 = {intervals}. Choose two of the {h+1} "
        f"horizontal lines in {h+1} × {h} ÷ 2 = {horizontal} ways for the top and bottom. "
        f"These independent choices specify exactly one rectangle each. The total is "
        f"{intervals} × {horizontal} = {total}.",
    )


def _separated(i):
    k, spare = _two(i)
    k += 1
    n = 2*k-1+spare
    m = n-k+1
    total = comb(m,k)
    # Scan positions with a state for the preceding seat.
    free, used = [1]+[0]*k, [0]*(k+1)
    for _ in range(n):
        free, used = [a+b for a,b in zip(free,used)], [0]+free[:-1]
    assert total == free[k]+used[k]
    return (
        f"There are {n} numbered seats in a row. How many sets of {k} seats contain "
        "no two neighbors?",
        "Write the chosen positions in increasing order. Subtract 0, then 1, then 2, and continue.",
        f"Write the positions in order. Consecutive positions differ by at least two. "
        f"Subtract 0 from the first, 1 from the second and so on up to {k-1} from the last. "
        f"The new list is strictly increasing and lies between 1 and {n} − {k-1} = {m}. "
        f"Conversely, any {k} distinct numbers from 1 through {m}, written in order, "
        "give a valid list when we add back the offsets. Thus the count is "
        f"C({m}, {k}) = {total}, where C(n, k) counts k-element subsets of n objects.",
    )


def _stones(i):
    cap, t = _two(i)
    n = cap+t
    r = n % (cap+1)
    win = [False]
    for left in range(1,n+1):
        win.append(any(not win[left-j] for j in range(1,min(cap,left)+1)))
    assert win[n] == bool(r)
    outcome = (f"Since {n} leaves remainder {r} on division by {cap+1}, the first player "
               f"can win by removing {r} on the opening turn. This is the only winning "
               "opening because every other legal move leaves a nonmultiple." if r else
               f"Since {n} is a multiple of {cap+1}, the second player can force a win.")
    return (
        f"Two students alternate removing between 1 and {cap} stones from a pile "
        f"of {n}. Whoever takes the last stone wins. Who can force a win and how?",
        "After the other player takes one stone, what reply would make the largest useful fixed total?",
        f"Start with zero as a losing position for the player to move. From a positive "
        f"multiple of {cap+1}, every legal move leaves a nonmultiple. From any nonmultiple, "
        f"removing its remainder on division by {cap+1} is legal and leaves a multiple. "
        f"Repeatedly doing so eventually leaves zero because the pile shrinks. {outcome}",
    )


def _board(i):
    h, w, pos = _three(i)
    rows, cols, c = 2*h, 2*(w+5), 2*pos+1
    assert 1 < c <= cols
    retained = rows*cols//2
    assert sum((1+j)%2 == 0 for j in (1,c)) == 2 and retained*2-2 == rows*cols-2
    return (
        f"On a board with {rows} rows and {cols} columns, remove the cells in columns 1 "
        f"and {c} of the top row. Can dominoes covering two cells that share a side tile "
        "the remainder exactly once?",
        "Color neighboring cells differently in a checkerboard pattern. Compare the removed colors.",
        f"Use a checkerboard coloring with a dark top left cell. Each row has {cols//2} dark and {cols//2} "
        f"light cells, giving {retained} of each color. Columns 1 and {c} are both odd, "
        f"so both missing cells are dark. There are {retained-2} dark and {retained} light "
        "cells left. Each horizontal or vertical domino covers one of each. The unequal "
        "counts rule out a tiling.",
    )


def _tree(i):
    a, b, c = _three(i)
    leaves = a + 2*b + 3*c + 2
    n = a+b+c+leaves
    assert 3*a+4*b+5*c+leaves == 2*(n-1)
    return (
        f"A tree has {a} vertices of degree 3, {b} of degree 4 and {c} of degree 5. "
        "Every other vertex is a leaf. How many leaves are there?",
        "Count the endpoints of all edges, first by vertex and then by edge.",
        f"Let L count leaves. The tree has L + {a+b+c} vertices and thus L + {a+b+c-1} "
        "edges. Indeed, removing a leaf and its edge preserves a tree until one vertex "
        "remains. In a larger tree an endpoint of a longest path is a leaf. A second "
        "neighbor there would extend the path or close a cycle. "
        f"Each edge has two endpoints, so L + 3 × {a} + 4 × {b} + 5 × {c} = "
        f"2(L + {a+b+c-1}). Subtracting L and the constants gives L = {leaves}.",
    )


def _paths(i):
    a, b, d = _three(i)
    x, y = a+d, b+2
    all_paths = comb(x+y,x)
    bad = comb(a+b,a)*comb(d+2,d)
    ways = [0]*(x+1)
    ways[0] = 1
    for row in range(y+1):
        for col in range(x+1):
            if (col,row) == (a,b):
                ways[col] = 0
            elif col:
                ways[col] += ways[col-1]
    assert ways[x] == all_paths-bad
    return (
        f"Start at (0, 0) and move one unit right or up at each step. How many "
        f"paths reach ({x}, {y}) without visiting ({a}, {b})?",
        "Each forbidden path splits into two smaller paths at the forbidden point.",
        f"Write C(n, k) for the number of ways to choose k positions out of n. "
        f"Choose the {x} right steps among {x+y} steps to get C({x+y}, {x}) = {all_paths} "
        f"paths. Reaching ({a}, {b}) takes {a} right and {b} up steps. Then {d} right and "
        f"2 up steps remain. These choices give C({a+b}, {a}) × C({d+2}, {d}) = {bad} "
        f"forbidden paths. Each passes through that point only once, so {all_paths} − "
        f"{bad} = {all_paths-bad} paths remain.",
    )


def _shares(i):
    minimum, extra, tail = _three(i)
    tail += 1
    cap = minimum+extra
    s = extra+tail
    total = 3*minimum+s
    answer = comb(s+2,2)-comb(tail+1,2)
    assert answer == sum(total-a-2*minimum+1 for a in range(minimum,cap+1))
    return (
        f"Distribute {total} identical counters among three named students. Each gets "
        f"at least {minimum}, and the first gets at most {cap}. How many distributions are there?",
        "Meet all three lower bounds first. Subtract the distributions that break the upper bound.",
        f"Give each student {minimum} counters. There are {s} left. A row of {s} dots "
        f"and two bars encodes the remaining shares by splitting the dots into three "
        f"groups, allowing empty groups. Choose two bar positions among {s+2} in "
        f"{s+2} × {s+1} ÷ 2 = {comb(s+2,2)} ways. The first student breaks the cap if "
        f"they get at least {extra+1} extra. Reserving that many for them leaves {tail-1} "
        f"dots, giving {tail+1} × {tail} ÷ 2 = {comb(tail+1,2)} excluded choices. "
        f"Subtracting leaves {answer}.",
    )


def _circles(i):
    a, b, others = _three(i)
    total = factorial(others+1)*factorial(a)*factorial(b)
    assert total == sum(comb(others,x)*factorial(x)*factorial(others-x)
                        for x in range(others+1))*factorial(a)*factorial(b)
    return (
        f"A circle seats {a} singers, {b} painters and {others} visitors, all distinct. "
        "The singers must sit together and the painters must sit together. How many "
        "arrangements are there if rotations agree and reflections count separately?",
        "Treat each group that has to sit together as a single object. Fix one visitor as a reference.",
        f"Compress the singers to one block and the painters to another. With the "
        f"{others} visitors there are {others+2} objects. Fix one visitor and order the "
        f"remaining {others+1} objects clockwise in {others+1}! ways, where m! is the "
        f"product of the integers 1 through m. The two blocks expand independently in {a}! and "
        f"{b}! orders. The original groups uniquely determine the blocks, so the count "
        f"is {others+1}! × {a}! × {b}! = {total}.",
    )


def _color(i):
    g, spare, steps = _three(i)
    # Include examples both inside and outside the preserved residue class.
    delta = 3*steps + (g+spare+steps)%2
    b, r = g+delta, steps+spare
    if delta%3:
        assert (b-g)%3 != 0
        conclusion = (f"The initial difference is {b} − {g} = {delta}, with remainder "
                      f"1 modulo 3. Making all {r+g+b} tokens red would give difference zero, "
                      "so it is impossible.")
    else:
        rr, gg, bb = r-steps, g+2*steps, b-steps
        assert rr >= 0 and gg == bb and rr + 2*gg == r+g+b
        conclusion = (
            f"The initial difference {delta} is divisible by 3. To reach the goal, "
            f"combine a red and a blue token {steps} times. This is possible with "
            f"{r} red and {b} blue tokens. We now have {rr} red, {gg} green and {bb} "
            f"blue. Combine each green with one blue, producing two reds each time. "
            f"All {r+g+b} tokens are now red."
        )
    return (
        f"There are {r} red, {g} green and {b} blue tokens. A move replaces two "
        "tokens of different colors with two of the third color. Can all tokens become red?",
        "Track blue minus green. If it can reach zero, look for a way to equalize those two counts.",
        "Let D be the blue count minus the green count. Pairing red with blue changes "
        "D by −3, red with green by 3, and blue with green by 0. Thus the remainder "
        f"of D modulo 3 stays fixed. {conclusion}",
    )


def _runs(i):
    k, offset = _two(i)
    n = 2*k + offset
    groups, rest = divmod(n,k)
    limit = n-groups
    sample = [a for a in range(1,n+1) if a%k]
    assert len(sample) == limit
    assert all(any(v not in sample for v in range(a,a+k)) for a in range(1,n-k+2))
    return (
        f"What is the smallest number of distinct integers to choose from 1 through "
        f"{n} to guarantee a run of {k} consecutive integers? Prove both bounds.",
        f"Make disjoint groups of {k} consecutive integers. Then consider omitting every multiple of {k}.",
        f"Split the list from the left into {groups} complete groups of {k} with "
        f"{rest} left over. A choice avoiding a run must miss at least one integer "
        f"in each full group. Thus at most {n} − {groups} = {limit} can be chosen. "
        f"Conversely, taking every integer except multiples of {k} leaves a set of "
        f"{limit} integers. "
        f"Every {k} consecutive integers contain a multiple of {k}, even across group "
        f"boundaries, so this choice works. The minimum guaranteeing a run is {limit+1}.",
    )


def _tilings(i):
    base, singles, doubles = _three(i)
    n = base+2
    terms = [1, singles]
    for _ in range(2,n+1):
        terms.append(singles*terms[-1]+doubles*terms[-2])
    assert terms[n] == sum(comb(n-j,j)*singles**(n-2*j)*doubles**j for j in range(n//2+1))
    return (
        f"Tile a strip of {n} cells using single squares in {singles} colors and dominoes "
        f"in {doubles} colors. Tiles of each type and color are unlimited and identical. "
        "How many tilings are there if left and right are distinguished?",
        "Inspect the tile at the left end. What smaller strip is left in each case?",
        f"Let T(k) count tilings of k cells. There is one empty tiling and {singles} "
        f"ways to tile one cell. For k ≥ 2, a single square leaves k − 1 cells and a "
        f"domino leaves k − 2. Choosing the first color gives the disjoint count "
        f"T(k) = {singles}T(k − 1) + {doubles}T(k − 2). Starting at k = 0, we obtain "
        f"{', '.join(map(str,terms))}. Hence T({n}) = {terms[n]}.",
    )


def _captain(i):
    a, b, t = _three(i)
    n = a+b+t
    k = t+1
    count = a*comb(n-1,k-1)
    assert count == sum(j*comb(a,j)*comb(n-a,k-j) for j in range(min(k,a)+1))
    return (
        f"A club has {n} members, of whom {a} are eligible to lead. A team consists of "
        f"{k} members with one of them named captain. How many such teams can be formed "
        "if only eligible members can be captains? Switching captains changes the team.",
        "Which choice would make the remaining members completely unrestricted?",
        f"Choose the captain first in {a} ways. Any {k-1} of the remaining {n-1} members "
        "may complete the team, including others eligible to lead. "
        f"This gives C({n-1}, {k-1}) = {comb(n-1,k-1)} subsets, where C(n, k) counts "
        f"k-element subsets of n objects. The named captain and remaining subset are "
        f"unique in each outcome, so there are {a} × {comb(n-1,k-1)} = {count} teams.",
    )


def _pivot(i):
    a, b, extra = _three(i)
    n = a+b+extra+1
    k = a+b+1
    total = comb(n,k)
    assert sum(comb(j-1,a)*comb(n-j,b) for j in range(a+1,n-b+1)) == total
    return (
        f"Let C(n, k) count k-element subsets of n objects. Evaluate the sum of "
        f"C(j − 1, {a}) × C({n} − j, {b}) over integers j from {a+1} through {n-b}. "
        "Explain the result by counting subsets.",
        "Think of j as one chosen number. How many chosen numbers lie below it and above it?",
        f"Choose {k} distinct numbers from 1 through {n}. The number j in position {a+1} "
        f"when sorted has {a} chosen numbers below and {b} above. Thus {a+1} ≤ j ≤ "
        f"{n-b}. For fixed j the lower set has C(j − 1, {a}) choices and the upper set "
        f"has C({n} − j, {b}) choices. Each subset has exactly one such j, so the sum "
        f"counts every subset once. It equals C({n}, {k}) = {total}.",
    )


def _required(i):
    a, b, r = _three(i)
    n, m = a+r, b+r
    terms = [comb(r,j)*(m-j)**n for j in range(r+1)]
    answer = sum((-1)**j*v for j,v in enumerate(terms))
    states = [1]+[0]*r
    for _ in range(n):
        states = [(b+j)*states[j] + ((r-j+1)*states[j-1] if j else 0) for j in range(r+1)]
    assert states[r] == answer
    expansion = str(terms[0]) + "".join((" − " if j%2 else " + ")+str(v)
                                        for j,v in enumerate(terms[1:],1))
    return (
        f"How many strings of length {n} over {m} different symbols use every one "
        f"of {r} designated symbols at least once? Repetition is allowed.",
        "First count all strings, then strings missing one specified symbol, then strings missing a specified pair.",
        f"If we forbid j designated symbols, each position has {m} − j choices. "
        f"There are C({r}, j) ways to select these symbols, where C counts subsets. "
        f"Add C({r}, j) × ({m} − j)^{n} for even j and subtract it for odd j, from "
        f"j = 0 through {r}. A string missing a required symbol cancels out because "
        "forbidden sets that include this missing symbol pair with those omitting it. "
        f"Valid strings count only at j = 0. The answer is {expansion} = {answer}.",
    )


def _reflection(i):
    b, gap, h = _three(i)
    north = b+h+1
    east = b+gap+1
    length = north+east
    good = comb(length,north)-comb(length,north-h-1)
    ways = [1]*(east+1)
    for y in range(1,north+1):
        for x in range(east+1):
            ways[x] = (ways[x]+(ways[x-1] if x else 0)) if y <= x+h else 0
    assert ways[east] == good
    return (
        f"A path runs from (0, 0) to ({east}, {north}) by unit steps east and north. "
        f"How many paths satisfy y ≤ x + {h} at every visited point?",
        "In a bad path, find the first forbidden height above the diagonal. Swap east and north up to that point.",
        f"Choose {north} north steps among {length} steps in C({length}, {north}) = "
        f"{comb(length,north)} ways. A bad path first reaches y − x = {h+1}. Swap east "
        f"and north steps through this first visit. The new path has {h+1} fewer north "
        f"steps, leaving {north-h-1}. Every path with those counts reaches x − y = {h+1} "
        f"because it ends with x − y = {length-2*(north-h-1)} and changes this difference "
        f"by one per step. Swapping through its first such visit inverts the operation. "
        f"Subtract C({length}, {north-h-1}) = {comb(length,north-h-1)} bad paths to get {good}.",
    )


def _triangle(i):
    excess, base = _two(i)
    n = base+10
    threshold = n*n//4
    edges = threshold+excess-1
    assert edges <= comb(n,2) and 4*edges**2 > n*n*edges
    return (
        f"Among {n} students there are {edges} distinct friendship pairs. Friendship "
        "is mutual. Prove that some three students are all friends with each other.",
        "If two friends have a common friend, you are done. Otherwise bound the sum of their degrees.",
        f"Write n = {n} and m = {edges}. Suppose no such triple exists. The neighbor "
        "sets of any two friends are disjoint, so their sizes sum to at most n. "
        "Sum this inequality over all m pairs. A student with d friends contributes d "
        "to that sum d times. The sum of squared degrees is therefore at most nm. "
        "The degrees sum to 2m since every pair has two ends. The sum of their "
        "squared deviations from the mean 2m/n is nonnegative. Expanding each square "
        "(d − 2m/n)² and summing gives the sum of squared degrees minus 4m²/n. "
        "Hence 4m²/n ≤ nm. Dividing by positive m gives "
        f"4m ≤ n². But {4*edges} exceeds {n*n}, a contradiction. Thus a triple exists.",
    )


def _monotone(i):
    a, b = _two(i)
    a, b = a+1, b+1
    threshold = (a-1)*(b-1)+1
    # Check the sharp example by computing the two longest subsequences.
    sequence = [j*(b-1)+x for j in range(a-1) for x in range(b-1,0,-1)]

    def longest(sign):
        ends = []
        for v in sequence:
            k = bisect_left(ends,sign*v)
            ends[k:k+1] = [sign*v]
        return len(ends)

    assert longest(1) == a-1 and longest(-1) == b-1 and len(sequence) == threshold-1
    return (
        f"Find the least length forcing every list of distinct real numbers to contain "
        f"an increasing subsequence of length {a} or a decreasing one of length {b}. "
        "A subsequence keeps the original order and may skip entries.",
        "Label each entry by the longest increasing and decreasing lengths ending there. Compare two labels.",
        "Give each entry a pair of lengths for the longest increasing and decreasing "
        "subsequences ending there. For two entries in order, "
        "a rise lets us extend the increasing subsequence ending at the first, and "
        "a fall extends the decreasing one. Thus one coordinate must increase, so all "
        f"labels are distinct. If both targets fail, the labels range from 1 to {a-1} "
        f"and 1 to {b-1}, allowing only {threshold-1} entries. This many are possible. "
        f"Split 1 through {threshold-1} into {a-1} successive blocks of size {b-1} "
        "and reverse each block. An increasing subsequence takes at most one from "
        "each block and a decreasing one stays within a block because later blocks have "
        f"larger values. The least forcing length is {threshold}.",
    )


def _prefixes(i):
    d, m = _two(i)
    n = d*m
    prefixes = [(j%d, (j//d)%m) for j in range(n)]
    assert len(set(prefixes)) == n
    assert all((prefixes[j][1]-prefixes[j-1][1])%m == (1 if j%d == 0 else 0)
               for j in range(1,n))
    return (
        f"What is the least length of a list of positive integers that guarantees a "
        f"nonempty consecutive block whose length is divisible by {d} and whose sum "
        f"is divisible by {m}? Show why a shorter list can fail.",
        "Record two remainders after each prefix, including the empty prefix. For sharpness, let the sum remainder change only after a group ends.",
        f"Label every prefix by its length modulo {d} and its sum modulo {m}. "
        f"There are {d} × {m} = {n} possible pairs. A list of length {n} has {n+1} "
        "prefixes including the empty one, so two labels agree. The entries after the "
        "shorter prefix up to the end of the longer form a nonempty block. Subtracting "
        "the prefix lengths and sums gives both required divisibilities. "
        f"For a list of length {n-1}, put 1 in positions divisible by "
        f"{d} and {m} elsewhere, numbering from 1. A prefix of length {d}q + r with "
        f"0 ≤ r ≤ {d-1} has q ones and sum remainder q since 0 ≤ q ≤ {m-1}. Its label "
        f"(r, q) determines its length. Thus no two labels agree, proving the minimum {n}.",
    )


def _overlap(i):
    extra, copies, size = _three(i)
    size += 1
    judges = extra+size
    pairs = comb(judges,2)
    # Keep the conclusion stronger than the existence of a single overlap.
    entries = copies + 2*pairs//comb(size,2)
    marks = entries*comb(size,2)
    bound = (marks+pairs-1)//pairs
    assert (bound-1)*judges*(judges-1) < entries*size*(size-1) <= bound*judges*(judges-1)
    return (
        f"A panel of {judges} judges evaluates {entries} projects. Each project is "
        f"seen by exactly {size} distinct judges. Prove that two judges must have seen "
        f"at least {bound} of the same projects.",
        "Give a mark to each unordered pair of judges for every project they both see.",
        f"Each project gives one mark to each of {size} × {size-1} ÷ 2 = {comb(size,2)} "
        f"judge pairs, so there are {entries} × {comb(size,2)} = {marks} marks. "
        f"The panel contains {judges} × {judges-1} ÷ 2 = {pairs} possible pairs. "
        f"If every pair shared at most {bound-1} projects, there would be at most "
        f"{pairs} × {bound-1} = {pairs*(bound-1)} marks. This falls short of {marks}, "
        f"so some pair shares at least {bound} projects.",
    )



def units():
    """Twenty-five techniques ordered from elementary counting to Olympiad proofs."""
    yield (
        "Building a choice in stages", 1, "Multiplication and reading a table",
        "Draw a branching tree. When every branch at a stage has the same number of continuations, "
        "multiplying by that number counts the new endpoints.",
        "Adding the available choices counts individual features. A finished design needs one choice at every stage.",
        _product,
    )
    yield (
        "Removing conflicting choices", 1, "The multiplication rule",
        "Two different jobs give a natural order to a pair. If the candidate lists overlap, "
        "start with a full table and cross out exactly the forbidden cells.",
        "Removing an entire row for a person eligible for both jobs also removes valid assignments.",
        _roles,
    )
    yield (
        "Counting intervals by length", 1, "Consecutive integers and sums",
        "A consecutive block is fixed by its start and its length. Try a short row of boxes "
        "to see why increasing the length removes just one starting position.",
        "An interval beginning and ending on the same day lasts one day. Include both endpoints.",
        _intervals,
    )
    yield (
        "Counting the complement", 1, "Multiplication and division",
        "When a condition allows several patterns, inspect the failures. If they are easy to enumerate, "
        "subtract their total from the number of unrestricted choices.",
        "An unordered triple has six orders. Counting the orders separately inflates the answer.",
        _both_colors,
    )
    yield (
        "Forcing a crowded group", 1, "Multiplication and inequalities",
        "To force one group to reach a target, first fill every group as far as possible "
        "while staying below that target. One more object forces a change.",
        "An example that reaches the target says little about the worst distribution. Prove the guarantee and give a sharp example.",
        _bins,
    )
    yield (
        "Pairing numbers around a target", 2, "The pigeonhole principle",
        "Every number has just one possible partner for a fixed sum. Group valid pairs together "
        "and check the numbers left over before applying the pigeonhole principle.",
        "A number equal to half the target needs a second copy. A single card cannot serve twice.",
        _pairs,
    )
    yield (
        "Choosing boundaries on a grid", 2, "Counting intervals and unordered pairs",
        "A rectangle is determined by its four boundary lines. Its width constrains the vertical "
        "lines and leaves the horizontal choices free.",
        "A row of n cells has n + 1 bounding lines. Counting only n lines drops rectangles on the far edge.",
        _grid,
    )
    yield (
        "Closing compulsory gaps", 2, "Counting subsets of a fixed size",
        "When selected positions need empty spaces between them, remove exactly the compulsory spaces. "
        "Prove you can put them back to get a one-to-one correspondence.",
        "Removing an extra space after the last choice changes the problem because there is no required final gap.",
        _separated,
    )
    yield (
        "Winning by a fixed reply", 2, "Remainders and alternating turns",
        "Work backward from an empty pile. Look for positions from which every move hands "
        "the opponent a way to return to the same pattern with fewer stones.",
        "A strategy must handle every legal reply. Showing one favorable sequence of moves is insufficient.",
        _stones,
    )
    yield (
        "Coloring a board to rule out a tiling", 2, "Even and odd numbers",
        "Color cells so each tile always covers equal numbers of two colors. Then a complete "
        "tiling would have to preserve that balance on the whole board.",
        "An even area allows dividing the cell count by two, but the two colors may still have unequal totals.",
        _board,
    )
    yield (
        "Recovering the leaves of a tree", 2, "A tree is a connected graph without cycles. A degree counts incident edges and a leaf has degree one.",
        "Each edge contributes two to the sum of degrees. A tree also fixes the number of edges "
        "once you know its vertex count. Combine those relationships to find a missing count.",
        "A leaf contributes both one vertex and one unit of degree. Include it on both sides of the count.",
        _tree,
    )
    yield (
        "Paths around a forbidden point", 2, "Binomial coefficients and coordinates",
        "Represent a path by its string of steps. A specified point splits any path visiting it "
        "into two shorter paths whose step orders can be chosen independently.",
        "After reaching the point, calculate the remaining displacement by subtracting its coordinates from the destination.",
        _paths,
    )
    yield (
        "Meeting lower and upper bounds", 3, "Counting unordered pairs",
        "Reserve the compulsory shares, then use bars to divide the remaining identical objects. "
        "A second reservation can count all the ways that exceed a cap.",
        "To violate a cap of k, a share must reach k + 1. Subtracting cases that merely reach k rejects valid distributions.",
        _shares,
    )
    yield (
        "Keeping groups together in a circle", 3, "Ordering distinct objects and factorials",
        "Compress consecutive groups first. One reference point breaks rotational symmetry, "
        "after which a clockwise reading gives an ordinary list.",
        "Fixing a reference already removes rotations. Dividing by the circle size again would undercount.",
        _circles,
    )
    yield (
        "A color difference that survives every move", 3, "Remainders modulo three",
        "Track the difference between the counts of the two colors you want to eliminate. "
        "Even if the difference changes, its remainder can stay fixed.",
        "A preserved remainder can prove impossibility. A compatible remainder still calls for a construction.",
        _color,
    )
    yield (
        "Forcing a consecutive run", 3, "The pigeonhole principle and multiples",
        "Use disjoint blocks for an upper bound on a choice avoiding the pattern. "
        "For a matching example, space the missing entries regularly so they interrupt every possible run.",
        "Leaving a gap in each disjoint block may still allow a run starting in one block and ending in the next.",
        _runs,
    )
    yield (
        "Building a recurrence from the first tile", 3, "Multiplication and recursive rules",
        "Look for a first decision that leaves a smaller copy of the same problem. "
        "Count each possible first tile together with every legal completion.",
        "The empty strip has one tiling. A final tile that fits perfectly needs this single empty continuation.",
        _tilings,
    )
    yield (
        "Choosing a distinguished member", 3, "Subsets and binomial coefficients",
        "A team with a named captain can be counted by finding the captain first. "
        "This turns a restriction on the whole team into one simple choice.",
        "Multiplying every team by the same number of possible captains ignores variation in the number of eligible members.",
        _captain,
    )
    yield (
        "Counting subsets by a pivot", 3, "Binomial coefficients and ordering a set",
        "A product of two binomial coefficients often counts choices on opposite sides of a fixed entry. "
        "Look for a position whose value sorts outcomes into disjoint groups.",
        "The pivot belongs to the subset even though neither factor chooses it. Include it when finding the total size.",
        _pivot,
    )
    yield (
        "Inclusion and exclusion for missing symbols", 4, "Powers, binomial coefficients and counting complements",
        "A string can miss several symbols. To see why alternating signs correct repeated subtraction, "
        "pair terms by toggling one missing symbol in the forbidden set.",
        "Forbidding a particular group of symbols still allows other symbols to be absent too. The resulting counts overlap.",
        _required,
    )
    yield (
        "Reflecting the first crossing", 4, "Lattice paths and binomial coefficients",
        "Swap the two types of steps in the prefix ending at the first violation. "
        "A reliable inverse turns the constrained count into a count with a different endpoint.",
        "Touching the boundary is legal. Reflect through the first visit one unit beyond it.",
        _reflection,
    )
    yield (
        "Forcing a triangle by summing degrees", 4, "Graph degrees, neighbor sets and sums of squares",
        "If an edge belongs to no triangle, its endpoints have disjoint neighbor sets. "
        "Summing over the edges brings in squared degrees, which a fixed average bounds from below.",
        "A vertex appears in one inequality per incident edge. Its degree is counted several times.",
        _triangle,
    )
    yield (
        "Long increasing or decreasing subsequences", 4, "The pigeonhole principle and ordered lists",
        "Attach two lengths to each position, both referring to subsequences ending precisely there. "
        "Comparing earlier and later entries shows why the pair of lengths cannot repeat.",
        "A longest subsequence seen anywhere so far may end at the wrong entry and fail to extend.",
        _monotone,
    )
    yield (
        "Two remainders on a prefix", 4, "Prefix sums, remainders and the pigeonhole principle",
        "A consecutive block is a difference between two prefixes. Match the remainders of "
        "both lengths and sums so that a single pair of prefixes handles both requirements.",
        "Forgetting the empty prefix misses blocks beginning at the first entry and can spoil a sharp bound.",
        _prefixes,
    )
    yield (
        "Forcing repeated pairs by double counting", 4, "Unordered pairs and the pigeonhole principle",
        "When groups overlap, count incidences between groups and pairs of their members. "
        "Each group contributes a known number, while a limit per pair bounds the grand total.",
        "A pair may appear in many different groups. Each occurrence must be counted to measure the overlap.",
        _overlap,
    )
