"""Proof 002 synthetic geometry curriculum and exact construction checks.

Each family has a synthetic proof and a separate arithmetic witness. Coordinates
in the witness mean (x, y * sqrt(h)), so arbitrary integer-sided triangles,
their centers and their projections need only rational arithmetic. A few
universal statements also use polynomial identities or strict inequalities.
The checks certify these specific templates, not arbitrary English proofs.
"""

from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, product
from math import gcd


def _require(*claims):
    if not all(claims):
        raise ValueError("invalid geometry certificate")


@dataclass(frozen=True)
class _Point:
    x: Q
    y: Q

    def __add__(self, v):
        return _Point(self.x + v.x, self.y + v.y)

    def __sub__(self, v):
        return _Point(self.x - v.x, self.y - v.y)

    def __mul__(self, k):
        return _Point(self.x * k, self.y * k)


_O = _Point(0, 0)
_U = _Point(1, 0)


def _dot(u, v, h=1):
    return u.x * v.x + h * u.y * v.y


def _cross(u, v):
    return u.x * v.y - u.y * v.x


def _sq(a, b, h=1):
    return _dot(a - b, a - b, h)


def _area(a, b, c):
    """Twice the area divided by sqrt(h)."""
    return abs(_cross(b - a, c - a))


def _mix(a, b, t):
    return a + (b - a) * t


def _inside(p, a, b):
    return _area(p, a, b) == 0 and _dot(p - a, p - b) < 0


def _meet(a, b, c, d):
    den = _cross(b - a, d - c)
    _require(den != 0)
    x = _mix(a, b, Q(_cross(c - a, d - c), den))
    _require(_area(x, a, b) == _area(x, c, d) == 0)
    return x


def _foot(p, a, b, h=1):
    _require(a != b)
    x = _mix(a, b, Q(_dot(p - a, b - a, h), _sq(a, b, h)))
    _require(_dot(p - x, b - a, h) == 0)
    return x


def _triangle(a, b, c):
    x = Q(c*c + a*a - b*b, 2*a)
    h = c*c - x*x
    A, B, C = _Point(x, 1), _O, _Point(a, 0)
    _require(h > 0, _sq(A, B, h) == c*c, _sq(A, C, h) == b*b)
    return A, B, C, h


def _center(A, B, C, h):
    u, v = A - B, C - B
    s, t = _sq(A, B, h), _sq(C, B, h)
    den = 2 * _cross(u, v)
    _require(den != 0)
    O = B + _Point(Q(s*v.y - t*u.y, den), Q(t*u.x - s*v.x, h*den))
    _require(_sq(O, A, h) == _sq(O, B, h) == _sq(O, C, h) > 0)
    return O


def _incircle(A, B, C, h, a, b, c):
    I = (A*a + B*b + C*c) * Q(1, a+b+c)
    X, Y, Z = (_foot(I, U, V, h) for U, V in ((A, B), (A, C), (B, C)))
    _require(_inside(X, A, B), _inside(Y, A, C), _inside(Z, B, C),
             _sq(I, X, h) == _sq(I, Y, h) == _sq(I, Z, h) > 0,
             _sq(A, X, h) == _sq(A, Y, h), _sq(B, X, h) == _sq(B, Z, h),
             _sq(C, Y, h) == _sq(C, Z, h))
    return I, X, Y, Z


def _altitude(p, q):
    result = p*q
    A, B, C, D = _Point(p, 1), _O, _Point(p+q, 0), _Point(p, 0)
    h = result
    E, F = _foot(D, A, B, h), _foot(D, A, C, h)
    _require(_inside(D, B, C), _inside(E, A, B), _inside(F, A, C),
             _dot(B-A, C-A, h) == _dot(A-D, C-B, h) == 0,
             _sq(B, D) == p*p, _sq(D, C) == q*q, A+D == E+F,
             _sq(E, F, h) == _sq(A, D, h) == result)
    return (
        f"Triangle ABC is right-angled at A. Its altitude AD to BC has BD = {p} "
        f"and DC = {q}. The feet of the perpendiculars from D to AB and AC "
        "are E and F respectively. Determine EF^2 and prove your answer.",
        [
            "These data are possible. Put D between B and C at the given distances. "
            "The perpendicular at D meets the circle with diameter BC off the base "
            "since D is inside the circle. Either intersection gives a right angle at A.",
            "Angles BAD and ACD are both complementary to ABC, and the angles at D "
            "are right angles. Thus triangles BDA and ADC are similar, with BD "
            "corresponding to AD and AD to DC.",
            f"Consequently BD/AD = AD/DC. The lengths are positive, so AD^2 = "
            f"BD times DC = {p} times {q} = {result}.",
            "Since AB and AC are perpendicular, DE is parallel to AC and DF to AB. "
            "The parallels through the interior point D of BC meet the other two sides "
            "strictly between their endpoints. Hence AEDF is a rectangle.",
            f"Its diagonals AD and EF are equal by congruence of the right triangles "
            f"on the same two side lengths. It follows that EF^2 = {result}.",
        ],
    )


