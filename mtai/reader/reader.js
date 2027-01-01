"use strict";
const $ = id => document.getElementById(id);
const board = $("board"), preview = $("preview"), writing = $("writing");
const {label, isUzbek} = ReaderLanguage;
let pdf = null, pageNumber = 0, embedded = "";
const letterKeys = document.querySelectorAll("#uzTools .tools button");
const original = document.createElement("canvas");
let loaded = false, busy = false, stream = null, selection = null, startPoint = null;
let pdfTurns = 0, loading = false, cameraRequest = 0;
const paper = PaperEditor($("paper"), writing, renderMath, label, controls);

function message(key, error = false) {
  statusText(label(key), error);
}

function statusText(text, error = false) {
  $("status").classList.toggle("error", error);
  $("status").textContent = text;
}

// Original ink strokes. The example goes through exactly the same reader as a photograph.
function drawExample() {
  const ctx = $("example").getContext("2d");
  ctx.strokeStyle = "#213f54";
  ctx.lineWidth = 5.6;
  ctx.lineJoin = ctx.lineCap = "round";
  ctx.stroke(new Path2D(
    "M53 92 Q78 73 89 117 Q99 154 128 131 M130 81 Q104 79 83 120 Q69 145 50 143 " +
    "M139 56 C144 31 179 28 172 46 Q170 58 141 77 L177 73 " +
    "M212 113 L282 108 M250 79 L245 145 " +
    "M329 84 Q311 158 375 99 L384 80 Q366 185 331 180 Q309 177 322 157 Q334 142 373 126 " +
    "M396 57 C401 28 438 29 427 48 Q422 59 397 76 L433 74 " +
    "M468 98 L526 94 M464 119 L523 116 " +
    "M559 91 Q585 85 613 86 L553 141 Q573 132 615 140 M571 114 L601 111 " +
    "M622 55 C628 31 661 30 655 48 Q644 62 621 77 L658 73"
  ));
}
drawExample();

function controls() {
  const blocked = busy || loading;
  $("tools").hidden = !loaded;
  $("discard").hidden = !loaded;
  $("undoCrop").hidden = !selection;
  $("scan").disabled = !loaded || blocked;
  const single = paper.hasWork() ? "append" : "read";
  $("scanLabel").textContent = label(busy ? "scanning" : preferSections() ? "inSections" : single);
  $("alternateScan").hidden = !loaded || $("mode").value !== "text";
  $("alternateScan").disabled = blocked;
  $("alternateScan").textContent = label(preferSections() ? "read" : "inSections");
  $("placeFigure").disabled = !loaded || blocked;
  $("language").disabled = blocked;
  $("pageNav").hidden = !pdf;
  $("previousPage").disabled = blocked || pageNumber <= 1;
  $("nextPage").disabled = blocked || !pdf || pageNumber >= pdf.count;
  $("page").disabled = blocked;
  $("extract").hidden = !embedded || !!selection;
  $("extract").disabled = blocked;
  $("uzTools").hidden = !isUzbek() || writing.hidden;
  const cyrillic = isUzbek() && /\p{Script=Cyrillic}/u.test(writing.value);
  $("latinKeys").hidden = cyrillic;
  $("cyrillicKeys").hidden = !cyrillic;
  $("normalize").hidden = cyrillic && !/[oOgG]/.test(writing.value);
  $("normalize").disabled = busy || !writing.value.trim();
  $("latin").disabled = busy || !cyrillic;
  for (const key of letterKeys) key.disabled = busy;
  const odd = cyrillic ? UzbekText.unfamiliar(writing.value) : [];
  $("reviewLetters").hidden = !odd.length;
  $("reviewLetters").textContent = odd.length ?
    "Boshqa alifbodagi harflarni tekshiring (" + odd.slice(0, 6).join(", ") + ")." : "";
  $("togglePreview").textContent = label(paper.reviewing ? "edit" : "preview");
  $("prompt").textContent = stream ? label("steady") :
    loaded ? label(selection ? "cropped" : "select") : "JPEG, PNG ≤ 10 MiB · PDF ≤ 32 MiB";
  for (const id of ["zoomPage","rotatePage","replace","undoCrop","discard","mode","useExample","uploadFile","useCamera"]) {
    $(id).disabled = blocked;
  }
  const empty = !paper.hasWork();
  $("copyText").disabled = !paper.text();
  $("savePaper").disabled = busy || empty;
  $("reset").disabled = busy || empty;
  $("togglePreview").hidden = empty;
  $("deleteBlock").hidden = !paper.selected;
  $("deleteBlock").disabled = $("newText").disabled = busy;
  $("undo").hidden = !paper.canUndo || busy;
  document.body.classList.toggle("busy", busy);
}

