"""Student packet consistency and finite checks of selected classroom examples."""

import json
from itertools import combinations, combinations_with_replacement
from math import gcd
import unittest

from scripts.build_camp_handouts import (
    BASE, COMPANIONS, FOLDER, GRAPH_DIR, GRAPH_KEY, GRAPH_PACKET, MANIFEST,
    PACKET, READINGS, SHEETS, SIRIUS, chapter, document, record, tex,
)


class CampHandouts(unittest.TestCase):
    def test_chapters_and_archive(self):
        prompts = []
        archive = (FOLDER / "archive.md").read_text(encoding="utf-8")
        index = (GRAPH_DIR / "README.md").read_text(encoding="utf-8")
        self.assertEqual(len(SHEETS), 6)
        self.assertEqual(len(COMPANIONS), 6)
        self.assertEqual(len(READINGS), 8)
        for (name, code, *_), (_, source) in zip(SHEETS, COMPANIONS):
            _, _, tasks = chapter(FOLDER / (name + ".md"), code, 6)
            prompts.extend(p for p, _, _ in tasks)
            self.assertIn(f"]({source})", archive)
            self.assertIn(f"]({name}.md", archive)
        self.assertEqual(archive.count("<details>"), 4)
        for i, (_, source) in enumerate(READINGS, 1):
            name = f"{i:02}.md"
            title, _, tasks = chapter(GRAPH_DIR / name)
            self.assertTrue(title.startswith(f"Graphs {i}. "))
            self.assertIn(f"]({name})", index)
            self.assertIn(f"]({SIRIUS + source})", index)
            for p, hint, _ in tasks:
                prompts.append(p)
                tex(hint)
        self.assertEqual(len(prompts), 100)
        self.assertEqual(len({" ".join(p.casefold().split()) for p in prompts}), 100)

    def test_print_revision_and_destinations(self):
        # Building checks pagination and the actual links with pdfinfo. CI
        # can check the resulting hashes without fetching a TeX distribution.
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        packets = [PACKET, GRAPH_PACKET, GRAPH_KEY]
        self.assertEqual(set(manifest), {p.name for p in packets})
        for packet, count in zip(packets, [36, 64, 64]):
            data = packet.read_bytes()
            self.assertTrue(data.startswith(b"%PDF-"))
            self.assertTrue(data.rstrip().endswith(b"%%EOF"))
            self.assertEqual(record(packet, data), manifest[packet.name], packet.name)
            content = document(packet)
            answers = packet == GRAPH_KEY
            self.assertEqual(content.count(r"\task{"), count)
            self.assertEqual(content.count(r"\textit{Solution.}"), count if answers else 0)
            if not answers:
                self.assertEqual(content.count(r"\reading{"), 6 if packet == PACKET else 8)
        for name, *_ in SHEETS:
            self.assertIn(BASE + name + ".md", document(PACKET))
        student, key = document(GRAPH_PACKET), document(GRAPH_KEY)
        for i in range(1, 9):
            self.assertIn(BASE + f"graphs/{i:02}.md", student)
            for p, hint, proof in chapter(GRAPH_DIR / f"{i:02}.md")[2]:
                self.assertIn(p, student)
                self.assertIn(p, key)
                self.assertNotIn(hint, student)
                first = proof.split("\n\n")[0]
                self.assertIn(first, key)
                self.assertNotIn(first, student)

    def test_graphs_8_one_extra_road(self):
        for n in range(3, 7):
            edges = list(combinations(range(n), 2))
            triangles = [set(combinations(t, 2)) for t in combinations(range(n), 3)]
            for extra, expected in [(0, 0), (1, n // 2)]:
                counts = (sum(t.issubset(graph) for t in triangles)
                          for graph in combinations(edges, n*n//4 + extra))
                self.assertEqual(min(counts), expected)

    def test_a6_boards(self):
        # For each pair whose product is -36, try all multiplicities.
        for n in range(3, 80):
            sums = (r*x - (n-r)*(36//x) - (x - 36//x)
                    for x in range(1, 37) if 36 % x == 0 for r in range(1, n))
            self.assertEqual(0 in sums, any((n-2) % p == 0 for p in [2, 5, 13, 37]))

    def test_n6_divisibility_and_order(self):
        for a in range(4):
            for b in range(4):
                n = 3**a * 37**b
                self.assertEqual(pow(10, n, 9*n) == 1, a > 0 or b == 0)
                if a:
                    self.assertEqual(pow(10, n, 37**(b+1)), 1)
                    self.assertNotEqual(pow(10, n, 37**(b+2)), 1)

    def test_z6_short_extremal_rows(self):
        for n in range(6, 10):
            def safe(row):
                return all(sum(part) % n for size in range(1, len(row)+1)
                           for part in combinations(row, size))

            actual = {row for row in combinations_with_replacement(range(1, n), n-2)
                      if safe(row)}
            predicted = {tuple(sorted([x]*(n-3) + [x*k % n]))
                         for x in range(1, n) if gcd(x, n) == 1 for k in [1, 2]}
            self.assertEqual(actual, predicted)
