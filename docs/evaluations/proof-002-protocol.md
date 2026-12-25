# Proof 002 · One larger dose of proof supervision

This trial asks whether a larger, mixed proof curriculum improves complete
unaided proofs over the original Qwen base. The training set, its source mix,
the order and the number of passes all differ from Proof 001. This design
cannot isolate the effect of token count or model capacity.

## Admission

Use 2,240 distinct statements, at least 400,000 supervised tokens per pass
including one EOS per response, and at least 25% exact-certificate synthetic
examples. Every topic contributes 560 statements. Each quarter of each pass
contains 35 level-2, 49 level-3, 35 level-4 and 21 level-5 statements **per
topic**. Levels are local estimates of the reasoning required.

- Take only proof-labelled rows from project-numina/NuminaMath-1.5 at
  `1b05109f9e5c1ad06c0663519502416c30b300f8`. Two independent AI sessions
  must accept the question and every solution segment, with individual notes
  bound to the same content digest. Reject wrong steps, unjustified
  inferences, leakage of a solution, appended exercises, ambiguous notation
  and topic mismatch. Exclude level ratings more than one apart and use the
  lower rating otherwise. Keep the raw row location and digest.
- Fill the remaining cells by round-robin selection among parameterized
  families. Bind each rendered statement and step to the parameters. Check
  the underlying counts, identities or geometric relations by exact code,
  including boundary conditions. These checks cover the implemented
  certificates. They cannot certify arbitrary English logic.
- Reject matches on either normalized text or case-folded alphanumeric
  fingerprint against the pinned 19,379-question archive, all Proof 001
  training, development and locked problems, and unused Proof 001 drafts.
  Apply both screens across all new splits. Use literal and masked
  five-token similarity screens for Numina candidates against history and
  for evaluation proposals against history, the training bank and one
  another. Quarantine a Jaccard similarity of at least 0.25 or containment
  of at least 0.65 with eight shared shingles. Parameter variation within
  a training family is intentional. Report distinct statements and family
  counts separately. These checks cannot rule out all paraphrases or prior
  exposure during base pretraining.

## Fixed evaluation

Separate authors write fresh questions and reference arguments. Independent
review screens them for errors, ambiguity, topic fit and reuse. Within each
topic and level, sort eligible IDs by SHA-256 of `proof002/allocation/` plus
the ID. Allocate the locked quota first, then the development quota. Exclude
all surplus items from this trial. Store the keys privately. Never include
answers, rationales, roles or the alternate panel in the inference bundle.

| Topic | Dev L2 / L3 / L4 / L5 | Locked L2 / L3 / L4 / L5 |
| --- | --- | --- |
| Algebra | 7 / 8 / 6 / 4 | 8 / 11 / 11 / 8 |
| Combinatorics | 6 / 9 / 6 / 4 | 8 / 11 / 12 / 7 |
| Synthetic geometry | 6 / 9 / 7 / 3 | 7 / 12 / 11 / 7 |
| Number theory | 6 / 9 / 6 / 4 | 7 / 11 / 11 / 8 |
| **Total** | **25 / 35 / 25 / 15** | **30 / 45 / 45 / 30** |

## Fixed intervention

Start a fresh LoRA from Qwen/Qwen2.5-Math-1.5B-Instruct at
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`. Use Soup CLI 0.78.0 on
one visible free Kaggle Tesla T4, CUDA device 0. Use FP16 base weights and
FP32 adapters on the query, key, value and output projections, rank 16,
alpha 32, dropout 0.05. Use AdamW, learning rate 0.0001, cosine decay, no
warmup or weight decay, clipping at 1, seed 42, batch one, accumulation
four, two epochs. Supervise proof tokens and EOS only. No packing, skipped
updates, previous adapters or validation loss.

Precompute two separate deterministic stratified permutations with
[the published ordering code](../../mtai/proof002_trial.py). Require exact
coverage of every joint stratum at steps 140, 280, 420, 560, 700, 840, 980
and 1,120. Check actual collated tensors against the complete order locally
before launch and again at each training step. Publish the exposure table,
data and registration digests before updating any weights. Stop on a failed
integrity check.

## Blind review

Use the same fixed system prompt, question only, greedy decoding, one beam,
batch ten and a limit of 2,048 new tokens for every arm. Use no Gemini,
calculator, finite checker, exact completion, Lean or retries. Report any
future assisted result separately.

> Give a complete mathematical proof. Justify each inference, handle all cases, and state the conclusion. For geometry use synthetic reasoning.

Replace identities with random IDs. Collapse exact repeats of the same
question, response and length-limit status before review, hiding their
multiplicity. Two independent AI reviewers assess each distinct response
using the question, a private reference and the length flag. A third blind
reviewer adjudicates every disagreement on any axis. Freeze the resolved
grades before joining identities, then audit the expansion to all pairs.
The reviewers share a model family. They can share blind spots.

1. **Complete valid proof** is primary. Award one point only for a valid,
   complete derivation from the hypotheses, with theorem conditions, all
   cases, necessary existence and uniqueness arguments, and a correct
   conclusion. Accept alternative routes. Reject substantive gaps, circular
   arguments, unproved key claims, false steps and length-capped responses.
2. **Conclusion** requires reaching the correct conclusion in full scope.
   An assertion can earn this point. Quoting the goal or contradicting the
   conclusion fails.
3. **Style** requires readable coherent reasoning with defined notation,
   no substantive repetition or irrelevant material, and synthetic reasoning
   in geometry. Judge it separately from validity.

## One decision at each stage

Run development once on 100 problems for the original base and all eight
checkpoints. Maximize complete proofs, breaking every tie by earliest step.
If the winner gains fewer than **four** complete proofs over base, declare
the hypothesis failed at this scale and stop. Never build or submit the
locked job in that case. Otherwise commit the development grades and
selected weight digest first. Test only that checkpoint and base once on
150 locked problems.

Report per-axis paired wins, losses and changes overall, by level, by topic
and by topic × level. Promotion requires **all** of the following on
complete proofs.

- Gain at least eight out of 150.
- One-sided exact paired sign-test p ≤ 0.05, using the inclusive upper
  binomial tail for the candidate's wins among discordant pairs, with
  probability one half per win and p = 1 when there are no discordances.
- No topic or overall level loses more than two proofs. Apply the stricter
  hard-level veto as well. A loss of even one at level 4 or at level 5
  fails the decision.

Conclusion, style, training loss and assisted answers have no vote. Neither
stage permits a second adapter, reselection, selective regeneration or
further variants. Run 001 stays the writer throughout. A pass authorizes a
report only. On failure, recommend the deterministic solver workflow and
reserve end-to-end assisted measurement for a separate study.
