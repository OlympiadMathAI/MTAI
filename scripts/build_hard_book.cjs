// Build the advanced collection from the four independently editable chapters.
// The normal check reads only local files. See lessons/hard/README.md for rebuilding.
const assert = require('node:assert/strict');
const { readFileSync, writeFileSync } = require('node:fs');
const { createHash } = require('node:crypto');
const { join } = require('node:path');

const root = join(__dirname, '..');
const folder = join(root, 'lessons', 'hard');
const template = join(__dirname, 'lesson_library', 'hard-reader.html');
const book = join(folder, 'MTAI-hard.html');
const papers = join(folder, 'papers.md');
const subjects = {
  A: ['Algebra', 'algebra.md'],
  N: ['Number theory', 'number-theory.md'],
  C: ['Combinatorics', 'combinatorics.md'],
  G: ['Geometry', 'geometry.md']
};
const read = p => readFileSync(p, 'utf8').replace(/\r\n/g, '\n');
const number = i => String(i).padStart(2, '0');
const escape = s => s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const fields = ['Hint 1', 'Hint 2', 'Solution'];
const problems = new Map();
const statements = new Set();
const tex = new Set();

function paragraphs(text, id) {
  return text.trim().split(/\n\n+/).map(p => {
    const line = p.replace(/\n/g, ' ').trim();
    assert(line && !/[#\x60]|<\/?[a-zA-Z]+[ >]|https?:|[\u0000-\u001f]|\ufffd/.test(line.replace(/\$[^$]+\$/g, '')), id+' has unsupported formatting');
    const parts = line.split('$');
    assert(parts.length % 2 === 1, id+' has an unclosed equation');
    for (let i = 1; i < parts.length; i += 2) {
      assert(parts[i] && parts[i].trim() === parts[i], id+' has blank or padded math');
      // GitHub rejects this macro and treats adjacent word suffixes as plain text.
      assert(!parts[i].includes('\\operatorname') && !/^[a-zA-Z0-9]/.test(parts[i+1]),
        id+' has math that may not render on GitHub: '+parts[i]);
      tex.add(parts[i]);
    }
    return line;
  });
}

function readChapters() {
  for (const [letter, [title, file]] of Object.entries(subjects)) {
    const [opening, ...chunks] = read(join(folder,file)).trim().split(/^## /m);
    assert.equal(opening.trim(), '# '+title+'\n\n[Hard problems](README.md)');
    assert.equal(chunks.length,32,file+' should have 32 problems');
    for (let i=0;i<chunks.length;i++) {
      const [first,...blocks] = chunks[i].trim().split('<details>');
      const id = 'H'+letter+number(i+1);
      assert.equal(first.split('\n')[0],id);
      const prompt = paragraphs(first.slice(id.length),id);
      const normalized = prompt.join(' ').normalize('NFC').toLowerCase().replace(/\s+/g, '');
      assert(!statements.has(normalized),id+' repeats a question');
      statements.add(normalized);
      assert.equal(blocks.length, 3, id);
      const notes = blocks.map((block, j) => {
        const result = block.trim().match(/^<summary>([^<]+)<\/summary>\n\n([\s\S]+)\n\n<\/details>$/);
        assert(result && result[1]===fields[j], id+' needs '+fields[j]);
        return paragraphs(result[2],id);
      });
      assert.notDeepEqual(notes[0],notes[1],id);
      assert.notDeepEqual(notes[1],notes[2],id);
      problems.set(id,{id, file, prompt, notes});
    }
  }
}

// Within each eight-paper block, shift the four subjects and vary their order.
// Every problem appears exactly once. The paper shows no subject or method labels.
function plan(i) {
  const block = Math.floor(i/8)*8;
  const rows = Array.from('ANCG', (letter,j) =>
    problems.get('H'+letter+number(block+(i+3*j)%8+1)));
  const order = [[0,2,3,1],[3,1,0,2],[2,0,1,3],[1,3,2,0]][i%4];
  return order.map(pos=>rows[pos]);
}

function paperIndex(schedule) {
  const sections = [
    '[Hard problems](README.md) · [Offline book](MTAI-hard.html)',
    '# Mixed proof papers',
    'Each paper contains four problems. Write complete proofs. If you need help, open the solutions menu at the end of the paper and follow a problem link for two hints and a proof.',
  ];
  for (let start=1;start<=32;start+=8) {
    sections.push(Array.from({length:8},(_,j)=>'['+number(start+j)+'](#paper-'+number(start+j)+')').join(' · '));
  }
  for (const [i, paper] of schedule.entries()) {
    sections.push('## Paper '+number(i+1));
    paper.forEach((p,j)=>sections.push('**'+(j+1)+'.** '+p.prompt.join('\n\n')));
    const links=paper.map((p,j)=>'[Problem '+(j+1)+']('+p.file+'#'+p.id.toLowerCase()+')').join(' · ');
    sections.push('<details>\n<summary>Hints and solutions for paper '+number(i+1)+'</summary>\n\n'+links+'\n\n</details>');
  }
  return sections.join('\n\n')+'\n';
}

function typeset() {
  // Local build tool only. Neither KaTeX nor a network connection is needed by students.
  const file = join(root,'.cache','lesson-tools','katex-0.19.6.cjs');
  const digest = createHash('sha384').update(readFileSync(file)).digest('base64');
  assert.equal(digest,'XiaKOUE+Icv8TQR/khDY2VqGlKBvSNShT4Fj7d5e+K0XvRjP1jhIpNN18oG+Vvd/');
  const katex = require(file);
  const math = new Map();
  for(const expr of tex) {
    try {
      const out=katex.renderToString(expr, {output:'mathml', trust:false, throwOnError:true, strict:'error'});
      assert(!/katex-error|<merror/.test(out));
      math.set(expr,out);
    } catch (e) {
      const ids = [...problems.values()].filter(p=>[...p.prompt,...p.notes.flat()].some(t=>t.includes('$'+expr+'$'))).map(p=>p.id);
      throw new Error('Math typesetting failed in '+ids.join(', ')+' for '+expr+' · '+e.message);
    }
  }
  return math;
}

function readMath(existing) {
  // Recover original TeX from the MathML annotations. The offline check needs
  // no third-party code. The build check also regenerates every MathML node.
  const math = new Map();
  for(const match of existing.matchAll(/<span class="katex"><math [^>]*><semantics>.*?<annotation encoding="application\/x-tex">(.*?)<\/annotation><\/semantics><\/math><\/span>/g)) {
    const expr = match[1].replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&quot;','"')
      .replaceAll('&#x27;',"'").replaceAll('&#39;',"'").replaceAll('&amp;','&');
    assert(!/<script|<merror|<iframe|<style|on\w+\s*=|javascript:/i.test(match[0]),'Unexpected markup in '+expr);
    if (math.has(expr)) assert.equal(math.get(expr),match[0]);
    math.set(expr,match[0]);
  }
  return math;
}

function htmlBook(schedule,math) {
  function prose(lines) {
    return lines.map(line => '<p>'+line.split('$').map((s,i)=>{
      if (i%2===0) return escape(s);
      assert(math.has(s),'Missing rendered formula '+s);
      return math.get(s);
    }).join('')+'</p>').join('\n');
  }
  const items = schedule.map((paper,i)=>{
    const articles = paper.map((p,j)=>{
      const hints = p.notes.map((lines,k)=>
        '<details><summary>'+fields[k]+'</summary>\n'+prose(lines)+'\n</details>').join('\n');
      return '<article id="'+p.id+'"><h2>Problem '+(j+1)+'</h2>\n'+prose(p.prompt)+'\n'+hints+'\n</article>';
    });
    return '<section id="paper-'+number(i+1)+'"><h1>Paper '+number(i+1)+'</h1>\n'+articles.join('\n')+'\n</section>';
  });
  const page = read(template);
  assert.equal(page.split('@@PAPERS@@').length,2);
  return page.replace('@@PAPERS@@',()=>items.join('\n'));
}

function main() {
  const command=process.argv[2];
  assert(['--build','--check','--compare'].includes(command),'Choose --build, --check or --compare');
  readChapters();
  const schedule=Array.from({length:32},(_,i)=>plan(i));
  assert.equal(new Set(schedule.flat().map(p=>p.id)).size,128);
  for(const paper of schedule) assert.equal(new Set(paper.map(p=>p.id[1])).size,4);
  const index=paperIndex(schedule);
  const math=command==='--check'?readMath(read(book)):typeset();
  const html=htmlBook(schedule,math);
  if (command==='--build') {
    assert(htmlBook(schedule,readMath(html))===html, 'Formula round trip failed');
    writeFileSync(papers,index);
    writeFileSync(book,html);
  }
  assert(read(papers)===index,'Regenerate the mixed papers');
  assert(read(book)===html,'Regenerate the offline book');
  console.log('Checked 128 statements, 256 hints, 128 solutions, 32 mixed papers and '+tex.size+' distinct formulas.');
}

main();
