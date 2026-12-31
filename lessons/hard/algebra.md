# Algebra

[Hard problems](README.md)

## HA01

Real numbers $a,b,c$ satisfy $a+b+c=0$ and $a^2+b^2+c^2=6$. Find the largest possible value of $|(a-b)(b-c)(c-a)|$ and all triples attaining it.

<details>
<summary>Hint 1</summary>

Order the three numbers. Look at the two gaps between neighbors.

</details>

<details>
<summary>Hint 2</summary>

The sum of the three squared pairwise differences is fixed. Express it in terms of the sum and product of the gaps.

</details>

<details>
<summary>Solution</summary>

Relabel so that $a\le b\le c$. Write $u=b-a$, $v=c-b$, $s=u+v$ and $p=uv$. The expression is $ps$.

Expanding gives $u^2+v^2+(u+v)^2=3(a^2+b^2+c^2)-(a+b+c)^2=18$. Consequently $s^2-p=9$. Since $s^2-4p=(u-v)^2\ge0$, we have $p\le3$ and $s\le2\sqrt3$.

The product is at most $6\sqrt3$. Equality requires $p=3$ and $u=v$, hence $u=v=\sqrt3$. The zero sum then forces $b=0$. All permutations of $(-\sqrt3,0,\sqrt3)$ meet the constraints and give the bound.

</details>

## HA02

A real polynomial $P$ of degree at most five satisfies $P(k)=1/k$ for $k=1,2,3,4,5,6$. Without finding all its coefficients, determine $P(0)$ and $P(7)$. Prove that such a polynomial exists.

<details>
<summary>Hint 1</summary>

Multiply the prescribed values by their inputs. What polynomial now has six known zeros?

</details>

<details>
<summary>Hint 2</summary>

The constant term of $xP(x)-1$ fixes its scaling factor. To recover $P(0)$, look at the linear term.

</details>

<details>
<summary>Solution</summary>

Let $Q(x)=xP(x)-1$. Its degree is at most six and it vanishes at all six indicated integers. Each zero gives a linear factor by polynomial division. As $Q(0)=-1$, the scale is fixed and $Q(x)=-\prod_{k=1}^{6}(1-x/k)$.

Conversely, this product gives a polynomial $Q$ for which $Q(x)+1$ has zero constant term. Dividing it by $x$ gives the required polynomial $P$ of degree at most five.

The coefficient of $x$ in $Q$ comes from choosing a linear term in just one factor. Thus $P(0)=1+1/2+1/3+1/4+1/5+1/6=49/20$. At $x=7$ the six negative factors have absolute values with product $1$, so $Q(7)=-1$ and $P(7)=0$.

</details>

## HA03

Start with any two positive real numbers $a_1,a_2$ and set $a_{n+2}=(1+a_{n+1})/a_n$ for $n\ge1$. Find the smallest possible sum of the first $500$ terms, together with the starting pairs that attain it.

<details>
<summary>Hint 1</summary>

Write out the next five terms before trying to estimate the sum.

</details>

<details>
<summary>Hint 2</summary>

On a full period, sum the recurrence in the form $a_{n+2}=1/a_n+a_{n+1}/a_n$. The product of the five ratios is one.

</details>

<details>
<summary>Solution</summary>

Write $x=a_1$, $y=a_2$. Direct substitution gives $a_3=(1+y)/x$, $a_4=(1+x+y)/(xy)$ and $a_5=(1+x)/y$. Then $a_6=x$ and $a_7=y$. All terms are positive, so the recurrence continues and these five terms repeat.

Put $S=a_1+\cdots+a_5$. Summing over one period gives $S=\sum_{i=1}^5 1/a_i+\sum_{i=1}^5 a_{i+1}/a_i$. The first sum is at least $25/S$, since in the product $S\sum 1/a_i$ each pair $a_i/a_j+a_j/a_i$ contributes at least two by $(a_i-a_j)^2\ge0$.

The five ratios have product one and hence sum at least five. Indeed, if two positive factors $u<1<v$ occur, replacing them by $1,uv$ preserves their product and decreases the sum by $(1-u)(v-1)$. Repetition ends with all factors one.

Thus $(S/5)^2-S/5-1\ge0$, so $S/5\ge(1+\sqrt5)/2$. Equality requires all five terms equal. Taking $x=y=(1+\sqrt5)/2$ gives that constant sequence. The minimum is $250(1+\sqrt5)$.

</details>

## HA04

Find every function $f$ from the reals to the reals such that $f(x+f(y))=f(x)+y$ for all real $x,y$, and $f$ is bounded below on the nonnegative reals.

<details>
<summary>Hint 1</summary>

The equation gives surjectivity before you know $f(0)$.

</details>

<details>
<summary>Hint 2</summary>

Find an input mapping to zero. Once the function is additive, apply the lower bound to every positive integer multiple of a fixed nonnegative input.

</details>

<details>
<summary>Solution</summary>

Setting $x=0$ shows $f(f(y))=f(0)+y$. Thus every real number is a value of $f$. Take $t$ with $f(t)=0$. Substituting $y=t$ gives $f(x)=f(x)+t$, so $t=0$ and $f(0)=0$.

We now have $f(f(y))=y$. Replacing $y$ by $f(z)$ in the original equation gives $f(x+z)=f(x)+f(z)$. If $x\ge0$ and $f(x)<0$, then $f(nx)=nf(x)$ for positive integers $n$ would contradict the lower bound. Hence $f$ is nondecreasing, since $f(v)-f(u)=f(v-u)\ge0$ whenever $v\ge u$.

If $f(x)>x$, applying $f$ gives $x\ge f(x)$, a contradiction. The case $f(x)<x$ similarly gives $x\le f(x)$. Thus $f(x)=x$ for every real $x$, and this function satisfies both requirements.

</details>

## HA05

For an integer $n\ge3$, let $x_1,\ldots,x_n$ lie in $[0,1]$ with sum $n/3$. Determine the largest possible value of $\sum_{i=1}^n x_i^3$ and all equality cases.

<details>
<summary>Hint 1</summary>

If two entries lie strictly inside the interval, move some weight from the smaller to the larger.

</details>

<details>
<summary>Hint 2</summary>

Take the largest permitted step. Show that the sum of cubes strictly increases and that the number of interior entries decreases.

</details>

<details>
<summary>Solution</summary>

Suppose $0<a\le b<1$ are two entries. Put $t=\min(a,1-b)>0$. The new entries $a-t,b+t$ stay in the interval and preserve the sum. The increase in the sum of cubes is $3t(b^2-a^2)+3t^2(a+b)>0$.

At least one new entry is an endpoint. Each move therefore reduces the number of interior entries, so the process ends with at most one such entry.

Write $n=3q+r$ with $r$ equal to $0,1$ or $2$. At the end the sum forces exactly $q$ entries equal to one, one additional entry $r/3$ if $r>0$, and zeros elsewhere. Each such arrangement is feasible and gives $q+(r/3)^3$. Every other arrangement admits a strict improvement and eventually reaches this value, so these are all maximizers.

</details>

## HA06

A nonconstant real polynomial $P$ has leading coefficient one, splits completely into real linear factors and satisfies $P(x^2)=P(x)P(-x)$ for every real $x$. Classify all such polynomials.

<details>
<summary>Hint 1</summary>

Follow a root under repeated squaring. A polynomial has only finitely many distinct roots.

</details>

