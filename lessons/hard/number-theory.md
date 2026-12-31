# Number theory

[Hard problems](README.md)

## HN01

Determine all triples of positive integers $x<y<z$ for which $\frac1x+\frac1y+\frac1z=\frac7{12}$.

<details>
<summary>Hint 1</summary>

Bound the smallest denominator first. Strict inequalities matter when you bound the second one.

</details>

<details>
<summary>Hint 2</summary>

When the remaining sum is $\frac1m$, multiply by $myz$ and complete a product with factors $y-m$ and $z-m$.

</details>

<details>
<summary>Solution</summary>

The sum is less than $3/x$, so $x\le5$. We cannot have $x=1$. If $x=5$, the remaining sum must be $23/60$, but $\frac1y+\frac1z<2/6$. This leaves $x=2,3,4$.

The corresponding remaining sums are $1/12,1/4,1/3$. The equation $\frac1y+\frac1z=\frac1m$ forces $y>m$ and is equivalent to $(y-m)(z-m)=m^2$. Thus $y=m+d$ and $z=m+m^2/d$ for a positive divisor $d$ of $m^2$ with $d<m$ and $m+d>x$.

For $x=2$, take $m=12$ and $d$ in $\{1,2,3,4,6,8,9\}$. For $x=3$, take $m=4$ and $d$ in $\{1,2\}$. For $x=4$, the only divisor of 9 below 3 is 1, which gives $y=4$. The first two lists therefore produce exactly nine triples, all valid by the product identity.

</details>

## HN02

For $n>1$, let $g(n)$ be the greatest common divisor of all the coefficients of $(1+X)^n$ except the two end coefficients. Determine $g(n)$ for every $n$.

<details>
<summary>Hint 1</summary>

If a prime $p$ divides every interior coefficient, compare two ways of expanding $(1+X)^n$ modulo $p$.

</details>

<details>
<summary>Hint 2</summary>

Write $n=p^a m$ with $p$ not dividing $m$. Inspect the coefficient of $X^{p^a}$. If $m=1$, return to the same coefficient trick with exponent $n-1$.

</details>

<details>
<summary>Solution</summary>

Any prime divisor $p$ of $g(n)$ divides the coefficient $n$ of $X$. For $1\le j<p$, the numerator of $\binom pj$ contains a factor $p$ and the denominator does not. Thus $(1+X)^p\equiv1+X^p\pmod p$, where congruence means matching coefficients. Iteration gives $(1+X)^{p^a}\equiv1+X^{p^a}\pmod p$.

Write $n=p^a m$ with $p\nmid m$. Then $(1+X)^n\equiv(1+X^{p^a})^m\pmod p$. If $m>1$, the interior coefficient at degree $p^a$ is congruent to $m$, a contradiction. Hence $g(n)=1$ unless $n$ is a prime power.

Now let $n=p^a$. The same congruence gives $p\mid g(n)$. Set $k=p^{a-1}$. In $(1+X)^{n-1}$, the constant coefficient is 1. Since multiplying by $1+X$ gives zero coefficients modulo $p$ at degrees 1 through $n-1$, successive coefficients alternate between $1$ and $-1$ modulo $p$. In particular $p\nmid\binom{n-1}{k-1}$. The identity $\binom nk=p\binom{n-1}{k-1}$ now rules out $p^2\mid g(n)$. Thus $g(p^a)=p$.

</details>

## HN03

Fix a positive integer $k$. Among positive decimal multiples of $10^k-1$, find the least possible sum of digits. Describe every multiple attaining this minimum, with no restriction on its length.

<details>
<summary>Hint 1</summary>

Group digit positions whose powers of 10 are congruent modulo $10^k-1$.

</details>

<details>
<summary>Hint 2</summary>

Treat the $k$ sums as digits arranged on a circle. If one reaches 10, carry into the next place, wrapping back from the last place to the first.

</details>

<details>
<summary>Solution</summary>

Number the units position 0. Let $c_j$ be the sum of the digits in positions congruent to $j$ modulo $k$, for $0\le j<k$. The original number is congruent to $\sum_{j=0}^{k-1}c_j10^j$ modulo $10^k-1$ because $10^k\equiv1$.

Whenever $c_j\ge10$, remove 10 from it and add 1 to the next entry, taking the next entry after $c_{k-1}$ to be $c_0$. This preserves the congruence, even when $k=1$. Each carry reduces the sum of the entries by 9 and keeps it positive, so the process stops.

The final digits represent a positive multiple of $10^k-1$ no larger than $10^k-1$. They must all be 9. Hence the initial digit sum is at least $9k$, attained by $10^k-1$ itself. Equality holds precisely when there were no carries, that is, when every original column sum was 9. Conversely those column sums guarantee the required divisibility and digit sum.

</details>

## HN04

Let $a,d$ be positive integers with $d$ odd. Form the list $a,a+d,\ldots,a+nd$, where $n\ge1$. Choose any odd integer weight for each entry, allowing negative weights. Prove that the sum of the weights divided by their corresponding entries, $\sum_{j=0}^n \frac{w_j}{a+jd}$, has even denominator in lowest terms. Determine the exact power of 2 in that denominator.

<details>
<summary>Hint 1</summary>

Look for the term whose denominator contains the most factors of 2. What happens if two entries tie?

</details>

<details>
<summary>Hint 2</summary>

How far apart are consecutive entries divisible by $2^r$? Divide such a pair by $2^r$ and compare their parities.

</details>

<details>
<summary>Solution</summary>

Let $2^r$ be the largest power of 2 dividing any entry. We have $r\ge1$ because the first two entries have opposite parity. List all indices for which $2^r$ divides the entry. If one such index is $i$, another index $j$ qualifies precisely when $2^r\mid d(j-i)$, equivalently $2^r\mid j-i$. Hence two consecutive qualifying entries differ by $2^r d$. After division by $2^r$ their quotients have opposite parity. The even quotient would contradict maximality. This proves uniqueness.

Let $L$ be the least common multiple of the entries. The common numerator has terms $w_jL/(a+jd)$. Exactly one of these is odd, since $L$ has exactly $r$ factors of 2 and all weights are odd. The numerator is odd, so reduction leaves exactly the power $2^r$ in the denominator.

</details>

## HN05

Two positive integers are in the fixed ratio $u:v$, where $u$ and $v$ are coprime positive integers. Determine all pairs $(a,b)$ in this ratio for which $a^2+b^2$ divides $a^3+b^3$. In particular, how small can $\gcd(a,b)$ be?

<details>
<summary>Hint 1</summary>

Write $(a,b)=(tu,tv)$. Which factors of $u^2+v^2$ can cancel against the sum of cubes?

</details>

<details>
<summary>Hint 2</summary>

Modulo $u^2+v^2$, replace $u^3$ by $-uv^2$. Reduce the resulting greatest common divisor to one involving $u-v$.

</details>

<details>
<summary>Solution</summary>

Every possible pair has the form $(tu,tv)$ with $t=\gcd(a,b)$. Put $D=u^2+v^2$. We need $D\mid t(u^3+v^3)$. Modulo $D$, the sum of cubes is congruent to $v^2(v-u)$. Since $\gcd(v,D)=1$, its greatest common divisor with $D$ is $\gcd(v-u,D)$.

