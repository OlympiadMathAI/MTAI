from collections import Counter
from dataclasses import replace
import re
import unittest
from xml.etree import ElementTree as ET

from scripts import build_run_history as chart


SVG = "{http://www.w3.org/2000/svg}"


class RunHistoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = chart.history()
        cls.entries = {e.id: e for _, rows in cls.groups for e in rows}

    def test_coverage_and_matched_changes(self):
        expected = {"R1", "R1b", "R2", "P3", "P4", "B5", "L5", "OP"}
        expected.update(f"D{i:02}" for i in range(1, 15))
        expected.update(f"{i:03}" for i in range(1, 27))
        self.assertFalse(expected - self.entries.keys())
        self.assertEqual(len(self.entries), sum(len(rows) for _, rows in self.groups))
        # A gain on the whole test can hide a loss on its hardest subset.
        self.assertAlmostEqual(self.entries["B5"].delta, 100 * 13 / 173)
        self.assertEqual(self.entries["L5"].delta, -7.5)
        self.assertEqual(self.entries["025"].delta, 31.25)
        self.assertEqual(self.entries["026"].delta, 0)

    def test_missing_scores_are_distinct_from_ties(self):
        for key in ("015", "020", "D08", "D14"):
            row = self.entries[key]
            with self.subTest(key=key):
                self.assertIsNone(row.delta)
                self.assertNotEqual(row.difference(), self.entries["026"].difference())
        self.assertEqual(self.entries["D08"].after, 62)
        self.assertEqual(self.entries["D14"].score(self.entries["D14"].after), "0/15")
        self.assertEqual(self.entries["014"].kind, "Provisional")

    def test_line_points_on_fixed_tests(self):
        lines = {(title, n): [value for _, value in points]
                 for title, _, n, points in chart.matched_lines(self.groups)}
        self.assertEqual(lines["Report 002", 160], [87, 84, 61])
        self.assertEqual(lines["Planner RL 001", 72], [59, 64, 64])
        self.assertEqual(lines["Mixed 022–024", 24], [12, 13, 13, 12])
        self.assertEqual(lines["Mixed 026", 32], [0, 23, 23])

    def test_disconnected_comparisons_cannot_form_a_line(self):
        for key, changes in (("R2", {"total": 161}), ("R2", {"reference": "Other"}),
                             ("023", {"before": 12}),
                             ("024", {"measure": "Different endpoint"})):
            groups = [(title, [replace(e, **changes) if e.id == key else e for e in rows])
                      for title, rows in self.groups]
            with self.subTest(key=key), self.assertRaises(ValueError):
                chart.matched_lines(groups)

    def test_checker_panels_exclude_training_results(self):
        directory = chart.ROOT / "docs/evaluations"
        older = chart.checker_scores(directory, "025")
        newer = chart.checker_scores(directory, "026")
        self.assertEqual(older["Digit"], ("20/32", "5/16", "1/8"))
        self.assertEqual(newer["Mixed 025 digit"], ("54/64", "23/32", "10/16"))
        self.assertEqual(newer["Seed 42"], newer["Seed 137"])
        self.assertEqual(newer["Seed 2027"], ("50/64", "19/32", "9/16"))

    def test_invalid_comparisons(self):
        for changes in (dict(total=0), dict(before=-1), dict(after=33), dict(before=True),
                        dict(before=None), dict(after=None, candidate=""), dict(kind="Unscored"),
                        dict(source="../README.md"), dict(change="cell | spill")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                chart.validate(replace(self.entries["026"], **changes), chart.ROOT / "docs/evaluations")

    def test_accessible_deterministic_images(self):
        for render in (chart.render_history, chart.render_register):
            with self.subTest(image=render.__name__):
                svg = render(self.groups)
                self.assertEqual(svg, render(self.groups))
                root = ET.fromstring(svg)
                self.assertEqual(root.tag, SVG + "svg")
                self.assertEqual(root.get("role"), "img")
                for tag in ("title", "desc"):
                    self.assertTrue(root.findtext(SVG + tag))
                ids = {node.get("id") for node in root.iter() if "id" in node.attrib}
                self.assertTrue(set(root.get("aria-labelledby", "").split()) <= ids)

    def test_register_preserves_every_numerator_and_denominator(self):
        expected = Counter(f"{value}/{row.total}" for row in self.entries.values()
                           for value in (row.before, row.after) if value is not None)
        svg = ET.fromstring(chart.render_register(self.groups))
        labels = " ".join(node.text or "" for node in svg.iter(SVG + "text"))
        self.assertFalse(expected - Counter(re.findall(r"\b\d+/\d+\b", labels)))

    def test_new_rows_and_extreme_changes_stay_on_canvas(self):
        groups = [(title, list(rows)) for title, rows in self.groups]
        studies = groups[-1][1]
        for before, after in ((0, 32), (32, 0)):
            studies.append(replace(self.entries["026"], id=f"{len(studies)+1:03}",
                                   before=before, after=after))
        for render in (chart.render_history, chart.render_register):
            with self.subTest(image=render.__name__):
                root = ET.fromstring(render(groups))
                _, _, width, height = map(float, root.get("viewBox").split())
                labels = list(root.iter(SVG + "text"))
                self.assertIn(studies[-1].id, {label.text for label in labels})
                for label in labels:
                    self.assertTrue(0 <= float(label.get("x")) <= width, label.text)
                    self.assertTrue(0 <= float(label.get("y")) <= height, label.text)

    def test_table_links_every_score_to_its_report(self):
        markdown = chart.render_markdown(self.groups)
        self.assertEqual(markdown, chart.render_markdown(self.groups))
        for key, row in self.entries.items():
            with self.subTest(key=key):
                label = f"{row.name} {key}" if key.isdigit() else f"{key} · {row.name}"
                matches = [line for line in markdown.splitlines()
                           if line.startswith(f"| [{label}]({row.source})")]
                self.assertEqual(len(matches), 1)
                report, change, measure, left, right, delta, _ = matches[0].strip("|").split("|")
                self.assertIn(row.kind, report)
                self.assertEqual(change.strip(), row.change)
                self.assertEqual(measure.strip(), row.measure)
                for score, cell in ((row.before, left), (row.after, right)):
                    if score is None:
                        self.assertNotIn("/", cell)
                    else:
                        self.assertIn(f"{score}/{row.total}", cell)
                self.assertEqual(delta.strip(), "—" if row.delta is None else f"{row.difference()} pp")