def _band(p, q):
    u, v = Q(1, 1+p+q), Q(1+p, 1+p+q)
    frac = v*v - u*u
    answer = 12*frac/(1-frac)
    A, B, C = _O, _U, _Point(0, 1)
    D, E, F, G = B*u, B*v, C*u, C*v
    middle = _area(D, E, G) + _area(D, G, F)
    outside = _area(A, D, F) + _area(E, B, C) + _area(E, C, G)
    height = 24/outside
    _require(0 < u < v < 1, (v-u) == p*u, (1-v) == q*u,
             _cross(F-D, C-B) == _cross(G-E, C-B) == 0,
             middle == frac, outside + middle == 1, height*outside == 24,
             height*middle == 2*answer)
    return (
        f"On side AB of triangle ABC the points A,D,E,B occur in that order, "
        f"with AD:DE:EB = 1:{p}:{q}. The parallels to BC through D and E meet AC "
        "at F and G respectively. The combined area of ADF and EBCG is 12. "
        "Determine the area of DEGF with proof.",
        [
            "Since D is closer to A than E, the two parallels cut AC in the order "
            "A,F,G,C. In particular the region between them is the difference "
            "of triangles AEG and ADF.",
            f"The whole side AB contains {1+p+q} equal parts in the given division. "
            f"Thus AD/AB = {u} and AE/AB = {v}. Parallelism gives both smaller "
            "triangles the same corresponding angles as ABC.",
            f"With S the area of ABC, the two areas are ({u})^2 S and ({v})^2 S. "
            "Indeed both the base and the perpendicular height scale by the "
            f"similarity ratio. Subtraction gives area {frac} times S for DEGF.",
            f"The remaining two pieces account for the fraction {1-frac} of S. "
            f"This is positive, so S is forced to be {12/(1-frac)}. Such an area "
            "is attainable by scaling any triangle with the indicated cuts.",
            f"Subtracting the given outside area of 12 gives {answer} for DEGF.",
        ],
    )


def _contacts(a, b, c):
    x = Q(b+c-a, 2)
    answer = x*x/(b*c)
    A, B, C, h = _triangle(a, b, c)
    _, X, Y, Z = _incircle(A, B, C, h, a, b, c)
    _require(_sq(A, X, h) == x*x, _sq(B, Z, h) == (c-x)**2,
             _sq(C, Z, h) == (b-x)**2, _area(A, X, Y) == answer*_area(A, B, C))
    return (
        f"In triangle ABC, BC = {a}, CA = {b} and AB = {c}. Its incircle "
        "touches AB at X and AC at Y. What fraction of the area of ABC does "
        "AXY occupy? Prove the fraction is forced.",
        [
            f"The largest length {c} is less than the sum {a+b} of the other "
            "two, so the sides form a nondegenerate triangle. Write I for the "
            "incenter and Z for the contact on BC.",
            "Radii to points of tangency are perpendicular to the sides. The right "
            "triangles AXI and AYI have common hypotenuse AI and equal radii IX and IY. "
            "Thus AX = AY. The same argument at B and C gives BX = BZ and CY = CZ.",
            f"Set x = AX. Adding the two sides through A and subtracting BC cancels "
            f"both tangent lengths from B and C. Hence 2x = {c} + {b} - {a}, "
            f"giving x = {x}.",
            "Triangles AXY and ABY have the same altitude from Y to AB. Triangles "
            "ABY and ABC likewise share the altitude from B to AC. Multiplying "
            "these two base ratios gives the desired area ratio.",
            f"It equals (AX/AB)(AY/AC) = ({x})^2/({c} times {b}) = {answer}.",
        ],
    )


def _trapezoid(p, q):
    t, answer = Q(p, p+q), Q(2*p*q, p+q)
    A, B, C, D = _Point(0, 1), _Point(p, 1), _Point(q, 0), _O
    O = _meet(A, C, B, D)
    E, F = _meet(A, D, O, O+_U), _meet(B, C, O, O+_U)
    _require(O == _mix(A, C, t) == _mix(B, D, t),
             _inside(E, A, D), _inside(F, B, C), _inside(O, E, F),
             _sq(E, O) == _sq(O, F) == (q*t)**2, _sq(E, F) == answer**2)
    return (
        f"Convex trapezoid ABCD has AB parallel to CD, with AB = {p} "
        f"and CD = {q}. The diagonals intersect at O. The parallel to AB through O "
        "meets AD at E and BC at F. Determine EF and prove it is independent of "
        "the angles of the trapezoid.",
        [
            "The bases can be placed on two distinct parallel lines with their "
            "left ends joined and their right ends joined. In any such convex "
            "trapezoid O is interior, so the cross section has E,O,F in that order.",
            f"Triangles AOB and COD have equal vertical angles at O and equal alternate "
            f"angles along AC. Their similarity gives AO/OC = BO/OD = AB/CD = {p}/{q}.",
            f"Since O lies on both diagonal segments, adding the parts of each gives "
            f"AO/AC = BO/BD = {t}.",
            "In triangle ADC the segment EO is parallel to DC, so EO/CD = AO/AC. "
            "In triangle BCD the segment FO is parallel to CD, so FO/CD = BO/BD. "
            "These proportions use the two different diagonals.",
            f"Both parts of EF therefore have length {q*t}. Adding them yields "
            f"EF = {answer} for every permissible placement of the bases.",
        ],
    )


def _bisector_chord(p, q):
    t = Q(p*q, p+q)
    power = Q(p*q*(p*p+q*q), (p+q)**2)
    answer = power**2/(2*t*t)
    A, B, C = _O, _Point(p, 0), _Point(0, q)
    D = _meet(A, _Point(1, 1), B, C)
    O = _center(A, B, C, 1)
    E = _foot(O, A, D)*2-A  # Reflect A across the chord midpoint.
    _require(O == _mix(B, C, Q(1, 2)), D == _Point(t, t),
             _inside(D, B, C), _inside(D, A, E), _sq(E, O) == _sq(A, O),
             _sq(D, B)*q*q == _sq(D, C)*p*p,
             _sq(D, B)*_sq(D, C) == power**2, _sq(D, A) == 2*t*t,
             _sq(D, E) == answer)
    return (
        f"Triangle ABC is right-angled at A, with AB = {p} and AC = {q}. "
        "The internal bisector at A meets BC at D and the circumcircle of ABC "
        "again at E. Determine DE^2 with proof.",
        [
            "The two positive legs determine a right triangle. The internal bisector "
            "crosses the open segment BC, which is inside the circumcircle except at "
            "its endpoints. Thus the ray through D exits the circle at E beyond D.",
            f"The bisector theorem gives BD/DC = AB/AC = {p}/{q}. Resolving BC "
            f"into these parts and using BC^2 = {p*p+q*q} gives "
            f"BD times DC = {p*q} BC^2/{(p+q)**2} = {power}.",
            "Drop perpendiculars from D to AB and AC. Their feet, A and D form "
            "a rectangle, and the distances from D to the two legs are equal "
            "because D lies on the internal bisector. This rectangle is a square.",
            f"Its side parallel to AC has length AC times BD/BC by similarity at B. "
            f"This gives side {t} and diagonal AD satisfying AD^2 = {2*t*t}.",
            "Chords AE and BC intersect inside the circle, so AD times DE equals "
            f"BD times DC. Squaring and dividing by the positive AD^2 gives DE^2 = {answer}.",
        ],
    )


