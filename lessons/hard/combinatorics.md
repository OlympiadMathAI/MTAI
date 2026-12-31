# Combinatorics

[Hard problems](README.md)

## HC01

An $m\times n$ grid of lamps starts dark, where $m,n\ge2$. A switch toggles the four lamps in one block of two adjacent rows and two adjacent columns. Describe exactly which patterns can be made, and prove that for each possible pattern there is a unique shortest set of switches to press.

<details>
<summary>Hint 1</summary>

Count lit lamps in a row or a column modulo two. What else would we need to know to reconstruct the presses?

</details>

<details>
<summary>Hint 2</summary>

Look at a rectangle of lamps anchored at the upper left. Exactly one switch can change the parity of its lit count when the rectangle ends short of both far edges.

</details>

<details>
<summary>Solution</summary>

Every move changes two lamps in each affected row and column, so every row and every column must end with an even number lit.

Number rows from the top and columns from the left, starting at 1. For $i<m$ and $j<n$, consider the rectangle of the first $i$ rows and first $j$ columns. A switch changes its parity precisely when its block meets this rectangle in one lamp. That happens only for the switch whose upper left lamp is $(i,j)$. Therefore press that switch once if the target rectangle has odd parity and leave it alone otherwise.

This gives the target parity on every such rectangle. Rectangles reaching the bottom or right edge also have the correct parity, since they consist of entire columns or rows. Each lamp is determined by these parities. Add modulo two the counts of the four anchored rectangles ending at $(i,j),(i-1,j),(i,j-1),(i-1,j-1)$, counting an empty rectangle as zero. Only lamp $(i,j)$ survives.

The presses commute, and two identical presses cancel. Every solution has the forced parity for each switch, so our set is uniquely shortest. Its order can vary.

</details>

## HC02

A row contains the numbers 1 through 17 in some order. A move reverses a block of three consecutive entries. Characterize all rows that can be sorted into increasing order. Among sortable rows, find the largest possible minimum number of moves and determine every row attaining it.

<details>
<summary>Hint 1</summary>

What does one reversal do to the middle entry of its block?

</details>

<details>
<summary>Hint 2</summary>

Read the odd positions as one list and the even positions as another. Count pairs in each list that are in the wrong order.

</details>

<details>
<summary>Solution</summary>

A move swaps the two endpoints of the block, leaving the middle fixed. Hence each number keeps its position parity. For sorting to be possible, odd entries must occupy odd positions and even entries must occupy even positions.

On either of the two lists of positions of a fixed parity, every adjacent swap is available, and it leaves the other list alone. In each list count inversions, pairs with the larger entry first. An adjacent swap changes the combined count by exactly one, since the swapped entries keep their order relative to all others.

As long as a list is unsorted it has a decreasing adjacent pair. Swapping such a pair reduces the count by one. Thus the parity condition suffices and the initial inversion count is exactly the shortest sorting length.

There are nine odd and eight even positions. At most $\binom{9}{2}+\binom{8}{2}=64$ pairs contribute. Equality requires both lists to be decreasing. This gives a unique row, formed by interleaving $17,15,\ldots,1$ and $16,14,\ldots,2$ in that order.

</details>

## HC03

In a tournament with $n\ge3$ players, each pair plays once, with one winner. Call a player a messenger if everyone else either lost to that player or lost to someone that player defeated. If nobody won every match, prove that at least three players are messengers. Show that three suffice for every tournament size $n\ge3$ by giving a suitable example.

<details>
<summary>Hint 1</summary>

First find one messenger by looking at the number of wins.

</details>

<details>
<summary>Hint 2</summary>

For a messenger $v$, hold a smaller tournament among the players who defeated $v$. Can a messenger there reach everyone outside the smaller group?

</details>

<details>
<summary>Solution</summary>

In any nonempty tournament a player $v$ with the most wins is a messenger. If $u$ were unreachable in one or two wins, $u$ would have defeated $v$ and every player defeated by $v$, giving $u$ strictly more wins.

Now take any messenger $v$. The group of players who defeated $v$ is nonempty. Pick a messenger $w$ within this group using the preceding argument. This $w$ reaches the whole group, beats $v$ and reaches every player beaten by $v$ through $v$. Thus $w$ is also a messenger in the whole tournament.

Apply this argument again to $w$ to obtain a messenger beating $w$. This third messenger cannot be $v$, since $w$ beat $v$.

For sharpness, arrange three players in a cycle of wins and have all three beat everyone outside the cycle. The remaining results can be arbitrary. Each of the three is a messenger, and no outside player can reach even one of them. Nobody wins every match.

</details>

## HC04

A $4\times n$ board has each cell colored red or blue. No two rows and two columns may have all four corners of the same color. Find the largest possible $n$ and classify the colorings at that size up to rearranging columns.

<details>
<summary>Hint 1</summary>

Within one column mark every pair of rows whose entries match, recording their common color.

</details>

<details>
<summary>Hint 2</summary>

A column split two against two gives the fewest marks. Think about what must happen to all the possible marks in an extremal board.

</details>

<details>
<summary>Solution</summary>

A mark specifies an unordered pair of rows and a color, so there are $2\binom{4}{2}=12$ marks available. Repeating a mark in another column gives a forbidden rectangle.

A column with $k$ red cells uses $\binom{k}{2}+\binom{4-k}{2}$ marks, where a group of fewer than two contributes zero. For $k=0,1,2,3,4$ the counts are $6,3,2,3,6$. Therefore $2n\le12$.

If $n=6$, each column must have exactly two red entries. Their pairs of rows must all be distinct, so all six pairs must occur exactly once. Conversely make one column for each pair of red rows, with the others blue. The blue pairs are the complements of the red pairs, so each also occurs just once. No mark repeats. Thus six is attainable and this is the only coloring up to column order.

</details>

## HC05

There are $n$ red and $n$ blue beads at positions $1,2,\ldots,2n$ on a line. Match red to blue by arcs above the line with no crossings. The cost of matching positions $i,j$ is $|i-j|$. Find the minimum total cost from the color sequence, then determine the sequences that make this minimum as large as possible.

<details>
<summary>Hint 1</summary>

Every unit of cost pays for crossing a gap between neighboring positions. Count the necessary payments at each gap.

</details>

<details>
<summary>Hint 2</summary>

Read from left to right. When you can match the new bead to an earlier unmatched bead of the opposite color, use the most recent one.

</details>

<details>
<summary>Solution</summary>

Let $d_k$ be the number of reds minus the number of blues among the first $k$ positions. Pairs entirely in this prefix consume equal numbers of both colors. At least $|d_k|$ beads must therefore be paired across the gap after $k$. Summing over the gaps gives the lower bound $\sum_{k=1}^{2n-1}|d_k|$.