<details>
<summary>Hint 2</summary>

At $x=1$, compare the multiplicity of the zero on each side, allowing multiplicity zero.

</details>

<details>
<summary>Solution</summary>

If $r$ is a root then $r^2$ is also a root. When $0<|r|<1$ the positive powers obtained after the first squaring decrease strictly. When $|r|>1$ they increase strictly. Either case would give infinitely many roots, so every root belongs to $\{-1,0,1\}$.

Write $P(x)=x^a(x-1)^b(x+1)^c$ with nonnegative integer exponents. At $x=1$ the left side has multiplicity $b$ because $x^2-1=(x-1)(x+1)$ and the other factors are nonzero there. The right side has multiplicity $b+c$, so $c=0$.

If $d=a+b$, the leading coefficients of the two sides are $1$ and $(-1)^d$. Hence $d$ is even. Conversely, for any $a,b\ge0$ with $a+b$ positive and even, $P(x)=x^a(x-1)^b$ gives $P(x)P(-x)=x^{2a}(x^2-1)^b=P(x^2)$.

</details>

## HA07

Positive real numbers $x,y,z$ satisfy $xyz=1$. Find the maximum of $x/(1+x+xy)^2+y/(1+y+yz)^2+z/(1+z+zx)^2$ and all equality cases.

<details>
<summary>Hint 1</summary>

The three denominators before squaring look different. Multiply the second by $x$ and the third by $xy$.

</details>

<details>
<summary>Hint 2</summary>

Normalize $1,x,xy$ so that their sum becomes one. Recognize the three terms as products of pairs.

</details>

<details>
<summary>Solution</summary>

Put $D=1+x+xy$. Because $xyz=1$, we have $x(1+y+yz)=D$ and $xy(1+z+zx)=D$. Thus $a=1/D$, $b=x/D$ and $c=xy/D$ are the reciprocals of the three unsquared denominators and $a+b+c=1$.

Moreover $x=b/a$, $y=c/b$ and $z=a/c$. The expression is therefore $ab+bc+ca$. Subtracting three times this expression from $(a+b+c)^2$ gives $((a-b)^2+(b-c)^2+(c-a)^2)/2\ge0$. The maximum is $1/3$, reached exactly when $a=b=c$, or equivalently $x=y=z=1$.

</details>

## HA08

For real $x,y,z$ with $x+y+z=12$, minimize $\sqrt{x^2+4}+\sqrt{y^2+9}+\sqrt{z^2+16}$. Then find the exact minimum when the entries must be integers. Give all equality cases in both problems.

<details>
<summary>Hint 1</summary>

Compare $\sqrt{u^2+a^2}$ with $(4u+3a)/5$ by squaring. Where is the gap smallest?

</details>

<details>
<summary>Hint 2</summary>

Subtract $4u/5$ from each radical separately. Find which integer minimizes each adjusted term before imposing the sum constraint.

</details>

<details>
<summary>Solution</summary>

Since $25(u^2+a^2)-(4u+3a)^2=(3u-4a)^2$, we have $\sqrt{u^2+a^2}\ge(4u+3a)/5$ for $a>0$, with equality exactly at $u=4a/3$. Adding for $a=2,3,4$ gives the minimum $(48+27)/5=15$, attained only at $(8/3,4,16/3)$.

Put $h_a(u)=\sqrt{u^2+a^2}-4u/5$. The sum of these three adjusted terms differs from our target by a fixed amount. The ratio $u/\sqrt{u^2+a^2}$ is strictly increasing, as seen by squaring on the positive half-line and using odd symmetry. It equals $4/5$ at $u=4a/3$.

For $v>u$, the slope of the chord of the radical function from $u$ to $v$ is $(u+v)/(\sqrt{u^2+a^2}+\sqrt{v^2+a^2})$ by rationalization. This is a weighted average of the two endpoint ratios, with the radicals as positive weights. Thus $h_a$ decreases up to $4a/3$ and increases thereafter.

For $a=2$ the integer candidates are 2 and 3. Since $\sqrt{13}-\sqrt8=5/(\sqrt{13}+\sqrt8)<4/5$ by $\sqrt{13}>3.6$ and $\sqrt8>2.8$, the better choice is 3. For $a=3$ the unique choice is 4.

For $a=4$ compare 5 and 6. We have $\sqrt{52}-\sqrt{41}=11/(\sqrt{52}+\sqrt{41})>4/5$ because $\sqrt{52}<7.25$ and $\sqrt{41}<6.5$. Thus 5 is better. These three separate minimizers already sum to 12, so the unique integer optimizer is $(3,4,5)$ and its value is $\sqrt{13}+5+\sqrt{41}$.

</details>

## HA09

Let $P$ be a polynomial with integer coefficients. Start at an integer $a_0$ and set $a_{j+1}=P(a_j)$. Suppose $a_m=a_0$ for some positive integer $m$. Prove that $a_2=a_0$. Then give a polynomial of degree at least two for which $a_1\ne a_0$ but $a_2=a_0$.

<details>
<summary>Hint 1</summary>

Factor $P(u)-P(v)$ for integers $u,v$. Apply the resulting divisibility to consecutive differences.

</details>

<details>
<summary>Hint 2</summary>

A cycle makes the absolute differences equal. Imagine walking on a line with a fixed step length. What must happen at a turn?

</details>

<details>
<summary>Solution</summary>

Periodicity gives $a_{j+m}=a_j$ for every $j\ge0$. If two consecutive entries are equal, all later entries are equal, and periodicity makes the sequence constant.

Otherwise, $u-v$ divides $P(u)-P(v)$ for any distinct integers $u,v$, by factoring the difference of equal powers term by term. Thus each positive integer $|a_{j+1}-a_j|$ divides the next. Going around the period shows that all are equal.

The signed differences sum to zero over a period, so there are both positive and negative signs. At a change of sign we get $a_{j+2}=a_j$, since the lengths are equal. Applying $P$ repeatedly gives $a_{k+2}=a_k$ for every $k\ge j$. Taking $k$ a multiple of $m$ yields $a_2=a_0$.

The polynomial $P(x)=(x-1)^2$ interchanges $0$ and $1$, so period two really occurs.

</details>

## HA10

For positive $x,y,z$ with $x+y+z=1$, set $D=\max(x,y,z)-\min(x,y,z)$. Find the largest constant $K$ for which $(x-y)^2/(x+y)+(y-z)^2/(y+z)+(z-x)^2/(z+x)\ge KD^2$ always holds. Determine when there is equality.

<details>
<summary>Hint 1</summary>

Order the numbers. Keep the term involving both extremes and combine the other two terms.

</details>

<details>
<summary>Hint 2</summary>

For $p,q>0$, the difference between $u^2/p+v^2/q$ and $(u+v)^2/(p+q)$ is a square divided by a positive number. For sharpness, try making two variables equal and small.

</details>

<details>
<summary>Solution</summary>

By symmetry suppose $x\ge y\ge z$. Then $D=x-z$. The identity $u^2/p+v^2/q-(u+v)^2/(p+q)=(qu-pv)^2/(pq(p+q))$ applies to $u=x-y$, $v=y-z$, $p=x+y$, $q=y+z$.

The first two terms are therefore at least $D^2/(1+y)$. The last is $D^2/(1-y)$, giving a total of at least $2D^2/(1-y^2)$. This exceeds $2D^2$ if $D>0$, because $0<y<1$. When $D=0$ all three variables equal $1/3$ and equality holds.