Subtracting $(v-u)(v+u)$ from $D$ gives $2u^2$ without changing its greatest common divisor with $v-u$. This works even if $u=v$. As $\gcd(v-u,u)=1$, we obtain $\gcd(v-u,2u^2)=\gcd(v-u,2)=g$.

After canceling $g$, the two remaining factors $D/g$ and $(u^3+v^3)/g$ are coprime. Thus $t$ must be a positive multiple of $D/g$, and every such multiple works. The minimum is $D/2$ when both numbers in the reduced ratio are odd and $D$ otherwise.

</details>

## HN06

Classify the composite positive integers $n$ for which $n$ fails to divide $m!$, where $m=\lfloor n/2\rfloor-1$.

<details>
<summary>Hint 1</summary>

Look for two distinct factors of $n$ that occur as entries of the factorial. Separate odd and even $n$.

</details>

<details>
<summary>Hint 2</summary>

For $n=2ab$ with $2\le a\le b$, first try the two entries $2a$ and $b$. A collision between them needs special care.

</details>

<details>
<summary>Solution</summary>

The exceptions are $4,8,9$ and $2p$ for any odd prime $p$. For $4,8,9$ the factorials are $1!,3!,3!$ respectively. For $2p$, the factorial $(p-1)!$ lacks the prime $p$.

For odd composite $n$, write $n=ab$ with $3\le a\le b$. Since $n\ge9$, we have $b\le n/3\le(n-3)/2=m$. If $a<b$ we can use the entries $a,b$. When $a=b\ge5$, we have $2a\le(a^2-3)/2$, so the distinct entries $a,2a$ provide a multiple of $n$. The remaining odd square here is 9.

For even $n$ that is neither 4 nor twice an odd prime, write $n=2ab$ with $2\le a\le b$, so $m=ab-1$. If $b=2$ we get 8. For $b\ge3$, both $2a$ and $b$ are below $ab$. If distinct, their product is $n$. If $b=2a$ and $a\ge3$, use $a$ and $2b$ instead, since $2b<ab$. If $a=2,b=4$, then $n=16$ divides $7!$ by the factors 2, 4 and 6. This exhausts the cases.

</details>

## HN07

Find all positive integers $n$ for which $n^2+2^n$ is a perfect square.

<details>
<summary>Hint 1</summary>

Write the difference between the proposed square and $n^2$ as a product. What can its two factors look like?

</details>

<details>
<summary>Hint 2</summary>

If the factors are $2^a$ and $2^{a+t}$, compare their difference with twice the sum of their exponents.

</details>

<details>
<summary>Solution</summary>

Suppose $m^2=n^2+2^n$ with $m>n$. Then $(m-n)(m+n)=2^n$. Both factors have the same parity and their product is even, so they are $2^a$ and $2^{a+t}$ with $a,t\ge1$. Hence $n=2a+t$, while subtracting the factors gives $n=2^{a-1}(2^t-1)$.

For fixed $a$, the difference $2^{a-1}(2^t-1)-(2a+t)$ increases strictly with $t$, since each increment adds $2^{a+t-1}-1>0$. At $t=1$ it is already positive for $a\ge5$, because $2^{a-1}>2a+1$ holds at 5 and persists on doubling the left side.

For $a=1$ the difference changes from $-1$ at $t=2$ to 2 at $t=3$. For $a=2$ it is zero at $t=2$. For $a=3,4$ it is negative at 1 and positive at 2. Thus only $a=t=2$ works. This gives $n=6$, and indeed $36+64=100$.

</details>

## HN08

Show that for any positive integer $B$ there exists a prime $p>B$ such that $12\mid p-1$ and $p\mid x^4-x^2+1$ for some integer $x$. Give a construction of such an $x$ from $B$.

<details>
<summary>Hint 1</summary>

Choose $x$ divisible by all the small primes. Factor $x^6+1$.

</details>

<details>
<summary>Hint 2</summary>

For a prime divisor $p$ of the quartic, find the least positive $d$ such that $x^d\equiv1\pmod p$. Why are the exponents 4 and 6 impossible?

</details>

<details>
<summary>Solution</summary>

Take $x=6B!$ and any prime divisor $p$ of the integer $x^4-x^2+1>1$. No prime dividing $x$ can divide this integer. Thus $p>B$ and $p>3$.

Multiplication by $x^2+1$ gives $x^6\equiv-1\pmod p$. Let $d$ be the least positive exponent giving residue 1. It exists since $x^{12}\equiv1$. It divides every exponent giving 1, since division by $d$ would otherwise leave a smaller positive exponent with the same property. So $d\mid12$ but $d\nmid6$, leaving 4 and 12.

If $d=4$, then $p$ divides $(x^2-1)(x^2+1)$ but not the first factor. Substituting $x^2\equiv-1$ into the quartic gives $3\equiv0\pmod p$, impossible. Thus $d=12$. Multiplication by $x$ permutes the nonzero residues modulo $p$. Multiplying all those residues and canceling their product gives $x^{p-1}\equiv1\pmod p$. Hence $12\mid p-1$, as required.

</details>

## HN09

Find all positive integers for which the sum of all positive divisors, including the integer itself, is a power of 2. Count $1=2^0$ as a power of 2.

<details>
<summary>Hint 1</summary>

Write the divisor sum as a product using the prime factorization. A single odd factor larger than 1 would spoil the product.

</details>

<details>
<summary>Hint 2</summary>

For an odd prime $p$ occurring to exponent $e$, first examine odd divisors of $e+1$. If $4\mid e+1$, look at $p^2+1$ modulo 8.

</details>

<details>
<summary>Solution</summary>

The answer consists of all products of distinct primes of the form $2^s-1$, including the empty product 1.

Indeed, for each exact prime power $p^e$ in the factorization, a divisor can use any exponent from 0 to $e$. Expanding the product of the sums $1+p+\cdots+p^e$ therefore counts each divisor once. Each sum must itself be a power of 2. The prime 2 cannot occur because its sum would be odd and greater than 1.

For an odd prime $p$, if an odd $r>1$ divides $e+1$, grouping into blocks of $r$ consecutive powers shows that $1+p+\cdots+p^{r-1}$ divides the sum. This is odd and greater than 1. Thus $e+1$ is a power of 2. If $4\mid e+1$, blocks of four powers give the factor $(1+p)(1+p^2)$. But $p^2\equiv1\pmod8$, since consecutive even numbers $p-1,p+1$ have product divisible by 8. Thus $1+p^2>2$ has just one factor of 2, again impossible.

Only $e=1$ remains, and $p+1$ must be a power of 2. Conversely, multiplying these factors gives a power of 2 for every stated product.

</details>

## HN10

For which integers $n\ge2$ is there a permutation $a_0,\ldots,a_{n-1}$ of $0,\ldots,n-1$ such that the sums $i+a_i$ give all residues modulo $n$, and the differences $i-a_i$ also give all residues modulo $n$?

<details>
<summary>Hint 1</summary>

Any complete list of residues has a prescribed sum and a prescribed sum of squares modulo $n$.

</details>

<details>
<summary>Hint 2</summary>

Add the two sums of squares to eliminate the cross terms. For construction, try a permutation obtained by doubling indices.

</details>

<details>
<summary>Solution</summary>