Scan the beads in order, keeping a list of unmatched positions. If the new bead is opposite in color to the last one on the list, pair them and remove that last position. Otherwise append the new position. All listed beads have the same color at every step, so after $k$ steps exactly $|d_k|$ remain. At the end none remain. The arcs cannot cross, because when an arc closes there is no unmatched position strictly between its endpoints. The listed beads after step $k$ are exactly those eventually paired across gap $k$. This attains the bound.

We have $|d_k|\le\min(k,2n-k)$, using the prefix and the remaining suffix. The sum of these bounds is $n^2$. Taking all reds first and then all blues attains every bound, as does reversing the colors. Equality forces $|d_n|=n$, so these are the only extremal sequences.

</details>

## HC06

A circular track has $p$ signs marked $+1$ and $q$ marked $-1$, where $p>q\ge1$. You choose a starting sign and read one complete clockwise lap, adding signs as you go. Determine how many starting positions make every nonempty running sum strictly positive. Distinct positions count separately even when the signs repeat periodically.

<details>
<summary>Hint 1</summary>

Cut the track just after a lowest point of the running sum. In the resulting list, no prefix has negative sum.

</details>

<details>
<summary>Hint 2</summary>

Put $d=p-q$. For each height from 0 to $d-1$, look for the last time the new list visits that height before the lap ends.

</details>

<details>
<summary>Solution</summary>

First read from any cut and let its running totals be $S_0=0,S_1,\ldots,S_{p+q}=d$, where $d=p-q>0$. Cut again just after a minimum total. Until the old end, new totals are old totals minus the minimum. After crossing the old cut, they have an extra $d$ added. Hence every new total is nonnegative.

Write $T_i$ for these new totals, with $T_0=0$ and $T_{p+q}=d$. Each height $h$ with $0\le h<d$ occurs because the steps have size one. Start just after its last occurrence. All later totals through the end exceed $h$, since returning from below to $d$ would revisit $h$. After wrapping around, the totals relative to our start are $d+T_i-h>0$.

Conversely, if we start after an index $i$ with $0\le i<p+q$, positivity up to the cut requires $T_i<d$, and the path cannot revisit $T_i$ before the end. Thus the good starts are exactly the $d$ positions immediately following those last occurrences.

</details>

## HC07

Every entry of a $5\times16$ array is $+1$ or $-1$. You may negate entire rows or entire columns as often as you wish. What is the largest number of positive entries you can guarantee in the final array, regardless of the original array?

<details>
<summary>Hint 1</summary>

Once the row signs are chosen, optimize each column independently.

</details>

<details>
<summary>Hint 2</summary>

Average over the 32 possible row choices. For sharpness, consider taking one column from each pair of opposite five-entry sign patterns.

</details>

<details>
<summary>Solution</summary>

After the row choices, a column of sum $s$ can contribute $|s|$ to the total sum by choosing its better sign. Over the 32 choices of rows to negate, a fixed column runs through each five-entry sign pattern once. Its absolute sum is 5 in two cases, 3 in ten cases and 1 in twenty cases.

The average optimized total is therefore $16(2\cdot5+10\cdot3+20)/32=30$. Some choice gives at least 30. Since an array with $P$ positive entries has total $2P-80$, at least 55 positive entries are guaranteed.

Take all 16 columns whose top entry is positive, once each. This chooses exactly one representative of each opposite pair. Negating any rows permutes the opposite pairs, so each pair remains represented once. The sum of the absolute column sums is always half the total over all 32 patterns, namely 30. Column choices cannot do better. Row and column negations commute and repeated negations cancel, so no longer strategy improves this. The answer is 55.

</details>

## HC08

An $m\times n$ rectangle of unit cells is to be tiled by straight bars each covering $k$ consecutive cells in one row or one column, where $m,n\ge k\ge2$. Prove that a tiling exists exactly when at least one side is divisible by $k$. If $k$ divides $n$, determine every possible number of vertical bars, taking $m$ as the height.

<details>
<summary>Hint 1</summary>

For necessity assign periodic weights to rows and columns so each bar has total weight zero.

</details>

<details>
<summary>Hint 2</summary>

Use $k-1$ entries equal to 1 followed by $1-k$, repeating. Give a cell the product of its row and column weights. For the second part, count vertical bars beginning in each row from the top.

</details>

<details>
<summary>Solution</summary>

Let the periodic weights be $1,\ldots,1,1-k$ with period $k$. Every $k$ consecutive terms sum to zero. The first $t$ terms sum to the remainder of $t$ on division by $k$. Assign cell $(i,j)$ the product of weights $i$ and $j$. Every bar has weight zero, but the whole rectangle has weight equal to the product of the two side remainders. Thus one side must be divisible by $k$. Bars parallel to that side then give a tiling.

Suppose $k$ divides $n$. In each row the number of cells occupied by vertical bars is a multiple of $k$, since the horizontal bars occupy a multiple of $k$. In the first row these vertical bars all start there. Inductively the vertical bars carried over from the preceding $k-1$ rows form a multiple of $k$, as each earlier group still reaching this row remains intact. So the number starting in each row is a multiple of $k$ as well.

Each column holds at most $\lfloor m/k\rfloor$ vertical bars. Partition the first $k\lfloor m/k\rfloor$ rows into $k\times k$ blocks, filling any chosen blocks vertically and all remaining cells horizontally. This realizes every multiple of $k$ from zero to $n\lfloor m/k\rfloor$, exactly the required set.

</details>

## HC09

A family $\mathcal{F}$ consists of subsets of $\{1,\ldots,n\}$, where $n\ge1$. For any $A,B\in\mathcal{F}$, even if $A=B$, their symmetric difference $A\triangle B$ must lie outside $\mathcal{F}$. Here symmetric difference keeps elements belonging to exactly one set. Find the maximum family size and describe all maximizing families.

<details>
<summary>Hint 1</summary>

Fix $A\in\mathcal{F}$ and pair each subset $X$ with $X\triangle A$. What does equality imply?

</details>

<details>
<summary>Hint 2</summary>

At equality, toggling by a member swaps the two classes of subsets. Show that toggling by a nonmember preserves the classes. Then build any set from singletons.

</details>

<details>
<summary>Solution</summary>

The empty set cannot belong, since its symmetric difference with itself is empty. For a nonempty family fix $A\in\mathcal{F}$. The map $X\mapsto X\triangle A$ is an involution that sends members outside, giving $|\mathcal{F}|\le2^{n-1}$. All sets containing 1 attain the bound.

Suppose equality holds. For every member $B$, toggling by $B$ sends the entire family onto its complement and vice versa. If $C$ is a nonmember, then $B=C\triangle A$ is a member. Toggling by $C$ equals toggling successively by $A$ and $B$, so it preserves both classes.

Let $T$ consist of the elements whose singleton sets belong to $\mathcal{F}$. Starting from the empty set and toggling the singletons of $X$, membership changes precisely when an element of $T$ is used. Thus $X$ belongs exactly when $|X\cap T|$ is odd. In particular $T$ is nonempty. Conversely, for any nonempty $T$ this rule selects exactly half the subsets, by toggling any one element of $T$. The symmetric difference of two selected sets meets $T$ evenly, proving the condition.

