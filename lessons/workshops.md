[All lessons](README.md) · [Topic library](library/README.md) · [Hard problems](hard/README.md) · [Camp handouts](handouts/README.md) · [Teacher guide](practice-guide.md)

# Proof workshops

Each workshop starts with one observation. Use it to solve three problems.
Try the last one even if you know the technique. It asks what survives when
you change a condition.

[Algebra](#algebra) · [Number theory](#number-theory) · [Combinatorics](#combinatorics) · [Geometry](#geometry)

## Algebra

**Balancing two entries.** Suppose two positive integers $a$ and $b$ differ
by at least two, with $a+2\le b$. Move one unit from the larger to the
smaller. Their sum stays fixed. The change in their product is
$(a+1)(b-1)-ab=b-a-1>0$.

For example, replacing 6 and 10 by 7 and 9 changes 60 to 63. What happens
if these two numbers are part of a longer list?

### A · 1

Three positive integers add up to 41. Find the largest possible product.
Give all equality cases, ignoring order.

<details>
<summary>Hint</summary>

Hold one entry fixed. Which two would you change if the product were too small?

</details>

<details>
<summary>Solution</summary>

Only finitely many triples are possible, so a maximum exists. If the
largest and smallest entries differed by at least two, balancing them
would increase their product. The remaining entry is positive, so the
whole product would increase as well.

All three entries must therefore differ by at most one. Since
$41=3\cdot13+2$, the only possibility up to order is $13,14,14$.
It gives $13\cdot14^2=2548$. A maximum exists and every maximum must
have this form, so this value is attained and is the largest.

</details>

### A · 2

Among triples of positive integers with sum 41, which ones minimize the
sum of the squares? Prove your answer without listing the triples.

<details>
<summary>Hint</summary>

Expand the two squares before and after a balancing move.

</details>

<details>
<summary>Solution</summary>

The decrease in the sum of the squares is
$a^2+b^2-(a+1)^2-(b-1)^2=2(b-a-1)>0$ whenever the gap is at least two.
The third entry stays fixed. As there are finitely many triples, a
minimum exists. Every minimizing triple has gap at most one and so must
be a permutation of $13,14,14$. The minimum is $169+196+196=561$.

</details>

### A · 3

Four positive integers $a,b,c,d$ add up to 54. Find the maximum of
$ab+ac+ad+bc+bd+cd$. Explain why the balancing idea still applies.

<details>
<summary>Hint</summary>

Expand the square of the fixed sum. What can change on the right?

</details>

<details>
<summary>Solution</summary>

Twice the target is $54^2-(a^2+b^2+c^2+d^2)$. We need the smallest
sum of squares. Replacing two entries $u,v$ with $u+1,v-1$ reduces that
sum by $2(v-u-1)$ if $v-u\ge2$. This argument does not depend on how
many entries we hold fixed.

As before, a minimum exists among the finite possibilities and has gap
at most one. Since $54=4\cdot13+2$, the entries must be $13,13,14,14$
in some order. They attain $(2916-2\cdot169-2\cdot196)/2=1093$.

</details>

## Number theory

**A divisor that moves.** If a problem asks when $n+4$ divides a
polynomial in $n$, look for a fixed remainder. For instance,
$n^2+11=(n+4)(n-4)+27$. Consequently $n+4$ divides $n^2+11$ exactly
when it divides 27. For positive $n$, only the divisors 9 and 27 can
equal $n+4$. Both work, giving $n=5$ and $n=23$.

### N · 1

Find all integers $n>3$ such that $n-3$ divides $n^2+2n+3$.

<details>
<summary>Hint</summary>

Subtract the value of the polynomial at 3 and factor what remains.

</details>

<details>
<summary>Solution</summary>

We have $n^2+2n+3=(n-3)(n+5)+18$. Thus the condition is equivalent
to $n-3$ being a positive divisor of 18. These divisors are
$1,2,3,6,9,18$, giving $n=4,5,6,9,12,21$. The identity shows that
every listed value works.

</details>

### N · 2

For which positive integers $n$ does $n+2$ divide **both** $n^2+41$
and $n^3+38$?

<details>
<summary>Hint</summary>

Find two fixed remainders. Which positive numbers divide both of them?

</details>

<details>
<summary>Solution</summary>

The identities $n^2+41=(n+2)(n-2)+45$ and
$n^3+38=(n+2)(n^2-2n+4)+30$ reduce the question to the common divisors
of 45 and 30. Their greatest common divisor is 15. Among the divisors
$1,3,5,15$, only $3,5,15$ can equal $n+2$ for positive $n$.
So $n=1,3,13$, and each works in both identities.

</details>

### N · 3

Find every integer $a$ for which $n+5$ divides $n^2+a$ for infinitely
many positive integers $n$.

<details>
<summary>Hint</summary>

A nonzero integer has only finitely many positive divisors. What is
different about zero?

</details>

<details>
<summary>Solution</summary>

Since $n^2+a=(n+5)(n-5)+(a+25)$, each suitable $n+5$ divides $a+25$.
If $a+25\ne0$, every such divisor is at most the absolute value of
$a+25$, leaving only finitely many possibilities. Therefore $a=-25$.
Conversely $n^2-25=(n+5)(n-5)$ for every positive $n$, so this value
indeed works infinitely often.

</details>

## Combinatorics

**Build chains.** Every positive integer can be written uniquely as an
odd integer times a power of 2. Divide repeatedly by 2 until you reach an
odd number. All entries with the same odd part lie in one doubling chain.

For example, among 1 through 12 the chain starting at 3 is $3,6,12$.
Any larger member is a smaller member multiplied by a positive power of 2.

### C · 1

What is the smallest number of distinct integers you must choose from
1 through 24 to guarantee that one chosen number is another multiplied
by $2^k$ for some integer $k\ge1$?

<details>
<summary>Hint</summary>

There is one chain per odd number. For the lower bound, look at the top
half of the interval.

</details>

<details>
<summary>Solution</summary>

There are 12 odd parts and thus 12 chains. Any 13 choices place two
numbers in one chain. Their ratio, larger divided by smaller, is a
positive power of 2. The 12 numbers from 13 to 24 avoid such a pair,
because doubling even 13 takes us past 24. The minimum is **13**.

</details>

### C · 2

Now choose from 1 through 36 and replace $2^k$ by $3^k$, still with
$k\ge1$. Find the new minimum.

<details>
<summary>Hint</summary>

Which numbers can start a chain when the next entry is three times the
previous one?

</details>

<details>
<summary>Solution</summary>

Remove all factors of 3 from each number. This groups the numbers by
their unique starting value, which is indivisible by 3. There are
$36-12=24$ such starts. Any 25 choices therefore include two in the
same chain. Conversely, the 24 numbers from 13 through 36 avoid a pair
because $3\cdot13>36$. The minimum is **25**.

</details>

### C · 3

How many distinct numbers from 1 through 40 guarantee **three** chosen
numbers in one doubling chain? They need not be consecutive in that chain.

<details>
<summary>Hint</summary>

Count chains that contain at least two entries. A chain of length one
contributes less to a selection avoiding triples.

</details>

<details>
<summary>Solution</summary>

There are 20 odd starts. Only the ten odd numbers from 1 through 19
have doubles at most 40. A selection with no triple can therefore take
at most two numbers from each of ten long chains and one from each of
ten singleton chains. This gives at most 30 choices.

Choose every integer from 11 through 40. If three were in one chain,
the largest would be at least four times the smallest, hence at least
44. This is impossible. The 30 choices avoid triples, so **31** is sharp.

</details>

## Geometry

**Join the midpoints.** Draw a strictly convex quadrilateral $ABCD$ with
vertices in that order. Let $W,X,Y,Z$ be the midpoints of $AB,BC,CD,DA$
respectively. Draw both diagonals of $ABCD$.

In triangle $ABC$, the segment $WX$ is parallel to $AC$ and has half its
length by the midpoint theorem. In triangle $CDA$, the same is true of
$YZ$. Similarly $XY$ and $ZW$ are parallel to $BD$ and have half its
length. Thus $WXYZ$ is a parallelogram. Keep this diagram for all three
problems.

### G · 1

The diagonals of $ABCD$ have lengths 14 and 22. Find the perimeter of
$WXYZ$. Would it change if we changed the angle between the diagonals
while keeping both lengths fixed?

<details>
<summary>Hint</summary>

Group opposite sides of $WXYZ$ and compare each pair to one diagonal.

</details>

<details>
<summary>Solution</summary>

Two sides have length 7 and two have length 11. Their sum is
$2(7+11)=36$. Only the diagonal lengths enter the calculation, so
changing the angle leaves the perimeter unchanged.

</details>

### G · 2

Prove that the area of $WXYZ$ is half the area of $ABCD$.

<details>
<summary>Hint</summary>

Cut away the four corner triangles. Which larger triangle is similar to
each corner triangle?

</details>

<details>
<summary>Solution</summary>

At $B$, triangle $BWX$ is similar to $BAC$ with length ratio $1/2$,
so its area is one quarter of the area of $BAC$. At $D$ the same argument
gives one quarter of the area of $DCA$. These two large triangles
partition $ABCD$ along $AC$. The corners at $B$ and $D$ together
therefore take one quarter of the quadrilateral.

Apply the same reasoning to the corners at $A$ and $C$, using diagonal
$BD$. They take another quarter. Convexity ensures the four corner
triangles have disjoint interiors and the remainder is $WXYZ$.
Its area is therefore half the original area.

</details>

### G · 3

Prove a necessary and sufficient condition on the diagonals of $ABCD$
for $WXYZ$ to be a square. If $WXYZ$ is a square, must $ABCD$ be one?

<details>
<summary>Hint</summary>

Translate equal adjacent sides and a right angle back to the diagonals.
Try changing where the diagonals meet.

</details>

<details>
<summary>Solution</summary>

Adjacent sides of $WXYZ$ have lengths $AC/2$ and $BD/2$, and their
directions are parallel to the diagonals. Thus the midpoint parallelogram
is a square exactly when the diagonals are equal in length and perpendicular.

For a counterexample to the second claim, draw perpendicular segments
$AC$ and $BD$ of length 10 meeting at $O$ inside both. Choose $AO=2$,
$OC=8$ and $BO=OD=5$. Join the endpoints in the order $A,B,C,D$.
The resulting quadrilateral is convex. Its midpoint parallelogram is a
square, but $AB^2=2^2+5^2=29$ and $BC^2=8^2+5^2=89$. The original
quadrilateral has unequal adjacent sides, so it cannot be a square.

</details>

[Browse all 100 topics](library/README.md) · [Share a question](https://github.com/OlympiadMathAI/MTAI/issues/new?template=dars.yml)
