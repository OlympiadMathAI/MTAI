"""Test the proof sheet's placement rules without a browser or a model."""

from pathlib import Path
import shutil
import subprocess
import unittest


NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(NODE, "Node.js is required to run the reader's JavaScript")
class PaperLayoutTests(unittest.TestCase):
    def run_js(self, checks):
        script = """
            const assert = require("node:assert/strict");
            require("./mtai/reader/layout.js");
            const {fit, place, sorted} = globalThis.PaperLayout;
        """ + checks
        subprocess.run([NODE, "-e", script], cwd=ROOT, check=True, timeout=10)

    def test_fit_respects_small_sheets_and_unbounded_height(self):
        self.run_js("""
            assert.deepEqual(fit({x:999,y:-3,w:48}, 500), {x:390,y:0,w:110});
            assert.deepEqual(fit({x:8,y:9000.7,w:45}, 95), {x:0,y:9001,w:95});
            assert.deepEqual(fit({x:-10,y:50,w:880}, 300), {x:0,y:50,w:300});
            assert.deepEqual(fit({x:10.6,y:8.2,w:201.5}, 420), {x:11,y:8,w:202});
        """)

    def test_two_figures_share_a_row_before_full_width_text(self):
        self.run_js("""
            const first = place([], 225, 120, 500);
            assert.deepEqual(first, {x:0,y:0,w:225});
            const boxes = [{...first,h:120}];
            const second = place(boxes, 225, 80, 500);
            assert.deepEqual(second, {x:239,y:0,w:225});
            boxes.push({...second,h:80});
            assert.deepEqual(place(boxes, 500, 40, 500), {x:0,y:134,w:500});
            assert.deepEqual(place(boxes, 120, 40, 500), {x:239,y:94,w:120});
        """)

    def test_insertion_observes_gaps_above_below_and_to_each_side(self):
        self.run_js("""
            const boxes = [{x:288,y:0,w:112,h:66.2}, {x:0,y:70,w:400,h:30.3},
                           {x:0,y:0,w:110,h:45}];
            assert.deepEqual(place(boxes, 150, 56, 400), {x:124,y:0,w:150});
            assert.deepEqual(place(boxes, 150, 57, 400), {x:0,y:115,w:150});
            assert.deepEqual(place(boxes, 151, 56, 400), {x:0,y:115,w:151});
        """)

    def test_reading_order_is_top_then_left_without_mutation(self):
        self.run_js("""
            const a = {x:40,y:80}, b = {x:80,y:40}, c = {x:20,y:40};
            const original = Object.freeze([a,b,c]);
            assert.deepEqual(sorted(original), [c,b,a]);
            assert.notEqual(sorted(original), original);
        """)
