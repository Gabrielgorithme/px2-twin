// TWIN-UI: the workstation windows around the 3D view. One master timeline (the viewer's cursor, S.u) drives every
// window: viewer.js calls the frame hook after each cursor move and the payload hook after each twin answer.
// The windows draw payload values only (rule TWIN-PLAN 3.2): curves are the payload's samples (the dense answer for
// the traces), the cursor values are the one payload sample under the cursor, the same the read-out shows.
import { readChannels, sampleValue, pairs, fmt, CHANNELS } from "./series.js";
import { Plot } from "./plot.js";
import { TriggerSection } from "./section.js";
import { renderEnergy, renderMatrix } from "./panels.js";

const params = new URLSearchParams(location.search);
const $ = (id) => document.getElementById(id);
const COL = { F: "#e76624", Tp: "#e76624", Ts: "#e24d8b", strain: "#338ced", E: "#338ced", hand: "#00a888", Nns: "#d28e05", Nst: "#9887ef", finger: "#9887ef", v: "#e6e9ee", axle: "#7fa9d6", clamp: "#a8c6e6" };
const PHASE_LABEL = { return: "rest", catch: "catch", draw: "draw", latch: "latch", stow: "stow", trigger_pull: "trigger pull", release: "release", launch: "launch", after_shot: "after" };

const W = {
  S: null,
  P: null, // the viewer's payload (n 241, shapes, effort)
  D: null, // dense answer (every native sample, no shapes): traces only
  chs: null, // channels of P (cursor values)
  dch: null, // channels of D (traces)
  plots: {},
  section: null,
  extra: { checks: null, audits: null, geo: null, map: null },
  lastIdx: null,
  denseKey: null,
};
window.PX2WS = W;

const layout = params.get("ws") || "a";
document.body.classList.add("ws", `ws-${layout}`);
if (params.has("present")) document.body.classList.add("present");

async function getJSON(url, opts) {
  for (let k = 0; k < 120; k++) {
    const r = await fetch(url, opts);
    if (r.status === 202) { await new Promise((res) => setTimeout(res, 2000)); continue; }
    if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
    return r.json();
  }
  throw new Error(`${url}: still warming`);
}

function thresholds() {
  const c = (id) => (W.extra.checks || []).find((x) => x.id === id);
  const lim = (id, fmtv, unit) => {
    const k = c(id);
    return k && typeof k.limit === "number" ? { y: k.limit, label: `limit ${fmtv(k.limit)} ${unit}`, check: id } : null;
  };
  return {
    hand: lim("hand_force_target", (v) => fmt(v, 0), "N"),
    strain: lim("limb_strain_target", (v) => fmt(v, 2), "%"),
    finger: lim("latch_trigger_pull", (v) => fmt(v, 0), "N"),
  };
}

// ------------------------------------------------------------------ build the windows for an answer
function bandsOf(P) {
  return (P.segments || []).map((s) => ({ x0: s.u0, x1: s.u1, label: s.simulated ? PHASE_LABEL[s.phase] || s.phase : "no sim", unsim: !s.simulated }))
    // merge segments of one phase for the labels
    .reduce((a, b) => {
      const last = a[a.length - 1];
      if (last && last.label === b.label && last.unsim === b.unsim) last.x1 = b.x1;
      else a.push({ ...b });
      return a;
    }, []);
}

function seriesU(ch, key, opts = {}) {
  const c = ch[key];
  const breaks = c.idx.map((k, j) => j > 0 && k !== c.idx[j - 1] + 1);
  return { x: c.u, y: c.y, basis: c.basis, breaks, color: COL[key], label: opts.label, width: opts.width };
}

function stripLanes() {
  const host = $("ws-strip");
  if (!host || W.plots.strip) return;
  const lanes = [
    ["F", "Draw force", "N"],
    ["hand", "Hand force at the grip", "N"],
    ["TpTs", "String and cable tension", "N"],
    ["latch", "Latch contact forces", "N"],
    ["strain", "Limb strain", "%"],
    ["v", "Bolt speed", "m/s"],
  ];
  W.plots.strip = lanes.map(([key, title, unit]) => {
    const d = document.createElement("div");
    d.className = "lane";
    host.append(d);
    return { key, plot: new Plot(d, { title: `${title} · ${unit}`, unit: null, bandLabels: true, pad: { l: 40, r: 8, t: 2, b: 2 }, x: [0, 1], yTicks: 2, xTicks: false }) };
  });
}

