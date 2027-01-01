"use strict";

// Save a read-only copy. Do not export the source document, editor or controls.
globalThis.PaperSnapshot = (() => {
  const mathTags = new Set((
    "math semantics annotation mrow mi mn mo mtext ms mspace mfrac msqrt mroot " +
    "mstyle merror mpadded mphantom menclose msub msup msubsup munder mover " +
    "munderover mmultiscripts mprescripts none mtable mtr mlabeledtr mtd"
  ).split(" "));
  const mathAttrs = new Set((
    "display displaystyle mathvariant mathsize scriptlevel stretchy symmetric largeop " +
    "accent accentunder fence separator lspace rspace minsize maxsize movablelimits " +
    "width height depth voffset linethickness columnalign columnspacing columnlines " +
    "rowalign rowspacing rowlines notation mathcolor mathbackground"
  ).split(" "));

  function escape(value) {
    return value.replaceAll("&", "&amp;").replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;").replaceAll('"', "&quot;");
  }

  // Rebuild a small subset of the preview tree. No links, arbitrary style,
  // event handlers or active HTML from the document can enter the snapshot.
  function serialize(node) {
    if (node.nodeType === 3) return escape(node.data);
    if (node.nodeType !== 1) return "";
    const tag = node.localName;
    let attributes = "";
    if (tag === "span") {
      if (node.classList.contains("unparsed")) attributes = ' class="unparsed"';
      else if (node.classList.contains("compact")) attributes = ' class="compact"';
    } else if (mathTags.has(tag)) {
      if (tag === "annotation") {
        return '<annotation encoding="application/x-tex">' + escape(node.textContent) + "</annotation>";
      }
      for (const {name, value} of node.attributes) {
        if (mathAttrs.has(name)) attributes += " " + name + '="' + escape(value) + '"';
      }
    } else return "";
    return "<" + tag + attributes + ">" + Array.from(node.childNodes, serialize).join("") + "</" + tag + ">";
  }

  function pixels(value) {
    const n = parseFloat(value);
    if (!Number.isFinite(n) || n < 0) throw new Error("Invalid paper dimensions");
    return n + "px";
  }

  function snapshot(surface, lang) {
    const uz = lang === "uz";
    const nonce = Array.from(crypto.getRandomValues(new Uint8Array(16)),
      byte => byte.toString(16).padStart(2, "0")).join("");
    const rules = [], blocks = [];
    for (const piece of surface.querySelectorAll(":scope > .piece")) {
      const figure = piece.querySelector(":scope > canvas.figure");
      let body;
      if (figure) {
        const url = figure.toDataURL("image/png");
        if (!url.startsWith("data:image/png;base64,")) throw new Error("Missing figure");
        body = '<img src="' + escape(url) + '" alt="' + (uz ? "Chizma" : "Figure") + '">';
      } else {
        const clone = piece.querySelector(":scope > .content").cloneNode(true);
        body = Array.from(clone.childNodes, serialize).join("");
      }
      const {left, top, width} = piece.style;
      blocks.push("<div>" + body + "</div>");
      rules.push("main>div:nth-child(" + blocks.length + "){left:" + pixels(left) +
        ";top:" + pixels(top) + ";width:" + pixels(width) + "}");
    }
    return [
      '<!doctype html><html lang="' + (uz ? "uz" : "en") + '"><head><meta charset="utf-8">',
      '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src data:; ' +
      "style-src 'nonce-" + nonce + "'; base-uri 'none'; form-action 'none'\">",
      '<meta name="viewport" content="width=device-width,initial-scale=1">',
      "<title>MTAI · " + (uz ? "Yechim" : "Solution") + "</title>",
      '<style nonce="' + nonce + '">',
      "body{margin:0;background:white;color:#1e312e;font:18px/1.5 Georgia,'Times New Roman',serif}",
      "main{position:relative;margin:auto;width:" + pixels(surface.clientWidth) +
      ";min-height:" + pixels(surface.scrollHeight) + "}",
      "main>div{position:absolute;white-space:pre-wrap;overflow-wrap:anywhere}",
      "img{display:block;width:100%;height:auto}",
      "math{font-size:1.2em}math[display=block]{font-size:1.55em;margin:16px auto}",
      "main>div>span:has(math){display:inline-block;vertical-align:middle;max-width:100%;overflow:auto}",
      "main>div>span:has(math[display=\"block\"]){display:block}",
      "main>div>span.compact{zoom:.68}",
      ".unparsed{color:#9d4727}", ...rules,
      "</style></head><body><main>", ...blocks, "</main></body></html>",
    ].join("\n");
  }

  function download(surface, lang) {
    const data = new Blob([snapshot(surface, lang)], {type:"text/html;charset=utf-8"});
    const anchor = document.createElement("a");
    anchor.download = "mtai-paper.html";
    const url = URL.createObjectURL(data);
    try {
      anchor.href = url;
      document.body.append(anchor);
      anchor.click();
    } finally {
      anchor.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
    }
  }

  return Object.freeze({download});
})();