Take $y=z=t$ and $x=1-2t$ with $0<t<1/3$. The ratio of the left side to $D^2$ is $2/(1-t)$, which approaches two as $t$ tends to zero. Every larger constant therefore fails, and $K=2$.

</details>

## HA11

Determine all real polynomials $P$ satisfying $P(x)^2-P(x-1)P(x+1)=2P(x)$ for every real number $x$.

<details>
<summary>Hint 1</summary>

The highest two powers in the difference cancel. Find the first coefficient that survives without expanding the whole product.

</details>

<details>
<summary>Hint 2</summary>

Put $U=P(x+1)-P(x)$ and $V=P(x)-P(x-1)$. Express the left side using $UV$ and the second difference $U-V$.

</details>

<details>
<summary>Solution</summary>

A constant solution must be zero. If $P$ has degree one with slope $a\ne0$, the left side is $a^2$, so it cannot equal $2P(x)$.

Let its degree now be $d\ge2$ with leading coefficient $a$. Both $U=P(x+1)-P(x)$ and $V=P(x)-P(x-1)$ have leading term $ad x^{d-1}$. Since $V=U(x-1)$, their difference has leading term $ad(d-1)x^{d-2}$ by the binomial expansion.

The left side is $UV-P(x)(U-V)$, with leading term $a^2d x^{2d-2}$. Matching degrees gives $2d-2=d$, hence $d=2$. Matching coefficients yields $2a^2=2a$, so $a=1$.

Write $P(x)=t^2+c$ with $t=x-h$. The left side equals $(t^2+c)^2-(t^2+1+c)^2+4t^2=2t^2-2c-1$. Equality with $2t^2+2c$ is equivalent to $c=-1/4$. Thus the zero polynomial and every $P(x)=(x-h)^2-1/4$ with real $h$ work.

</details>

## HA12

Classify all functions $f$ from the reals to the reals satisfying $f(xf(x)+f(y))=f(x)^2+y$ for every real $x,y$. No regularity is assumed.

<details>
<summary>Hint 1</summary>

First set $x=0$. Use the range of the resulting expression to find an input where $f$ vanishes.

</details>

<details>
<summary>Hint 2</summary>

When you know that $f$ is its own inverse, replace $x$ by $f(x)$ in the original equation. The argument on the left does not change.

</details>

<details>
<summary>Solution</summary>

At $x=0$ the equation gives $f(f(y))=f(0)^2+y$, so $f$ is onto. Choose $a$ with $f(a)=0$. Setting $x=a$ now gives $f(f(y))=y$, hence $f(0)=0$.

Replacing $x$ by $f(x)$ leaves $xf(x)$ unchanged. Comparing the right sides gives $f(x)^2=x^2$. Substituting $y=f(t)$ also gives $f(t+xf(x))=f(t)+x^2$.

Put $s=f(1)$, so $s^2=1$. Taking $x=1$ in the translation identity gives $f(t+s)=f(t)+1$. Squaring and using $f(u)^2=u^2$ at both inputs yields $(t+s)^2=t^2+2f(t)+1$. Hence $f(t)=st$ for every $t$.

For either $s=1$ or $s=-1$, the map $f(t)=st$ gives $f(xf(x)+f(y))=s^2(x^2+y)=x^2+y=f(x)^2+y$. Both choices work.

</details>

## HA13

A sequence of real numbers starts with $a_0=2$ and a rational value $a_1$. It satisfies $a_{n+2}=a_1a_{n+1}-a_n$ for $n\ge0$. Determine every $a_1$ for which the sequence is periodic from the start and find each least positive period.

<details>
<summary>Hint 1</summary>

Replace $a_1$ by a variable. What is the leading coefficient of the polynomial giving $a_n$ for $n\ge1$?

</details>

<details>
<summary>Hint 2</summary>

If $a_m=2$, a rational root of a monic polynomial with integer coefficients appears. Then use a term of largest absolute value in the recurrence.

</details>

<details>
<summary>Solution</summary>

Define $P_0(x)=2$, $P_1(x)=x$ and $P_{n+2}(x)=xP_{n+1}(x)-P_n(x)$. By induction $P_n$ has integer coefficients and for $n\ge1$ is monic of degree $n$. Also $a_n=P_n(a_1)$.

If the period is $m$, then $a_1$ is a root of $P_m(x)-2$. Writing $a_1=p/q$ in lowest terms with $q>0$ and multiplying the polynomial equation by $q^m$ shows that $q$ divides $p^m$. Thus $q=1$.

In a periodic sequence choose $j\ge1$ with $|a_j|=M$ maximal. Since $M\ge2$, the relation $a_1a_j=a_{j-1}+a_{j+1}$ implies $|a_1|\le2$.

Substitution gives the following repeating blocks, with the first two entries recurring just beyond each block. For $a_1=2$ the block is $(2)$. For $a_1=-2$ it is $(2,-2)$. For $a_1=-1$ it is $(2,-1,-1)$. For $a_1=0$ it is $(2,0,-2,0)$. For $a_1=1$ it is $(2,1,-1,-2,-1,1)$.

The recurrence forces repetition once the initial pair returns. Each displayed block contains $2$ just once, so the respective least periods are $1,2,3,4,6$.

</details>

## HA14

Two triples of positive real numbers have equal sums, equal sums of cubes and equal sums of fifth powers. Prove that the triples coincide up to order. Does the conclusion survive if arbitrary real entries are allowed?

<details>
<summary>Hint 1</summary>

For one triple $a,b,c$ put $s=a+b+c$, $t=ab+bc+ca$ and $u=abc$. The first two given sums determine $st-u$.

</details>

<details>
<summary>Hint 2</summary>

Each entry satisfies a cubic with coefficients $1,-s,t,-u$. Use it to generate higher power sums. What factor multiplies $t$ in the fifth power sum once $st-u$ is fixed?

</details>

<details>
<summary>Solution</summary>

Write $p_j=a^j+b^j+c^j$ and put $D=st-u=(a+b)(b+c)(c+a)$. We have $p_1=s$, $p_2=s^2-2t$ and $p_3=s^3-3D$ by expansion. In particular $s,D$ agree for the two triples.

Every entry is a root of $X^3-sX^2+tX-u$. Multiplying the cubic equation for each root by that root or its square and summing gives $p_4=sp_3-tp_2+up_1$ and $p_5=sp_4-tp_3+up_2$.

Substituting $u=st-D$ yields $p_4=s^4-4sD+2t^2$ and then $p_5=s^5-5s^2D+5tD$. Positivity gives $D>0$, so $p_5$ determines $t$, and then $u$ as well. The factorizations of the same monic cubic give identical roots with multiplicities.

For arbitrary real entries the triples $(1,-1,3)$ and $(2,-2,3)$ have equal sums of every odd power, yet they differ.

</details>

## HA15

Let $a_1<\cdots<a_n$ be real numbers with $n\ge2$, and let $w_1,\ldots,w_n$ be positive real numbers. Prove that $\sum_{j=1}^n\frac{w_j}{x-a_j}=1$ has exactly $n$ real solutions. Locate one in each of $n$ disjoint intervals and determine the sum of their squares in terms of the data.

<details>
<summary>Hint 1</summary>

Between consecutive poles, compare the values at any two points directly. Look separately to the right of the last pole.

</details>

<details>
<summary>Hint 2</summary>

