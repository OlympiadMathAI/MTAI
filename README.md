<div align="center">

# MTAI · Math Olympiad lessons

[First lesson](lessons/01-algebra.md) · [All lessons](lessons/README.md) · [Practice library](lessons/library/README.md) · [Teacher guide](lessons/practice-guide.md) · [Roadmap](docs/ROADMAP.md) · [EMTAI research](docs/EMTAI.md)

</div>

**MTAI** offers free math Olympiad lessons for students and teachers in
the Uzbek community. The lessons are in English. All you need is a pencil
and paper.

## Try a problem

Two real numbers add up to 10. Can their product be greater than 25?

<details>
<summary>Show a hint</summary>

If one number is 2 above 5, the other is 2 below 5. Try replacing 2
with a variable. What happens when you multiply the two expressions?

</details>

<details>
<summary>Read the proof</summary>

Call the numbers $x$ and $y$. Let $t=x-5$. Then $x=5+t$ and
$y=10-x=5-t$. This works for every real value of $x$.

$xy=(5+t)(5-t)=25-t^2$.

A real number squared is always nonnegative, so the product can never
exceed 25. It reaches 25 exactly when $t=0$, which means $x=y=5$.

</details>

[Lesson 1](lessons/01-algebra.md) uses the same idea to find the largest
rectangular garden you can enclose with a fixed length of fencing.

## Ready for a hard proof?

[Try Paper 25](lessons/hard/papers.md#paper-25) or choose from
[128 proof problems](lessons/hard/README.md) in algebra, number theory,
combinatorics and geometry. Each has two optional hints and a full solution.
The [offline challenge book](lessons/hard/MTAI-hard.html) lets you hide the
help and print the questions separately.

## Run a math circle

[Graph theory](lessons/handouts/graphs/README.md) has eight one-page
sheets and 64 problems. Start with a town where every switch controls
two lamps. Finish by proving how many triangles one extra road forces.
[Print the questions](lessons/handouts/graphs/MTAI-graphs.pdf) or
[read the solutions](lessons/handouts/graphs/MTAI-graph-solutions.pdf).

For a mix of topics, [print six more sheets](lessons/handouts/MTAI-camp.pdf) or
[open the hints and proofs](lessons/handouts/README.md). Four classes
and two longer investigations build from an example to a general result.
The [archive guide](lessons/handouts/archive.md) connects them to Sirius
worksheets and Tournament of the Towns summer conference projects.

## Explore the practice library

[Choose from 100 topics](lessons/library/README.md) or start with the
[four proof workshops](lessons/workshops.md). Each workshop takes one
idea and asks you to adapt it as the problem changes.

The [offline practice book](lessons/MTAI-practice.html) contains 100 versions
of each topic, with **10,000 worked examples and 40,000 exercises**.
The 5,000 mixed sheets reuse those exercises without naming the method.
[See how to download, study and print](lessons/practice-guide.md).

## Choose an introductory lesson

| Topic | Question |
| --- | --- |
| [01 · Algebra](lessons/01-algebra.md) | Which rectangle has the greatest area for a given perimeter? |
| [02 · Number theory](lessons/02-sonlar-nazariyasi.md) | What do remainders tell us about writing 82 and 83 as sums of two squares? |
| [03 · Combinatorics](lessons/03-kombinatorika.md) | How many cards from 1 through 14 guarantee a pair that adds up to 15? |
| [04 · Geometry](lessons/04-geometriya.md) | How can equal angles reveal three equal lengths? |

Each introductory lesson includes a worked proof, a common mistake and two exercises
with separate hints and solutions. For a math club, try the
[45-minute card activity](lessons/oqituvchi.md).

[Ask a question or suggest a topic](https://github.com/OlympiadMathAI/MTAI/issues/new?template=dars.yml).
Issues are public. Please leave out personal details.

## EMTAI · Experimental MTAI

Our research branch asks whether a small language model can learn to
recognize when a proof step applies and use it to finish an unfamiliar
proof. [Step 001](docs/evaluations/step-001.md) studies what happens when
changing one assumption makes a previously valid deduction fail.

[Research overview](docs/EMTAI.md) · [Results](docs/evaluations/README.md) · [Run the solver](docs/getting-started.md) · [Project status](docs/STATUS.md) · [Contribute](CONTRIBUTING.md)
