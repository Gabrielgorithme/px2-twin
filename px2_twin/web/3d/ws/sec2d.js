// TWIN-UI: the shared drawing base of the workstation's 2D mechanism sections (trigger, carriage, pins, cam,
// linkage). One canvas, a world box in mm mapped with one scale on both axes (true proportions), a clipped drawing
// area, a footer for the values at the cursor. Placement and drawing only: every number comes from the payload or
// the build's geometry routes.
import { effortColour, NO_MODEL } from "../effort.js";
import { themedContext, onTheme, isDark, isBlack, isThemed } from "./theme.js"; // TWIN-EDGE: one paint theme
import { attachZoom, zoomed } from "./zoom2d.js";

export const K = {
  ink: "#1d2228",
  ink2: "#5a636e",
  grid: "#edf0f3",
  frame: "#9aa1aa",
  plate: "#e6e9ed",
  plateHatch: "#a9b0b9",
  steel: "#8d949d",
  noModel: NO_MODEL,
  bg: "#ffffff",
};
export const SANS = '11px "Segoe UI", system-ui, sans-serif';
export const SANS_S = '10px "Segoe UI", system-ui, sans-serif';
export const MONO = '11px Consolas, "Cascadia Mono", ui-monospace, monospace';

// PERF-W2D: check flag for before/after comparison in w2d_check.js (always false in normal use)
export const W2D_DEBUG = { oldMode: false };

// fill colour of a load / allowable value on the contour scale (null: no value -> the caller draws NO_SIM_STYLE)
export const loadFill = (u) => (typeof u === "number" && Number.isFinite(u) ? effortColour(u) : null);
// Gabriel 12-09 ("the parts with no sim data are still the old grey"): a part with no sim value is the 3D view's plain
// grey #6f747c (effort.js NO_MODEL), opaque, no hatch, in every 2D section too (was a light hatched #f1f3f5, or
// #c9ced5 / #d9dde2 / #dfe3e8 fills). Data, like the effort colours: theme.js passes it through untouched.
export const NO_SIM_STYLE = { fill: NO_MODEL };

// TWIN-UI2: an outline given in a slider's own frame (u along its slot, v across; twin/slider_outlines_<mesh>.json, cut
// from the CAD mesh) placed on its pin at (a, b) with u at angle ang (rad) in the section plane. Placement only.
export const placeUV = (uv, a, b, ang = 0) => {
  const c = Math.cos(ang), s = Math.sin(ang);
  return uv.map(([u, v]) => [a + u * c - v * s, b + u * s + v * c]);
};

export class Section2D {
  // PLAY-EDGES: what a section without its geometry says: on its way, or not coming (workstation.js boot)
  waiting(name, what = "the geometry") {
    return this.geoFailed ? `${name}: ${what} did not load, reload the page` : `${name}: waiting for ${what}`;
  }

  constructor(host, { footer = 2, pad = 8 } = {}) {
    this.host = host;
    host.classList.add("wssec");
    this.cv = document.createElement("canvas");
    host.append(this.cv);
    this.footerLines = footer;
    this.pad = pad;
    new ResizeObserver(() => this.layout()).observe(host);
    onTheme(() => this.layout());
    attachZoom(host, this, () => { this.invalidate(); this.draw(); }); // Gabriel 12-20: zoom / pan, dblclick resets
  }

  layout() {
    const w = this.host.clientWidth;
    const h = this.host.clientHeight;
    if (!w || !h) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    this.cv.width = Math.round(w * dpr);
    this.cv.height = Math.round(h * dpr);
    this.cv.style.width = `${w}px`;
    this.cv.style.height = `${h}px`;
    this.dpr = dpr;
    this.w = w;
    this.h = h;
    this.invalidate();
    this.draw();
  }

  invalidate() { this._lastSig = null; }

  baseSig() { const z = this.zv; return `${isDark() ? (isBlack() ? 2 : 1) : 0}|${this.w}x${this.h}@${this.dpr}${zoomed(z) ? `|z${z.k},${z.tx},${z.ty}` : ""}`; }

  needsDraw(sig) {
    if (W2D_DEBUG.oldMode) { this._lastSig = null; return true; }
    if (!this.host?.clientWidth || !this.host?.clientHeight) { this._lastSig = null; return false; }
    if (!this.dpr || sig == null) { this._lastSig = null; return true; }
    if (sig === this._lastSig) return false;
    this._lastSig = sig;
    return true;
  }

