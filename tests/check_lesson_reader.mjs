// Exercise the same schedule and decompression code used by the offline reader.
// Run with Node 18+ from the repository root. No packages or browser needed.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";

const html = readFileSync(new URL("../lessons/MTAI-practice.html", import.meta.url), "utf8");
const course = JSON.parse(html.split('id="course">')[1].split('</script>')[0]);
const script = html.split("<script>")[1].split("</script>")[0];
const logic = script.slice(script.indexOf("async function unpack"), script.indexOf("const lessonId"));
const { mixedPlan, unpack } = runInNewContext(logic + "\n({mixedPlan,unpack})",
  {atob, Uint8Array, Blob, DecompressionStream, Response}, {timeout:1000});
const seen = new Set();
assert.equal(course.length, 100);
for (const t of course) {
  const rows = await unpack(t.pack);
  assert.equal(rows.length, 500);
  for (const triple of rows) {
    assert.equal(triple.length, 3);
    assert(triple.every(s=>s.trim().length));
  }
}
for (let sheet=0; sheet<5000; sheet++) {
  const plan=mixedPlan(sheet);
  assert.equal(plan.length,8);
  const perSubject = [0,0,0,0];
  assert.equal(new Set(plan.map(x=>x[0])).size,8);
  for (const [t,v,q] of plan) {
    assert(t>=0 && t<100 && v>=0 && v<100 && q>=1 && q<=4);
    perSubject[Math.floor(t/25)]++;
    const ref=t*500+v*5+q;
    assert(!seen.has(ref));
    seen.add(ref);
  }
  assert.deepEqual(perSubject,[2,2,2,2]);
}
assert.equal(seen.size,40000);
console.log("All 100 units unpacked. Every practice exercise occurs on exactly one of 5,000 balanced sheets.");