def _crossed(p, q):
    n = p*q+p+1
    cdx, cex, cde = Q(p*q, n*(p+1)), Q(q, n*(q+1)), Q(q, (p+1)*(q+1))
    answer = cdx+cex-cde
    A, B, C = _Point(0, 1), _U, _O
    D, E = _mix(B, C, Q(p, p+1)), _mix(C, A, Q(q, q+1))
    X = _meet(A, D, B, E)
    _require(_inside(X, A, D), _inside(X, B, E), _inside(_meet(C, X, D, E), D, E),
             _inside(_meet(C, X, D, E), C, X),
             _area(A, B, X) == Q(p, n), _area(B, C, X) == Q(p*q, n),
             _area(C, A, X) == Q(1, n), _area(C, D, X) == cdx,
             _area(C, E, X) == cex, _area(C, D, E) == cde,
             _area(D, E, X) == answer > 0)
    return (
        f"In triangle ABC, D is on BC with BD:DC = {p}:1 and E is on CA with "
        f"CE:EA = {q}:1. Segments AD and BE meet at X. Determine the fraction "
        "of the area of ABC covered by triangle DEX and prove your result.",
        [
            "Use brackets for areas and take [ABC] as one unit. The endpoints of BE "
            "are on opposite sides of AD, so X lies inside both segments. Likewise "
            "DE separates C from A and B, and X is on the A side of DE since it lies "
            "strictly between D and A.",
            f"Triangles ABX and ACX share base AX. The heights from B and C to AD "
            f"are in ratio BD/DC = {p} by similarity of the right triangles at D "
            "or directly if BC is perpendicular to AD.",
            f"Using base BX in the same way gives [BCX]/[BAX] = CE/EA = {q}. "
            f"Hence [ABX], [BCX], [CAX] are proportional to {p}, {p*q}, 1. "
            f"Their sum is one, so the common multiplier is 1/{n}.",
            f"Taking base fractions along BC and CA gives [CDX] = {cdx} and "
            f"[CEX] = {cex}. Applying both base fractions to ABC gives [CDE] = {cde}.",
            "The diagonal CX splits CDXE into CDX and CEX, while DE splits it into "
            f"CDE and DEX. Subtracting gives [DEX] = {answer} of the original area.",
        ],
    )


def _secants(p, q, k):
    b, d = k*q, k*p
    m, n = Q(p+b, 2), Q(q+d, 2)
    answer = m*m+n*n-p*b
    A, B, C, D = _Point(p, 0), _Point(b, 0), _Point(0, q), _Point(0, d)
    O = _center(A, B, C, 1)
    _require(_inside(A, _O, B), _inside(C, _O, D), p*b == q*d,
             O == _Point(m, n), _foot(O, A, B) == _mix(A, B, Q(1, 2)),
             _foot(O, C, D) == _mix(C, D, Q(1, 2)),
             _sq(O, _O) > _sq(O, D) == _sq(O, A) == answer > 0)
    return (
        f"From an exterior point P two perpendicular rays cut one circle in the "
        f"orders P,A,B and P,C,D. Given PA = {p}, PB = {b} and PC = {q}, "
        "find the square of the radius and prove the configuration is possible.",
        [
            f"Both rays are secants from P, so PA times PB = PC times PD. Thus "
            f"PD = {p*b}/{q} = {d}, which is greater than PC as required.",
            "For existence, first mark A,B,C at the prescribed distances on the "
            "perpendicular rays. These three noncollinear points determine a circle. "
            "P is outside it because its power on line AB is positive.",
            "On the second line the two directed distances from P have product "
            f"{p*b}. One is {q}, so the other is {d}, distinct and positive. "
            "This rules out tangency and places D on the intended ray.",
            "Let M and N be the midpoints of AB and CD. Their perpendicular "
            "bisectors meet at the center O. As the rays are perpendicular, "
            "PMON is a rectangle.",
            f"Hence PO^2 = PM^2 + PN^2 = ({m})^2 + ({n})^2 = {m*m+n*n}. "
            f"Subtracting the power PA times PB from PO^2 leaves the squared radius "
            f"{answer}, determined by the given data.",
        ],
    )


def _tangent_cut(p, q):
    answer = Q(p**3, abs(p*p-q*q))
    order = "T,C,A" if p > q else "T,A,C"
    difference = "TA - TC" if p > q else "TC - TA"
    A, B, C, h = _triangle(q, p, p)
    O = _center(A, B, C, h)
    r = B-O
    T = _meet(A, C, B, B+_Point(-h*r.y, r.x))
    _require(p != q, _dot(T-B, B-O, h) == 0, _sq(T, O, h) > _sq(O, B, h),
             _inside(C, T, A) if p > q else _inside(A, T, C),
             _sq(T, B, h)**2 == _sq(T, A, h)*_sq(T, C, h),
             _sq(T, A, h)*q**4 == _sq(T, C, h)*p**4, _sq(T, A, h) == answer**2)
    return (
        f"In triangle ABC, AB = AC = {p} and BC = {q}. Prove that the tangent "
        "at B to the circumcircle meets line AC at a point T and determine AT.",
        [
            f"The sides form a triangle since 0 < {q} < {2*p}. Let O be its "
            "circumcenter. If the tangent were parallel to AC, then OB would be "
            "perpendicular to AC and its line would be the perpendicular bisector "
            f"of AC. That would imply BA = BC, contrary to {p} and {q} being distinct.",
            "Thus the tangent has a unique intersection T with line AC. It cannot "
            "meet the chord AC itself, since the tangent touches the closed disk "
            "only at B. Hence A and C are on the same ray from T.",
            "The tangent and secant give TB^2 = TA times TC. The proportion "
            "TA/TB = TB/TC and equal included angles at T give similarity of "
            "triangles TAB and TBC by SAS.",
            f"Consequently TA/TB = TB/TC = AB/BC, so TA/TC = {Q(p*p,q*q)}. "
            f"This ratio forces the order {order}.",
            f"Using {difference} = AC = {p} in this proportion gives "
            f"TA = {p**3}/{abs(p*p-q*q)} = {answer}.",
        ],
    )