  // start a frame: returns the 2D context, or null when the canvas has no size yet
  begin() {
    const g = themedContext(this.cv.getContext("2d"));
    if (!this.dpr) return null;
    // TOY-2D: what this draw places the parts with (the poses it reads, copied as drawn) and a draw counter, read by
    // the tests (Play: the section against the 3D view; no per-frame rebuild); nothing is drawn from them
    this.draws = (this.draws || 0) + 1;
    const sm = this.sample || this.s;
    const ids = this.constructor.POSES || [];
    const out = {};
    for (const id of ids) {
      const p = sm?.poses?.[id];
      if (p && p.origin_B) out[id] = { origin_B: p.origin_B.slice(), axis_B: (p.axis_B || []).slice(), angle_deg: p.angle_deg };
    }
    this.drawn = out;
    g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    g.clearRect(0, 0, this.w, this.h);
    g.fillStyle = K.bg; g.fillRect(0, 0, this.w, this.h);
    this.g = g;
    return g;
  }

  // map the world box {a0, a1, b0, b1} (mm; a to the right, b up) into the area {x, y, w, h} (px), one scale
  fit(box, area) {
    let sc = Math.min(area.w / (box.a1 - box.a0), area.h / (box.b1 - box.b0));
    let ox = area.x + (area.w - sc * (box.a1 - box.a0)) / 2;
    let oy = area.y + (area.h - sc * (box.b1 - box.b0)) / 2;
    const z = this.zv;
    if (zoomed(z)) { sc *= z.k; ox = z.k * ox + z.tx; oy = z.k * oy + z.ty; } // Gabriel 12-20: the zoom map
    this.sc = sc;
    this.box = box;
    this.area = area;
    this.X = (a) => ox + (a - box.a0) * sc;
    this.Y = (b) => oy + (box.b1 - b) * sc;
    // the visible world range (the area can be wider or taller than the box)
    this.view = { a0: box.a0 - (ox - area.x) / sc, a1: box.a0 + (area.x + area.w - ox) / sc,
      b0: box.b1 - (area.y + area.h - oy) / sc, b1: box.b1 + (oy - area.y) / sc };
    return sc;
  }

  clip() {
    const g = this.g, A = this.area;
    g.save();
    g.beginPath(); g.rect(A.x, A.y, A.w, A.h); g.clip();
  }

  unclip() {
    const g = this.g, A = this.area;
    g.restore();
    g.strokeStyle = K.frame; g.lineWidth = 1;
    g.strokeRect(A.x + 0.5, A.y + 0.5, A.w - 1, A.h - 1);
  }

  grid(step = 10) {
    const g = this.g, V = this.view;
    g.strokeStyle = K.grid; g.lineWidth = 1;
    if (W2D_DEBUG.oldMode) {
      for (let a = Math.ceil(V.a0 / step) * step; a <= V.a1; a += step) { const x = Math.round(this.X(a)) + 0.5; g.beginPath(); g.moveTo(x, this.Y(V.b1)); g.lineTo(x, this.Y(V.b0)); g.stroke(); }
      for (let b = Math.ceil(V.b0 / step) * step; b <= V.b1; b += step) { const y = Math.round(this.Y(b)) + 0.5; g.beginPath(); g.moveTo(this.X(V.a0), y); g.lineTo(this.X(V.a1), y); g.stroke(); }
      return;
    }
    g.beginPath();
    for (let a = Math.ceil(V.a0 / step) * step; a <= V.a1; a += step) { const x = Math.round(this.X(a)) + 0.5; g.moveTo(x, this.Y(V.b1)); g.lineTo(x, this.Y(V.b0)); }
    for (let b = Math.ceil(V.b0 / step) * step; b <= V.b1; b += step) { const y = Math.round(this.Y(b)) + 0.5; g.moveTo(this.X(V.a0), y); g.lineTo(this.X(V.a1), y); }
    g.stroke();
  }

  path(pts, close = true) {
    const g = this.g;
    g.beginPath();
    pts.forEach(([a, b], i) => (i ? g.lineTo(this.X(a), this.Y(b)) : g.moveTo(this.X(a), this.Y(b))));
    if (close) g.closePath();
  }