Let $S=0+1+\cdots+(n-1)=n(n-1)/2$. Since the differences sum to zero, we need $S\equiv0\pmod n$. For even $n$, the quotient $S/n=(n-1)/2$ is not integral. Thus $n$ is odd.

Set $Q=\sum_{i=0}^{n-1}i^2=n(n-1)(2n-1)/6$, where the formula follows by summing $(i+1)^3-i^3=3i^2+3i+1$. Both new lists have square sum congruent to $Q$. Adding their square sums gives $2Q\equiv\sum_i(2i^2+2a_i^2)=4Q\pmod n$. Hence $(n-1)(2n-1)/3=2Q/n$ is integral. This fails if $3\mid n$, since then neither factor in the numerator is divisible by 3.

Conversely suppose $\gcd(n,6)=1$. Take $a_i$ to be the remainder of $2i$ modulo $n$. The three lists are congruent to $2i,3i,-i$, respectively. Multiplication by each multiplier gives distinct residues because it is coprime to $n$. Thus all three lists work, completing the classification.

</details>

## HN11

Let $F_0=0$, $F_1=1$ and $F_{j+2}=F_{j+1}+F_j$. Given $n\ge5$, find the smallest positive index $t$ for which $F_{n-1}F_{n+1}$ divides $F_t$.

<details>
<summary>Hint 1</summary>

Study the greatest common divisor of two Fibonacci numbers. Can you subtract one index from the other?

</details>

<details>
<summary>Hint 2</summary>

Prove $F_{r+s}=F_{r-1}F_s+F_r F_{s+1}$ for $r\ge1$. Use the fact that consecutive Fibonacci numbers are coprime.

</details>

<details>
<summary>Solution</summary>

The addition formula $F_{r+s}=F_{r-1}F_s+F_r F_{s+1}$ holds when $s=0,1$. Both sides obey the Fibonacci recurrence in $s$, proving it for all $s\ge0$. Consecutive terms are coprime because replacing the larger by their difference takes a consecutive pair back one step until reaching $F_1=1$.

Consequently $\gcd(F_{r+s},F_r)=\gcd(F_{r-1}F_s,F_r)=\gcd(F_s,F_r)$. Repeating this subtraction on indices until one is 0 proves $\gcd(F_u,F_v)=F_{\gcd(u,v)}$, since at each step the index gcd also stays constant.

For $u\ge3$, $F_u$ exceeds all earlier terms. Thus $F_u\mid F_t$ exactly when $u\mid t$. Moreover $\gcd(n-1,n+1)$ is 1 or 2, and $F_1=F_2=1$, so $F_{n-1}$ and $F_{n+1}$ are coprime. Their product divides $F_t$ precisely when both indices divide $t$. The minimum is their least common multiple, $n^2-1$ for even $n$ and $(n^2-1)/2$ for odd $n$.

</details>

## HN12

A staircase has $n$ rows containing $1,2,\ldots,n$ tiles. They can all be rearranged into a square of side $m$ tiles. Give a recurrence that generates every possible pair of positive integers $(n,m)$ exactly once, and prove that it misses none.

<details>
<summary>Hint 1</summary>

Complete the square in $n(n+1)=2m^2$. Look for a transformation that preserves the resulting difference of squares.

</details>

<details>
<summary>Hint 2</summary>

Write $x=2n+1$. Starting from $x^2-8m^2=1$, try the smaller pair $(3x-8m,3m-x)$.

</details>

<details>
<summary>Solution</summary>

Put $x=2n+1$. The equation becomes $x^2-8m^2=1$. Start at $(x,m)=(1,0)$ and repeatedly replace the pair by $(3x+8m,x+3m)$. After each step output $((x-1)/2,m)$ using the new values.

Expanding shows the transformation preserves $x^2-8m^2$. It keeps $x$ odd and increases $m$ strictly, so each output is a different valid pair.

Conversely any solution with $m\ge1$ has $\sqrt8\,m<x\le3m$ because $x^2=8m^2+1\le9m^2$. Thus $3m-x\ge0$ and $3m-x<m$, while $3x-8m>0$ since $3\sqrt8>8$. The transformation $(x,m)\mapsto(3x-8m,3m-x)$ preserves the equation by expansion and inverts the forward transformation. Repeating it must reach $m=0$ with $x=1$. Every original pair therefore occurs, and strict growth proves uniqueness.

</details>

## HN13

Integers $a,b,c,d$ are fixed. Suppose $n^4+an^3+bn^2+cn+d$ is a perfect square for infinitely many positive integers $n$. Prove that the polynomial itself is the square of a polynomial with integer coefficients. Determine the resulting conditions on $a,b,c,d$.

<details>
<summary>Hint 1</summary>

Match the three leading coefficients with the square of a monic quadratic. Its coefficients may initially be rational.

</details>

<details>
<summary>Hint 2</summary>

The remaining error is at most linear. Compare the square roots, remembering that the quadratic always has denominator dividing 8.

</details>

<details>
<summary>Solution</summary>

Write $P(X)$ for the given polynomial. Put $u=a/2$, $v=(4b-a^2)/8$ and $Q(X)=X^2+uX+v$. Then $P(X)-Q(X)^2=(c-2uv)X+d-v^2$.

For large $n$ we have $Q(n)>n^2/2$. When $P(n)=m^2$ with $m\ge0$, the distance between $m$ and $Q(n)$ is $|P(n)-Q(n)^2|/(m+Q(n))$. The numerator is at most $|c-2uv|n+|d-v^2|$, so this distance is less than $1/8$ for all sufficiently large such $n$. Since $8Q(n)$ is integral, the distance must then be zero.

Thus a polynomial of degree at most one, $P-Q^2$, vanishes infinitely often, so it is identically zero. Now $v^2=d$ is an integer. A rational number with integral square is integral, since a nontrivial denominator in lowest terms would survive squaring. Hence $v$ is integral. The same argument applied to $u^2=b-2v$ gives integral $u$.

The conditions are exactly $a=2u$, $b=u^2+2v$, $c=2uv$, $d=v^2$ for integers $u,v$. Conversely they give the claimed square for every $n$.

</details>

## HN14

A right triangle has positive integer side lengths with greatest common divisor 1. Its incircle has prime radius $p$. Find all possible perimeters for each prime $p$ and prove that each occurs.

<details>
<summary>Hint 1</summary>

Express the radius in terms of the legs and the hypotenuse. Then try to factor it using a parameterization of primitive right triangles.

</details>

<details>
<summary>Hint 2</summary>

If $a$ is the odd leg and $c$ the hypotenuse, inspect the two coprime integers $(c+a)/2$ and $(c-a)/2$.

</details>

<details>
<summary>Solution</summary>

Let the legs be $a,b$ and the hypotenuse $c$. Two odd legs are impossible modulo 4, and two even legs would force $c$ even. Choose $a$ odd, so $b$ is even and $c$ odd. Any prime common to $a,c$ would divide $b$ as well. Thus $(c+a)/2$ and $(c-a)/2$ are coprime, since a common divisor divides their sum and difference. Their product is $(b/2)^2$, so prime factorization makes them squares $u^2,v^2$ with $u>v>0$. Then $a=u^2-v^2$, $b=2uv$, $c=u^2+v^2$, with $u,v$ coprime and of opposite parity.