def _reflection(p, q):
    t = Q(q+5*p, p+q)
    answer = min(t, 3)
    A, B, X = _Point(1, p), _Point(5, q), _Point(3, 0)
    T = _foot(A, _O, X)*2-A
    R = _meet(T, B, _O, X)
    # For x in [1,5], the derivative of AP + BP has the sign of
    # (x-1)q - (5-x)p, obtained by squaring two nonnegative terms.
    _require(T == _Point(1, -p), _inside(R, T, B), R == _Point(t, 0),
             1 < t < 5, (t-1)*q == (5-t)*p, p+q > 0, 1 < answer <= 3,
             (answer-1)*q <= (5-answer)*p,
             (answer == 3) == (p >= q))
    if t <= 3:
        end = [
            f"Since {t} is at most OX, the point R belongs to the allowed segment. "
            "Equality is therefore attainable there. The nonparallel lines TB and "
            "OX have only one intersection, so no other allowed point gives equality.",
            f"The unique minimizing position is OP = {answer}.",
        ]
    else:
        end = [
            "Here R is beyond X. For any permitted P other than X, write "
            "s = PX/PR, strictly between zero and one. Mark Y on PT with "
            "PY/PT = s. Similarity gives YX = s TR, so the triangle inequality "
            "gives TX <= (1-s) TP + s TR.",
            "Repeating with B gives BX <= (1-s) BP + s BR. Adding and using "
            "TR + BR < TP + BP proves TX + BX < TP + BP. Thus the unique "
            f"minimum occurs at X, with OP = {answer}.",
        ]
    return (
        f"Ray OX contains U and V with OU = 1, OX = 3 and OV = 5. On the same "
        f"side of line OX erect perpendiculars UA = {p} and VB = {q}. Among "
        "points P of the closed segment OX, locate the minimizer of AP + PB "
        "and prove uniqueness.",
        [
            "Reflect A in line OX to T. Every point P on that line satisfies "
            "AP = TP because the line perpendicularly bisects AT.",
            "The segment TB crosses the line at a single point R between U and V, "
            "as T and B lie on opposite sides. The right triangles TUR and BVR "
            f"are similar by their vertical angles. Thus UR/RV = {p}/{q}.",
            f"With UV = 4 this gives OR = 1 + 4 times {Q(p,p+q)} = {t}. "
            "The triangle inequality gives TP + PB at least TB, with equality "
            "exactly when P lies on the segment TB, hence only at R.",
        ] + end,
    )


def _arc_center(a, b, c):
    u, v = Q(a*c, b+c), Q(a*b, b+c)
    ae2 = b*c-u*v
    answer = u*v + (u*v)**2/ae2
    A, B, C, h = _triangle(a, b, c)
    O = _center(A, B, C, h)
    I, _, _, _ = _incircle(A, B, C, h, a, b, c)
    E = _meet(A, I, B, C)
    M = _foot(O, A, I, h)*2-A
    _require(_inside(E, B, C), _inside(I, A, E), _inside(E, A, M),
             _sq(O, A, h) == _sq(O, M, h), _sq(B, E, h) == u*u,
             _sq(E, C, h) == v*v, _sq(A, E, h) == ae2 > 0,
             _sq(M, E, h)*ae2 == (u*v)**2, _sq(M, B, h) == _sq(M, C, h),
             _sq(I, M, h) == _sq(B, M, h) == answer)
    return (
        f"In triangle ABC, BC = {a}, CA = {b}, AB = {c}. Let I be the incenter. "
        "Ray AI meets the circumcircle again at M. Determine IM^2 and justify "
        "any equal lengths used in the proof.",
        [
            "The strict triangle inequalities hold. Write A,B,C also for the three "
            "vertex angles. The internal bisector from A passes through I, then "
            "meets the open chord BC at E and exits the disk at M. Thus M lies "
            "on the arc BC missing A.",
            "Equal inscribed angles BAM and MAC cut off equal arcs, so MB = MC. "
            "Also angle MBC equals MAC, namely A/2. As M and I are on opposite "
            "sides of BC, angle MBI is (A+B)/2. This is also angle MIB by the "
            "exterior angle theorem in ABI. Hence MI = MB.",
            f"The bisector theorem gives BE = {u}, EC = {v}. Stewart's theorem "
            "on AE gives AE^2 + BE times EC = (AC^2 BE + AB^2 EC)/BC = AB times AC. "
            f"Thus AE^2 = {ae2}.",
            f"By intersecting chords, AE times EM = BE times EC = {u*v}, "
            f"so EM^2 = {(u*v)**2/ae2}.",
            "Let N be the midpoint of BC. Since MB = MC, MN is perpendicular to BC. "
            "Subtracting the squared distances from M gives MB^2 - ME^2 = "
            "NB^2 - NE^2 = BE times EC, using the difference of squares. "
            f"Consequently IM^2 = {answer}.",
        ],
    )


