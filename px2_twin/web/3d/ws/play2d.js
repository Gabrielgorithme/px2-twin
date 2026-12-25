// TOY-2D (Play mode, Gabriel 12-14: "the 2D views follow your hand"): the workstation's 2D windows in Play.
// Imported by workstation.js only when Play hands its first live sample over (viewer.js applyLive -> hooks.live), so
// the default page requests nothing of it.
//
// Every value drawn here is a value of Play's one live sample (toy/live_sample.js, in the contract's format), of Play's
// live effort block (toy/loads.js, through the viewer's EffortView), or of the baked runs Play itself replays (the shot
// pack's own records, the trigger pack's statics); nothing is computed here but placement, drawing and the display unit
// change s -> ms. The timeline's curves stay as the static background of the physical plots; the timeline's cursor
// (its sample index) drives nothing while Play is on:
//   - sections (trigger, carriage, pins, cam, top, linkage): update(liveSample, liveEffort, null), in place;
//   - draw force, hand force, limb strain: a live dot at the current draw and a trail since the last reset (the
//     dynamic models' path: the hand's live force, the shot's limb strain at the nock's draw s);
//   - string tension and bolt speed: filled live from the shot pack's own records up to the replay's clock;
//   - latch contacts: against the trigger angle while Play is on (the trigger pack's statics at the build's latched
//     force as the background), the live finger force as a dot and trail, the trigger pull limit and the break marked;
//   - read-outs: the live sample's values, written in place (text nodes) only when they change;
//   - the contour legend's max line: the live effort block's; the FE legend (bound to a timeline sample) is hidden;
//   - the strip lanes (a time axis of the timeline): no cursor.
// Per frame nothing is created in the DOM and the plots redraw only their cursor layer.
import { CHANNELS, fmt } from "./series.js";
import { provChip } from "../overlays.js";
import { toggleNoteAt } from "../ranges.js";

// fields the live sample carries under its own name (toy/live_sample.js setHand, toy/trigger_live.js setFinger)
export const LIVE_FIELD = { hand: "hand_force_N", finger: "trigger_finger_N" };
const TRAIL_MAX = 4000; // points kept per trail; past it every second point is dropped (a display decimation)

// the value of channel key in the live sample s ({value, basis, provenance, source} | null)
export function liveValue(s, key) {
  const ch = CHANNELS[key];
  if (!ch || !s) return null;
  const [where, field0, , , alt] = ch;
  const field = LIVE_FIELD[key] || field0;
  if (where === "scalar") {
    let v = s.scalars?.[field];
    if ((!v || typeof v.value !== "number") && alt) v = s.scalars?.[alt];
    return v && typeof v.value === "number" ? { value: v.value, basis: v.basis, provenance: v.provenance, source: v.source } : null;
  }
  if (where === "contact") {
    const c = (s.contacts || []).find((x) => x.id === field);
    return c && c.evaluated && typeof c.normal_force_N === "number" ? { value: c.normal_force_N, basis: c.basis, provenance: c.provenance, source: c.source } : null;
  }
  const f = (s.forces || []).find((x) => x.id === field);
  return f && typeof f.value_N === "number" ? { value: f.value_N, basis: f.basis, provenance: f.provenance, source: f.source } : null;
}

class Trail {
  constructor(color) { this.x = []; this.y = []; this.color = color; }
  clear() { this.x.length = 0; this.y.length = 0; }
  push(x, y) {
    const n = this.x.length;
    if (n && this.x[n - 1] === x && this.y[n - 1] === y) return;
    this.x.push(x); this.y.push(y);
    if (this.x.length > TRAIL_MAX) {
      this.x = this.x.filter((_, k) => k % 2 === 0 || k === this.x.length - 1);
      this.y = this.y.filter((_, k) => k % 2 === 0 || k === this.y.length - 1);
    }
  }
}

