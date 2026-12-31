# Editing the hard problem collection

The [four chapters](../../lessons/hard/README.md) are the source of truth.
Each contains 32 problems. Preserve the IDs so links in club notes keep
working. Edit the appropriate chapter, then rebuild the mixed papers and
the single-file reader. Keep the reasoning in English. Describe any
prerequisite beyond standard school mathematics.

## How to review a problem

1. Solve the problem independently. Check edge cases, implied assumptions,
   existence, uniqueness, the converse and equality cases where relevant.
   For an extremum, check both the bound and a construction that attains it.
2. Compare the underlying idea with the other three chapters. A change of
   numbers, names or setting alone does not earn a separate place.
3. In the first hint point to a useful observation. In the second give a
   way past the main obstacle. Put the full argument in the solution.
4. Use plain paragraphs, dollar-delimited inline TeX, then three separate
   details blocks in order. Follow [HA01](../../lessons/hard/algebra.md#ha01)
   for the markup. Keep claims about difficulty modest. The bands are
   editorial choices and have no contest-score calibration.

## Rebuild

Use Node.js 22 from the repository root. For a fresh render, save the
[pinned KaTeX distribution](https://cdn.jsdelivr.net/npm/katex@0.19.6/dist/katex.min.js)
as `.cache/lesson-tools/katex-0.19.6.cjs`. The builder checks its SHA-384
digest before loading the file. The value matches the [browser distribution
integrity hash](https://katex.org/docs/browser.html) for 0.19.6.

```text
node scripts/build_hard_book.cjs --build
node scripts/build_hard_book.cjs --compare
node scripts/build_hard_book.cjs --check
```

- `--build` typesets the formulas locally using KaTeX with strict parsing
  and writes [the papers](../../lessons/hard/papers.md) and the
  [standalone HTML book](../../lessons/hard/MTAI-hard.html). Only MathML
  and its TeX annotations go into the book. Students need no downloads
  beyond that file.
- `--compare` renders from scratch and compares both outputs without writing.
- `--check` works without KaTeX or a network connection. It extracts the
  saved formula renderings by TeX annotation, rebuilds the book in memory
  and checks it against the chapters and reader template. Run `--compare`
  as well to catch incorrect MathML paired with a correct annotation.

[The tests](../../tests/test_hard_problems.py) check that each problem
appears once, prompts match, bands are preserved and each paper covers
all four subjects. They include selected independent mathematical spot
checks. These checks cannot establish correctness of an entire proof.
Check the reader in a browser after changing the template, including
navigation, hints, hidden solutions and print controls.
