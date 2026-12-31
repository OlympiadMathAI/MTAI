# One slot short

[Camp handouts](README.md)

Fix an integer $n\ge 6$. Write a row of residues modulo $n$, allowing repeats. Call a row safe if no nonempty choice of positions has sum divisible by $n$. The chosen positions need not be consecutive. You may rearrange the row at any time.

## Z1

For $n=8$, five cards show $3$ and the last shows $x$. Find all safe choices of $x$. Can adding a seventh card keep the row safe in each case?

<details>
<summary>Hint</summary>

Make a table of the six sums obtained from zero to five threes. Which residues could cancel one of them?

</details>

<details>
<summary>Solution</summary>

The sums are $0,3,6,1,4,7$ modulo eight, all distinct. The five threes are safe on their own. The forbidden values for $x$ are the negatives of the six sums, namely $0,5,2,7,4,1$. This leaves $3,6$. When $x=3$ we can append another $3$, since $3k$ is not a multiple of eight for $1\le k\le7$. When $x=6$, the sums using zero to five threes, with or without the six, cover all eight residues. Any new card cancels at least one of them.

</details>

## Z2

Write down all running totals of a safe row, including the initial zero. Prove that their residues are distinct. Find the greatest possible length of a safe row for each $n$.

<details>
<summary>Hint</summary>

What do two equal running totals say about the block lying between them? For the lower bound try a constant row.

</details>

<details>
<summary>Solution</summary>

If totals after $i$ and $j$ entries agree modulo $n$, with $i<j$, the intervening nonempty block has sum zero modulo $n$. Hence all totals are distinct. A row of length $L$ has $L+1$ totals, so $L\le n-1$. A row of $n-1$ ones is safe because every nonempty choice sums to an integer between $1$ and $n-1$.

</details>

## Z3

The running totals of a row, including the initial zero, are distinct modulo $n$ in its current order. Must it be safe? Give an example or proof. How does the answer change if the totals are distinct in every ordering?

<details>
<summary>Hint</summary>

Try placing a small entry between two opposite residues. For the stronger condition, move a troublesome selection to the front.

</details>

<details>
<summary>Solution</summary>

The row $1,2,-1$ has running totals $0,1,3,2$, distinct for every allowed $n$, yet its first and last entries cancel. In contrast, any nonempty selection summing to zero could be put first, repeating the initial total. Thus distinct totals in every ordering imply safety. The converse is Z2 applied after each rearrangement.

</details>

## Z4

Take a safe row of length $n-1$. Swap two neighbors and compare the two sets of running totals. Classify every safe row of this length, including which repeated values can occur.

<details>
<summary>Hint</summary>

Only the total between the swapped entries can change. Which residues are available to replace it?

</details>

<details>
<summary>Solution</summary>

Both orders are safe, so each list of $n$ totals uses all residues. The $n-1$ unchanged totals leave exactly the old residue for the remaining total. Thus the two entries swapped must agree. This holds for every adjacent pair, so the row is constant.

For a repeated value $a$, the smallest positive $k$ with $n\mid ka$ is $n/\gcd(a,n)$, by canceling the common factor. This exceeds $n-1$ exactly when $a$ is coprime to $n$. Every such constant row works.

</details>

## Z5

From a safe row of length $L$, choose $r$ disjoint pairs of positions with unequal entries within each pair. Prove $r\le n-1-L$. Why does swapping all pairs at once matter?

<details>
<summary>Hint</summary>

Rearrange so each pair sits together. Compare a single swap with simultaneous swaps. Look at totals that did not occur anywhere in the original order.

</details>

<details>
<summary>Solution</summary>

Place the chosen pairs side by side, with the unused entries last. Swapping just one pair changes the total between its two entries to a different residue. By Z2 this new residue differs from every unchanged total. It therefore lies outside the entire original list.

Now swap all pairs. The total at the start of each pair is unchanged, so every new residue just identified occurs in this one ordering. They are distinct by Z2. Thus the $r$ new residues fit into the $n-(L+1)$ unused slots. Separate swaps alone would not show they use different slots.

</details>

## Z6

Classify all safe rows of length $n-2$. Which can be extended by one entry? Return to Z1 and explain why its two possible last cards behave differently.

<details>
<summary>Hint</summary>

Remove an unequal pair. What must be true of the remaining entries? Then measure every entry in units of the most frequent residue.

</details>

<details>
<summary>Solution</summary>

By Z5 there cannot be two disjoint unequal pairs. If some pair differs, all $n-4$ entries outside it therefore have one value $a$. There are at least two such entries. If both members of the original pair differed from $a$, pairing each with a separate copy of $a$ would contradict Z5. Thus at least $n-3$ entries agree, also true for a constant row.

The value $a$ must be coprime to $n$. Otherwise $n/\gcd(a,n)\le n/2\le n-3$ copies would cancel. Multiplication by $a$ permutes the residues, so write the last entry as $ta$ with $0\le t<n$. We cannot have $t=0$. If $t\ge3$, combining it with $n-t$ copies of $a$ gives zero. Hence $t=1$ or $2$.

Conversely, in either case any nonempty selection has sum $ja$ with $1\le j\le n-1$, so it cannot vanish. Only the constant row extends, by Z4, and only by another $a$. In Z1 the choices were precisely $a=3$ and $2a=6$ modulo eight.

</details>