const RO_LIVE = [
  ["phase", "Play"], ["F", "draw force"], ["hand", "hand force"], ["Tp", "string Tp"], ["Ts", "cable Ts"],
  ["strain", "limb strain"], ["E", "stored"], ["pF", "iglidur front"], ["Nns", "nut on sear"], ["Nst", "sear on trigger"],
  ["t", "since release"], ["v", "bolt speed"],
];
const HOLDER = { brace: "string at brace", carriage: "string on the hooks", hooks: "string on the hooks", "hooks+nut": "hooks + nut", nut: "nut holds the string", free: "string free (shot)" };

// OLD-BOW-MARK: gap = { build, off_by, seat_mm } of a build whose two cocking calculations do not meet
const CURRENT_BUILD = "p2_sized";
function bowGapNote(gap) {
  const old = gap.build !== CURRENT_BUILD;
  return `<div class="rg-t">${old ? "This is an older bow version: its cocking forces are out of date." : "This bow's two cocking calculations do not agree."}</div>
    <div>While you cock it, the string and hand force come from a table made with the string resting ${fmt(gap.seat_mm, 1)} mm
    off centre on the carriage. The passage to the nut is worked out separately, on the carriage's teeth. Where the two meet,
    their string forces differ by ${fmt(100 * gap.off_by, 1)} % ${provChip("simulated")}, so the drawn bow also jumps there.</div>
    ${old ? `<div>The current bow is <b>${CURRENT_BUILD}</b>.</div>` : ""}`;
}

// ctx: { W, COL, thresholds, fillPhys, $ }
export class Play2D {
  constructor(ctx) {
    this.c = ctx;
    this.W = ctx.W;
    this.on = false;
    this.gen = null;
    this.tr = {};
    this.shotKey = null;
    this.shotTr = null;
    this.latchSet = false;
    this.counts = { frames: 0, cursor: 0 };
    this.shown = {}; // what each index-bound element shows now (the tests read it)
  }

  toy(payload) {
    const t = window.PX2V?.toy;
    return t && t.on && t.live?.payload === payload ? t : null;
  }

  // ------------------------------------------------------------------ entering: one DOM build, the plots' backgrounds
  enter(payload) {
    const W = this.W, COL = this.c.COL;
    this.on = true;
    this.tr = { draw: new Trail(COL.F), hand: new Trail(COL.hand), strain: new Trail(COL.strain), finger: new Trail(COL.finger) };
    this.gen = payload.resetGen ?? 0;
    for (const { plot } of W.plots.strip || []) plot.setCursor(null);
    // read-outs: built once, then their text nodes are rewritten in place
    const el = this.c.$("ws-readouts");
    this.ro = null;
    if (el) {
      el.innerHTML = RO_LIVE.map(([k, lab]) => `<div class="ro${k === "phase" ? " ph" : ""}" data-k="${k}"><span class="k">${lab}</span><span class="v" style="--c:${COL[k] || "transparent"}">—</span><span class="u">${k === "phase" ? "" : k === "t" ? "ms" : CHANNELS[k][2]}</span></div>`).join("");
      this.ro = [...el.querySelectorAll(".ro")].map((d) => {
        const v = d.querySelector(".v"), u = d.querySelector(".u");
        return { k: d.dataset.k, d, v: v.firstChild, u: u.firstChild || u.appendChild(document.createTextNode("")), title: "" };
      });
      if (payload.bowGap) for (const r of this.ro) if (r.k === "F" || r.k === "hand") r.d.querySelector(".k").append(this.gapMark(r.d, payload.bowGap));
    }
    // the contour legend: effort max from the live block; the FE legend is a timeline sample's: hidden
    const ce = this.c.$("ws-contour");
    if (ce) { this.contourVis = ce.style.visibility; }
    this.cmaxNode = null;
    // shot plots: axes only until a shot runs in Play (their timeline curves are the timeline's bolt)
    this.shotO = {};
    for (const id of ["ws-p-shot", "ws-p-v"]) {
      const pl = W.plots[id];
      if (!pl) continue;
      this.shotO[id] = { x: pl.o.x, y: pl.o.y };
      const d = pl.d;
      const keep = pl.series.map((s) => ({ x: [], y: [], color: s.color, label: s.label }));
      pl.setData({ series: keep, marks: [], x: d ? [d.x0, d.x1] : undefined, y: d ? [d.y0, d.y1] : undefined });
    }
    this.shotKey = null;
    this.shotTr = null;
    this.shotAxes = null;
    this.latchSet = false;
  }

