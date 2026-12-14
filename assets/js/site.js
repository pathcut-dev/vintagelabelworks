/* Shared by every page: header, footer, and the big before/after view. */
(function () {
  const S = window.SITE;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  // Logo: a riveted nameplate with VLW.
  const logo = `<svg viewBox="0 0 66 50" aria-hidden="true">
    <rect x="2" y="3" width="62" height="44" rx="6" fill="#b8231b" stroke="#1b1a17" stroke-width="3"/>
    <rect x="8" y="9" width="50" height="32" rx="2.5" fill="none" stroke="#f3ecdc" stroke-width="1.8"/>
    <g fill="#c9962b"><circle cx="8" cy="9" r="2.4"/><circle cx="58" cy="9" r="2.4"/><circle cx="8" cy="41" r="2.4"/><circle cx="58" cy="41" r="2.4"/></g>
    <text x="33" y="32.5" text-anchor="middle" font-family="Oswald, Impact, sans-serif" font-weight="700" font-size="18" letter-spacing="1" fill="#f3ecdc">VLW</text>
  </svg>`;
  const brand = `<a class="brand" href="index.html">${logo}<span><b>${esc(S.name)}</b><small>${esc(S.byline)}</small></span></a>`;

  const page = document.body.dataset.page;
  const header = document.createElement("header");
  header.className = "site-header";
  header.innerHTML = `<div class="wrap nav">${brand}
    <nav class="nav-links"><a href="index.html" class="${page === "home" ? "active" : ""}">Work</a><a href="about.html" class="${page === "about" ? "active" : ""}">About</a><a href="contact.html" class="${page === "contact" ? "active" : ""}">Contact</a>${page === "home" ? "" : `<form class="nav-search" action="index.html" role="search"><input type="search" name="q" placeholder="Search labels" aria-label="Search labels"></form>`}</nav></div>`;
  document.body.prepend(header);

  const footer = document.createElement("footer");
  footer.className = "site-footer";
  footer.innerHTML = `<div class="wrap foot">${brand}
    <span>Reproduction labels, decals and nameplates for restorations &middot; <a href="contact.html">Contact</a> &middot; <a href="${esc(S.instagram)}" target="_blank" rel="noopener">Instagram @mattblast</a> &middot; <a href="${esc(S.garageJournal)}" target="_blank" rel="noopener">GarageJournal thread</a></span>
    <span>&copy; ${new Date().getFullYear()} ${esc(S.name)}. Trademarks belong to their owners.</span></div>`;
  document.body.append(footer);

  // Big view: new and original side by side, with the story and a "ask about this" button.
  // A job with no "before" but more photos shows its first extra photo next to the new label.
  const pairOf = (g) => (g.before ? [g.before, "Before", g.after, "After"] : g.more && g.more.length ? [g.after, "", g.more[0], ""] : null);
  // A job with a slider shows its after photo among the extra photos instead.
  // Several labels in one photo: each has its own slider ("overlays"); one label: "overlay" over the before photo.
  const OLDON = new Set(["p070e", "p070d", "p070c", "p070b", "p020", "p200", "p052", "p178", "p074", "p039", "p041", "p022", "p003", "p062", "p110", "p153"]); // overlayOn is a photo of the old label
  const slidesOf = (g) => (g.overlays && g.overlays.length ? g.overlays : g.overlay && (g.overlayOn || g.before) ? [{ on: g.overlayOn || g.before, overlay: g.overlay, print: !!g.overlayOn && g.overlayOn !== g.after && !OLDON.has(g.id) }] : []);
  const hasSlider = (g) => slidesOf(g).length > 0;
  // Under a three-layer slider the old photo is listed too (first), so the old label, the drawing and the finished label all show below it.
  const restOf = (g) => {
    if (!hasSlider(g)) return (g.more || []).slice(g.before ? 0 : 1);
    const sl = slidesOf(g), old3 = sl.filter((s) => s.print3).map((s) => s.on), on = new Set(sl.filter((s) => !s.print3).map((s) => s.on));
    return [...new Set([...old3, ...[g.after, g.before], ...(g.more || [])])].filter((x) => x && !on.has(x));
  };
  // A slide may name its two tags ("left", "right") and its caption, e.g. a drawing under the finished label (p039).
  // Slider: the old label, with the drawing (bent to fit the photo) laid over its right-hand part.
  // Three-layer sliders: the two handles sit near the top and bottom ("split") instead of both in the middle, so they don't cover the label.
  const slider = (g, lazy, sl = slidesOf(g)[0]) => sl.print3 ? `<div class="cmpbox"><div class="cmp three${sl.stack ? " stack" : ""} split" data-cmp data-three="1" role="slider" tabindex="0" aria-label="Drag either handle to compare the old label, the drawing and the finished label" aria-valuemin="0" aria-valuemax="100" aria-valuenow="67" style="--x:33%;--y:67%">
    <img src="${esc(sl.on)}" alt="${esc(g.title)} - old label"${lazy ? ' loading="lazy"' : ""} draggable="false">
    <img class="ov" src="${esc(sl.overlay)}" alt="${esc(g.title)} - the drawing on the old label"${lazy ? ' loading="lazy"' : ""} draggable="false">
    <img class="ov2" src="${esc(sl.print3)}" alt="${esc(g.title)} - the finished label"${lazy ? ' loading="lazy"' : ""} draggable="false">
    <span class="tag l">Old</span><span class="tag m">Drawing</span><span class="tag r p">Printed</span><span class="knob" aria-hidden="true"></span><span class="knob k2" aria-hidden="true"></span></div></div>` : `<div class="cmpbox"><div class="cmp" data-cmp role="slider" tabindex="0" aria-label="Drag to compare the old label with the drawing" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50" style="--x:50%">
    <img src="${esc(sl.on)}" alt="${esc(g.title)} - ${esc((sl.left || (sl.print ? "the print" : "old label")).toLowerCase())}"${lazy ? ' loading="lazy"' : ""} draggable="false">
    <img class="ov" src="${esc(sl.overlay)}" alt="${esc(g.title)} - ${esc((sl.right || "the drawing on the old label").toLowerCase())}"${lazy ? ' loading="lazy"' : ""} draggable="false">
    <span class="tag l">${esc(sl.left || (sl.print ? "Printed" : "Old"))}</span><span class="tag r">${esc(sl.right || "Drawing")}</span><span class="knob" aria-hidden="true"></span></div></div>`;
  // The slider takes the old photo's shape, as big as fits its box, so the handle always runs across the label.
  function fit(el) {
    const img = el.querySelector("img"); if (!img || !img.naturalWidth) return;
    const box = el.parentElement.getBoundingClientRect(); if (!box.width || !box.height) return;
    const ar = img.naturalWidth / img.naturalHeight; let w = box.width, h = w / ar;
    if (h > box.height) { h = box.height; w = h * ar; }
    el.style.width = w + "px"; el.style.height = h + "px";
  }
  const fitAll = () => document.querySelectorAll(".cmp").forEach(fit);
  document.addEventListener("load", (e) => { const el = e.target.closest && e.target.closest(".cmp"); if (el) fit(el); }, true);
  window.addEventListener("resize", fitAll);
  function shots(g) {
    const rest = restOf(g);
    const extra = rest.length ? `<span class="more-badge">+${rest.length} photo${rest.length > 1 ? "s" : ""}</span>` : "";
    if (hasSlider(g)) return extra + slider(g, true);
    const p = pairOf(g);
    const shot = (src, cap, isNew) => `<div class="shot${isNew ? " new" : ""}"><img src="${esc(src)}" alt="${esc(g.title)}${cap ? " - " + cap.toLowerCase() : ""}" loading="lazy">${cap ? `<span>${cap}</span>` : ""}</div>`;
    return extra + (p
      ? `<div class="shots">${shot(p[0], p[1], !g.before)}${shot(p[2], p[3], !!g.before)}</div>`
      : `<div class="shots one">${shot(g.after, "", true)}</div>`);
  }

  // Dragging a slider (on a tile or in the big view). A tap without dragging is left as a click (opens the job).
  let drag = null;
  const getV = (el, k) => parseFloat(el.style.getPropertyValue("--" + k));
  // three layers (old, drawing, print): two handles ("stack": print stays on top, so once crossed the drawing is covered), --x and --y; they can pass each other: old left of both, drawing between, print right of both
  const setX = (el, x, k = el.dataset.three ? el.dataset.k || "y" : "x") => {
    x = Math.max(0, Math.min(100, x));
    el.style.setProperty("--" + k, x + "%"); el.setAttribute("aria-valuenow", Math.round(x)); if (el.dataset.three) el.classList.toggle("crossed", getV(el, "y") < getV(el, "x"));
  };
  const xAt = (el, e) => { const r = el.getBoundingClientRect(); return ((e.clientX - r.left) / r.width) * 100; };
  // two fingers on the picture = pinch to zoom, not a drag
  const touches = new Set();
  document.addEventListener("pointerdown", (e) => { if (e.pointerType === "touch") touches.add(e.pointerId); if (touches.size > 1) drag = null; }, true);
  const lift = (e) => touches.delete(e.pointerId);
  document.addEventListener("pointerup", lift, true); document.addEventListener("pointercancel", lift, true);
  document.addEventListener("pointerdown", (e) => {
    const el = e.target.closest("[data-cmp]");
    if (!el || e.button > 0 || touches.size > 1) return;
    drag = { el, x0: e.clientX, y0: e.clientY, moved: false, id: e.pointerId };
    if (el.dataset.three) {
      const p = xAt(el, e), ax = getV(el, "x"), ay = getV(el, "y");
      // split handles: when the two lines are close together, the top half of the picture moves the top handle, the bottom half the bottom one
      const r = el.getBoundingClientRect();
      el.dataset.k = el.classList.contains("split") && Math.abs(ax - ay) < 12 ? (e.clientY - r.top < r.height / 2 ? "x" : "y") : Math.abs(p - ax) < Math.abs(p - ay) ? "x" : "y";
    }
  });
  document.addEventListener("pointermove", (e) => {
    if (!drag || e.pointerId !== drag.id || touches.size > 1) { if (touches.size > 1) drag = null; return; }
    if (!drag.moved && Math.abs(e.clientX - drag.x0) > 5 && Math.abs(e.clientX - drag.x0) > Math.abs(e.clientY - drag.y0)) {
      drag.moved = true; try { drag.el.setPointerCapture(e.pointerId); } catch {}
    }
    if (drag.moved) { setX(drag.el, xAt(drag.el, e)); e.preventDefault(); }
  });
  // Once a sideways drag has started, keep the page from scrolling for the rest of that touch,
  // so moving the finger up or down mid-drag doesn't hand the gesture to the page (iPhone Safari cancels the drag).
  // The decision (slide or scroll) is made here, on the touch itself, so it is in place before the browser decides to scroll,
  // and the handle follows the touch even if the browser has cancelled the pointer.
  document.addEventListener("touchmove", (e) => {
    if (!drag || e.touches.length > 1) return;
    const t = e.touches[0];
    if (!drag.moved) {
      const dx = Math.abs(t.clientX - drag.x0), dy = Math.abs(t.clientY - drag.y0);
      if (dx > 5 && dx > dy) drag.moved = true; else return;
    }
    if (e.cancelable) e.preventDefault();
    setX(drag.el, xAt(drag.el, t));
  }, { passive: false });
  const end = () => { if (drag && drag.moved) drag.el.dataset.dragged = "1"; drag = null; };
  document.addEventListener("pointerup", end);
  // a cancelled pointer ends the drag, unless it is a touch already sliding: then the touch's own end does
  document.addEventListener("pointercancel", (e) => { if (!(drag && drag.moved && e.pointerType === "touch")) drag = null; });
  document.addEventListener("touchend", (e) => { if (!e.touches.length) end(); });
  document.addEventListener("touchcancel", () => (drag = null));
  // a click straight after a drag is not a tap: swallow it
  document.addEventListener("click", (e) => { const el = e.target.closest("[data-cmp]"); if (el && el.dataset.dragged) { delete el.dataset.dragged; e.stopPropagation(); e.preventDefault(); } }, true);
  document.addEventListener("keydown", (e) => {
    const el = e.target.closest && e.target.closest("[data-cmp]");
    if (!el || (e.key !== "ArrowLeft" && e.key !== "ArrowRight")) return;
    const k = el.dataset.three ? el.dataset.k || "y" : "x"; setX(el, getV(el, k) + (e.key === "ArrowLeft" ? -5 : 5), k); e.preventDefault(); e.stopPropagation();
  });

  let lb, savedY = 0, cameFrom = null;
  function open(g) {
    if (!lb) {
      lb = document.createElement("div");
      lb.className = "lightbox"; lb.setAttribute("role", "dialog"); lb.setAttribute("aria-modal", "true"); lb.setAttribute("aria-label", "Label photos and story");
      lb.innerHTML = `<button class="x" aria-label="Close">&times;</button><div class="inner"></div>`;
      lb.addEventListener("click", (e) => {
        if (e.target === lb || e.target.closest(".x")) return close();
      });
      document.addEventListener("keydown", (e) => e.key === "Escape" && close());
      document.body.append(lb);
    }
    const fig = (src, cap) => `<figure><img src="${esc(src)}" alt="${esc(g.title)}${cap ? " - " + cap.toLowerCase() : ""}">${cap ? `<figcaption>${cap}</figcaption>` : ""}</figure>`;
    const p = pairOf(g), rest = restOf(g);
    const top = hasSlider(g)
      ? slidesOf(g).map((sl, i, all) => `<figure class="compare">${slider(g, false, sl)}<figcaption>${sl.print3 ? "The old label, the drawing and the finished label: drag either handle to compare" : sl.caption ? esc(sl.caption) : `${g.levels ? (sl.print ? "Step 2 - the drawing and the finished label" : "Step 1 - the old label and the drawing") : `${sl.print ? "The printed label" : "The old label"}${all.length > 1 ? ` ${i + 1} of ${all.length}` : ""} and the drawing`}: drag the handle to compare`}</figcaption></figure>`).join("")
      : `<div class="big ${p ? "" : "one"}">${p ? fig(p[0], p[1]) + fig(p[2], p[3]) : fig(g.after, "Reproduction")}</div>`;
    // Photos straight under the slider, in order: the original, the drawing(s), then the new label and any others.
    const isOld = (m) => m === g.before || slidesOf(g).some((s) => s.print3 && s.on === m);
    const drawings = g.drawings || (g.drawing ? [g.drawing] : []);
    const photos = [
      ...rest.filter(isOld).map((m) => [m, "Original", ""]),
      ...drawings.map((d, i, all) => [d, `Drawing${all.length > 1 ? ` ${i + 1} of ${all.length}` : ""}`, " drawing"]),
      ...rest.filter((m) => !isOld(m)).map((m) => [m, m === g.after ? "New" : "", ""]),
    ];
    lb.querySelector(".inner").innerHTML = `${top}
      ${photos.length ? `<div class="photos">${photos.map(([src, cap, cls]) => `<figure class="photo${cls}"><img src="${esc(src)}" alt="${esc(g.title)}${cap ? " - " + esc(cap.toLowerCase()) : ""}" loading="lazy">${cap ? `<figcaption>${esc(cap)}</figcaption>` : ""}</figure>`).join("")}</div>` : ""}
      <h3>${esc(g.title)}</h3><p>${esc(g.story || "")}</p>
      <a class="btn red" href="contact.html?about=${encodeURIComponent(g.title)}">Ask about this label</a>`;
    if (!lb.classList.contains("open")) { savedY = window.scrollY; cameFrom = document.activeElement; }
    lb.classList.add("open"); document.body.style.overflow = "hidden"; lb.scrollTop = 0; fitAll();
    const u = new URL(location.href); u.searchParams.set("job", g.id); history.replaceState(null, "", u);
    lb.querySelector(".x").focus({ preventScroll: true });
  }
  function close() {
    if (!lb || !lb.classList.contains("open")) return; // Escape on the page itself does nothing (it used to jump back up)
    lb.classList.remove("open"); document.body.style.overflow = "";
    window.scrollTo(0, savedY); // iPhone Safari jumps to the top when the page is unlocked: put it back where it was
    const u = new URL(location.href); u.searchParams.delete("job"); history.replaceState(null, "", u);
    if (cameFrom && cameFrom.isConnected) cameFrom.focus({ preventScroll: true }); // back to the tile it was opened from
    cameFrom = null;
  }
  window.VLW = { esc, shots, open, fitAll };
})();
