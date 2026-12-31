"""Regression checks for the public education library. No model or network required."""
from itertools import combinations_with_replacement
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from scripts import build_lessons as library


class LessonLibraryTests(unittest.TestCase):
    def test_case_assignment_is_bijective(self):
        ids = [library.sample_index(v, p) for v in range(100) for p in range(5)]
        self.assertEqual(sorted(ids), list(range(500)))

    def test_all_questions_and_public_files(self):
        # Reconstruct each case with the subject modules' arithmetic assertions.
        # Compare the decompressed book, visible sample pages and topic index.
        library.publish(check=True)

    def test_every_topic_has_navigation_and_five_solutions(self):
        pages = list(library.LIBRARY.glob("[ANCG][0-9][0-9].md"))
        self.assertEqual(len(pages), 100)
        for path in pages:
            content = path.read_text(encoding="utf-8")
            self.assertIn("# " + path.stem + " · ", content)
            self.assertEqual(content.count("<details>"), 10)
            self.assertEqual(content.count("</details>"), 10)
            self.assertEqual(content.count("### Exercise "), 4)
            for url in re.findall(r"\]\(([^)]+)\)", content):
                if "://" not in url:
                    self.assertTrue((path.parent / url).is_file(), url)

    def test_workshop_bounds(self):
        triples = [p for p in combinations_with_replacement(range(1, 42), 3) if sum(p) == 41]
        self.assertEqual(max(x*y*z for x,y,z in triples), 2548)
        self.assertEqual(min(sum(x*x for x in p) for p in triples), 561)
        self.assertEqual(min(sum(x*x for x in p) for p in
                             combinations_with_replacement(range(1, 55), 4) if sum(p) == 54), 730)
        self.assertEqual([n for n in range(4, 22) if (n*n+2*n+3) % (n-3) == 0],
                         [4, 5, 6, 9, 12, 21])
        self.assertEqual([n for n in range(1, 44) if not (n*n+41) % (n+2)
                          and not (n**3+38) % (n+2)], [1, 3, 13])
        for end, step, cap, maximum in [(24, 2, 1, 12), (36, 3, 1, 24), (40, 2, 2, 30)]:
            chains = {}
            for n in range(1, end + 1):
                root = n
                while root % step == 0:
                    root //= step
                chains.setdefault(root, []).append(n)
            self.assertEqual(sum(min(len(c), cap) for c in chains.values()), maximum)
            self.assertTrue(all(sum(x > end-maximum for x in c) <= cap for c in chains.values()))

    @unittest.skipUnless(shutil.which("node"), "Node is optional for reader tests")
    def test_printable_sheet_partition(self):
        node = shutil.which("node")
        major = int(subprocess.check_output([node, "-v"], text=True).split(".")[0].lstrip("v"))
        if major < 18:
            self.skipTest("Reader test needs Node 18+")
        subprocess.run([node, str(Path(__file__).with_name("check_lesson_reader.mjs"))],
                       check=True, timeout=60)


if __name__ == "__main__":
    unittest.main()