  // OLD-BOW-MARK: the page's quiet "≈" on a read-out whose cocking table does not meet the hand-over's (the pack's gate);
  // a click opens the reason in the numbers' own note (ranges.js), another click, a click elsewhere or Escape closes it
  gapMark(cell, gap) {
    const m = document.createElement("span");
    m.className = "acc-mark";
    m.dataset.rg = "1";
    m.tabIndex = 0;
    m.setAttribute("role", "button");
    m.setAttribute("aria-label", "this force is out of date: why");
    m.title = "out of date on this bow version (click: why)";
    m.textContent = "≈";
    const flip = (e) => { e.stopPropagation(); toggleNoteAt(cell, "bow-gap", () => bowGapNote(gap)); };
    m.addEventListener("click", flip);
    m.addEventListener("keydown", (e) => { if (e.key === "Enter") flip(e); });
    return m;
  }

  // the latch plot against the trigger angle (once the toy object is reachable: it is assigned after Play's first frame)
  setLatchPlot(toy) {
    const pl = this.W.plots["ws-p-latch"];
    if (!pl || this.latchSet) return;
    this.latchSet = true;
    this.latchO ||= { bands: pl.o.bands, xTicks: pl.o.xTicks, xLabel: pl.o.xLabel, pad: pl.o.pad, bandLabels: pl.o.bandLabels, x: pl.o.x, y: pl.o.y };
    const bd = toy.TT.breakDeg;
    const n = 120;
    const xs = [], fp = [], fr = [], ns = [], st = [];
    for (let k = 0; k <= n; k++) {
      const x = (bd * k) / n;
      const a = toy.trigLoads(x, "pull"), b = toy.trigLoads(x, "return");
      xs.push(x); fp.push(a.finger_N); fr.push(b.finger_N); ns.push(a.N_ns); st.push(a.N_st);
    }
    const COL = this.c.COL;
    const T = this.c.thresholds();
    Object.assign(pl.o, { bands: null, bandLabels: false, xTicks: 3, xLabel: "trigger angle (deg)", pad: { l: 46, r: 8, t: 14, b: 20 }, x: [0, bd * 1.08], y: null });
    pl.setData({
      x: [0, bd * 1.08],
      series: [
        { x: xs, y: ns, color: COL.Nns, label: "nut on sear (pulling)" },
        { x: xs, y: st, color: COL.Nst, label: "sear on trigger (pulling)" },
        { x: xs, y: fp, color: COL.finger, label: "finger, pulling" },
        { x: xs, y: fr, color: COL.finger, label: "finger, letting back", width: 0.9 },
      ],
      limits: T.finger ? [{ ...T.finger, label: `trigger pull limit ${fmt(T.finger.y, 0)} N` }] : [],
      marks: [{ x: toy.band.lo, label: "held from" }, { x: bd, label: "break", align: "right" }],
    });
    this.latchSrc = `toy pack part=trigger: latch_contact statics at the build's latched force (${fmt(toy.band ? toy.TT.breakDeg : 0, 2)} deg break)`;
  }