function renderPhoto() {
  const ctx = preview.getContext("2d");
  ctx.drawImage(original, 0, 0);
  if (!selection) return;
  const {x, y, w, h} = selection;
  ctx.fillStyle = "#10292380";
  ctx.fillRect(0, 0, preview.width, preview.height);
  ctx.drawImage(original, x, y, w, h, x, y, w, h);
  ctx.strokeStyle = "#148460";
  ctx.lineWidth = Math.max(2, original.width / 260);
  ctx.strokeRect(x, y, w, h);
}
function point(event) {
  const box = preview.getBoundingClientRect();
  const clamp = (v, max) => Math.max(0, Math.min(max, Math.round(v)));
  return {
    x:clamp((event.clientX - box.left) * preview.width / box.width, preview.width),
    y:clamp((event.clientY - box.top) * preview.height / box.height, preview.height),
  };
}
preview.onpointerdown = event => {
  if (busy || loading || !event.isPrimary || event.button !== 0) return;
  preview.setPointerCapture(event.pointerId);
  startPoint = point(event);
};
preview.onpointermove = event => {
  if (!startPoint || !event.isPrimary) return;
  const p = point(event);
  const w = Math.abs(p.x - startPoint.x), h = Math.abs(p.y - startPoint.y);
  selection = w < 20 || h < 20 ? null : {
    x:Math.min(p.x, startPoint.x), y:Math.min(p.y, startPoint.y), w, h,
  };
  renderPhoto();
};
preview.onlostpointercapture = () => { startPoint = null; controls(); };
$("undoCrop").onclick = () => { selection = null; renderPhoto(); controls(); };

function stopCamera() {
  cameraRequest++;
  if (stream) stream.getTracks().forEach(track => track.stop());
  stream = null;
  $("video").srcObject = null;
  $("cameraBox").hidden = true;
  $("start").hidden = loaded;
  controls();
}
function zoomPage(enlarge) {
  $("zoomPage").setAttribute("aria-pressed", String(enlarge));
  $("photograph").classList.toggle("enlarged", enlarge);
  $("photograph").scrollTo(0, 0);
}
$("zoomPage").onclick = () => {
  zoomPage(!$("photograph").classList.contains("enlarged"));
};

function orient(canvas, source, w, h, turns) {
  const rotate = turns % 2 !== 0;
  const scale = Math.min(1, 2400 / Math.max(w, h));
  canvas.width = Math.round((rotate ? h : w) * scale);
  canvas.height = Math.round((rotate ? w : h) * scale);
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#fff";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.translate(canvas.width / 2, canvas.height / 2);
  ctx.rotate(turns * Math.PI / 2);
  ctx.translate(-(rotate ? canvas.height : canvas.width) / 2,
                -(rotate ? canvas.width : canvas.height) / 2);
  ctx.drawImage(source, 0, 0, Math.round(w * scale), Math.round(h * scale));
  return canvas;
}

function showImage(source, w, h, turns = 0) {
  orient(original, source, w, h, turns);
  preview.width = original.width;
  preview.height = original.height;
  preview.classList.toggle("landscape", preview.width >= preview.height);
  zoomPage(false);
  loaded = true;
  startPoint = selection = null;
  stopCamera();
  $("photograph").hidden = false;
  renderPhoto();
  controls();
  message(embedded ? "pageReady" : "tip");
}
$("rotatePage").onclick = () => {
  const tmp = document.createElement("canvas");
  tmp.width = original.width;
  tmp.height = original.height;
  tmp.getContext("2d").drawImage(original, 0, 0);
  if (pdf) pdfTurns = (pdfTurns + 1) % 4;
  showImage(tmp, tmp.width, tmp.height, 1);
};
$("discard").onclick = () => {
  closePDF();
  loaded = false;
  selection = null;
  original.width = preview.width = 0;
  $("mode").value = "text";
  $("photograph").hidden = true;
  $("start").hidden = false;
  controls();
  message("removed");
};
$("useExample").onclick = () => {
  $("mode").value = "formula";
  showImage($("example"), $("example").width, $("example").height);
  message("example");
};

function closePDF() {
  if (pdf) pdf.close();
  pdf = null;
  pdfTurns = 0;
  embedded = "";
  pageNumber = 0;
  $("page").replaceChildren();
}

function displayPage(doc, number, page) {
  // Switch only after a successful render, so a bad page never replaces a good one.
  if (doc !== pdf) {
    closePDF();
    pdf = doc;
    const options = Array.from({length:doc.count}, (_, i) => new Option(i + 1, i + 1));
    $("page").replaceChildren(...options);
    $("pages").textContent = "/ " + doc.count;
  }
  pageNumber = number;
  $("page").value = String(number);
  embedded = page.text;
  showImage(page.canvas, page.canvas.width, page.canvas.height, pdfTurns);
}

