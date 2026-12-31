[Math circle handouts](README.md) · [Printable questions](MTAI-camp.pdf)

# Return to the source problems

These are specific problems to try after the English MTAI handouts.
The Sirius sheets are in Russian. The summer conference papers linked
below are in English. Open the original paper for the exact wording,
diagrams and author credits. The notes here give our own arguments
and extensions. External papers remain on their hosts.

## Sirius classes

In the [January 2023 collection](https://old.mccme.ru/circles/aav/leaflets/sirius2301/sirius2301.html),
[Sheet 8](https://old.mccme.ru/circles/aav/leaflets/sirius2301/08-fourth.pdf)
sends students back to earlier problems after they have learned another
tool. Try the same move here. Pick a problem you solved by cases,
then give a shorter proof with the new idea.

### Algebra · Recover the four-entry case

[Sirius, January 2021, grade 8, Conditional equalities, problem 2](https://old.mccme.ru/circles/aav/leaflets/sirius2101/8-2-09-2-algebra.pdf)
is the starting point for [A1–A6](scores.md). Our sheet varies the
number of entries and eventually prescribes the score. Return to four
entries after A3. Do the squares of the entries have to agree? Can
the four-entry argument survive a fifth entry?

<details>
<summary>Compare the arguments</summary>

If the entries are constant the claim holds. Otherwise A3 forces
two copies each of two values $x,y$. Removing one of each leaves
$x+y=0$, hence $x^2=y^2$. A1 shows exactly where that proof breaks.
The board $2,2,-1,-1,-1$ has a common score but two different squares.

</details>

### Number theory · Keep the divisor intact

[Sirius, December 2024, group 7, Modular congruences, problem 5(b)](https://math.mosolymp.ru/upload/files/2025/khamovniki/7/20_-_Modular_Comparison_%28Sirius%29.pdf)
is a useful return visit after [N1](ones.md#n1). The divisor depends
on the unknown. Can you get a constant remainder without ever
dividing by a number that might share a factor with the divisor?

<details>
<summary>One solution to 5(b)</summary>

Write $d=3m-2$. Then $9(2m^2-3m+1)=2d^2-d-1$.
If $d$ divides the original expression it divides this multiple,
so $d$ divides $1$. Of $d=1,-1$ only $1$ gives an integer $m$,
namely $m=1$. The expression is then zero and the divisor is one.
Multiplication gave a necessary condition. Substitution established sufficiency.

</details>

### Counting · Remove the balance condition

[M. D. Gubina and V. I. Retinsky, Sirius, grade 8, Counting in two ways, problems 6–7](https://math.mosolymp.ru/upload/files/2025/khamovniki/8/2024-11-30-two-ways)
give two tests for the double count. Problem 6 is the balanced
case behind [C5](counting.md#c5). Try it after C2 and before C5.
Then use problem 7 to practice choosing what to count when the
colors move from edges to vertices.

<details>
<summary>Recover the count in problem 6</summary>

Use $k$ for the paper's parameter. At each of the $4k+1$ vertices
there are $2k$ edges of each color, producing $4k^2$ mixed corners.
Every triangle using both colors has exactly two mixed corners.
The single-color count is therefore
$\binom{4k+1}{3}-2k^2(4k+1)=(4k+1)2k(k-1)/3$.
The red edges joining each vertex to its nearest $k$ neighbors
on both sides of a circular arrangement realize these degrees.
In C5, students must also prove minimality and find the next possible value.

</details>

### Geometry · Draw the second picture

[Sirius, January 2023, grade 7, Congruent figures, problem 7(a–b)](https://old.mccme.ru/circles/aav/leaflets/sirius2301/01-equal-figures.pdf)
gives a dissection with a change in the rules for cutting. Try it with
the original diagram. Mark corresponding corners before moving any
piece. In [G1](geometry.md#g1), use that habit to label the images of
the rectangle. The ray investigation is a different application of
reflections. For more diagram practice, try the
[triangle congruence sheet](https://old.mccme.ru/circles/aav/leaflets/sirius2301/03-isosceles.pdf).

## Summer conference projects

The [Tournament of the Towns summer conference archive](https://olympiads.mccme.ru/lktg/)
describes an initial written submission and a later final submission.
Our two meetings compress that process. A useful first submission
can be a counterexample with a precise explanation of what it disproves.

### Circular routes · From stops to arcs

[I. I. Bogdanov, G. R. Chelnokov and V. L. Dolnikov, 2011, Project 1, sections 2.1–2.3](https://olympiads.mccme.ru/lktg/2011/1/1-1en.pdf)
compare intersections on a line, a tree and a circle. [T1–T6](intersections.md)
use a discrete ring and compare two different optimization problems.
After T6 try section 2.3. How can a thousand arcs at a time have a
common point while the whole family has none?

<details>
<summary>Build an example from the stops on a ring</summary>

Place $1001$ equally spaced marks on a circle. For each mark $v$
remove the open arc between its two neighbors that contains $v$.
Keep the complementary closed arc as the route associated with $v$.
This route misses exactly one marked point, namely $v$.

Any $1000$ routes contain the mark associated with the omitted route.
Yet every point of the circle lies in at least one deleted open arc.
A mark lies in its own deleted arc, and a point between consecutive
marks lies in the deleted arc of either endpoint. Thus all $1001$
routes have no common point. Checking unmarked points is essential
when moving from T6 to the continuous circle.

</details>

### Zero sums · From a threshold to a classification

[K. Kokhas and K. Kuyumzhiyan, 2006, Project 1, sections 1.1–1.3](https://olympiads.mccme.ru/lktg/2006/1/1-1en.pdf)
are the mathematical targets of [Z2](zero-sums.md#z2),
[Z4](zero-sums.md#z4) and [Z6](zero-sums.md#z6), respectively.
The MTAI version works with $n\ge6$ throughout. It uses the intervening
questions to expose a false converse and develop a simultaneous-swap
argument. Compare your results with the
[project's English and Russian materials](https://olympiads.mccme.ru/lktg/2006/1/index.htm).
As a separate challenge, identify the smallest moduli where the argument
in Z6 needs to change.

### Further papers

- [A. Khrabrov, 2010, Project 5, sections 1.1–1.5](https://olympiads.mccme.ru/lktg/2010/5/5-1en.pdf) asks what happens when the number of variables changes. Use the same habit as in A4–A5. Separate examples in small dimensions from a general argument.
- [N. Beluhov, A. Zaslavsky and P. Kozhevnikov, 2010, Project 1, section 1](https://olympiads.mccme.ru/lktg/2010/1/1-1en.pdf) develops reflection in angle bisectors. Start with the first two parts and list any cases where the construction stops making sense.
