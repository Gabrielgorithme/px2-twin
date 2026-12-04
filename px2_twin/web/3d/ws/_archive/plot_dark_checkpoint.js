// TWIN-UI: one small canvas plot with two layers: the static curves (drawn once per answer) and the cursor
// (redrawn on every timeline move, so scrubbing stays cheap). One y axis per plot, never two.
import { niceTicks, fmt } from "./series.js";

const INK = "#e6e9ee";
const INK2 = "#8b929c";
const GRID = "#262b33";
const AXIS = "#3a414c";
export const LIMIT = "#dc3c3d";
const MONO = '11px "Cascadia Mono", Consolas, ui-monospace, monospace';
const SANS = '11px "Segoe UI", system-ui, sans-serif';

export class Plot {
  // opts: {title, unit, xLabel, xUnit, x: [a, b] | null, y: [a, b] | null, yZero, pad: {l,r,t,b}, xTickFmt, bands}
  constructor(host, opts) {
    this.host = host;
    this.o = Object.assign({ pad: { l: 44, r: 10, t: 18, b: 20 }, yZero: true }, opts);
    host.classList.add("wsplot");
    this.base = document.createElement("canvas");
    this.top = document.createElement("canvas");
    host.append(this.base, this.top);
    this.series = [];
    this.limits = [];
    this.marks = [];
    this.cursor = null;
    new ResizeObserver(() => this.layout()).observe(host);
  }

  setData({ series = [], limits = [], marks = [], bands = null, x = undefined, y = undefined, note = null }) {
    this.series = series;
    this.limits = limits;
    this.marks = marks;
    this.note = note;
    if (bands) this.o.bands = bands;
    if (x !== undefined) this.o.x = x;
    if (y !== undefined) this.o.y = y;
    this.layout();
  }

  domain() {
    let [x0, x1] = this.o.x || [Infinity, -Infinity];
    let [y0, y1] = this.o.y || [Infinity, -Infinity];
    const fx = !this.o.x;
    const fy = !this.o.y;
    for (const s of this.series) {
      for (let i = 0; i < s.x.length; i++) {
        if (fx) { x0 = Math.min(x0, s.x[i]); x1 = Math.max(x1, s.x[i]); }
        if (fy && (!this.o.x || (s.x[i] >= this.o.x[0] && s.x[i] <= this.o.x[1]))) { y0 = Math.min(y0, s.y[i]); y1 = Math.max(y1, s.y[i]); }
      }
    }
    if (fy) {
      for (const l of this.limits) if (l.show !== "edge") { y0 = Math.min(y0, l.y); y1 = Math.max(y1, l.y); }
      if (this.o.yZero) y0 = Math.min(0, y0);
      if (!(y1 > y0)) { y1 = y0 + 1; }
      const t = niceTicks(y0, y1, this.o.yTicks || 3);
      const st = t.length > 1 ? t[1] - t[0] : 1;
      y1 = Math.max(y1, t[t.length - 1]);
      if (y1 - t[t.length - 1] > 1e-9) y1 = t[t.length - 1] + st;
      y0 = Math.min(y0, t[0]);
    }
    if (!(x1 > x0)) x1 = x0 + 1;
    return { x0, x1, y0, y1 };
  }

  layout() {
    const w = this.host.clientWidth;
    const h = this.host.clientHeight;
    if (!w || !h) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    for (const c of [this.base, this.top]) {
      c.width = Math.round(w * dpr);
      c.height = Math.round(h * dpr);
      c.style.width = `${w}px`;
      c.style.height = `${h}px`;
    }
    this.dpr = dpr;
    this.w = w;
    this.h = h;
    this.d = this.domain();
    this.drawBase();
    this.drawCursor();
  }

  X(x) { const p = this.o.pad; return p.l + ((x - this.d.x0) / (this.d.x1 - this.d.x0)) * (this.w - p.l - p.r); }
  Y(y) { const p = this.o.pad; return this.h - p.b - ((y - this.d.y0) / (this.d.y1 - this.d.y0)) * (this.h - p.t - p.b); }

