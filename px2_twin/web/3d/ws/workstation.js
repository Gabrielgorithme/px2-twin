// TWIN-UI: the workstation windows around the 3D view. One master timeline (the viewer's cursor, S.u) drives every
// window: viewer.js calls the frame hook after each cursor move and the payload hook after each twin answer.
// The windows draw payload values only (rule TWIN-PLAN 3.2): curves are the payload's samples (the dense answer for
// the traces), the cursor values are the one payload sample under the cursor, the same the read-out shows.
import { answerJSON, withRetry, pageNotice } from "../retry.js";
import * as THREE from "three";
import { readChannels, sampleValue, pairs, fmt, CHANNELS, measuredOf } from "./series.js";
import { Plot, C } from "./plot.js";
import { TriggerSection, ARROW } from "./section.js";
import { CarriageSection, PinSection, CamSection, LinkageSection, PlanAndPins } from "./mech.js";
import { renderEnergy, renderMatrix, markShotEstimate } from "./panels.js";
import { Record } from "./record.js";
import { effortColour, fmtU, setEffortBands, holdRangeGaps, OVER_LIMIT, NO_SIM_CSS, NO_SIM_LEGEND, EFFORT_BANDS } from "../effort.js";
import { stringRun } from "../animate.js";
import { kinematicOnly } from "../cycle.js";
import { decorateLegend } from "../fe_accuracy.js"; // VIEW-BLACK
import { shownPeak } from "../fe_stress.js"; // PLAY-CONTACT-FREEZE
import { loadRanges, drawPoints } from "../ranges.js"; // TWIN-RANGES: measured points on the draw curve

const params = new URLSearchParams(location.search);
const $ = (id) => document.getElementById(id);
// one colour per entity, the same in every window
export const COL = { F: C.blue, hand: C.green, Tp: C.orange, Ts: C.purple, strain: C.cyan, E: C.cyan, Nns: ARROW.nut_sear, Nst: ARROW.sear_trigger, finger: C.grey, v: C.blue, axle: C.blue, clamp: C.cyan, pF: C.orange, pR: C.purple, t: C.grey };
const PHASE_LABEL = { return: "rest", catch: "catch", draw: "draw", latch: "latch", stow: "stow", trigger_pull: "trigger pull", release: "release", launch: "launch", after_shot: "after" };
export const BANDS = EFFORT_BANDS; // 12, the FE stress scale's bands (Gabriel 12-09, "Yes, same rainbow"; was 10 viridis bands)
setEffortBands(BANDS); // contour-plot bands: the 3D parts, the sections and the legend share the same twelve swatches
// ticks on every third band edge (0, 0.25, 0.5, 0.75, 1.0), as the FE contour: 13 labels do not fit beside 12 swatches
const TICKS = Array.from({ length: 5 }, (_, k) => `<span>${(k / 4).toFixed(2)}</span>`).join("");

const W = {
  S: null,
  P: null, // the viewer's payload (n 241, shapes, effort)
  D: null, // dense answer (every native sample, no shapes): traces only
  chs: null,
  dch: null,
  plots: {},
  sec: {},
  extra: { checks: null, audits: null, geo: null, map: null, mech: null },
  lastIdx: null,
  lastContourSig: null,
  lastContourStructSig: null,
  _contourRefs: null,
  payloadGen: 0,
  denseKey: null,
  held: null, // TWIN-UI2: effort and iglidur pressures held across a sim's table end (effort.js holdRangeGaps)
};

// TWIN-UI2: what the windows colour at sample i: the payload's effort, or its held value across a sim's table end
// (marked held_from), and the sample with its held iglidur pressures (basis "held"). Never a new number.
function effAt(i) {
  return W.held?.eff?.[i] || W.P?.effort?.samples?.[i] || null;
}
function shownSample(i) {
  const s = W.P.samples[i];
  const hs = W.held?.scalars?.[i];
  if (!hs || !Object.values(hs).some((v) => v.basis === "held")) return s;
  return { ...s, scalars: { ...s.scalars, ...hs } };
}
window.PX2WS = W;
W.fillPhys = () => fillPhys(); // TWIN-RANGES: tests redraw the curves with example readings

const rec = params.has("record");
const present = rec ? (params.get("record") === "45" ? "45" : "") : params.get("present");
document.body.classList.add("ws");
if (rec) document.body.classList.add("record");
if (present !== null) document.body.classList.add("present", present === "45" ? "present-45" : present === "shot" ? "present-shot" : present === "trigger" ? "present-trigger" : "present-169");

async function getJSON(url, opts) {
  for (let k = 0; k < 120; k++) {
    const got = await withRetry(async () => { // PLAY-EDGES: a failed request asked again
      const r = await fetch(url, opts);
      return r.status === 202 ? null : { j: await answerJSON(r, url) };
    });
    if (got) return got.j;
    await new Promise((res) => setTimeout(res, 2000));
  }
  throw new Error(`${url}: still warming`);
}