</details>

## HC10

A student marks cells on an $m\times n$ board with $m,n\ge3$. Every marked cell must be the only mark in its row or the only mark in its column, or both. Find the largest possible number of marks and describe all extremal boards.

<details>
<summary>Hint 1</summary>

Draw a vertex for each row and each column. Replace every mark by an edge between the corresponding vertices.

</details>

<details>
<summary>Hint 2</summary>

An edge cannot have two endpoints of degree greater than one. What can a connected component look like? Include isolated vertices in the count.

</details>

<details>
<summary>Solution</summary>

Make a vertex for each row and column. Each mark joins its row and column by an edge. If a vertex has at least two neighbors, all its neighbors have degree one by the marking rule. Its entire connected component therefore consists of that center and those neighbors. The other components are isolated vertices or single edges. Each component on $t$ vertices has exactly $t-1$ edges.

There must be at least two components, since a single center cannot reach another vertex of its own type directly, and there are at least three vertices of each type. Thus there are at most $m+n-2$ edges.

With exactly two components, one must have a row as a center with at least two column neighbors. Otherwise each component contains at most one column. Similarly a column must be the center of the other component. Consequently all columns except the central column are joined to the central row, and all rows except the central row are joined to the central column.

Marking precisely that row and column except their intersection realizes $m+n-2$ marks. Each mark is alone in its column or row, so this describes exactly the maximizing boards.

</details>

## HC11

Write down every binary string of length $n\ge1$ exactly once in a line so that consecutive strings differ in exactly one position. Given the two strings prescribed as the first and last, prove a necessary and sufficient condition for such an ordering.

<details>
<summary>Hint 1</summary>

Track the parity of the number of ones. For sufficiency, split the strings into two equal groups using a position where the prescribed strings differ.

</details>

<details>
<summary>Hint 2</summary>

Cross between the groups just once. Choose the two strings at the crossing to agree in every other position and give each smaller ordering endpoints of opposite parity.

</details>

<details>
<summary>Solution</summary>

Adjacent strings have opposite parity of the number of ones. There are $2^n$ strings, so the first and last must have opposite parity.

Induct on $n$ to prove sufficiency. For $n=1$ the two different bits give the desired order. For $n>1$, move a coordinate where the endpoints differ to the front. Write the endpoints as $au$ and $bv$ with $a\ne b$. The tails $u,v$ have the same parity because the full strings have opposite parity.

Choose a tail $w$ of parity opposite to $u$, for example by flipping one bit of $u$. By induction, order every tail once from $u$ to $w$, and independently every tail once from $w$ to $v$. Prefix the first list with $a$ and the second with $b$. At their join $aw,bw$ differ only in the first coordinate. The two lists are disjoint and exhaustive and have the prescribed endpoints. Restore the original coordinate order.

</details>

## HC12

A circular belt carries a binary word. Reading $n$ consecutive bits clockwise from any position gives a window, wrapping around as needed. For every $n\ge3$, find the shortest belt on which every nonconstant binary word of length $n$ occurs as a window. Prove existence at that length.

<details>
<summary>Hint 1</summary>

Regard each required window as a directed step from its first $n-1$ bits to its last $n-1$ bits.

</details>

<details>
<summary>Hint 2</summary>

Deleting the two constant windows removes loops. Can you still reach the all-zero vertex by appending zeros? Join closed trails at shared vertices.

</details>

<details>
<summary>Solution</summary>

There are $2^n-2$ required windows and each position gives just one, so the belt needs at least that length.

Take all strings of length $n-1$ as vertices. For each required window draw an arrow from its prefix of length $n-1$ to its suffix of that length. Before removing the two constant windows, every vertex has two incoming and two outgoing arrows. Removing those two loops keeps the counts equal. From any vertex we can append zeros until first reaching the all-zero vertex. None of those steps uses a removed loop. Thus the graph is connected when directions are ignored.

Start at any vertex and follow unused arrows until stuck. Equal incoming and outgoing counts force the end to be the start, since at any other endpoint one more arrow has been used entering than leaving. Remove that closed trail. The remaining counts still balance. If any arrows remain, connectivity gives a vertex of our trail incident with a remaining arrow, hence with an outgoing one. Build a closed trail from it and splice it into the first. Repetition exhausts all arrows.

Write down cyclically the final bit of each arrow's window on this tour. Each step shifts in that bit, so the preceding $n-1$ recorded bits give the starting vertex of the arrow. Hence its full window appears, and the lower bound is achieved.

</details>

## HC13

The same $kr$ students are grouped twice, once in the morning and once in the afternoon, into $r$ groups of $k$ students. The groupings may be entirely different. Show that it is possible to assign each student one of $k$ roles so that every group in both sessions contains each role exactly once. Assume $k,r$ are positive integers.

<details>
<summary>Hint 1</summary>

Make a vertex for each group and let each student join two vertices by an edge. Allow parallel edges.

</details>

<details>
<summary>Hint 2</summary>

Choose a largest set of edges with no common endpoint. From an uncovered morning group, follow alternately unchosen and chosen edges. Compare the numbers of reachable morning and afternoon groups.

</details>

<details>
<summary>Solution</summary>

Draw morning groups on the left and afternoon groups on the right. A student gives one edge between their two groups. Each vertex has degree $k$, counting parallel edges.

Take a largest matching, a set of edges with no repeated endpoint. If a left vertex $u$ is uncovered, direct each unchosen edge from left to right and each chosen edge from right to left. An uncovered right vertex reachable from $u$ would give a simple directed path between uncovered endpoints. Exchanging chosen and unchosen edges on it increases the matching by one, impossible.

Let $L,R$ be the reachable left and right sets, including $u$ in $L$. Every vertex of $R$ is matched to one in $L$, and every vertex of $L$ except $u$ was reached by its matched edge. Thus $|L|=|R|+1$. All neighbors of $L$ lie in $R$, by the directions of unchosen edges and the preceding observation for chosen edges. This forces $k|L|\le k|R|$, a contradiction.

So the matching covers every left vertex, and hence every right vertex. Give its students one role and remove their edges. Each degree falls by one. Repeat until all roles have been assigned.

</details>

## HC14

A street has spaces numbered 1 through $n$. Each of $m$ labeled cars, where $1\le m\le n$, chooses a preferred space. The cars arrive in label order. Each takes the first vacant space at or after its preference, failing if none exists. Count the preference lists for which every car parks. Prove also that success is independent of the arrival order.

<details>
<summary>Hint 1</summary>

For the count, add one space and bend the street into a circle. Let cars continue around the circle when necessary.

</details>

<details>
<summary>Hint 2</summary>

Count circular preference lists together with a marked empty space. For independence of order, compare two successive arrivals whose first choices among the vacant spaces coincide.

</details>

<details>
<summary>Solution</summary>

