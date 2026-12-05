// Playback of the cycle timeline (TWIN-2): play / pause, speed, loop, keyboard, and the blend
// between two adjacent samples used for DRAWING ONLY.
//
// Rule (TWIN-PLAN 3.2-2): every number on screen is the value of one payload sample, the one
// nearest the cursor. blendFrame() moves points, lines and arrows between the two samples around
// the cursor so motion is smooth; the labels and read-outs keep the nearest sample's values.

export const SPEEDS = [0.25, 0.5, 1, 2, 4];
// u is a presentation scale, not time (contract v1 has no physical time). At 1x the whole cycle
// plays in 20 s: 241 samples -> 12 samples per second, blended in between.
export const U_PER_S_AT_1X = 0.05;

export class Playback {
  constructor({ getU, setU, onState = () => {} }) {
    this.getU = getU;
    this.setU = setU;
    this.onState = onState;
    this.playing = false;
    this.speed = 1;
    this.loop = true;
    this.raf = null;
    this.last = 0;
    this.ticks = 0;
    // TWIN-9: `clock(u, dt)` may return the next u for a stretch played in physical time (the shot in
    // slow motion, shot.js); null = the display pace below. `stopAt`: play pauses there (Load, Shoot).
    this.clock = null;
    this.stopAt = null;
    this._tick = this._tick.bind(this);
  }

  play() {
    if (this.playing) return;
    if (!this.loop && this.getU() >= 1) this.setU(0); // replay from the start
    this.playing = true;
    this.last = 0;
    this.raf = requestAnimationFrame(this._tick);
    this.onState();
  }

  // TWIN-9: play from u0 and pause at u1 (no loop on the way).
  playRange(u0, u1) {
    this.pause();
    this.setU(u0);
    this.stopAt = u1;
    this.play();
  }

  pause() {
    this.playing = false;
    this.stopAt = null;
    if (this.raf !== null) cancelAnimationFrame(this.raf);
    this.raf = null;
    this.onState();
  }

  toggle() {
    if (this.playing) this.pause();
    else this.play();
  }

  setSpeed(x) {
    const v = Number(x);
    this.speed = SPEEDS.includes(v) ? v : 1;
    this.onState();
  }

  setLoop(on) {
    this.loop = !!on;
    this.onState();
  }

  // Move the cursor by dt seconds of playback. The animation loop calls this every frame; the
  // self-test calls it directly with a fixed dt (same code path, deterministic).
  advance(dt) {
    const u0 = this.getU();
    const c = this.clock ? this.clock(u0, dt) : null;
    let u = c ?? u0 + dt * U_PER_S_AT_1X * this.speed;
    if (this.stopAt !== null && u >= this.stopAt) {
      this.setU(this.stopAt);
      this.pause();
      return;
    }
    if (u >= 1) {
      if (this.loop) u -= Math.floor(u);
      else {
        u = 1;
        this.setU(u);
        this.pause();
        return;
      }
    }
    this.setU(u);
  }

  _tick(ts) {
    if (!this.playing) return;
    // a hidden tab or a slow software-rendered frame must not jump half the cycle
    const dt = this.last ? Math.min(0.1, (ts - this.last) / 1000) : 0;
    this.last = ts;
    this.ticks++;
    this.advance(dt);
    if (this.playing) this.raf = requestAnimationFrame(this._tick);
  }
}

const lerp = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t];

// TWIN-SMOOTH: two polylines with different point counts (the string changing holder) are blended on the union of
// their normalised arc-length breakpoints, so each keeps all its own vertices at its end (t 0 / t 1). Same rule as
// px2_twin/core/cycle_smooth.py blend_polyline.
function arcNorm(pts) {
  const s = [0];
  for (let i = 1; i < pts.length; i++) s.push(s[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]));
  const L = s[s.length - 1];
  return s.map((v, i) => (L > 0 ? v / L : i / Math.max(1, pts.length - 1)));
}

function atArc(pts, sn, x) {
  for (let k = 0; k < pts.length - 1; k++) {
    if (x <= sn[k + 1] || k === pts.length - 2) {
      const d = sn[k + 1] - sn[k];
      return lerp(pts[k], pts[k + 1], d > 0 ? Math.min(1, Math.max(0, (x - sn[k]) / d)) : 0);
    }
  }
  return pts[pts.length - 1];
}

export function blendPolyline(la, lb, t) {
  if (la.length === lb.length) return la.map((p, i) => lerp(p, lb[i], t));
  const sa = arcNorm(la);
  const sb = arcNorm(lb);
  const us = [...new Set([...sa, ...sb].map((x) => Math.round(x * 1e12) / 1e12))].sort((x, y) => x - y);
  return us.map((x) => lerp(atArc(la, sa, x), atArc(lb, sb, x), t));
}

function lerpDir(p, q, t) {
  const v = lerp(p, q, t);
  const n = Math.hypot(v[0], v[1], v[2]);
  return n > 1e-12 ? [v[0] / n, v[1] / n, v[2] / n] : (t < 0.5 ? p : q);
}

// Drawing frame between samples a and b (same segment), built on `near` (= a or b, the sample
// whose numbers are shown). Geometry is blended; values (N, labels, basis) are near's. Forces
// get `drawN`, the blended magnitude that sets the arrow length; `N` stays the sample value.
export function blendFrame(near, a, b, t) {
  const points = {};
  for (const [k, p] of Object.entries(near.points || {})) {
    const pa = a.points?.[k];
    const pb = b.points?.[k];
    points[k] = pa && pb ? lerp(pa, pb, t) : p;
  }
  const polylines = {};
  for (const [k, pl] of Object.entries(near.polylines || {})) {
    const la = a.polylines?.[k];
    const lb = b.polylines?.[k];
    polylines[k] = la && lb && la.length >= 2 && lb.length >= 2 ? blendPolyline(la, lb, t) : pl;
  }
  const byKey = (arr) => Object.fromEntries((arr || []).map((f) => [f.key, f]));
  const fa = byKey(a.forces);
  const fb = byKey(b.forces);
  const forces = (near.forces || []).map((f) => {
    const x = fa[f.key];
    const y = fb[f.key];
    if (!x || !y) return { ...f, drawN: f.N };
    return { ...f, at_B: lerp(x.at_B, y.at_B, t), dir_B: lerpDir(x.dir_B, y.dir_B, t), drawN: x.N + (y.N - x.N) * t };
  });
  const ca = byKey(a.contacts);
  const cb = byKey(b.contacts);
  const contacts = (near.contacts || []).map((c) => {
    const x = ca[c.key];
    const y = cb[c.key];
    return x && y ? { ...c, at_B: lerp(x.at_B, y.at_B, t) } : c;
  });
  return { ...near, points, polylines, forces, contacts, blended: t };
}

// Keyboard: space = play / pause, arrows = one sample. Keys typed into a form control are left
// to that control (the slider has its own arrow keys; a focused button handles its own space).
export function bindKeys(doc, { toggle, step }) {
  doc.addEventListener("keydown", (e) => {
    const tag = e.target?.tagName;
    if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA") return;
    if (e.key === " " || e.code === "Space") {
      if (tag === "BUTTON") return;
      e.preventDefault();
      toggle();
    } else if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
      e.preventDefault();
      step(e.key === "ArrowRight" ? 1 : -1);
    }
  });
}