function thresholds() {
  const c = (id) => (W.extra.checks || []).find((x) => x.id === id);
  const lim = (id, fmtv, unit, word = "limit") => {
    const k = c(id);
    return k && typeof k.limit === "number" ? { y: k.limit, label: `${word} ${fmtv(k.limit)} ${unit}`, check: id } : null;
  };
  return {
    // Gabriel 12-20: the hand line is the design target (check hand_force_target), the number Play's gauge marks
    // as its limit; "target" keeps it apart from the twin's older 150 N fail limit (LimitsSpec.hand_force_limit_N)
    hand: lim("hand_force_target", (v) => fmt(v, 0), "N", "target"),
    strain: lim("limb_strain_target", (v) => fmt(v, 2), "%"),
    finger: lim("latch_trigger_pull", (v) => fmt(v, 0), "N"),
  };
}

// ------------------------------------------------------------------ strip: time-stacked traces sharing the timeline
function bandsOf(P) {
  // TWIN-RING: the ring-down past BAL-03's audited end gets its own band label
  return (P.segments || []).map((s) => ({ x0: s.u0, x1: s.u1, label: s.simulated ? (s.name === "ring_down" ? "ring-down" : PHASE_LABEL[s.phase] || s.phase) : kinematicOnly(s.phase, s.name) ? "kinematic" : "no sim", unsim: !s.simulated }))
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

const LANES_WS = [["F", "Draw force", "N"], ["latch", "Latch contacts", "N"], ["v", "Bolt speed", "m/s"]];
const LANES_PRESENT = [["F", "Draw force", "N"], ["igl", "Iglidur flank pressure", "MPa"], ["latch", "Latch contact forces", "N"], ["TpTs", "String and cable tension", "N"], ["v", "Bolt speed", "m/s"]];
const LANE_KEYS = { TpTs: [["Tp", "string Tp"], ["Ts", "cable Ts"]], latch: [["Nns", "nut on sear"], ["Nst", "sear on trigger"]], igl: [["pF", "front pin"], ["pR", "rear pin"]] };

function stripLanes() {
  const host = $("ws-strip");
  if (!host || W.plots.strip) return;
  const lanes = present !== null ? LANES_PRESENT : LANES_WS;
  W.plots.strip = lanes.map(([key, title, unit], k) => {
    const d = document.createElement("div");
    d.className = "lane";
    host.append(d);
    return { key, plot: new Plot(d, { title: `${title} (${unit})`, unit: null, bandLabels: k === 0, pad: { l: 46, r: 8, t: k === 0 ? 13 : 1, b: 1 }, x: [0, 1], yTicks: 2, yTickLabels: "none", titleRange: true, inlineLegend: true, xTicks: false, legend: false, zoom: false }) };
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
    const series = LANE_KEYS[key] ? LANE_KEYS[key].map(([k, lab]) => seriesU(ch, k, { label: lab })) : [seriesU(ch, key)];
    let limits = [];
    if (key === "hand" && T.hand) limits = [T.hand];
    if (key === "strain" && T.strain) limits = [T.strain];
    plot.setData({ series, limits, marks, bands });
  }
}

// ------------------------------------------------------------------ plots on their physical axes
function physPlots() {
  const mk = (id, o) => { const el = $(id); if (el && !W.plots[id]) W.plots[id] = new Plot(el, o); };
  mk("ws-p-draw", { unit: "force (N)", xLabel: "draw (mm)", yTicks: 3 });
  mk("ws-p-hand", { unit: "force (N)", xLabel: "draw (mm)", yTicks: 3 });
  mk("ws-p-strain", { unit: "strain (%)", xLabel: "draw (mm)", yTicks: 3 });
  mk("ws-p-igl", { unit: "pressure (MPa)", xLabel: "draw (mm)", yTicks: 3, legend: "nw" });
  mk("ws-p-shot", { unit: "tension (N)", xLabel: "time after release (ms)", yTicks: 3, xTickFmt: (t) => fmt(t, 0) });
  mk("ws-p-v", { unit: "speed (m/s)", xLabel: "time after release (ms)", yTicks: 3, xTickFmt: (t) => fmt(t, 0) });
  mk("ws-p-latch", { unit: "force (N)", xTicks: false, yTicks: 3, bandLabels: true, pad: { l: 46, r: 8, t: 14, b: 4 }, legend: "nw" });
}

function shotXY(ch, key) {
  const p = pairs(ch, "t", key, ["launch", "after_shot"]);
  return { x: p.x.map((s) => s * 1000), y: p.y, basis: p.basis, color: COL[key] }; // display: s -> ms
}

// STRETCH-ON: what the draw curve stands on; a build whose strings stretch says so, with the assumed stiffness
export function drawNote(P) {
  const st = P?.build?.definition?.string_stretch;
  return st ? `shaded: work stored in the limbs and strings (strings stretch, EA ${fmt(st.value, 0)} kN ${st.provenance})` : "shaded: work stored in the limbs";
}

function fillPhys() {
  const ch = W.dch || W.chs;
  const T = thresholds();
  const drawPhases = ["draw", "latch"];
  const pd = (k) => pairs(ch, "draw", k, drawPhases);
  if (W.plots["ws-p-draw"]) {
    const p = pd("F");
    W.plots["ws-p-draw"].setData({ series: [{ x: p.x, y: p.y, basis: p.basis, color: COL.F, fill: "rgba(0,114,189,0.10)" }], points: drawPoints(), note: drawNote(W.P) });
  }
  if (W.plots["ws-p-hand"]) {
    const p = pd("hand");
    W.plots["ws-p-hand"].setData({ series: [{ x: p.x, y: p.y, basis: p.basis, color: COL.hand }], limits: T.hand ? [T.hand] : [] });
  }
  if (W.plots["ws-p-strain"]) {
    const p = pd("strain");
    W.plots["ws-p-strain"].setData({ series: [{ x: p.x, y: p.y, basis: p.basis, color: COL.strain }], limits: T.strain ? [T.strain] : [] });
  }
  if (W.plots["ws-p-igl"]) {
    const a = pd("pF"), b = pd("pR");
    const M = W.extra.mech?.limits;
    const lims = M ? [{ y: M.flank_pressure_target_MPa, label: `W300 target ${fmt(M.flank_pressure_target_MPa, 0)} MPa` }, { y: M.w300_static_limit_MPa, label: `W300 static limit ${fmt(M.w300_static_limit_MPa, 0)} MPa` }] : [];
    W.plots["ws-p-igl"].setData({ series: [{ x: a.x, y: a.y, basis: a.basis, color: COL.pF, label: "front pin" }, { x: b.x, y: b.y, basis: b.basis, color: COL.pR, label: "rear pin" }], limits: lims });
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
  if (W.plots["ws-p-v"]) W.plots["ws-p-v"].setData({ series: [shotXY(ch, "v")], marks: shotMarks });
  if (W.plots["ws-p-latch"]) {
    const seg = (W.P.segments || []).filter((s) => ["pull_away", "return_cocked", "tilt", "trigger_pull", "release"].includes(s.name));
    const x0 = Math.min(...seg.map((s) => s.u0));
    const x1 = Math.max(...seg.map((s) => s.u1));
    const pl = W.plots["ws-p-latch"];
    pl.o.bands = bandsOf(W.P).filter((b) => b.x1 > x0 && b.x0 < x1);
    pl.setData({ x: [x0, x1], series: [seriesU(ch, "Nns", { label: "nut on sear" }), seriesU(ch, "Nst", { label: "sear on trigger" }), seriesU(ch, "finger", { label: "finger" })], limits: T.finger ? [{ ...T.finger, label: `trigger pull limit ${fmt(T.finger.y, 0)} N` }] : [] });
  }
  if (W.play?.on) W.play.replot(); // TOY-2D: in Play the latch and shot plots keep Play's axes
}

// ------------------------------------------------------------------ contour legend (banded, as in an FE post-processor)
function ensureContourDelegated(el) {
  if (el._delegated) return;
  el._delegated = true;
  el.addEventListener("change", (e) => {
    const t = e.target;
    if (t.matches(".fe-case-select")) window.PX2V?.setFeCase?.(t.value);
    else if (t.matches(".fe-scale-mode")) window.PX2V?.setFeScaleMode?.(t.value);
  });
}

function renderContour(i) {
  const el = $("ws-contour");
  if (!el || !W.P) return;
  ensureContourDelegated(el);
  const fe = W.S?.feStress;
  const feOn = !!(W.S?.feStressOn && fe?.hasFields());
  const legacy = !!W.S?._legacyAppearance;
  if (feOn) {
    if (legacy) {
      el.innerHTML = fe.contourHtml(i, W.P);
      decorateLegend(el, fe, fe.activeEntry(i, W.P)); // VIEW-BLACK: "≈" after the title of an approximate field
      W._contourRefs = null;
      W.lastContourStructSig = null;
      return;
    }
    const entry = fe.activeEntry(i, W.P);
    const sum = entry?.summary;
    const frameSig = `fe|${W.payloadGen}|${fe.caseOverride}|${fe.scaleMode}|${!!fe.scales}|${fe.data?.size ?? 0}|${BANDS}`;
    const interp = Object.values(fe.state || {}).some((s) => s?.scaleInfo?.interpolated); // LATCH-FILL legend line
    const light = entry?.detailLevel === "lite" && !!sum?.light_accuracy; // DMESH-LITE-PEAK: ≈ of the light level
    const structSig = `${frameSig}|${sum?.id || ""}|${!!sum?.stale}|${interp}|${light}`;
    if (structSig !== W.lastContourStructSig || W._contourRefs?.mode !== "fe") {
      const fieldOnly = W._contourRefs?.mode === "fe" && W.lastContourFrameSig === frameSig;
      W.lastContourStructSig = structSig;
      W.lastContourFrameSig = frameSig;
      // TOY-LATCH (12-16): when only the active field changes (a sample step that crosses from the latched field to
      // the shot field), the new legend is built detached and only its top-level blocks that differ are swapped, one
      // mutation record each, instead of a full innerHTML rebuild (phone perf gate: at most 3 records per step).
      const tmp = document.createElement("div");
      tmp.innerHTML = fe.contourHtml(i, W.P);
      decorateLegend(tmp, fe, entry); // VIEW-BLACK: "≈" after the title of an approximate field
      const oldKids = Array.from(el.children);
      const newKids = Array.from(tmp.children);
      if (fieldOnly && oldKids.length === newKids.length && el.childNodes.length === oldKids.length && tmp.childNodes.length === newKids.length) {
        newKids.forEach((nk, k) => { if (oldKids[k].outerHTML !== nk.outerHTML) oldKids[k].replaceWith(nk); });
      } else {
        el.replaceChildren(...tmp.childNodes);
      }
      const cmax = el.querySelector(".fe-cmax");
      const br = cmax?.querySelector("br");
      W._contourRefs = {
        mode: "fe",
        peakEl: el.querySelector(".fe-peak-u"),
        loadNode: br && br.nextSibling?.nodeType === 3 ? br.nextSibling : null,
        statusEl: el.querySelector(".fe-status"),
      };
    } else {
      const refs = W._contourRefs;
      const sc = entry?.scaleInfo || {};
      const { u: peakU, text: peakTxt } = shownPeak(entry);
      const peakAttr = typeof peakU === "number" ? String(peakU) : "";
      // PERF-5: the peak (text + exact data-u) and the status badge (class + text) each change as ONE node swap,
      // built detached, so a sample step costs at most three mutation records (peak, load, badge; TWIN-GPU spec).
      if (refs.peakEl && (refs.peakEl.textContent !== peakTxt || (refs.peakEl.dataset.u || "") !== peakAttr)) {
        const nb = refs.peakEl.cloneNode(false);
        nb.dataset.u = peakAttr;
        nb.textContent = peakTxt;
        refs.peakEl.replaceWith(nb);
        refs.peakEl = nb;
      }
      if (refs.loadNode) {
        const refN = sc.ref_load_N ?? sum?.scaling?.ref_load_N;
        const liveN = sc.live_load_N;
        const loads = refN != null
          ? `baked ${Number(refN).toFixed(1)} N · live ${liveN != null ? `${Number(liveN).toFixed(1)} N` : "—"}`
          : "baked reference";
        const wantLoad = `${loads} · `;
        if (refs.loadNode.nodeValue !== wantLoad) refs.loadNode.nodeValue = wantLoad;
      }
      if (refs.statusEl) {
        const statusCls = sum?.stale || sc.status === "ratio_drift" || sc.status === "not_scalable" ? "warn" : sc.status === "past_yield" ? "fail" : "ok";
        const statusTxt = sum?.stale ? "STALE (glb_sha256 mismatch)" : (sc.reason || "at reference load");
        const wantCls = `badge ${statusCls} fe-status`;
        if (refs.statusEl.className !== wantCls || refs.statusEl.textContent !== statusTxt) {
          const nb = refs.statusEl.cloneNode(false);
          nb.className = wantCls;
          nb.textContent = statusTxt;
          refs.statusEl.replaceWith(nb);
          refs.statusEl = nb;
        }
      }
    }
    return;
  }
  const eff = effAt(i) || {};
  const best = Object.entries(eff).filter(([, v]) => v && typeof v.u === "number").sort((a, b) => b[1].u - a[1].u)[0];
  const wantCmax = best ? `max ${fmt(best[1].u, 2)} ${best[0].replace(/_/g, " ")}${typeof best[1].held_from === "number" ? " (held)" : ""}` : "no load value at this sample";
  if (legacy) {
    const bands = Array.from({ length: BANDS }, (_, k) => `<i style="background:${effortColour((k + 0.5) / BANDS)}"></i>`).join("");
    const ticks = TICKS;
    el.innerHTML = `<div class="ct">Load / allowable (u)</div>
    <div class="cbar"><div class="cbands">${bands}</div><div class="cticks">${ticks}</div></div>
    <div class="cx"><span><i class="sw" style="background:${OVER_LIMIT}"></i>above 1.0</span><span class="nosim" title="no model, or no value at this sample: the part's tag and panel say which"><i class="sw" style="background:${NO_SIM_CSS}"></i>${NO_SIM_LEGEND}</span></div>
    <div class="cmax">${wantCmax}</div>
    `;
    W._contourRefs = null;
    W.lastContourStructSig = null;
    return;
  }
  const structSig = `eff|${W.payloadGen}|${BANDS}`;
  if (structSig !== W.lastContourStructSig || W._contourRefs?.mode !== "eff") {
    W.lastContourStructSig = structSig;
    const bands = Array.from({ length: BANDS }, (_, k) => `<i style="background:${effortColour((k + 0.5) / BANDS)}"></i>`).join("");
    const ticks = TICKS;
    el.innerHTML = `<div class="ct">Load / allowable (u)</div>
    <div class="cbar"><div class="cbands">${bands}</div><div class="cticks">${ticks}</div></div>
    <div class="cx"><span><i class="sw" style="background:${OVER_LIMIT}"></i>above 1.0</span><span class="nosim" title="no model, or no value at this sample: the part's tag and panel say which"><i class="sw" style="background:${NO_SIM_CSS}"></i>${NO_SIM_LEGEND}</span></div>
    <div class="cmax"></div>
    `;  // held line removed from the legend (Gabriel 12-04); a part's own readout still says when it is held
    W._contourRefs = { mode: "eff", cmax: el.querySelector(".cmax") };
  }
  if (W._contourRefs?.cmax && W._contourRefs.cmax.textContent !== wantCmax) {
    W._contourRefs.cmax.textContent = wantCmax;
  }
}

// ------------------------------------------------------------------ cursor: one payload sample everywhere
function cursorAll() {
  const S = W.S;
  if (!W.P || !S.cur) return;
  if (W.live) return; // TOY-2D: in Play the live sample draws the windows (onLive); the timeline's cursor drives nothing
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
      const keys = LANE_KEYS[key] ? LANE_KEYS[key].map(([k]) => k) : [key];
      plot.setCursor({ x: u, dots: keys.map((k) => dot(u, k, true)).filter(Boolean) });
    }
  }
  const draw = v("draw");
  const inDraw = draw && ["draw", "latch", "stow", "trigger_pull", "release"].includes(ph);
  const pli = W.plots["ws-p-igl"];
  if (pli) {
    const d = ["pF", "pR"].map((k) => { const r = v(k); return inDraw && r ? { x: draw.value, y: r.value, color: COL[k], text: `${fmt(r.value, 2)} MPa` } : null; }).filter(Boolean);
    pli.setCursor(d.length ? { x: draw.value, dots: d } : { dim: "no carriage load in this phase" });
  }
  for (const [id, key] of [["ws-p-draw", "F"], ["ws-p-hand", "hand"], ["ws-p-strain", "strain"]]) {
    const pl = W.plots[id];
    if (!pl) continue;
    const r = v(key);
    if (inDraw && r) pl.setCursor({ x: draw.value, dots: [{ x: draw.value, y: r.value, color: COL[key], text: `${fmt(r.value)} ${CHANNELS[key][2]} at ${fmt(draw.value, 1)} mm` }] });
    else pl.setCursor({ dim: ph === "launch" || ph === "after_shot" ? "shot in progress: see the time plots" : key === "hand" && inDraw ? "hand off the lever" : `no ${CHANNELS[key][3].toLowerCase()} in this phase` });
  }
  const t = v("t");
  for (const [id, keys] of [["ws-p-shot", ["Tp", "Ts"]], ["ws-p-v", ["v"]]]) {
    const pl = W.plots[id];
    if (!pl) continue;
    if (t) pl.setCursor({ x: t.value * 1000, dots: keys.map((k) => dot(t.value * 1000, k, true)).filter(Boolean) });
    else pl.setCursor({ dim: "before release: the shot starts at sear release" });
  }
  const pl = W.plots["ws-p-latch"];
  if (pl && pl.d) {
    if (u >= pl.d.x0 && u <= pl.d.x1) pl.setCursor({ x: u, dots: ["Nns", "Nst", "finger"].map((k) => dot(u, k, true)).filter(Boolean) });
    else pl.setCursor({ x: null, dim: u < pl.d.x0 ? "latch not loaded yet" : "string released: the latch carries no load" });
  }
  if (i !== null) {
    const s = shownSample(i);
    const eff = effAt(i);
    for (const k of ["trigger", "carriage", "pins", "cam", "link"]) if (W.sec[k]) W.sec[k].update(s, eff, i);
  }
  if (i !== W.lastIdx) {
    W.lastIdx = i;
    renderReadouts(i);
  }
  const fe = W.S?.feStress;
  const feOn = !!(W.S?.feStressOn && fe?.hasFields());
  const feStale = fe?.catalog?.fields?.some((f) => f.stale) ? 1 : 0;
  const cSig = W.S?._legacyAppearance
    ? `legacy|${i}|${Math.random()}`
    : `${W.payloadGen}|${i}|${feOn ? 1 : 0}|${fe?.caseOverride || ""}|${fe?.scaleMode || ""}|${!!fe?.scales}|${fe?.data?.size ?? 0}|${feStale}|${BANDS}`;
  if (cSig !== W.lastContourSig) {
    W.lastContourSig = cSig;
    renderContour(i);
  }
}

// ------------------------------------------------------------------ TOY-2D: Play's live sample into the windows
// viewer.js runs hooks.live after every Play frame it draws (payload: Play's one-sample payload) and live(null) when
// Play ends. The Play side (ws/play2d.js) is imported on the first live frame only: the default page never loads it.
W.live = null; // Play's live payload while Play is on
W.play = null; // ws/play2d.js Play2D, once loaded
let playLoading = null;
function onLive(payload) {
  if (!payload) {
    if (!W.live) return;
    W.live = null;
    if (W.play?.on) W.play.leave();
    // the timeline's windows again at the next cursor move (leave() sets the timeline's u right after)
    W.lastIdx = null;
    W.lastContourSig = null;
    W.lastContourStructSig = null;
    W._contourRefs = null;
    return;
  }
  W.live = payload;
  if (!W.P) return;
  if (!W.play) {
    playLoading ||= import("./play2d.js").then((m) => {
      W.play = new m.Play2D({ W, COL, thresholds, fillPhys, $ });
      W.liveValue = m.liveValue;
      if (W.live) onLive(W.live);
    }).catch((err) => console.error(`TOY-2D: ${err && err.stack ? err.stack : err}`));
    return;
  }
  if (!W.play.on) W.play.enter(payload);
  W.play.frame(payload);
}

// ------------------------------------------------------------------ read-outs at the cursor
const RO = [
  ["phase", "phase"], ["F", "draw force"], ["hand", "hand force"], ["Tp", "string Tp"], ["Ts", "cable Ts"],
  ["strain", "limb strain"], ["E", "stored"], ["pF", "iglidur front"], ["Nns", "nut on sear"], ["Nst", "sear on trigger"],
  ["t", "since release"], ["v", "bolt speed"],
];
function renderReadouts(i) {
  const el = $("ws-readouts");
  if (!el || i === null) return;
  const s = W.P.samples[i];
  el.innerHTML = RO.map(([k, lab]) => {
    if (k === "phase") return `<div class="ro ph"><span class="k">${lab}</span><span class="v">${PHASE_LABEL[s.phase] || s.phase}</span><span class="u">${s.simulated ? "simulated" : kinematicOnly(s.phase, s.segment) || "not simulated"}</span></div>`;
    const r = sampleValue(W.P, i, k);
    let val = r ? r.value : null;
    let unit = CHANNELS[k][2];
    if (k === "t" && r) { val = r.value * 1000; unit = "ms"; } // display: s -> ms
    const held = r && r.basis !== "sim";
    return `<div class="ro${held ? " held" : ""}${r ? "" : " none"}" data-k="${k}" title="${r ? `${CHANNELS[k][3]} · ${r.source} · ${r.provenance} · basis ${r.basis}` : "not in this sample"}"><span class="k">${lab}</span><span class="v" style="--c:${COL[k] || "transparent"}">${r ? fmt(val, k === "strain" ? 3 : null) : "—"}</span><span class="u">${unit}${held ? ` · ${r.basis}` : ""}</span></div>`;
  }).join("");
}

// ------------------------------------------------------------------ header and static panels
function renderHead() {
  const el = $("ws-headline");
  if (!el || !W.P) return;
  const ch = W.extra.checks || [];
  const n = (st) => ch.filter((c) => c.status === st).length;
  const row = W.P.shot?.row;
  const nSims = Object.keys(W.P.validation?.sims || {}).length;
  // TWIN-MEAS: the measured inputs in force, from the answer (was a fixed "0 / bench tests pending")
  const ms = measuredOf(W.P);
  // the page's static "simulated on assumed inputs, nothing measured yet" (subtitle, brand tooltips) follows the answer
  const said = (t) => t.replace(/simulated on assumed inputs, nothing measured yet/, `simulated on assumed inputs and ${ms.n ? ms.phrase : "nothing measured yet"}`);
  const sub = $("ws-sub");
  if (sub) { sub.dataset.static ??= sub.textContent; sub.textContent = said(sub.dataset.static); }
  for (const t of document.querySelectorAll(".va-name[title], .vb-brand[title]")) { t.dataset.static ??= t.title; t.title = said(t.dataset.static); }
  el.innerHTML = `
   <div class="hl"><span class="k">shot energy</span><span class="v">${fmt(W.P.shot?.E_shot_J, 2)}</span><span class="u">J</span></div>
   <div class="hl"><span class="k">${W.P.shot?.mode === "dry_fire" ? "dry fire" : `bolt speed, ${fmt(W.P.shot?.bolt_gr, 0)} gr`}</span><span class="v">${row ? fmt(row.v_bolt_mps, 1) : "—"}</span><span class="u">m/s</span></div>
   <div class="hl"><span class="k">checks passed</span><span class="v">${n("PASS")}<small>/${ch.length}</small></span><span class="u">${n("WARN")} warn · ${n("FAIL")} fail</span></div>
   <div class="hl"><span class="k">simulations</span><span class="v">${nSims}</span><span class="u">coupled</span></div>
   <div class="hl" title="${ms.tip}"><span class="k">measured</span><span class="v">${ms.n}</span><span class="u">${ms.n ? ms.names.join(", ") : "nothing measured yet"}</span></div>`;
  // TWIN-REVIEW-FIX: the bolt speed is the shot model's upper estimate: the quiet "≈", its note on click (not in dry fire)
  markShotEstimate(el.children[1]?.querySelector(".u"), W.P.shot?.mode === "dry_fire" ? null : row, ch, W.P.shot?.best_estimate);
}

function renderStatic() {
  if (!W.P) return;
  renderHead();
  const en = $("ws-energy");
  if (en) renderEnergy(en, W.P, W.extra.checks, W.extra.mech);
  const mx = $("ws-matrix");
  if (mx && W.extra.map) renderMatrix(mx, W.extra.map, W.P, W.extra.checks, W.extra.audits);
  const sb = (W.P.point_results || []).find((x) => x.sim === "slider_beam");
  if (W.sec.pins) W.sec.pins.setPoint(sb || null);
  if (W.sec.link && W.extra.mech) W.sec.link.setGeometry(W.extra.mech, W.P);
  if (W.sec.carriage) W.sec.carriage.setChecks(W.extra.checks);
  // TWIN-UI4-A: the plan views hold the nearest cam pose where a sample has none; the trigger section draws the
  // carriage's closer bushing from the payload's carriage outline
  for (const k of ["cam", "pins", "trigger"]) if (W.sec[k]?.setPayload) W.sec[k].setPayload(W.P, effAt);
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
      // the plates the section draws, and the sear roller; hardware (screws, needles, dowels, springs) stays out
      if (!p || !p.info?.bbox_B || !/^(Trigger(Left|Right)|Sear|SearRoller|NutV2?)$/.test(p.product)) continue;
      const b = p.info.bbox_B;
      out.push({ part: k, label: p.product, y0: b[0][1], y1: b[1][1] });
    }
  }
  return out.sort((a, b) => a.y0 - b.y0);
}