async function openPage(number, file = null) {
  if (loading || busy) return;
  if (!file && (!pdf || number < 1 || number > pdf.count || number === pageNumber)) return;
  loading = true;
  controls();
  message("opening");
  let doc;
  try {
    doc = file ? await ReaderPDF.open(file) : pdf;
    const page = await doc.render(number);
    displayPage(doc, number, page);
  } catch (err) {
    if (doc && doc !== pdf) await doc.close();
    $("page").value = String(pageNumber);
    const known = ["pdfSize", "pageSize", "pdfLocked", "pdfSetup"];
    message(known.includes(err.message) ? err.message : "badPDF", true);
  } finally {
    loading = false;
    controls();
  }
}

$("page").onchange = () => openPage(Number($("page").value));
$("previousPage").onclick = () => openPage(pageNumber - 1);
$("nextPage").onclick = () => openPage(pageNumber + 1);
$("extract").onclick = () => {
  if (!embedded || selection || busy || loading) return;
  paper.addText(embedded);
  message("imported");
};

async function loadFile(file) {
  if (!file || loading || busy) return;
  if (!$("cameraBox").hidden) stopCamera();
  if (file.type === "application/pdf" || /\.pdf$/i.test(file.name)) return openPage(1, file);
  if (!["image/jpeg","image/png"].includes(file.type) || file.size > 10485760) {
    message("upload", true);
    return;
  }
  loading = true;
  controls();
  try {
    const image = await createImageBitmap(file, {imageOrientation:"from-image"});
    try {
      if (image.width * image.height > 24000000 || Math.min(image.width, image.height) < 20) {
        message("imageSize", true);
        return;
      }
      closePDF();
      showImage(image, image.width, image.height);
    } finally { image.close(); }
  } catch {
    message("badImage", true);
  } finally { loading = false; controls(); }
}
$("file").onchange = event => { loadFile(event.target.files[0]); event.target.value = ""; };
$("uploadFile").onclick = $("replace").onclick = () => $("file").click();
document.addEventListener("paste", event => {
  const file = event.clipboardData.files[0];
  if (file) { event.preventDefault(); loadFile(file); }
});
for (const name of ["dragover","drop"]) {
  document.addEventListener(name, event => {
    event.preventDefault();
    board.classList.toggle("dragging", name === "dragover");
    if (name === "drop") loadFile(event.dataTransfer.files[0]);
  });
}
document.addEventListener("dragleave", () => board.classList.remove("dragging"));

$("useCamera").onclick = async () => {
  const request = ++cameraRequest;
  $("start").hidden = true;
  $("cameraBox").hidden = false;
  $("capture").disabled = true;
  try {
    const media = await navigator.mediaDevices.getUserMedia({
      video: {facingMode:{ideal:"environment"}, width:{ideal:1920}}, audio:false,
    });
    if (request !== cameraRequest) { media.getTracks().forEach(t => t.stop()); return; }
    stream = media;
    $("video").srcObject = media;
    await $("video").play();
    $("capture").disabled = false;
    controls();
  } catch {
    if (request !== cameraRequest) return;
    stopCamera();
    message("camera", true);
  }
};
$("capture").onclick = () => {
  const video = $("video");
  if (video.videoWidth) showImage(video, video.videoWidth, video.videoHeight);
};
$("cancelCamera").onclick = stopCamera;
window.addEventListener("pagehide", stopCamera);
document.addEventListener("visibilitychange", () => {
  if (document.hidden && !$("cameraBox").hidden) stopCamera();
});

function renderMath(output, text) {
  output.replaceChildren();
  // Text around equations always becomes plain text nodes. Treat all OCR as untrusted.
  const markers = /\\\[([\s\S]*?)\\\]|\\\(([\s\S]*?)\\\)|\$\$([\s\S]*?)\$\$|\$([^$\n]+)\$/g;
  let offset = 0;
  for (const match of text.matchAll(markers)) {
    output.append(text.slice(offset, match.index));
    const part = document.createElement("span");
    const math = match[1] ?? match[2] ?? match[3] ?? match[4];
    try {
      window.katex.render(math, part, {
        output:"mathml", throwOnError:true, trust:false, maxSize:8, maxExpand:400,
        displayMode:match[1] !== undefined || match[3] !== undefined,
      });
    } catch { part.className = "unparsed"; part.textContent = match[0]; }
    output.append(part);
    offset = match.index + match[0].length;
  }
  output.append(text.slice(offset));
  // Keep long expressions within a side note. Very long ones can scroll
  // independently instead of obscuring an adjacent figure.
  for (const part of output.children) {
    if (part.scrollWidth > part.clientWidth + 1) part.classList.add("compact");
  }
}