def _gap_circle(p, q):
    t = Q(p*q, p+q)
    answer = t*t
    X, Y, Z = _O, _Point(2*p*q, 0), _Point(2*p*t, 0)
    A, B, W = _Point(0, p*p), _Point(2*p*q, q*q), _Point(Z.x, answer)
    _require(_inside(Z, X, Y), _foot(A, X, Y) == X, _foot(B, X, Y) == Y,
             _foot(W, X, Y) == Z, _sq(A, B) == (p*p+q*q)**2,
             _sq(A, W) == (p*p+answer)**2, _sq(B, W) == (q*q+answer)**2,
             _sq(X, Z) == 4*p*p*answer, _sq(Y, Z) == 4*q*q*answer,
             t > 0, (p+q)*t == p*q)
    return (
        f"Two circles of radii {p*p} and {q*q} are externally tangent. Both touch "
        "a line on the same side at X and Y respectively. Determine the radius "
        "of a circle on that side touching the line strictly between X and Y "
        "and tangent externally to both given circles. Prove existence and uniqueness.",
        [
            "Consider any two circles on this side of the line with positive radii "
            "r and s. Their centers are directly above their contact points at heights "
            "r and s. If the contacts are distance d apart, the squared distance "
            "between centers is d^2 + (r-s)^2 by perpendicular projection.",
            "External tangency is equivalent to center distance r+s, hence to "
            "d^2 = 4rs. In particular the original contacts are distinct with "
            f"XY = {2*p*q}. This spacing and the stated heights also realize the given pair.",
            f"Write the required radius as t^2 with t positive and its contact as Z. "
            f"The same test forces XZ = {2*p}t and ZY = {2*q}t. Since Z must be "
            f"between X and Y, adding gives {2*(p+q)}t = {2*p*q}, so t = {t}.",
            f"Conversely, mark Z at distance {2*p*t} from X toward Y. The remaining "
            f"distance is {2*q*t}, also positive. On the specified side erect a "
            f"perpendicular at Z of length {answer} to locate the center.",
            "The distance test proves both external tangencies, and the perpendicular "
            "radius proves tangency to the line. Both Z and the center were forced, "
            f"so the unique circle has radius {answer}.",
        ],
    )


def _central(p, q, r):
    abc = Q(p, p*q+p+1)
    bca = Q(q, q*r+q+1)
    cab = Q(r, r*p+r+1)
    answer = 1-abc-bca-cab
    A, B, C = _Point(0, 1), _U, _O
    D, E, F = _mix(B, C, Q(p, p+1)), _mix(C, A, Q(q, q+1)), _mix(A, B, Q(r, r+1))
    X, Y, Z = _meet(A, D, B, E), _meet(B, E, C, F), _meet(C, F, A, D)
    for U, V, W, T, L, N, i, j, k, frac in (
        (A, B, C, D, X, Z, p, q, r, abc), (B, C, A, E, Y, X, q, r, p, bca),
        (C, A, B, F, Z, Y, r, p, q, cab),
    ):
        _require(_inside(L, U, N), _inside(N, U, T),
                 _area(U, V, L) == frac == i*_area(U, W, L),
                 _area(V, W, L) == j*frac,
                 _area(U, V, N) == Q(i*k, (i+1)*k+1))
    _require(p*q*r > 1, _area(X, Y, Z) == answer > 0)
    return (
        f"In triangle ABC, D,E,F divide BC,CA,AB internally in the respective "
        f"ratios BD:DC = {p}:1, CE:EA = {q}:1 and AF:FB = {r}:1. Let X be "
        "the intersection of AD and BE, Y of BE and CF, and Z of CF and AD. "
        "Find the area of XYZ as a fraction of ABC. Prove your result and justify the partition used.",
        [
            f"Write p = {p}, q = {q}, r = {r} and normalize [ABC] to one. "
            "Each pair of cevians meets internally because their endpoints alternate "
            "on the boundary.",
            "Since AX lies on AD, heights from B and C to AX are proportional to "
            "BD and DC by perpendicular projection. Thus [ABX]/[ACX] = p. "
            "Likewise BX lies on BE, so [BCX]/[ABX] = q. The three areas sum to one.",
            f"Hence [ABX] = p/(pq+p+1) = {abc}. Cycling the letters gives "
            f"[BCY] = q/(qr+q+1) = {bca} and [CAZ] = r/(rp+r+1) = {cab}.",
            "To check the order, [ABZ] = p[ACZ] = pr/(rp+r+1). This exceeds "
            f"[ABX] because clearing positive denominators reduces the comparison "
            f"to pqr = {p*q*r} > 1. With common base AB, these areas increase "
            "in proportion to distance along AD from A.",
            "Thus the orders are A,X,Z,D and cyclically B,Y,X,E and C,Z,Y,F. "
            "The three triangles on AB, BC, CA therefore lie on opposite sides "
            "of their shared edges BY, CZ, AX in pairs. Their remaining inner "
            f"edges enclose exactly XYZ. Subtracting their areas leaves {answer}.",
        ],
    )


def _orthic_feet(A, B, C, h):
    D, E, F = _foot(A, B, C, h), _foot(B, C, A, h), _foot(C, A, B, h)
    _require(_inside(D, B, C), _inside(E, C, A), _inside(F, A, B))
    return D, E, F


def _orthic(a, b, c):
    ratios = [Q(j*j+k*k-i*i, 2*j*k)**2 for i, j, k in ((a,b,c), (b,c,a), (c,a,b))]
    answer = 1-sum(ratios)
    A, B, C, h = _triangle(a, b, c)
    D, E, F = _orthic_feet(A, B, C, h)
    for U, V, W, X, Y, ratio in (
        (A, B, C, E, F, ratios[0]), (B, C, A, F, D, ratios[1]),
        (C, A, B, D, E, ratios[2]),
    ):
        _require(_sq(U, Y, h) == ratio*_sq(U, W, h),
                 _sq(U, X, h) == ratio*_sq(U, V, h),
                 _area(U, X, Y) == ratio*_area(A, B, C))
    _require(c*c < a*a+b*b, _area(D, E, F) == answer*_area(A, B, C) > 0)
    return (
        f"In triangle ABC the lengths BC, CA, AB are {a}, {b}, {c} respectively. "
        "Let D,E,F be the perpendicular feet from A,B,C on the opposite lines. "
        "Find the ratio of the area of DEF to that of ABC and prove your formula.",
        [
            f"Write a = {a}, b = {b}, c = {c} in the given order. The largest "
            f"side c is less than a+b, and c^2 = {c*c} < a^2+b^2 = {a*a+b*b}. "
            "By the converse Pythagorean inequality even the largest angle is acute. "
            "Thus all three feet are internal to the sides.",
            "The right triangles AFC and AEB share the angle at A. Similarity "
            "gives AF/AC = AE/AB. Since the included angle is the same, "
            "triangles AFE and ACB are similar by SAS. Their area ratio is (AF/b)^2.",
            "Subtracting the Pythagorean identities for AFC and BFC cancels CF^2. "
            "This gives b^2 - a^2 = AF^2 - (c-AF)^2, so "
            "AF/b = (b^2+c^2-a^2)/(2bc).",
            f"Thus the fraction at A is {ratios[0]}. Applying the same argument "
            f"at B and C by cycling a,b,c gives {ratios[1]} and {ratios[2]} respectively.",
            "The three corner triangles have disjoint interiors because the three "
            "feet lie one per open side. Together with DEF they partition ABC. "
            f"Subtracting the corner fractions from one leaves {answer}.",
        ],
    )


