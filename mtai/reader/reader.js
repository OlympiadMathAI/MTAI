"use strict";
const $ = id => document.getElementById(id);
const board = $("board"), preview = $("preview"), writing = $("writing");
const original = document.createElement("canvas");
let loaded = false, busy = false, stream = null, selection = null, startPoint = null;
let undoText = null, loading = false, cameraRequest = 0;

function message(text, error = false) {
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
  $("scanLabel").textContent = busy ? "Reading…" : writing.value.trim() ? "Append scan" : "Read image";
  $("prompt").textContent = stream ? "Use even light and hold still." :
    loaded ? (selection ? "Reading the selection" : "Drag to select a few lines") : "JPEG or PNG · Up to 10 MiB";
  for (const id of ["rotatePage","replace","undoCrop","discard","mode","useExample","uploadFile","useCamera"]) {
    $(id).disabled = blocked;
  }
  const empty = !writing.value.trim();
  $("copyText").disabled = empty;
  $("reset").disabled = busy || !writing.value;
  $("togglePreview").hidden = empty || !window.katex;
  $("undo").hidden = undoText === null || busy;
  const lines = empty ? 0 : writing.value.split("\n").length;
  $("count").textContent = lines + (lines === 1 ? " line" : " lines");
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
function showImage(source, w, h, rotate = false) {
  const scale = Math.min(1, 2400 / Math.max(w, h));
  preview.width = original.width = Math.round((rotate ? h : w) * scale);
  preview.height = original.height = Math.round((rotate ? w : h) * scale);
  const ctx = original.getContext("2d");
  ctx.fillStyle = "#fff";
  ctx.fillRect(0, 0, original.width, original.height);
  if (rotate) { ctx.translate(original.width, 0); ctx.rotate(Math.PI / 2); }
  ctx.drawImage(source, 0, 0, Math.round(w * scale), Math.round(h * scale));
  loaded = true;
  selection = null;
  stopCamera();
  $("photograph").hidden = false;
  renderPhoto();
  controls();
  message("For a single equation, choose One formula. For a paragraph, select a few lines at a time.");
}
$("rotatePage").onclick = () => {
  const tmp = document.createElement("canvas");
  tmp.width = original.width;
  tmp.height = original.height;
  tmp.getContext("2d").drawImage(original, 0, 0);
  showImage(tmp, tmp.width, tmp.height, true);
};
$("discard").onclick = () => {
  loaded = false;
  selection = null;
  original.width = preview.width = 0;
  $("mode").value = "text";
  $("photograph").hidden = true;
  $("start").hidden = false;
  controls();
  message("Photo removed. Any transcribed text stays in the editor.");
};
$("useExample").onclick = () => {
  $("mode").value = "formula";
  showImage($("example"), $("example").width, $("example").height);
  message("Select Read image to transcribe the example. The first scan loads the model.");
};

async function loadFile(file) {
  if (!file || loading || busy) return;
  if (!["image/jpeg","image/png"].includes(file.type) || file.size > 10485760) {
    message("Choose a JPEG or PNG no larger than 10 MiB.", true);
    return;
  }
  loading = true;
  controls();
  try {
    const image = await createImageBitmap(file, {imageOrientation:"from-image"});
    try {
      if (image.width * image.height > 24000000 || Math.min(image.width, image.height) < 20) {
        message("Crop your image to 24 megapixels or less. Each side must be at least 20 pixels.", true);
        return;
      }
      showImage(image, image.width, image.height);
    } finally { image.close(); }
  } catch {
    message("This image could not be opened. Try a different JPEG or PNG.", true);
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
    message("Camera unavailable. Allow camera access or choose an image instead.", true);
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

function edit() {
  $("rendered").replaceChildren();
  $("rendered").hidden = true;
  writing.hidden = false;
  $("togglePreview").textContent = "Preview";
}

function previewMath() {
  const output = $("rendered");
  output.replaceChildren();
  // Text around equations always becomes plain text nodes. Treat all OCR as untrusted.
  const markers = /\\\[([\s\S]*?)\\\]|\\\(([\s\S]*?)\\\)|\$\$([\s\S]*?)\$\$|\$([^$\n]+)\$/g;
  let offset = 0;
  for (const match of writing.value.matchAll(markers)) {
    output.append(writing.value.slice(offset, match.index));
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
  output.append(writing.value.slice(offset));
  writing.hidden = true;
  output.hidden = false;
  $("togglePreview").textContent = "Edit text";
}
$("togglePreview").onclick = () => {
  if (!writing.hidden) previewMath();
  else { edit(); writing.focus(); }
};
function crop() {
  const {x,y,w,h} = selection || {x:0, y:0, w:original.width, h:original.height};
  const cut = document.createElement("canvas");
  cut.width = w;
  cut.height = h;
  cut.getContext("2d").drawImage(original, x, y, w, h, 0, 0, w, h);
  const photo = w * h > 2000000;
  return new Promise(resolve => cut.toBlob(resolve, photo ? "image/jpeg" : "image/png", 0.96));
}
$("scan").onclick = async () => {
  if (!loaded || busy || loading || startPoint) return;
  busy = true;
  controls();
  const mode = $("mode").value;
  const start = Date.now();
  const update = () => {
    const seconds = Math.floor((Date.now() - start) / 1000);
    message("Reading on this computer · " + seconds + " s. " +
      (seconds < 40 ? "The first scan loads the model." : "Long passages can take several minutes."));
  };
  update();
  const timer = setInterval(update, 1000);
  try {
    const body = await crop();
    if (!body) throw new Error();
    const response = await fetch("/api/read?mode=" + mode, {method:"POST",body});
    const result = await response.json();
    if (!response.ok) { message(result.error, true); return; }
    undoText = writing.value;
    let text = result.text;
    if (mode === "formula" && !/^(?:\\\[|\\\(|\$)/.test(text)) text = "\\[" + text + "\\]";
    writing.value += (writing.value && !writing.value.endsWith("\n") ? "\n" : "") + text;
    edit();
    writing.scrollTop = writing.scrollHeight;
    if (window.katex && mode === "formula") {
      previewMath();
      $("rendered").scrollTop = $("rendered").scrollHeight;
    }
    if (result.truncated) {
      message("The reader reached its limit. The last line may be cut off. Undo and select a smaller area.", true);
    } else {
      message("Review the symbols against the image. In particular, check minus signs, exponents and similar letters.");
    }
  } catch {
    message("The local reader did not respond. Check the terminal and try again.", true);
  } finally {
    clearInterval(timer);
    busy = false;
    controls();
  }
};
writing.oninput = () => { undoText = null; controls(); };
$("undo").onclick = () => {
  writing.value = undoText;
  undoText = null;
  edit();
  controls();
  message("Last scan removed.");
};
$("copyText").onclick = async () => {
  try {
    await navigator.clipboard.writeText(writing.value);
    $("copyLabel").textContent = "Copied";
    setTimeout(() => { $("copyLabel").textContent = "Copy"; }, 1800);
  } catch {
    edit();
    writing.select();
    message("Text selected. Use your keyboard's copy command.");
  }
};
$("guide").onclick = () => $("help").showModal();
$("closeHelp").onclick = () => $("help").close();
$("reset").onclick = () => $("confirm").showModal();
$("keep").onclick = () => $("confirm").close();
$("clear").onclick = () => {
  $("confirm").close();
  writing.value = "";
  undoText = null;
  edit();
  controls();
  message("Transcript cleared.");
};
controls();
