"use strict";

// A failed or interrupted read must not turn an area of paper into a hole.
const SectionQueue = (() => {
  // Flag a possible script change without rewriting mixed-language math.
  function oddLetters(text) {
    const letters = new Set();
    for (const c of text) {
      if (/\p{L}/u.test(c) &&
          !/[\p{Script=Latin}\p{Script=Cyrillic}\p{Script=Greek}\p{Script=Common}]/u.test(c)) {
        letters.add(c);
        if (letters.size === 5) break;
      }
    }
    return [...letters].join(" ");
  }
  function unfinished(text) {
    // A model can stop at an equation boundary without hitting its token limit.
    const tail = text.trim().replace(/(?:\\[)\]]|\$+)\s*$/, "").trimEnd();
    return /(?:[=+−→⇒∥]|\\(?:Rightarrow|implies|iff|leq|geq|parallel))$/.test(tail);
  }
  const pending = row => row.kind === "text" && row.state === "pending";
  const uncertain = row => row.kind === "text" &&
    (row.issue || row.crossing || row.alternative || !row.text.trim() || unfinished(row.text) || !!oddLetters(row.text));

  function blocks(rows, includeInk) {
    const result = [];
    for (const row of rows) {
      if (row.kind === "skip") continue;
      if (row.kind === "image" || includeInk || uncertain(row)) {
        result.push({canvas:row.canvas, fraction:row.fraction});
      }
      if (row.kind === "text" && row.text.trim()) result.push({text:row.text});
    }
    return result;
  }

  // Switching between the two readings must preserve any student edits.
  function swap(row) {
    if (!row.alternative?.text) return;
    const {text,state,error,issue} = row;
    Object.assign(row,row.alternative);
    row.alternative = {text,state,error,issue};
  }

  async function run(rows, read, update, stopping) {
    for (const row of rows) {
      if (stopping()) break;
      row.state = "reading";
      update(row);
      try {
        const result = await read(row.canvas, "section");
        if (!result.text?.trim()) throw new Error();
        row.text = result.text;
        row.state = result.truncated ? "cut" :
          result.text.trim().length < 12 ? "short" : "draft";
        row.issue = row.state !== "draft";
        row.error = "";
      } catch (error) {
        row.state = "failed";
        row.issue = true;
        row.error = error.message;
      }
      update(row);
    }
  }
  return {blocks, run, pending, uncertain, oddLetters, unfinished, swap};
})();