def _simson(m, n):
    p, q = 2*m*n, m*m-2*n*n
    x0 = Q(m*m+2*n*n, 2)
    A, B, C = _Point(0, q), _Point(-p, 0), _Point(p, 0)
    O = _center(A, B, C, 1)
    R = Q(q*q+p*p, 2*q)
    _require(q > 2*p > 0, O == _Point(0, q-R), _sq(A, O) == R*R,
             4*x0*x0 == q*q+2*p*p, x0 > p, 2*O.y > Q(q, 2))

    def feet(P):
        return _foot(P, A, C), _foot(P, A, B), _foot(P, B, C)

    def determinant(x):
        E, F, G = feet(_Point(x, Q(q, 2)))
        return _cross(F-E, G-E)

    # Each foot is affine in x. Prove the entire quadratic identity by
    # interpolation at three distinct abscissas, including its nonzero factor.
    factor = -determinant(0)/(x0*x0)
    _require(factor != 0)
    for x in (-1, 0, 1):
        _require(determinant(x) == factor*(x*x - x0*x0))
    for x in (-x0, x0):
        P = _Point(x, Q(q, 2))
        E, F, G = feet(P)
        _require(len({A, B, C, E, F, G, P}) == 7, _sq(P, O) == R*R,
                 _area(E, F, G) == 0, _dot(E-A, E-P) == _dot(F-A, F-P) == 0,
                 _dot(F-B, F-P) == _dot(G-B, G-P) == 0)
    return (
        f"Isosceles triangle ABC has base BC of length {2*p} and altitude AM "
        f"of length {q}. On the parallel to BC through the midpoint of AM, "
        "consider P off the three side lines. Its perpendicular feet E,F,G "
        "on lines AC,AB,BC respectively must all differ from the vertices. "
        "Locate all such P for which E,F,G are collinear and prove your list is complete.",
        [
            "Use directed angles modulo 180 degrees. The right angles at E and F "
            "put A,E,F,P on the circle of diameter AP. Similarly B,F,G,P lie on "
            "the circle of diameter BP. The exclusions ensure all angles below exist.",
            "Thus E,F,G are collinear exactly when angle EFP plus angle PFG is zero. "
            "By the two circles this sum equals angle EAP plus angle PBG, hence "
            "angle CAP minus angle CBP. Equality of the last two angles is equivalent "
            "to A,B,C,P being concyclic by the inscribed angle theorem and its converse.",
            f"Set p = MB = {p} and q = AM = {q}. The circumcenter O lies on AM's "
            "line by symmetry. At signed height v from M toward A it satisfies "
            f"p^2+v^2 = (q-v)^2, giving v = (q^2-p^2)/(2q) = {O.y}.",
            "At height q/2, the horizontal distance x from AM must therefore satisfy "
            f"x^2 = (q-v)^2 - (q/2-v)^2 = (q^2+2p^2)/4 = {x0*x0}. "
            f"This gives two points, one on either side at distance {x0}.",
            "Both are off the sides since x exceeds p. A foot at a vertex would "
            "give a right angle there, making P antipodal to the other endpoint "
            "of that side. The antipodes of B and C have height 2v > q/2, "
            "and that of A has negative height 2v-q. Thus both points qualify.",
        ],
    )