  // world-anchored 45 degree hatch inside the current path (moves with the world, so motion reads)
  hatchPath(col = K.plateHatch, stepMm = 2.5, bounds = null) {
    const g = this.g, V = this.view;
    g.save(); g.clip();
    g.strokeStyle = col; g.lineWidth = 1;
    const span = (V.a1 - V.a0) + (V.b1 - V.b0);
    const k0 = Math.floor((V.a0 - V.b1) / stepMm) * stepMm;
    if (W2D_DEBUG.oldMode) {
      for (let k = k0; k < k0 + span + stepMm * 2; k += stepMm) {
        g.beginPath(); g.moveTo(this.X(k + V.b0), this.Y(V.b0)); g.lineTo(this.X(k + V.b1), this.Y(V.b1)); g.stroke();
      }
      g.restore();
      return;
    }
    let kMin = -Infinity, kMax = Infinity;
    if (bounds) {
      const pad = 2 / (this.sc || 1);
      kMin = bounds.a0 - bounds.b1 - pad;
      kMax = bounds.a1 - bounds.b0 + pad;
    }
    g.beginPath();
    for (let k = k0; k < k0 + span + stepMm * 2; k += stepMm) {
      if (k < kMin || k > kMax) continue;
      g.moveTo(this.X(k + V.b0), this.Y(V.b0));
      g.lineTo(this.X(k + V.b1), this.Y(V.b1));
    }
    g.stroke();
    g.restore();
  }

