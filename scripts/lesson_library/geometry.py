"""English synthetic geometry for MTAI, with exact arithmetic and construction checks."""

from fractions import Fraction
from math import gcd, isqrt


def _pair(i):
    """Enumerate the 25 by 20 grid diagonally so adjacent examples vary both inputs."""
    if not 0 <= i < 500:
        raise ValueError("Expected an index from 0 to 499")
    row, col = divmod(i, 25)
    return col, (row + 7 * col) % 20


def _tri(a, b, c):
    return min(a + b - c, b + c - a, c + a - b) > 0


def _triples():
    """Distinct integer right triangles, sorted to keep the lengths accessible."""
    triples = set()
    for m in range(2, 27):
        for n in range(1, m):
            if (m - n) % 2 and gcd(m, n) == 1:
                a, b = sorted((m * m - n * n, 2 * m * n))
                c = m * m + n * n
                for k in range(1, 700 // c + 1):
                    triples.add((k * c, k * a, k * b))
    return sorted(triples)


_RIGHT = _triples()


def _exterior(i):
    x, y = _pair(i)
    a, b = 22 + x, 55 + y
    c, outer = 180 - a - b, a + b
    assert min(a, b, c) > 0 and c + outer == 180
    return (
        f"In triangle ABC, ∠BAC = {a}° and ∠ABC = {b}°. Extend BC past C to D. "
        "Find ∠ACB and ∠ACD. Why does the exterior angle equal the sum of the two remote angles?",
        "Write two sums of 180° that both contain the angle at C inside the triangle.",
        f"The angles of ABC sum to 180°, so ∠ACB = 180° − {a}° − {b}° = {c}°. "
        f"Rays CB and CD are opposite, so ∠ACD = 180° − {c}° = {outer}°. "
        "Both sums contain ∠ACB. Removing it from each leaves ∠ACD = ∠BAC + ∠ABC.",
    )


def _isosceles(i):
    x, y = _pair(i)
    a, cut = 30 + 2 * x, 5 + y
    base = (180 - a) // 2
    d = base + cut
    assert a + 2 * base == 180 and 0 < cut < a and d + base + a - cut == 180
    return (
        f"Triangle ABC has AB = AC and ∠BAC = {a}°. Point D is inside segment BC "
        f"and ∠BAD = {cut}°. Find ∠ADC.",
        "Mark the equal base angles. Which angle at D is exterior to triangle ABD?",
        f"Equal sides AB and AC give equal angles at C and B. Each is (180° − {a}°)/2 "
        f"= {base}°. Since D is on BC, ∠ABD = {base}°. Ray DC extends BD, "
        f"so the exterior angle ∠ADC of ABD equals ∠ABD + ∠BAD = {base}° + {cut}° = {d}°.",
    )


def _integer_sides(i):
    x, y = _pair(i)
    a, b = 2 + x, 3 + x + y
    low, high = b - a + 1, a + b - 1
    assert [c for c in range(1, a + b + 2) if _tri(a, b, c)] == list(range(low, high + 1))
    return (
        f"Two sides of a triangle have lengths {a} and {b}. Which positive integers "
        "can be the third side? Count the choices and justify that every one works.",
        "Apply the triangle inequality once to bound the new side above and once to bound it below.",
        f"Write the third length as t. The inequalities t < {a} + {b} and {b} < {a} + t "
        f"give {b-a} < t < {a+b}. The third inequality holds since {b} is already larger than {a}. "
        f"These strict inequalities suffice to form a triangle, so every integer from {low} "
        f"through {high} works. There are {high} − {low} + 1 = {high-low+1} choices.",
    )


def _frame(i):
    x, y = _pair(i)
    w, h, t = 8 + x, 34 + y, 1 + (x + y) % 4
    area = (w + 2 * t) * (h + 2 * t) - w * h
    assert area == 2 * t * (w + h) + 4 * t * t
    return (
        f"A rectangular garden measures {w} m by {h} m. A path {t} m wide runs all the way "
        "around the outside, with square corners. Find the area of the path in two ways.",
        "First subtract two rectangles. Then draw four side strips and mark anything they leave out.",
        f"The outside dimensions are {w+2*t} m by {h+2*t} m because the path extends both "
        f"ends of each dimension. Subtraction gives {w+2*t} × {h+2*t} − {w} × {h} = {area} m². "
        f"The four strips along the garden edges cover 2 × {t} × ({w} + {h}) = {2*t*(w+h)} m². "
        f"Four corner squares add 4 × {t}² = {4*t*t} m², giving {area} m² again.",
    )


def _ladder(i):
    c, a, b = _RIGHT[i]
    assert 0 < a < b < c and c * c == a * a + b * b and _tri(a, b, c)
    return (
        "A vertical wall meets a level floor. In a vertical cross-section perpendicular to the wall, "
        f"a ladder {c} units long rests against the wall with its foot {a} units from the wall. "
        "How high does it reach, and how much higher "
        "could the same ladder reach if placed vertically against the wall?",
        "Mark the right angle at the floor. Which segment is opposite it?",
        f"The ladder is the hypotenuse. If h is the height, the Pythagorean theorem gives "
        f"h² = {c}² − {a}² = {b*b}. A length is positive here, so h = {b}. "
        f"A vertical ladder reaches its full length {c}, a gain of {c} − {b} = {c-b} "
        f"{'unit' if c-b == 1 else 'units'}.",
    )


def _shared_height(i):
    x, y = _pair(i)
    p, q, h = 2 + x, 27 + y, 3 + (x + 2 * y) % 13
    whole, left, right = (p + q) * h, p * h, q * h
    assert left + right == whole and left * q == right * p
    return (
        f"Triangle ABC has area {whole}. Point D lies between B and C with BD = {p} and DC = {q}. "
        "Find the areas of ABD and ACD without measuring an angle.",
        "Drop the perpendicular from A to line BC. Which two bases share this height?",
        f"Both triangles use the same altitude from A. In the formula base × height / 2, "
        f"the factor height / 2 is {whole}/({p} + {q}) = {h} for the whole triangle and both pieces. "
        f"Thus ABD has area {p} × {h} = {left}, and ACD has area {q} × {h} = {right}. "
        f"The areas add up to {whole} as required.",
    )


def _midpoint_quadrilateral(i):
    x, y = _pair(i)
    p, q = 2 * (x + 2), 2 * (y + 27)
    # A rhombus with these perpendicular diagonals gives one realization.
    assert 2 * (p // 2 + q // 2) == p + q and p * q > 0
    return (
        f"A convex quadrilateral ABCD has diagonals AC = {p} and BD = {q}. Join the midpoints "
        "E, F, G, H of AB, BC, CD, DA in that order. Prove EFGH is a parallelogram and find its perimeter.",
        "Draw AC first. In which two triangles can you join midpoints to get a segment parallel to AC?",
        f"In ABC and CDA the midpoint theorem makes EF and GH parallel to AC and each has "
        f"length {p}/2 = {p//2}. In BCD and DAB the same theorem makes FG and HE parallel to BD "
        f"and each has length {q}/2 = {q//2}. Both pairs of opposite sides are parallel, "
        f"so EFGH is a parallelogram. Its perimeter is 2 × ({p//2} + {q//2}) = {p+q}.",
    )


def _arc(i):
    x, y = _pair(i)
    a, b = 11 + x, 31 + y
    arc, other = 2 * (a + b), 180 - a - b
    assert 0 < arc < 180 and arc + 2 * other == 360 and a + b + other == 180
    return (
        f"Points A, B, C, D lie in this order on a circle. The diagonal BD gives "
        f"∠ABD = {a}° and ∠DBC = {b}°. Find the measure of arc ADC and the angle ∠ADC.",
        "At B and D the chord AC subtends angles on opposite sides. Trace the arc each angle intercepts.",
        f"Diagonal BD lies inside ∠ABC, so ∠ABC = {a}° + {b}° = {a+b}°. "
        f"This inscribed angle intercepts arc ADC, which measures twice as much, or {arc}°. "
        f"Angle ADC intercepts the remaining arc ABC, of measure 360° − {arc}° = {360-arc}°. "
        f"Halving that measure gives ∠ADC = {other}°.",
    )


def _parallel(i):
    x, y = _pair(i)
    p, q = 2 + x, 1 + y
    whole = p + q
    assert _tri(3 * whole, 4 * whole, 5 * whole) and 3 * p * (5 * whole) == 3 * whole * (5 * p)
    return (
        f"Point D lies between A and B in triangle ABC, with AD = {3*p}, DB = {3*q}, "
        f"AC = {4*whole} and BC = {5*whole}. The line through D parallel to BC meets AC at E. "
        "Find DE and EC.",
        "Match the small triangle at A to the whole triangle. Which length must you subtract to obtain EC?",
        f"Angles ADE and ABC agree because DE is parallel to BC. The common angle at A gives "
        f"similarity of ADE and ABC. Since AB = {3*whole}, the scale factor is {3*p}/{3*whole}. "
        f"Thus DE = {5*whole} × {3*p}/{3*whole} = {5*p} and AE = {4*whole} × {3*p}/{3*whole} "
        f"= {4*p}. Therefore EC = {4*whole} − {4*p} = {4*q}.",
    )


def _internal(i):
    x, y = _pair(i)
    p, q = x + 12, y + 37
    ab, ac, bc = 3 * p, 3 * q, 2 * (p + q)
    assert _tri(ab, ac, bc) and 2 * p * ac == 2 * q * ab and 2 * p + 2 * q == bc
    return (
        f"In triangle ABC, AB = {ab}, AC = {ac} and BC = {bc}. The internal bisector of ∠BAC "
        "meets BC at D. Find BD and DC. Explain why the side lengths determine the ratio.",
        "Compare the areas of ABD and ACD twice. The perpendiculars from D to AB and AC have equal lengths.",
        "The two smaller triangles have the same altitude to BC, so their area ratio is BD/DC. "
        "D lies on the angle bisector, so its distances to lines AB and AC are equal by congruence "
        f"of the two right triangles with hypotenuse AD. Using those heights gives BD/DC = AB/AC "
        f"= {ab}/{ac}. Since BD + DC = {bc}, we get BD = {bc} × {ab}/({ab} + {ac}) = "
        f"{2*p} and DC = {bc} − {2*p} = {2*q}.",
    )


def _centroid(i):
    x, y = _pair(i)
    p, q = x + 2, y + 2
    bc, h = 3 * p, 6 * q
    area = bc * h // 2
    assert 4 * area == 9 * (4 * p * q) and 2 * bc == 3 * (2 * p)
    return (
        f"Triangle ABC has base BC = {bc} and altitude {h} to that base. Its medians meet at G. "
        "Through G draw a line parallel to BC, meeting AB at E and AC at F. Find EF and the area of AEF.",
        "Draw the median from A. What fraction of its full length lies between A and G?",
        "Let M be the midpoint of BC. The centroid divides each median two thirds of the way from "
        "its vertex, so AG/AM = 2/3. Since EF is parallel to BC, the smaller triangle AEF is similar "
        f"to ABC with that scale factor. Thus EF = 2 × {bc}/3 = {2*p}. "
        f"The full area is {bc} × {h}/2 = {area}. Both base and height scale by 2/3, "
        f"so the area of AEF is {area} × 4/9 = {4*p*q}.",
    )


def _hypotenuse(i):
    x, y = _pair(i)
    b, cut = 32 + x, 9 + y
    a, m = 90 - b, 2 * b
    p = 180 - a - cut
    assert 0 < cut < m and 2 * a + m == 180 and 180 - p + (m - cut) + a == 180
    return (
        f"Triangle ABC is right at A and ∠ABC = {b}°. Let M be the midpoint of BC. "
        f"Point P lies between A and C and ∠AMP = {cut}°. Find ∠APM.",
        "Think of BC as a diameter. Which two sides of AMC are radii?",
        f"Since ∠BAC is right, A lies on the circle with diameter BC. Its center is M, "
        f"so MA = MC. The angle at C is 90° − {b}° = {a}°, so ∠MAC = ∠MCA = {a}°. "
        f"Since P lies on AC, ∠MAP is also {a}°. Subtracting both known angles in AMP gives "
        f"∠APM = 180° − {a}° − {cut}° = {p}°.",
    )


def _incircle(i):
    x, y = _pair(i)
    a, b, c = x + 2, y + 3, 4 + (x + 3 * y) % 13
    ab, bc, ca = a + b, b + c, c + a
    assert _tri(ab, bc, ca) and ab + ca - bc == 2 * a and bc + ab - ca == 2 * b
    return (
        f"A triangle has AB = {ab}, BC = {bc} and CA = {ca}. Its incircle touches AB, BC "
        "and CA at P, Q and R respectively. Find AP and BQ.",
        "Write each side as the sum of its two tangent segments. Look for a way to cancel two lengths.",
        "Two tangents from one point have equal lengths. Indeed, the right triangles formed "
        "by the center, that point and the contact points have equal radii and a shared hypotenuse. "
        f"So AP = AR, BP = BQ and CQ = CR. Adding AB and AC and subtracting BC cancels the "
        f"segments from B and C, leaving 2 × AP = {ab} + {ca} − {bc} = {2*a}. "
        f"Thus AP = {a} and BQ = BP = {ab} − {a} = {b}.",
    )


def _chords(i):
    x, y = _pair(i)
    a, b = x + 2, y + 27
    r2 = a * a + b * b
    assert isqrt(r2 - a * a) == b and isqrt(r2 - b * b) == a and 0 < a < b
    return (
        f"In a circle of radius √{r2}, parallel chords AB and CD have lengths {2*a} and {2*b}. "
        "They are on opposite sides of the center O. Find the distance between their lines.",
        "Draw the common perpendicular through O. How much of each chord lies on each side of that line?",
        f"The perpendicular from O bisects each chord because the radii to its endpoints are equal. "
        f"The half chords have lengths {a} and {b}. By the Pythagorean theorem the squared distances "
        f"from O to the two lines are {r2} − {a}² = {b*b} and {r2} − {b}² = {a*a}. "
        f"The lines lie on opposite sides of O, so their separation is {b} + {a} = {a+b}.",
    )


def _altitude(i):
    x, y = _pair(i)
    a, b = 2 + x, 27 + y
    p, q, h = a * a, b * b, a * b
    area = Fraction((p + q) * h, 2)
    assert h * h == p * q and (p * p + h * h) + (q * q + h * h) == (p + q) ** 2
    return (
        f"In triangle ABC right at A, the altitude AD meets BC at D with BD = {p} and DC = {q}. "
        "Find AD and the area of ABC.",
        "Both smaller triangles have a right angle. Compare ∠BAD with ∠ACD.",
        "Angles BAD and ACD are each complementary to ∠ABC. The angles at D are right, so "
        f"triangles BAD and ACD are similar in that order. Their corresponding sides give "
        f"BD/AD = AD/DC. Thus AD² = {p} × {q} = {h*h}, and the positive root gives AD = {h}. "
        f"Using BC as the base, the area is ({p} + {q}) × {h}/2 = {area}.",
    )


def _crossed(i):
    x, y = _pair(i)
    a, b = x + 2, y + 27
    c, d = 2 * a, 2 * b
    # Place A, B on one axis and C, D on the other. Equal products give one circle.
    assert a * d == c * b and min(a, b, c, d) > 0
    return (
        f"Chords AB and CD intersect at P inside a circle. Given PA = {a}, PB = {d} and "
        f"PC = {c}, find PD. Derive the product relation using angles.",
        "Compare APC with DPB. Mark vertical angles at P, then look for angles subtending arc AD.",
        "Angles APC and DPB are vertical angles. Also ∠ACP = ∠ACD and ∠DBP = ∠DBA. "
        "The last two inscribed angles see the same arc AD because the chord endpoints alternate. "
        "Thus APC and DPB are similar in that order, giving PA/PD = PC/PB. "
        f"Hence PD = PA × PB/PC = {a} × {d}/{c} = {b}.",
    )


def _outside(i):
    x, y = _pair(i)
    u, v = 2 + x, 27 + y
    pa, pb, pt = u * u, v * v, u * v
    assert pb > pa and (pa + pb) ** 2 - (pb - pa) ** 2 == 4 * pt * pt
    return (
        f"A ray from P meets a circle first at A and then at B. Given PA = {pa} and AB = {pb-pa}, "
        "find the length PT of a tangent from P to the circle, where T is its contact point.",
        "Draw the center O and the midpoint M of AB. Subtract the squares of the radius and PO in the correct order.",
        "Let O be the center and M the midpoint of AB. The perpendicular from O bisects the chord, "
        "so PO² − OA² = PM² − AM² by Pythagoras. This also holds for a diameter, when O = M. "
        "Since OT is perpendicular to PT and OT = OA, we have PT² = PO² − OA². "
        f"Factoring gives PT² = (PM − AM)(PM + AM) = PA × PB = {pa} × {pb} = {pt*pt}. "
        f"Here PB = {pa} + {pb-pa} = {pb}. The positive square root gives PT = {pt}.",
    )


def _median(i):
    x, y = _pair(i)
    m, h, t = 4 + x, 4 + y, 1 + (x + y) % 3
    ab2, ac2 = (m + t) ** 2 + h * h, (m - t) ** 2 + h * h
    answer = t * t + h * h
    assert 0 < t < m and h > 0 and ab2 + ac2 == 2 * (answer + m * m)
    return (
        f"In triangle ABC, BC = {2*m}, AB² = {ab2} and AC² = {ac2}. The perpendicular from A "
        "to BC meets the side at H. Let M be the midpoint of BC. Find AM² without taking any square roots.",
        "One of BH and CH exceeds BM by HM and the other falls short by HM. Add two Pythagorean equations.",
        f"Put t = HM. In some order the base segments BH and CH are {m} + t and {m} − t. "
        f"By Pythagoras, AB² + AC² = 2 × AH² + ({m} + t)² + ({m} − t)². The linear terms "
        f"cancel, leaving 2 × (AH² + t² + {m}²). Since AH² + t² = AM², we obtain "
        f"AM² = ({ab2} + {ac2})/2 − {m}² = {answer}.",
    )


def _equilateral(i):
    x, y = _pair(i)
    a, b, c = x + 2, y + 27, 5 + (3 * x + y) % 17
    h = a + b + c
    # Positive barycentric weights a/h, b/h and c/h realize exactly these distances.
    assert sum(Fraction(k, h) for k in (a, b, c)) == 1 and min(a, b, c) > 0
    return (
        f"An equilateral triangle ABC has altitude {h}. An interior point P has perpendicular "
        f"distances {a} and {b} from lines AB and BC respectively. Find its distance from CA. "
        "Explain what stays constant when P moves inside the triangle.",
        "Join P to the vertices. In the three area formulas, which factor is always the same?",
        f"Write s for the common side and d for the missing distance. Triangles PAB, PBC and PCA "
        f"tile ABC, so their areas sum to s × ({a} + {b} + d)/2. The whole area equals s × {h}/2. "
        f"Canceling s/2 gives d = {h} − {a} − {b} = {c}. The same argument for any interior "
        "point proves that the three distances always add up to the altitude.",
    )


def _external(i):
    x, y = _pair(i)
    p, q = x + 12, y + 37
    ab, ac, bc = 3 * q, 3 * p, 2 * (p + q)
    dc = Fraction(ac * bc, ab - ac)
    assert _tri(ab, ac, bc) and dc > 0 and (bc + dc) * ac == dc * ab
    return (
        f"In triangle ABC, AB = {ab}, AC = {ac} and BC = {bc}. The external angle bisector "
        "at A meets the extension of BC beyond C at D. Find DC by comparing areas.",
        "Compare ABD and ACD using bases on line BC, then bases on lines AB and AC. Write BD in terms of DC.",
        "Since D is on the external angle bisector, it is equally far from lines AB and AC. "
        "This follows by dropping perpendiculars to those lines and comparing the right triangles "
        "with common hypotenuse AD and equal angles at A. Thus the area ratio of ABD to ACD is "
        f"{ab}/{ac}. Their common height from A also makes this ratio BD/DC. With t = DC, "
        f"we have ({bc} + t)/t = {ab}/{ac}, since C is between B and D. Multiplying through gives "
        f"{ab-ac}t = {ac*bc}, so DC = {dc}.",
    )


def _trapezoid(i):
    x, y = _pair(i)
    u, v = x + 2, y + 27
    # Bases 2u, 2v with height u+v realize the given areas.
    assert (u + v) ** 2 == u * u + v * v + 2 * u * v and (u * v) ** 2 == u * u * v * v
    return (
        "In a convex trapezoid ABCD with AB parallel to CD, the diagonals meet at O. "
        f"Triangles AOB and COD have areas {u*u} and {v*v} respectively. Find the area of ABCD.",
        "First find the side ratio of the two similar triangles. Then compare pairs of triangles with a common altitude.",
        "Vertical angles at O and alternate interior angles give similar triangles AOB and COD. "
        f"The ratio of areas is the square of the side ratio, so AO/OC = BO/OD = {u}/{v}. "
        f"With bases AO and OC and a common height from B, the area of BOC is {u*u} × {v}/{u} = {u*v}. "
        f"Using BO and OD with a common height from A gives the same area for AOD. "
        f"The four pieces give a total of {u*u} + 2 × {u*v} + {v*v} = {(u+v)**2}.",
    )


def _ceva(i):
    x, y = _pair(i)
    bd, dc = x + 2, y + 27
    ce, ea = bd + 5, dc - 5
    ratio = Fraction(dc * ea, bd * ce)
    assert _tri(bd + dc, ce + ea, bd + dc) and ratio * Fraction(bd, dc) * Fraction(ce, ea) == 1
    return (
        f"Points D and E lie inside sides BC and CA of triangle ABC, with BD = {bd}, DC = {dc}, "
        f"CE = {ce} and EA = {ea}. Segments AD and BE meet at P. Ray CP meets AB at F. "
        "Find AF/FB using areas.",
        "The triangles PAB and PAC have the same base PA. Compare their heights by looking at where line PA cuts BC.",
        "Let X, Y and Z be the areas of PBC, PCA and PAB respectively. The distances of B and C "
        "to line AD are proportional to BD and DC, by similar right triangles with vertex D "
        f"(or directly if AD is perpendicular to BC). Hence Z/Y = BD/DC = {bd}/{dc} using base PA. "
        f"Likewise base PB gives X/Z = CE/EA = {ce}/{ea}, and base PC gives Y/X = AF/FB. "
        f"Multiplication cancels all three areas, so AF/FB = ({dc} × {ea})/({bd} × {ce}) = {ratio}.",
    )


def _reflection(i):
    c, total, gap = _RIGHT[i]
    a = 1 + i % (total - 1)
    b = total - a
    assert min(a, b, gap) > 0 and (a + b) ** 2 + gap * gap == c * c
    return (
        f"Points A and B lie on the same side of a line. Their perpendicular distances from it are "
        f"{a} and {b} respectively, and the feet of the perpendiculars are {gap} units apart. "
        "Where should P on the line be chosen to minimize AP + PB, and what is the minimum?",
        "Reflect one endpoint. Which distances to P are preserved, and when does the triangle inequality become an equality?",
        "Reflect A across the line to A′. The line is the perpendicular bisector of AA′, so AP = A′P "
        "for every allowed P. The triangle inequality gives A′P + PB ≥ A′B. Segment A′B crosses "
        "the line once because its endpoints are on opposite sides. Choose that intersection for P "
        f"to attain equality. The perpendicular separation is {a} + {b} = {total} and the parallel "
        f"separation is {gap}. Pythagoras gives a minimum of √({total}² + {gap}²) = {c}.",
    )


def _equilateral_circle(i):
    x, y = _pair(i)
    b, c = x + 2, y + 27
    # A 120° angle between PB and PC gives BC² = b² + bc + c².
    side2 = b * b + b * c + c * c
    assert side2 == (b + c) ** 2 - b * c and (b - c) ** 2 < side2 < (b + c) ** 2
    return (
        "ABC is equilateral. P lies on the open arc BC of its circumcircle "
        f"that avoids A. Given PB = {b} and PC = {c}, find PA. Prove your answer without "
        "using a formula for the diagonals of a cyclic quadrilateral.",
        "Find ∠BPA. Draw an equilateral triangle on PB on the same side of line PB as A. Where is its third vertex?",
        "Since P and C see chord BA from the same side, ∠BPA = ∠BCA = 60°. Draw the ray from B "
        "making 60° with BP toward BA. It lies inside ∠PBA because BC is inside that angle and "
        "∠CBA = 60°. Let the ray meet segment PA at Q. Now PBQ has two 60° angles, so it is "
        "equilateral. Subtracting 60° from ∠PBA gives ∠QBA = ∠PBC. Since BQ = BP and BA = BC, "
        "triangles QBA and PBC are congruent by side, angle, side. Thus QA = PC and PQ = PB. "
        f"Adding along PA gives PA = {b} + {c} = {b+c}.",
    )


def _three_circles(i):
    x, y = _pair(i)
    u, v = x + 2, y + 27
    w = Fraction(u * v, u + v)
    assert 0 < w < u < v and 2 * u * w + 2 * v * w == 2 * u * v
    for a, b in ((u, w), (v, w), (u, v)):
        assert (2 * a * b) ** 2 + (a * a - b * b) ** 2 == (a * a + b * b) ** 2
    return (
        f"Two externally tangent circles of radii {u*u} and {v*v} touch the same line at A and B "
        "from the same side. A third circle on that side touches the line between A and B "
        "and is externally tangent to both circles. Find its radius.",
        "Join the centers of two touching circles. Use their vertical separation to find the distance between their contact points on the line.",
        "For radii r and s the centers are r + s apart. Their perpendicular distances to the line "
        "differ by the absolute difference of r and s. By Pythagoras the squared distance along "
        "the line is (r + s)² − (r − s)² = 4rs. Thus the contact points are 2√(rs) apart. "
        f"Here AB = 2 × {u} × {v} = {2*u*v}. Write the third radius as t² with t positive. "
        f"The two smaller distances sum to AB, giving {2*u}t + {2*v}t = {2*u*v}. "
        f"Thus t = {w} and the radius is {w*w}.",
    )


def units():
    """Yield the curriculum in order, with the prerequisites and teaching notes."""
    yield (
        "Exterior angles", 1, "Angles on a line and the angle sum of a triangle",
        "Extending a side gives two ways to make 180°. Removing a shared angle turns two sums into one useful equality.",
        "The interior angle at the extended vertex is adjacent to the exterior angle. The other two angles are the remote ones.",
        _exterior,
    )
    yield (
        "Splitting an isosceles triangle", 1, "Equal base angles and exterior angles",
        "An unknown angle can sit beside a triangle whose other two angles are easy to find. Trace the three sides of that smaller triangle.",
        "An arbitrary line from the apex can divide the apex angle unevenly. Look for a reason before marking two equal angles.",
        _isosceles,
    )
    yield (
        "Which lengths form a triangle?", 1, "Ordering numbers and strict inequalities",
        "Imagine rotating two rigid rods joined at one end. The distance between their free ends lies strictly between the difference and the sum whenever the triangle has positive area.",
        "At either endpoint all three vertices lie on a line. Count only integers strictly inside the interval.",
        _integer_sides,
    )
    yield (
        "Counting the corners of a border", 1, "Area of a rectangle",
        "Subtraction treats a border as one piece. Cutting it into strips and squares explains exactly where the extra area comes from.",
        "Multiplying the original perimeter by the width leaves out four corner squares. Extending every strip at both ends counts those squares twice.",
        _frame,
    )
    yield (
        "A ladder against a wall", 1, "Right angles, squares and square roots",
        "In a right triangle the square on the hypotenuse has the same area as the squares on both legs combined. Locate the hypotenuse before choosing the equation.",
        "The longest side faces the right angle. The upright leg can be shorter than the ladder even if it looks very steep.",
        _ladder,
    )
    yield (
        "One altitude, two areas", 1, "Area of a triangle",
        "A shared height turns a comparison of areas into a comparison of base lengths. This works even if the perpendicular falls beyond the base.",
        "The altitude must be perpendicular to the line carrying both bases. A slanted segment from the opposite vertex may give a different length.",
        _shared_height,
    )
    yield (
        "The midpoint parallelogram", 2, "Parallel lines and the triangle midpoint theorem",
        "Draw a diagonal to turn two neighboring sides of a quadrilateral into sides of a triangle. Their midpoint segment is parallel to the diagonal and half as long.",
        "Each midpoint segment corresponds to a diagonal of the original figure. Using the original outside edges can give a different perimeter.",
        _midpoint_quadrilateral,
    )
    yield (
        "Two views of a chord", 2, "Inscribed angles and arc measure",
        "An angle on a circle measures half the arc between its endpoints that avoids its vertex. Angles subtended by the same chord from opposite sides intercept two arcs whose measures add up to 360°.",
        "The arc named by three letters goes through the middle letter. An inscribed angle with the same three letters sees the other arc.",
        _arc,
    )
    yield (
        "A parallel cut across a triangle", 2, "Similarity by two angles",
        "A parallel line preserves corresponding angles. Use the repeated angles to put both triangles in matching vertex order before comparing lengths.",
        "The scale factor compares corresponding sides of the two triangles. An isolated lower piece is only part of a side of the large triangle.",
        _parallel,
    )
    yield (
        "Why an angle bisector divides a side in a ratio", 2, "Equal distances to the arms of an angle and triangle area",
        "Two triangles can have equal heights in two different directions. Express their area ratio with both choices of base to connect the side lengths.",
        "Equal angles at a vertex force a midpoint on the opposite side only when the adjacent sides are equal.",
        _internal,
    )
    yield (
        "A parallel through the centroid", 2, "The centroid theorem and similarity",
        "The medians meet two thirds of the way from each vertex to the opposite midpoint. A parallel through that point transfers the same fraction to the other lengths.",
        "Areas change in two directions. Apply the length scale to both the base and the height.",
        _centroid,
    )
    yield (
        "The midpoint of a hypotenuse", 2, "The angle in a semicircle and equal base angles",
        "A right triangle comes with a circle whose diameter is the hypotenuse. Joining its midpoint to the right angle creates two isosceles triangles.",
        "Read the order of the letters in each angle. A ray to a point on a side can replace a side ray only when they point in the same direction.",
        _hypotenuse,
    )
    yield (
        "Lengths around an incircle", 2, "Radii perpendicular to tangents at contact points and right triangle congruence",
        "An incircle touches all three sides. Each vertex supplies two equal tangent lengths, so three unknown lengths account for the entire perimeter.",
        "The equal segments start at the same vertex. A contact point need not bisect its side.",
        _incircle,
    )
    yield (
        "Measuring the gap between chords", 3, "Perpendicular bisectors and the Pythagorean theorem",
        "The perpendicular from the center to a chord makes a right triangle with one radius and half the chord. Parallel chords share the direction of this perpendicular.",
        "On opposite sides of the center the two offsets add. For chords on the same side one would take their difference.",
        _chords,
    )
    yield (
        "The altitude as a geometric mean", 3, "Complementary angles and similar triangles",
        "Dropping the altitude to a hypotenuse creates two smaller copies of the original shape. The altitude plays a different role in each copy.",
        "Match the angles before matching the sides. Reversing just one ratio changes a product into an incorrect quotient.",
        _altitude,
    )
    yield (
        "Products on intersecting chords", 3, "Vertical angles and inscribed angles on the same arc",
        "Join opposite endpoints of intersecting chords to reveal two triangles with a shared pair of vertical angles. A second angle match converts similarity into a product.",
        "The two factors on each side of the product must lie along a single chord. Pairing adjacent pieces mixes the chords.",
        _crossed,
    )
    yield (
        "One tangent and one secant", 3, "Radii perpendicular to tangents at contact points, perpendicular bisectors and difference of squares",
        "The center and the midpoint of the chord reveal two right triangles with a shared leg. Subtract their equations to eliminate the unknown height.",
        "Measure both distances along the secant from the exterior point. The part inside the circle alone is too short for the longer factor.",
        _outside,
    )
    yield (
        "A median from squared lengths", 3, "The Pythagorean theorem and expansion of a square",
        "Dropping a perpendicular creates two base lengths equally far from half the base. Adding their squares cancels the terms linear in the offset.",
        "A median divides the base equally. Its foot can differ from the foot of the perpendicular.",
        _median,
    )
    yield (
        "A constant sum inside an equilateral triangle", 3, "Partitioning triangle areas",
        "Adding areas turns three distances into a single expression. Equal side lengths let you factor out the same base from all three pieces.",
        "The three smaller triangles must cover the large triangle exactly once. Moving the point outside breaks that argument.",
        _equilateral,
    )
    yield (
        "The external angle bisector", 4, "Angle bisectors, perpendicular distances and area ratios",
        "A point on either bisector is equally distant from the two side lines. Compare areas again when the meeting point moves beyond the opposite side.",
        "Check the order on the extended line first. With C between B and D, the segment BD already contains DC.",
        _external,
    )
    yield (
        "Four areas inside a trapezoid", 4, "Similarity, area scaling and common altitudes",
        "Parallel bases give two similar triangles. Their areas determine the diagonal ratios, which in turn determine the other two areas by a shared height.",
        "Take a square root when passing from the ratio of similar areas to a length ratio. A shared height uses the length ratio directly.",
        _trapezoid,
    )
    yield (
        "Three lines through one point", 4, "Area ratios and similar right triangles",
        "A line from a vertex to the opposite side is a cevian. Three cevians meeting inside the triangle create three area ratios that cancel in a product. This is the area proof of Ceva’s theorem.",
        "Follow a consistent direction around the three sides. Flipping just one ratio prevents the areas from canceling.",
        _ceva,
    )
    yield (
        "The shortest path via a line", 4, "Reflection, the triangle inequality and the Pythagorean theorem",
        "Reflect one endpoint to turn a broken path into two segments whose endpoints lie on opposite sides of a line. Now a straight segment can meet the constraint.",
        "A lower bound becomes a minimum only after you exhibit an allowed point attaining it.",
        _reflection,
    )
    yield (
        "An equilateral triangle on a circle", 4, "Inscribed angles, equilateral triangles and congruence",
        "A 60° angle offers a way to copy a length onto a different line. Try building an equilateral triangle that splits the length you seek into two familiar pieces.",
        "There are two choices for the third vertex of an equilateral triangle on a segment. Use the arc order to place it on the desired diagonal.",
        _equilateral_circle,
    )
    yield (
        "Three circles on a common tangent", 4, "External tangency, the Pythagorean theorem and positive roots",
        "Perpendicular radii to the common tangent are parallel. The distance between centers depends on a sum of radii, while their difference gives the perpendicular separation.",
        "The order of contact points determines which distances add. Solve first for the positive square root of the unknown radius and remember to square it.",
        _three_circles,
    )