Clear denominators. Only the top three coefficients are needed for the sum of squares.

</details>

<details>
<summary>Solution</summary>

On each interval between poles the sum is continuous and strictly decreasing. Indeed, for $x<y$ in that interval the difference between corresponding terms is $w_j(y-x)/((x-a_j)(y-a_j))>0$. The same argument holds on either outer interval.

From the right of $a_j$ to the left of $a_{j+1}$ the sum goes from arbitrarily large positive to arbitrarily large negative values, so by continuity it equals one exactly once. On $(a_n,\infty)$ it decreases from arbitrarily large values to zero, giving one more solution. To the left of $a_1$ it is negative.

Put $A=\sum a_j$, $W=\sum w_j$ and $B=\sum_{i<j}a_i a_j$. The polynomial $\prod_j(x-a_j)-\sum_j w_j\prod_{k\ne j}(x-a_k)$ is monic of degree $n$ and has all $n$ solutions as roots. Its coefficients of $x^{n-1}$ and $x^{n-2}$ are $-A-W$ and $B+\sum_j w_j(A-a_j)$.

Expanding the product over the roots identifies their sum as $A+W$ and their sum of pairwise products as the second coefficient just computed. Subtract twice the latter from $(A+W)^2$. The required sum of squares is $\sum_j a_j^2+2\sum_j w_j a_j+W^2$.

</details>

## HA16

Let $x,y,z$ be positive real numbers with $xyz=1$. Prove that $1/(1+x)^2+1/(1+y)^2+1/(1+z)^2\ge3/4$ and find every equality case.

<details>
<summary>Hint 1</summary>

The equality candidate suggests measuring the signed distances of the three reciprocals from $1/2$.

</details>

<details>
<summary>Hint 2</summary>

Set $a=(1-x)/(1+x)$, and define $b,c$ similarly. Rewrite the product condition in these variables before expanding the inequality.

</details>

<details>
<summary>Solution</summary>

Put $a=(1-x)/(1+x)$, $b=(1-y)/(1+y)$ and $c=(1-z)/(1+z)$. Each lies strictly between $-1$ and $1$. Because $x=(1-a)/(1+a)$ and similarly for the others, the product condition says $(1-a)(1-b)(1-c)=(1+a)(1+b)(1+c)$. Expansion gives $a+b+c=-abc$.

Since $2/(1+x)=1+a$, four times the left side minus three is $a^2+b^2+c^2+2(a+b+c)=a^2+b^2+c^2-2abc$.

Rearrange this as $(a-bc)^2+b^2(1-c^2)+c^2$. All terms are nonnegative and $1-c^2>0$, so equality forces $c=b=a=0$. This means $x=y=z=1$, which indeed gives equality.

</details>

## HA17

Let $a<b<c<d$ be integers. Prove that $(x-a)(x-b)(x-c)(x-d)+1$ is a product of two positive-degree polynomials with integer coefficients if and only if $a,b,c,d$ are consecutive integers.

<details>
<summary>Hint 1</summary>

At the four given integers, the two factors must have matching values. How large can the degree of their difference be?

</details>

<details>
<summary>Hint 2</summary>

Once you have a square, the quadratic inside takes the values $1$ and $-1$ twice each. Compare points where it takes equal values.

</details>

<details>
<summary>Solution</summary>

Suppose the factors are $U,V$. At each of $a,b,c,d$ their integer values multiply to one, so they agree. Since $U-V$ has degree at most three and has four distinct zeros, $U=V$. We may change both signs to make their common quadratic $Q$ monic.

Each of $1,-1$ occurs at most twice among the four values of $Q$, hence exactly twice. The two pairs giving equal values have the same sum of inputs, since the linear coefficient of $Q(x)-1$ equals that of $Q(x)+1$. The only possible pairing is $a+d=b+c$, as pairing $a$ with $b$ or $c$ gives a strictly smaller sum than the remaining pair.

Now $Q(x)-Q(b)=(x-b)(x-c)$. Evaluating at $a$ gives $2=(b-a)(c-a)$, since the difference of the two values is positive. Thus $b-a=1$, $c-a=2$, and $a+d=b+c$ gives $d=a+3$.

Conversely, in the consecutive case set $T=(x-a)(x-d)$. Then $(x-b)(x-c)=T+2$, so the given polynomial is $T(T+2)+1=(T+1)^2$.

</details>

## HA18

Let $n\ge2$ be an integer and $c$ a real number. Classify all nonnegative real lists $x_1,\ldots,x_n$ satisfying $x_{i+1}=c-x_i^2$ for every $i$, with $x_{n+1}=x_1$. Specify exactly when nonconstant lists exist.

<details>
<summary>Hint 1</summary>

Compare two entries and then compare their successors. What happens after two steps?

</details>

<details>
<summary>Hint 2</summary>

Choose the smallest entry. Its successor must be the largest. What must follow the largest?

</details>

<details>
<summary>Solution</summary>

All entries are nonnegative, so $c=x_{i+1}+x_i^2\ge0$. Constant lists have value $r$ with $r^2+r=c$. For every $c\ge0$ exactly one nonnegative value works, namely $(\sqrt{1+4c}-1)/2$.

For a nonconstant list let $u<v$ be its minimum and maximum. The function $c-t^2$ is strictly decreasing on the nonnegative reals. As the successors run through the same list, the successor of $u$ is $v$ and the successor of $v$ is $u$. Starting at a minimum therefore forces alternation, possible only for even $n$.

Subtracting the two recurrence equations gives $v-u=v^2-u^2$, so $u+v=1$. It follows that $c=u^2+1-u=3/4+(u-1/2)^2$. Since $0\le u<1/2$, the range is $3/4<c\le1$.

Conversely in that range take $u=1/2-\sqrt{c-3/4}$ and $v=1-u$. Both are nonnegative and distinct. We have $u^2+v=v^2+u=c$, so either alternating order works for every even $n$.

</details>

## HA19

Let $n\ge5$ and let $x_1,\ldots,x_n$ be nonnegative reals with sum one. Put $x_{n+1}=x_1$. Determine the largest possible value of $Q=\sum_{i=1}^n x_i x_{i+1}$ and classify all maximizing lists.

<details>
<summary>Hint 1</summary>

Think of the entries as masses on a circle. Moving mass between two nonadjacent positions changes $Q$ linearly.

</details>

<details>
<summary>Hint 2</summary>

First reduce to at most two occupied positions. For equality, consider a tiny transfer between any two positive positions, even if they are adjacent.

</details>

<details>
<summary>Solution</summary>

Write $s_i=x_{i-1}+x_{i+1}$ with indices interpreted cyclically. If nonadjacent positions $i,j$ both have positive mass and $s_i\le s_j$, transfer all of $x_i$ to $j$. This changes $Q$ by $x_i(s_j-s_i)\ge0$ because there is no product $x_i x_j$.

Each transfer eliminates one occupied position. Eventually every two occupied positions are adjacent, leaving at most two because $n\ge5$. For two adjacent masses summing to one their product is at most $1/4$ by the square of their difference. A single mass gives zero. Thus $Q\le1/4$, attained by two adjacent halves.

For any maximizer, all positive positions have the same $s_i$. Indeed, if $s_i<s_j$ for two such positions, transferring a sufficiently small $\epsilon>0$ from $i$ to $j$ increases $Q$ by $\epsilon(s_j-s_i)$ if nonadjacent, or by $\epsilon(s_j-s_i)-\epsilon^2$ if adjacent. The common value equals $\sum x_i s_i=2Q=1/2$.

