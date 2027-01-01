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
| Published | [100 practice topics](../lessons/library/README.md) across four subjects and [four proof workshops](../lessons/workshops.md) | Check the topic prerequisites, hints, worked solutions and common mistakes. Each workshop asks students to adapt an idea across three problems. |
| Published | [Offline practice book and classroom guide](../lessons/practice-guide.md) | Each of the 40,000 exercises appears once among 5,000 mixed sheets. Teachers can print questions and keys separately. |
| Published | [128 hard proof problems](../lessons/hard/README.md) with hints and complete solutions | The 32 mixed papers each include one problem per subject. Use them to practice choosing a method independently. |
| Local prototype | [Handwriting reader](../lessons/handwriting.md) | Review a multi-page solution section by section in English or Uzbek. Keep drawings and unread sections as images. Measure skipped lines, bad cuts and transcription errors on real notebooks before adding proof feedback. |
| Published | [Graph theory](../lessons/handouts/graphs/README.md) | Eight one-page sheets lead from parity to extremal graphs. Collect students’ first attempts at the last two problems on each sheet to judge the difficulty. |
| Published | [Math circle handouts](../lessons/handouts/README.md) | Four classes and two projects connect 36 questions to Sirius and Tournament of the Towns sources. Try a written submission and a revision before the final presentation. |
| Next | Ask students which steps were unclear and teachers which topics need more explanation. | Review feedback by assignment code and correct the source lesson before regenerating its versions. |
| Further lessons | Use that feedback to choose new proof techniques and illustrated geometry activities. | Ask whether students can justify each step after one assumption changes. |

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