Use $n+1$ circular spaces and allow every car to prefer any of them. All cars park. Among the $(n+1)^m$ lists, each leaves $n+1-m$ empty spaces. For any two spaces $u,v$, rotating $u$ to $v$ gives a bijection from lists leaving $u$ empty to lists leaving $v$ empty. Thus exactly $(n+1-m)(n+1)^{m-1}$ lists leave space $n+1$ empty.

If this space ends empty it was always empty. No car preferred it or even reached it while searching. Cutting there gives precisely a successful linear list. Conversely every successful linear list avoids the extra space on the circle. This proves the count for the specified arrival order.

Now interchange two consecutive arrivals on the circle. If their first available spaces before either parks are different, both take those spaces in either order. If they coincide, the pair takes that space and the next vacant space clockwise, in either order. There are enough vacancies for both. Later cars see the same vacant set. Any permutation of arrivals is obtained by adjacent interchanges, so the final empty set is independent of order. In particular the extra space stays empty for exactly the same lists.

</details>

## HC15

A finite connected network of vertices and undirected edges has one designated sink and at least one other vertex. There are no loops or parallel edges. Place finitely many chips at the other vertices. A vertex other than the sink may fire when it has at least as many chips as neighbors, sending one to each neighbor. The sink absorbs every chip it receives. Prove that every legal sequence continued whenever possible terminates and that the number of firings at each vertex is independent of the choices.

<details>
<summary>Hint 1</summary>

If a vertex fired infinitely often, what would happen to each of its neighbors?

</details>

<details>
<summary>Hint 2</summary>

Fix one completed sequence as a reference. Look for the first firing in another sequence that would take some vertex beyond its reference count.

</details>

<details>
<summary>Solution</summary>

If infinitely many moves were possible, some vertex would fire infinitely often. Each nonsink neighbor would receive infinitely many chips and would therefore have to fire infinitely often, since the total available chips are bounded. Following a path to the sink forces infinitely many chips into the sink, impossible. Hence all sequences continued until no move remains are finite.

Fix one such sequence and write $f(v)$ for its firing counts, using $f=0$ at the sink. Suppose a second sequence is about to exceed a reference count for the first time, at $v$. So far $v$ has fired exactly $f(v)$ times, and each neighbor $w$ at most $f(w)$ times. The vertex $v$ has therefore sent exactly as many chips as in the completed reference sequence and received at most as many. Its current count cannot exceed its final reference count, which is less than its degree. This firing is illegal.

Thus the second sequence never exceeds any reference count. If both are completed, exchange their roles to obtain equality at every vertex.

</details>

## HC16

A finite tree has a collection of nonempty connected sets of vertices. Prove that the fewest vertices needed to meet every set equals the largest number of pairwise disjoint sets in the collection.

<details>
<summary>Hint 1</summary>

Choose a root for the tree. Every connected set has a unique vertex nearest to the root.

</details>

<details>
<summary>Hint 2</summary>

Pick the set whose nearest vertex is deepest. Prove that every other set meeting this set contains that particular vertex.

</details>

<details>
<summary>Solution</summary>

Every set meeting all members of a disjoint subcollection must contain at least one distinct vertex for each. This gives one inequality.

Root the tree. A connected set contains the unique path between any two of its vertices. It has a unique shallowest vertex, since the path between two equally shallow candidates would pass through a shallower vertex. This vertex lies on the root path to every point of the set, by the same path argument.

Choose a remaining set $S$ whose shallowest vertex $v$ is as deep as possible. If another remaining set $T$ contains a point $x$ of $S$, the shallowest vertices of both sets lie on the path from the root to $x$. By our choice, the shallowest vertex of $T$ is at or above $v$. The path in $T$ down to $x$ therefore contains $v$.

Record $S$ and select $v$, then discard every set containing $v$. All sets left are disjoint from $S$. Continue until the collection is empty. The recorded sets are pairwise disjoint and the selected vertices meet all sets, with exactly as many selected vertices as recorded sets. This realizes equality.

</details>

## HC17

A family of subsets of an $n$-element set, with $n\ge2$, has the following property. Any two members, possibly equal, have a common element and also omit a common element. Find the maximum possible size of the family.

<details>
<summary>Hint 1</summary>

Enlarge the family in two different ways, first by adding all supersets of its members, then separately by adding all subsets.

</details>

<details>
<summary>Hint 2</summary>

For a family closed upwards and one closed downwards, prove by induction that the fraction of subsets lying in both is at most the product of their separate fractions. Split according to the last element.

</details>

<details>
<summary>Solution</summary>

Let $U,D$ be families closed upwards and downwards respectively. We first show that the fraction of subsets in both families is at most the product of their separate fractions. It is immediate on a ground set of size zero. For larger sets split by absence or presence of the last element. Let $u_0,u_1$ be the fractions belonging to $U$ in these halves and $d_0,d_1$ the corresponding fractions for $D$. After deleting the last element, each half still has the appropriate closure property.

By induction the fraction in both is at most $(u_0d_0+u_1d_1)/2$. Since $u_0\le u_1$ and $d_0\ge d_1$, we have $(u_1-u_0)(d_0-d_1)\ge0$. Expanding gives the bound $(u_0+u_1)(d_0+d_1)/4$, the desired product.

Now take $U$ to be all supersets of original members and $D$ all subsets of original members. Two sets in $U$ always intersect, and two sets in $D$ always omit a common element. Neither family contains a complementary pair, so each occupies at most half of all subsets. The original family lies in both, giving at most $2^{n-2}$ members. All sets containing a fixed element and omitting a different fixed element attain the bound.

</details>

## HC18

Fix $n\ge2$. Among all choices of $2n+1$ points on a circle with no two diametrically opposite, find the greatest number of triangles formed by these points that contain the center. Describe exactly when equality holds in terms of the points in each open semicircle starting at a chosen point.

<details>
<summary>Hint 1</summary>

Count the triangles missing the center. Look at the three clockwise gaps around such a triangle.

</details>

<details>
<summary>Hint 2</summary>

For each point $P$ count the other points reached in strictly less than a clockwise half-turn. Find both the sum of these counts and the number of missed triangles in terms of them.

</details>

<details>
<summary>Solution</summary>

A triangle misses the center exactly when its three vertices fit inside an open semicircle. Indeed, for a triangle missing the center, take its closest point $Q$ to the center $O$. Every vertex lies on the far side of, or on, the perpendicular to $OQ$ through $Q$. Otherwise moving a little from $Q$ toward that vertex would decrease the distance to $O$. Thus all vertices lie strictly on one side of the parallel diameter. The converse follows from convexity. The center cannot be on a side because no two points are opposite.

Such a triangle has a unique clockwise gap greater than a half-turn. Starting just after that gap at a vertex $P$, the other two vertices lie in the next open semicircle. If $d_P$ counts all available points in that semicircle, exactly $\sum_P\binom{d_P}{2}$ triangles miss the center.