  drawBase() {
    const g = this.base.getContext("2d");
    g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    g.clearRect(0, 0, this.w, this.h);
    const p = this.o.pad;
    const L = p.l, R = this.w - p.r, T = p.t, B = this.h - p.b;
    // phase bands (strip plots): alternate shading, unsimulated stretch hatched
    if (this.o.bands) {
      this.o.bands.forEach((b, k) => {
        const a = Math.max(L, this.X(b.x0));
        const z = Math.min(R, this.X(b.x1));
        if (z <= a) return;
        if (b.unsim) {
          g.save();
          g.beginPath(); g.rect(a, T, z - a, B - T); g.clip();
          g.strokeStyle = "rgba(139,146,156,0.16)"; g.lineWidth = 1;
          for (let x = a - (B - T); x < z; x += 6) { g.beginPath(); g.moveTo(x, B); g.lineTo(x + (B - T), T); g.stroke(); }
          g.restore();
        } else if (k % 2) {
          g.fillStyle = "rgba(255,255,255,0.025)";
          g.fillRect(a, T, z - a, B - T);
        }
        if (this.o.bandLabels) {
          g.fillStyle = INK2; g.font = SANS; g.textBaseline = "top";
          const lab = b.label;
          if (g.measureText(lab).width < z - a - 4) g.fillText(lab, a + 3, 2);
        }
      });
    }
    // grid and y ticks
    g.font = MONO; g.textBaseline = "middle"; g.textAlign = "right";
    for (const t of niceTicks(this.d.y0, this.d.y1, this.o.yTicks || 3)) {
      const y = this.Y(t);
      if (y < T - 0.5 || y > B + 0.5) continue;
      g.strokeStyle = GRID; g.lineWidth = 1;
      g.beginPath(); g.moveTo(L, Math.round(y) + 0.5); g.lineTo(R, Math.round(y) + 0.5); g.stroke();
      g.fillStyle = INK2;
      g.fillText(fmt(t, Math.abs(t) < 1 && t !== 0 ? 2 : 0), L - 4, y);
    }
    // x ticks (physical axes only)
    if (this.o.xTicks !== false && !this.o.bands) {
      g.textAlign = "center"; g.textBaseline = "top";
      g.font = SANS;
      const xlw = this.o.xLabel ? g.measureText(this.o.xLabel).width + 8 : 0;
      g.font = MONO;
      for (const t of niceTicks(this.d.x0, this.d.x1, this.o.xTicks || 4)) {
        const x = this.X(t);
        if (x < L - 0.5 || x > R + 0.5 || x > R - xlw) continue;
        g.strokeStyle = AXIS; g.beginPath(); g.moveTo(Math.round(x) + 0.5, B); g.lineTo(Math.round(x) + 0.5, B + 3); g.stroke();
        g.fillStyle = INK2; g.fillText(this.o.xTickFmt ? this.o.xTickFmt(t) : fmt(t, 0), x, B + 4);
      }
      if (this.o.xLabel) { g.font = SANS; g.textAlign = "right"; g.fillText(this.o.xLabel, R, B + 4); }
    }
    g.strokeStyle = AXIS; g.lineWidth = 1;
    g.beginPath(); g.moveTo(L + 0.5, T); g.lineTo(L + 0.5, B + 0.5); g.lineTo(R, B + 0.5); g.stroke();
    // title (top-left, inside) and unit
    g.textAlign = "left"; g.textBaseline = "top"; g.font = SANS; g.fillStyle = INK;
    const titleY = !this.o.bandLabels ? 3 : p.t >= 28 ? 15 : T + 2;
    if (this.o.title) g.fillText(this.o.title, L + 4, titleY);
    if (this.o.unit) { g.fillStyle = INK2; g.textAlign = "right"; g.fillText(this.o.unit, L - 4, this.o.bandLabels ? T + 2 : 3); }
    // filled area under a series (stored energy under the draw curve)
    for (const s of this.series) {
      if (!s.fill) continue;
      g.save(); g.beginPath(); g.rect(L, T, R - L, B - T); g.clip();
      g.fillStyle = s.fill;
      g.beginPath();
      g.moveTo(this.X(s.x[0]), this.Y(Math.max(this.d.y0, 0)));
      for (let i = 0; i < s.x.length; i++) g.lineTo(this.X(s.x[i]), this.Y(s.y[i]));
      g.lineTo(this.X(s.x[s.x.length - 1]), this.Y(Math.max(this.d.y0, 0)));
      g.closePath(); g.fill(); g.restore();
    }
    // limit lines: dashed, critical red, labelled with the value and the check it comes from
    for (const l of this.limits) {
      const y = this.Y(l.y);
      if (y < T - 1 || y > B + 1) continue;
      g.strokeStyle = LIMIT; g.lineWidth = 1; g.setLineDash([5, 3]);
      g.beginPath(); g.moveTo(L, Math.round(y) + 0.5); g.lineTo(R, Math.round(y) + 0.5); g.stroke();
      g.setLineDash([]);
      g.font = SANS; g.fillStyle = "#f08a8a"; g.textAlign = "right";
      const above = y - T > 13;
      g.textBaseline = above ? "bottom" : "top";
      g.fillText(l.label, R - 2, above ? y - 2 : y + 2);
    }
    // curves: sim solid; held, mirrored, adapter, derived dashed and dimmer (not a new sim value at that sample)
    g.save(); g.beginPath(); g.rect(L - 1, T - 1, R - L + 2, B - T + 2); g.clip();
    for (const s of this.series) {
      const n = s.x.length;
      let i = 0;
      while (i < n - 1) {
        const solid = s.basis ? s.basis[i + 1] === "sim" : true;
        g.strokeStyle = s.color;
        g.globalAlpha = solid ? 1 : 0.45;
        g.lineWidth = s.width || (solid ? 1.6 : 1.2);
        g.setLineDash(solid ? [] : [3, 3]);
        g.beginPath();
        g.moveTo(this.X(s.x[i]), this.Y(s.y[i]));
        let j = i;
        while (j < n - 1 && (s.basis ? (s.basis[j + 1] === "sim") === solid : true) && !(s.breaks && s.breaks[j + 1])) {
          g.lineTo(this.X(s.x[j + 1]), this.Y(s.y[j + 1]));
          j++;
        }
        g.stroke();
        i = j === i ? i + 1 : j;
      }
      g.globalAlpha = 1; g.setLineDash([]);
    }
    g.restore();
    // event marks (vertical hairlines with a short label)
    for (const m of this.marks) {
      const x = this.X(m.x);
      if (x < L || x > R) continue;
      g.strokeStyle = m.color || "rgba(230,233,238,0.35)"; g.lineWidth = 1; g.setLineDash([2, 2]);
      g.beginPath(); g.moveTo(Math.round(x) + 0.5, T); g.lineTo(Math.round(x) + 0.5, B); g.stroke(); g.setLineDash([]);
      if (m.label) { g.font = SANS; g.fillStyle = INK2; g.textAlign = m.align || "left"; g.textBaseline = "top"; g.fillText(m.label, x + (m.align === "right" ? -3 : 3), T + 2 + (m.row || 0) * 12); }
    }
    if (this.note) {
      g.font = SANS; g.fillStyle = INK2; g.textAlign = "left"; g.textBaseline = "bottom";
      g.fillText(this.note, L + 4, B - 2);
    }
    // legend of the series (two or more): name in text ink, swatch in the series colour
    const named = this.series.filter((s) => s.label);
    if (named.length > 1 || this.o.legend) {
      g.font = SANS; g.textBaseline = "top"; g.textAlign = "left";
      let x = this.o.bandLabels ? L + 4 + g.measureText(this.o.title || "").width + 12 : L + 4 + g.measureText(this.o.title || "").width + 12;
      const yy = titleY;
      for (const s of named) {
        g.fillStyle = s.color; g.fillRect(x, yy + 5, 10, 2);
        g.fillStyle = INK2; g.fillText(s.label, x + 13, yy);
        x += 13 + g.measureText(s.label).width + 10;
      }
    }
  }

