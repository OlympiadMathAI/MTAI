# When every score agrees

[Camp handouts](README.md)

Write $n\ge 3$ nonzero integers on a board. Repetitions are allowed. The score of an entry is its value times the sum of all the other entries. Call the board balanced if every entry has the same score.

## A1

The board shows $2,2,-1,-1$ and one covered number. Which nonzero integers could be under the cover if the board is balanced?

<details>
<summary>Hint</summary>

Compare the scores of a visible $2$ and a visible $-1$ before working out the score of the hidden number.

</details>

<details>
<summary>Solution</summary>

Write $t$ for the missing entry. The sum is $2+t$. A $2$ scores $2t$, while a $-1$ scores $-(3+t)$. They agree only at $t=-1$. Now both kinds of entry score $-2$, so this completion works.

</details>

## A2

Show that a balanced board has at most two distinct values. If it has exactly two, what do they tell you about the sum of the board?

<details>
<summary>Hint</summary>

Let the total be $S$. Factor the difference of the scores of $x$ and $y$.

</details>

<details>
<summary>Solution</summary>

The difference is $x(S-x)-y(S-y)=(x-y)(S-x-y)$. Thus any distinct values $x,y$ satisfy $x+y=S$. A third value $z$ different from both would give $x+z=S$ and hence $z=y$. Conversely, if only $x,y$ occur and $S=x+y$, every entry scores $xy$.

</details>

## A3

Suppose a balanced board uses two values. Prove that they have opposite signs and that neither occurs only once. Can three entries ever give a nonconstant balanced board?

<details>
<summary>Hint</summary>

Remove one copy of each value. What sum remains?

</details>

<details>
<summary>Solution</summary>

Let $x,y$ occur $r,s$ times. Removing one of each leaves $(r-1)x+(s-1)y=0$ by A2. There is at least one entry left. As the values are nonzero, neither coefficient can be zero, and the values have opposite signs. Thus $r,s\ge2$ and three entries cannot suffice.

</details>

## A4

On a nonconstant balanced board with nine entries, how close to zero can the common score be? Describe every board that attains this distance.

<details>
<summary>Hint</summary>

The two positive coefficients in A3 sum to seven. What is their greatest common divisor?

</details>

<details>
<summary>Solution</summary>

Write the values as $u,-v$ with $u,v>0$. Put $a=r-1$, $b=s-1$, where $r$ counts copies of $u$. Then $a+b=7$ and $au=bv$. The numbers $a,b$ are coprime, so $u=bt$ and $v=at$ for a positive integer $t$. The score is $-abt^2$.

Now $ab=6+(a-1)(b-1)\ge6$. Equality in $abt^2\ge6$ requires $t=1$ and $\{a,b\}=\{1,6\}$. Two copies of $6$ and seven copies of $-1$ work by A2, as does their simultaneous negative. Up to order these are all the boards.

</details>

## A5

Let $n\ge4$ and let $p$ be the smallest prime divisor of $n-2$. Find the smallest possible absolute score of a nonconstant balanced board of size $n$, with an example for every $n$.

<details>
<summary>Hint</summary>

Reduce the ratio of the magnitudes of the two values. A sum of two coprime integers must divide $n-2$.

</details>

<details>
<summary>Solution</summary>

Write the values as $tu,-tv$ with $t,u,v$ positive integers and $\gcd(u,v)=1$. As in A3, $(r-1)u=(s-1)v$, so $r-1=kv$ and $s-1=ku$ for a positive integer $k$. Hence $n-2=k(u+v)$ and $u+v\ge p$.

By A2 the absolute score is $t^2uv\ge uv\ge u+v-1\ge p-1$. The middle inequality is $(u-1)(v-1)\ge0$. For equality choose $t=u=1$, $v=p-1$ and $k=(n-2)/p$. With $kv+1$ copies of $1$ and $k+1$ copies of $-(p-1)$ the total equals the sum of the two values, as required.

</details>

## A6

Reverse the question. For exactly which board sizes $n\ge3$ can every entry score $-36$? Give a test that works even for a board with a billion entries.

<details>
<summary>Hint</summary>

A negative score forces two values. List the factor pairs of $36$, then divide each pair by its greatest common divisor.

</details>

<details>
<summary>Solution</summary>

A constant board scores $(n-1)x^2>0$. For two values their product must be $-36$ by A2. If their magnitudes are $U,V$, write $g=\gcd(U,V)$. A3 rules out three entries. For larger boards, A5 shows that $(U+V)/g$ must divide $n-2$. Conversely, for any positive multiple $n-2=k(U+V)/g$, take $kV/g+1$ copies of $U$ and $kU/g+1$ of $-V$. A2 gives the required score.

The unordered magnitude pairs $(1,36),(2,18),(3,12),(4,9),(6,6)$ give divisors $37,10,5,13,2$. The divisor $10$ is redundant. The test is that at least one of $2,5,13,37$ divides $n-2$. In particular a billion entries work since the size is even.

</details>