The area equals $p(a+b+c)/2$ by joining the incenter to the vertices. Since $(a+b-c)(a+b+c)=2ab$, this gives $p=(a+b-c)/2=v(u-v)$. Thus $(u,v)=(p+1,p)$ or $(p+1,1)$. The latter pair is admissible only for odd $p$, because $u,v$ must have opposite parity.

Conversely, each admissible pair yields a right triangle by the formulas. Its odd leg and hypotenuse are coprime, since a common odd prime would divide both $2u^2$ and $2v^2$. The radius is $p$ by the same computation. The perimeter $2u(u+v)$ is therefore $2(p+1)(2p+1)$ for every prime, with the additional possibility $2(p+1)(p+2)$ for odd primes.

</details>

## HN15

Let $P$ be a nonconstant polynomial with integer coefficients. Prove that there exist infinitely many positive integers $n_1<n_2<\cdots$ such that the numbers $|P(n_i)|$ are greater than 1 and pairwise coprime if and only if no prime divides $P(n)$ for every positive integer $n$. Here $|x|$ denotes absolute value.

<details>
<summary>Hint 1</summary>

Suppose you have already chosen a finite list. It suffices to avoid each prime dividing its product.

</details>

<details>
<summary>Hint 2</summary>

Construct one argument at a time that avoids a new prime while keeping the old residues. Add multiples of the product of the primes already handled.

</details>

<details>
<summary>Solution</summary>

If a fixed prime divides every value, it divides the gcd of any two selected values, making the sequence impossible.

Conversely assume there is no such prime. Suppose we have selected some initial terms, possibly none. List the distinct primes dividing their absolute values. For each listed prime $p$, pick a positive integer $r_p$ with $p\nmid P(r_p)$.

Start with $x=1$ and $M=1$. To handle the next listed prime $p$, consider $x+jM$ for $0\le j<p$. They have distinct remainders modulo $p$ because $p$ does not divide the product $M$ of earlier primes. Select the one congruent to $r_p$ modulo $p$, replace $x$ by it and multiply $M$ by $p$. All earlier congruences remain true.

After the list ends, every $x+kM$ with $k\ge0$ still has the required residues. Integer polynomials preserve congruences, so no listed prime divides $P(x+kM)$. Since $P$ is nonconstant, its leading term eventually dominates the sum of all lower terms in absolute value. Thus we can choose $k$ large enough to exceed the previous indices and give $|P(x+kM)|>1$. Repeating the construction produces the infinite sequence.

</details>

## HN16

Fix $N\ge2$. Consider all ordered pairs of coprime positive integers $(b,d)$ with $b,d\le N$ and $b+d>N$. Prove that the sum of $1/(bd)$ over these pairs is exactly 1.

<details>
<summary>Hint 1</summary>

Find intervals of length $1/(bd)$ that fill $[0,1]$ with disjoint interiors. Consider reduced fractions with denominators at most $N$.

</details>

<details>
<summary>Hint 2</summary>

Inductively construct the sorted fractions. Between $a/b<c/d$ with $bc-ad=1$, prove the least possible denominator is $b+d$.

</details>

<details>
<summary>Solution</summary>

For neighboring fractions $a/b<c/d$ with $bc-ad=1$, any fraction $x/y$ strictly between them has $bx-ay\ge1$ and $cy-dx\ge1$. Thus $y=d(bx-ay)+b(cy-dx)\ge b+d$. Equality forces both bracketed terms to equal 1, determining $x/y=(a+c)/(b+d)$. This fraction is reduced because $b(a+c)-a(b+d)=1$.

Start with $0/1,1/1$. Each time the denominator limit increases from $k$ to $k+1$, insert $(a+c)/(b+d)$ in precisely the gaps with $b+d=k+1$. The bound just proved and the fact that the old list is complete rule out any further insertions. The two new gaps still have determinant 1 by direct substitution. This proves by induction that the final list is complete and every adjacent pair has $bc-ad=1$, with $b+d>N$. In particular $\gcd(b,d)=1$.

Conversely, for any pair in the question, there is exactly one $a$ in $0,\ldots,b-1$ such that $ad\equiv-1\pmod b$, since multiplication by $d$ permutes these residues. Put $c=(1+ad)/b$. Then $1\le c\le d$, and $bc-ad=1$ makes both fractions reduced. No denominator at most $N$ fits between them. So every ordered pair occurs exactly once as the denominators of a gap. Adding the gap lengths $c/d-a/b=1/(bd)$ gives 1.

</details>

## HN17

Fix $n\ge2$. For each list of distinct integers $x_1,\ldots,x_n$ form the positive integer $\prod_{1\le i<j\le n}|x_i-x_j|$. Find the greatest common divisor of all numbers obtainable in this way.

<details>
<summary>Hint 1</summary>

Try consecutive integers. Then compare the prime exponents of their product with those from an arbitrary list.

</details>

<details>
<summary>Hint 2</summary>

For a prime power $q$, how many differences are divisible by $q$? Consider the sizes of the residue classes occupied by your list.

</details>

<details>
<summary>Solution</summary>

For $x_j=j$, the factors ending at index $j$ multiply to $(j-1)!$, so the product is $D=1!2!\cdots(n-1)!$. We show every list gives a multiple of $D$.

Fix $q=p^r$ with $p$ prime and $r\ge1$. If a residue class modulo $q$ contains $c$ entries, it contributes $c(c-1)/2$ pairs with difference divisible by $q$. Among all distributions of $n$ entries, the total is minimized when class sizes differ by at most one. Indeed, moving one entry from a class of size $a$ to one of size $b\le a-2$ reduces the total by $a-b-1>0$. Such reductions must end, and every balanced distribution has the same class sizes up to order.

Consecutive integers give a balanced distribution for every $q$, by splitting the list into full blocks of $q$ and one shorter block. For a fixed $p$, sum the pair counts over all $r\ge1$. Each difference contributes exactly its exponent of $p$, and only finitely many terms are nonzero. Every prime therefore occurs at least as often as in $D$. This proves the divisibility, and the consecutive list attains $D$ itself.

</details>

## HN18

For positive integers $n$, put $a_n=\lfloor n\sqrt2\rfloor$ and $b_n=a_n+2n$. Prove that exactly one of these lists contains each positive integer. Then express $a_{b_n}$ using only $a_n$ and $n$.

<details>
<summary>Hint 1</summary>

Count terms in each list that are at most a fixed positive integer $M$.

</details>

<details>
<summary>Hint 2</summary>

Use $\frac1{\sqrt2}+\frac1{2+\sqrt2}=1$. For the second part write $n\sqrt2=a_n+t$ with $0<t<1$.

</details>

<details>
<summary>Solution</summary>

Recall that $\sqrt2$ is irrational. If $\sqrt2=u/v$ in lowest terms, $u^2=2v^2$ forces $u$ even, and substituting $u=2w$ then forces $v$ even as well.

Both lists increase strictly, and $b_n=\lfloor n(2+\sqrt2)\rfloor$. The number of terms in the first list at most $M$ is the number of positive $n<(M+1)/\sqrt2$, hence $\lfloor(M+1)/\sqrt2\rfloor$. Similarly the second count is $\lfloor(M+1)/(2+\sqrt2)\rfloor$. The two quantities inside the floors are irrational and add to $M+1$, so their fractional parts add to 1. The two counts thus sum to $M$. Subtracting the count at $M-1$ shows that $M$ occurs exactly once.

