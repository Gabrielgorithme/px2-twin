// TWIN-UI: one small canvas plot in the style of an engineering figure (boxed axes, light grid, ticks and units),
// with two layers: the static curves (drawn once per answer) and the cursor (redrawn on every timeline move, so
// scrubbing stays cheap). One y axis per plot, never two.
import { niceTicks, fmt } from "./series.js";
import { themedContext, onTheme } from "./theme.js"; // TWIN-EDGE: one paint theme
import { attachZoom, zoomed } from "./zoom2d.js";

export const THEME = {
  ink: "#1d2228",
  ink2: "#5a636e",
  grid: "#e3e6ea",
  box: "#4a515a",
  band: "#f4f5f7",
  hatch: "rgba(90,99,110,0.18)",
  cursor: "#1d2228",
  bg: "#ffffff",
};
// Series colours: one restrained categorical order (MATLAB's default line order), assigned by entity, never by rank.
export const C = {
  blue: "#0072bd", orange: "#d95319", gold: "#b8860b", purple: "#7e2f8e", green: "#4f8a1e", cyan: "#2c9fd6",
  red: "#a2142f", grey: "#6b7480",
};
export const LIMIT = "#c62828";
export const MONO = '11px Consolas, "Cascadia Mono", ui-monospace, monospace';
export const SANS = '11px "Segoe UI", system-ui, sans-serif';

export class Plot {
  // opts: {unit (y label), xLabel, x: [a, b] | null, y: [a, b] | null, yZero, pad: {l,r,t,b}, xTickFmt, bands,
  //        bandLabels, title (strip lanes only: drawn inside), legend: "ne" | "nw" | false}
  constructor(host, opts) {
    this.host = host;
    this.o = Object.assign({ pad: { l: 46, r: 8, t: 6, b: 20 }, yZero: true, legend: "ne" }, opts);
    host.classList.add("wsplot");
    this.base = document.createElement("canvas");
    this.top = document.createElement("canvas");
    host.append(this.base, this.top);
    this.series = [];
    this.limits = [];
    this.marks = [];
    this.points = []; // TWIN-RANGES: measured points [{x, y, hollow}], none by default
    this.cursor = null;
    new ResizeObserver(() => this.layout()).observe(host);
    onTheme(() => this.layout());
    // Gabriel 12-20: zoom / pan (not on the timeline strip lanes: a drag there scrubs the timeline)
    if (this.o.zoom !== false) attachZoom(host, this, () => this.layout());
  }

  setData({ series = [], limits = [], marks = [], points = [], bands = null, x = undefined, y = undefined, note = null }) {
    this.series = series;
    this.limits = limits;
    this.marks = marks;
    this.points = points;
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
    for (const q of this.points) {
      if (fx) { x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); }
      if (fy) { y0 = Math.min(y0, q.y); y1 = Math.max(y1, q.y); }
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
    if (zoomed(this.zv)) this.d = this.zoomDomain(this.d);
    this.drawBase();
    this.drawCursor();
  }

  // the domain seen through the zoom map (screen x' = k x + tx): the plot box shows the default map's [L..R] / k
  zoomDomain(d) {
    const p = this.o.pad, z = this.zv, L = p.l, R = this.w - p.r, T = p.t, B = this.h - p.b;
    const xAt = (X) => d.x0 + ((X - L) / (R - L)) * (d.x1 - d.x0), yAt = (Y) => d.y0 + ((B - Y) / (B - T)) * (d.y1 - d.y0);
    return { x0: xAt((L - z.tx) / z.k), x1: xAt((R - z.tx) / z.k), y0: yAt((B - z.ty) / z.k), y1: yAt((T - z.ty) / z.k) };
  }

  X(x) { const p = this.o.pad; return p.l + ((x - this.d.x0) / (this.d.x1 - this.d.x0)) * (this.w - p.l - p.r); }
  Y(y) { const p = this.o.pad; return this.h - p.b - ((y - this.d.y0) / (this.d.y1 - this.d.y0)) * (this.h - p.t - p.b); }