function fillStrip() {
  if (!W.plots.strip) return;
  const ch = W.dch || W.chs;
  const bands = bandsOf(W.P);
  const T = thresholds();
  const ev = (W.P.events || []).filter((e) => /string now held|bolt leaves/.test(e.msg));
  const marks = ev.map((e) => ({ x: e.u, label: "" }));
  for (const { key, plot } of W.plots.strip) {
    let series = [];
    let limits = [];
    if (key === "TpTs") series = [seriesU(ch, "Tp", { label: "string Tp" }), seriesU(ch, "Ts", { label: "cable Ts" })];
    else if (key === "latch") series = [seriesU(ch, "Nns", { label: "nut on sear" }), seriesU(ch, "Nst", { label: "sear on trigger" })];
    else series = [seriesU(ch, key)];
    if (key === "hand" && T.hand) limits = [T.hand];
    if (key === "strain" && T.strain) limits = [T.strain];
    plot.setData({ series, limits, marks, bands });
  }
  // phase names only on the top lane
  W.plots.strip.forEach(({ plot }, k) => { plot.o.bandLabels = k === 0; plot.o.pad.t = k === 0 ? 14 : 2; plot.layout(); });
}

function physPlots() {
  const mk = (id, o) => { const el = $(id); if (el && !W.plots[id]) W.plots[id] = new Plot(el, o); };
  mk("ws-p-draw", { title: "Draw force vs draw", unit: "N", xLabel: "draw mm", yTicks: 3 });
  mk("ws-p-hand", { title: "Hand force vs draw", unit: "N", xLabel: "draw mm", yTicks: 3 });
  mk("ws-p-strain", { title: "Limb strain vs draw", unit: "%", xLabel: "draw mm", yTicks: 3 });
  mk("ws-p-shot", { title: "Shot: tensions vs time", unit: "N", xLabel: "ms after release", yTicks: 3, xTickFmt: (t) => fmt(t, 0) });
  mk("ws-p-v", { title: "Bolt speed vs time", unit: "m/s", xLabel: "ms after release", yTicks: 3, xTickFmt: (t) => fmt(t, 0) });
  mk("ws-p-latch", { title: "Latch: contact forces through the pull", unit: "N", xTicks: false, yTicks: 3 });
}

function shotXY(ch, key) {
  const p = pairs(ch, "t", key, ["launch", "after_shot"]);
  return { x: p.x.map((s) => s * 1000), y: p.y, basis: p.basis, color: COL[key] }; // display: s -> ms
}

function fillPhys() {
  const ch = W.dch || W.chs;
  const T = thresholds();
  const drawPhases = ["draw", "latch"];
  const pd = (k) => pairs(ch, "draw", k, drawPhases);
  if (W.plots["ws-p-draw"]) {
    const p = pd("F");
    W.plots["ws-p-draw"].setData({ series: [{ x: p.x, y: p.y, basis: p.basis, color: COL.F, fill: "rgba(231,102,36,0.10)" }], note: "shaded area: work stored in the limbs" });
  }
  if (W.plots["ws-p-hand"]) {
    const p = pd("hand");
    W.plots["ws-p-hand"].setData({ series: [{ x: p.x, y: p.y, basis: p.basis, color: COL.hand }], limits: T.hand ? [T.hand] : [] });
  }
  if (W.plots["ws-p-strain"]) {
    const p = pd("strain");
    W.plots["ws-p-strain"].setData({ series: [{ x: p.x, y: p.y, basis: p.basis, color: COL.strain }], limits: T.strain ? [T.strain] : [] });
  }
  const row = W.P.shot?.row;
  const shotMarks = row ? [
    { x: row.t_first_taut_ms, label: "taut" },
    { x: row.t_exit_ms, label: "bolt exit", align: "right" },
  ].filter((m) => typeof m.x === "number") : [];
  if (W.plots["ws-p-shot"]) {
    const a = shotXY(ch, "Tp");
    const b = shotXY(ch, "Ts");
    W.plots["ws-p-shot"].setData({ series: [{ ...a, label: "string Tp" }, { ...b, label: "cable Ts" }], marks: shotMarks });
  }
  if (W.plots["ws-p-v"]) {
    const a = shotXY(ch, "v");
    W.plots["ws-p-v"].setData({ series: [a], marks: shotMarks });
  }
  if (W.plots["ws-p-latch"]) {
    const seg = (W.P.segments || []).filter((s) => ["pull_away", "return_cocked", "tilt", "trigger_pull", "release"].includes(s.name));
    const x0 = Math.min(...seg.map((s) => s.u0));
    const x1 = Math.max(...seg.map((s) => s.u1));
    const bands = bandsOf(W.P).filter((b) => b.x1 > x0 && b.x0 < x1);
    W.plots["ws-p-latch"].o.bands = bands;
    W.plots["ws-p-latch"].o.bandLabels = true;
    W.plots["ws-p-latch"].o.pad.t = 30;
    W.plots["ws-p-latch"].setData({ x: [x0, x1], series: [seriesU(ch, "Nns", { label: "nut on sear" }), seriesU(ch, "Nst", { label: "sear on trigger" }), seriesU(ch, "finger", { label: "finger" })], limits: T.finger ? [{ ...T.finger, label: `trigger pull limit ${fmt(T.finger.y, 0)} N` }] : [] });
  }
}

