# Proof 001 · A single test of complete proofs

The question is whether one curriculum of reviewed mathematical proofs improves unaided Qwen2.5-Math-1.5B-Instruct over its pinned base. Run 001 remains the product default. No historical score, training loss or assisted answer is a substitute for this comparison.

## Admission and split

- The training bank contains 120 newly written English proofs. Two independent AI review sessions read each statement and step in isolation from the other review. Both must accept the same exact bytes. Exclude an item for any flawed inference, missing justification, ambiguous or leaking prompt, or similarity flag. The reviewers share a model family and can share blind spots. These are mathematical judgments, with no formal certification.
- Screen every statement against the project's historical questions, including the Olympiad register and reserved panel. Compare NFKC whitespace-normalized strings and case-folded alphanumeric fingerprints after LaTeX delimiter and fraction normalization. Also compare five-token sets, both literal and with numerals and individual variable names masked. Quarantine a pair when Jaccard similarity reaches 0.25 or containment reaches 0.65 with eight shared shingles. Apply the same screen within each new bank and between them, including rejected training drafts. These checks cannot establish novelty against pretraining or all paraphrases.
- Separate authors supply new questions and private reference keys for evaluation. Screen before allocation, retain only well-posed items, and never include a grading key in model input. Rank eligible IDs in each stratum by ascending SHA-256 of UTF-8 `proof001/allocation/` followed by the ID. Allocate locked first, then development. Exclude surplus rows from this trial. The labels are local difficulty estimates and cannot be equated to historical benchmark levels.

| Topic | Dev L2 / L3 / L4 / L5 | Locked L2 / L3 / L4 / L5 |
| --- | --- | --- |
| Algebra | 2 / 3 / 4 / 4 | 3 / 6 / 8 / 8 |
| Combinatorics | 2 / 3 / 4 / 3 | 3 / 6 / 8 / 8 |
| Synthetic geometry | 2 / 3 / 4 / 3 | 3 / 6 / 8 / 8 |
| Number theory | 2 / 3 / 4 / 4 | 3 / 6 / 8 / 8 |
| Total | 50 | 100 |

Freeze the data, reference keys, exclusions, protocol, generation rules, scoring code and training contract by digest before optimization. Keep question text, solutions, blind mappings and per-item records local or in the applicable private job only. The training package excludes both panels. The development package excludes the locked panel.

## One adapter

Use Qwen/Qwen2.5-Math-1.5B-Instruct at `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`, in FP16 with fresh FP32 LoRA on the four attention projections, rank 16, alpha 32 and dropout 0.05. Use Soup CLI 0.78.0 SFT on one visible free Kaggle T4, CUDA device 0. Train once in order from level 2 to 5, microbatch one, accumulation four, one epoch, seed 42, AdamW, initial rate 0.0001, cosine decay, no warmup or weight decay, gradient clipping at 1. No previous adapters, packing, held-out loss, tools, or truncation. Supervise the proof and EOS only.

With 116 examples this gives 29 optimizer steps. Export after steps **10, 20, 29** using the ceilings of the thirds. Check the ordered examples, labels, fresh initialization, successful updates, and exported tensors. A skipped step or missing checkpoint invalidates the run. Stop on failure and record the evidence.

## Unaided generations

Use identical FP16 base inference and the same pinned chat template for all arms. Use left padding in fixed batches of four in ascending ID order, seed 42, greedy decoding, one beam, 2,048 new tokens maximum within the 4,096-token context, EOS 151645, padding 151643, no repetition penalty beyond 1. No sampling, retries, tools, hints, retrieval or postprocessing of proof content. Send only the problem after this system message.

> Give a complete mathematical proof. Justify each inference, handle all cases, and state the conclusion. For geometry use synthetic reasoning.

Run development once on base plus all three thirds. Choose the checkpoint with most complete proofs out of 50. Break ties by most complete development level-5 proofs, then smallest step. Loss, style, and conclusion accuracy have no vote. Commit the chosen digest and blind development result before generating any locked output. Run locked once on the base and this one checkpoint. No re-selection, replacement items, selective retries or second variant. Incomplete or unauditable data yield no promotion.

## Blind grading

Assign independent random IDs, strip model provenance and shuffle by ID. Two independent reviewers score every response before joining the key. Give both the statement, output, length-limit flag and a private reference that illustrates one route. Accept any sound route. Require written reasons identifying the first material gap where applicable. Send every disagreement on any axis to an independent blind adjudicator for a reasoned ruling. Preserve all votes. Each axis is binary and reported separately.

1. **Answer** means the correct conclusion with the requested scope and cases is explicitly reached or unambiguously implied. An assertion alone may earn this point. Contradictory conclusions do not.
2. **Complete valid proof** is the primary endpoint. Require the correct conclusion, valid noncircular deductions from the givens, justified theorem hypotheses, and coverage of all necessary cases. Standard results may be invoked when applicable. Missing substantive arguments, counterexamples, unproved key claims and truncated responses fail. Natural-language judgments carry no Lean guarantee.
3. **Style** requires a readable coherent argument with defined notation, no substantive repetition or irrelevant material, and synthetic reasoning for geometry. A correct analytic proof may earn proof credit while losing style. No prescribed answer wrapper earns credit.

## One decision

Report paired wins, losses, totals and changes by axis, topic, level and topic × level. Require **all** of the following for eligibility.

- At least five more complete proofs on the 100 locked problems.
- One-sided exact paired sign test on discordant complete-proof outcomes with p ≤ 0.05. Under the null, each discordance has probability 1/2 of favoring the candidate. Use the inclusive upper tail and p = 1 for no discordances.
- No drop in complete level-5 proofs overall or in any one topic.

The subgroup veto is conservative. Small strata are descriptive and the test cannot establish IMO-level ability. On a failed gate stop, report specific failure patterns, distinguish evidence from hypotheses about capacity or curriculum, and leave the writer alone. Assisted calculator, finite-checker, exact completion and Lean outcomes are separate and receive zero credit in this experiment. Lean checks only a supplied formal statement.
