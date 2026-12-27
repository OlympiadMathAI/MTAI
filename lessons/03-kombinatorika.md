[MTAI lessons](README.md)

# 03 · The pigeonhole principle

A deck has 14 cards, one for each number from 1 through 14. A friend hands
you any eight cards. Can you always find two of them whose numbers add up
to 15?

Try picking seven cards that avoid such a pair. What happens when you take
one more card?

## Finding the right groups

Only 14 can pair with 1 to make 15. Put those two cards in a group.
Then pair 2 with 13 and keep going until every card has a partner.

| Group | Cards |
| --- | --- |
| 1 | 1 and 14 |
| 2 | 2 and 13 |
| 3 | 3 and 12 |
| 4 | 4 and 11 |
| 5 | 5 and 10 |
| 6 | 6 and 9 |
| 7 | 7 and 8 |

Every card belongs to exactly one group. If you have both cards from any
group, you have a pair that adds up to 15.

**Proof.** Suppose your eight cards contain no such pair. Then you have at
most one card from each of the seven groups. That gives you at most seven
cards, contradicting the fact that you have eight. So **every choice of
eight cards** contains a pair that adds up to 15.

**The pigeonhole principle.** Suppose you have $n$ boxes, where $n$
is a positive integer. If you put more than $n$ objects into those boxes,
at least one box must hold two or more objects. Here the eight cards are
the objects, and the seven groups are the boxes.

**Common mistake.** You might think seven cards are enough because you
could pick 1 and 14. But your friend gets to choose the cards.
If you get the numbers 1 through 7, the largest possible sum is $6+7=13$.
One example like this rules out a guarantee for seven cards.

## Practice

In both exercises, draw cards without putting any back.

**Exercise 1.** A new deck has one card for each number from 1 through 15.
What is the smallest number of cards you must draw to guarantee that two
of them add up to 16?

<details>
<summary>Hint for exercise 1</summary>

What number would you need to pair with 8 to make 16? How many cards
show that number?

</details>

<details>
<summary>Solution to exercise 1</summary>

Make seven pairs $(1,15), (2,14), \ldots, (7,9)$. The only number that
pairs with 8 to make 16 is 8 itself. There is just one card numbered 8,
so it forms a group of its own.

There are now eight groups. If you draw nine cards, you must get two from
one group. The group containing 8 has only one card. So you must have
one of the seven pairs, and its numbers add up to 16.

Eight cards can fall short. If you draw the numbers 1 through 8, the
largest possible sum is $7+8=15$. The minimum is **nine cards**.

</details>

**Exercise 2.** A deck has one card for each number from 1 through 24.
What is the smallest number of cards you must draw to guarantee that
your hand contains three consecutive numbers?

<details>
<summary>Hint for exercise 2</summary>

Group the cards into triples $(1,2,3), (4,5,6), \ldots, (22,23,24)$.
How many cards can you take without taking a whole group?

</details>

<details>
<summary>Solution to exercise 2</summary>

Split the cards into eight groups $(1,2,3), (4,5,6), \ldots, (22,23,24)$.
Taking at most two cards from each group gives at most $8\cdot 2=16$
cards. With 17 cards you must have all three cards from at least one
group. Those three numbers are consecutive.

Can you avoid three consecutive numbers with 16 cards? Leave out the eight
multiples of 3 and take all the other cards. Any three consecutive
numbers have different remainders when divided by 3, so one of them
must have remainder 0. You have left out that card in every possible
triple of consecutive numbers. The minimum is **17 cards**.

</details>

**Teacher discussion.** Choose two cards from each of the first two
groups in exercise 2. Can you make a run of three consecutive numbers?
Why does it matter which card you leave out of each group?

[Next lesson · Geometry →](04-geometriya.md)