Write $n\sqrt2=a_n+t$ with $0<t<1$. Then $b_n\sqrt2=(n\sqrt2-t+2n)\sqrt2=2n+2a_n+(2-\sqrt2)t$. The final term is strictly between 0 and 1, so $a_{b_n}=2n+2a_n$.

</details>

## HN19

A function $f$ on the nonnegative integers takes integer values and satisfies $0\le f(n)\le n^2$. For every pair $n>m\ge0$, the integer $n-m$ divides $f(n)-f(m)$. Determine every such function.

<details>
<summary>Hint 1</summary>

Show that $g(n)=f(n)/n$ is an integer for $n>0$. What extra property does $g(n)-g(m)$ have when $m$ and $n$ are coprime?

</details>

<details>
<summary>Hint 2</summary>

Compare large $n=k!+1$ first with 1 and then with any fixed $m$. An integer between 0 and $n$ congruent to $g(1)$ modulo $n-1$ has very few possibilities.

</details>

<details>
<summary>Solution</summary>

We have $f(0)=0$, so $n\mid f(n)$ and $g(n)=f(n)/n$ lies in $\{0,\ldots,n\}$ for $n>0$. If $\gcd(n,m)=1$ and $n>m>0$, the original condition gives $n-m\mid m(g(n)-g(m))$. As $\gcd(m,n-m)=1$, this forces $n-m\mid g(n)-g(m)$.

Take $n=k!+1$ with $k\ge2$. Since $g(1)$ is 0 or 1, comparing with 1 yields $g(n)=g(1)$ or $g(n)=g(1)+n-1$. At least one choice holds for infinitely many such $n$. Thus on an unbounded subsequence $g(n)=an+b$ for one fixed pair $(a,b)$ among $(0,0),(0,1),(1,-1),(1,0)$.

Fix any positive $m$. For $k\ge m$, $n=k!+1$ is coprime to $m$. Along our subsequence, $n-m$ divides $an+b-g(m)$ and hence $am+b-g(m)$. No nonzero fixed integer has unbounded positive divisors. Thus $g(m)=am+b$ for every positive $m$.

The possibilities for $f(n)$ are $0,n,n(n-1),n^2$. Each obeys the bounds, and the difference of two evaluations of any integer polynomial is divisible by the difference of the inputs.

</details>

## HN20

Find all positive integers $k$ for which $x^2+y^2+5=kxy$ has positive integer solutions. Give a procedure that produces every solution for each such $k$.

<details>
<summary>Hint 1</summary>

View the equation as a quadratic in the larger variable. Its other root is also a positive integer.

</details>

<details>
<summary>Hint 2</summary>

Order $x\le y$. At a pair where replacing $y$ cannot lower the sum of the coordinates, show $y^2\le x^2+5$ and $x^2\le5$.

</details>

<details>
<summary>Solution</summary>

We have $k>2$ since $x^2+y^2\ge2xy$. For a solution with $x\le y$, replacing $y$ by $y'=kx-y=(x^2+5)/y$ gives a positive integer solution, by the quadratic formula for the sum and product of roots. If $y'<y$, do this and reorder. The sum decreases, so eventually $y'\ge y$.

At this stage $y^2\le yy'=x^2+5$, and $kx=y+y'$ with $y,y'\ge x$. The product $(y-x)(y'-x)\ge0$ gives $(2-k)x^2+5\ge0$. Hence $x\le2$.

For $x=1$, the conditions $y\mid6$ and $y^2\le6$ give $y=1,2$, producing $k=7,5$ respectively. For $x=2$, we need $2\le y\le3$ and $y\mid9$, forcing $y=3$ and $k=3$.

All three pairs work. Starting from the corresponding pair, allow swaps and replacements $(x,y)\mapsto(x,kx-y)$. Each operation is its own inverse and preserves positivity on solutions. Thus reversing the descent reaches every pair, and the only values of $k$ are $3,5,7$.

</details>

## HN21

For each positive integer $r$, construct an odd integer $n$ with exactly $r$ distinct prime divisors such that $n\mid 2^n+1$. Require that no prime except 3 occurs more than once in $n$.

<details>
<summary>Hint 1</summary>

Compare the numbers $2^{3^j}+1$ as $j$ increases. Factor the quotient of two successive terms.

</details>

<details>
<summary>Hint 2</summary>

For $t\equiv-1\pmod3$, write $t=3u-1$ to count the factors of 3 in $t^2-t+1$. Check which primes it can share with $t+1$.

</details>

<details>
<summary>Solution</summary>

Let $A_j=2^{3^j}+1$ for $j\ge0$, so $A_0=3$. For $j\ge1$, set $t=2^{3^{j-1}}$. Then $A_j=A_{j-1}(t^2-t+1)$ by the sum of cubes identity.

Since $t=3u-1$ for some integer $u$, the quotient is $9u^2-9u+3$, divisible by 3 exactly once. Also any prime shared by the quotient and $t+1$ must divide 3 by substitution of $-1$. Thus $A_j$ contains exactly $j+1$ factors of 3. For $j\ge2$ the quotient exceeds 3, so choose a prime $q_j\ne3$ dividing it. This prime cannot divide $A_{j-1}$ or any earlier term. All chosen primes are therefore distinct.

Take $n=3^{r+1}\prod_{j=2}^{r}q_j$, using the empty product 1 when $r=1$. Then $n\mid A_r$, and $n/3^r$ is an odd integer. For odd $s$, $X+1$ divides $X^s+1$ by substituting $X=-1$. Applying this to $X=2^{3^r}$ and $s=n/3^r$ shows $A_r\mid2^n+1$. The constructed $n$ has the required factorization.

</details>

## HN22

Let $p$ be an odd prime. How many integers $a$ with $1\le a\le p-2$ have the property that both $a$ and $a+1$ are remainders of squares on division by $p$? Express the count in terms of $p$.

<details>
<summary>Hint 1</summary>

Count ordered pairs of residues $(x,y)$ satisfying $x^2-y^2\equiv1\pmod p$. Include zero residues temporarily.

</details>

<details>
<summary>Hint 2</summary>

Factor the difference of squares. After removing the pairs with a zero coordinate, the remaining count must be a multiple of four. Use that to handle the possible roots of $-1$.

</details>

<details>
<summary>Solution</summary>

The equation $(x-y)(x+y)\equiv1\pmod p$ has $p-1$ ordered solutions modulo $p$. Indeed, $x-y$ may be any nonzero residue, then $x+y$ must be its unique multiplicative inverse. Adding and subtracting determine $x,y$ since 2 is invertible. A nonzero residue has an inverse because multiplying by it permutes the nonzero residues.

Exactly two pairs have $y=0$, namely $x=\pm1$. Those with $x=0$ correspond to $y^2\equiv-1$. There are either zero or two such roots, since one root supplies its distinct negative, and equality of two squares modulo a prime implies equality up to sign by factoring. Write $e$ for this number.