Each pair contributes once to $\sum_P d_P$, giving $\binom{2n+1}{2}=n(2n+1)$. Expanding $\sum_P(d_P-n)^2\ge0$ shows that the number missed is at least $(2n+1)\binom{n}{2}$, with equality exactly when every $d_P=n$. A regular polygon attains this. Subtracting from $\binom{2n+1}{3}$ gives the maximum $(2n+1)n(n+1)/6$.

</details>

## HC19

The vertices of a tree are labeled $1,\ldots,n$, with $n\ge3$. Vertex $i$ has $a_i$ available colors, where every $a_i$ is a positive integer. At each vertex color all incident edge ends except one, using its own palette with repetition allowed. The uncolored end at each vertex is prescribed to be the one leading to its smallest-labeled neighbor. Count all such decorated labeled trees, allowing the tree itself to vary.

<details>
<summary>Hint 1</summary>

For a fixed tree the number of choices is a product in which the exponent at vertex $i$ is its degree minus one.

</details>

<details>
<summary>Hint 2</summary>

Repeatedly erase the smallest-labeled leaf and record its neighbor. Describe how to recover the smallest leaf from the still unread part of the resulting word.

</details>

<details>
<summary>Solution</summary>

Delete the smallest leaf and record its neighbor until two vertices remain. A tree with at least two vertices has a leaf, for example either endpoint of a longest simple path. The resulting word has $n-2$ entries. A vertex of degree $d$ is recorded $d-1$ times, once for each edge it loses before becoming a leaf or surviving in the final pair.

To decode any such word, start with all labels available. At each step take the smallest available label absent from the remaining word, join it to the first letter, then remove that label and erase that letter. There are two more available labels than remaining letters, so the choice is possible. The first letter is always still available. Finally join the two remaining labels. This gives a tree, as reversing the construction adds a leaf at each step.

In the tree on the currently available labels, a label has degree one plus its number of occurrences in the remaining word, by construction. Thus the decoder chooses precisely the smallest leaf at each step. The same degree rule for the deletion process shows the two operations are inverse.

A fixed tree allows $\prod_i a_i^{d_i-1}$ decorations, where $d_i$ is the degree of $i$. This is exactly the number of ways to color each letter of its word from that letter's palette. At each position there are $a_1+\cdots+a_n$ letter-color choices. Hence the answer is $(a_1+\cdots+a_n)^{n-2}$.

</details>

## HC20

The edges of a complete graph on $n\ge3$ vertices are colored so that no triangle uses three distinct colors. Determine the maximum possible number of colors. Show moreover that at this maximum one can split the vertices into two nonempty groups with all edges between the groups the same color.

<details>
<summary>Hint 1</summary>

Choose one representative edge of each color. What would a shortest cycle whose edges all had distinct colors imply in the original complete graph?

</details>

<details>
<summary>Hint 2</summary>

At equality the representatives form a tree. For each edge outside the tree, locate its color on the tree path between its endpoints. After deleting a leaf of the tree, consider a split of the remaining graph. How many colors can appear inside the two groups?

</details>

<details>
<summary>Solution</summary>

There is no cycle with all its colors distinct. Otherwise take a shortest such cycle. It has length at least four. Any chord divides it into two shorter cycles. The chord color agrees with at most one of the two disjoint sets of path colors, so one shorter cycle still has distinct colors, a contradiction.

Consequently one representative per color forms a forest, allowing at most $n-1$ colors. This bound is attained by numbering vertices and coloring each edge by its smaller endpoint. In every triangle the smallest vertex gives two edges the same color.

At equality the representatives form a tree $T$. The color of any edge $xy$ must occur on the tree path from $x$ to $y$, or that path and the edge give a forbidden cycle. In particular, removing a leaf $v$ of $T$ leaves a complete graph using exactly $n-2$ colors, since all edges among remaining vertices use colors of the smaller tree.

Prove the split by induction, starting with two vertices. Split the graph without $v$ into groups $A,B$ with crossing color $c$. Let $u$ be the tree neighbor of $v$, in $A$ after naming the groups, and let $d$ be the new color of $vu$. For every $x\in B$, the triangle $vux$ forces $vx$ to have color $c$ or $d$.

If all edges from $v$ to $B$ have color $c$, add $v$ to $A$. Otherwise choose $x\in B$ with $vx$ colored $d$. Triangles through $vx$ then force all edges from $v$ to $A$ to have color $c$ or $d$ as well.

Neither $A$ nor $B$ uses color $d$ internally. Neither can use $c$ internally either, since the two groups use at most $|A|-1$ and $|B|-1$ internal colors and must supply $n-2$ colors in total together with $c$. Within either group all edges to $v$ must have the same color. Otherwise a triangle with $v$ would use three colors. Both groups contain a vertex joined to $v$ by color $d$, so every edge at $v$ has color $d$. Splitting off $v$ works.

</details>

## HC21

A transmitter uses binary words of length 15. An adversary may change at most one bit in a transmitted word, and the receiver must always determine the original word uniquely. Find the largest possible number of allowed words and give a decoding rule attaining it.

<details>
<summary>Hint 1</summary>

Around each allowed word count the possible received words. For equality, the decoder needs 16 distinct signals, one for each error location and one for no error.

</details>

<details>
<summary>Hint 2</summary>

Label the 15 coordinates by all nonzero four-bit vectors. Add the labels of the positions containing ones, using coordinatewise addition modulo two.

</details>

<details>
<summary>Solution</summary>

Each word has 16 possible received words, itself and its 15 single-bit changes. The sets of possibilities must be disjoint. Hence at most $2^{15}/16=2048$ words can be used.

Label the coordinates by the 15 distinct nonzero four-bit vectors. For a word define its check vector as the coordinatewise sum modulo two of the labels at positions containing ones. Allow exactly those words with check vector zero.

Flipping any bit changes the check vector by the label of that position, since addition and subtraction coincide modulo two. Thus the receiver does nothing for check vector zero, and for a nonzero vector flips the unique position carrying that label. This corrects any permitted error.

To count the allowed words, first assign arbitrary bits to the 11 positions whose labels have more than one 1. Their sum is a four-bit vector. Each of the remaining four labels changes just one coordinate of the sum, so there is exactly one way to set these remaining bits to bring the sum to zero. This yields $2^{11}=2048$ words.

</details>

## HC22

Initially some cells of an $m\times n$ rectangular grid are inked. You may ink a new cell whenever at least two side-neighbors are already inked. Ink is permanent. Determine the fewest initially inked cells that allow the entire grid to be filled, for all $m,n\ge1$.

<details>
<summary>Hint 1</summary>

Measure the perimeter of the union of the inked cells, including every edge exposed to the outside or to an uninked cell.

</details>

<details>
<summary>Hint 2</summary>

Begin with a diagonal in a square. To extend a full rectangle by two columns, try placing one new starting cell in the farther column.

</details>

