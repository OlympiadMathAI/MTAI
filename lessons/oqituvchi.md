[MTAI lessons](README.md) · [03 · The pigeonhole principle](03-kombinatorika.md)

# Teacher guide · The eighth card

**Goal.** Students explain the difference between finding a pair in one
hand and guaranteeing a pair in every hand. They prove that a given
number of cards is enough and show why one fewer can fail.

**Preparation.** Allow 45 minutes. Give each pair of students 14 cards
numbered 1 through 14, one of each number. Keep a card numbered 15 for
each pair until minute 30. Students choose cards without replacement.
They can return all the cards and start again between attempts.

## Lesson plan

| Minutes | Student activity | Question to ask |
| --- | --- | --- |
| 0–5 | Choose seven cards. | Can you avoid having two cards that add up to 15? |
| 5–12 | Exchange hands with another pair of students and check their choices. | What does one example prove? |
| 12–20 | Choose eight cards. Try to avoid a sum of 15 again. | How could we check every possible hand without listing them all? |
| 20–30 | Group all 14 cards into pairs that add up to 15. Write a proof. | How many cards can you take if you choose at most one from each pair? |
| 30–38 | Start again with cards 1 through 15. Change the target sum to 16. | Which card has no partner? How many cards now guarantee a pair? |
| 38–45 | Work individually on the exit question below, using pencil and paper. | What example shows that one fewer card can fail? |

## Board discussion

> I chose seven cards and got both 1 and 14. So seven cards are enough.

Ask students to challenge the claim. The hand containing 1 through 7
avoids the target because even $6+7=13$ falls short. One such hand
disproves the guarantee.

Now pair the cards as $(1,14),(2,13),\ldots,(7,8)$. A hand with no
complete pair takes at most one card from each of the seven pairs.
Every hand of eight cards therefore contains a pair that adds up to 15.
The minimum is **eight cards**.

## What changes at minute 30?

The new pairs are $(1,15),(2,14),\ldots,(7,9)$. The only possible
partner for 8 would be another 8, and the deck contains just one.
A hand can avoid a complete pair by taking at most one card from
each of the seven pairs, plus the 8. That gives at most eight cards.

The hand containing 1 through 8 has no pair that adds up to 16.
Even its two largest numbers add up to only $7+8=15$.
Every hand of nine cards must contain a complete pair, so the new
minimum is **nine cards**.

## Exit question

Imagine a deck with one card for each number from 1 through 20. What is
the smallest number of cards you must draw without replacement to
guarantee that two of them add up to 21? Prove your answer.

<details>
<summary>Solution and grading guide</summary>

**Eleven cards.** Pair the cards as $(1,20),(2,19),\ldots,(10,11)$.
Taking at most one card from each pair gives at most ten cards. Any
eleven cards must therefore include a full pair. Ten can fail because
the largest sum of two distinct cards from 1 through 10 is $9+10=19$.

Check whether the student did all three things.

- Used each card exactly once in the ten pairs.
- Explained why every hand of eleven cards contains a full pair.
- Gave a hand of ten cards that avoids the target sum and explained why.

If the last step is missing, ask “You’ve shown that eleven cards work.
Could ten cards also guarantee a pair?”

</details>

[Share feedback on the activity](https://github.com/OlympiadMathAI/MTAI/issues/new?template=dars.yml)