$("togglePreview").onclick = () => paper.review(!paper.reviewing);
$("newText").onclick = () => paper.addText();
$("deleteBlock").onclick = () => {
  paper.remove();
  message("deleted");
};
$("savePaper").onclick = () => {
  const wasReviewing = paper.reviewing;
  try {
    paper.review(true);
    PaperSnapshot.download($("paper"), document.documentElement.lang);
    message("saved");
  } catch {
    message("saveFailed", true);
  } finally { paper.review(wasReviewing); }
};

function uzbekEdit(transform) {
  const text = transform(writing.value);
  if (text === writing.value) return message("unchanged");
  paper.edit(editor => { editor.value = text; });
  message("adjusted");
}

$("latin").onclick = () => uzbekEdit(UzbekText.toLatin);
$("normalize").onclick = () => uzbekEdit(UzbekText.normalize);
for (const key of letterKeys) {
  key.onclick = () => {
    paper.edit(editor => {
      editor.setRangeText(key.textContent, editor.selectionStart, editor.selectionEnd, "end");
      editor.focus();
    });
  };
}

function cropCanvas() {
  const {x,y,w,h} = selection || {x:0, y:0, w:original.width, h:original.height};
  const cut = document.createElement("canvas");
  cut.width = w;
  cut.height = h;
  cut.getContext("2d").drawImage(original, x, y, w, h, 0, 0, w, h);
  return cut;
}
$("placeFigure").onclick = () => {
  if (!loaded || busy || loading || startPoint) return;
  const cut = cropCanvas();
  paper.addFigure(cut, cut.width / original.width);
  message("placed");
};

function preferSections() {
  return !selection && $("mode").value === "text" && original.height > original.width * 0.60;
}

async function recognize(cut, mode) {
  const photo = cut.width * cut.height > 2000000;
  const body = await new Promise(resolve => cut.toBlob(resolve, photo ? "image/jpeg" : "image/png", 0.96));
  if (!body) throw new Error(label("scanFailed"));
  let response, result;
  try {
    response = await fetch("/api/read?mode=" + mode, {method:"POST",body});
    result = await response.json();
  } catch {
    throw new Error(label("lost"));
  }
  if (!response.ok) throw new Error(ReaderLanguage.apiError(response.status, result.error));
  return result;
}

const reviewSections = SectionReview({
  $, label, recognize, typeset:renderMath,
  setBusy(value) { busy = value; controls(); },
  async getPage(number) {
    const {canvas} = await pdf.render(number);
    if (!pdfTurns) return canvas;
    return orient(document.createElement("canvas"), canvas, canvas.width, canvas.height, pdfTurns);
  },
  append(items) {
    paper.addBatch(items);
    message("sectionsAdded");
  },
});

$("mode").onchange = controls;
$("scan").onclick = () => scan(preferSections());
$("alternateScan").onclick = () => scan(!preferSections());
async function scan(sections) {
  if (!loaded || busy || loading || startPoint) return;
  if (sections) {
    try {
      const cut = cropCanvas();
      reviewSections(cut, pageNumber || 1, selection ? pageNumber : pdf?.count || 1, cut.width / original.width);
    } catch { message("scanFailed", true); }
    return;
  }
  busy = true;
  controls();
  const mode = $("mode").value;
  const start = Date.now();
  const update = () => {
    const seconds = Math.floor((Date.now() - start) / 1000);
    statusText(label("time") + " · " + seconds + " s. " + label(seconds < 40 ? "first" : "long"));
  };
  update();
  const timer = setInterval(update, 1000);
  try {
    const result = await recognize(cropCanvas(), mode);
    let text = result.text;
    if (mode === "formula" && !/^(?:\\\[|\\\(|\$)/.test(text)) text = "\\[" + text + "\\]";
    paper.addText(text);
    if (window.katex && mode === "formula") paper.review(true);
    if (result.truncated) {
      message("truncated", true);
    } else {
      message("check");
    }
  } catch (error) {
    statusText(error.message || label("lost"), true);
  } finally {
    clearInterval(timer);
    busy = false;
    controls();
  }
}
$("undo").onclick = () => {
  paper.restore();
  message("undo");
};
$("copyText").onclick = async () => {
  try {
    await navigator.clipboard.writeText(paper.text());
    $("copyLabel").textContent = label("copied");
    if (paper.hasFigures) message("onlyText");
    setTimeout(() => { $("copyLabel").textContent = label("copy"); }, 1800);
  } catch {
    message("selected", true);
  }
};
$("guide").onclick = () => $("help").showModal();
$("closeHelp").onclick = () => $("help").close();
$("reset").onclick = () => $("confirm").showModal();
$("keep").onclick = () => $("confirm").close();
$("clear").onclick = () => {
  $("confirm").close();
  paper.reset();
  message("cleared");
};

function updateLanguage() {
  ReaderLanguage.apply();
  paper.updateLabels();
  $("copyLabel").textContent = label("copy");
  controls();
  message("check");
}
$("language").onchange = updateLanguage;
paper.reset();
updateLanguage();
