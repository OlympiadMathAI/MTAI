"use strict";

// Locate quiet horizontal cuts. These are layout suggestions, never a claim
// that a region contains only handwriting or that its contents were read.
const InkRegions = (() => {
  function signal(r, g, b) {
    return Math.min(255 - Math.min(r, g, b), Math.max(r, g, b) - Math.min(r, g, b));
  }

  function profiles(data, width, height) {
    const chroma = new Uint32Array(height), dark = new Uint32Array(height);
    let colored = 0, count = 0;
    const edge = Math.floor(width * 0.02);
    for (let y = 0; y < height; y++) {
      for (let x = edge; x < width - edge; x++) {
        const k = 4 * (y * width + x);
        if (data[k + 3] < 100) continue;
        const r = data[k], g = data[k+1], b = data[k+2];
        if (signal(r,g,b) > 24 && Math.min(r,g,b) < 220) {
          chroma[y]++;
          colored++;
        }
        if (r + 2*g + b < 4*150) {
          dark[y]++;
          count++;
        }
      }
    }
    // Prefer colored ink for locating cuts on printed answer sheets.
    // Never use the mask to erase pixels from the source.
    const color = colored > width * height * 0.002 && colored > count * 0.28;
    return {rows:color ? chroma : dark, color};
  }

  function plan({data, width, height}) {
    const {rows, color} = profiles(data, width, height);
    const ordered = Array.from(rows).sort((a,b) => a-b);
    const percentile = q => ordered[Math.floor(height * q)];
    const high = percentile(0.90);
    const floor = percentile(0.08);
    // Tall uninterrupted strokes with few quiet rows often form a figure.
    const continuous = percentile(0.30) > Math.max(width * 0.004, high * 0.18);
    const figure = (continuous && height > width * 0.62) || high < width * 0.003;
    const cuts = [0];
    const stride = Math.max(100, width * 0.255, height / 10);
    const radius = Math.max(1, Math.round(width * 0.005));
    const searchable = Math.max(1, high - floor);
    const prefix = [0];
    for (const row of rows) prefix.push(prefix.at(-1) + row);
    function cost(y) {
      const a = Math.max(0, y-radius), b = Math.min(height, y+radius);
      return (prefix[b]-prefix[a]) / (b-a) - floor;
    }
    while (height - cuts.at(-1) > stride * 1.38) {
      const prev = cuts.at(-1);
      const target = prev + stride;
      const end = Math.min(height - stride * 0.48, target + stride * 0.33);
      let best = Infinity, cut = 0;
      for (let y = Math.ceil(prev + stride * 0.6); y < end; y++) {
        const score = cost(y) / searchable + 0.6 * ((y - target) / stride) ** 2;
        if (score < best) { best = score; cut = y; }
      }
      if (!cut) break;
      cuts.push(cut);
    }
    cuts.push(height);
    // Flag both neighbors if the gap still contains visible strokes. A
    // fraction or subscript can straddle a cut even on a quiet row.
    const crossings = cuts.slice(1,-1).filter(y => cost(y) + floor > Math.max(2, width * 0.003));
    return {figure, color, cuts, crossings};
  }

  // Make a high-contrast reading copy for colored pen on gray ruling.
  // Gray pencil and black ink can disappear, so this must be opt-in.
  function colorCopy(data) {
    const pixels = new Uint8ClampedArray(data);
    for (let i = 0; i < data.length; i += 4) {
      const strength = signal(data[i], data[i+1], data[i+2]);
      const gray = 255 - 5 * (strength - 15);
      pixels[i] = pixels[i+1] = pixels[i+2] = gray;
    }
    return pixels;
  }

  return {plan, colorCopy};
})();
