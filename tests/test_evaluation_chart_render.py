"""Check public rendering semantics without model or private evaluation access."""
import importlib.util
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_evaluation_chart import build_table, render
from evaluation_progress_data import load_series


class EvaluationChartRenderTests(unittest.TestCase):
    def test_future_labels_and_report_paths_preserve_markdown_table(self):
        row = dict(load_series(ROOT)[0], label="New | [set]", scope="line one\nline two",
                   candidate_label="<model>", report="docs/evaluations/report (new).md")
        table = build_table([row])
        self.assertIn(r"[New \| \[set\]](report%20%28new%29.md)", table)
        self.assertIn("line one line two", table)
        self.assertIn("&lt;model&gt;", table)

    def test_table_includes_all_comparisons_and_retained_denominators(self):
        rows = load_series(ROOT)
        table = build_table(rows)
        for row in rows:
            self.assertIn(f'[{row["label"]}]({Path(row["report"]).name})', table)
            self.assertIn(f'{row["base_correct"]}/{row["total"]}', table)
            self.assertIn(f'{row["candidate_correct"]}/{row["total"]}', table)
            self.assertIn(f'{row["delta_pp"]:+.2f}', table)
        self.assertIn("not a single accuracy trend", table)

    @unittest.skipUnless(importlib.util.find_spec("matplotlib"), "Optional chart dependency not installed")
    def test_svg_reproducible_and_contains_scores_without_dates(self):
        rows = load_series(ROOT)
        first = render(rows, ROOT)
        self.assertEqual(first, render(rows, ROOT))
        svg = ET.fromstring(first)
        content = " ".join(svg.itertext())
        self.assertNotIn("{http://purl.org/dc/elements/1.1/}date", [node.tag for node in svg.iter()])
        for row in rows:
            self.assertIn(f'{row["base_correct"]}/{row["total"]} → {row["candidate_correct"]}/{row["total"]}', content)
        self.assertIn("never separate reports", content)


if __name__ == "__main__":
    unittest.main()
