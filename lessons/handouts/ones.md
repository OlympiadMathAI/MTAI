# A number made of ones

[Camp handouts](README.md)

Let $R_n$ be the positive integer written with $n$ ones in base ten. Thus $R_3=111$ and $9R_n=10^n-1$. The challenge is to learn about the divisors of $R_n$ without writing down all its digits.

## N1

A student argues that $9R_n$ is divisible by $27$ whenever $n$ is a multiple of three, so $27$ divides $R_n$. Test both claims. Which divisor of $R_n$ really follows?

<details>
<summary>Hint</summary>

What common factor do you lose when you divide the two sides of a divisibility statement by nine?

</details>

<details>
<summary>Solution</summary>

Since $10\equiv1\pmod3$, the sum $1+10+\cdots+10^{n-1}$ is congruent to $n$ modulo $3$. Hence $3\mid R_n$ if $3\mid n$, so $27\mid9R_n$. Dividing this last assertion by nine gives only $3\mid R_n$. Indeed $R_3=111$ is not divisible by $27$.

</details>

## N2

For positive integers $a,b$, prove that the greatest common divisor of $R_a$ and $R_b$ is itself a string of ones. How many digits does it have?

<details>
<summary>Hint</summary>

Cut the longer string into two pieces so that the right piece is the shorter number.

</details>

<details>
<summary>Solution</summary>

For $a>b$ we have $R_a=10^b R_{a-b}+R_b$. Since $R_b$ ends in $1$, it is coprime to $10^b$. Thus $\gcd(R_a,R_b)=\gcd(R_{a-b},R_b)$. The same subtraction preserves $\gcd(a,b)$ and reduces the sum of the indices. After swaps and subtractions the indices agree at $d=\gcd(a,b)$, giving $\gcd(R_a,R_b)=R_d$.

</details>

## N3

Find exactly which lengths $n$ give a multiple of $37$. Then find the smallest $n>3$, if one exists, for which the only common divisors of $R_n$ and $111$ are $1$ and $3$.

<details>
<summary>Hint</summary>

Compare $R_n$ with $R_3=3\cdot37$. Check whether the second demand can actually be met.

</details>

<details>
<summary>Solution</summary>

By N2, $\gcd(R_n,R_3)=R_{\gcd(n,3)}$, which is $111$ when $3\mid n$ and $1$ otherwise. Thus exactly the multiples of three work for the first question. The greatest common divisor is never $3$, so no length in the second question exists.

</details>

## N4

Prove that for every positive integer $n$, the highest power of three dividing $R_n$ is exactly the highest power of three dividing $n$.

<details>
<summary>Hint</summary>

Compare $R_{3m}$ with $R_m$. To see whether you gain a second factor of three, work modulo nine.

</details>

<details>
<summary>Solution</summary>

The factorization $R_{3m}=R_m(1+10^m+10^{2m})$ adds exactly one factor of three, because $10\equiv1\pmod9$ and the parenthesis is $3$ modulo nine. Write $n=3^a t$ with $3\nmid t$. N1 gives $3\nmid R_t$. Tripling the index $a$ times proves the assertion, including $a=0$.

</details>

## N5

Suppose $n>1$ and $n$ divides $R_n$. Prove that the smallest prime divisor of $n$ must be three. Explain why the converse fails.

<details>
<summary>Hint</summary>

For the smallest prime divisor $p$, compare the first return of powers of $10$ to $1$ modulo $p$ with both $n$ and $p-1$.

</details>

<details>
<summary>Solution</summary>

Let $p$ be that prime. Since $R_n$ ends in one, $p$ is neither $2$ nor $5$. Now $10^n\equiv1\pmod p$. Multiplication by $10$ permutes the nonzero residues modulo $p$. Multiplying all those residues and canceling their product gives $10^{p-1}\equiv1\pmod p$.

The least positive exponent $d$ giving residue $1$ divides both $n$ and $p-1$. Indeed, division of either exponent by $d$ leaves a remainder whose power also gives $1$, so the remainder must be zero. Any prime divisor of $d>1$ would divide $n$ and be smaller than $p$. Thus $d=1$ and $p\mid9$, so $p=3$. Conversely, $n=15$ has smallest prime divisor $3$ but $5\nmid R_{15}$.

</details>

## N6

Return to $37$. Determine every pair of nonnegative integers $a,b$ for which $n=3^a \cdot 37^b$ divides $R_n$. When $a>0$, how many factors of $37$ does $R_n$ contain, counting multiplicity?

<details>
<summary>Hint</summary>

Starting with $R_3$, compare the effects of multiplying the length by $3$ and by $37$. For the second step expand powers of $1+37t$ modulo $37^2$.

</details>

<details>
<summary>Solution</summary>

N4 handles the entire factor $3^a$. When $a=0$ and $b>0$, N3 rules out even one factor of $37$ because $3\nmid n$. The length $1$ works.

Suppose $a>0$. Begin with $R_3=3\cdot37$. At every length $m$ divisible by $3$, we have $X=10^m\equiv1\pmod{37}$. Tripling $m$ multiplies $R_m$ by $1+X+X^2$, congruent to $3$ modulo $37$, so no factor of $37$ is added.

Multiplying $m$ by $37$ multiplies $R_m$ by $1+X+\cdots+X^{36}$. Write $X=1+37t$. Modulo $37^2$ the binomial expansion gives $X^j\equiv1+37tj$. Summing gives $37+37t(36\cdot37/2)\equiv37\pmod{37^2}$. Exactly one factor is added. After $a-1$ triplings and $b$ multiplications by $37$, the exponent is $b+1$. Thus every pair with $a>0$ works, as does $(0,0)$.

</details>