function SectionReview({$, label, recognize, append, getPage, setBusy, typeset}) {
  const dialog = $("sections"), list = $("sectionList"), info = $("sectionInfo");
  let pages = [], lastPage, working = false, stop = false;
  const element = (tag, text = "") => {
    const el = document.createElement(tag);
    el.textContent = text;
    return el;
  };
  const all = () => pages.flatMap(page => page.split ? page.parts : [page.whole]);
  const drafts = () => pages.flatMap(page => [...page.parts, page.whole]).filter(row => row.text.trim());
  function close() {
    pages = [];
    list.replaceChildren();
    dialog.close();
    setBusy(false);
  }

  function controls() {
    const rows = all();
    const n = rows.filter(SectionQueue.pending).length;
    const empty = rows.every(row => row.kind === "skip");
    $("runSections").hidden = working || !n;
    $("addSections").hidden = working;
    $("addSections").disabled = empty;
    $("addSections").textContent = label(n ? "addWithInk" : "addParts");
    $("addSections").classList.toggle("primary", !n);
    $("cancelSections").disabled = working;
    $("keepInk").disabled = working;
    const next = pages.at(-1).number + 1;
    $("includePage").hidden = next > lastPage || pages.length >= 5;
    $("includePage").disabled = working;
    $("includePage").textContent = label("addPage") + " " + next;
    for (const control of list.querySelectorAll("select,textarea,button")) control.disabled = working;
    if (!working) {
      info.textContent = empty ? label("noPart") : n ? label("pendingParts") + " · " + n :
        label(rows.some(SectionQueue.uncertain) ? "missingPart" : "readyParts");
    }
  }

  function update(row) {
    const {area, status, retry, panel} = row;
    panel.hidden = row.kind !== "text";
    if (area.value !== row.text) area.value = row.text;
    row.compare.hidden = !row.color || !row.text.trim() || !!row.alternative?.text;
    row.second.hidden = !row.alternative;
    if (row.alternative) {
      const alt = row.alternative;
      row.secondText.textContent = alt.text || alt.error || label("scanFailed");
      row.secondTitle.textContent = label(row.usingInk ? "previousDraft" : "coloredDraft") +
        (alt.issue ? " · " + label("shortPart") : "");
      row.exchange.hidden = !alt.text;
    }
    const odd = SectionQueue.oddLetters(row.text);
    const incomplete = SectionQueue.unfinished(row.text);
    row.math.hidden = !row.text.trim() || !window.katex;
    if (row.math.open) typeset(row.output, row.text);
    const key = {reading:"scanning", pending:"pendingParts", draft:"checkPart",
      failed:"failedPart", short:"shortPart", cut:"cutPart",
      edited:row.text.trim() ? "editedPart" : "emptyPart"}[row.state];
    status.textContent = label(key) + (row.error ? " · " + row.error : "") +
      (row.crossing ? " · " + label("edgeInk") : "") +
      (incomplete ? " · " + label("checkEnd") : "") +
      (odd ? " · " + label("oddPart") + " " + odd : "");
    status.classList.toggle("error", !!(row.issue || row.crossing || odd || incomplete));
    retry.hidden = row.state === "pending" || row.state === "reading";
  }

  async function readInk(source, mode) {
    const {width, height} = source;
    const copy = element("canvas");
    copy.width = width;
    copy.height = height;
    const original = source.getContext("2d").getImageData(0,0,width,height);
    const ink = new ImageData(InkRegions.colorCopy(original.data), width, height);
    copy.getContext("2d").putImageData(ink,0,0);
    return recognize(copy,mode);
  }

  async function run(rows, compare = false) {
    if (working || !rows.length) return;
    working = true;
    stop = false;
    controls();
    const button = $("stopSections");
    button.hidden = compare;
    button.disabled = false;
    let count = 0, start;
    function progress() {
      info.textContent = stop ? label("stopping") :
        label("scanning") + " " + count + " / " + rows.length + " · " +
        Math.floor((Date.now() - start) / 1000) + " " + label("seconds");
    }
    const timer = setInterval(progress, 1000);
    try {
      const jobs = compare ? [{canvas:rows[0].canvas, text:""}] : rows;
      await SectionQueue.run(jobs, compare ? readInk : recognize, row => {
        if (row.state === "reading") {
          count++;
          start = Date.now();
          progress();
        }
        if (!compare) update(row);
      }, () => stop);
      if (compare) {
        const {text, state, error, issue} = jobs[0];
        rows[0].alternative = {text, state, error, issue};
        update(rows[0]);
      }
    } finally {
      clearInterval(timer);
      working = false;
      button.hidden = true;
      controls();
    }
  }

  function drawRow(row, title) {
    const line = element("div"), left = element("div"), bar = element("div");
    line.className = "scanPart";
    bar.className = "row";
    const select = element("select");
    select.setAttribute("aria-label", title);
    for (const [value,key] of [["text","asText"],["image","asImage"],["skip","skipPart"]]) {
      select.add(new Option(label(key),value));
    }
    select.value = row.kind;
    select.onchange = () => {
      row.kind = select.value;
      update(row);
      controls();
    };
    const zoom = element("button", label("enlargeInk"));
    zoom.className = "link inkZoom";
    zoom.setAttribute("aria-pressed", "false");
    zoom.onclick = () => {
      const enlarged = line.classList.toggle("wide");
      zoom.setAttribute("aria-pressed", String(enlarged));
      zoom.textContent = label(enlarged ? "shrinkInk" : "enlargeInk");
      line.scrollIntoView({block:"start"});
    };
    bar.append(element("span", title), zoom, select);
    row.canvas.setAttribute("aria-label", title);
    left.append(bar, row.canvas);
    row.panel = element("div");
    row.area = element("textarea");
    row.area.rows = 5;
    row.area.spellcheck = false;
    row.area.autocomplete = "off";
    row.area.setAttribute("aria-label", label("partText") + " · " + title);
    row.area.placeholder = label("placeholder");
    row.area.oninput = () => {
      row.text = row.area.value;
      row.state = "edited";
      row.error = "";
      update(row);
      controls();
    };
    row.retry = element("button",label("retryPart"));
    row.retry.className = "link";
    row.retry.onclick = () => {
      if (!row.text.trim() || window.confirm(label("keepDraft"))) run([row]);
    };
    row.status = element("span");
    const footer = element("div");
    footer.className = "row";
    row.compare = element("button",label("compareInk"));
    row.compare.className = "link";
    row.compare.title = label("inkWarning");
    row.compare.onclick = () => run([row], true);
    footer.append(row.status,row.compare,row.retry);
    row.math = element("details");
    row.output = element("div");
    row.output.className = "content";
    row.math.append(element("summary",label("preview")), row.output);
    row.math.ontoggle = () => { if (row.math.open) typeset(row.output, row.text); };
    row.second = element("div");
    row.second.className = "otherDraft";
    row.secondTitle = element("span");
    row.secondText = element("div");
    row.exchange = element("button", label("swapDraft"));
    row.exchange.className = "link";
    row.exchange.onclick = () => {
      SectionQueue.swap(row);
      row.usingInk = !row.usingInk;
      update(row);
      controls();
    };
    row.second.append(row.secondTitle,row.secondText,row.exchange);
    row.panel.append(footer,row.area,row.math,row.second);
    line.append(left,row.panel);
    update(row);
    return line;
  }

  function addPage(canvas, number, fraction = 1) {
    const {width, height} = canvas;
    const {cuts, figure, color, crossings} = InkRegions.plan(canvas.getContext("2d").getImageData(0,0,width,height));
    const makeRow = (source, kind) => ({canvas:source, kind, fraction, color, text:"", state:"pending"});
    const page = {number, split:!figure && cuts.length > 2, parts:[],
      whole:makeRow(canvas,figure ? "image" : "text")};
    const container = element("div"), header = element("div"), body = element("div");
    header.className = "row sectionPage";
    const title = label("pageNo") + " " + number;
    const toggle = element("button");
    toggle.className = "link";
    toggle.hidden = cuts.length <= 2;
    function draw() {
      toggle.textContent = label(page.split ? "wholeFigure" : "divide");
      if (page.split && !page.parts.length) {
        for (let i = 1; i < cuts.length; i++) {
          const crop = element("canvas");
          crop.width = width;
          crop.height = cuts[i] - cuts[i-1];
          crop.getContext("2d").drawImage(canvas,0,-cuts[i-1]);
          const row = makeRow(crop, "text");
          row.crossing = crossings.includes(cuts[i]) || crossings.includes(cuts[i-1]);
          page.parts.push(row);
        }
      }
      const rows = page.split ? page.parts : [page.whole];
      body.replaceChildren(...rows.map((row,i) => drawRow(row, title + " · " + label("partNo") + " " + (i+1))));
    }
    toggle.onclick = () => {
      page.split = !page.split;
      if (!page.split) page.whole.kind = "image";
      draw();
      controls();
    };
    header.append(element("h3",title), toggle);
    container.append(header, body);
    draw();
    pages.push(page);
    list.append(container);
    return container;
  }

  $("includePage").onclick = async () => {
    const n = pages.at(-1).number + 1;
    if (working || n > lastPage || pages.length >= 5) return;
    working = true;
    controls();
    info.textContent = label("opening");
    try {
      const page = addPage(await getPage(n), n);
      working = false;
      controls();
      page.scrollIntoView({block:"start"});
    } catch {
      working = false;
      controls();
      info.textContent = label("scanFailed");
    }
  };
  $("stopSections").onclick = () => {
    stop = true;
    $("stopSections").disabled = true;
    info.textContent = label("stopping");
  };
  $("runSections").onclick = () => run(all().filter(SectionQueue.pending));
  $("cancelSections").onclick = () => {
    if (!working && (!drafts().length || window.confirm(label("closeDraft")))) close();
  };
  dialog.oncancel = event => {
    event.preventDefault();
    $("cancelSections").click();
  };
  $("addSections").onclick = () => {
    const rows = all();
    if (working) return;
    const items = SectionQueue.blocks(rows, $("keepInk").checked);
    if (!items.length) return;
    const omitted = drafts().some(row => !rows.includes(row) || row.kind !== "text");
    if (omitted && !window.confirm(label("omitDraft"))) return;
    if (rows.some(row => row.alternative?.text && row.kind === "text") &&
        !window.confirm(label("keepTop"))) return;
    try {
      append(items);
      close();
    } catch {
      info.textContent = label("addFailed");
    }
  };

  return (canvas, page, count, fraction) => {
    setBusy(true);
    lastPage = count;
    $("keepInk").checked = true;
    try {
      addPage(canvas, page, fraction);
      controls();
      dialog.showModal();
      list.scrollTop = 0;
    } catch (error) {
      close();
      throw error;
    }
  };
}
