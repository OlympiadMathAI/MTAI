"use strict";

// Only pixels selected for OCR leave the tab. Never give a PDF URL to the renderer.
globalThis.ReaderPDF = (() => {
  const maxBytes = 32 * 1024 * 1024;
  const maxPages = 1000;

  function pageText(items) {
    // Preserve explicit PDF line endings. A text layer can have a different
    // reading order from the page, so offer it separately from the scan.
    let text = "";
    for (const item of items) {
      if (typeof item.str !== "string") continue;
      text += item.str + (item.hasEOL ? "\n" : "");
      if (text.length > 60000) return "";
    }
    return text.replace(/\0/g, "").trim();
  }

  function dimensions(width, height) {
    const scale = 2400 / Math.max(width, height);
    const w = Math.round(width * scale), h = Math.round(height * scale);
    if (!Number.isFinite(scale) || !(scale > 0) || !(w >= 20 && h >= 20)) {
      throw new Error("pageSize");
    }
    return {scale, w, h};
  }

  async function open(file) {
    if (!file.size || file.size > maxBytes) throw new Error("pdfSize");
    const data = new Uint8Array(await file.arrayBuffer());
    if (!new TextDecoder().decode(data.subarray(0, 1024)).includes("%PDF-")) {
      throw new Error("badPDF");
    }
    let lib;
    try {
      lib = await import("/pdf.mjs");
      lib.GlobalWorkerOptions.workerSrc = "/pdf.worker.mjs";
    } catch { throw new Error("pdfSetup"); }

    const task = lib.getDocument({
      data, isEvalSupported:false, useWasm:false, useSystemFonts:true,
      enableXfa:false, stopAtErrors:true, maxImageSize:32000000,
      canvasMaxAreaInBytes:32000000, verbosity:0,
    });
    const close = () => task.destroy().catch(() => {});
    try {
      const doc = await task.promise;
      if (!doc.numPages || doc.numPages > maxPages) throw new Error("pdfSize");
      return {
        count:doc.numPages, close,
        async render(number) {
          const page = await doc.getPage(number);
          try {
            const {width, height} = page.getViewport({scale:1});
            const {scale, w, h} = dimensions(width, height);
            const canvas = document.createElement("canvas");
            canvas.width = w;
            canvas.height = h;
            await page.render({
              canvas, viewport:page.getViewport({scale}),
              annotationMode:lib.AnnotationMode.ENABLE, background:"white",
            }).promise;
            let text = "";
            try { text = pageText((await page.getTextContent()).items); }
            catch { /* A missing or broken text layer does not prevent OCR. */ }
            return {canvas, text};
          } finally { page.cleanup(); }
        },
      };
    } catch (err) {
      await close();
      if (err.name === "PasswordException") throw new Error("pdfLocked");
      if (/worker/i.test(err.message)) throw new Error("pdfSetup");
      throw err;
    }
  }

  return Object.freeze({open, dimensions, pageText});
})();