Take adjacent positive entries $x_i,x_{i+1}$, which exist since $Q>0$. Then $x_{i-1}+x_{i+1}=x_i+x_{i+2}=1/2$, exhausting the mass. If both outer entries were positive, $s_{i-1}=x_i$ would be less than $1/2$, since $x_{i-2}=0$ and $x_{i+2}>0$. Thus at least one outer entry vanishes.

All maximizers therefore have three consecutive positions with masses $t,1/2,1/2-t$ and all others zero, where $0\le t\le1/2$. Every such list gives $Q=1/4$.

</details>

## HA20

Find every function $f$ from $[0,1]$ to $[0,1]$ satisfying $f(x)f(y)+f(1-xy)=1$ for all $x,y$ in the interval.

<details>
<summary>Hint 1</summary>

Use $y=0$ and $y=1$ to separate the constant and nonconstant cases.

</details>

<details>
<summary>Hint 2</summary>

For $a+b\le1$ with positive sum, compare the values at $a/(a+b)$ and $b/(a+b)$. Can you obtain additivity without assuming continuity?

</details>

<details>
<summary>Solution</summary>

A constant value $t$ must satisfy $t^2+t=1$. Only $(\sqrt5-1)/2$ lies in the interval and it works.

Suppose $f$ is nonconstant. At $y=0$ we have $f(x)f(0)+f(1)=1$ for every $x$, forcing $f(0)=0$ and $f(1)=1$. Taking $y=1$ gives $f(t)+f(1-t)=1$. Comparing this at $t=xy$ with the original equation yields $f(xy)=f(x)f(y)$.

Let $s=a+b\le1$ for nonnegative $a,b$. If $s>0$, then $f(a)+f(b)=f(s)(f(a/s)+f(b/s))=f(s)$. This also holds at $s=0$. Since all values are nonnegative, $f$ is nondecreasing by writing a larger input as a smaller one plus their difference.

Adding $n$ copies of $1/n$ gives $f(1/n)=1/n$, so $f(m/n)=m/n$ whenever $0\le m\le n$. For every $x<1$ and every positive integer $n$, the consecutive multiples of $1/n$ bracketing $x$ also bracket $f(x)$. Thus $|f(x)-x|\le1/n$ for all $n$, giving $f(x)=x$. This holds at one too, and the identity satisfies the equation.

</details>

## HA21

Let $x_1=\sqrt2$ and $x_{n+1}=x_n+1/x_n$ for $n\ge1$. Set $H_0=0$ and $H_m=1+1/2+\cdots+1/m$ for $m\ge1$. Prove that $0\le2n+H_{n-1}/2-x_n^2<1/4$ for every positive integer $n$, yet $x_n^2-2n$ is unbounded.

<details>
<summary>Hint 1</summary>

Square the recurrence and sum it. First obtain a rough lower bound on $x_n^2$ and feed it back into the sum.

</details>

<details>
<summary>Hint 2</summary>

Bound each error $1/(2k)-1/x_k^2$ by a multiple of $H_{k-1}/(k(k-1))$ for $k\ge2$. Expand the harmonic number and reverse the two finite sums.

</details>

<details>
<summary>Solution</summary>

All terms are positive. Set $u_k=x_k^2$. We have $u_{k+1}=u_k+2+1/u_k$, hence $u_n=2n+\sum_{k=1}^{n-1}1/u_k$. In particular $u_k\ge2k$, giving $u_n-2n\le H_{n-1}/2$.

The claimed error equals $\sum_{k=1}^{n-1}(1/(2k)-1/u_k)$. The first summand is zero when present. For $k\ge2$ we have $0\le(u_k-2k)/(2ku_k)\le H_{k-1}/(8k^2)$ by the bounds just proved.

For $N\ge2$, the sum $\sum_{k=2}^N H_{k-1}/(k(k-1))$ equals $\sum_{j=1}^{N-1}(1/j)\sum_{k=j+1}^N(1/(k-1)-1/k)$. This is less than $\sum_{j=1}^{N-1}1/j^2$, which is less than two because for $j\ge2$ we have $1/j^2<1/(j-1)-1/j$. Thus the total error is less than $2/8=1/4$, with empty sums giving zero.

Finally, the terms of $H_m$ from $2^{r-1}+1$ to $2^r$ contribute at least $1/2$ for each positive integer $r$. Therefore $H_m$ is unbounded, and $u_n-2n\ge H_{n-1}/2-1/4$ proves the last assertion.

</details>

## HA22

For nonnegative reals $a,b,c$ with $a+b+c=1$, find the maximum of $a^2b+b^2c+c^2a$ and all ordered triples giving it.

<details>
<summary>Hint 1</summary>

Cyclic rotation preserves the expression, but swapping two entries need not. Rotate a smallest entry into the last position.

</details>

<details>
<summary>Hint 2</summary>

Subtract the smallest entry from all three. Show that after expansion only one term remembers the order of the two remaining gaps.

</details>

<details>
<summary>Solution</summary>

After a cyclic rotation write $c=t$, $a=p+t$, $b=q+t$ with $p,q,t\ge0$. Set $s=p+q$, so $s+3t=1$. Expansion gives $a^2b+b^2c+c^2a=p^2q+ts^2+3t^2s+3t^3$.

For the first term we have $4(p+q)^3-27p^2q=(p-2q)^2(4p+q)\ge0$. Consequently the difference between $4/27$ and the given expression is at least $4(s+3t)^3/27-4s^3/27-ts^2-3t^2s-3t^3=ts^2/3+t^2s+t^3$.

Equality requires $t=0$ and $p=2q$. Thus $(a,b,c)$ is a cyclic rotation of $(2/3,1/3,0)$. Each of these three ordered triples gives $4/27$, proving maximality.

</details>

## HA23

Let $f$ be a nondecreasing function from the positive integers to the positive reals. Suppose $f(mn)=f(m)f(n)$ for all positive integers $m,n$ and $f(2)+f(3)=13$. Determine $f$ without assuming it takes integer values.

<details>
<summary>Hint 1</summary>

Decide which side of $n^2$ the value $f(n)$ can lie on, depending on whether $f(2)$ is at least four or at most four.

</details>

<details>
<summary>Hint 2</summary>

For a large positive integer $r$, trap $n^r$ between consecutive powers of two. A fixed factor of four in a bound for $(f(n)/n^2)^r$ is harmless.

</details>

<details>
<summary>Solution</summary>

Multiplicativity and positivity give $f(1)=1$. Fix $n\ge2$. For every integer $r\ge1$ choose $k$ so that $2^k\le n^r<2^{k+1}$. Monotonicity and multiplicativity yield $f(2)^k\le f(n)^r\le f(2)^{k+1}$.

If $f(2)\ge4$, then $f(n)^r\ge4^k>n^{2r}/4$. This forces $f(n)\ge n^2$, since otherwise $(n^2/f(n))^r$ would be unbounded. Indeed, for $h>0$ the binomial expansion gives $(1+h)^r\ge1+rh$.

Likewise if $f(2)\le4$, then $f(n)^r\le4^{k+1}\le4n^{2r}$ forces $f(n)\le n^2$.