// ------------------------------------------------------------------ cursor: one payload sample everywhere
function cursorAll() {
  const S = W.S;
  if (!W.P || !S.cur) return;
  const i = S.cur.frame ? S.cur.frame.idx : null;
  const u = S.u;
  const v = (k) => (i === null ? null : sampleValue(W.P, i, k));
  const ph = i === null ? null : W.P.samples[i].phase;
  const dot = (x, key, txt) => {
    const r = v(key);
    return r ? { x, y: r.value, color: COL[key], text: txt ? `${fmt(r.value)} ${CHANNELS[key][2]}` : null } : null;
  };
  if (W.plots.strip) {
    for (const { key, plot } of W.plots.strip) {
      const keys = key === "TpTs" ? ["Tp", "Ts"] : key === "latch" ? ["Nns", "Nst"] : [key];
      plot.setCursor({ x: u, dots: keys.map((k) => dot(u, k, true)).filter(Boolean) });
    }
  }
  const draw = v("draw");
  const inDraw = draw && ["draw", "latch", "stow", "trigger_pull", "release"].includes(ph);
  for (const [id, key] of [["ws-p-draw", "F"], ["ws-p-hand", "hand"], ["ws-p-strain", "strain"]]) {
    const pl = W.plots[id];
    if (!pl) continue;
    const r = v(key);
    if (inDraw && r) pl.setCursor({ x: draw.value, dots: [{ x: draw.value, y: r.value, color: COL[key], text: `${fmt(r.value)} ${CHANNELS[key][2]} @ ${fmt(draw.value, 1)} mm` }] });
    else pl.setCursor({ dim: ph === "launch" || ph === "after_shot" ? "shot in progress: see the time plots" : key === "hand" && inDraw ? "hand off the lever" : `no ${CHANNELS[key][3].toLowerCase()} in this phase` });
  }
  const t = v("t");
  for (const [id, keys] of [["ws-p-shot", ["Tp", "Ts"]], ["ws-p-v", ["v"]]]) {
    const pl = W.plots[id];
    if (!pl) continue;
    if (t) pl.setCursor({ x: t.value * 1000, dots: keys.map((k) => dot(t.value * 1000, k, true)).filter(Boolean) });
    else pl.setCursor({ dim: "before release: the shot starts at sear release" });
  }
  if (W.plots["ws-p-latch"]) {
    const pl = W.plots["ws-p-latch"];
    if (!pl.d) { /* hidden in this layout */ } else if (u >= pl.d.x0 && u <= pl.d.x1) pl.setCursor({ x: u, dots: ["Nns", "Nst", "finger"].map((k) => dot(u, k, true)).filter(Boolean) });
    else pl.setCursor({ x: null, dim: u < pl.d.x0 ? "latch not loaded yet" : "string released: the latch carries no load" });
  }
  if (W.section && i !== null) W.section.update(W.P.samples[i]);
  if (i !== W.lastIdx) {
    W.lastIdx = i;
    renderReadouts(i);
  }
}