Each remaining pair gives a permitted $a$ via $a\equiv y^2$, and every such $a$ gives exactly four pairs by choosing the two signs independently. Hence the count is $(p-3-e)/4$. Integrality forces $e=0$ if $p\equiv3\pmod4$, and $e=2$ if $p\equiv1\pmod4$. Thus the answers are $(p-3)/4$ and $(p-5)/4$ respectively.

</details>

## HN23

Given a positive integer $k$, prove that there are infinitely many positive integers $N$ for which none of $N+1,\ldots,N+k$ is a sum of two integer squares.

<details>
<summary>Hint 1</summary>

Find a type of prime that can never divide a sum of two squares exactly once. You will need many different primes of this type.

</details>

<details>
<summary>Hint 2</summary>

For a prime $p\equiv3\pmod4$, ask whether a square can leave remainder $-1$. Then force $N+j$ to be congruent to $p_j$ modulo $p_j^2$ for its own prime $p_j$.

</details>

<details>
<summary>Solution</summary>

For a prime $p\equiv3\pmod4$, a nonzero residue $t$ has $t^{p-1}\equiv1\pmod p$, since multiplication by $t$ permutes the nonzero residues and we may cancel their product. Thus $t^2\equiv-1$ is impossible, as raising it to the odd exponent $(p-1)/2$ would give $t^{p-1}\equiv-1$. If $p\mid x^2+y^2$ and $p\nmid y$, dividing by $y^2$ would give such a square. Therefore $p\mid y$ and then $p\mid x$, so $p^2\mid x^2+y^2$.

There are infinitely many such primes. For a finite list with product $P$, the number $4P-1$ is odd and congruent to 3 modulo 4. At least one prime factor is 3 modulo 4, since a product of primes all congruent to 1 would be 1 modulo 4. None of the listed primes divides $4P-1$.

Choose $k$ distinct such primes $p_j$. Impose $N\equiv p_j-j\pmod{p_j^2}$ for each $j$. To see that the conditions can be met, start at $N=0$ and add multiples of the product of the earlier moduli, initially 1. This product is coprime to the new modulus, so its multiples give all remainders there while preserving all earlier congruences. Finally add any large multiple of the full product. Each $N+j$ now has exactly one factor of $p_j$, which proves the claim.

</details>

## HN24

For a real number $x$, let $\|x\|$ be its distance to the nearest integer. Fix an integer $n\ge2$. For real $\alpha$ such that $k\alpha$ is never integral for integers $1\le k\le n$, find the minimum of $\sum_{k=1}^n \frac{n+1-k}{\|k\alpha\|}$ and all equality cases.

<details>
<summary>Hint 1</summary>

Place the fractional parts of $0,\alpha,\ldots,n\alpha$ on a circle of circumference 1. Why does a denominator with index $k$ appear $n+1-k$ times?

</details>

<details>
<summary>Hint 2</summary>

Number the points clockwise. For each $j$, sum all clockwise arc lengths from a point to the point $j$ places ahead. Compare them with shortest distances and use the reciprocal sum inequality.

</details>

<details>
<summary>Solution</summary>

Write $m=n+1$. On a circle of circumference 1, mark the points $0,\alpha,\ldots,n\alpha$ modulo 1. The points are distinct by hypothesis. Our sum is the sum of reciprocal shortest arc distances over unordered pairs, since the index difference $k$ occurs $m-k$ times.

Order the points clockwise. For a fixed $1\le j<m$, let $s_i$ be the clockwise distance from point $i$ to the point $j$ places ahead, with indices read cyclically. The $m$ distances sum to $j$, because each gap is counted $j$ times. The reverse distances $1-s_i$ sum to $m-j$. The shorter distances $d_i=\min(s_i,1-s_i)$ therefore sum to at most $\min(j,m-j)$.

By Cauchy’s inequality, $\sum_i 1/d_i\ge m^2/\sum_i d_i\ge m^2/\min(j,m-j)$. Indeed, the first inequality follows by pairing $d_i/d_l$ with $d_l/d_i$, whose sum is at least 2. Summing over $j$ counts every unordered pair twice, so the minimum is at least $\frac{m^2}{2}\sum_{j=1}^{m-1}\frac1{\min(j,m-j)}$.

Equally spaced points attain that bound for every $j$. Conversely equality at $j=1$ forces all shorter distances to be equal and their sum to be 1, so every clockwise gap equals $1/m$. Since the set contains 0, this means $\alpha=a/m$ for an integer $a$ coprime to $m$. Precisely those values give all $m$ equally spaced points and attain the displayed bound.

</details>

## HN25

Let $p$ be prime with $p\equiv1\pmod4$. Prove that exactly one ordered pair of positive integers $a<b$ satisfies $a^2+b^2=p$.

<details>
<summary>Hint 1</summary>

First find $t$ with $t^2\equiv-1\pmod p$ by pairing each nonzero residue with its inverse in $(p-1)!$.

</details>

<details>
<summary>Hint 2</summary>

Compare the residues $i+tj$ for $0\le i,j\le\lfloor\sqrt p\rfloor$. For uniqueness, compare the squares of the cross products from two representations modulo $p$.

</details>

<details>
<summary>Solution</summary>

Every nonzero residue has a unique inverse because multiplying by it permutes all nonzero residues. Only $1,-1$ are their own inverses, as $p\mid(u-1)(u+1)$ forces one factor to vanish modulo $p$. Pairing inverses gives $(p-1)!\equiv-1\pmod p$. Alternatively pair $i$ with $p-i$. There are $(p-1)/2$ pairs, an even number, so $t=((p-1)/2)!$ satisfies $t^2\equiv-1\pmod p$.

Set $s=\lfloor\sqrt p\rfloor$. Among $(s+1)^2>p$ residues $i+tj$ with $0\le i,j\le s$, two agree. Their coordinate differences $x,y$ are not both zero and satisfy $x\equiv-ty\pmod p$. Thus $p\mid x^2+y^2$. This positive sum is at most $2s^2<2p$, so equals $p$. Neither coordinate is zero as $p$ is not a square, and their absolute values differ because $p$ is odd. Sorting the absolute values gives $a<b$.

Suppose also $c^2+d^2=p$ with $0<c<d$. Then $(ad)^2\equiv(bc)^2\pmod p$, so $p$ divides $ad-bc$ or $ad+bc$. The sum is positive and strictly below $p$, since $2p-2(ad+bc)=(a-d)^2+(b-c)^2>0$. Hence $|ad-bc|<p$ and $ad=bc$. The pairs are proportional with positive ratio, and their equal sums of squares force that ratio to be 1.

</details>

## HN26

Prove that no three distinct integer squares in arithmetic progression have a common difference that is itself a square.

<details>
<summary>Hint 1</summary>

If the squares are $u^2<v^2<w^2$, use the numbers $w-u$, $w+u$ and $2v$ as the sides of a triangle.

</details>

<details>
<summary>Hint 2</summary>

Assume a right triangle with integer sides and square area has the smallest possible hypotenuse. Parameterize its sides. Four pairwise coprime factors in the area must all be squares.

</details>

<details>
<summary>Solution</summary>

Take $0\le u<v<w$. The relation $u^2+w^2=2v^2$ makes $w-u,w+u$ the legs of a right triangle of hypotenuse $2v$. Its area is $(w^2-u^2)/2$, the common difference. It suffices to rule out every integer right triangle of square area.