Thus $f(2)>4$ would give $f(3)\ge9$ and a sum above 13. Similarly $f(2)<4$ would give a sum below 13. So $f(2)=4$ and both bounds hold for every $n$. The function $f(n)=n^2$ meets all three requirements.

</details>

## HA24

Define $F(x)=x^2+1$. Classify all real polynomials $P$ such that $P(F(x))=F(P(x))$ for all real $x$.

<details>
<summary>Hint 1</summary>

Compare the equations at $x$ and $-x$. If $P$ is odd, follow the forward orbit of zero.

</details>

<details>
<summary>Hint 2</summary>

If $P$ is even, write $P(x)=Q(x^2+1)$. Show that $Q$ satisfies the same condition.

</details>

<details>
<summary>Solution</summary>

A real constant $c$ cannot satisfy $c=c^2+1$, since $(c-1/2)^2+3/4>0$. For a nonconstant solution we have $P(x)^2=P(-x)^2$. Thus $(P(x)-P(-x))(P(x)+P(-x))$ is the zero polynomial. A product of nonzero polynomials has nonzero leading coefficient, so one factor vanishes identically. Consequently $P$ is either odd or even.

An odd solution fixes zero. Whenever $P(t)=t$, commutation gives $P(F(t))=F(t)$. Iterating $F$ from zero produces infinitely many distinct fixed points of $P$, since $F(t)-t=(t-1/2)^2+3/4>0$. Therefore $P(x)-x$ is identically zero.

For an even solution write $P(x)=R(x^2)=Q(F(x))$ with $Q(t)=R(t-1)$. Substitution gives $Q(F(y))=F(Q(y))$ for every $y$ of the form $F(x)$. These are infinitely many values, so the identity holds for all real $y$. The degree of $Q$ is half the degree of $P$.

Repeated reduction must terminate at an odd solution, the identity. Reversing the steps shows that every solution is a finite iterate of $F$, including the identity as the zeroth iterate. All such iterates commute with $F$.

</details>

## HA25

Fix a nonnegative integer $c$. Starting with arbitrary positive integers $u_1,u_2$, define $u_{n+2}=(u_{n+1}^2+c u_{n+1}+1)/u_n$ for $n\ge1$. Find the smallest integer $L\ge2$ such that whenever the first $L$ terms are integers, every term is an integer. Find the analogous minimum if an integer block of length $L$ is known to begin at some index greater than one.

<details>
<summary>Hint 1</summary>

Find a constant $K$ for which the same sequence satisfies $u_{n+2}+u_n+c=K u_{n+1}$.

</details>

<details>
<summary>Hint 2</summary>

Write $K$ symmetrically using two neighboring terms. Four consecutive integers force $K$ times each middle term to be integral. What can divide both middle terms?

</details>

<details>
<summary>Solution</summary>

All terms are positive. Define $K(x,y)=(x^2+y^2+c(x+y)+1)/(xy)$. For three consecutive terms $x,y,z$ the relation $xz=y^2+cy+1$ gives $K(x,y)=(x+z+c)/y=K(y,z)$. Thus there is a single constant $K$ throughout the sequence, with $u_n+u_{n+2}+c=K u_{n+1}$.

Suppose four consecutive terms $x,y,z,w$ are integers. Then $Ky=x+z+c$ and $Kz=y+w+c$ are integers. Any common divisor of $y,z$ divides $xz-y^2-cy=1$. Since $K$ is rational, its reduced denominator must divide both $y$ and $z$, so $K$ is integral. The linear relation gives integers in both directions from the given block.

To see why three terms do not suffice, take $u_1=1$, $u_2=c+3$. The third term is integral and leaves remainder one upon division by $c+3$. Thus $u_3^2+c u_3+1$ leaves remainder $c+2$ and $u_4$ is nonintegral.

Now suppose three consecutive integer terms $x,y,z$ occur starting at an index greater than one. If $K$ is nonintegral, write $K=p/q$ in lowest terms with $q>1$. Every prime dividing $q$ divides $y$ because $Ky=x+z+c$. None divides $x$, since any common divisor of $x,y$ divides $xz-y^2-cy=1$. The preceding term, found by the linear relation, then has a denominator divisible by that prime. We detail why such a denominator can never disappear on moving farther backward.

Choose such a prime $r$. For a nonzero rational $v$, let $e(v)$ be the exponent of $r$ in its numerator minus that in its denominator in lowest terms. Products add exponents. In a sum, if a single summand has strictly smallest exponent, the sum has that exponent, by factoring out the smallest power of $r$. Zero summands may be omitted.

For this block we have $e(x)=0$ and $e(y)\ge0$. The preceding term $Kx-y-c$ has exponent $e(K)<0$. At each earlier step multiplication of the current term by $K$ lowers its exponent further, while the subtracted terms have larger exponents. Thus all terms preceding the block have negative exponents, contradicting the integrality of $u_1$. Consequently three consecutive terms starting after the first suffice.

Two do not suffice even then, as $u_2,u_3$ in the counterexample show. The minimum is four for a block at the start and three for a block beginning at any index greater than one.

</details>

## HA26

A real function $f$ satisfies $f(x+y)+f(x-y)=2f(x)$ for all real $x,y$. In addition, $f(t)f(1/t)=f(1)^2$ for every nonzero real $t$, and $f(1)\ne0$. Determine all such functions without imposing a continuity assumption.

<details>
<summary>Hint 1</summary>

Remove the constant $f(0)$ to turn the midpoint condition into additivity. Compare the reciprocal identities at $t$ and $-t$.

</details>

<details>
<summary>Hint 2</summary>

For a normalized additive map $h$ preserving reciprocals, recover squares from $1/x+1/(1-x)$. Why must positivity follow?

</details>

<details>
<summary>Solution</summary>

Set $c=f(0)$ and $g(x)=f(x)-c$. In the first equation take $y=x$ to get $g(2x)=2g(x)$. Taking $x=(u+v)/2$ and $y=(u-v)/2$ now gives $g(u)+g(v)=g(u+v)$. In particular $g$ is odd.

Subtract the reciprocal equations at $t$ and $-t$. We obtain $2c(g(t)+g(1/t))=0$. If $c\ne0$, taking $t=1$ gives $g(1)=0$. Since $g(1/t)=-g(t)$, the reciprocal equation reduces to $c^2-g(t)^2=c^2$. Hence $f$ is the nonzero constant $c$.

If $c=0$, put $h(x)=f(x)/f(1)$. Then $h$ is additive, $h(1)=1$, and $h(1/t)=1/h(t)$ for $t\ne0$. For $x$ distinct from zero and one, apply $h$ to $1/(x(1-x))=1/x+1/(1-x)$. This gives $1/h(x-x^2)=1/(h(x)(1-h(x)))$. All denominators are nonzero by the reciprocal condition. Thus $h(x^2)=h(x)^2$, also true for zero and one.

Every positive real is a square, so $h$ is nonnegative there. Additivity makes it nondecreasing. It fixes all integers and their rational quotients by additivity and $h(1)=1$. If $h(x)\ne x$, a rational number strictly between them would contradict monotonicity. Hence $h(x)=x$.

The answers are all nonzero constant functions and all maps $f(x)=kx$ with $k\ne0$. Direct substitution checks both families.

</details>

## HA27

Let $n\ge2$ be an integer. For real numbers $x_0,\ldots,x_{n+1}$ with $x_0=x_{n+1}=0$, determine the largest $K$ such that $\sum_{j=0}^n (x_{j+1}-x_j)^2\ge K\sum_{j=1}^n x_j^2$ for every choice of entries. Find all equality cases.