// ------------------------------------------------------------------ calm viewport: a light vertical gradient behind the model
function lightViewport() {
  const S = W.S;
  if (!S.looks) return;
  const c = document.createElement("canvas");
  c.width = 4; c.height = 256;
  const g = c.getContext("2d");
  const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, "#fbfcfd");
  gr.addColorStop(1, "#dde1e6");
  g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  if (S.looks.bgOwner) return; // TWIN-CLEAN-UI: a page with its own theme (ws_v/a va_look.js) keeps its background
  S.looks.bg = { realistic: tex };
  if (window.PX2V.setLook) window.PX2V.setLook(S.look);
}

// ------------------------------------------------------------------ wiring
async function onPayload(P) {
  if (W.play?.on) W.play.leave(); // TOY-2D: a new answer during Play: the windows are set up again at the next live frame
  W.P = P;
  W.payloadGen++;
  W.lastContourSig = null;
  W.lastContourStructSig = null;
  W.held = holdRangeGaps(P);
  W.chs = readChannels(P);
  W.lastIdx = null;
  const req = P.twin_request || {};
  const key = JSON.stringify([req.build, req.bolt_gr, req.dry_fire, req.ea_kN, !!req.smooth]);
  if (key !== W.denseKey) W.dch = null; // TWINCODE-2: another run's dense curves never stand under this one's numbers
  stripLanes();
  physPlots();
  fillStrip();
  fillPhys();
  renderStatic();
  if (W.live) onLive(W.live); // TOY-2D: a new answer during Play: the windows show Play's state again at once
  if (key !== W.denseKey && !params.has("nodense")) {
    W.denseKey = key;
    try {
      const D = await getJSON("/api/twin/timeline", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ build: req.build, bolt_gr: req.bolt_gr, dry_fire: req.dry_fire, ea_kN: req.ea_kN, n: null, include_shapes: false, ringdown: !!req.ringdown, smooth: !!req.smooth }) });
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
      if (W.denseKey === key) W.denseKey = null; // asked again with the next answer; until then the answer's own samples
    }
  }
}

