# A second look at reflections

[Camp handouts](README.md)

A light ray leaves corner $A$ of a rectangle $ABCD$ and travels strictly inside it at first. At a side it reflects at equal angles and at a corner it stops. Count only reflections between launch and arrival. Draw $AB$ horizontally to the right and $AD$ vertically upwards.

## G1

Take $AB=4$ and $AD=3$. Launch the ray at $45^\circ$ to $AB$. Predict the final corner and the number of reflections without tracing the path one bounce at a time.

<details>
<summary>Hint</summary>

When the ray meets a wall, reflect the whole rectangle in the wall. Keep the ray moving straight into the copy.

</details>

<details>
<summary>Solution</summary>

The incoming ray and the mirror image of the outgoing ray form one straight line by the reflection law. Continuing with reflected copies tiles the plane. The ray now travels along the diagonal of a square whose side length is the first common positive multiple of 4 and 3, namely 12. Only there does it first meet both a vertical and a horizontal grid line together.

It crosses two interior vertical grid lines and three interior horizontal ones, making five reflections. Three widths take it to the right side after folding back, and four heights take it to the bottom. It ends at $B$.

</details>

## G2

Tile the plane by reflecting an arbitrary rectangle across its sides. In this tiling, which pairs of positive integers $p,q$ can be the numbers of widths and heights to the first corner reached? Determine the final corner and reflection count for every such pair.

<details>
<summary>Hint</summary>

A common divisor would put a grid vertex on the open segment. For the converse, compare the similar triangles made by two grid vertices on a single ray.

</details>

<details>
<summary>Solution</summary>

Write $w=AB$ and $h=AD$. Aim the straight ray from the origin at $(pw,qh)$. If a common divisor $d>1$ exists then $(pw/d,qh/d)$ is an earlier corner. Conversely, if the ray passes through $(iw,jh)$ first, similarity gives $i/p=j/q$. For coprime $p,q$, this would force $p$ to divide $i$, impossible for $0<i<p$. Thus the possible pairs are exactly the coprime ones.

Crossing each interior grid line once gives $(p-1)+(q-1)=p+q-2$ reflections. No two crossings coincide before the end. Folding back, an odd number of widths ends on the right and an odd number of heights ends at the top. Odd-odd gives $C$, odd-even gives $B$ and even-odd gives $D$. Both numbers cannot be even.

</details>

## G3

A ray stops after exactly twelve reflections. How many different launch directions are possible, and where do they end? For an arbitrary ray that stops, determine whether the parity of its reflection count alone identifies its final corner.

<details>
<summary>Hint</summary>

If $p+q$ is fixed, compare the common divisors of $p,q$ with those of $p,p+q$. Can swapping $p,q$ change the destination?

</details>

<details>
<summary>Solution</summary>

By G2 we need $p+q=14$ and $\gcd(p,q)=1$. Since common divisors of $p$ and $14-p$ are exactly those of $p$ and 14, the choices for $p$ are $1,3,5,9,11,13$. The six corresponding grid vertices give different directions because $q/p=14/p-1$ strictly decreases as $p$ increases. Both counts are odd, so all six rays end at $C$.

In general an even reflection count forces an even sum, hence two odd counts and destination $C$. For an odd count $r$, both $(1,r+1)$ and $(r+1,1)$ work, reaching $B$ and $D$ respectively.

</details>

## G4

Parametrize a terminating trip by the fraction $t$ of its total length already traveled. In units of the width and height separately, describe the folded position at time $t$. Which trips pass through the center, and when?

<details>
<summary>Hint</summary>

Track one coordinate through successive tiles. It increases from zero to one, decreases back to zero, and repeats. Which unfolded coordinates map to a half?

</details>

<details>
<summary>Solution</summary>

Let $F(x)$ be the distance from $x$ to the nearest even integer. On each interval from an even integer to the next odd integer it increases from zero to one, and on the next interval it returns to zero. This is exactly the effect of folding the grid. The straight ray has covered $pt$ widths and $qt$ heights by similarity, so the folded position is $(F(pt),F(qt))$ in the indicated units. Measuring in these units after unfolding avoids any assumption that the rectangle is square.

At the center both $2pt$ and $2qt$ are odd integers. Since $p,q$ are coprime, the reduced denominator of $2t$ divides both and must be one. The only possibility for $0<t<1$ is $t=1/2$. This works precisely when $p,q$ are both odd, exactly the trips to $C$.

</details>

## G5

Can a terminating ray reflect twice at the same point? Can it pass through an interior point three times? Prove your answers and decide whether two passages through one interior point can have parallel directions.

<details>
<summary>Hint</summary>

The equality $F(x)=F(y)$ means that $x-y$ or $x+y$ is an even integer. Apply this separately to the two coordinates. Can the same sign work for both?

</details>

<details>
<summary>Solution</summary>

Use $p,q,F$ from G2 and G4. A folded value $a$ comes from numbers $2k+a$ and $2k-a$ for integers $k$. Thus equal values correspond exactly to an even sum or an even difference.

Suppose the ray visits a point at times $0<s<t<1$. For each $m=p,q$, at least one of $m(t-s)$ and $m(t+s)$ is an even integer. Both coordinates cannot use the difference, since then $(t-s)/2$ has reduced denominator dividing both $p,q$ and so is an integer. This is impossible. The sum is ruled out in the same way, since $0<t+s<2$.

The coordinates must therefore use opposite choices. At a side, one folded value is zero or one, so both choices would work for that coordinate, a contradiction. In the interior an even difference keeps the direction of motion in that coordinate, while an even sum reverses it, by the increasing and decreasing intervals in G4. Exactly one component reverses. Thus the two passages cross with opposite slopes. There are only two possible slopes, so three passages would force a parallel pair.

</details>

## G6

Let $p,q$ be the coprime counts from G2. Find a formula for the number of distinct interior crossing points. Use it to find the greatest possible number of crossings on a trip with twelve reflections.

<details>
<summary>Hint</summary>

For two visits at $s<t$, take the half-sum and half-difference of their times. One is a multiple of $1/p$, the other a multiple of $1/q$. Plot the possible pairs in a rectangle.

</details>

<details>
<summary>Solution</summary>

By G5 exactly one of $(t+s)/2$ and $(t-s)/2$ is of the form $i/p$ and the other is $j/q$, for positive integers $i,j$. Their sum is $t<1$. Conversely take any positive pair with $i/p+j/q<1$. These fractions cannot be equal, since coprimality would force $p$ to divide $i$ although $0<i<p$. Set $s=|i/p-j/q|$ and $t=i/p+j/q$. Then $0<s<t<1$ and the sum and difference conditions of G5 give equal folded positions. Each crossing determines just one pair because there are only two visits and the sign choice in each coordinate is unique.

In the rectangle $1\le i<p$, $1\le j<q$, no pair satisfies $i/p+j/q=1$, again by coprimality. The half-turn $(i,j)\mapsto(p-i,q-j)$ interchanges the pairs below and above that line. Exactly $(p-1)(q-1)/2$ crossings result, including zero when either count is one.

For twelve reflections, G3 gives the list of possibilities. With $p+q=14$ the product $(p-1)(q-1)=36-(p-7)^2$ is largest at $p=5$ or $9$ among the allowed values. Either choice gives 16 crossings.

</details>