<details>
<summary>Hint 1</summary>

Look for a positive list $v_1,\ldots,v_n$ with zero endpoints such that $v_{j-1}+v_{j+1}$ is a constant multiple of $v_j$.

</details>

<details>
<summary>Hint 2</summary>

Take $\theta=\pi/(n+1)$ and $v_j=\sin(j\theta)$. Expand the weighted squares $v_jv_{j+1}(x_j/v_j-x_{j+1}/v_{j+1})^2$ over interior edges only.

</details>

<details>
<summary>Solution</summary>

Write $\theta=\pi/(n+1)$ and $v_j=\sin(j\theta)$ for $0\le j\le n+1$. The endpoints vanish and all interior values are positive. The sine addition formulas give $v_{j-1}+v_{j+1}=2\cos(\theta)v_j$.

Consider $S=\sum_{j=1}^{n-1}v_jv_{j+1}(x_j/v_j-x_{j+1}/v_{j+1})^2$. Its cross terms are $-2\sum_{j=1}^{n-1}x_jx_{j+1}$. The coefficient of each $x_j^2$ is $(v_{j-1}+v_{j+1})/v_j=2\cos(\theta)$, including at $j=1,n$ because the omitted neighbors have value zero.

Expanding the original left side gives the same cross terms and coefficient two on each interior square. It therefore equals $S+(2-2\cos(\theta))\sum_{j=1}^n x_j^2$.

All weights in $S$ are positive, so $S=0$ precisely when the ratios $x_j/v_j$ have one common value. Every list $x_j=t\sin(j\theta)$, with real $t$, gives equality. Taking $t=1$ rules out any larger constant. Thus $K=2-2\cos(\pi/(n+1))$.

</details>

## HA28

For $n\ge3$, positive reals $x_1,\ldots,x_n$ sum to one. Prove that $\prod_{i=1}^n(1-x_i)\ge(1-1/n)^n(n^n\prod_{i=1}^n x_i)^{1/(n-1)}$. Determine all equality cases. Then show that replacing the exponent $1/(n-1)$ by any smaller real number makes the assertion false.

<details>
<summary>Hint 1</summary>

Fix a positive lower bound for all entries so that the ratio of the two products has a minimum. At a nonconstant minimizing list, consider its largest and smallest entries.

</details>

<details>
<summary>Hint 2</summary>

If the extreme entries are $a>b$, put $s=a+b$ and $t=ab$. A small move toward each other increases $t$. Compare $(n-2)t$ with $1-s$, using the other $n-2$ entries.

</details>

<details>
<summary>Solution</summary>

Minimize $R=\prod_i\frac{(1-x_i)^{n-1}}{x_i}$. For a given input list choose $\delta$ equal to its smallest entry. On the closed bounded set of lists with sum one and all entries at least $\delta$, the continuous function $R$ attains a minimum. This set includes the constant list.

Suppose a minimizing list has largest entry $a$ and smallest entry $b$ with $a>b$. Write $s=a+b$, $t=ab$, $d=1-s$. The two corresponding factors of $R$ have product $(d+t)^{n-1}/t$. Since each remaining entry is at least $b$ and $a<1$, we have $d\ge(n-2)b>(n-2)t$.

For a sufficiently small $h>0$, the product ratio at $t+h$ relative to $t$ is $(1+h/(d+t))^{n-1}/(1+h/t)$. Its numerator has linear coefficient $(n-1)/(d+t)<1/t$. The higher powers of $h$, divided by $h$, tend to zero, so this ratio is strictly less than one for all sufficiently small positive $h$.

Replacing $a,b$ by $a-\epsilon,b+\epsilon$ realizes $h=\epsilon(a-b-\epsilon)>0$ as small as desired while respecting the lower bound. This contradicts minimality. Thus the constant list uniquely minimizes $R$. Evaluating there and raising both sides to the power $1/(n-1)$ gives the claimed inequality, with equality only when each entry is $1/n$.

Finally take $x_1=1-(n-1)u$ and the remaining entries equal to $u>0$. As $u$ tends to zero, the left side divided by $u$ tends to $n-1$. With exponent $p<1/(n-1)$ the right side divided by $u$ is a factor tending to the positive number $(1-1/n)^n n^{np}$ times $u^{(n-1)p-1}$, which grows without bound. This disproves every smaller exponent.

</details>

## HA29

Let $0<a_1<\cdots<a_n$ be real, with $n\ge2$. Find the unique real list $x_1,\ldots,x_n$ satisfying $\sum_{j=1}^n\frac{x_j}{a_i+a_j}=1$ for every $1\le i\le n$. Prove that its signs alternate and determine $\sum_{j=1}^n x_j$ without summing the individual formulas.

<details>
<summary>Hint 1</summary>

Replace $a_i$ in the denominator by a variable $t$. What does the system tell you about the zeros of the resulting rational function minus one?

</details>

<details>
<summary>Hint 2</summary>

Clear the common denominator. The numerator has known leading coefficient. Evaluate it at $-a_i$ to isolate a single unknown.

</details>

<details>
<summary>Solution</summary>

Put $D(t)=\prod_{j=1}^n(t+a_j)$ and $D_j(t)=\prod_{k\ne j}(t+a_k)$. For a solution the monic degree $n$ polynomial $D(t)-\sum_j x_j D_j(t)$ vanishes at all $a_i$. Thus it equals $B(t)=\prod_{j=1}^n(t-a_j)$.

At $t=-a_i$ only one term on the left survives, giving $-x_iD_i(-a_i)=B(-a_i)$. Since the $a_j$ are distinct, division is valid. Simplification gives $x_i=2a_i\prod_{j\ne i}\frac{a_i+a_j}{a_i-a_j}$, where each factor of the product is the indicated ratio. Exactly $n-i$ denominators are negative, so $x_i$ has sign $(-1)^{n-i}$.

Conversely, define the entries by these formulas. The polynomial $D-\sum_j x_jD_j-B$ has degree at most $n-1$ because the leading terms cancel. It vanishes at all $-a_i$ by construction, hence is zero. Evaluating at $a_i$ and dividing by $D(a_i)>0$ recovers every equation. This proves existence as well as uniqueness.

Comparing the coefficients of $t^{n-1}$ in $D-\sum_j x_jD_j=B$ yields $\sum a_j-\sum x_j=-\sum a_j$. Therefore $\sum x_j=2\sum a_j$.

</details>

## HA30

Fix an integer $n\ge2$. Among real polynomials $P$ of degree at most $n$ satisfying $|P(x)|\le1$ for every $-1\le x\le1$, find the largest possible value of $P(3)$. Prove that only one polynomial attains the maximum.

<details>
<summary>Hint 1</summary>

Seek a polynomial alternating between $1$ and $-1$ at $n+1$ points of the interval. Use the addition formulas to express $\cos(n\theta)$ in terms of $\cos\theta$.

</details>

<details>
<summary>Hint 2</summary>

For distinct points $t_0>t_1>\cdots>t_n$ in the interval, construct a polynomial of degree $n$ taking value one at $t_i$ and zero at all the other points. What sign does its value at 3 have?

</details>

<details>
<summary>Solution</summary>