def _three_tangencies(a, b, c):
    d, w = c-b, b+c-a
    lead, half, const = a+2*w, a*d, a*d*d-2*w*a*a
    disc = half**2-lead*const
    A, B, C, h = _triangle(2*a, 2*b, 2*c)
    I, _, _, J = _incircle(A, B, C, h, 2*a, 2*b, 2*c)
    O = _center(A, B, C, h)
    # Vertical coordinates in units of sqrt(h). The unknown foot is at
    # horizontal coordinate a+x in this coordinate system.
    R, v, r = 2*b*c/h, O.y, I.y
    k = R-v
    _require(J == _Point(a+d, 0), 0 < d < a, v*h == b*b+c*c-a*a,
             h*a*a == ((b+c)**2-a*a)*(a*a-d*d), r == Q(a, a+b+c),
             R*R*h == _sq(O, A, h), R > v > 0, k*w == r*a,
             lead > 0, lead*d > half, disc > 0)
    # Both tangencies reduce to polynomials of degree at most two in x
    # after cancelling the unknown radius squared. Check their coefficients
    # by interpolation, then bracket the increasing branch of the quadratic.
    for x in (0, d, a):
        t = Q(a*a-x*x, 2*k*h)
        W = _Point(a+x, t)
        f = lead*x*x-2*half*x+const
        _require(0 <= t < R, _sq(W, O, h) == (R-t)**2*h,
                 a*(_sq(W, I, h)-(t+r)**2*h) == f,
                 (lead*x-half)**2-disc == lead*f,
                 f < 0 if x == d else f > 0 if x == a else True)
    return (
        f"In triangle ABC let BC = {2*a}, CA = {2*b}, AB = {2*c}. The incircle "
        "touches BC at J. Locate the contact point X of a circle on A's side of "
        "BC tangent to the open segment JC, externally tangent to the incircle "
        "and internally tangent to the circumcircle. Prove existence and uniqueness.",
        [
            f"Write a,b,c for the half lengths in order, M for the midpoint of BC "
            f"and H for the altitude length from A. Equal tangents give BJ = a+c-b, "
            f"so MJ = d = c-b = {d} toward C. Put w = b+c-a = {w}.",
            "Since c is largest and c^2 < a^2+b^2, the triangle exists and is acute. "
            "It has area aH, inradius r = aH/(a+b+c) and circumradius "
            "R = 2bc/H. Its circumcenter O lies above M at height v. Subtracting "
            "OB^2 from OA^2 gives 2Hv = AM^2-a^2, hence v = (b^2+c^2-a^2)/H "
            "by the median formula.",
            "Set k = R-v > 0. Then kH = a^2-d^2. Heron's formula gives "
            "a^2 H^2 = ((b+c)^2-a^2)(a^2-d^2), so k/r = a/w.",
            "Write x = MX toward C. For radius t the center is directly above X "
            "at height t. Squaring the required center distances R-t and r+t gives "
            "2kt = a^2-x^2 and (x-d)^2 = 4rt. Thus "
            "a(x-d)^2 + 2w(x^2-a^2) = 0.",
            "This polynomial increases strictly from negative at d to positive at a. "
            f"Its unique root there is the larger quadratic root "
            f"x = ({half} + sqrt({disc}))/{lead}.",
            "Conversely this X gives 0 < t = (a^2-x^2)/(2k) < (R+v)/2 < R "
            "since a^2 = R^2-v^2. Both center distances therefore have the required "
            "signs. The forced center and radius realize all three tangencies.",
        ],
    )


def _symmedian(a, b, c):
    u, v = Q(a*c*c, b*b+c*c), Q(a*b*b, b*b+c*c)
    ak2 = Q(b*b*u+c*c*v, a)-u*v
    answer = (ak2+u*v)**2/ak2
    A, B, C, h = _triangle(a, b, c)
    O = _center(A, B, C, h)
    T = _meet(B, B+_Point(-h*O.y, O.x), C, C+_Point(-h*O.y, O.x-a))
    K = _meet(A, T, B, C)
    X = _foot(O, A, T, h)*2-A
    _require(0 < A.x < a, O.y > 0 > T.y, T.x == Q(a, 2),
             _dot(T-B, O-B, h) == _dot(T-C, O-C, h) == 0,
             _inside(K, B, C), _inside(K, A, X), _inside(X, T, K),
             _sq(X, O, h) == _sq(A, O, h), _sq(T, B, h) == _sq(T, C, h),
             _sq(T, A, h)*_sq(T, X, h) == _sq(T, B, h)**2,
             b*b*_sq(B, X, h) == c*c*_sq(C, X, h),
             _sq(B, K) == u**2, _sq(C, K) == v**2, _sq(A, K, h) == ak2 > 0,
             _sq(A, X, h) == answer == Q(4*b*b*c*c, 2*b*b+2*c*c-a*a))
    return (
        f"In triangle ABC let BC = {a}, CA = {b} and AB = {c}. The tangents "
        "at B and C to its circumcircle meet at T. Determine AX^2, where X is "
        "the second intersection of line AT with this circle. Prove your result "
        "and justify the configuration.",
        [
            f"Put a = {a}, b = {b}, c = {c}. Since c is largest and c^2 < a^2+b^2, "
            "the triangle exists and is acute. Its circumcenter O lies inside, on "
            "the perpendicular bisector of BC through midpoint M.",
            "Angle BOM is acute, so the perpendicular to OB at B meets ray OM "
            "at T with OT > OB > OM. Reflection about OM gives the other tangent "
            "through T. Since both M and the foot from A are internal to BC, "
            "AT crosses BC internally at K. Thus the order is T,X,K,A as K is inside the disk.",
            "Power gives TB^2 = TX times TA, so triangles TAB and TBX are similar "
            "by SAS at T. Hence AB/BX = TA/TB. Likewise AC/CX = TA/TC. Equal "
            "tangents give BX/CX = c/b.",
            "Triangles ABK and CXK are similar by vertical angles and equal angles "
            "on chord BX. Likewise ACK and BXK are similar on chord CX. Therefore "
            "BK/XK = AB/CX and CK/XK = AC/BX.",
            f"Division gives BK/CK = c^2/b^2, so BK = {u}, CK = {v}. Stewart's "
            f"theorem gives AK^2 = (b^2 BK + c^2 CK)/a - BK times CK = {ak2}.",
            "Finally AK times KX = BK times CK by intersecting chords. Hence "
            f"AX^2 = (AK^2 + BK times CK)^2/AK^2 = {answer}.",
        ],
    )


