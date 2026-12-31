# How many meeting points?

[Camp handouts](README.md)

A finite, nonempty family of routes serves a finite set of stops on a line or a ring. Each route consists of one or more consecutive stops, possibly wrapping around the ring. Let $p$ be the largest number of pairwise disjoint routes and $h$ the fewest marked stops needed to meet every route.

## T1

On a line of ten stops numbered from 1 to 10, the routes are $[1,4]$, $[2,5]$, $[4,7]$, $[5,8]$, $[7,9]$ and $[8,10]$, with endpoints included. Find $p$ and $h$. Give two short pieces of evidence that settle both questions at once.

<details>
<summary>Hint</summary>

Can you pick two routes that force you to use different marks? Can two marks serve everyone?

</details>

<details>
<summary>Solution</summary>

The routes $[1,4]$ and $[5,8]$ are disjoint, so $p\ge 2$. Marking stops 4 and 8 meets every route, so $h\le 2$.

For every family, on a line or a ring, $p\le h$. Each of the $p$ disjoint routes needs a mark of its own. Here the bounds give $p=h=2$.

</details>

## T2

For any family on a line, mark the right endpoint of a route that ends earliest. Discard every route hit and repeat. Prove that the procedure gives $p=h$, even when several routes end together.

<details>
<summary>Hint</summary>

Keep the route that supplied each mark. Where can the next surviving route start?

</details>

<details>
<summary>Solution</summary>

Suppose the next mark is $x$. Every remaining route ends at or after $x$, by the choice of the earliest endpoint. Any of these routes starting at or before $x$ contains $x$ and is discarded. Thus all survivors lie strictly to the right of $x$.

The routes that supplied the marks are therefore pairwise disjoint. Each step discards at least one route, so the procedure ends. If it takes $r$ steps, we have both $r$ disjoint routes and $r$ marks meeting every route. Thus $r\le p\le h\le r$, using T1. The argument is independent of the choice between ties.

</details>

## T3

On a ring of seven stops, the routes are exactly the seven neighboring pairs. Find $p$ and $h$. Could a different family on a ring of any size ever satisfy $h\ge p+2$?

<details>
<summary>Hint</summary>

Each stop serves two of the seven pairs. In the general problem, mark one stop before cutting the ring there.

</details>

<details>
<summary>Solution</summary>

Number the stops from 1 to 7 in order. The pairs $\{1,2\}$, $\{3,4\}$ and $\{5,6\}$ are disjoint. Four disjoint pairs would need eight stops, so $p=3$. Three marks can meet at most six pairs. Marking 1, 3, 5 and 7 meets all seven, giving $h=4$.

For an arbitrary family on a ring, mark one stop and discard all routes through it. Cutting the ring at this stop leaves every surviving route consecutive on a line. By T2, the survivors can be met with at most $p$ additional marks, since disjoint survivors were disjoint in the original family. If none survive, no further marks are needed. Hence $h\le p+1$.

</details>

## T4

On a ring of $n$ stops, take all routes consisting of exactly $k$ consecutive stops, where $1\le k<n$. Determine $p$ and $h$ in terms of $n,k$. Exactly when do they differ?

<details>
<summary>Hint</summary>

How many routes can a single mark meet? For a construction, compare the distances between consecutive marks, including the last gap back to the first.

</details>

<details>
<summary>Solution</summary>

Write $n=qk+r$ with $0\le r<k$. A collection of $s$ disjoint routes uses $sk$ stops, so $s\le q$. Taking the first $qk$ stops in successive blocks of $k$ gives $q$ disjoint routes. Hence $p=q$.

There are $n$ routes, one for each starting stop. Each stop lies in exactly $k$ routes, so $hk\ge n$. Number the stops from 1 to $n$ and mark $k,2k,\ldots,qk$. If $r>0$, also mark $n$. Between any two successive marks around the ring there are at most $k-1$ unmarked stops, so every route is hit.

Thus $h=q$ when $r=0$ and $h=q+1$ otherwise. The two numbers differ exactly when $k$ does not divide $n$.

</details>

## T5

For arbitrary routes on a ring, prove that $h=p+1$ exactly when every stop can be avoided by some collection of $p$ pairwise disjoint routes. The collection may depend on the stop.

<details>
<summary>Hint</summary>

Fix one stop. What would T2 let you do if all collections of $p$ disjoint routes used that stop somewhere?

</details>

<details>
<summary>Solution</summary>

Suppose $h=p+1$. If a stop $v$ could not be avoided by $p$ disjoint routes, the routes avoiding $v$ would contain at most $p-1$ pairwise disjoint members. Cutting at $v$ and applying T2 would let us meet those routes with at most $p-1$ marks. This includes the case of no surviving routes. Marking $v$ as well would give $h\le p$, a contradiction.

Conversely, take any set of marks meeting all routes and choose one of its marks $v$. There is at least one mark because the family is nonempty. By hypothesis, $p$ disjoint routes avoid $v$. Each needs a different mark other than $v$. Hence $h\ge p+1$, and T3 gives equality.

</details>

## T6

Fix an integer $m\ge 1$. What is the smallest number of stops on a ring that admits a family with $p=m$ and $h=m+1$? Describe every family attaining these values on a ring of that smallest size.

<details>
<summary>Hint</summary>

Use T5 to rule out a route of one stop. At the smallest possible size, cut at one stop and ask how the disjoint routes avoiding it must cover the other stops.

</details>

<details>
<summary>Solution</summary>

A route consisting of a single stop $v$ is impossible. By T5 we can find $m$ disjoint routes avoiding $v$, and adding the singleton would give $m+1$ disjoint routes. Thus each route uses at least two stops.

Now choose any stop $v$. The $m$ disjoint routes avoiding $v$ need at least $2m$ other stops. This forces at least $2m+1$ stops in total. All neighboring pairs on a ring of $2m+1$ stops attain the required values by T4 with $k=2$.

At this minimum, the $m$ disjoint routes avoiding $v$ must cover all $2m$ remaining stops in pairs. Cutting at $v$ puts them on a line. The first stop must pair with the second, since these are consecutive pairs. Removing them forces the third and fourth together, and so on. In particular, the two stops immediately after $v$ form a route. Varying $v$ forces every neighboring pair to occur.

Conversely, include every neighboring pair and allow any additional routes of at least two stops. Each additional route contains a neighboring pair, so every set of marks meeting the pairs also meets the extra routes. Thus $h=m+1$. We still have $m$ disjoint pairs, and $m+1$ disjoint routes would need at least $2m+2$ stops. Hence $p=m$. This gives the complete classification.

</details>
