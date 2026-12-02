# Presentation notes

MTAI's presentation takes structural inspiration from established math and AI
projects. The wording, diagram, examples, and project identity are specific to
MTAI. These references are not endorsements or claims of affiliation.

| Reference | Useful pattern | MTAI's application |
|---|---|---|
| [Qwen2.5-Math](https://github.com/QwenLM/Qwen2.5-Math) | Identify the model family, provide direct resource links, then show a runnable quick start. | State the exact 1.5B base and LoRA relationship prominently; give separate solver and verifier entry points. |
| [mathlib4](https://github.com/leanprover-community/mathlib4) | Keep installation and usage visible; link detailed documentation and contribution guidance. | Keep the homepage concise and move training, architecture, and verifier details into dedicated guides. |
| [LeanDojo](https://github.com/lean-dojo/LeanDojo) | Describe concrete capabilities and make reproducibility part of issue reporting. | Explain what each stage consumes and produces; save run artifacts and show measured results with their limits. |
| [Lean 4](https://github.com/leanprover/lean4) | Provide direct routes to installation, learning material, examples, and development documentation. | Make the smallest working proof check easy to find and link official Lean resources. |

The original LeanDojo README now directs new users to
[LeanDojo-v2](https://github.com/lean-dojo/LeanDojo-v2). It was reviewed for
presentation, not selected as an MTAI dependency. The initial MTAI checker uses
Lean's standard distribution; it does not require LeanDojo or mathlib.

## Editorial choices

- Lead with the three roles: optional ideas, local candidate generation, formal
  proof checking. Explain what each role can establish.
- Keep commands short and reproducible. Link deeper instructions instead of
  putting environment recovery notes before the first example.
- Identify results by report and sample size. Separate the base model's published
  capabilities from measurements of MTAI's own adapter.
- Use badges only for real, inspectable facts or active checks. Avoid invented
  accuracy, licensing, community, or production-readiness claims.
- Keep a visible roadmap so planned research does not look like a shipped feature.

Sources reviewed on 2 December 2026.