// ------------------------------------------------------------------ read-outs at the cursor
const RO = [
  ["phase", "phase"],
  ["F", "draw force"],
  ["hand", "hand force"],
  ["Tp", "string Tp"],
  ["Ts", "cable Ts"],
  ["strain", "limb strain"],
  ["E", "stored"],
  ["Nns", "nut on sear"],
  ["Nst", "sear on trigger"],
  ["t", "since release"],
  ["v", "bolt speed"],
];
function renderReadouts(i) {
  const el = $("ws-readouts");
  if (!el || i === null) return;
  const s = W.P.samples[i];
  el.innerHTML = RO.map(([k, lab]) => {
    if (k === "phase") {
      return `<div class="ro ph"><span class="k">${lab}</span><span class="v">${PHASE_LABEL[s.phase] || s.phase}</span><span class="u">${s.simulated ? "simulated" : "not simulated"}</span></div>`;
    }
    const r = sampleValue(W.P, i, k);
    let val = r ? r.value : null;
    let unit = CHANNELS[k][2];
    if (k === "t" && r) { val = r.value * 1000; unit = "ms"; } // display: s -> ms
    const held = r && r.basis !== "sim";
    return `<div class="ro${held ? " held" : ""}${r ? "" : " none"}" title="${r ? `${CHANNELS[k][1]} · ${r.source} · ${r.provenance} · basis ${r.basis}` : "not in this sample"}"><span class="k">${lab}</span><span class="v" style="--c:${COL[k] || "#e6e9ee"}">${r ? fmt(val, k === "strain" ? 3 : null) : "—"}</span><span class="u">${unit}${held ? ` · ${r.basis}` : ""}</span></div>`;
  }).join("");
}

// ------------------------------------------------------------------ header and static panels
function renderHead() {
  const el = $("ws-headline");
  if (!el || !W.P) return;
  const ch = W.extra.checks || [];
  const n = (st) => ch.filter((c) => c.status === st).length;
  const row = W.P.shot?.row;
  const val = W.P.validation?.sims || {};
  const nSims = Object.keys(val).length;
  const latched = W.P.samples.map((s) => s.scalars?.limb_energy_J?.value).filter((x) => typeof x === "number");
  const def = W.P.build?.definition || {};
  el.innerHTML = `
   <div class="hl"><span class="k">shot energy</span><span class="v">${fmt(W.P.shot?.E_shot_J, 2)}</span><span class="u">J</span></div>
   <div class="hl"><span class="k">${W.P.shot?.mode === "dry_fire" ? "dry fire" : `bolt ${fmt(W.P.shot?.bolt_gr, 0)} gr`}</span><span class="v">${row ? fmt(row.v_bolt_mps, 1) : "—"}</span><span class="u">m/s</span></div>
   <div class="hl"><span class="k">checks</span><span class="v">${n("PASS")}<small>/${ch.length}</small></span><span class="u">${n("WARN")} warn · ${n("FAIL")} fail</span></div>
   <div class="hl"><span class="k">simulations</span><span class="v">${nSims}</span><span class="u">coupled</span></div>
   <div class="hl"><span class="k">measured</span><span class="v">0</span><span class="u">bench tests pending</span></div>`;
  void latched; void def;
}

function renderStatic() {
  if (!W.P) return;
  renderHead();
  const en = $("ws-energy");
  if (en) renderEnergy(en, W.P, W.extra.checks);
  const mx = $("ws-matrix");
  if (mx && W.extra.map) renderMatrix(mx, W.extra.map, W.P, W.extra.checks, W.extra.audits);
}

// ------------------------------------------------------------------ layers of the trigger parts (CAD mesh y extents)
function trigLayers() {
  const S = W.S;
  const pm = S.partmap?.parts;
  if (!pm) return null;
  const out = [];
  for (const k of ["trigger", "sear", "nut"]) {
    for (const node of pm[k]?.nodes || []) {
      const p = S.byNode[node];
      if (!p || !p.info?.bbox_B || /^M3x/.test(p.product)) continue;
      const b = p.info.bbox_B;
      out.push({ part: k, label: p.product, y0: b[0][1], y1: b[1][1] });
    }
  }
  return out.sort((a, b) => a.y0 - b.y0);
}

