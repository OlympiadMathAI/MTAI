# Counting the same thing twice

[Camp handouts](README.md)

Join every pair of $n\ge3$ points by one edge, red or blue. A triangle is any three points together with their edges. Let $T$ count the triangles with all three edges the same color. The red degree $r_v$ counts the red edges at point $v$.

## C1

Can five points have no single-color triangle? Describe every such coloring up to renaming points. Then show that six points always give at least one.

<details>
<summary>Hint</summary>

Inspect the neighbors joined to one point by edges of the same color. What happens if there are three such neighbors?

</details>

<details>
<summary>Solution</summary>

Suppose a point has three red neighbors. A red edge among those neighbors completes a red triangle through the point. If no such edge exists, the three neighbors form a blue triangle. The same argument works with the colors exchanged. With six points, at least three of the five edges at any point have the same color.

With five points and no single-color triangle, each point must therefore have two edges of each color. Follow red edges, always leaving by the edge other than the one just taken. The first repeated point must be the start, because returning to any other point would require a third red edge there. This gives a cycle with no red edges leading out. It uses at least four points, since a red triangle is forbidden. One leftover point could not have two red neighbors, so the cycle uses all five.

Conversely, color a pentagon's sides red and its diagonals blue. Each color forms a cycle of length five, so neither contains a triangle. Every possible red cycle can be labeled in this order.

</details>

## C2

Call two edges meeting at a point a mixed corner if their colors differ. Count mixed corners in two ways to express $T$ using only $n$ and the red degrees.

<details>
<summary>Hint</summary>

One triangle can contain several corners. Draw a triangle with two red edges and one blue edge, then mark its mixed corners.

</details>

<details>
<summary>Solution</summary>

At $v$, choose one red and one blue edge in $r_v(n-1-r_v)$ ways. Their other endpoints determine the third edge, so each corner belongs to exactly one triangle. A triangle counted by $T$ has no mixed corners. Every other triangle has exactly two, at the ends of the edge whose color occurs only once.

There are $\binom{n}{3}$ triangles in total. Thus $\sum_v r_v(n-1-r_v)=2(\binom{n}{3}-T)$, giving $T=\binom{n}{3}-\frac12\sum_v r_v(n-1-r_v)$. A common mistake is to divide the corner count by three. In a two-color triangle one corner has matching colors and never enters that count.

</details>

## C3

For even $n=2m$, find the minimum possible $T$. Give a coloring that attains it and characterize every minimizing coloring by its red degrees. What is the sharp guarantee for six points?

<details>
<summary>Hint</summary>

The two color degrees at one point sum to an odd number. How close together can they be? Try splitting the points into equal groups.

</details>

<details>
<summary>Solution</summary>

The two degrees sum to $2m-1$. Their product is at most $m(m-1)$, since $m(m-1)-r_v(2m-1-r_v)=(r_v-m)(r_v-m+1)$ is a product of consecutive integers. Equality occurs just for $r_v=m-1$ or $r_v=m$.

By C2, the minimum is at least $\binom{2m}{3}-m^2(m-1)$. Split the points into two groups of size $m$. Color edges within each group red and edges between groups blue. Every point has red degree $m-1$, so the bound is attained. The only single-color triangles lie inside the groups, giving the minimum $2\binom{m}{3}$, where $\binom{2}{3}=0$.

A coloring attains this minimum exactly when every red degree belongs to $\{m-1,m\}$, since any strict loss at one point cannot be offset elsewhere. In particular, six points force at least two single-color triangles, and two are possible.

</details>

## C4

For odd $n=2m+1$, let $D$ be the sum of the squares of the differences $r_v-m$. Express $2T-D$ in terms of $n$ alone. Prove that $D$ has the same parity as $m$.

<details>
<summary>Hint</summary>

Complete a square at each point. When you add all the red degrees, how many times does each red edge appear?

</details>

<details>
<summary>Solution</summary>

Now $r_v(2m-r_v)=m^2-(r_v-m)^2$. Summing in C2 gives $2T-D=2\binom{n}{3}-nm^2=n(n-1)(n-5)/12$. Write $B=n(n-1)(n-5)/24$, so $T=B+D/2$. This identity applies even when $B$ is not an integer.

An integer and its square have the same parity. Hence $D$ has the parity of $\sum_v r_v-nm$. Each red edge contributes twice to the sum of red degrees. Since $n$ is odd, the expression has the parity of $m$.

</details>

## C5

For $n=4k+1$ with $k\ge1$, find the two smallest distinct values of $T$. Describe all colorings attaining either value by their red degrees, and construct both kinds for every $k$.

<details>
<summary>Hint</summary>

Arrange the points on a circle. Color edges by the number of steps between their endpoints. Then change the color of a single edge.

</details>

<details>
<summary>Solution</summary>

Here $m=2k$, so C4 gives a nonnegative even $D$. Its first two possible values are 0 and 2. The value 0 requires every red degree to be $2k$. The value 2 requires exactly two degrees to differ from $2k$ by one each, with all others equal to $2k$. These conditions are also sufficient, since they fix the sum of squares.

Arrange the points in circular order. Join each point in red to the nearest $k$ points in each direction, using blue for every remaining edge. The rule is symmetric and gives exactly $2k$ red neighbors per point, hence $D=0$. Recolor one red edge blue. Only its two endpoints lose one red neighbor, giving $D=2$. Thus the two smallest values are $B$ and $B+1$, with $B$ as in C4.

</details>

## C6

For $n=4k+3$ with $k\ge0$, solve the same two-value problem as in C5. Explain why perfect balance fails, and build both extremal colorings without relying on a drawing for a particular size.

<details>
<summary>Hint</summary>

Start with $2k$ red neighbors at every point. Can you give exactly one extra red edge to each point except one? Number the points from 0.

</details>

<details>
<summary>Solution</summary>

Now $m=2k+1$. Perfect balance would make the sum of the red degrees odd, although every edge contributes twice. By C4, $D$ is odd. Its smallest candidates are 1 and 3. Since a square larger than 1 is at least 4, these values occur exactly when one or three points, respectively, have red degrees differing from $m$ by one and all remaining points have red degree $m$.

Place $0,1,\ldots,4k+2$ in order around a circle. As in C5, color edges to the nearest $k$ points on either side red and all other edges blue. For each $i=0,\ldots,2k$, recolor the edge from $i$ to $i+2k+1$ red. These edges were blue because the shorter circular distance is $2k+1>k$. Their first endpoints run from 0 to $2k$ and their second endpoints from $2k+1$ to $4k+1$, so they cover every point once except $4k+2$.

Only that last point remains one below $m$, giving $D=1$. Undoing any one recoloring leaves exactly three points one below $m$, giving $D=3$. The two smallest values are therefore $B+1/2$ and $B+3/2$. For $k=0$ these are 0 and 1, as a single triangle confirms.

</details>
