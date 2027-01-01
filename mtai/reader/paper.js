"use strict";

// The only editable element moves between blocks. Crops remain canvases so
// their pixels never pass through OCR, markup, or a network request.
globalThis.PaperEditor = function(surface, editor, typeset, label, changed) {
  const {fit, place, sorted} = PaperLayout;
  const scroller = surface.parentElement;
  let items = [], active = null, undo = null, preview = false;
  let editLayout = [];
  const width = () => surface.clientWidth;
  const hasContent = item => item.figure || item.text.trim();
  const hasWork = () => items.some(hasContent);
  const text = () => sorted(items).filter(b => !b.figure && hasContent(b)).map(b => b.text).join("\n");
  const geometry = item => ({x:item.x, y:item.y, w:item.w, h:item.el.offsetHeight});

  function remember() {
    // One reversible operation. Keep the original canvas, not a copy of its pixels.
    undo = {
      blocks:items.map(({x,y,w,text,figure}) => ({x,y,w,text,figure})),
      selected:items.indexOf(active), top:scroller.scrollTop,
    };
  }

  function position(item, box) {
    Object.assign(item, fit(box, width()));
    Object.assign(item.el.style, {
      left:item.x + "px", top:item.y + "px", width:item.w + "px",
    });
  }

  function grow() {
    const bottom = items.reduce((max, b) => Math.max(max, b.y + b.el.offsetHeight), 0);
    surface.style.height = bottom + 54 + "px";
  }

  function sizeEditor() {
    if (editor.hidden) return;
    editor.style.height = "0px";
    editor.style.height = Math.max(27, editor.scrollHeight) + "px";
  }

  function makeRoom() {
    // A paragraph can gain lines while editing or when math is typeset.
    const placed = [];
    for (const item of sorted(items)) {
      for (const other of placed) {
        if (item.x < other.x + other.w && other.x < item.x + item.w &&
            item.y < other.y + other.h + 8) {
          position(item, {...item, y:other.y + other.h + 14});
        }
      }
      placed.push(geometry(item));
    }
    grow();
  }

  function show(item) {
    const selected = active === item && !preview;
    item.el.classList.toggle("chosen", selected);
    item.el.classList.toggle("empty", !hasContent(item));
    if (item.figure) return;
    item.content.hidden = selected;
    if (selected) {
      item.el.append(editor);
      editor.hidden = false;
      editor.value = item.text;
      sizeEditor();
    } else {
      item.content.replaceChildren();
      if (preview && window.katex) typeset(item.content, item.text);
      else item.content.textContent = item.text;
    }
  }

  function activate(item) {
    if (active === item) return;
    const before = active;
    editor.hidden = true;
    active = item;
    if (before) {
      if (!hasContent(before)) {
        before.el.remove();
        items.splice(items.indexOf(before), 1);
      } else show(before);
    }
    if (item) show(item);
    grow();
    changed();
  }

  function reveal(item) {
    if (!item) return;
    const bottom = item.y + item.el.offsetHeight + 42;
    if (item.y < scroller.scrollTop || bottom > scroller.scrollTop + scroller.clientHeight) {
      scroller.scrollTop = Math.max(0, Math.min(item.y, bottom - scroller.clientHeight));
    }
  }

  function handle(item, target, resize = false) {
    let drag;
    function adjust(start, dx, dy) {
      position(item, resize ?
        {...start, w:Math.min(width() - start.x, start.w + dx)} :
        {...start, x:start.x + dx, y:start.y + dy});
      if (!item.figure) sizeEditor();
      grow();
    }
    target.onpointerdown = event => {
      if (preview || !event.isPrimary || event.button !== 0) return;
      activate(item);
      target.setPointerCapture(event.pointerId);
      drag = {box:geometry(item), x:event.clientX, y:event.clientY, moved:false};
    };
    target.onpointermove = event => {
      if (!drag || !event.isPrimary) return;
      const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
      if (!drag.moved) {
        if (Math.abs(dx) + Math.abs(dy) < 3) return;
        remember();
        drag.moved = true;
      }
      adjust(drag.box, dx, dy);
    };
    target.onlostpointercapture = () => {
      if (drag && drag.moved) {
        if (resize) makeRoom();
        changed();
      }
      drag = null;
    };
    if (target === item.figure) return;
    target.onkeydown = event => {
      const step = event.shiftKey ? 20 : 4;
      const delta = {ArrowLeft:[-step,0], ArrowRight:[step,0], ArrowUp:[0,-step], ArrowDown:[0,step]}[event.key];
      if (!delta || (resize && !delta[0])) return;
      event.preventDefault();
      activate(item);
      remember();
      adjust(geometry(item), ...delta);
      if (resize) makeRoom();
      reveal(item);
      changed();
    };
  }

  function build(data) {
    const el = document.createElement("div");
    el.className = "piece";
    const content = data.figure || document.createElement("div");
    const item = {...data, el, content};
    if (data.figure) {
      content.className = "figure";
      content.setAttribute("role", "img");
      handle(item, content);
    } else {
      content.className = "content";
      content.onclick = () => {
        if (preview) return;
        activate(item);
        editor.focus();
      };
    }
    el.append(content);
    for (const action of ["moveBlock","resizeBlock"]) {
      const button = document.createElement("button");
      button.className = action;
      button.type = "button";
      button.textContent = action === "moveBlock" ? "✥" : "◢";
      button.title = label(action);
      button.onfocus = () => activate(item);
      button.onclick = () => activate(item);
      el.append(button);
      handle(item, button, action === "resizeBlock");
    }
    surface.append(el);
    items.push(item);
    position(item, data);
    show(item);
    return item;
  }

  function review(enable) {
    if (preview === enable) return;
    // Review may need more height for fractions. Never move the student's
    // original editing positions as a side effect of previewing or saving.
    if (enable) editLayout = items.map(geometry);
    else items.forEach((item, i) => position(item, editLayout[i]));
    preview = enable;
    surface.classList.toggle("reviewing", preview);
    editor.hidden = true;
    for (const item of items) show(item);
    if (preview) makeRoom();
    else grow();
    changed();
  }

  function insert(value, figure, location, focus = true) {
    review(false);
    if (value || figure || hasWork()) surface.style.width = width() + "px";
    if (value || figure || hasWork()) remember();
    activate(null);
    const w = location?.w || width();
    const other = items.map(geometry);
    const item = build({text:value, figure, w, x:0, y:0});
    const box = location && !figure ? location : place(other, w, item.el.offsetHeight, width());
    position(item, box);
    activate(item);
    if (!figure && !value && focus) editor.focus({preventScroll:true});
    makeRoom();
    reveal(item);
    changed();
  }

  function clear() {
    items = [];
    active = null;
    undo = null;
    preview = false;
    editLayout = [];
    surface.classList.remove("reviewing");
    surface.style.width = "";
    surface.replaceChildren();
    editor.hidden = true;
    editor.value = "";
    scroller.scrollTop = 0;
  }

  function restore() {
    if (!undo) return;
    const {blocks, selected, top} = undo;
    clear();
    for (const data of blocks) build(data);
    if (items.length) {
      surface.style.width = width() + "px";
      activate(items[selected] || items[0]);
    }
    else insert("", null);
    grow();
    scroller.scrollTop = top;
    updateLabels();
    changed();
  }

  function remove() {
    if (!active) return;
    remember();
    active.el.remove();
    items.splice(items.indexOf(active), 1);
    active = null;
    editor.hidden = true;
    if (!items.length) {
      insert("", null);
      updateLabels();
    }
    grow();
    changed();
  }

  function sync() {
    if (!active || editor.hidden) return;
    if (editor.value && !surface.style.width) surface.style.width = width() + "px";
    active.text = editor.value;
    active.el.classList.toggle("empty", !hasContent(active));
    sizeEditor();
    makeRoom();
    changed();
  }
  editor.oninput = () => {
    undo = null; // Native text undo takes over after a keystroke.
    sync();
  };

  function updateLabels() {
    for (const item of items) {
      for (const button of item.el.querySelectorAll("button")) {
        button.title = label(button.className);
        button.setAttribute("aria-label", button.title);
      }
      if (item.figure) item.figure.setAttribute("aria-label", label("figure"));
    }
  }

  function addText(value = "", location = null) {
    insert(value, null, location);
    updateLabels();
  }

  function figureWidth(fraction = 1) {
    return Math.round(width() * Math.min(1, Math.max(0.46, fraction)));
  }

  function addBatch(sections) {
    const blocks = sections.filter(section => section.canvas || section.text?.trim());
    if (!blocks.length) return 0;
    review(false);
    surface.style.width = width() + "px";
    remember();
    activate(null);
    // The scan has a reading order. Filling earlier gaps could put a small
    // figure above the paragraph it belongs to, so append below the draft.
    let y = items.reduce((top, b) => Math.max(top, b.y + b.el.offsetHeight + 14), 0);
    let last;
    for (const {text, canvas, fraction} of blocks) {
      const w = canvas ? figureWidth(fraction) : width();
      last = build({text:canvas ? "" : text, figure:canvas || null, x:0, y, w});
      y += last.el.offsetHeight + 14;
    }
    activate(last);
    updateLabels();
    reveal(last);
    return blocks.length;
  }

  // Keep a blank sheet responsive. Once started, retain its logical width
  // so moving to a narrow window doesn't change the relative positions.
  new ResizeObserver(() => {
    if (!hasWork() && items.length === 1 && active) {
      surface.style.width = "";
      position(active, {...active, w:width() - active.x});
    }
  }).observe(scroller);

  surface.onclick = event => {
    if (event.target !== surface || preview) return;
    const x = Math.min(width() - 110, event.offsetX);
    addText("", {x, y:event.offsetY, w:width() - x});
  };

  return {
    hasWork, text, restore, remove, review, addText, addBatch, updateLabels,
    get canUndo() { return !!undo; },
    get reviewing() { return preview; },
    get selected() { return !!active && !!hasContent(active) && !preview; },
    get hasFigures() { return items.some(b => b.figure); },
    addFigure(canvas, fraction) {
      insert("", canvas, {w:figureWidth(fraction)});
      updateLabels();
    },
    edit(change) {
      if (editor.hidden) return;
      remember();
      change(editor);
      sync();
    },
    reset() {
      clear();
      insert("", null, null, false);
      updateLabels();
    },
  };
};
