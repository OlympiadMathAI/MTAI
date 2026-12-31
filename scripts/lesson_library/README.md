# Building the MTAI practice library

This folder contains the four subject modules and the offline book template.
The [published index](../../lessons/library/README.md) links to version 001
of every topic. The [teacher guide](../../lessons/practice-guide.md) explains
the complete book.

Use the project's existing Python environment. From the repository root,
run the following commands in that environment.

```sh
python scripts/build_lessons.py
python scripts/build_lessons.py --check
node tests/check_lesson_reader.mjs
```

The builder needs only the Python standard library. Keep assertions enabled.
The optional reader test uses Node 18 or newer and no external packages.
It executes the reader's decompression and worksheet logic against the
published file. No network or model access is involved.

## Editing

- Edit the subject module or reader template and then regenerate. Hand edits
  to the published pages or embedded data will fail the consistency check.
- Each subject supplies 25 topics in order. A topic provides a title, a level
  from 1 to 4, prerequisites, the idea, a common mistake and a function from
  case index to question, hint and worked solution. Use single-line Unicode
  text. Keep the hint separate from the answer.
- A topic has 500 cases. Version and position are zero-based internally.
  The case index is 73 times (5 times the version plus the position), modulo
  500. Since 73 and 500 are coprime, each case appears once. Position zero is
  the example. Positions one through four are exercises.
- Preserve existing assignment codes when revising a lesson. Review the
  smallest, largest and exceptional cases and the reasoning for each branch.
  Use original material, separate from the model datasets and held-out tests.

## Counting and checking

The book contains 100 topics, each with 100 versions. A new version usually
changes the numbers. Some also change the outcome or which cases apply.
The 10,000 examples and 40,000 exercises have distinct question strings
after normalizing Unicode, case and whitespace. This is a text check.
Many examples intentionally share the same mathematical structure.

The 5,000 eight-question sheets rearrange the 40,000 exercises. Each sheet
takes two different topics per subject. The reader test checks the full
partition and rules out repeated exercise IDs. The four introductory lessons
and the twelve proof workshop exercises are outside these counts.

Each subject module runs checks on its generated parameters or answers.
Depending on the topic, these use exact fractions, enumeration, algebraic
identities, recurrences or geometric feasibility conditions. They do not
grade prose. The four difficulty labels reflect an editorial judgment.

The book embeds a compressed JSON block and SHA-256 digest per topic. The
reader decompresses topics as needed and inserts lesson text using DOM
text nodes. There are no remote scripts, fonts, tracking or answer uploads.
The build check compares every decoded row to regenerated content, so
different compatible compression libraries can produce valid builds.