Set $T_0(x)=1$, $T_1(x)=x$ and $T_{k+1}(x)=2xT_k(x)-T_{k-1}(x)$. The cosine addition formulas give $T_k(\cos\theta)=\cos(k\theta)$ by induction. Thus $T_n$ has degree $n$ and satisfies the bound on the whole interval.

At the decreasing points $t_i=\cos(i\pi/n)$ for $0\le i\le n$, the values are $T_n(t_i)=(-1)^i$. Let $L_i(x)=\prod_{j\ne i}\frac{x-t_j}{t_i-t_j}$, multiplying one ratio for each $j\ne i$. It equals one at $t_i$ and zero at the other nodes. Therefore $P(x)=\sum_{i=0}^n P(t_i)L_i(x)$, since the difference has degree at most $n$ and vanishes at $n+1$ distinct points.

All numerator factors in $L_i(3)$ are positive and exactly $i$ denominator factors are negative. Thus $P(3)\le\sum_i |L_i(3)|=\sum_i T_n(t_i)L_i(3)=T_n(3)$. Equality requires every $P(t_i)=(-1)^i$, since no weight vanishes. The interpolation identity then forces $P=T_n$.

At $x=3$ the recurrence is $T_{k+1}(3)=6T_k(3)-T_{k-1}(3)$. Both $3+2\sqrt2$ and $3-2\sqrt2$ solve $t^2-6t+1=0$, so the sequence $((3+2\sqrt2)^k+(3-2\sqrt2)^k)/2$ has this recurrence and the initial values $1,3$. The maximum is $((3+2\sqrt2)^n+(3-2\sqrt2)^n)/2$.

</details>

## HA31

For an integer $n\ge4$, let $x_1,\ldots,x_n$ be real numbers with $\sum x_i=0$ and $\sum x_i^2=1$. Find the maximum of $\sum x_i^4$ and classify all maximizing lists.

<details>
<summary>Hint 1</summary>

Hold all but three entries fixed. Their sum $s$ and sum of pairwise products $t$ are then fixed. Express their fourth power sum in terms of $s,t$ and their product $u$.

</details>

<details>
<summary>Hint 2</summary>

Three distinct real roots of a cubic stay real and distinct after a sufficiently small change of its constant term. If the selected triple has sum zero, its fourth power sum stays fixed as the product changes. Use the existence of a fourth entry.

</details>

<details>
<summary>Solution</summary>

The constraints define a nonempty closed bounded set, so a maximum exists. Fix a maximizing list and select entries $a,b,c$. Put $s=a+b+c$, $t=ab+bc+ca$ and $u=abc$. Keeping their sum and sum of squares fixed is equivalent to fixing $s,t$, since $a^2+b^2+c^2=s^2-2t$.

Their fourth power sum is $(s^2-2t)^2-2t^2+4su$, by squaring the sum of squares and using $a^2b^2+b^2c^2+c^2a^2=t^2-2su$.

Suppose the triple has distinct entries. They are the three simple roots of $X^3-sX^2+tX-u$. Surround each by a small disjoint interval on whose endpoints the cubic has opposite signs. A sufficiently small change of $u$ in either direction preserves those endpoint signs. By continuity we still have three distinct real roots, with the same $s,t$.

If $s\ne0$, choose the direction that increases $su$. The new triple improves the fourth power sum, a contradiction. Thus in every maximizing list, every triple of distinct entries sums to zero.

There cannot be four distinct values, since two triples sharing two values would then have different sums. If there are exactly three distinct values, select one of each and let $d$ be any entry outside this triple, possible because $n\ge4$. We have $s=0$. Change $u$ by a small nonzero amount as above. The new triple has unchanged fourth power sum, yet none of its roots equals $d$, since $d$ was a root of the old cubic. This gives a maximizing list with four distinct values, already ruled out.

One common value is impossible under the constraints. Thus there are $k$ copies of $p$ and $n-k$ copies of $q$ for $1\le k<n$. The constraints give $q=-kp/(n-k)$ and $p^2=(n-k)/(kn)$. The fourth power sum becomes $((n-k)^3+k^3)/(n^2 k(n-k))=n/(k(n-k))-3/n$.

Now $k(n-k)-(n-1)=(k-1)(n-k-1)\ge0$, with equality only at $k=1$ or $n-1$. The maximum is $n/(n-1)-3/n$. A list with one entry $\sqrt{(n-1)/n}$ and all others $-1/\sqrt{n(n-1)}$ satisfies both constraints and attains it. Permutation and simultaneous sign reversal give all equality cases.

</details>

## HA32

A list of $n\ge2$ real numbers is erased. You are given the multiset of all sums $x_i+x_j$ with $i<j$, counting repeated sums separately. Determine exactly which integers $n$ guarantee that the original list is uniquely determined up to order.

<details>
<summary>Hint 1</summary>

Raise each known sum to the power $k$ and add. Express the result in terms of the power sums $p_r=\sum_i x_i^r$. Include the diagonal pairs first, then subtract them. When does the coefficient of $p_k$ vanish?

</details>

<details>
<summary>Hint 2</summary>

For the exceptional sizes, divide the subset sums of $1,2,4,\ldots,2^{m-1}$ into two lists according to the parity of the subset size. Encode a list of integers by the sum of monomials whose exponents are its entries. What does squaring that polynomial count?

</details>

<details>
<summary>Solution</summary>

For $k\ge1$ put $p_k=\sum_i x_i^k$ and set $p_0=n$. Let $s_k=\sum_{i<j}(x_i+x_j)^k$, which we can compute from the given multiset. Expand over all ordered pairs and remove the diagonal terms to get $2s_k=(2n-2^k)p_k+\sum_{r=1}^{k-1}\binom{k}{r}p_r p_{k-r}$. Indeed the two extreme binomial terms each give $np_k$, and the diagonal contributes $2^k p_k$.

If $n$ is not a power of two, the coefficient of $p_k$ never vanishes. Starting at $k=1$, the data therefore determine all power sums.

To see why this suffices, suppose two lists have the same power sums. Let $S$ contain all distinct numbers appearing in either list. For $a\in S$ form the polynomial $L_a(t)$ obtained by multiplying $(t-b)/(a-b)$ over $b\in S$ other than $a$, with empty product one. It equals one at $a$ and zero at every other member of $S$. Summing $L_a$ over a list gives the multiplicity of $a$. This sum depends only on its coefficients and the power sums, including $p_0$, so both lists have identical multiplicities.

Now let $n=2^{m-1}$ with $m\ge2$. Form one list from the sums of even-sized subsets of $\{1,2,4,\ldots,2^{m-1}\}$, including the empty sum, and a second from odd-sized subsets. Toggling the element $1$ pairs the two classes, so each has $n$ entries. Only the first contains zero.

Let $A(t)$ and $B(t)$ be the sums of $t^v$ over the respective lists, counting multiplicities. Expanding by the choice of each element gives $A(t)+B(t)=\prod_{j=0}^{m-1}(1+t^{2^j})$ and $A(t)-B(t)=\prod_{j=0}^{m-1}(1-t^{2^j})$.

Multiplying yields $A(t)^2-B(t)^2=A(t^2)-B(t^2)$ by the difference of squares in each factor. But $A(t)^2-A(t^2)$ counts ordered pairs of distinct indices by their sums, since the subtracted terms are exactly the diagonal. The same holds for $B$. Their equality shows that every sum has equal multiplicity in the two lists after dividing the ordered counts by two. Thus recovery fails for every power of two and succeeds for every other $n$.

</details>
