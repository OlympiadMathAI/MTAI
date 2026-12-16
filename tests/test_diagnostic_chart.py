import contextlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET

from scripts import build_diagnostic_chart as chart


SVG = "{http://www.w3.org/2000/svg}"


class DiagnosticChartTests(unittest.TestCase):
    def test_checked_in_svg_matches_source(self):
        chart.main(["--check"])
        self.assertEqual(chart.OUTPUT.read_bytes(), chart.render().encode("utf-8"))

    def test_accessible_labels_and_exact_counts(self):
        root = ET.fromstring(chart.render())
        self.assertEqual(root.attrib["role"], "img")
        self.assertEqual(root.attrib["aria-labelledby"].split(),
                         [root.find(SVG + tag).attrib["id"] for tag in ("title", "desc")])
        description = root.findtext(SVG + "desc")
        groups = root.findall(SVG + "g")
        self.assertEqual(len(groups), len(chart.ROWS))
        for g, (study, measure, before, after, total) in zip(groups, chart.ROWS, strict=True):
            self.assertIn(f"{study}. {measure}. Before {before} of {total}, after {after} of {total}.", description)
            labels = [t.text for t in g.findall(SVG + "text")]
            self.assertEqual(labels, [study, measure, f"{before}/{total}", f"{after}/{total}",
                                      f"{after-before:+}" if before != after else "0"])
            for count, color in ((before, chart.BEFORE), (after, chart.AFTER)):
                widths = [float(r.attrib["width"]) for r in g.findall(SVG + "rect") if r.attrib["fill"] == color]
                self.assertEqual(len(widths), int(count != 0))
                self.assertAlmostEqual(sum(widths), chart.SPAN*count/total, delta=.00051)

    def test_new_rows_extend_the_canvas_and_handle_a_loss(self):
        extra = ("Test & example", "x < y", 4, 1, 4)
        root = ET.fromstring(chart.render((*chart.ROWS, extra)))
        self.assertEqual(int(root.attrib["height"]),
                         int(ET.fromstring(chart.render()).attrib["height"]) + chart.ROW_HEIGHT)
        labels = [t.text for t in root.findall(SVG + "g")[-1].findall(SVG + "text")]
        self.assertEqual(labels, [*extra[:2], "4/4", "1/4", "-3"])

    def test_invalid_rows_rejected(self):
        for row in (("", "Test", 0, 0, 1), ("X", "", 0, 0, 1), ("X", "Y", 0, 0, 0),
                    ("X", "Y", -1, 0, 3), ("X", "Y", 1, 4, 3), ("X", "Y", True, 0, 2)):
            with self.subTest(row=row), self.assertRaises(ValueError):
                chart.render([row])

    def test_check_never_repairs_stale_or_missing_files(self):
        with TemporaryDirectory() as tmp, contextlib.redirect_stderr(io.StringIO()):
            path = Path(tmp) / "diagnostics.svg"
            for stale in (None, b"outdated"):
                if stale is not None:
                    path.write_bytes(stale)
                with self.assertRaises(SystemExit) as error:
                    chart.main(["--check"], output=path)
                self.assertEqual(error.exception.code, 1)
                self.assertEqual(path.read_bytes() if path.exists() else None, stale)
            chart.main([], output=path)
            chart.main(["--check"], output=path)


if __name__ == "__main__":
    unittest.main()