<details>
<summary>Solution</summary>

An initial set of $k$ cells has perimeter at most $4k$. Inking a cell with $r$ inked side-neighbors changes the perimeter by $4-2r\le0$, since $r$ old boundary edges disappear and $4-r$ new ones appear. The final perimeter is $2(m+n)$, giving $k\ge\lceil(m+n)/2\rceil$.

Suppose $m\le n$, interchanging dimensions if necessary. Ink the main diagonal of the leftmost $m\times m$ square. Fill in order of increasing distance $|i-j|$ from the diagonal. Every off-diagonal square cell has two neighbors one step closer, so this fills the square.

For every subsequent pair of columns put one initial mark at the top of the second column of the pair. Once the rectangle to the left is full, the top cell of the first column has two inked neighbors. Fill that column downward using the full left neighbor and the cell above. Fill the second column downward in the same way. If one last column remains, start it with a mark at the top and fill down.

All marks can be placed at the outset. Their number is $m+\lceil(n-m)/2\rceil=\lceil(m+n)/2\rceil$. The construction also works for a single row.

</details>

## HC23

A subset of players in a tournament is called ordered if they can be listed so that everyone in the list defeated all later players. Each pair plays exactly once with no draws. Find the smallest tournament size that always guarantees an ordered subset of four players.

<details>
<summary>Hint 1</summary>

For an upper bound, split everyone else into those who beat one chosen player and those who lost to that player.

</details>

<details>
<summary>Hint 2</summary>

For seven players numbered modulo 7, try making player $i$ beat $i+1,i+2,i+4$. Inspect the three players defeated by each player.

</details>

<details>
<summary>Solution</summary>

Among four players some player defeated at least two, since six wins are distributed among four players. Together with two of the players they defeated, ordered by their mutual match, this gives an ordered triple.

Among eight players choose any one. At least four of the other seven either all beat that player or all lost to that player. Choose an ordered triple among those four and append or prepend the chosen player as appropriate. Thus eight suffice.

For seven players, use labels modulo 7 and let $i$ beat $i+1,i+2,i+4$. The differences $1,2,4$ and their negatives $6,5,3$ partition the nonzero residues, so every result is specified exactly once. The three players beaten by 0 form the cycle $1\to2\to4\to1$. Translating labels gives the same property at every player. In an ordered four the first player would have to beat an ordered triple, impossible. Thus the threshold is eight.

</details>

## HC24

A family of subsets of a 12-element set contains no three distinct members $A,B,C$ with $A\subsetneq B\subsetneq C$. Find its maximum size. Determine all families attaining that size.

<details>
<summary>Hint 1</summary>

Take a random ordering of the 12 elements and inspect all its initial segments, including the empty set.

</details>

<details>
<summary>Hint 2</summary>

At equality every ordering must meet the family twice. Compare two orderings differing by a swap of the elements in positions 5 and 6.

</details>

<details>
<summary>Solution</summary>

For a fixed $k$-set, exactly $k!(12-k)!$ of the $12!$ orderings begin with its elements in some order. Thus it appears as an initial segment in a fraction $1/\binom{12}{k}$ of the orderings. Every ordering contains at most two family members among its initial segments, so the sum of these fractions over the family is at most 2.

The largest binomial coefficient is $\binom{12}{6}=924$. The next largest is $\binom{12}{5}=\binom{12}{7}=792$, as follows by comparing successive coefficients. If $s$ is the family size and $b$ the number of six-element members, then $b/924+(s-b)/792\le2$. Using $b\le924$ gives $s\le1716$. All six-element sets together with all five-element sets, or all seven-element sets, attain this.

Equality requires all six-element sets, no sizes besides 5, 6 and 7, and exactly two members in each ordering. Swap positions 5 and 6 in any ordering. Only the five-element initial segment changes, so the two five-element sets have the same membership status. Any two five-element sets differing in one element arise this way. Any five-element set can be changed into any other by replacing one element at a time, so either all or none belong. The size then forces exactly one of the two displayed families.

</details>

## HC25

Let $r\ge3$ and $k\ge1$. A bouquet consists of $r$ distinct sets for which all pairwise intersections are exactly the same set, possibly empty. Prove that every finite family of more than $k!(r-1)^k$ distinct sets of size $k$ contains a bouquet. Construct a family of $(r-1)^k$ sets of size $k$ containing none.

<details>
<summary>Hint 1</summary>

A bouquet can arise immediately from disjoint sets. If that fails, take a maximal disjoint subfamily and examine its union.

</details>

<details>
<summary>Hint 2</summary>

Many sets must contain a single common element. Delete it and try induction. For the construction, take one element from each of several groups.

</details>

<details>
<summary>Solution</summary>

For $k=1$, at least $r$ distinct singletons give a bouquet. Suppose the result holds for $k-1$. Take a disjoint subfamily to which no further member can be added. If it has at least $r$ members, we are done. Otherwise its union $U$ has size at most $k(r-1)$.

Every family member meets $U$, by maximality. Thus some element of $U$ belongs to more than $k!(r-1)^k/(k(r-1))=(k-1)!(r-1)^{k-1}$ members. Keep just those members and remove that element from each. Distinctness is preserved, so induction gives a bouquet. Restoring the common element adds it to every pairwise intersection and preserves equality of those intersections.

For the construction, take $k$ disjoint groups each of size $r-1$, and use every set picking one element of each group. There are $(r-1)^k$ sets. In any proposed bouquet, two of its $r$ sets must choose the same element from the first group. That element is in the common intersection, so all $r$ sets choose it. This argument works separately in every group, forcing all the sets to coincide, which is forbidden.

</details>

## HC26

Suppose $n\ge2k$ and $k\ge1$. A family of $k$-element subsets of an $n$-element set has every two members intersecting. Find the maximum size. For $n=2k$, also determine exactly how many maximizing families there are on a fixed labeled set.

<details>
<summary>Hint 1</summary>

Arrange the labels around a circle and ask how many of the family's sets can be consecutive arcs of length $k$.

</details>

<details>
<summary>Hint 2</summary>

If an arc starting at 0 belongs, all other selected starts must be among $1,\ldots,k-1$ and $1-k,\ldots,-1$. Pair starts differing by $k$, then average over all arrangements.

</details>

<details>
<summary>Solution</summary>

In a fixed circular arrangement, suppose some member is an arc. Number its positions $0,\ldots,k-1$ in order. Any other selected arc intersects it, so its start must lie among the positions $1-k,\ldots,k-1$, taken modulo $n$. For each $i$ from 1 to $k-1$, the arcs starting at $i$ and $i-k$ are disjoint because their combined length is $2k\le n$. At most one from each pair is selected. Thus at most $k$ members are arcs, a bound also true if there are none.

Use all $n!$ arrangements of labels on numbered circular positions. At each fixed start, each $k$-subset occurs equally often, since there are $k!(n-k)!$ ways to fill the positions for that choice. If the family has $f$ members, the average number of selected arcs per arrangement is $nf/\binom{n}{k}$. This is at most $k$, so $f\le\binom{n-1}{k-1}$. Taking all sets containing a fixed label achieves the bound.