// ------------------------------------------------------------------ wiring
async function onPayload(P) {
  W.P = P;
  W.chs = readChannels(P);
  W.lastIdx = null;
  stripLanes();
  physPlots();
  fillStrip();
  fillPhys();
  renderStatic();
  // traces: the same shot setting at every native sample, without shapes (fetched once per setting)
  const req = P.twin_request || {};
  const key = JSON.stringify([req.build, req.bolt_gr, req.dry_fire, req.ea_kN]);
  if (key !== W.denseKey && !params.has("nodense")) {
    W.denseKey = key;
    W.dch = null;
    try {
      const D = await getJSON("/api/twin/timeline", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ build: req.build, bolt_gr: req.bolt_gr, dry_fire: req.dry_fire, ea_kN: req.ea_kN, n: null, include_shapes: false }) });
      if (W.denseKey !== key) return;
      W.D = D;
      W.dch = readChannels(D);
      W.D.samples = null; // keep only the channels
      fillStrip();
      fillPhys();
      cursorAll();
      document.body.dataset.wsDense = "1";
    } catch (err) {
      console.warn(`TWIN-UI dense traces: ${err}`);
    }
  }
}

async function boot() {
  for (let k = 0; k < 400 && !(window.PX2V && window.PX2V.S && window.PX2V.S.hooks); k++) await new Promise((r) => setTimeout(r, 25));
  const S = window.PX2V.S;
  W.S = S;
  const build = params.get("build") || "p2_pick";
  if (layout === "a" && $("ws-energy") && $("ws-foot-side")) $("ws-foot-side").append($("ws-energy"));
  const sec = $("ws-section");
  if (sec) W.section = new TriggerSection(sec);
  S.hooks.payload.push((p) => { onPayload(p); });
  S.hooks.frame.push(() => cursorAll());
  const [map, audits] = await Promise.all([getJSON("/web/3d/ws/subsystems.json"), getJSON("/api/twin/audits")]);
  W.extra.map = map;
  W.extra.audits = audits;
  const [info, geo] = await Promise.all([getJSON(`/api/twin/run_info?build=${encodeURIComponent(build)}`), getJSON(`/api/twin/latch_geometry?build=${encodeURIComponent(build)}`)]);
  W.extra.checks = info.checks;
  W.extra.geo = geo;
  for (let k = 0; k < 600 && !S.payload; k++) await new Promise((r) => setTimeout(r, 50));
  for (let k = 0; k < 600 && !(window.PX2V && window.PX2V.ready); k++) await new Promise((r) => setTimeout(r, 50));
  if (W.section) {
    const dia = S.partmap?.string?.diameter_mm || 2.996;
    W.section.layersNote = `CAD mesh ${S.meshId || ""}`;
    W.section.setGeometry(geo, trigLayers(), dia);
  }
  if (S.payload && W.P !== S.payload) await onPayload(S.payload);
  else { fillStrip(); fillPhys(); renderStatic(); }
  cursorAll();
  // the strip lanes are a scrub surface too
  const strip = $("ws-strip");
  if (strip) {
    let down = false;
    const toU = (e) => {
      const lane = W.plots.strip?.[0]?.plot;
      if (!lane) return;
      const r = strip.getBoundingClientRect();
      const L = lane.o.pad.l;
      const Wd = r.width - lane.o.pad.l - lane.o.pad.r;
      const uu = Math.max(0, Math.min(1, (e.clientX - r.left - L) / Wd));
      window.PX2V.setU(uu);
    };
    strip.addEventListener("pointerdown", (e) => { down = true; strip.setPointerCapture(e.pointerId); toU(e); });
    strip.addEventListener("pointermove", (e) => { if (down) toU(e); });
    strip.addEventListener("pointerup", () => { down = false; });
  }
  document.body.dataset.wsReady = "1";
}
boot().catch((err) => { console.error(`TWIN-UI boot: ${err && err.stack ? err.stack : err}`); document.body.dataset.wsReady = "error"; });
