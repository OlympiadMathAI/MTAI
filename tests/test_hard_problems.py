"""Regression checks for the proof book. Finite examples do not certify proofs."""
import math
import re
import shutil
import subprocess
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARD = ROOT / "lessons" / "hard"
NODE = shutil.which("node")
CHAPTERS = {"A": "algebra", "N": "number-theory", "C": "combinatorics", "G": "geometry"}


def section(code):
    chapter = (HARD / (CHAPTERS[code[1]] + ".md")).read_text(encoding="utf-8")
    return chapter.split("## " + code + "\n", 1)[1].split("\n## ", 1)[0]


class ProofBookTests(unittest.TestCase):
    @unittest.skipUnless(NODE, "Node.js required for the offline book comparison")
    def test_synced_book(self):
        subprocess.run([NODE, "scripts/build_hard_book.cjs", "--check"], cwd=ROOT,
                       check=True, capture_output=True, text=True, timeout=60)

    def test_papers_within_difficulty_bands(self):
        papers = (HARD / "papers.md").read_text(encoding="utf-8").split("\n## Paper ")[1:]
        self.assertEqual(len(papers), 32)
        used = []
        for i, paper in enumerate(papers, 1):
            self.assertTrue(paper.startswith(f"{i:02d}\n"))
            questions = paper.split("<details>")[0]
            self.assertNotIn("<summary>", questions)
            links = re.findall(r"\[Problem (\d)\]\(([-a-z]+)\.md#(h[ancg]\d\d)\)", paper)
            self.assertEqual([x[0] for x in links], list("1234"))
            self.assertCountEqual([x[2][1].upper() for x in links], CHAPTERS.keys())
            for number, chapter, key in links:
                code = key.upper()
                self.assertEqual(chapter, CHAPTERS[code[1]])
                self.assertEqual((int(code[2:]) - 1) // 8, (i - 1) // 8)
                body = section(code)
                prompt = body.split("<details>")[0].strip()
                self.assertIn(f"**{number}.** {prompt}", questions)
                self.assertEqual(re.findall("<summary>(.*?)</summary>", body),
                                 ["Hint 1", "Hint 2", "Solution"])
                used.append(code)
        self.assertCountEqual(used, [f"H{c}{n:02d}" for c in CHAPTERS for n in range(1, 33)])

    def test_imo_years(self):
        links = (HARD / "imo.md").read_text(encoding="utf-8")
        years = re.findall(r"\[(\d{4})\]\(https://www\.imo-official\.org/problems/\1/\)", links)
        self.assertCountEqual(years, [str(i) for i in range(1986, 2026)])

    def test_ha02_interpolation(self):
        points = range(1, 7)

        def value(t):
            return sum(Fraction(1, j) * math.prod(Fraction(t-k, j-k) for k in points if k != j)
                       for j in points)

        for t in [0, 7]:
            self.assertRegex(section("HA02"), rf"P\({t}\)=(?:[^$]*=)?{value(t)}\$")

    def test_hn01_all_triples(self):
        target = Fraction(7, 12)
        triples = []
        for x in range(2, 6):
            remaining = target - Fraction(1, x)
            for y in range(x + 1, int(2 / remaining) + 1):
                if remaining <= Fraction(1, y):
                    continue
                z = 1 / (remaining - Fraction(1, y))
                if z.denominator == 1 and z > y:
                    triples.append((x, y, int(z)))
        self.assertEqual(len(triples), 9)
        self.assertIn("nine triples", section("HN01"))

    def test_hc07_extremal_construction(self):
        signs = list(product((-1, 1), repeat=5))
        columns = [col for col in signs if col[0] == 1]
        for rows in signs:
            positives = [sum(x == y for x, y in zip(col, rows)) for col in columns]
            optimum = sum(max(n, 5-n) for n in positives)
            self.assertEqual(optimum, 55)
        self.assertIn("55", section("HC07"))

    def test_hg04_unit_circle(self):
        # Independent numeric check of the identity. The submitted proof is synthetic.
        a, b, c = [2 * math.sin(k * math.pi / 7) for k in (1, 2, 3)]
        self.assertAlmostEqual(1 / a, 1 / b + 1 / c)
        self.assertIn(r"\frac{1}{AB}=\frac{1}{AC}+\frac{1}{AD}", section("HG04"))