Choose one with smallest hypotenuse. It is primitive, since scaling down by a common divisor leaves an integer area that is a rational square and hence an integer square. Here every integer right triangle has an even leg by reduction modulo 4, and an integral rational square has integral square root by reducing the fraction.

Write $a$ for the odd leg, $b$ for the even leg and $c$ for the hypotenuse. A common prime factor of $a,c$ would divide $b$ too. Thus $(c+a)/2$ and $(c-a)/2$ are coprime, since a common divisor divides both $c$ and $a$. Their product is $(b/2)^2$, so they are squares $s^2,t^2$. Thus $s>t>0$ are coprime and of opposite parity, and $a=s^2-t^2$, $b=2st$, $c=s^2+t^2$.

The area is $st(s-t)(s+t)$. The four factors are pairwise coprime by $\gcd(s,t)=1$ and the oddness of $s-t,s+t$. They must all be squares. Write $s=U^2$, $t=V^2$, $s+t=A^2$ and $s-t=B^2$. The odd integers $A,B$ have squares congruent to 1 modulo 8, so $2t=A^2-B^2$ is divisible by 8 and $V$ is even.

Now $(A+B)/2$ and $(A-B)/2$ are positive integer legs with squared lengths summing to $(A^2+B^2)/2=s=U^2$. Their triangle has area $(A^2-B^2)/8=t/4=(V/2)^2$. Its hypotenuse $U$ is smaller than $c=s^2+t^2$, contradicting minimality.

</details>

## HN27

For $n\ge0$ define $C_n=\frac1{n+1}\binom{2n}{n}$. Prove these numbers are integers. For an integer $r\ge2$, determine the exponent of 2 in $C_0 C_1\cdots C_{2^r-2}$ and the number of factors in this product divisible by 4 but not 8.

<details>
<summary>Hint 1</summary>

Express $C_n$ as a difference of adjacent binomial coefficients. Count the twos in a factorial by counting multiples of successive powers of 2.

</details>

<details>
<summary>Hint 2</summary>

Show that the exponent of 2 in $m!$ is $m-s(m)$, where $s(m)$ is the number of ones in the binary expansion of $m$. Compare $s(n)$ and $s(n+1)$.

</details>

<details>
<summary>Solution</summary>

For $n>0$, subtraction gives $C_n=\binom{2n}{n}-\binom{2n}{n-1}$. Also $C_0=1$, so every factor is integral.

Let $s(m)$ count the ones in the binary expansion of $m$, with $s(0)=0$. Write $v(m)$ for the exponent of 2 in a positive integer $m$. Counting each multiple of $2^j$ once for every $j\ge1$ gives $v(m!)=\sum_{j\ge1}\lfloor m/2^j\rfloor$. In binary, a digit 1 in position $i$ contributes $2^{i-1}+\cdots+1=2^i-1$ to this sum, with zero contribution for $i=0$. Thus $v(m!)=m-s(m)$, also valid at $m=0$.

Because $s(2n)=s(n)$, we get $v(C_n)=s(n)-v(n+1)$. Adding 1 to $n$ changes its trailing $v(n+1)$ ones to zeros and introduces one new 1. Hence $v(C_n)=s(n+1)-1$.

The numbers $n+1$ run over all nonzero binary strings of length $r$, padding on the left with zeros. Each of the $r$ positions contains 1 exactly $2^{r-1}$ times. Summing the exponents gives $r2^{r-1}-(2^r-1)$. For exponent exactly 2 we need three ones, so the count is $\binom r3$, understood as zero for $r=2$.

</details>

## HN28

For an integer $n\ge2$, find the smallest $L$ such that from every list of $L$ integers, possibly with repetitions, one can choose exactly $n$ entries at different positions whose sum is divisible by $n$.

<details>
<summary>Hint 1</summary>

First work with a prime $p$. Sort $2p-1$ entries by residue. If no residue already gives a solution, reserve one entry and pair the rest so the residues within each pair differ.

</details>

<details>
<summary>Hint 2</summary>

Choose one entry per pair. Each extra pair increases the number of attainable sum residues unless all are already attainable. To combine results for $a$ and $b$, form groups of $a$ entries and divide each group sum by $a$.

</details>

<details>
<summary>Solution</summary>

A list of $n-1$ zeros and $n-1$ ones fails, since every $n$ choices contain between 1 and $n-1$ ones. We prove $L=2n-1$ suffices.

For prime $p$, sort by residues $0,\ldots,p-1$. If $p$ entries share a residue we are done. Otherwise reserve the last entry and pair position $i$ with position $i+p-1$ for $1\le i\le p-1$. Equal residues in one pair would force an entire block of at least $p$ equal residues.

Initially the attainable sum residues form $S=\{0\}$. A pair of residues $u\ne v$ replaces $S$ by the union of $S+u$ and $S+v$, taking one entry from the pair. Both translates have the same size as $S$. If they coincide, $S$ is invariant under addition of $u-v$. Its repeated additions visit every residue since $p$ is prime. Thus unless $S$ is already full, its size increases. After $p-1$ pairs every residue is attainable. Choose the one canceling the reserved entry and include that entry.

Suppose the bound works for $a,b\ge2$. From $2ab-1$ entries extract $2b-1$ disjoint groups of size $a$, each with sum divisible by $a$. Even before the last extraction there are $2ab-1-(2b-2)a=2a-1$ entries left. Divide the group sums by $a$ and choose $b$ quotients whose sum is divisible by $b$. The corresponding $ab$ entries have sum divisible by $ab$. Induction on the number of prime factors proves the bound for every $n$.

</details>

## HN29

Call $a<b<c$ a special triple if these are positive integers and $ab+1,ac+1,bc+1$ are all perfect squares. Prove that $c\ge a+b+2\sqrt{ab+1}$, and show that equality is attainable for every pair $a<b$ with $ab+1$ square. Prove also that when the inequality is strict, one can replace $c$ by a smaller positive integer and, after reordering, obtain another special triple.

<details>
<summary>Hint 1</summary>

Write $x^2=ab+1$, $y^2=ac+1$ and $z^2=bc+1$. Expand $(az-xy)^2$. Can you make it equal to $ad+1$ for some integer $d$ that is symmetric in the three inputs?

</details>

<details>
<summary>Hint 2</summary>

Consider the two integers $a+b+c+2abc\pm2xyz$. Their product has an unexpectedly simple expression. Bound the smaller one first from below and then from above.

</details>

<details>
<summary>Solution</summary>

Take positive integers $x,y,z$ with $x^2=ab+1$, $y^2=ac+1$ and $z^2=bc+1$. Put $S=a+b+c+2abc$, $d=S-2xyz$ and $D=S+2xyz$. Expanding gives $dD=(c-a-b)^2-4(ab+1)$.

Since $b\ge2$ and $c\ge3$, we have $2abc\ge6ab\ge4(ab+1)$. Thus $D>4(ab+1)$. If $d$ were negative, its integrality would give $dD\le-D<-4(ab+1)$, contradicting the identity. Hence $d\ge0$. It follows that $c\ge a+b+2x$ or $c\le a+b-2x$. The second is impossible because $x>a$ and $c>b$. For $c=a+b+2x$, we have $ac+1=(a+x)^2$ and $bc+1=(b+x)^2$, proving sharpness.

