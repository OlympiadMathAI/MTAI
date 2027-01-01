"""Check that a reviewed group of scan sections is one paper edit."""

from pathlib import Path
import shutil
import subprocess
import unittest


NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(NODE, "Node.js is required to run the reader's JavaScript")
class PaperBatchTests(unittest.TestCase):
    def test_batch_appends_in_order_and_undo_restores_the_draft(self):
        # Only the layout inputs used by the editor matter here. Fixed heights
        # let us check placement independent of the installed browser fonts.
        script = r"""
            const assert = require("node:assert/strict");
            require("./mtai/reader/layout.js");
            require("./mtai/reader/paper.js");
            class Element {
              constructor(tag) {
                this.tag = tag;
                this.style = {};
                this.children = [];
                this.classList = {toggle(){}, remove(){}};
                this.offsetHeight = 40;
              }
              remove() {
                if (this.parent) this.parent.children = this.parent.children.filter(b => b !== this);
              }
              append(child) {
                child.remove();
                child.parent = this;
                this.children.push(child);
              }
              replaceChildren() { this.children = []; }
              querySelectorAll(tag) { return this.children.filter(b => b.tag === tag); }
              setAttribute(key, value) { this[key] = value; }
            }
            globalThis.document = {createElement: tag => new Element(tag)};
            globalThis.window = {};
            globalThis.ResizeObserver = class { observe() {} };
            const surface = new Element("div"), editor = new Element("textarea");
            surface.parentElement = {scrollTop:0, clientHeight:120};
            surface.clientWidth = 500;
            const paper = PaperEditor(surface, editor, null, key => "uz/" + key, () => {});
            paper.reset();
            paper.addText("draft", {x:0, y:140, w:300});
            const figure = new Element("canvas");
            paper.review(true);
            assert.equal(paper.addBatch([{text:"   "}]), 0);
            assert.equal(paper.reviewing, true);
            assert.equal(paper.addBatch([
              {text:"first"}, {canvas:figure, fraction:0.5}, {text:""}, {text:"last"}
            ]), 3);
            assert.equal(paper.reviewing, false);
            assert.equal(paper.text(), "draft\nfirst\nlast");
            assert.equal(editor.value, "last");
            assert.equal(surface.children.length, 4);
            const blocks = surface.children;
            for (let i = 1; i < blocks.length; ++i) {
              assert.ok(parseInt(blocks[i].style.top) >=
                parseInt(blocks[i-1].style.top) + blocks[i-1].offsetHeight);
            }
            assert.equal(blocks[2].style.width, "250px");
            assert.equal(figure.parent, blocks[2]);
            assert.equal(figure["aria-label"], "uz/figure");
            assert.equal(blocks[2].querySelectorAll("button")[0].title, "uz/moveBlock");
            assert.ok(paper.canUndo);
            assert.equal(paper.addBatch([]), 0);
            paper.restore();
            assert.equal(paper.text(), "draft");
            assert.equal(editor.value, "draft");
            assert.equal(surface.children[0].style.top, "140px");
            assert.equal(paper.hasFigures, false);
            assert.equal(paper.canUndo, false);
            paper.reset();
            paper.addBatch([{canvas:figure}, {text:"body"}]);
            assert.equal(surface.children.length, 2);
            assert.equal(surface.children[0].style.top, "0px");
            paper.restore();
            assert.equal(paper.hasWork(), false);
        """
        subprocess.run([NODE, "-e", script], cwd=ROOT, check=True, timeout=10)
