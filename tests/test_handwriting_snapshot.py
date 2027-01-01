"""Exercise the read-only HTML download with local preview nodes and no browser."""

from pathlib import Path
import shutil
import subprocess
import unittest


NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(NODE, "Node.js is required for reader JavaScript tests")
class SnapshotTests(unittest.TestCase):
    def test_download_only_includes_safe_preview_and_full_resolution_crop(self):
        script = r"""
            const assert = require("node:assert/strict");
            require("./mtai/reader/snapshot.js");
            const text = data => ({nodeType:3, data});
            const tag = (localName, childNodes, attrs = {}) => ({
              nodeType:1, localName, childNodes, classList:{contains:name => attrs.class === name},
              attributes:Object.entries(attrs).map(([name,value]) => ({name,value})),
            });
            const preview = {
              cloneNode:deep => {
                assert.equal(deep, true);
                return {childNodes:[
                  text("Oʻzbek\nx < y & y > z </div><script>"),
                  tag("span", [tag("math", [tag("mi", [text("x")])],
                      {display:"block", onclick:"unsafe()", href:"https://invalid.example/"})]),
                  tag("span", [text("bad formula")], {class:"unparsed"}),
                  tag("span", [text("long formula")], {class:"compact"}),
                  tag("script", [text("secret")]),
                ]};
              },
            };
            const style = {left:"12.5px", top:"21px", width:"225px"};
            const pieces = [
              {style, querySelector:s => s === ":scope > .content" ? preview : null},
              {style:{...style,top:"330px"}, querySelector:s => {
                assert.equal(s, ":scope > canvas.figure");
                return {toDataURL:type => {
                  assert.equal(type, "image/png");
                  return "data:image/png;base64,AAAA";
                }};
              }},
            ];
            const page = {clientWidth:610,scrollHeight:830,querySelectorAll:s => {
              assert.equal(s, ":scope > .piece");
              return pieces;
            }};
            let payload, released = false;
            URL.createObjectURL = blob => {payload = blob; return "blob:fixture";};
            URL.revokeObjectURL = url => {assert.equal(url, "blob:fixture"); released = true;};
            global.setTimeout = (fn, timeout) => {assert.ok(timeout > 0); fn();};
            global.document = {
              createElement:tag => {
                assert.equal(tag, "a");
                return {
                  click() {assert.equal(this.download, "mtai-paper.html"); assert.ok(!released);},
                  remove() {},
                };
              },
              body:{append() {}},
            };
            PaperSnapshot.download(page, "uz");
            assert.ok(released);
            assert.equal(payload.type, "text/html;charset=utf-8");
            payload.text().then(source => process.stdout.write(source));
            style.width = "NaN";
            assert.throws(() => PaperSnapshot.download(page, "en"), /Invalid paper/);
        """
        result = subprocess.run(
            [NODE, "-e", script], cwd=ROOT, capture_output=True, check=True, timeout=10,
        )
        html = result.stdout.decode("utf-8")
        self.assertIn('lang="uz"', html)
        self.assertIn("default-src 'none'", html)
        self.assertRegex(html, r"""style-src 'nonce-([a-f0-9]{32})'.*[\s\S]*<style nonce="\1">""")
        self.assertIn("width:610px;min-height:830px", html)
        self.assertIn("left:12.5px;top:330px;width:225px", html)
        self.assertIn("Oʻzbek\nx &lt; y &amp; y &gt; z &lt;/div&gt;&lt;script&gt;", html)
        self.assertIn('<math display="block"><mi>x</mi></math>', html)
        self.assertIn('<span class="unparsed">bad formula</span>', html)
        self.assertIn('<span class="compact">long formula</span>', html)
        self.assertIn('src="data:image/png;base64,AAAA"', html)
        self.assertNotRegex(html, r"secret|<script|onclick|https:|href=|<button|<textarea")
