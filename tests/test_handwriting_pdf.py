"""Exercise browser PDF bounds and extraction without downloading the renderer."""

from pathlib import Path
import shutil
import subprocess
import unittest


NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(NODE, "Node.js is required to run the reader's JavaScript")
class ReaderPdfTests(unittest.TestCase):
    def run_js(self, checks):
        script = """
            const assert = require("node:assert/strict");
            require("./mtai/reader/document.js");
            const {dimensions, pageText, open} = globalThis.ReaderPDF;
        """ + checks
        subprocess.run([NODE, "-e", script], cwd=ROOT, check=True, timeout=10)

    def test_page_scale_is_bounded_even_for_large_coordinates(self):
        self.run_js("""
            assert.deepEqual(dimensions(600,800), {scale:3, w:1800, h:2400});
            assert.equal(dimensions(800000,600000).w, 2400);
            for (const w of [0, -1, Infinity, NaN, 1, 1e12]) {
              assert.throws(() => dimensions(w, 800), /pageSize/);
            }
        """)

    def test_text_layer_preserves_lines_and_does_not_import_partial_pages(self):
        self.run_js(r"""
            assert.equal(pageText([]), "");
            assert.equal(pageText([{str:"x".repeat(60001)}]), "");
            assert.equal(pageText([{str:"Oʻz"}, {str:"bek",hasEOL:true}, {},
                                  {str:"Тўғри\0 $x_1$"}]), "Oʻzbek\nТўғри $x_1$");
        """)

    def test_invalid_uploads_rejected_before_loading_pdfjs(self):
        self.run_js("""
            (async () => {
              await assert.rejects(open({size:0}), /pdfSize/);
              await assert.rejects(open({size:33554433}), /pdfSize/);
              await assert.rejects(open({size:3,arrayBuffer:async () => [1,2,3]}), /badPDF/);
            })().catch(e => {console.error(e); process.exitCode = 1;});
        """)