  // polygon with a fill (or a grey hatch when fill is null and hatch is set), dark outline
  poly(pts, { fill = null, hatch = false, stroke = K.ink, lw = 1.2, alpha = 1 } = {}) {
    if (!pts || pts.length < 2) return;
    const g = this.g;
    this.path(pts);
    // dark: an effort colour is drawn opaque, so a part is the legend's colour and not a blend with the dark paper
    if (fill) { g.globalAlpha = isDark() && !isThemed(fill) ? 1 : alpha; g.fillStyle = fill; g.fill(); g.globalAlpha = 1; }
    if (hatch) {
      let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
      for (let i = 0; i < pts.length; i++) {
        const p = pts[i];
        if (p[0] < a0) a0 = p[0];
        if (p[0] > a1) a1 = p[0];
        if (p[1] < b0) b0 = p[1];
        if (p[1] > b1) b1 = p[1];
      }
      this.path(pts);
      this.hatchPath(typeof hatch === "string" ? hatch : K.plateHatch, 2.5, { a0, a1, b0, b1 });
      this.path(pts);
    }
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); }
  }

  rect(a0, b0, a1, b1, opts) { this.poly([[a0, b0], [a1, b0], [a1, b1], [a0, b1]], opts); }

  circle(a, b, rMm, { fill = "#ffffff", stroke = K.ink, lw = 1, minPx = 2.5 } = {}) {
    const g = this.g;
    g.beginPath(); g.arc(this.X(a), this.Y(b), Math.max(minPx, rMm * this.sc), 0, Math.PI * 2);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); }
  }

  pivot(a, b) {
    const g = this.g, x = this.X(a), y = this.Y(b);
    g.fillStyle = "#ffffff"; g.strokeStyle = K.ink; g.lineWidth = 1;
    g.beginPath(); g.arc(x, y, 4, 0, Math.PI * 2); g.fill(); g.stroke();
    g.beginPath(); g.moveTo(x - 4, y); g.lineTo(x + 4, y); g.moveTo(x, y - 4); g.lineTo(x, y + 4); g.stroke();
  }

  line(a0, b0, a1, b1, { col = K.ink, lw = 1, dash = null } = {}) {
    const g = this.g;
    g.strokeStyle = col; g.lineWidth = lw; g.setLineDash(dash || []);
    g.beginPath(); g.moveTo(this.X(a0), this.Y(b0)); g.lineTo(this.X(a1), this.Y(b1)); g.stroke();
    g.setLineDash([]);
  }

  // force arrow ending at (a, b) (the point of action), pointing along (da, db), length lenMm
  arrowTo(a, b, da, db, lenMm, { col = K.ink, lw = 1.6, minPx = 10 } = {}) {
    const g = this.g;
    const n = Math.hypot(da, db) || 1;
    const ux = da / n, uy = db / n;
    const L = Math.max(minPx, lenMm * this.sc);
    const x1 = this.X(a), y1 = this.Y(b);
    const x0 = x1 - ux * L, y0 = y1 + uy * L;
    g.strokeStyle = col; g.fillStyle = col; g.lineWidth = lw;
    g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();
    const ang = Math.atan2(y1 - y0, x1 - x0);
    g.beginPath(); g.moveTo(x1, y1);
    g.lineTo(x1 - 8 * Math.cos(ang - 0.38), y1 - 8 * Math.sin(ang - 0.38));
    g.lineTo(x1 - 8 * Math.cos(ang + 0.38), y1 - 8 * Math.sin(ang + 0.38));
    g.closePath(); g.fill();
    return { x: x0, y: y0 };
  }

  // a value label on a white box with a thin border, kept inside the area
  tag(text, x, y, { align = "left", col = K.ink, font = MONO } = {}) {
    const g = this.g, A = this.area;
    g.font = font; g.textBaseline = "middle"; g.textAlign = "left";
    const tw = g.measureText(text).width;
    let tx = align === "right" ? x - tw - 4 : align === "center" ? x - tw / 2 : x + 4;
    tx = Math.max(A.x + 3, Math.min(A.x + A.w - tw - 5, tx));
    const ty = Math.max(A.y + 9, Math.min(A.y + A.h - 9, y));
    g.fillStyle = "rgba(255,255,255,0.92)"; g.fillRect(tx - 3, ty - 7, tw + 6, 14);
    g.strokeStyle = "#c3c8cf"; g.lineWidth = 1; g.strokeRect(tx - 2.5, ty - 6.5, tw + 5, 13);
    g.fillStyle = col; g.fillText(text, tx, ty);
  }

  text(text, x, y, { col = K.ink2, font = SANS, align = "left", base = "alphabetic" } = {}) {
    const g = this.g;
    g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = base; g.fillText(text, x, y);
  }

  // footer lines (bottom of the canvas, mono, muted)
  footer(lines) {
    const g = this.g;
    g.fillStyle = K.ink2; g.textAlign = "left"; g.textBaseline = "bottom";
    const room = this.w - 2 * this.pad;
    const shown = lines.slice(0, this.footerLines);
    // narrow windows: step the mono size down to 9 px, then squeeze; the full text stays in the tooltip
    shown.forEach((t, k) => {
      let px = 11;
      g.font = MONO;
      while (g.measureText(t).width > room && px > 9) { px -= 0.5; g.font = MONO.replace(/\d+(\.\d+)?px/, `${px}px`); }
      g.fillText(t, this.pad, this.h - 3 - (shown.length - 1 - k) * 14, room);
    });
    if (this.host) this.host.title = shown.join(" / ");
  }

  // a scale bar of `mm` millimetres at the area's bottom-left
  scaleBar(mm = 10, { top = false, at = 0 } = {}) {
    const g = this.g, A = this.area;
    const x0 = A.x + 8 + at * A.w, y = top ? A.y + 14 : A.y + A.h - 8, x1 = x0 + mm * this.sc;
    g.strokeStyle = K.ink; g.lineWidth = 1.5;
    g.beginPath(); g.moveTo(x0, y - 3); g.lineTo(x0, y); g.lineTo(x1, y); g.lineTo(x1, y - 3); g.stroke();
    this.text(`${mm} mm`, x1 + 4, y + 1, { font: SANS_S, col: K.ink2 });
  }

  // world-axis ticks along the area's bottom edge (a values), for sections that follow a moving part
  axisTicks(step, label) {
    const g = this.g, A = this.area, V = this.view;
    g.strokeStyle = K.ink2; g.lineWidth = 1;
    g.font = SANS_S; g.fillStyle = K.ink2; g.textAlign = "center"; g.textBaseline = "bottom";
    for (let a = Math.ceil(V.a0 / step) * step; a <= V.a1; a += step) {
      const x = Math.round(this.X(a)) + 0.5;
      if (x < A.x + 20 || x > A.x + A.w - 20) continue;
      g.beginPath(); g.moveTo(x, A.y + A.h); g.lineTo(x, A.y + A.h - 5); g.stroke();
      g.fillText(`${a}`, x, A.y + A.h - 6);
    }
    if (label) { g.textAlign = "right"; g.fillText(label, A.x + A.w - 4, A.y + A.h - 6); }
  }
}
