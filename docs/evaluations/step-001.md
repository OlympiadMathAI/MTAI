# Step 001 · Does Qwen learn when a deduction applies?

**Study design and data preparation.** No model scores yet. Run 001 stays
the default. [Proof 002](proof-002.md) remains closed, including its locked
panel. No weights or previous results carry over as training targets.

The research question is whether learning from the first invalid
deduction improves complete unaided proofs on unfamiliar problems.
A second question is whether the method transfers from 1.5B to a larger
Qwen model. A larger model needs its own baseline and replication.

## One mathematical example

Consider a nondegenerate triangle ABC with AB longer than AC. A bisector
through A intersects line BC at D. Express CD in terms of the sides.

The angle bisector theorem gives BD/CD = AB/AC for either bisector,
using ordinary lengths. Consequently BD > CD. Now a single word changes
the next deduction.

| Bisector | Useful next step | False alternative |
| --- | --- | --- |
| Internal | D is between B and C, so BD + CD = BC. | D is beyond C, so BD − CD = BC. |
| External | D is beyond C, so BD − CD = BC. | D is between B and C, so BD + CD = BC. |

In the external case D cannot be beyond B, since then BD would be
shorter than CD. Substitution gives CD = BC × AC / (AB + AC) internally
and CD = BC × AC / (AB − AC) externally. The strict inequality avoids
the parallel external bisector case.

The generator sees the problem and the sound proof so far. During
training the two continuations receive opposite preferences. The same
wording wins once and loses once, so ranking the continuations by length
or wording alone cannot get both right. At evaluation the solver receives
only a new problem. It must find the idea and finish the proof itself.

## What changes from earlier work

