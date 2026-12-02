# Report 001 — First harder-math evaluation

Evaluation completed on **30 November 2026**. This is a public summary of the
preserved local report; it does not contain the private run logs or raw archive.

## Results

| Metric | Fine-tuned model | Original base |
|---|---:|---:|
| Numerical answers | 3/6 | 2/6 |
| Complete proofs | 0/2 | 0/2 |
| Complete solutions | **3/8 (37.5%)** | **2/8 (25%)** |
| Required solution markers | 0/8 | 0/8 |

Both models solved the algebra and triangle-center geometry questions. The
fine-tuned model also solved the bounded-composition counting question. Both
failed modular arithmetic, conditional probability, recurrence and the two proof
problems. Correct conclusions with invalid proofs received no complete-proof
credit. The fine-tuned responses showed repetition in four cases, damaged
notation in three and token-limit termination in three.

## Model and training

- Base: `Qwen/Qwen2.5-Math-1.5B-Instruct`.
- Base revision: `aafeb0fc6f22cbf0eaeed126eff8be45b0360a35`.
- Adapter SHA256: `10f3cad08177d8130e4d3d6b13e6fd80fe677ce7e0c75197c9e68d156481e487`.
- Soup 0.78.0 fine-tuning on a free Kaggle T4, one epoch, LoRA rank 16.
- Selected 500 NuminaMath-1.5 proof examples: 450 were passed to Soup, which used
  405 for optimizer training and 45 for internal validation. The other 50 stayed
  externally held out.

## Evaluation method

Six locally authored contest-style numerical questions and the first two saved
held-out proof questions were fixed before generation. Each variant received the
same prompt tokens and one scored response per question. The unmerged LoRA was
enabled for the trained model and disabled for the baseline.

Generation used offline CPU FP32, six threads, greedy decoding and a 1,024-token
limit, with no Gemini calls or code-execution tools. Thirteen completed responses
were retained after the original session became unavailable; the unchanged runner
resumed the unfinished fourteenth response and then completed the remaining two.
No completed alternatives were selected or discarded. Elapsed times were not a
controlled speed benchmark.

All sixteen responses were reviewed against checked references. A second
assistant review, blinded to model labels, agreed on all answer, reasoning and
complete-solution grades. This is assistant assessment, not formal proof
verification. Formatting and termination were scored separately from mathematics.

The private Kaggle evaluation upload succeeded, but the free GPU request stayed
queued and was cancelled after the CPU evaluation finished. These scores contain
no GPU replication results.

## Limits and follow-up

Eight deliberately selected questions are too few to establish general accuracy
or statistically reliable training improvement. No normalized exact question
overlap was found in the fine-tuning training inputs, but paraphrases and
pretraining contamination were not ruled out. One supplied dataset reference
proof was incorrect; grading used a separately checked reference.

A later preparation audit corrected token-length counting for modern tokenizer
return values. The existing adapter and these results were not changed. Further
training should use independently checked data, preserve evaluation exclusions and
produce a new report rather than replacing Report 001.

The complete local snapshot is `reports/report-001-2026-11-30/`; its manifest
identifies the retained questions, responses, grades and verification hashes.
