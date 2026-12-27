[MTAI lessons](README.md)

# 04 · Angles in an isosceles triangle

In triangle $ABC$, we have $AB=AC$ and $\angle BAC=36^\circ$.
The bisector of $\angle ABC$ meets side $AC$ at $D$.
Prove that $AD=BD=BC$.

![Triangle ABC with equal sides AB and AC and a 36° angle at A. Segment BD runs from B to a point D on AC, splitting angle ABC into two equal angles.](assets/04-uchburchak.svg)

**Start with the base angles.** Since $AB=AC$, the angles opposite
those sides are equal. The three angles of a triangle add up to $180^\circ$,
so $\angle ABC=\angle BCA=(180^\circ-36^\circ)/2=72^\circ$.

**Draw it yourself.** Draw $BC$ horizontally with $B$ on the left.
Draw two rays above the line $BC$, one from each endpoint. The ray
from $B$ makes a $72^\circ$ angle with $BC$, and the ray from $C$
makes a $72^\circ$ angle with $CB$. Label their intersection $A$.
Draw the ray that splits $\angle ABC$ into two equal angles.
Mark the point where it meets $AC$ as $D$.

**Key idea.** The two smaller triangles share side $BD$. In each one,
find the angle opposite $BD$. Can you find another angle of the same
size in that triangle? Equal angles have equal sides opposite them.

## Proof

1. **Split the angle at $B$.** Since $BD$ bisects the $72^\circ$ angle
   at $B$, we have $\angle ABD=\angle DBC=36^\circ$.
2. **Look at triangle $ABD$.** Since $D$ lies on $AC$, the rays $AD$
   and $AC$ coincide. Thus $\angle BAD=\angle BAC=36^\circ$.
   The equal angles at $A$ and $B$ have opposite sides $BD$ and $AD$,
   so $BD=AD$.
3. **Look at triangle $BCD$.** The rays $CD$ and $CA$ coincide, so
   $\angle BCD=\angle BCA=72^\circ$. The remaining angle is
   $\angle BDC=180^\circ-72^\circ-36^\circ=72^\circ$.
   The angles at $C$ and $D$ are equal, so $BD=BC$.

Combining the two equalities gives $AD=BD=BC$.

**Common mistake.** Does $BD$ also cut $AC$ in half? In triangle $BCD$,
side $DC$ lies opposite the $36^\circ$ angle at $B$, and side $BD$ lies
opposite the $72^\circ$ angle at $C$. The smaller angle has the shorter
side opposite it, so $DC < BD=AD$. Here the angle bisector meets $AC$
closer to $C$ than to $A$.

## Practice

**Exercise 1.** Keep $AB=AC$ and let the bisector of $\angle ABC$ meet
$AC$ at $D$. Change $\angle BAC$ to $40^\circ$. Which side is longer,
$AD$ or $BD$?

<details>
<summary>Hint for exercise 1</summary>

In triangle $ABD$, compare the angles opposite $AD$ and $BD$.
The longer side lies opposite the larger angle.

</details>

<details>
<summary>Solution to exercise 1</summary>

The base angles of triangle $ABC$ are equal, so each measures
$(180^\circ-40^\circ)/2=70^\circ$. The bisector gives
$\angle ABD=35^\circ$. Since $D$ lies on $AC$, we have
$\angle BAD=\angle BAC=40^\circ$.

In triangle $ABD$, side $BD$ lies opposite the $40^\circ$ angle,
while $AD$ lies opposite the $35^\circ$ angle. Therefore $BD>AD$.

</details>

**Exercise 2.** Start with a new triangle $ABC$ with $AB=AC$. Point $D$
lies strictly between $A$ and $C$, and $AD=BD=BC$. Find $\angle BAC$
and prove that $BD$ bisects $\angle ABC$.

<details>
<summary>Hint for exercise 2</summary>

Let $x=\angle BAC$. Use $AD=BD$ to find $\angle ABD$ in terms of $x$.
Then express $\angle BDC$, an exterior angle of triangle $ABD$, in terms
of $x$.

</details>

<details>
<summary>Solution to exercise 2</summary>

Let $x=\angle BAC$. Since $D$ lies on $AC$, we have $\angle BAD=x$.
Since $AD=BD$, we also have $\angle ABD=x$. This leaves
$\angle ADB=180^\circ-2x$.

The rays $DA$ and $DC$ point in opposite directions, so $\angle ADB$
and $\angle BDC$ add up to $180^\circ$. Hence $\angle BDC=2x$.

In triangle $BCD$, the equality $BC=BD$ gives
$\angle BCD=\angle BDC=2x$. The rays $CD$ and $CA$ coincide,
so $\angle BCA=2x$. Since $AB=AC$, we also have $\angle ABC=2x$.

The angles of triangle $ABC$ now give $x+2x+2x=180^\circ$.
Thus $5x=180^\circ$ and $\angle BAC=x=36^\circ$.

Since $D$ lies between $A$ and $C$, the ray $BD$ lies inside
$\angle ABC$. Therefore $\angle DBC=2x-x=x=\angle ABD$,
which proves that $BD$ bisects $\angle ABC$.

</details>

**Teacher discussion.** In exercise 2, at which step do we need $AB=AC$?
Which angles can we find in terms of $x$ before that step?

[← Back to MTAI lessons](README.md)
