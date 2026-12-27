# MTAI and EMTAI · Roadmap

[Lessons](../lessons/README.md) · [Teacher guide](../lessons/oqituvchi.md) · [Research overview](EMTAI.md) · [Project status](STATUS.md) · [Contribute](../CONTRIBUTING.md)

## MTAI · Math Olympiad education

[MTAI](https://github.com/OlympiadMathAI/MTAI/tree/MTAI) helps students in
the Uzbek community learn to solve problems independently and explain why
each step works. We publish free lessons in English for individual study
and math clubs.

| Stage | Work | How we’ll check it |
| --- | --- | --- |
| Published | [Four introductory lessons](../lessons/README.md) and a [45-minute club activity](../lessons/oqituvchi.md) | Each lesson includes a worked proof, a common mistake and two exercises with separate hints and solutions. |
| Next | Ask students where they got stuck and teachers which examples would help. | Group feedback by lesson. Revisit each disputed step and explain any correction. |
| Proposed lessons | Explore algebraic bounds, divisibility, invariants and inscribed angles. | For each topic, list prerequisites, explain how to find the key idea and give a complete proof with independent practice. |
| Mixed practice | Give students a set of problems without naming the method in advance. | Include optional hints, worked solutions and discussion questions about how to choose a method. |

[Point out an unclear step or suggest a topic](https://github.com/OlympiadMathAI/MTAI/issues/new?template=dars.yml).
Issues are public. Please leave out personal details.

## EMTAI · Experimental MTAI

**Can a small language model learn when a proof step applies and use that
knowledge to finish an unfamiliar proof?** [EMTAI](https://github.com/OlympiadMathAI/MTAI/tree/EMTAI) develops the solver and runs
experiments and evaluations. See the [research overview](EMTAI.md) and the
[detailed research plan and history](EMTAI-ROADMAP.md).

| Stage | Work | Decision |
| --- | --- | --- |
| Completed | [Proof 001](evaluations/proof-001.md) missed promotion. [Proof 002](evaluations/proof-002.md) stopped at development. | Keep Run 001 as the default solver. Both studies remain closed. |
| In preparation | [Step 001](evaluations/step-001.md) has 24 proposed training questions. Collect original Qwen attempts and locate the first invalid deduction after a sound argument. | Retain only cases where reviewers can explain why changing a hypothesis reverses the valid step. |
| Planned | Register fresh problem families, budgets, selection rules and stop conditions. Compare original Qwen, supervised correct steps and step-level preference training. | Grade complete unaided proofs blind. Report paired outcomes by topic and difficulty. Only a passing development result can open the new locked panel. |
| Conditional | Repeat the method on a larger model with new data and its own baselines. | Proceed only after a successful locked comparison. Report tool-assisted results separately throughout. |

## How the two branches work together

A misconception from a lesson can suggest a research question. Use a fresh
example to test it. Exclude published exercises, worked answers and public
feedback from held-out evaluations. Keep private submissions and model
responses out of public issues. A research result can inspire a lesson once
independent reviewers have checked the mathematics and the explanation.

The lesson sequence can grow while an experiment is on hold. Learning
outcomes and model scores are tracked separately. Neither track has a
promised release date or accuracy target.
