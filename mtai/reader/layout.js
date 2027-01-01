"use strict";

// Positions are in paper pixels, independent of the source image or PDF.
globalThis.PaperLayout = (() => {
  const gap = 14;

  function fit({x, y, w}, sheetWidth) {
    const width = Math.max(0, Math.floor(sheetWidth));
    w = Math.min(width, Math.max(110, Math.round(w)));
    return {
      x: Math.min(width - w, Math.max(0, Math.round(x))),
      y: Math.max(0, Math.round(y)),
      w,
    };
  }

  function place(boxes, w, h, sheetWidth) {
    const width = fit({x:0, y:0, w}, sheetWidth).w;
    const byLeft = [...boxes].sort((a, b) => a.x - b.x);
    // A new horizontal opening can only appear below an existing block.
    const rows = new Set([0]);
    for (const box of boxes) rows.add(Math.ceil(box.y + box.h + gap));

    for (const y of [...rows].sort((a, b) => a - b)) {
      let x = 0;
      for (const box of byLeft) {
        if (x + width + gap <= box.x) break;
        if (y + h + gap <= box.y || y >= box.y + box.h + gap) continue;
        x = Math.max(x, Math.ceil(box.x + box.w + gap));
      }
      // The final row is always clear because the sheet grows downwards.
      if (x + width <= sheetWidth) return {x, y, w:width};
    }
  }

  function sorted(items) {
    return [...items].sort((a, b) => a.y - b.y || a.x - b.x);
  }

  return Object.freeze({fit, place, sorted});
})();