  // cursor: {x, dots: [{x, y, color, text}], dim: "why"} ; null hides it
  setCursor(c) {
    this.cursor = c;
    this.drawCursor();
  }

  drawCursor() {
    const g = this.top.getContext("2d");
    if (!this.dpr) return;
    g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    g.clearRect(0, 0, this.w, this.h);
    const c = this.cursor;
    const p = this.o.pad;
    const L = p.l, R = this.w - p.r, T = p.t, B = this.h - p.b;
    if (!c) return;
    if (c.dim) {
      g.fillStyle = "rgba(13,15,18,0.55)";
      g.fillRect(L + 1, T, R - L - 1, B - T);
      g.font = SANS; g.fillStyle = INK2; g.textAlign = "center"; g.textBaseline = "middle";
      g.fillText(c.dim, (L + R) / 2, (T + B) / 2);
    }
    if (typeof c.x === "number") {
      const x = this.X(c.x);
      if (x >= L - 1 && x <= R + 1) {
        g.strokeStyle = "#ffb000"; g.lineWidth = 1;
        g.beginPath(); g.moveTo(Math.round(x) + 0.5, T); g.lineTo(Math.round(x) + 0.5, B); g.stroke();
      }
    }
    let row = 0;
    for (const d of c.dots || []) {
      const x = this.X(d.x);
      const y = this.Y(d.y);
      if (x < L - 2 || x > R + 2 || y < T - 2 || y > B + 2) continue;
      g.fillStyle = "#0d0f12"; g.beginPath(); g.arc(x, y, 4.5, 0, Math.PI * 2); g.fill();
      g.fillStyle = d.color; g.beginPath(); g.arc(x, y, 3.2, 0, Math.PI * 2); g.fill();
      if (d.text) {
        g.font = MONO; g.textBaseline = "middle";
        const tw = g.measureText(d.text).width;
        const right = x + 8 + tw < R;
        const tx = right ? x + 7 : x - 7 - tw;
        const ty = Math.max(T + 7, Math.min(B - 7, y - 9 - row * 13));
        g.fillStyle = "rgba(13,15,18,0.85)"; g.fillRect(tx - 2, ty - 7, tw + 4, 14);
        g.fillStyle = INK; g.textAlign = "left"; g.fillText(d.text, tx, ty);
        row++;
      }
    }
  }
}