  // ------------------------------------------------------------------ one drawn Play frame
  frame(payload) {
    const W = this.W, COL = this.c.COL;
    const s = payload.samples[0];
    const toy = this.toy(payload);
    this.counts.frames++;
    if ((payload.resetGen ?? 0) !== this.gen) {
      this.gen = payload.resetGen ?? 0;
      for (const t of Object.values(this.tr)) t.clear();
      this.shotTr = null;
      this.shotKey = null; // TWINCODE-2: the same bolt shot again draws its curves again
    }
    if (toy && !this.latchSet) this.setLatchPlot(toy);
    // sections: the live sample, the live effort (Play's block, never the timeline's), no timeline index
    const eff = W.S?.effort?.live?.samples?.[0] || null;
    for (const k of ["trigger", "carriage", "pins", "cam", "link"]) if (W.sec[k]) W.sec[k].update(s, eff, null);
    const v = (k) => liveValue(s, k);
    const shot = !!v("t");
    const shown = (this.shown = { plots: {}, readouts: {}, contour: null });
    const cur = (id, c) => {
      const pl = W.plots[id];
      if (!pl) return;
      this.counts.cursor++;
      pl.setCursor(c);
      shown.plots[id] = c && { x: c.x ?? null, dots: (c.dots || []).map((d) => ({ x: d.x, y: d.y })), dim: c.dim || null, trails: (c.trails || []).map((t) => t.n ?? t.x.length) };
    };
    // draw-axis plots: x is the draw now (the shot's nock draw s during a shot)
    const xv = shot ? s.scalars.s_mm?.value : v("draw")?.value;
    for (const [id, key, tk] of [["ws-p-draw", "F", "draw"], ["ws-p-hand", "hand", "hand"], ["ws-p-strain", "strain", "strain"]]) {
      if (!W.plots[id]) continue;
      const r = v(key);
      const tr = this.tr[tk];
      const ok = r && typeof xv === "number" && !(shot && key !== "strain");
      if (ok) tr.push(xv, r.value);
      const trails = tr.x.length > 1 ? [{ x: tr.x, y: tr.y, n: tr.x.length, color: COL[key], alpha: 0.75 }] : [];
      if (ok) cur(id, { x: xv, dots: [{ x: xv, y: r.value, color: COL[key], text: `${fmt(r.value)} ${CHANNELS[key][2]} at ${fmt(xv, 1)} mm${shot ? " (shot)" : ""}` }], trails });
      else cur(id, { dim: shot ? (key === "F" ? "shot: the sim gives no force on the nock per instant" : "shot: no hand on the lever") : key === "F" ? "string at brace: no draw force" : `no ${CHANNELS[key][3].toLowerCase()} now`, trails });
    }
    if (W.plots["ws-p-igl"]) {
      const d = ["pF", "pR"].map((k) => { const r = v(k); return r && typeof xv === "number" ? { x: xv, y: r.value, color: COL[k], text: `${fmt(r.value, 2)} MPa` } : null; }).filter(Boolean);
      cur("ws-p-igl", d.length ? { x: xv, dots: d } : { dim: "Play: no iglidur pressure live (not in the toy pack)" });
    }
    this.shotPlots(toy, s, shot, cur);
    // latch contacts against the trigger angle: the finger now
    if (W.plots["ws-p-latch"]) {
      const phi = s.scalars.trigger_deg?.value, F = s.scalars.trigger_finger_N?.value;
      const tr = this.tr.finger;
      if (typeof phi === "number" && typeof F === "number") {
        tr.push(phi, F);
        cur("ws-p-latch", { x: phi, dots: [{ x: phi, y: F, color: COL.finger, text: `finger ${fmt(F, 1)} N at ${fmt(phi, 2)}°` }], trails: tr.x.length > 1 ? [{ x: tr.x, y: tr.y, n: tr.x.length, color: COL.finger, alpha: 0.75 }] : [] });
      } else cur("ws-p-latch", { x: null, dots: [], trails: tr.x.length > 1 ? [{ x: tr.x, y: tr.y, n: tr.x.length, color: COL.finger, alpha: 0.75 }] : [] });
    }
    this.readouts(s, v, shown);
    this.contour(shown);
  }

