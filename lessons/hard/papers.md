[Hard problems](README.md) · [Offline book](MTAI-hard.html)

# Mixed proof papers

Each paper contains four problems. Write complete proofs. If you need help, open the solutions menu at the end of the paper and follow a problem link for two hints and a proof.

[01](#paper-01) · [02](#paper-02) · [03](#paper-03) · [04](#paper-04) · [05](#paper-05) · [06](#paper-06) · [07](#paper-07) · [08](#paper-08)

[09](#paper-09) · [10](#paper-10) · [11](#paper-11) · [12](#paper-12) · [13](#paper-13) · [14](#paper-14) · [15](#paper-15) · [16](#paper-16)

[17](#paper-17) · [18](#paper-18) · [19](#paper-19) · [20](#paper-20) · [21](#paper-21) · [22](#paper-22) · [23](#paper-23) · [24](#paper-24)

[25](#paper-25) · [26](#paper-26) · [27](#paper-27) · [28](#paper-28) · [29](#paper-29) · [30](#paper-30) · [31](#paper-31) · [32](#paper-32)

## Paper 01

**1.** Real numbers $a,b,c$ satisfy $a+b+c=0$ and $a^2+b^2+c^2=6$. Find the largest possible value of $|(a-b)(b-c)(c-a)|$ and all triples attaining it.

**2.** Every entry of a $5\times16$ array is $+1$ or $-1$. You may negate entire rows or entire columns as often as you wish. What is the largest number of positive entries you can guarantee in the final array, regardless of the original array?

**3.** Fix distinct points $B,C$ on a circle and let $A$ vary along one of the open arcs between them. Let $I$ be the incenter of $ABC$ and $J$ the intersection of the internal bisector at $A$ with the external bisector at $B$. Prove that the midpoint of $IJ$ is fixed, and determine the length $IJ$ using only the fixed circle and arc.

**4.** Let $a,d$ be positive integers with $d$ odd. Form the list $a,a+d,\ldots,a+nd$, where $n\ge1$. Choose any odd integer weight for each entry, allowing negative weights. Prove that the sum of the weights divided by their corresponding entries, $\sum_{j=0}^n \frac{w_j}{a+jd}$, has even denominator in lowest terms. Determine the exact power of 2 in that denominator.

<details>
<summary>Hints and solutions for paper 01</summary>

[Problem 1](algebra.md#ha01) · [Problem 2](combinatorics.md#hc07) · [Problem 3](geometry.md#hg02) · [Problem 4](number-theory.md#hn04)

</details>

## Paper 02

**1.** In a triangle $ABC$ take $D,E,F$ on the open sides $BC,CA,AB$ respectively. Under what necessary and sufficient condition on the six side pieces do the perpendiculars to those sides through $D,E,F$ pass through one point? Now decide whether, under this concurrency condition, the triangle can have $BD>DC$, $CE>EA$ and $AF>FB$ simultaneously.

**2.** Two positive integers are in the fixed ratio $u:v$, where $u$ and $v$ are coprime positive integers. Determine all pairs $(a,b)$ in this ratio for which $a^2+b^2$ divides $a^3+b^3$. In particular, how small can $\gcd(a,b)$ be?

**3.** A real polynomial $P$ of degree at most five satisfies $P(k)=1/k$ for $k=1,2,3,4,5,6$. Without finding all its coefficients, determine $P(0)$ and $P(7)$. Prove that such a polynomial exists.

**4.** An $m\times n$ rectangle of unit cells is to be tiled by straight bars each covering $k$ consecutive cells in one row or one column, where $m,n\ge k\ge2$. Prove that a tiling exists exactly when at least one side is divisible by $k$. If $k$ divides $n$, determine every possible number of vertical bars, taking $m$ as the height.

<details>
<summary>Hints and solutions for paper 02</summary>

[Problem 1](geometry.md#hg03) · [Problem 2](number-theory.md#hn05) · [Problem 3](algebra.md#ha02) · [Problem 4](combinatorics.md#hc08)

</details>

## Paper 03

**1.** An $m\times n$ grid of lamps starts dark, where $m,n\ge2$. A switch toggles the four lamps in one block of two adjacent rows and two adjacent columns. Describe exactly which patterns can be made, and prove that for each possible pattern there is a unique shortest set of switches to press.

**2.** Start with any two positive real numbers $a_1,a_2$ and set $a_{n+2}=(1+a_{n+1})/a_n$ for $n\ge1$. Find the smallest possible sum of the first $500$ terms, together with the starting pairs that attain it.

**3.** Classify the composite positive integers $n$ for which $n$ fails to divide $m!$, where $m=\lfloor n/2\rfloor-1$.

**4.** Let $ABCDEFG$ be a regular heptagon in that order. Prove $\frac{1}{AB}=\frac{1}{AC}+\frac{1}{AD}$ without using trigonometry or quoting a cyclic quadrilateral product formula.

<details>
<summary>Hints and solutions for paper 03</summary>

[Problem 1](combinatorics.md#hc01) · [Problem 2](algebra.md#ha03) · [Problem 3](number-theory.md#hn06) · [Problem 4](geometry.md#hg04)

</details>

## Paper 04

**1.** Find all positive integers $n$ for which $n^2+2^n$ is a perfect square.

**2.** Find all points $P$ in the plane of a rectangle $ABCD$ such that $PA+PC=PB+PD$. Next determine which nondegenerate parallelograms have a point $P$ for which both $PA+PC=PB+PD$ and $PA\cdot PC=PB\cdot PD$.

**3.** A row contains the numbers 1 through 17 in some order. A move reverses a block of three consecutive entries. Characterize all rows that can be sorted into increasing order. Among sortable rows, find the largest possible minimum number of moves and determine every row attaining it.

**4.** Find every function $f$ from the reals to the reals such that $f(x+f(y))=f(x)+y$ for all real $x,y$, and $f$ is bounded below on the nonnegative reals.

<details>
<summary>Hints and solutions for paper 04</summary>

[Problem 1](number-theory.md#hn07) · [Problem 2](geometry.md#hg05) · [Problem 3](combinatorics.md#hc02) · [Problem 4](algebra.md#ha04)

</details>

## Paper 05

**1.** For an integer $n\ge3$, let $x_1,\ldots,x_n$ lie in $[0,1]$ with sum $n/3$. Determine the largest possible value of $\sum_{i=1}^n x_i^3$ and all equality cases.

**2.** In a tournament with $n\ge3$ players, each pair plays once, with one winner. Call a player a messenger if everyone else either lost to that player or lost to someone that player defeated. If nobody won every match, prove that at least three players are messengers. Show that three suffice for every tournament size $n\ge3$ by giving a suitable example.

**3.** The incircle of triangle $ABC$ touches $BC,CA,AB$ at $D,E,F$. Prove that $AD,BE,CF$ meet at a point $P$. If $X,Y,Z$ are the feet from $P$ to $BC,CA,AB$, show that $PX\cdot BC\cdot AF=PY\cdot CA\cdot BD=PZ\cdot AB\cdot CE$.

**4.** Show that for any positive integer $B$ there exists a prime $p>B$ such that $12\mid p-1$ and $p\mid x^4-x^2+1$ for some integer $x$. Give a construction of such an $x$ from $B$.

<details>
<summary>Hints and solutions for paper 05</summary>

[Problem 1](algebra.md#ha05) · [Problem 2](combinatorics.md#hc03) · [Problem 3](geometry.md#hg06) · [Problem 4](number-theory.md#hn08)

</details>

## Paper 06

**1.** A point $P$ inside triangle $ABC$ satisfies $\angle APB=\angle BPC=\angle CPA=120^\circ$. Construct the equilateral triangle $ABD$ outside $ABC$. Prove that $PA+PB+PC=CD$ and that every other point $Q$ of the plane has $QA+QB+QC>CD$.

**2.** Determine all triples of positive integers $x<y<z$ for which $\frac1x+\frac1y+\frac1z=\frac7{12}$.

**3.** A nonconstant real polynomial $P$ has leading coefficient one, splits completely into real linear factors and satisfies $P(x^2)=P(x)P(-x)$ for every real $x$. Classify all such polynomials.

**4.** A $4\times n$ board has each cell colored red or blue. No two rows and two columns may have all four corners of the same color. Find the largest possible $n$ and classify the colorings at that size up to rearranging columns.

<details>
<summary>Hints and solutions for paper 06</summary>

[Problem 1](geometry.md#hg07) · [Problem 2](number-theory.md#hn01) · [Problem 3](algebra.md#ha06) · [Problem 4](combinatorics.md#hc04)

</details>

## Paper 07

**1.** There are $n$ red and $n$ blue beads at positions $1,2,\ldots,2n$ on a line. Match red to blue by arcs above the line with no crossings. The cost of matching positions $i,j$ is $|i-j|$. Find the minimum total cost from the color sequence, then determine the sequences that make this minimum as large as possible.

**2.** Positive real numbers $x,y,z$ satisfy $xyz=1$. Find the maximum of $x/(1+x+xy)^2+y/(1+y+yz)^2+z/(1+z+zx)^2$ and all equality cases.

**3.** For $n>1$, let $g(n)$ be the greatest common divisor of all the coefficients of $(1+X)^n$ except the two end coefficients. Determine $g(n)$ for every $n$.

**4.** Squares are drawn externally on the sides $AB,BC,CD,DA$ of a strictly convex quadrilateral in counterclockwise order. Their centers are $W,X,Y,Z$ respectively. Prove $WY=XZ$ and $WY\perp XZ$.

<details>
<summary>Hints and solutions for paper 07</summary>

[Problem 1](combinatorics.md#hc05) · [Problem 2](algebra.md#ha07) · [Problem 3](number-theory.md#hn02) · [Problem 4](geometry.md#hg08)

</details>

## Paper 08

**1.** Fix a positive integer $k$. Among positive decimal multiples of $10^k-1$, find the least possible sum of digits. Describe every multiple attaining this minimum, with no restriction on its length.

**2.** Let $H$ be the orthocenter of an acute scalene triangle $ABC$. Mark the three side midpoints, the three feet of the altitudes and the three midpoints of $AH,BH,CH$. Prove that the nine marks lie on one circle, and locate its center.

**3.** A circular track has $p$ signs marked $+1$ and $q$ marked $-1$, where $p>q\ge1$. You choose a starting sign and read one complete clockwise lap, adding signs as you go. Determine how many starting positions make every nonempty running sum strictly positive. Distinct positions count separately even when the signs repeat periodically.

**4.** For real $x,y,z$ with $x+y+z=12$, minimize $\sqrt{x^2+4}+\sqrt{y^2+9}+\sqrt{z^2+16}$. Then find the exact minimum when the entries must be integers. Give all equality cases in both problems.

<details>
<summary>Hints and solutions for paper 08</summary>

[Problem 1](number-theory.md#hn03) · [Problem 2](geometry.md#hg01) · [Problem 3](combinatorics.md#hc06) · [Problem 4](algebra.md#ha08)

</details>

## Paper 09

**1.** Let $P$ be a polynomial with integer coefficients. Start at an integer $a_0$ and set $a_{j+1}=P(a_j)$. Suppose $a_m=a_0$ for some positive integer $m$. Prove that $a_2=a_0$. Then give a polynomial of degree at least two for which $a_1\ne a_0$ but $a_2=a_0$.

**2.** A finite connected network of vertices and undirected edges has one designated sink and at least one other vertex. There are no loops or parallel edges. Place finitely many chips at the other vertices. A vertex other than the sink may fire when it has at least as many chips as neighbors, sending one to each neighbor. The sink absorbs every chip it receives. Prove that every legal sequence continued whenever possible terminates and that the number of firings at each vertex is independent of the choices.

**3.** In an acute triangle $ABC$, choose $X,Y,Z$ in the open sides $BC,CA,AB$ respectively. Prove that the perimeter of $XYZ$ has a unique minimum. Determine the minimizing points.

**4.** A staircase has $n$ rows containing $1,2,\ldots,n$ tiles. They can all be rearranged into a square of side $m$ tiles. Give a recurrence that generates every possible pair of positive integers $(n,m)$ exactly once, and prove that it misses none.

<details>
<summary>Hints and solutions for paper 09</summary>

[Problem 1](algebra.md#ha09) · [Problem 2](combinatorics.md#hc15) · [Problem 3](geometry.md#hg10) · [Problem 4](number-theory.md#hn12)

</details>

## Paper 10

**1.** Let $I,O$ be the incenter and circumcenter of a triangle $ABC$, and let $r,R$ be the corresponding radii. A circle centered at $I$ has radius $\sqrt{2Rr}$. Determine, using only $R,r$, when two distinct tangents to this new circle can be drawn from $O$. Find their lengths when they exist. Derive any identity involving $OI$ that you use.

**2.** Integers $a,b,c,d$ are fixed. Suppose $n^4+an^3+bn^2+cn+d$ is a perfect square for infinitely many positive integers $n$. Prove that the polynomial itself is the square of a polynomial with integer coefficients. Determine the resulting conditions on $a,b,c,d$.

**3.** For positive $x,y,z$ with $x+y+z=1$, set $D=\max(x,y,z)-\min(x,y,z)$. Find the largest constant $K$ for which $(x-y)^2/(x+y)+(y-z)^2/(y+z)+(z-x)^2/(z+x)\ge KD^2$ always holds. Determine when there is equality.

**4.** A finite tree has a collection of nonempty connected sets of vertices. Prove that the fewest vertices needed to meet every set equals the largest number of pairwise disjoint sets in the collection.

<details>
<summary>Hints and solutions for paper 10</summary>

[Problem 1](geometry.md#hg11) · [Problem 2](number-theory.md#hn13) · [Problem 3](algebra.md#ha10) · [Problem 4](combinatorics.md#hc16)

</details>

## Paper 11

**1.** A family $\mathcal{F}$ consists of subsets of $\{1,\ldots,n\}$, where $n\ge1$. For any $A,B\in\mathcal{F}$, even if $A=B$, their symmetric difference $A\triangle B$ must lie outside $\mathcal{F}$. Here symmetric difference keeps elements belonging to exactly one set. Find the maximum family size and describe all maximizing families.

**2.** Determine all real polynomials $P$ satisfying $P(x)^2-P(x-1)P(x+1)=2P(x)$ for every real number $x$.

**3.** A right triangle has positive integer side lengths with greatest common divisor 1. Its incircle has prime radius $p$. Find all possible perimeters for each prime $p$ and prove that each occurs.

**4.** A strictly convex quadrilateral $ABCD$ has a circle tangent to all four sides, with center $I$. Its diagonals have distinct midpoints $M,N$. Prove that $M,I,N$ are collinear.

<details>
<summary>Hints and solutions for paper 11</summary>

[Problem 1](combinatorics.md#hc09) · [Problem 2](algebra.md#ha11) · [Problem 3](number-theory.md#hn14) · [Problem 4](geometry.md#hg12)

</details>

## Paper 12

**1.** Let $P$ be a nonconstant polynomial with integer coefficients. Prove that there exist infinitely many positive integers $n_1<n_2<\cdots$ such that the numbers $|P(n_i)|$ are greater than 1 and pairwise coprime if and only if no prime divides $P(n)$ for every positive integer $n$. Here $|x|$ denotes absolute value.

**2.** In triangle $ABC$ take $D,E,F$ on the open sides $BC,CA,AB$. The circles through $A,E,F$ and $B,F,D$ intersect again at a point $P$ strictly inside $ABC$. Prove that $P$ also lies on the circumcircle of $CDE$. If the three circumcenters $U,V,W$ of $AEF,BFD,CDE$ are noncollinear, prove that $UVW$ is directly similar to $ABC$ in this order.

**3.** A student marks cells on an $m\times n$ board with $m,n\ge3$. Every marked cell must be the only mark in its row or the only mark in its column, or both. Find the largest possible number of marks and describe all extremal boards.

**4.** Classify all functions $f$ from the reals to the reals satisfying $f(xf(x)+f(y))=f(x)^2+y$ for every real $x,y$. No regularity is assumed.

<details>
<summary>Hints and solutions for paper 12</summary>

[Problem 1](number-theory.md#hn15) · [Problem 2](geometry.md#hg13) · [Problem 3](combinatorics.md#hc10) · [Problem 4](algebra.md#ha12)

</details>

## Paper 13

**1.** A sequence of real numbers starts with $a_0=2$ and a rational value $a_1$. It satisfies $a_{n+2}=a_1a_{n+1}-a_n$ for $n\ge0$. Determine every $a_1$ for which the sequence is periodic from the start and find each least positive period.

**2.** Write down every binary string of length $n\ge1$ exactly once in a line so that consecutive strings differ in exactly one position. Given the two strings prescribed as the first and last, prove a necessary and sufficient condition for such an ordering.

**3.** Points $D,E,F$ on the sides $BC,CA,AB$ of a triangle satisfy $BD=BC/3$, $CE=CA/3$ and $AF=AB/3$. Lines $BE,CF$ meet at $P$, lines $CF,AD$ at $Q$, and lines $AD,BE$ at $R$. Prove that triangle $PQR$ has exactly one seventh of the area of $ABC$.

**4.** Fix $N\ge2$. Consider all ordered pairs of coprime positive integers $(b,d)$ with $b,d\le N$ and $b+d>N$. Prove that the sum of $1/(bd)$ over these pairs is exactly 1.

<details>
<summary>Hints and solutions for paper 13</summary>

[Problem 1](algebra.md#ha13) · [Problem 2](combinatorics.md#hc11) · [Problem 3](geometry.md#hg14) · [Problem 4](number-theory.md#hn16)

</details>

## Paper 14

**1.** Points $P,Q$ lie inside triangle $ABC$. At each vertex, the line to $P$ reflects in the internal angle bisector to the line to $Q$. Prove that the six perpendicular feet of $P,Q$ on the three sidelines lie on a single circle. Give a construction of its center.

**2.** Find all positive integers for which the sum of all positive divisors, including the integer itself, is a power of 2. Count $1=2^0$ as a power of 2.

**3.** Two triples of positive real numbers have equal sums, equal sums of cubes and equal sums of fifth powers. Prove that the triples coincide up to order. Does the conclusion survive if arbitrary real entries are allowed?

**4.** A circular belt carries a binary word. Reading $n$ consecutive bits clockwise from any position gives a window, wrapping around as needed. For every $n\ge3$, find the shortest belt on which every nonconstant binary word of length $n$ occurs as a window. Prove existence at that length.

<details>
<summary>Hints and solutions for paper 14</summary>

[Problem 1](geometry.md#hg15) · [Problem 2](number-theory.md#hn09) · [Problem 3](algebra.md#ha14) · [Problem 4](combinatorics.md#hc12)

</details>

## Paper 15

**1.** The same $kr$ students are grouped twice, once in the morning and once in the afternoon, into $r$ groups of $k$ students. The groupings may be entirely different. Show that it is possible to assign each student one of $k$ roles so that every group in both sessions contains each role exactly once. Assume $k,r$ are positive integers.

**2.** Let $a_1<\cdots<a_n$ be real numbers with $n\ge2$, and let $w_1,\ldots,w_n$ be positive real numbers. Prove that $\sum_{j=1}^n\frac{w_j}{x-a_j}=1$ has exactly $n$ real solutions. Locate one in each of $n$ disjoint intervals and determine the sum of their squares in terms of the data.

**3.** For which integers $n\ge2$ is there a permutation $a_0,\ldots,a_{n-1}$ of $0,\ldots,n-1$ such that the sums $i+a_i$ give all residues modulo $n$, and the differences $i-a_i$ also give all residues modulo $n$?

**4.** The tangents at $B,C$ to the circumcircle of triangle $ABC$ meet at $T$. Assume $A$ lies on the major arc $BC$ and that $AT$ meets the open segment $BC$ at $D$. Prove $BD/DC=AB^2/AC^2$. Then find the unique point of $BC$ whose distances to the lines $AB$ and $AC$ are in the ratio $AB:AC$.

<details>
<summary>Hints and solutions for paper 15</summary>

[Problem 1](combinatorics.md#hc13) · [Problem 2](algebra.md#ha15) · [Problem 3](number-theory.md#hn10) · [Problem 4](geometry.md#hg16)

</details>

## Paper 16

**1.** Let $F_0=0$, $F_1=1$ and $F_{j+2}=F_{j+1}+F_j$. Given $n\ge5$, find the smallest positive index $t$ for which $F_{n-1}F_{n+1}$ divides $F_t$.

**2.** Take a point $P$ off the three sidelines of a triangle $ABC$. Drop perpendiculars from $P$ to lines $BC,CA,AB$ at $X,Y,Z$ respectively. Prove that $X,Y,Z$ are collinear exactly when $P$ is on the circumcircle of $ABC$. The perpendiculars may land on extended sides.

**3.** A street has spaces numbered 1 through $n$. Each of $m$ labeled cars, where $1\le m\le n$, chooses a preferred space. The cars arrive in label order. Each takes the first vacant space at or after its preference, failing if none exists. Count the preference lists for which every car parks. Prove also that success is independent of the arrival order.

**4.** Let $x,y,z$ be positive real numbers with $xyz=1$. Prove that $1/(1+x)^2+1/(1+y)^2+1/(1+z)^2\ge3/4$ and find every equality case.

<details>
<summary>Hints and solutions for paper 16</summary>

[Problem 1](number-theory.md#hn11) · [Problem 2](geometry.md#hg09) · [Problem 3](combinatorics.md#hc14) · [Problem 4](algebra.md#ha16)

</details>

## Paper 17

**1.** Let $a<b<c<d$ be integers. Prove that $(x-a)(x-b)(x-c)(x-d)+1$ is a product of two positive-degree polynomials with integer coefficients if and only if $a,b,c,d$ are consecutive integers.

**2.** A subset of players in a tournament is called ordered if they can be listed so that everyone in the list defeated all later players. Each pair plays exactly once with no draws. Find the smallest tournament size that always guarantees an ordered subset of four players.

**3.** In triangle $ABC$ the internal angle bisectors from $B,C$ meet the opposite sides at $E,F$. If $AB>AC$, prove that $BE>CF$. Deduce that equality of the two bisector lengths forces equality of the two adjacent sides.

**4.** Find all positive integers $k$ for which $x^2+y^2+5=kxy$ has positive integer solutions. Give a procedure that produces every solution for each such $k$.

<details>
<summary>Hints and solutions for paper 17</summary>

[Problem 1](algebra.md#ha17) · [Problem 2](combinatorics.md#hc23) · [Problem 3](geometry.md#hg18) · [Problem 4](number-theory.md#hn20)

</details>

## Paper 18

**1.** For every side of a nondegenerate triangle $ABC$, construct the equilateral triangle on its outside. Let $X,Y,Z$ be the centers of the equilateral triangles on $BC,CA,AB$, respectively. Prove that $XYZ$ is equilateral using only rotations and elementary properties of triangles.

**2.** For each positive integer $r$, construct an odd integer $n$ with exactly $r$ distinct prime divisors such that $n\mid 2^n+1$. Require that no prime except 3 occurs more than once in $n$.

**3.** Let $n\ge2$ be an integer and $c$ a real number. Classify all nonnegative real lists $x_1,\ldots,x_n$ satisfying $x_{i+1}=c-x_i^2$ for every $i$, with $x_{n+1}=x_1$. Specify exactly when nonconstant lists exist.

**4.** A family of subsets of a 12-element set contains no three distinct members $A,B,C$ with $A\subsetneq B\subsetneq C$. Find its maximum size. Determine all families attaining that size.

<details>
<summary>Hints and solutions for paper 18</summary>

[Problem 1](geometry.md#hg19) · [Problem 2](number-theory.md#hn21) · [Problem 3](algebra.md#ha18) · [Problem 4](combinatorics.md#hc24)

</details>

## Paper 19

**1.** A family of subsets of an $n$-element set, with $n\ge2$, has the following property. Any two members, possibly equal, have a common element and also omit a common element. Find the maximum possible size of the family.

**2.** Let $n\ge5$ and let $x_1,\ldots,x_n$ be nonnegative reals with sum one. Put $x_{n+1}=x_1$. Determine the largest possible value of $Q=\sum_{i=1}^n x_i x_{i+1}$ and classify all maximizing lists.

**3.** Let $p$ be an odd prime. How many integers $a$ with $1\le a\le p-2$ have the property that both $a$ and $a+1$ are remainders of squares on division by $p$? Express the count in terms of $p$.

**4.** In a strictly convex quadrilateral $ABCD$ suppose $AB+CD=BC+DA$. Prove that a circle touches all four side segments. In your proof, explain how you exclude a circle that touches only an extension of a side.

<details>
<summary>Hints and solutions for paper 19</summary>

[Problem 1](combinatorics.md#hc17) · [Problem 2](algebra.md#ha19) · [Problem 3](number-theory.md#hn22) · [Problem 4](geometry.md#hg20)

</details>

## Paper 20

**1.** Given a positive integer $k$, prove that there are infinitely many positive integers $N$ for which none of $N+1,\ldots,N+k$ is a sum of two integer squares.

**2.** Let $P$ be strictly inside triangle $ABC$ and let $x,y,z$ be its distances from the lines $BC,CA,AB$. Prove $PA+PB+PC\ge 2(x+y+z)$. Determine all cases of equality.

**3.** Fix $n\ge2$. Among all choices of $2n+1$ points on a circle with no two diametrically opposite, find the greatest number of triangles formed by these points that contain the center. Describe exactly when equality holds in terms of the points in each open semicircle starting at a chosen point.

**4.** Find every function $f$ from $[0,1]$ to $[0,1]$ satisfying $f(x)f(y)+f(1-xy)=1$ for all $x,y$ in the interval.

<details>
<summary>Hints and solutions for paper 20</summary>

[Problem 1](number-theory.md#hn23) · [Problem 2](geometry.md#hg21) · [Problem 3](combinatorics.md#hc18) · [Problem 4](algebra.md#ha20)

</details>

## Paper 21

**1.** Let $x_1=\sqrt2$ and $x_{n+1}=x_n+1/x_n$ for $n\ge1$. Set $H_0=0$ and $H_m=1+1/2+\cdots+1/m$ for $m\ge1$. Prove that $0\le2n+H_{n-1}/2-x_n^2<1/4$ for every positive integer $n$, yet $x_n^2-2n$ is unbounded.

**2.** The vertices of a tree are labeled $1,\ldots,n$, with $n\ge3$. Vertex $i$ has $a_i$ available colors, where every $a_i$ is a positive integer. At each vertex color all incident edge ends except one, using its own palette with repetition allowed. The uncolored end at each vertex is prescribed to be the one leading to its smallest-labeled neighbor. Count all such decorated labeled trees, allowing the tree itself to vary.

**3.** In a triangle $ABC$, let $X$ be the third vertex of the equilateral triangle on $BC$ lying on the same side of $BC$ as $A$. Write $K$ for the area of $ABC$. Express $AB^2+AC^2+BC^2-4\sqrt{3}K$ as a single squared distance times a fixed constant. Then prove that among triangles with a fixed sum of squared side lengths the greatest area occurs exactly for equilateral triangles.

**4.** For a real number $x$, let $\|x\|$ be its distance to the nearest integer. Fix an integer $n\ge2$. For real $\alpha$ such that $k\alpha$ is never integral for integers $1\le k\le n$, find the minimum of $\sum_{k=1}^n \frac{n+1-k}{\|k\alpha\|}$ and all equality cases.

<details>
<summary>Hints and solutions for paper 21</summary>

[Problem 1](algebra.md#ha21) · [Problem 2](combinatorics.md#hc19) · [Problem 3](geometry.md#hg22) · [Problem 4](number-theory.md#hn24)

</details>

## Paper 22

**1.** Triangle $ABC$ is scalene and acute, with orthocenter $H$. Let $P$ lie on the open arc $BC$ of its circumcircle avoiding $A$. Reflect $P$ in lines $BC,CA,AB$ to $X,Y,Z$. Prove that the three reflected points lie on a line through $H$. Assume none of the reflected points equals $H$.

**2.** Fix $n\ge2$. For each list of distinct integers $x_1,\ldots,x_n$ form the positive integer $\prod_{1\le i<j\le n}|x_i-x_j|$. Find the greatest common divisor of all numbers obtainable in this way.

**3.** For nonnegative reals $a,b,c$ with $a+b+c=1$, find the maximum of $a^2b+b^2c+c^2a$ and all ordered triples giving it.

**4.** The edges of a complete graph on $n\ge3$ vertices are colored so that no triangle uses three distinct colors. Determine the maximum possible number of colors. Show moreover that at this maximum one can split the vertices into two nonempty groups with all edges between the groups the same color.

<details>
<summary>Hints and solutions for paper 22</summary>

[Problem 1](geometry.md#hg23) · [Problem 2](number-theory.md#hn17) · [Problem 3](algebra.md#ha22) · [Problem 4](combinatorics.md#hc20)

</details>

## Paper 23

**1.** A transmitter uses binary words of length 15. An adversary may change at most one bit in a transmitted word, and the receiver must always determine the original word uniquely. Find the largest possible number of allowed words and give a decoding rule attaining it.

**2.** Let $f$ be a nondecreasing function from the positive integers to the positive reals. Suppose $f(mn)=f(m)f(n)$ for all positive integers $m,n$ and $f(2)+f(3)=13$. Determine $f$ without assuming it takes integer values.

**3.** For positive integers $n$, put $a_n=\lfloor n\sqrt2\rfloor$ and $b_n=a_n+2n$. Prove that exactly one of these lists contains each positive integer. Then express $a_{b_n}$ using only $a_n$ and $n$.

**4.** Points $A,C,B$ lie in that order on a line. Inside the disk of diameter $AB$ place the disk of diameter $AC$. Let $K_0$ be the circle with diameter $CB$. For $n\ge1$ a circle $K_n$ lies inside the large disk, tangent internally to its boundary and externally to the circle on $AC$. It also touches $K_{n-1}$ externally. All these circles are distinct, avoid $A$, and for $n\ge1$ lie in the same open half-plane above $AB$. Prove that the center of $K_n$ is at height $2n$ times its radius above $AB$.

<details>
<summary>Hints and solutions for paper 23</summary>

[Problem 1](combinatorics.md#hc21) · [Problem 2](algebra.md#ha23) · [Problem 3](number-theory.md#hn18) · [Problem 4](geometry.md#hg24)

</details>

## Paper 24

**1.** A function $f$ on the nonnegative integers takes integer values and satisfies $0\le f(n)\le n^2$. For every pair $n>m\ge0$, the integer $n-m$ divides $f(n)-f(m)$. Determine every such function.

**2.** In a circle with chord $AB$, let $M$ be its midpoint. Two other distinct chords $CD,EF$ pass through $M$. Lines $CF$ and $DE$ meet the open segment $AB$ at distinct points $X,Y$ respectively. Prove that $M$ is the midpoint of $XY$.

**3.** Initially some cells of an $m\times n$ rectangular grid are inked. You may ink a new cell whenever at least two side-neighbors are already inked. Ink is permanent. Determine the fewest initially inked cells that allow the entire grid to be filled, for all $m,n\ge1$.

**4.** Define $F(x)=x^2+1$. Classify all real polynomials $P$ such that $P(F(x))=F(P(x))$ for all real $x$.

<details>
<summary>Hints and solutions for paper 24</summary>

[Problem 1](number-theory.md#hn19) · [Problem 2](geometry.md#hg17) · [Problem 3](combinatorics.md#hc22) · [Problem 4](algebra.md#ha24)

</details>

## Paper 25

**1.** Fix a nonnegative integer $c$. Starting with arbitrary positive integers $u_1,u_2$, define $u_{n+2}=(u_{n+1}^2+c u_{n+1}+1)/u_n$ for $n\ge1$. Find the smallest integer $L\ge2$ such that whenever the first $L$ terms are integers, every term is an integer. Find the analogous minimum if an integer block of length $L$ is known to begin at some index greater than one.

**2.** There are $n\ge3$ players. Each pair is to play once, with no draw. Given nonnegative integers $s_1\le\cdots\le s_n$, prove that the players can finish with these win counts and with a directed path of wins from every player to every other player if and only if $\sum_{i=1}^n s_i=\binom{n}{2}$ and $\sum_{i=1}^k s_i>\binom{k}{2}$ for every $1\le k<n$. A path of wins means each player on the path defeated the next.

**3.** Four circles of positive radii are pairwise externally tangent. Write $a,b,c,d$ for the reciprocals of the radii. Prove $(a+b+c+d)^2=2(a^2+b^2+c^2+d^2)$ by reducing the configuration to one with two parallel lines.

**4.** For an integer $n\ge2$, find the smallest $L$ such that from every list of $L$ integers, possibly with repetitions, one can choose exactly $n$ entries at different positions whose sum is divisible by $n$.

<details>
<summary>Hints and solutions for paper 25</summary>

[Problem 1](algebra.md#ha25) · [Problem 2](combinatorics.md#hc31) · [Problem 3](geometry.md#hg26) · [Problem 4](number-theory.md#hn28)

</details>

## Paper 26

**1.** Six distinct points $A,B,C,D,E,F$ lie in that order on a circle. Lines $AB,CD,EF$ form a nondegenerate triangle, and no two opposite sides of the hexagon are parallel. Prove that $AB\cap DE$, $CD\cap FA$ and $EF\cap BC$ lie on one line. Use an argument with ratios and circle powers.

**2.** Call $a<b<c$ a special triple if these are positive integers and $ab+1,ac+1,bc+1$ are all perfect squares. Prove that $c\ge a+b+2\sqrt{ab+1}$, and show that equality is attainable for every pair $a<b$ with $ab+1$ square. Prove also that when the inequality is strict, one can replace $c$ by a smaller positive integer and, after reordering, obtain another special triple.

**3.** A real function $f$ satisfies $f(x+y)+f(x-y)=2f(x)$ for all real $x,y$. In addition, $f(t)f(1/t)=f(1)^2$ for every nonzero real $t$, and $f(1)\ne0$. Determine all such functions without imposing a continuity assumption.

**4.** A finite group of at least three people has a symmetric friendship relation, with no one their own friend. Every two distinct people have exactly one common friend, whether or not they are friends themselves. Classify all possible friendship networks. You may use elementary real linear algebra.

<details>
<summary>Hints and solutions for paper 26</summary>

[Problem 1](geometry.md#hg27) · [Problem 2](number-theory.md#hn29) · [Problem 3](algebra.md#ha26) · [Problem 4](combinatorics.md#hc32)

</details>

## Paper 27

**1.** Let $r\ge3$ and $k\ge1$. A bouquet consists of $r$ distinct sets for which all pairwise intersections are exactly the same set, possibly empty. Prove that every finite family of more than $k!(r-1)^k$ distinct sets of size $k$ contains a bouquet. Construct a family of $(r-1)^k$ sets of size $k$ containing none.

**2.** Let $n\ge2$ be an integer. For real numbers $x_0,\ldots,x_{n+1}$ with $x_0=x_{n+1}=0$, determine the largest $K$ such that $\sum_{j=0}^n (x_{j+1}-x_j)^2\ge K\sum_{j=1}^n x_j^2$ for every choice of entries. Find all equality cases.

**3.** A bijection $f$ of the positive integers satisfies $f(\gcd(m,n))=\gcd(f(m),f(n))$ for all positive $m,n$. Let $\tau(n)$ be the number of positive divisors of $n$. Suppose $f(n+1)-f(n)\le\tau(n)$ for every $n$. Determine $f$.

**4.** Let $P$ be a point strictly inside equilateral triangle $ABC$ with $PA=3$, $PB=4$ and $PC=5$. Determine the side length of $ABC$ and prove that a configuration with these data exists. Do not use trigonometry.

<details>
<summary>Hints and solutions for paper 27</summary>

[Problem 1](combinatorics.md#hc25) · [Problem 2](algebra.md#ha27) · [Problem 3](number-theory.md#hn30) · [Problem 4](geometry.md#hg28)

</details>

## Paper 28

**1.** For a prime $p\ge5$, let $H=1+\frac12+\cdots+\frac1{p-1}$. Prove that the numerator of $H$ in lowest terms is divisible by $p^2$. Use this to prove that $\binom{2p-1}{p-1}-1$ is divisible by $p^3$.

**2.** The incircle of a scalene triangle $ABC$ has center $I$ and touches $BC,CA,AB$ at $D,E,F$. Reflect each contact point in the midpoint of its side to obtain $D',E',F'$. Prove that $AD',BE',CF'$ are concurrent at a point $N$, and determine the order and ratio in which the centroid $G$ divides $IN$.

**3.** Suppose $n\ge2k$ and $k\ge1$. A family of $k$-element subsets of an $n$-element set has every two members intersecting. Find the maximum size. For $n=2k$, also determine exactly how many maximizing families there are on a fixed labeled set.

**4.** For $n\ge3$, positive reals $x_1,\ldots,x_n$ sum to one. Prove that $\prod_{i=1}^n(1-x_i)\ge(1-1/n)^n(n^n\prod_{i=1}^n x_i)^{1/(n-1)}$. Determine all equality cases. Then show that replacing the exponent $1/(n-1)$ by any smaller real number makes the assertion false.

<details>
<summary>Hints and solutions for paper 28</summary>

[Problem 1](number-theory.md#hn31) · [Problem 2](geometry.md#hg29) · [Problem 3](combinatorics.md#hc26) · [Problem 4](algebra.md#ha28)

</details>

## Paper 29

**1.** Let $0<a_1<\cdots<a_n$ be real, with $n\ge2$. Find the unique real list $x_1,\ldots,x_n$ satisfying $\sum_{j=1}^n\frac{x_j}{a_i+a_j}=1$ for every $1\le i\le n$. Prove that its signs alternate and determine $\sum_{j=1}^n x_j$ without summing the individual formulas.

**2.** For $m\ge2$, three paths start at $(0,0),(0,1),(0,2)$ and end respectively at $(2m,m),(2m,m+1),(2m,m+2)$. Each step is $(1,0)$ or $(1,1)$. Find a closed formula for the number of triples of paths in which no two paths have a common vertex.

**3.** In a scalene triangle $ABC$ write $a=BC,b=CA,c=AB$. Prove that exactly two points $P$ in the plane satisfy $a\cdot PA=b\cdot PB=c\cdot PC$. If they are $P,Q$ and the circumcenter and circumradius are $O,R$, prove that $P,Q$ lie on the same ray from $O$ and $OP\cdot OQ=R^2$.

**4.** Determine every positive integer $k$ for which $(x+y+z)^2=kxyz$ has a solution in positive integers. For each admissible $k\ge5$, give a procedure generating every positive integer solution.

<details>
<summary>Hints and solutions for paper 29</summary>

[Problem 1](algebra.md#ha29) · [Problem 2](combinatorics.md#hc27) · [Problem 3](geometry.md#hg30) · [Problem 4](number-theory.md#hn32)

</details>

## Paper 30

**1.** One triangle is inscribed in a circle $\Gamma$ and has a smaller circle $\omega$ as its incircle. Pick any $A$ on $\Gamma$ and draw the two tangents from $A$ to $\omega$. Let their second intersections with $\Gamma$ be $B,C$. Prove that $\omega$ is also the incircle of $ABC$.

**2.** Let $p$ be prime with $p\equiv1\pmod4$. Prove that exactly one ordered pair of positive integers $a<b$ satisfies $a^2+b^2=p$.

**3.** Fix an integer $n\ge2$. Among real polynomials $P$ of degree at most $n$ satisfying $|P(x)|\le1$ for every $-1\le x\le1$, find the largest possible value of $P(3)$. Prove that only one polynomial attains the maximum.

**4.** Choose $2^k$ distinct binary strings of length $n$, where $0\le k\le n$. Find the largest possible number of unordered pairs that differ in exactly one coordinate. Prove that equality determines the entire family up to permuting coordinates and interchanging zero and one in individual coordinates.

<details>
<summary>Hints and solutions for paper 30</summary>

[Problem 1](geometry.md#hg31) · [Problem 2](number-theory.md#hn25) · [Problem 3](algebra.md#ha30) · [Problem 4](combinatorics.md#hc28)

</details>

## Paper 31

**1.** Let $p$ be prime and put $N=p^2+p+1$. An $N\times N$ array contains zeros and ones. No rectangle formed by two distinct rows and two distinct columns has four ones at its corners. Find the maximum number of ones. In every maximizing array, how many columns contain a one in both of two specified distinct rows?

**2.** For an integer $n\ge4$, let $x_1,\ldots,x_n$ be real numbers with $\sum x_i=0$ and $\sum x_i^2=1$. Find the maximum of $\sum x_i^4$ and classify all maximizing lists.

**3.** Prove that no three distinct integer squares in arithmetic progression have a common difference that is itself a square.

**4.** In an acute scalene triangle $ABC$, let $O,H,I$ be the circumcenter, orthocenter and incenter, and $R,r$ the circumradius and inradius. Write $N$ for the midpoint of $OH$. Prove that the circle with center $N$ and radius $R/2$ is internally tangent to the incircle. Derive the center-distance identities you need.

<details>
<summary>Hints and solutions for paper 31</summary>

[Problem 1](combinatorics.md#hc29) · [Problem 2](algebra.md#ha31) · [Problem 3](number-theory.md#hn26) · [Problem 4](geometry.md#hg32)

</details>

## Paper 32

**1.** For $n\ge0$ define $C_n=\frac1{n+1}\binom{2n}{n}$. Prove these numbers are integers. For an integer $r\ge2$, determine the exponent of 2 in $C_0 C_1\cdots C_{2^r-2}$ and the number of factors in this product divisible by 4 but not 8.

**2.** Let $ABCD$ be a strictly convex cyclic quadrilateral in that order, and let $U,V,W,X$ be the incenters of triangles $ABC,BCD,CDA,DAB$ respectively. Prove that $UVWX$ is a rectangle.

**3.** A school has $n\ge2$ students. In each round two disjoint nonempty groups are chosen, possibly leaving some students out. The round carries a positive real weight. Each pair of students on opposite sides in that round receives that weight as a contribution to its total. Every unordered pair must end with total exactly 1. What is the smallest number of rounds possible?

**4.** A list of $n\ge2$ real numbers is erased. You are given the multiset of all sums $x_i+x_j$ with $i<j$, counting repeated sums separately. Determine exactly which integers $n$ guarantee that the original list is uniquely determined up to order.

<details>
<summary>Hints and solutions for paper 32</summary>

[Problem 1](number-theory.md#hn27) · [Problem 2](geometry.md#hg25) · [Problem 3](combinatorics.md#hc30) · [Problem 4](algebra.md#ha32)

</details>