async function boot() {
  for (let k = 0; k < 400 && !(window.PX2V && window.PX2V.S && window.PX2V.S.hooks); k++) await new Promise((r) => setTimeout(r, 25));
  const S = window.PX2V.S;
  W.S = S;
  const build = params.get("build") || "p2_sized";
  const mk = (id, Cls) => { const el = $(id); return el ? new Cls(el) : null; };
  W.sec.trigger = mk("ws-section", TriggerSection);
  W.sec.carriage = mk("ws-m-carriage", CarriageSection);
  // TWIN-UI4-A: a page that asks for it (data-plan="top") gets the top view there, the pins view one click away
  W.sec.pins = mk("ws-m-pins", $("ws-m-pins")?.dataset.plan === "top" ? PlanAndPins : PinSection);
  W.sec.cam = mk("ws-m-cam", CamSection);
  W.sec.link = mk("ws-m-link", LinkageSection);
  S.hooks.payload.push((p) => { onPayload(p); });
  S.hooks.frame.push(() => cursorAll());
  if (S.hooks.live) S.hooks.live.push((p) => onLive(p)); // TOY-2D
  const q = `build=${encodeURIComponent(build)}`;
  const [map, audits, info, geo, mech] = await Promise.all([getJSON("/web/3d/ws/subsystems.json"), getJSON("/api/twin/audits"),
    getJSON(`/api/twin/run_info?${q}`), getJSON(`/api/twin/latch_geometry?${q}`), getJSON(`/api/twin/mechanism_geometry?${q}`)])
    .catch((err) => { // PLAY-EDGES: said on the page, and in every window that was waiting for it
      for (const sec of Object.values(W.sec)) if (sec) { sec.geoFailed = true; sec.draw(); }
      pageNotice("ws2d", "The 2D views did not load: the server did not answer. Reload the page.");
      throw err;
    });
  Object.assign(W.extra, { map, audits, checks: info.checks, geo, mech });
  loadRanges(build).then(() => { if (W.P && drawPoints().length) fillPhys(); }); // TWIN-RANGES: readings taken on the real bow
  // TWIN-CLEAN-UI: wait for the run and the viewer as long as they take (was 30 s each: on a slow start the panels
  // then booted without a payload and failed); stop only if the viewer reports an error
  const viewerFailed = () => !!(window.PX2V && window.PX2V.error);
  while (!S.payload && !viewerFailed()) await new Promise((r) => setTimeout(r, 50));
  while (!(window.PX2V && window.PX2V.ready) && !viewerFailed()) await new Promise((r) => setTimeout(r, 50));
  lightViewport();
  // TWIN-UI2: the sliders' CAD cut (oblong outlines, as-built slots) and the strings' diameters (string spec)
  let so = null;
  try {
    so = await getJSON(`/web/3d/twin/slider_outlines_${S.meshId}.json`);
  } catch (err) {
    console.warn(`TWIN-UI2: no slider outlines for mesh ${S.meshId} (${err}); the sections fall back to the preset's flat x across flats`);
  }
  W.extra.sliders = so;
  const str = { primary: stringRun(S.stringSpec, "string_primary"), cable: stringRun(S.stringSpec, "cable_secondary") };
  W.extra.strings = str;
  if (W.sec.trigger) {
    W.sec.trigger.layersNote = `CAD mesh ${S.meshId || ""}`;
    W.sec.trigger.setGeometry(geo, trigLayers(), str.primary, mech, so);
  }
  // TWIN-UI4-A: the cam's CAD outline (mesh cut, checks/cam_outline.py) for the cam view and the top view
  let co = null;
  try {
    co = await getJSON(`/web/3d/twin/cam_outline_${S.meshId}.json`);
  } catch (err) {
    console.warn(`TWIN-UI4-A: no cam outline for mesh ${S.meshId} (${err}); the cam views draw the run's tracks only`);
  }
  W.extra.camOutline = co;
  for (const k of ["carriage", "pins", "cam"]) if (W.sec[k]) W.sec[k].setGeometry(mech, so, str, co);
  if (S.payload && W.P !== S.payload) await onPayload(S.payload);
  else { fillStrip(); fillPhys(); renderStatic(); }
  cursorAll();
  if (W.live) onLive(W.live); // TOY-2D: Play started before the windows were ready: draw its state now
  // the strip lanes are a scrub surface too
  const strip = $("ws-strip");
  if (strip) {
    let down = false;
    const toU = (e) => {
      const lane = W.plots.strip?.[0]?.plot;
      if (!lane || W.live) return; // TOY-2D: no scrubbing of the timeline while Play is on
      const r = strip.getBoundingClientRect();
      const uu = Math.max(0, Math.min(1, (e.clientX - r.left - lane.o.pad.l) / (r.width - lane.o.pad.l - lane.o.pad.r)));
      if (window.PX2V.queueScrubU) window.PX2V.queueScrubU(uu);
      else window.PX2V.setU(uu);
    };
    strip.addEventListener("pointerdown", (e) => { down = true; strip.setPointerCapture(e.pointerId); toU(e); });
    strip.addEventListener("pointermove", (e) => { if (down) toU(e); });
    strip.addEventListener("pointerup", () => { down = false; });
  }
  if (rec) {
    W.record = new Record(W);
    W.record.at(0);
    if (!params.has("grab")) setTimeout(() => W.record.play(), 1500);
  }
  document.body.dataset.wsReady = "1";
}
boot().catch((err) => { console.error(`TWIN-UI boot: ${err && err.stack ? err.stack : err}`); document.body.dataset.wsReady = "error"; });
