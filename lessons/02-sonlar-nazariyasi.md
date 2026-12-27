[MTAI lessons](README.md)

# 02 · Remainders of squares

**Problem.** We can write 82 as a sum of two squares because
$82=9^2+1^2$. Can we also write 83 as the sum of the squares of
two integers?

## Idea

Since 83 is odd, one square would have to be even and the other odd.
Can we learn more by dividing each square by 4?

Every integer is either $2k$ or $2k+1$ for some integer $k$. This
includes zero and negative integers. Squaring both forms gives the
following table.

| Integer | Square | Remainder of the square on division by 4 |
| --- | --- | --- |
| Even, $2k$ | $4k^2$ | 0 |
| Odd, $2k+1$ | $4k^2+4k+1=4k(k+1)+1$ | 1 |

## Proof by contradiction

Suppose that $x^2+y^2=83$ for some integers $x$ and $y$. Write
$x^2=4m+r$ and $y^2=4n+s$, where $m$ and $n$ are integers and $r$
and $s$ are the remainders. Then

$$
x^2+y^2=4(m+n)+(r+s).
$$

The table shows that each remainder is either 0 or 1. Their sum
can only be 0, 1, or 2. Each is less than 4, so this sum is itself
the remainder when we divide $x^2+y^2$ by 4.

But $83=4\cdot 20+3$, which gives a remainder of 3. The same number
cannot have two different remainders on division by 4. This
contradiction proves that **83 cannot be a sum of two integer squares**.

**Common mistake.** A remainder of 0, 1, or 2 does not guarantee a
solution. For instance, 6 leaves a remainder of 2 when divided by 4.
Both squares would have to be at most 6 because squares are nonnegative. The only choices
are 0, 1, and 4. No two of them add up to 6, even if we use the same
square twice.

## Practice

**Exercise 1.** Prove that the equation $x^2-y^2=58$ has no integer
solutions.

<details>
<summary>Hint for exercise 1</summary>

Subtract the possible remainders of the two squares. What happens
when the subtraction gives $-1$? Try writing $-1$ as a multiple of 4
plus one of the remainders 0, 1, 2, or 3.

</details>

<details>
<summary>Solution to exercise 1</summary>

Using the same notation as in the proof, we have
$x^2-y^2=4(m-n)+(r-s)$. If $r=s$, the remainder is 0. Otherwise,
$1-0=1$ gives a remainder of 1, and $0-1=-1$ gives a remainder of 3
because $-1=4\cdot(-1)+3$.

Since $58=4\cdot 14+2$, we would need a remainder of 2. That is
impossible, so the equation has **no integer solutions**.

</details>

**Exercise 2.** Prove that 143 cannot be written as the sum of the
squares of three integers.

<details>
<summary>Hint for exercise 2</summary>

Try dividing by 8. For an odd square, look at the factor $k(k+1)$
in the table. One of any two consecutive integers is even. For an
even square, consider separately what happens when $k$ is even and
when $k$ is odd.

</details>

<details>
<summary>Solution to exercise 2</summary>

Suppose three integer squares add up to 143. First find the possible
remainders of each square on division by 8.

- An odd square is $4k(k+1)+1$. Since $k(k+1)$ is even, $4k(k+1)$ is
  divisible by 8. The remainder is 1.
- An even square is $4k^2$. If $k$ is even, $k^2$ is even and the
  remainder is 0. If $k$ is odd, $k^2$ is odd, so $4k^2$ is 4 more
  than a multiple of 8. The remainder is 4.

Because 143 is odd, either all three squares are odd or exactly one
is odd. Three odd squares give a remainder of $1+1+1=3$. With one
odd square, the three remainders can add up to $1+0+0=1$, $1+0+4=5$,
or $1+4+4=9$. The last sum leaves a remainder of 1 on division by 8.

So the only possible remainders are 1, 3, and 5. But $143=8\cdot 17+7$.
This contradiction proves that **no such three squares exist**.

</details>

**Teacher discussion.** Why is division by 4 alone inconclusive in
exercise 2? What remainder would three odd squares give?

[Next lesson · Combinatorics →](03-kombinatorika.md)
