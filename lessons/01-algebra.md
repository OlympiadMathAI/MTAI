[MTAI lessons](README.md)

# 01 · Completing the square

**Problem.** A gardener uses all 36 meters of fencing to enclose the four
sides of a rectangular flower bed. What is the largest possible area of
the bed in square meters?

A bed measuring 6 m by 12 m has an area of 72 m². Changing the dimensions
to 8 m by 10 m gives 80 m². A square measuring 9 m by 9 m gives 81 m².
Could any rectangle do better?

## Idea

Start with the square. If we increase the length by 1 m and decrease the
width by 1 m, we lose 1 m² of area. If we change each dimension by 3 m
instead, we lose 9 m². Is the area lost always the square of the change
in length?

## Proof

Let one side measure $x$ meters. The length and width add up to half the
perimeter, so the other dimension is $18-x$ meters. Both dimensions
must be positive, so $0<x<18$.

The area in square meters is $S=x(18-x)$. Subtract it from 81 to
find the area lost.

$$
81-S=81-x(18-x)=x^2-18x+81.
$$

To write this as $(x-a)^2=x^2-2ax+a^2$, we need $-2a=-18$.
That gives $a=9$, and $9^2=81$ matches the constant term. So

$$
81-S=(x-9)^2\ge 0.
$$

Since every real number has a nonnegative square, $S\le 81$. Equality
holds exactly when $x=9$. The other side then measures 9 m too, and the
square uses all 36 m of fencing. The **maximum area is 81 m²**.

**Common mistake.** Trying a few rectangles can suggest a maximum, but
what about a side measuring 8.9 m? The identity above covers every
possible side length, including fractional ones.

## Practice

**Exercise 1.** For real $x$, find the minimum value of $x^2-14x+53$.
Which values of $x$ give this minimum?

<details>
<summary>Hint for exercise 1</summary>

Use the expansion $(x-a)^2=x^2-2ax+a^2$. What value of $a$ makes
the coefficient of $x$ equal to $-14$? How much of the constant term
is left over?

</details>

<details>
<summary>Solution to exercise 1</summary>

Since $-2a=-14$ gives $a=7$, split 53 into $7^2+4$.

$$
x^2-14x+53=(x-7)^2+4\ge 4.
$$

The square is zero only when $x=7$. The **minimum is 4** and occurs
at that value of $x$.

</details>

**Exercise 2.** Two positive integers $a$ and $b$ have sum 23. Find the
largest possible product $ab$ and all ordered pairs $(a,b)$ that attain it.

<details>
<summary>Hint for exercise 2</summary>

Use $(a+b)^2-(a-b)^2=4ab$. How small can the gap between two integers
be if their sum is odd?

</details>

<details>
<summary>Solution to exercise 2</summary>

If $a=b$, their sum would be the even number $2a$. Since 23 is odd,
the integers must differ by at least 1. Thus $(a-b)^2\ge 1$, and

$$
4ab=(a+b)^2-(a-b)^2\le 23^2-1=528.
$$

Dividing by 4 gives $ab\le 132$. Equality requires the two integers
to differ by exactly 1. If the smaller is $n$, then $n+(n+1)=23$,
so $n=11$. The pairs $(11,12)$ and $(12,11)$ both give the
**maximum product of 132**.

</details>

**Teacher discussion.** How would the maximum in exercise 2 change if
$a$ and $b$ could be any positive real numbers? Which step of the proof
would you need to change?

[Next lesson · Number theory →](02-sonlar-nazariyasi.md)