[Mixed 023](mixed-023.md) studied checker verdicts. This proposal changes
the **proof generator** directly. It draws on
[Step-DPO](https://arxiv.org/abs/2406.18629), which uses preferences at a
reasoning error. The proposed additional constraint is that each pair
has a mathematical counterpart with the preferred deduction reversed.
The paper's results on answer-based tasks do not establish a benefit on
Olympiad proofs or on Qwen2.5-Math-1.5B-Instruct.

[Proof 002](proof-002.md#decision-and-interpretation) lost 24 complete
proofs against its base. Most of those answers stopped before the cap.
Here the preference applies solely to the next deduction. Giving credit
for ending a proof at this point would change the question being tested.

## How to contribute an Olympiad idea

Write the actual hypothesis that makes a tempting move legitimate. Add
a small change that breaks it and explain why. A diagram description,
counterexample or synthetic argument is useful. A verdict alone is
insufficient. The [eight worked groups](../../examples/step001.jsonl)
are public illustrations excluded from the research data.

1. State the problem and give the two alternative conditions.
2. Identify the last line that still works in both versions.
3. Give a useful next deduction for each version. Explain precisely why
   each one fails in the other version.
4. Close both proofs, including equality cases, degenerate configurations
   and any hidden theorem assumptions. Flag where a less experienced
   solver might take a wrong turn.

## Data plan

- Start with fresh problems across algebra, combinatorics, synthetic
  geometry and elementary number theory. Include multiple proof methods
  per topic. Use a source and technique register to keep related problems
  together. Both sides of a contrast always belong to the same split.
- Exclude historical problems, public teaching examples, proposed tests,
  close variants and solution leaks. Review mathematical similarity as
  well as normalized text, alphanumeric fingerprints and literal and
  masked five-token matches. These screens cannot rule out every
  paraphrase or prior exposure in base pretraining.
- Collect unaided solutions from the pinned original Qwen on **training
  questions only**. Preserve raw attempts, including successes and
  unusable failures. Keep the statement, sound prefix and first invalid
  inference bound to their original text. Discard ambiguous cases or a
  prefix containing any earlier flaw. Record the denominator and all
  rejection reasons.
- Match each retained mistake to a correct next step and a changed
  premise under which the original deduction is useful. Recheck the
  prefix in both settings. Mark every authored counterfactual explicitly.
  Never attribute a human or AI author's suggested mistake to Qwen.
- Require two independent mathematical reviews of both statements,
  shared prefix, competing deductions, counterexamples and full reference
  arguments. Reject both variants together if any claim fails. Record
  shared reviewer-family limitations. Use exact checks where available.
- Count distinct ideas, source problems, successful corrections, proposed
  counterparts and optimizer presentations separately. A paired example
  yields two preferences, not two independent methods. Report the mix of
  tasks retained after filtering for model errors.

## Proposed comparison

This is the design for a future trial. The training bank, sample counts,
compute budget and final decision rules must be registered with their
digests before a weight update. No settings will be selected on test
responses.

| Arm | What it measures |
| --- | --- |
| Pinned original Qwen | Existing complete-proof ability |
| Correct-step supervised control | Effect of seeing the correct steps on the same questions |
| Step-level DPO | Added value of contrasting each step with a specific false alternative |

Use fresh adapters for the two planned training arms. Match the same
problems, proof prefixes, correct steps, ordering, trainable modules,
update count and context limits. Mask the prefix and automatic stop
token in both. Record actual computation and tokens separately since
DPO also scores rejected steps and a frozen reference. This comparison
can distinguish the two recipes. Isolating the effect of changing the
premise would require a separate comparison with ordinary Step-DPO.

Plan a development panel of at least 100 new problems and a separate
locked panel of at least 150. Hold out whole problem families. Test
unaided greedy generation from the problem alone under the same prompt
and token budget for each arm. Include hard questions and problems at
levels where base Qwen can already succeed. Freeze checkpoints before
looking at locked scores.

- Primary outcome is a complete valid proof judged blind. Compare against
  **both** baselines with paired wins and losses. Resolve disagreements
  independently. Collapse identical answers on the same question before
  unblinding. Report style, conclusions and premature stops separately.
- Before training, set the development stop rule, minimum improvement,
  paired uncertainty criterion and regression limits by topic and level.
  Stop on failure. No claim of progress on hard proofs if all arms score
  zero there. No calculator, checker, Lean or external hints earn credit.
- Only a successful locked trial warrants a larger-model replication.
  Repeat the method against that model's own baselines with fresh data.
  A 1.5B adapter is specific to its base model. The transferable result
  would be the procedure and its measured effect.

## Implementation checks

The [compiler](../../mtai/step001.py) renders a single open assistant
turn with the original proof prompt. Each branch must preserve the exact
prefix at token level and fit the context before truncation. After Soup
prepares the data, the compiler checks the expected tokens and removes
only the single response terminator that TRL 0.29.1 adds to each raw
completion. The actual attention, padding and completion masks must
match both branches.

The [CPU preflight](../../scripts/step001_preflight.py) exercised the
installed Soup 0.78.0 DPO wrapper with pinned Qwen revision
`aafeb0fc6f22cbf0eaeed126eff8be45b0360a35` and a fresh in-memory
rank-16 LoRA. TRL cloned the adapter for a reference. The check compared
that copy to the original, removed the in-memory copy and confirmed
that reference mode disables all 112 adapted layers and restores the
policy afterward. A forward hook blocked model execution.

| Public teaching fixtures | Observed |
| --- | ---: |
| Independently reviewed groups | 8 |
| Preference rows / candidate continuations | 16 / 32 |
| Target tokens on preferred / rejected sides | 315 / 315 |
| Automatic stop tokens removed | 32 |
| Data loader batches checked | 16 |
| Longest sequence after trimming / limit | 172 / 1,024 |
| Forward passes / updates | 0 / 0 |

The older local Transformers 4.57.1 rejected Soup's floating-point
warmup setting during configuration. The successful check used the
existing CPU environment with Transformers 5.24.0, PyTorch 2.9.0,
PEFT 0.22.0, Accelerate 1.16.0 and Datasets 5.2.0. Both base and adapter
hashes stayed fixed. This does not test T4 memory, the GPU training
path, loss behavior, accuracy or transfer.

The [question packager](../../scripts/step001_candidates.py) sends
nothing externally. The local question file contains only opaque IDs
and problem statements. Keys and candidate deductions stay separate.
The private exclusion index contains 22,831 normalized questions and
22,791 lexical fingerprints. It extends the earlier 19,703 with 2,240
Proof 002 training problems, all 376 proposals including its held-out
panels, and 512 additional source candidates. The public illustrations
passed both exact and similarity screens and are excluded going forward.

The first private collection contains **12 authored ideas**, three per
topic, each with two versions. The 24 questions passed the exclusion
screens against history, the public examples and other groups. A separate
reviewer inspected the mathematical references. The exported file was
checked for exactly the expected statements and opaque IDs. No candidate
is an observed Qwen error yet. This collection starts data preparation
and supplies no evaluation denominator.

| Local record | SHA-256 |
| --- | --- |
| Historical exclusion inventory | `031133fac21d2f82eb97b6f375281fa0648ea01ebd09293eecae4301e6982a93` |
| CPU preflight receipt | `ba6177b80ac3d375fb746b3074e4a779ebc411858ee63d39a57cf65e4915af5b` |
| Initial proposal manifest | `b7569b859265fa6f37a31ba6c273b00b3907cac7b510f783def820f6fd8ffc3c` |

[Offline tests](../../tests/test_step001.py) · [Project status](../STATUS.md)