When $n=2k$ the only disjoint partner of a $k$-set is its complement. A maximum family must choose exactly one set from each complementary pair, and these choices are independent. Hence there are $2^{\binom{2k}{k}/2}$ maximizing families.

</details>

## HC27

For $m\ge2$, three paths start at $(0,0),(0,1),(0,2)$ and end respectively at $(2m,m),(2m,m+1),(2m,m+2)$. Each step is $(1,0)$ or $(1,1)$. Find a closed formula for the number of triples of paths in which no two paths have a common vertex.

<details>
<summary>Hint 1</summary>

Temporarily allow any assignment of the three endpoints. Give each assignment a sign according to the parity of its permutation.

</details>

<details>
<summary>Hint 2</summary>

If two paths meet, switch their remaining tails after the first meeting. Make the choice of meeting deterministic so the operation reverses itself.

</details>

<details>
<summary>Solution</summary>

Number both the starts and ends by $0,1,2$ from bottom to top. A path from start $i$ to end $j$ makes $m+j-i$ upward steps in $2m$ steps, giving $\binom{2m}{m+j-i}$ possibilities.

Allow each assignment of the ends with sign $+1$ for an even number of inversions and $-1$ for an odd number. For any triple with a meeting, find the smallest horizontal coordinate of a meeting, breaking ties by the lexicographically first pair of starting indices. Exchange the tails of those two paths there. This leaves every prefix through that column unchanged and is its own inverse. The two ends are swapped, reversing the sign. Indeed a swap is an odd number of adjacent swaps, each changing inversion parity.

All intersecting triples cancel. Disjoint paths cannot change vertical order, since their height difference changes by at most one at a step. Thus every surviving triple has the prescribed assignment and positive sign.

Write $A=\binom{2m}{m}$, $B=\binom{2m}{m+1}$ and $C=\binom{2m}{m+2}$. By binomial symmetry the counts for a single path are $A,B,C$ according to whether its indices differ by 0, 1 or 2. The identity assignment contributes $A^3$, the two three-cycles contribute $2B^2C$, and the three transpositions subtract $2AB^2+AC^2$. This gives the closed formula $(A-C)(A^2+AC-2B^2)$.

</details>

## HC28

Choose $2^k$ distinct binary strings of length $n$, where $0\le k\le n$. Find the largest possible number of unordered pairs that differ in exactly one coordinate. Prove that equality determines the entire family up to permuting coordinates and interchanging zero and one in individual coordinates.

<details>
<summary>Hint 1</summary>

Prove a bound for an arbitrary number $s$ of strings first. Split on a coordinate that takes both values. How many pairs can cross the split?

</details>

<details>
<summary>Hint 2</summary>

Aim for $s\log_2(s)/2$. If the smaller part has fraction $t$ of all strings, use $(4t(1-t))^t(1-t)^{1-2t}\le1$. Determine when equality holds.

</details>

<details>
<summary>Solution</summary>

For every nonempty family of $s$ strings, we prove by induction on $s$ that there are at most $s\log_2(s)/2$ such pairs. Equality will require a family obtained by fixing some coordinates and allowing all combinations of the others. This holds at $s=1$.

For $s>1$, split on a varying coordinate, obtaining parts of sizes $a\le b$, both positive, with $a+b=s$. Each string of the smaller part has at most one partner across the split. By induction the number of pairs is at most $(a\log_2 a+b\log_2 b)/2+a$.

Put $t=a/s$. This upper bound is at most $s\log_2(s)/2$ precisely when $t\log_2 t+(1-t)\log_2(1-t)+2t\le0$. Exponentiating with base two gives $(4t(1-t))^t(1-t)^{1-2t}\le1$. Both factors are at most one, since $4t(1-t)=1-(1-2t)^2\le1$ and $0<t\le1/2$. Equality requires $t=1/2$.

Thus equality needs equally large parts, both extremal, and every possible pair across the split. Deleting the split coordinate must give identical families on both sides. By induction this common family has some coordinates fixed and all combinations of the others. Restoring the split coordinate simply adds one more free coordinate.

For $s=2^k$, fixing $n-k$ coordinates leaves exactly $k$ free ones. Each string then has $k$ partners, and counting each pair twice gives the sharp maximum $k2^k/2$.

</details>

## HC29

Let $p$ be prime and put $N=p^2+p+1$. An $N\times N$ array contains zeros and ones. No rectangle formed by two distinct rows and two distinct columns has four ones at its corners. Find the maximum number of ones. In every maximizing array, how many columns contain a one in both of two specified distinct rows?

<details>
<summary>Hint 1</summary>

Count pairs of columns containing ones in the same row. To build an extremal array, try points and lines in a grid with arithmetic modulo $p$.

</details>

<details>
<summary>Hint 2</summary>

Begin with $p^2$ points and the lines $y=ax+b$ and $x=b$. Add one point for each possible direction, then an extra line containing all the added points.

</details>

<details>
<summary>Solution</summary>

Let $r_i$ be the row sums and $s$ their total. Each unordered pair of columns occurs in at most one row with ones in both. Hence $\sum_i r_i(r_i-1)\le N(N-1)$. Expanding $\sum_i(r_i-s/N)^2\ge0$ gives $\sum_i r_i^2\ge s^2/N$. Therefore $(s/N)(s/N-1)\le N-1=p(p+1)$, implying $s\le N(p+1)$.

At equality every row sum is $p+1$ and each column pair occurs exactly once. Transposing gives the same result for each row pair, so the answer to the second question is one.

For existence, take the $p^2$ ordinary points $(x,y)$ with coordinates modulo $p$. Use all $p^2$ lines $y=ax+b$ and the $p$ vertical lines $x=b$. To each of the $p$ slopes and the vertical direction assign its own new point. Put that point on every line of its direction. Finally add one line consisting of all $p+1$ new points.

Two ordinary points determine exactly one line. For different first coordinates the slope is uniquely determined because a nonzero residue modulo the prime $p$ has a multiplicative inverse. Equal first coordinates give a vertical line. An ordinary point and a new point specify the unique line in that direction through the ordinary point. Two new points share only the added line.

There are $N$ points and $N$ lines, each line with $p+1$ points. Use lines as rows and points as columns, putting a one for membership. Uniqueness of a line through two points rules out a forbidden rectangle. The total is $N(p+1)$.

</details>

## HC30

A school has $n\ge2$ students. In each round two disjoint nonempty groups are chosen, possibly leaving some students out. The round carries a positive real weight. Each pair of students on opposite sides in that round receives that weight as a contribution to its total. Every unordered pair must end with total exactly 1. What is the smallest number of rounds possible?

<details>
<summary>Hint 1</summary>