def _minimum_perimeter(a, b, c):
    area2 = Q((a+b+c)*(b+c-a)*(a+c-b)*(a+b-c), 16)
    answer = 8*area2/(a*b*c)
    A, B, C, h = _triangle(a, b, c)
    D, E, F = _orthic_feet(A, B, C, h)
    O = _center(A, B, C, h)
    R2 = _sq(A, O, h)
    _require(4*area2 == a*a*h, 16*area2*R2 == (a*b*c)**2)
    # Both squared distances are quadratic on the base. These three
    # different inputs determine the reflected-chord identity everywhere.
    for P in (B, C, D):
        L, N = _foot(P, A, B, h)*2-P, _foot(P, A, C, h)*2-P
        _require(_sq(A, L, h) == _sq(A, P, h) == _sq(A, N, h),
                 _sq(L, N, h)*R2 == a*a*_sq(A, P, h),
                 _sq(A, P, h) == _sq(A, D, h)+_sq(P, D, h))
    L, N = _foot(D, A, B, h)*2-D, _foot(D, A, C, h)*2-D
    _require(_inside(F, L, E), _inside(E, F, N), _sq(L, N, h) == answer**2,
             _sq(F, L, h) == _sq(F, D, h), _sq(E, N, h) == _sq(E, D, h))
    return (
        f"Triangle ABC has sides BC = {a}, CA = {b}, AB = {c}. One point is "
        "chosen on each open side. Determine the least possible perimeter of "
        "the triangle formed by these points and prove the equality case is unique.",
        [
            "The largest squared side is less than the sum of the other two squares, "
            "so the sides form an acute triangle. Its altitude feet D,E,F from A,B,C "
            "are on the open sides BC,CA,AB respectively.",
            "Take arbitrary points P,Q,S on those sides in order. Reflect P across AB "
            "to L and across AC to N. Since S and Q lie on the mirrors, the perimeter "
            "equals LS + SQ + QN, at least LN with equality exactly for the straight "
            "path in that order.",
            "Reflection doubles the two parts of angle A split by AP. Thus AL = AN = AP "
            "and angle LAN is twice A, less than 180 degrees. Chord BC in the "
            "circumcircle also subtends twice A at the center. Scaling these "
            "equal-angle isosceles triangles gives LN = AP times BC/R for circumradius R.",
            "Now AP^2 = AD^2 + DP^2, so equality in the resulting lower bound requires "
            "P = D. To check attainment take Q = E and S = F.",
            "The circles on diameters BC and AB give respectively angle AEF = CBF "
            "and angle CED = ABD by supplementary opposite angles and straight lines. "
            "Both equal angle B. Interchanging B and C gives angle AFE = BFD.",
            "Thus reflecting ED across AC and FD across AB makes their images continue "
            "EF at its two ends. This gives precisely L,F,E,N in order. The line LN "
            "meets each mirror just once, proving uniqueness.",
            f"For area K, Heron's formula gives K^2 = {area2}. Using AD = 2K/BC "
            f"and R = AB times BC times CA/(4K), the minimum is 2K/R = {answer}.",
        ],
    )


def _sample(pool, count):
    """Spread a deterministic subset across the range, including both ends."""
    pool = tuple(pool)
    _require(len(pool) >= count > 1)
    return tuple(pool[i*(len(pool)-1)//(count-1)] for i in range(count))


def _families():
    pairs = [(p, q) for p, q in combinations(range(1, 17), 2) if gcd(p, q) == 1]
    triples = [(a, b, c) for a, b, c in combinations(range(2, 24), 3)
               if a+b > c and gcd(a, b, c) == 1]
    acute = [(a, b, c) for a, b, c in triples if a*a+b*b > c*c]
    secants = [(p, q, k) for p, q in pairs for k in range(2, 6) if k*p > q]
    isosceles = [(p, q) for p, q in product(range(1, 17), repeat=2)
                 if p != q and q < 2*p and gcd(p, q) == 1]
    simson = [(m, n) for m in range(5, 41, 2) for n in range(1, m//5+1)
              if gcd(m, n) == 1]
    return {
        "altitude": (2, "pq", _altitude, _sample(pairs, 48)),
        "band": (2, "pq", _band, _sample(product(range(1, 9), repeat=2), 48)),
        "contacts": (2, "abc", _contacts, _sample(triples[::2], 48)),
        "trapezoid": (2, "pq", _trapezoid, _sample(pairs, 48)),
        "bisector-chord": (3, "pq", _bisector_chord, _sample(pairs, 56)),
        "crossed": (3, "pq", _crossed, _sample(product(range(2, 10), repeat=2), 56)),
        "secants": (3, "pqk", _secants, _sample(secants, 56)),
        "tangent-cut": (3, "pq", _tangent_cut, _sample(isosceles, 56)),
        "reflection": (3, "pq", _reflection, _sample(product(range(1, 10), repeat=2), 56)),
        "arc-center": (4, "abc", _arc_center, _sample(triples[1::2], 48)),
        "gap-circle": (4, "pq", _gap_circle, _sample(pairs, 48)),
        "central": (4, "pqr", _central, _sample(combinations_with_replacement(range(2, 8), 3), 48)),
        "orthic": (4, "abc", _orthic, _sample(acute[::4], 48)),
        "simson": (5, "mn", _simson, _sample(simson, 32)),
        "three-tangencies": (5, "abc", _three_tangencies, _sample(acute[1::4], 32)),
        "symmedian": (5, "abc", _symmedian, _sample(acute[2::4], 32)),
        "minimum-perimeter": (5, "abc", _minimum_perimeter, _sample(acute[3::4], 32)),
    }


_FAMILIES = _families()


def _row(family, args):
    level, keys, construct, _ = _FAMILIES[family]
    problem, steps = construct(*args)
    return {
        "id": f"G2-{family}-" + "-".join(map(str, args)),
        "topic": "geometry",
        "level": level,
        "family": family,
        "params": dict(zip(keys, args)),
        "problem": problem,
        "steps": steps,
    }


def rows():
    """Yield fresh, certified training candidates in deterministic family order."""
    for family, (_, _, _, pool) in _FAMILIES.items():
        for args in pool:
            yield _row(family, args)


def validate(row):
    """Check the construction and the exact associated proof. Raise on any change."""
    if type(row) is not dict or type(row.get("family")) is not str:
        raise ValueError("missing geometry family")
    family = row["family"]
    if family not in _FAMILIES:
        raise ValueError("unknown geometry family")
    _, keys, _, pool = _FAMILIES[family]
    params = row.get("params")
    if type(params) is not dict or set(params) != set(keys):
        raise ValueError("invalid geometry parameters")
    args = tuple(params[k] for k in keys)
    if any(type(x) is not int for x in args) or args not in pool:
        raise ValueError("geometry parameters outside the certified bank")
    # Recompute the witness, even for a byte-identical record. Pin the text
    # only after checking the theorem-specific geometric identities.
    expected = _row(family, args)
    if type(row.get("level")) is not int or row != expected:
        raise ValueError("geometry row differs from its certified proof")
    return True