  // tension and bolt speed: the shot pack's own records up to the replay's clock, then the live point
  shotPlots(toy, s, shot, cur) {
    const W = this.W, COL = this.c.COL;
    const plT = W.plots["ws-p-shot"], plV = W.plots["ws-p-v"];
    if (!plT && !plV) return;
    const ctl = toy?.shotCtl;
    const P = ctl?.pack?.();
    if (shot && P && ctl.run?.key && ctl.run.key !== this.shotKey) {
      this.shotKey = ctl.run.key;
      const R = P.R;
      const col = (name) => R.cols.find((c) => c.name === name)?.v || null;
      const tms = R.T.map((t) => t * 1e3);
      const mm = (a) => a.reduce((o, y) => [Math.min(o[0], y), Math.max(o[1], y)], [0, 0]);
      const Tp = col("Tp_N"), Ts = col("Ts_N"), vb = P.dry ? null : col("v_bolt_mps");
      this.shotTr = { tms, Tp, Ts, vb, src: P.src, dry: !!P.dry, bolt: P.bolt };
      const xr = [0, tms[tms.length - 1]];
      this.shotAxes = {};
      if (plT) {
        const a = mm(Tp), b = mm(Ts);
        this.shotAxes["ws-p-shot"] = { x: xr, y: [Math.min(a[0], b[0]), Math.max(a[1], b[1]) * 1.05] };
        plT.setData({ series: [{ x: [], y: [], color: COL.Tp, label: "string Tp" }, { x: [], y: [], color: COL.Ts, label: "cable Ts" }], marks: [], x: xr, y: [Math.min(a[0], b[0]), Math.max(a[1], b[1]) * 1.05] });
      }
      if (plV) {
        const a = vb ? mm(vb) : [0, 1];
        this.shotAxes["ws-p-v"] = { x: xr, y: [a[0], a[1] * 1.05] };
        plV.setData({ series: [{ x: [], y: [], color: COL.v }], marks: [], x: xr, y: [a[0], a[1] * 1.05] });
      }
    }
    const S = this.shotTr;
    const tNow = shot ? s.scalars.time_s.value * 1e3 : null;
    let n = 0;
    if (S) {
      const tEnd = tNow ?? S.tms[S.tms.length - 1];
      let lo = 0, hi = S.tms.length;
      while (lo < hi) { const m = (lo + hi) >> 1; if (S.tms[m] <= tEnd) lo = m + 1; else hi = m; }
      n = lo;
    }
    const tail = (ys, key) => (tNow !== null && n > 0 && liveValue(s, key) ? [{ x: [S.tms[n - 1], tNow], y: [ys[n - 1], liveValue(s, key).value], n: 2, color: COL[key] }] : []);
    if (plT) {
      if (!S) cur("ws-p-shot", { dim: "fills live during a shot (fire in Play)" });
      else {
        const trails = [{ x: S.tms, y: S.Tp, n, color: COL.Tp, width: 1.5, alpha: 1 }, { x: S.tms, y: S.Ts, n, color: COL.Ts, width: 1.5, alpha: 1 }, ...tail(S.Tp, "Tp"), ...tail(S.Ts, "Ts")];
        const dots = tNow === null ? [] : ["Tp", "Ts"].map((k) => { const r = liveValue(s, k); return r ? { x: tNow, y: r.value, color: COL[k], text: `${fmt(r.value)} N` } : null; }).filter(Boolean);
        cur("ws-p-shot", { x: tNow, dots, trails });
      }
    }
    if (plV) {
      if (!S) cur("ws-p-v", { dim: "fills live during a shot (fire in Play)" });
      else if (!S.vb) cur("ws-p-v", { dim: "dry fire: no bolt" });
      else {
        const r = liveValue(s, "v");
        const dots = tNow !== null && r ? [{ x: tNow, y: r.value, color: COL.v, text: `${fmt(r.value)} m/s` }] : [];
        cur("ws-p-v", { x: tNow, dots, trails: [{ x: S.tms, y: S.vb, n, color: COL.v, width: 1.5, alpha: 1 }, ...tail(S.vb, "v")] });
      }
    }
  }

