"""Student packet consistency and finite checks of selected classroom examples."""

from itertools import combinations, combinations_with_replacement
from math import gcd
import re
import unittest

from scripts.build_camp_handouts import BASE, COMPANIONS, FOLDER, PACKET, SHEETS, read_sheet, source_hash


class CampHandouts(unittest.TestCase):
    def test_six_chapters_and_archive(self):
        prompts = []
        archive = (FOLDER / "archive.md").read_text(encoding="utf-8")
        self.assertEqual(len(SHEETS), 6)
        self.assertEqual(len(COMPANIONS), 6)
        for (name, code, *rest), (_, source) in zip(SHEETS, COMPANIONS):
            _, _, tasks = read_sheet(name, code)
            prompts += [" ".join(body.casefold().split()) for _, body in tasks]
            self.assertIn(f"]({source})", archive)
            self.assertIn(f"]({name}.md", archive)
            text = (FOLDER / (name + ".md")).read_text(encoding="utf-8")
            self.assertEqual(text.count("$") % 2, 0)
            self.assertNotIn(r"\operatorname", text)
            for plain in text.split("$")[2::2]:
                self.assertFalse(plain[:1].isalnum(), (code, plain[:15]))
        self.assertEqual(len(set(prompts)), 36)
        self.assertEqual(archive.count("<details>"), 4)

    def test_packet_revision_and_footer_destinations(self):
        data = PACKET.read_bytes()
        self.assertTrue(data.startswith(b"%PDF-"))
        self.assertEqual(len(re.findall(rb"/Type /Page\b", data)), 6)
        self.assertIn(source_hash().encode(), data, "Rebuild the student packet")
        links = [x.decode("ascii") for x in re.findall(rb"/URI \(([^)]+)\)", data)]
        expected = []
        for (name, *_), (_, source) in zip(SHEETS, COMPANIONS):
            expected.extend((source, BASE + name + ".md"))
        self.assertEqual(links, expected)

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