  drawBase() {
    const g = themedContext(this.base.getContext("2d"));
    const K = THEME;
    g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    g.clearRect(0, 0, this.w, this.h);
    const p = this.o.pad;
    const L = p.l, R = this.w - p.r, T = p.t, B = this.h - p.b;
    g.fillStyle = K.bg; g.fillRect(L, T, R - L, B - T);
    // phase bands (strip lanes): alternate light shading, unsimulated stretch hatched
    if (this.o.bands) {
      this.o.bands.forEach((b, k) => {
        const a = Math.max(L, this.X(b.x0));
        const z = Math.min(R, this.X(b.x1));
        if (z <= a) return;
        if (b.unsim) {
          g.save();
          g.beginPath(); g.rect(a, T, z - a, B - T); g.clip();
          g.strokeStyle = K.hatch; g.lineWidth = 1;
          for (let x = a - (B - T); x < z; x += 6) { g.beginPath(); g.moveTo(x, B); g.lineTo(x + (B - T), T); g.stroke(); }
          g.restore();
        } else if (k % 2) {
          g.fillStyle = K.band;
          g.fillRect(a, T, z - a, B - T);
        }
        if (this.o.bandLabels) {
          g.fillStyle = K.ink2; g.font = SANS; g.textBaseline = "bottom"; g.textAlign = "left";
          const lab = b.label;
          if (g.measureText(lab).width < z - a - 4) g.fillText(lab, a + 3, T - 2);
        }
      });
    }
    // grid: y lines at the ticks; x lines at the ticks on physical axes
    const yt = niceTicks(this.d.y0, this.d.y1, this.o.yTicks || 3);
    const physX = this.o.xTicks !== false && !this.o.bands;
    const xt = physX ? niceTicks(this.d.x0, this.d.x1, this.o.xTicks || 4) : [];
    g.strokeStyle = K.grid; g.lineWidth = 1;
    for (const t of yt) {
      const y = Math.round(this.Y(t)) + 0.5;
      if (y < T || y > B) continue;
      g.beginPath(); g.moveTo(L, y); g.lineTo(R, y); g.stroke();
    }
    for (const t of xt) {
      const x = Math.round(this.X(t)) + 0.5;
      if (x < L || x > R) continue;
      g.beginPath(); g.moveTo(x, T); g.lineTo(x, B); g.stroke();
    }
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
    // limit lines: dashed red, labelled with the value and the check it comes from
    for (const l of this.limits) {
      const y = this.Y(l.y);
      if (y < T - 1 || y > B + 1) continue;
      g.strokeStyle = LIMIT; g.lineWidth = 1; g.setLineDash([6, 3]);
      g.beginPath(); g.moveTo(L, Math.round(y) + 0.5); g.lineTo(R, Math.round(y) + 0.5); g.stroke();
      g.setLineDash([]);
      g.font = SANS; g.fillStyle = LIMIT; g.textAlign = "right";
      const above = y - T > 13;
      g.textBaseline = above ? "bottom" : "top";
      g.fillText(l.label, R - 3, above ? y - 2 : y + 2);
    }
    // curves: sim solid; held, mirrored, adapter, derived dashed and lighter (not a new sim value at that sample)
    g.save(); g.beginPath(); g.rect(L, T, R - L, B - T); g.clip();
    for (const s of this.series) {
      const n = s.x.length;
      let i = 0;
      while (i < n - 1) {
        const solid = s.basis ? s.basis[i + 1] === "sim" : true;
        g.strokeStyle = s.color;
        g.globalAlpha = solid ? 1 : 0.5;
        g.lineWidth = s.width || (solid ? 1.5 : 1.1);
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
    // measured points: a dot (pulling) or a ring (letting down) in the ink colour
    for (const q of this.points) {
      const x = this.X(q.x), y = this.Y(q.y);
      if (x < L || x > R || y < T || y > B) continue;
      g.beginPath(); g.arc(x, y, 3.5, 0, 2 * Math.PI);
      g.fillStyle = q.hollow ? K.bg : K.ink; g.fill();
      g.strokeStyle = K.ink; g.lineWidth = 1.4; g.stroke();
    }
    // event marks (vertical hairlines with a short label)
    for (const m of this.marks) {
      const x = this.X(m.x);
      if (x < L || x > R) continue;
      g.strokeStyle = m.color || "rgba(29,34,40,0.45)"; g.lineWidth = 1; g.setLineDash([2, 2]);
      g.beginPath(); g.moveTo(Math.round(x) + 0.5, T); g.lineTo(Math.round(x) + 0.5, B); g.stroke(); g.setLineDash([]);
      if (m.label) { g.font = SANS; g.fillStyle = K.ink2; g.textAlign = m.align || "left"; g.textBaseline = "top"; g.fillText(m.label, x + (m.align === "right" ? -3 : 3), T + 2 + (m.row || 0) * 12); }
    }
    if (this.note) {
      g.font = SANS; g.fillStyle = K.ink2; g.textAlign = "left"; g.textBaseline = "bottom";
      g.fillText(this.note, L + 4, B - 2);
    }
    // axes box (all four sides) and inward ticks
    g.strokeStyle = K.box; g.lineWidth = 1;
    g.strokeRect(L + 0.5, T + 0.5, R - L - 1, B - T - 1);
    g.font = MONO; g.fillStyle = K.ink; g.textBaseline = "middle"; g.textAlign = "right";
    for (const t of yt) {
      const y = Math.round(this.Y(t)) + 0.5;
      if (y < T - 0.5 || y > B + 0.5) continue;
      g.beginPath(); g.moveTo(L, y); g.lineTo(L + 4, y); g.moveTo(R, y); g.lineTo(R - 4, y); g.stroke();
      if (this.o.yTickLabels === "none" || (this.o.yTickLabels === "max" && t !== yt[yt.length - 1])) continue;
      g.fillText(fmt(t, Math.abs(t) < 1 && t !== 0 ? 2 : Math.abs(t) < 10 && t % 1 ? 1 : 0), L - 4, y);
    }
    if (physX) {
      g.font = SANS;
      const xlw = this.o.xLabel ? g.measureText(this.o.xLabel).width + 10 : 0;
      g.font = MONO; g.textAlign = "center"; g.textBaseline = "top";
      for (const t of xt) {
        const x = Math.round(this.X(t)) + 0.5;
        if (x < L - 0.5 || x > R + 0.5) continue;
        g.beginPath(); g.moveTo(x, B); g.lineTo(x, B - 4); g.moveTo(x, T); g.lineTo(x, T + 4); g.stroke();
        if (x > R - xlw) continue;
        g.fillText(this.o.xTickFmt ? this.o.xTickFmt(t) : fmt(t, 0), x, B + 4);
      }
      if (this.o.xLabel) { g.font = SANS; g.fillStyle = K.ink2; g.textAlign = "right"; g.fillText(this.o.xLabel, R, B + 4); }
    }
    // y label: rotated, left margin
    if (this.o.unit) {
      g.save(); g.font = SANS; g.fillStyle = K.ink2; g.textAlign = "center"; g.textBaseline = "top";
      g.translate(2, (T + B) / 2); g.rotate(-Math.PI / 2); g.fillText(this.o.unit, 0, 0); g.restore();
    }
    // strip lanes: the lane name inside, top-left, on a white tab
    if (this.o.title) {
      g.font = SANS; g.textAlign = "left"; g.textBaseline = "top";
      const title = this.o.titleRange ? `${this.o.title}  ${fmt(this.d.y0, 0)} to ${fmt(this.d.y1, this.d.y1 < 10 ? 1 : 0)}` : this.o.title;
      const inl = this.o.inlineLegend ? this.series.filter((s) => s.label) : [];
      let tw = g.measureText(title).width;
      const iw = inl.map((s) => g.measureText(s.label).width + 24);
      const total = tw + iw.reduce((a, b) => a + b, 0) + 6;
      g.fillStyle = "rgba(255,255,255,0.88)"; g.fillRect(L + 2, T + 2, total, 13);
      g.fillStyle = K.ink; g.fillText(title, L + 5, T + 3);
      let x = L + 5 + tw + 10;
      inl.forEach((s, k) => {
        g.strokeStyle = s.color; g.lineWidth = 1.8; g.beginPath(); g.moveTo(x, T + 9); g.lineTo(x + 12, T + 9); g.stroke(); g.lineWidth = 1;
        g.fillStyle = K.ink2; g.fillText(s.label, x + 15, T + 3);
        x += iw[k];
      });
    }
    // legend box (two or more named series): white box with a thin border, swatch line in the series colour
    const named = this.series.filter((s) => s.label);
    if ((named.length > 1 || this.o.legendAlways) && this.o.legend) {
      g.font = SANS; g.textBaseline = "middle"; g.textAlign = "left";
      const lw = Math.max(...named.map((s) => g.measureText(s.label).width)) + 30;
      const lh = named.length * 13 + 6;
      const lx = this.o.legend === "nw" ? L + 6 + (this.o.title ? g.measureText(this.o.title).width + 14 : 0) : R - lw - 6;
      const ly = T + 6;
      g.fillStyle = "rgba(255,255,255,0.92)"; g.fillRect(lx, ly, lw, lh);
      g.strokeStyle = "#b9bfc7"; g.strokeRect(lx + 0.5, ly + 0.5, lw - 1, lh - 1);
      named.forEach((s, k) => {
        const yy = ly + 9.5 + k * 13;
        g.strokeStyle = s.color; g.lineWidth = 1.6; g.setLineDash(s.dash || []);
        g.beginPath(); g.moveTo(lx + 5, yy); g.lineTo(lx + 21, yy); g.stroke(); g.setLineDash([]); g.lineWidth = 1;
        g.fillStyle = K.ink; g.fillText(s.label, lx + 25, yy);
      });
    }
  }

  // cursor: {x, dots: [{x, y, color, text}], dim: "why"} ; null hides it
  setCursor(c) {
    this.cursor = c;
    this.drawCursor();
  }

  drawCursor() {
    const g = themedContext(this.top.getContext("2d"));
    if (!this.dpr) return;
    g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    g.clearRect(0, 0, this.w, this.h);
    const c = this.cursor;
    const p = this.o.pad;
    const L = p.l, R = this.w - p.r, T = p.t, B = this.h - p.b;
    if (!c) return;
    if (c.dim) {
      g.fillStyle = "rgba(255,255,255,0.72)";
      g.fillRect(L + 1, T + 1, R - L - 2, B - T - 2);
      g.font = SANS; g.fillStyle = THEME.ink2; g.textAlign = "center"; g.textBaseline = "middle";
      g.fillText(c.dim, (L + R) / 2, (T + B) / 2);
    }
    // TOY-2D (Play): trails, the live path since the last reset ({x, y, n, color, dash}: the first n points), drawn
    // in the cursor layer only, clipped to the plot box
    if (c.trails && c.trails.length) {
      g.save();
      g.beginPath(); g.rect(L, T, R - L, B - T); g.clip();
      for (const tr of c.trails) {
        const n = tr.n ?? tr.x.length;
        if (n < 2) continue;
        g.strokeStyle = tr.color; g.lineWidth = tr.width || 1.4; g.globalAlpha = tr.alpha ?? 0.9; g.setLineDash(tr.dash || []);
        g.beginPath();
        for (let k = 0; k < n; k++) { const x = this.X(tr.x[k]), y = this.Y(tr.y[k]); if (k) g.lineTo(x, y); else g.moveTo(x, y); }
        g.stroke();
      }
      g.setLineDash([]); g.globalAlpha = 1;
      g.restore();
    }
    if (typeof c.x === "number") {
      const x = this.X(c.x);
      if (x >= L - 1 && x <= R + 1) {
        g.strokeStyle = THEME.cursor; g.lineWidth = 1;
        g.beginPath(); g.moveTo(Math.round(x) + 0.5, T); g.lineTo(Math.round(x) + 0.5, B); g.stroke();
      }
    }
    // tag rows: each tag wants to sit 10 px above its dot; tags are kept 15 px apart and inside the plot
    const vis = (c.dots || []).filter((d) => { const x = this.X(d.x), y = this.Y(d.y); return !(x < L - 2 || x > R + 2 || y < T - 2 || y > B + 2); });
    const tagged = vis.filter((d) => d.text).map((d) => ({ d, ty: this.Y(d.y) - 10 })).sort((a, b) => a.ty - b.ty);
    for (let k = 0; k < tagged.length; k++) tagged[k].ty = Math.max(T + 8 + 15 * k, k ? Math.max(tagged[k].ty, tagged[k - 1].ty + 15) : tagged[k].ty);
    const over = tagged.length ? tagged[tagged.length - 1].ty - (B - 8) : 0;
    if (over > 0) for (const t of tagged) t.ty -= over;
    const tyOf = new Map(tagged.map((t) => [t.d, t.ty]));
    for (const d of c.dots || []) {
      const x = this.X(d.x);
      const y = this.Y(d.y);
      if (x < L - 2 || x > R + 2 || y < T - 2 || y > B + 2) continue;
      g.fillStyle = "#ffffff"; g.beginPath(); g.arc(x, y, 4.5, 0, Math.PI * 2); g.fill();
      g.fillStyle = d.color; g.beginPath(); g.arc(x, y, 3.2, 0, Math.PI * 2); g.fill();
      if (d.text) {
        g.font = MONO; g.textBaseline = "middle";
        const tw = g.measureText(d.text).width;
        const right = x + 10 + tw < R;
        const tx = right ? x + 8 : x - 8 - tw;
        const ty = tyOf.get(d) ?? y - 10;
        g.fillStyle = "#ffffff"; g.fillRect(tx - 3, ty - 7, tw + 6, 14);
        g.strokeStyle = "#9aa1aa"; g.lineWidth = 1; g.strokeRect(tx - 2.5, ty - 6.5, tw + 5, 13);
        g.fillStyle = THEME.ink; g.textAlign = "left"; g.fillText(d.text, tx, ty);
      }
    }
  }
}