  readouts(s, v, shown) {
    if (!this.ro) return;
    for (const r of this.ro) {
      let txt, unit, cls = "", title;
      if (r.k === "phase") {
        const h = s.string_holder && typeof s.string_holder === "object" ? s.string_holder.value : s.string_holder;
        txt = "live";
        unit = HOLDER[h] || String(h ?? "");
        title = "Play: the live state";
      } else {
        const x = v(r.k);
        unit = CHANNELS[r.k][2];
        let val = x ? x.value : null;
        if (r.k === "t") { unit = "ms"; if (x) val = x.value * 1000; }
        const held = x && x.basis !== "sim";
        txt = x ? fmt(val, r.k === "strain" ? 3 : null) : "—";
        if (held) unit = `${unit} · ${x.basis}`;
        cls = x ? (held ? "held" : "") : "none";
        title = x ? `${CHANNELS[r.k][3]} · ${x.source} · ${x.provenance} · basis ${x.basis} (Play, live)` : "not in Play's live sample now";
      }
      if (r.v.nodeValue !== txt) r.v.nodeValue = txt;
      if (r.u.nodeValue !== unit) r.u.nodeValue = unit;
      if (r.title !== title) { r.title = title; r.d.title = title; }
      const want = `ro${r.k === "phase" ? " ph" : ""}${cls ? ` ${cls}` : ""}`;
      if (r.d.className !== want) r.d.className = want;
      shown.readouts[r.k] = txt;
    }
  }

  contour(shown) {
    const el = this.c.$("ws-contour");
    if (!el) return;
    const S = this.W.S;
    const feOn = !!(S?.feStressOn && S.feStress?.hasFields());
    if (feOn) {
      if (el.style.visibility !== "hidden") el.style.visibility = "hidden";
      shown.contour = { hidden: true };
      return;
    }
    if (el.style.visibility === "hidden") el.style.visibility = this.contourVis || "";
    const cm = el.querySelector(".cmax");
    if (!cm) return;
    const eff = S?.effort?.live?.samples?.[0] || null;
    const best = eff ? Object.entries(eff).filter(([, x]) => x && typeof x.u === "number").sort((a, b) => b[1].u - a[1].u)[0] : null;
    const want = best ? `max ${fmt(best[1].u, 2)} ${best[0].replace(/_/g, " ")} (Play, now)` : "Play: no load value now";
    if (!cm.firstChild) cm.appendChild(document.createTextNode(""));
    if (cm.firstChild.nodeValue !== want) cm.firstChild.nodeValue = want;
    shown.contour = { cmax: want };
  }

  // the timeline's fillPhys ran while Play is on (a new answer, a late boot): Play's latch and shot plots again
  replot() {
    const W = this.W;
    if (this.latchO && W.plots["ws-p-latch"]) Object.assign(W.plots["ws-p-latch"].o, { bands: null, bandLabels: false });
    this.latchSet = false;
    const toy = this.toy(W.live);
    if (toy) this.setLatchPlot(toy);
    for (const id of ["ws-p-shot", "ws-p-v"]) {
      const pl = W.plots[id];
      if (pl) pl.setData({ series: pl.series.map((q) => ({ x: [], y: [], color: q.color, label: q.label })), marks: [], ...(this.shotAxes?.[id] || {}) });
    }
    if (W.live) this.frame(W.live);
  }

  // ------------------------------------------------------------------ leaving: the timeline's windows again
  leave() {
    const W = this.W;
    this.on = false;
    const pl = W.plots["ws-p-latch"];
    if (pl && this.latchO) Object.assign(pl.o, this.latchO);
    this.latchO = null;
    for (const [id, o] of Object.entries(this.shotO || {})) if (W.plots[id]) Object.assign(W.plots[id].o, o);
    this.shotO = null;
    const ce = this.c.$("ws-contour");
    if (ce) ce.style.visibility = this.contourVis || "";
    this.c.fillPhys();
  }
}