Assign real numbers to the students. Sum the products of the two numbers in each pair, multiplied by that pair's final total. Regroup the sum by rounds.

</details>

<details>
<summary>Hint 2</summary>

Try making the sum of all assigned numbers zero and also making the sum on one chosen side of each round zero. How many homogeneous linear equations have you imposed?

</details>

<details>
<summary>Solution</summary>

Use $n-1$ rounds with weight one. In round $i$, put student $i$ on one side and all students numbered above $i$ on the other. A pair contributes exactly once, in the round indexed by its smaller member.

Suppose there are $r<n-1$ rounds, with sides $A_j,B_j$ and weights $w_j$. Choose real numbers $x_1,\ldots,x_n$, not all zero, subject to $\sum_i x_i=0$ and $\sum_{i\in A_j}x_i=0$ for all $j$. This is possible because the $r+1<n$ homogeneous equations have fewer rows than unknowns. Row reduction leaves at least one free variable, which can be set to 1.

Since every pair has total 1, regrouping its weighted contributions yields $\sum_{i<k} x_i x_k=\sum_{j=1}^r w_j(\sum_{i\in A_j}x_i)(\sum_{k\in B_j}x_k)=0$.

On the other hand, squaring $\sum_i x_i=0$ gives $2\sum_{i<k} x_i x_k=-\sum_i x_i^2<0$. This contradiction proves the lower bound. In fact the lower bound never needed positivity of the weights.

</details>

## HC31

There are $n\ge3$ players. Each pair is to play once, with no draw. Given nonnegative integers $s_1\le\cdots\le s_n$, prove that the players can finish with these win counts and with a directed path of wins from every player to every other player if and only if $\sum_{i=1}^n s_i=\binom{n}{2}$ and $\sum_{i=1}^k s_i>\binom{k}{2}$ for every $1\le k<n$. A path of wins means each player on the path defeated the next.

<details>
<summary>Hint 1</summary>

Every nonempty proper group needs a win over someone outside it. For sufficiency, first minimize the discrepancy from the target scores over all possible results.

</details>

<details>
<summary>Hint 2</summary>

Reversing all matches along a directed path transfers one win from the start to the end. If no suitable path exists, study all players reachable from someone with too many wins.

</details>

<details>
<summary>Solution</summary>

The total equals the number of matches. Each nonempty proper group of $k$ players has $\binom{k}{2}$ internal wins, plus at least one external win if all players are mutually reachable. Applying this to the $k$ lowest scores gives necessity.

Conversely the strict inequality holds for the target sum of any $k$ players with $1\le k<n$, since their targets sum to at least the sum of the $k$ smallest. Assign target $s_i$ to player $i$. Among the finitely many tournaments choose one minimizing $\sum_i |d_i-s_i|$, where $d_i$ is the actual win count.

If the counts differ, some player $u$ has excess wins because the totals agree. Let $R$ be everyone reachable from $u$, including $u$. If any player in $R$ has a deficit, reverse the wins along a shortest directed path from $u$ to that player. The path repeats no vertex. Each interior score is unchanged, while the two endpoint discrepancies both fall by one, contradicting minimality.

Thus every player in $R$ has at least the target and $u$ has strictly more. There must be a deficit outside, so $R$ is proper. No win goes from $R$ to its complement by reachability. Consequently the actual score sum in $R$ is exactly $\binom{|R|}{2}$, yet this is less than its target sum. This contradiction proves that every target is met.

Finally the reachable set from any player must now be the whole tournament. If proper, it would again have no win to the outside and violate the strict inequality. This proves sufficiency.

</details>

## HC32

A finite group of at least three people has a symmetric friendship relation, with no one their own friend. Every two distinct people have exactly one common friend, whether or not they are friends themselves. Classify all possible friendship networks. You may use elementary real linear algebra.

<details>
<summary>Hint 1</summary>

Show first that two nonfriends have equally many friends. For each friend of one, consider the unique common friend that person has with the other.

</details>

<details>
<summary>Hint 2</summary>

If no one knows everyone, try to prove all degrees equal some $d$. For the adjacency matrix $A$, examine $A^2$ on vectors whose entries sum to zero. What does the zero diagonal of $A$ imply about its eigenvalues?

</details>

<details>
<summary>Solution</summary>

Write $N(u)$ for the friends of $u$. If $u,v$ are nonfriends, send each $x\in N(u)$ to the unique common friend of $x,v$. This gives a map into $N(v)$. Two different inputs with the same image would have both $u$ and that image as common friends. These are distinct since $u$ does not know $v$. The map is therefore injective. Interchanging $u,v$ gives equal degrees.

Suppose no person is friends with every other person. Form the graph joining exactly the nonfriends. Every component has at least two vertices. If there were two components, any two people in one would have everyone in the other as common friends, impossible. Thus this graph is connected. By the preceding equality along its edges, the original network is regular of some degree $d$. Every person has a friend by the original condition. Together with that friend and their common friend, each person belongs to a triangle. Thus $d\ge2$.

From a fixed person, count walks of two friendship edges that end elsewhere. There are $d(d-1)$ walks, and each other person occurs as endpoint exactly once. Thus the group size is $n=d(d-1)+1$.

Let $A$ be the real matrix with entry 1 for friends and 0 elsewhere. Its square counts two-step walks, so $A^2=(d-1)I+J$, where $I$ is the identity and $J$ is the all-ones matrix. On the line of constant vectors $A$ acts as multiplication by $d$, since each row sum is $d$. The complementary space of vectors with coordinate sum zero is preserved because every column sum is $d$. On this space $A^2=(d-1)I$.

Set $h=\sqrt{d-1}$. Each zero-sum vector $x$ splits as $(x+Ax/h)/2+(x-Ax/h)/2$. Applying $A$ multiplies the first part by $h$ and the second by $-h$. These two subspaces meet only at zero, so a basis adapted to this decomposition makes $A$ diagonal, with entries $d$, then $h$ repeated $a$ times and $-h$ repeated $b$ times.

Write $T(X)$ for the trace of $X$, the sum of its diagonal entries. Expanding the products gives $T(XY)=T(YX)$, hence $T(S^{-1}AS)=T(ASS^{-1})=T(A)$ for every invertible $S$. Thus the trace is independent of basis. Since $A$ has zero diagonal in the original basis, $d+(a-b)h=0$. Squaring yields $d^2=(a-b)^2(d-1)$. Thus $d-1$ divides $d^2$, forcing $d-1=1$ because $d^2$ leaves the same remainder as 1 modulo $d-1$. Then $n=3$ and every person is friends with the other two, a contradiction.

There must be a person $v$ who is friends with every other person. For every other person $x$, the common friends of $v,x$ are precisely the friends of $x$ besides $v$. There is exactly one. Thus all remaining people form disjoint pairs, with no friendships between pairs. Conversely, in every such network two people outside the center share only $v$, and $v$ and any other person share exactly that person's partner. This gives all possibilities, including a single triangle.

</details>