In the strict case $dD>0$, so $d>0$. We need $2xyz>a+b+2abc$ to get $d<c$. Indeed, $4x^2y^2z^2-(a+b+2abc)^2=4abc^2+4c(a+b)+4(ab+1)-(a+b)^2>0$ because $a+b<2c$ and $ab\ge1$.

Finally $ad+1=(az-xy)^2$ and $bd+1=(by-xz)^2$ by expansion. The number $d$ cannot equal $a$ or $b$, since $t^2+1$ lies strictly between consecutive squares for positive $t$. Thus $a,b,d$ give another special triple as claimed.

</details>

## HN30

A bijection $f$ of the positive integers satisfies $f(\gcd(m,n))=\gcd(f(m),f(n))$ for all positive $m,n$. Let $\tau(n)$ be the number of positive divisors of $n$. Suppose $f(n+1)-f(n)\le\tau(n)$ for every $n$. Determine $f$.

<details>
<summary>Hint 1</summary>

What can the map do to the divisors of a prime power? Bound $f(N)$ by counting pairs $(a,b)$ of positive integers with $ab\le N$.

</details>

<details>
<summary>Hint 2</summary>

If $f(p)=q$ for primes $p,q$, prove $f(p^k)=q^k$. Split the harmonic sum up to $p^k$ into blocks whose endpoints are powers of $p$.

</details>

<details>
<summary>Solution</summary>

The condition implies $m\mid n$ exactly when $f(m)\mid f(n)$, using injectivity for the reverse direction. By surjectivity, $f$ carries the full divisor set of $n$ bijectively onto that of $f(n)$. Consequently $f(1)=1$ and $f$ permutes the primes, which have exactly two divisors.

If $f(p)=q$, then $f(p^k)$ has just one distinct prime divisor, namely $q$, and exactly $k+1$ divisors. Therefore $f(p^k)=q^k$.

Summing the growth bound and counting the multiples of each divisor gives $f(N)\le1+\sum_{j=1}^N\tau(j)=1+\sum_{a=1}^N\lfloor N/a\rfloor\le1+N\sum_{a=1}^N1/a$. When $N=p^k$, the integers with $p^i<a\le p^{i+1}$ contribute at most $(p^{i+1}-p^i)/p^i=p-1$ to the harmonic sum. Thus $(q/p)^k\le2+k(p-1)$. If $q>p$, expansion of $(1+(q-p)/p)^k$ gives the lower bound $\binom k2((q-p)/p)^2$, eventually exceeding this linear bound. So $q\le p$.

By induction through primes in increasing order, $f(p)=p$ because every smaller prime already has its own preimage. All prime powers are now fixed. An integer is determined by the prime powers dividing it, so $f(n)=n$ for all $n$. The identity satisfies both conditions since $\tau(n)\ge1$.

</details>

## HN31

For a prime $p\ge5$, let $H=1+\frac12+\cdots+\frac1{p-1}$. Prove that the numerator of $H$ in lowest terms is divisible by $p^2$. Use this to prove that $\binom{2p-1}{p-1}-1$ is divisible by $p^3$.

<details>
<summary>Hint 1</summary>

Pair the terms indexed by $k$ and $p-k$. Look at the sum of reciprocal squares modulo $p$.

</details>

<details>
<summary>Hint 2</summary>

Multiplication by 2 permutes the nonzero residues modulo $p$. For the binomial coefficient, expand $\prod_{k=1}^{p-1}(1+p/k)$ and keep track of terms containing fewer than three factors of $p$.

</details>

<details>
<summary>Solution</summary>

Work with fractions whose denominators are coprime to $p$. A congruence modulo a power of $p$ means the numerator of the difference is divisible by that power. These congruences can be added and multiplied by clearing denominators coprime to $p$.

Put $T=\sum_{k=1}^{p-1}1/k^2$. Since $2k$ permutes the nonzero residues modulo $p$, we have $T\equiv T/4\pmod p$. Thus $3T\equiv0\pmod p$, which gives $T\equiv0\pmod p$ since $p\ge5$.

Reversing the summation order and adding gives $2H=\sum_{k=1}^{p-1}p/(k(p-k))\equiv-pT\pmod{p^2}$. Indeed each denominator is congruent to $-k^2$ modulo $p$, and the numerator supplies another factor $p$. Hence $H\equiv0\pmod{p^2}$.

Write $E=\sum_{1\le i<j<p}1/(ij)$. Expanding $H^2$ gives $2E=H^2-T$, so $E\equiv0\pmod p$. Finally $\binom{2p-1}{p-1}=\prod_{k=1}^{p-1}(1+p/k)\equiv1+pH+p^2E\pmod{p^3}$. Both correction terms vanish modulo $p^3$, as required.

</details>

## HN32

Determine every positive integer $k$ for which $(x+y+z)^2=kxyz$ has a solution in positive integers. For each admissible $k\ge5$, give a procedure generating every positive integer solution.

<details>
<summary>Hint 1</summary>

Choose a solution of smallest coordinate sum and order it as $x\le y\le z$. As a quadratic in the largest coordinate, the equation has another positive integral root. How small could it be?

</details>

<details>
<summary>Hint 2</summary>

The other root is $(x+y)^2/z$. At a minimum both roots are at least $y$. Evaluate the quadratic at $y$ to bound $kx$ and use the product of the roots to bound $z$.

</details>

<details>
<summary>Solution</summary>

For a fixed admissible $k$, choose a solution of smallest sum with $x\le y\le z$. The polynomial $F(T)=(x+y+T)^2-kxyT$ has roots $z$ and $z'=kxy-2(x+y)-z$. Their product is $(x+y)^2$, so $z'$ is a positive integer. Minimality gives $z'\ge z$, whence $z\le x+y$.

Since $y$ lies at or below both roots, $F(y)\ge0$. Thus $kx\le(2+x/y)^2\le9$. Also $kx=(x+y+z)^2/(yz)>4$ because $(y+z)^2\ge4yz$. Consequently $k\le9$, and if $k\ge5$ we must have $x=1$.

Now $y\le z\le y+1$. For $z=y$ the value $k=(2y+1)^2/y^2$ is integral only if $y=1$, giving $k=9$. For $z=y+1$ we get $k=4+4/y$, giving $y=1,2,4$ and $k=8,6,5$ respectively.

The pairs of values and starting triples are therefore $9$ with $(1,1,1)$, $8$ with $(1,1,2)$, $6$ with $(1,2,3)$ and $5$ with $(1,4,5)$. Each works by substitution. Scaling every coordinate by a positive integer $t$ divides the parameter by $t$. Scaling the triple for 8 by $2,4,8$ produces $4,2,1$, and scaling the triple for 9 by 3 produces 3. The full list is $1,2,3,4,5,6,8,9$.

For $k\ge5$ allow permutations and the replacement $z\mapsto kxy-2(x+y)-z$ from its starting triple. Each operation preserves positive solutions and is reversible. From any solution, sort the entries and replace the largest when this decreases it. The sum decreases until $z'\ge z$. The preceding bounds used only this last condition and the ordering, so the terminal triple must be the one listed for that $k$. Reversing the steps proves completeness.

</details>
