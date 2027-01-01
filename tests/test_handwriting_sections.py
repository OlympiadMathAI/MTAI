"""Browser-side layout coverage and queue integrity, without any student pages."""

from pathlib import Path
import shutil
import subprocess
import unittest


NODE = shutil.which("node")
ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(NODE, "Node.js is required to exercise the browser modules")
class SectionTests(unittest.TestCase):
    def run_js(self, checks):
        script = """
            const assert = require("node:assert/strict");
            const {readFileSync} = require("node:fs");
        """
        for name in ("regions", "sections"):
            script += (ROOT / f"mtai/reader/{name}.js").read_text(encoding="utf8")
        script += """
            function page(width, height) {
              const data = new Uint8ClampedArray(width*height*4).fill(255);
              function mark(x,y,color) { data.set(color,4*(y*width+x)); }
              return {data,width,height,mark};
            }
            const row = (canvas,kind = "text") => ({canvas,kind,state:"pending",text:""});
            const {blocks, run, pending} = SectionQueue;
            (async () => {
        """ + checks + """
            })().catch(error => { console.error(error); process.exitCode = 1; });
        """
        subprocess.run([NODE, "-"], input=script.encode(), cwd=ROOT, check=True, timeout=15)

    def test_full_coverage_with_margin_ink_and_grid(self):
        self.run_js("""
            for (const color of [[25,25,25],[70,70,188]]) {
              const p = page(640,921);
              for (let y=0;y<p.height;y++) {
                for (let x=0;x<p.width;x++) {
                  if (!(x%16 && y%16)) p.mark(x,y,[200,200,200]);
                  if (y%48 < 18 && x%24 < 5) p.mark(x,y,color);
                }
              }
              p.mark(639,920,color);
              const {cuts,figure,color:colored} = InkRegions.plan(p);
              assert.equal(colored,color[2]===188);
              assert.equal(figure,false);
              assert.ok(cuts.length>4);
              assert.equal(cuts[0],0);
              assert.equal(cuts.at(-1),921);
              for (const [index,y] of cuts.slice(1).entries()) {
                assert.ok(y-cuts[index]>=20);
                if (y!==921) assert.ok(y%48>=18);
              }
            }
        """)

    def test_unbroken_diagonal_strokes_and_small_crops(self):
        self.run_js("""
            const p = page(500,720);
            for (let y=20;y<700;y++) {
              for (let i=0;i<4;i++) p.mark(Math.floor(y/2)+i,y,[0,0,0]);
            }
            assert.equal(InkRegions.plan(p).figure,true);
            for (const [w,h] of [[630,220],[20,20],[300,32],[80,2400]]) {
              const {cuts} = InkRegions.plan(page(w,h));
              assert.equal(cuts[0],0);
              assert.equal(cuts.at(-1),h);
              assert.ok(cuts.length<=18);
              assert.ok(cuts.slice(1).every((y,i)=>y-cuts[i]>=20));
            }
        """)

    def test_failure_and_truncation_keep_pixels_and_continue_in_order(self):
        self.run_js("""
            const rows = [row(1,"image"),row(2,"skip"),row(3),row(4),row(5),row(6)];
            const calls = [];
            let live=0, peak=0;
            await run(rows.filter(pending),async (image,mode) => {
              assert.equal(mode,"section");
              peak=Math.max(peak,++live);
              calls.push(image);
              await Promise.resolve();
              live--;
              if (image===3) throw new Error("busy");
              if (image===4) return {text:"something incomplete",truncated:true};
              if (image===5) return {text:"  "};
              return {text:"last line still captured"};
            },()=>{},()=>false);
            assert.deepEqual(calls,[3,4,5,6]);
            assert.equal(peak,1);
            const order=ink=>blocks(rows,ink).map(item=>item.canvas??item.text);
            assert.deepEqual(order(false),[1,3,4,"something incomplete",5,"last line still captured"]);
            assert.deepEqual(order(true),[1,3,4,"something incomplete",5,6,"last line still captured"]);
        """)

    def test_color_comparison_is_non_destructive_and_swaps_keep_edits(self):
        self.run_js("""
            const original = new Uint8ClampedArray([184,184,184,255,25,42,189,255]);
            const copy = InkRegions.colorCopy(original);
            assert.deepEqual([...copy],[255,255,255,255,0,0,0,255]);
            assert.equal(original[0],184);
            const r={...row(5),text:"student edit",state:"edited",
                alternative:{text:"different reading",state:"draft",issue:false}};
            SectionQueue.swap(r);
            assert.equal(r.alternative.text,"student edit");
            assert.deepEqual(blocks([r],false).map(i=>i.canvas||i.text),[5,"different reading"]);
            r.text="second edit";
            SectionQueue.swap(r);
            assert.equal(r.text,"student edit");
            assert.equal(r.alternative.text,"second edit");
        """)

    def test_incomplete_equation_keeps_ink_even_if_decoder_finished(self):
        self.run_js(r"""
            for (const text of ["\\(a=b= \\)", "$$x\\Rightarrow$$", "P ⇒", "x + "]) {
              const draft={...row(1),text,state:"draft",issue:false};
              assert.deepEqual(blocks([draft],false).map(i=>i.canvas||i.text),[1,text]);
            }
            assert.equal(SectionQueue.unfinished("\\(\\angle A=2\\beta\\)"),false);
        """)

    def test_unexpected_script_inside_math_is_flagged_and_never_rewritten(self):
        self.run_js(r"""
            assert.equal(SectionQueue.oddLetters("Oʻrta ўқ γ ∠ π θ − ß 𝑥"),"");
            const text="\\(q_{木}=3\\)";
            assert.equal(SectionQueue.oddLetters(text),"木");
            assert.deepEqual(blocks([{...row(1),text}],false).map(i=>i.canvas||i.text),[1,text]);
        """)

    def test_crossed_cuts_and_unread_rows_always_keep_originals(self):
        self.run_js("""
            const p = page(600,900);
            for (let y=0;y<p.height;y++) {
              for (let x=0;x<(y%48<20?80:6);x++) p.mark(x+70,y,[20,20,155]);
            }
            const {cuts,crossings}=InkRegions.plan(p);
            assert.ok(crossings.length);
            assert.deepEqual(crossings,cuts.slice(1,-1));
            const edge={...row(1),text:"last reading",state:"draft",crossing:true};
            assert.deepEqual(blocks([edge,row(2)],false).map(i=>i.canvas||i.text),[1,"last reading",2]);
        """)

    def test_stop_resume_and_failed_retry_preserve_existing_text(self):
        self.run_js("""
            const rows = [row(1),row(2),row(3)], calls=[];
            let stop=false;
            const read=async id=>{calls.push(id); return {text:"short"};};
            await run(rows.filter(pending),read,r=>{if(r.state==="reading") stop=true;},()=>stop);
            assert.deepEqual(calls,[1]);
            assert.deepEqual(rows.filter(pending).map(r=>r.canvas),[2,3]);
            await run(rows.filter(pending),read,()=>{},()=>false);
            assert.deepEqual(calls,[1,2,3]);
            rows[0].text="student edit";
            await run([rows[0]],async()=>{throw new Error();},()=>{},()=>false);
            assert.equal(rows[0].text,"student edit");
            assert.equal(blocks(rows,false).length,6);
        """)
