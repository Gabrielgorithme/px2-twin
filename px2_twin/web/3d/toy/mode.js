// TOY-SHELL / TOY-LEVER (Play mode, Gabriel 12-14): entering and leaving Play, the state strip, the frame loop.
// Loaded by dynamic import() only when Play is entered (?play=1 or the Play link in More > Modes).
//
// What runs (TOY-LEVER, step 3): the toy core (core.js) at the lever pack's fixed substep, the lever as a live
// 1-DOF model (lever.js: THE_SCHEME, a port of lever_model.py) on the lever pack's tables, driven by a virtual hand
// (the pointer gives a target angle, never the angle). Lever, midarm and carriage are placed by the linkage
// (linkage.js); limbs, cams, string and cables come from the cocking pack's table at the rear-pin x (tables.js), all
// into one live sample in the contract's format (live_sample.js) handed to the viewer's Animator and overlays. The
// frame loop (core.js FrameLoop) runs real time while the hand holds the lever and slow motion (default 1/20) after
// it lets go. A gauge at the grip (gauge.js) shows the hand force now, the sims' quasi-static value and the limit.
// TOY-LATCH: the latch (latch.js) is a second sub-model on the carriage's travel: the nut closes and the sear drops in
// as the toy pack part=latch gives it; with the sear in, the lever runs on the hand-over's tables (the string handed
// from the hooks to the nut), the bow is held at the build's latched state once the nut holds the string, and pushing
// the lever to the stow stop gives the state `cocked`.
// TOY-TRIG: the trigger (trigger.js) is live too, on its own core at the trigger pack's 10 us substep with its own frame
// loop and free-flight factor: grabbed with a precision drag, pushed back by the string through the nut and the sear
// while the nut holds the string (pack part=trigger), its spring alone otherwise; past the break the nut and sear play
// the pack's release replay (a separate model) and the lever, latch and string are frozen. Not live yet: the shot.

import { ToyCore, FrameLoop, firstDifference, clone } from "./core.js";
import { leverTables, cockingTable, newRow, sampleRow } from "./tables.js";
import { leverDynModel, ledgerResidual, newState as newLeverState, DEG } from "./lever.js";
import { makeLinkage } from "./linkage.js";
import { LiveSample } from "./live_sample.js";
import { wireGrab } from "./input.js";
import { Gauge, NOTE_NUT } from "./gauge.js";
import { latchTables, latchedLeverTables, latchModel, latchView, makeXR, handover } from "./latch.js";
import { triggerTables, triggerModel, trigLoads, trigPose, replayTables, replayAt, created as trigCreated, DEG as TDEG } from "./trigger.js";
import { wireTriggerGrab, PRECISION_PX } from "./input.js";
import { TriggerGauge } from "./trigger_gauge.js";
import { setTriggerPoses, setFinger, clearFinger, REPLAY_SRC } from "./trigger_live.js";
import { perf as prof } from "../perf.js";
import { scriptFrame } from "./perf_play.js";

export const LEVER_H_S = 50e-6; // the lever's fixed substep (TOY_PLAN section 5; the lever pack's constants.h_s)
export const MAX_SUBSTEPS_PER_FRAME = 2000; // 0.1 s of toy time per frame; past it the clock slows (chip shows it)
export const MAX_FRAME_S = 0.1; // a frame longer than this (tab in the background) counts as 0.1 s
export const SLOW_FACTORS = [1 / 20, 1 / 10, 1 / 5, 1 / 2, 1];
export const TRIG_H_S = 10e-6; // the trigger's fixed substep (TOY_PLAN section 5; the trigger pack's constants.dt_s)
export const TRIG_MAX_SUBSTEPS = 5000; // 50 ms of trigger time per frame (a held trigger at 30 Hz needs 3334)
export const TRIG_RETURN_WALL_S = 0.5; // the trigger's default free-flight factor makes its return from 2 deg last this
export const REPLAY_SLOW = 1 / 400; // the release replay after the break (TOY_PLAN D2: 1/400 for the shot)

function el(tag, attrs = {}, html = "") {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (html) e.innerHTML = html;
  return e;
}

const fmtScale = (f) => (f >= 1 ? "1×" : `1/${Math.round(1 / f)}×`);

const NOTE_WHY = `Play, step 3: drag the lever and let go. The lever is a live model (one coordinate, fixed 50 µs steps)
  on tables baked from the sims: inertia of lever, midarm, carriage and the bow referred to the hooks; the string's
  torque from draw_force and carriage_statics, slot friction (mu 0.2, assumed) in both senses. Limbs, cams and string
  follow from the cocking table at the carriage's position. Letting go starts slow motion (the chip "time" changes it).
  The latch is live too: pulled to the rear stop the nut closes and the sear drops in (toy pack part=latch, latch_contact);
  let back, the string is handed from the hooks to the nut (STR-HAND's split) and the lever then runs unloaded; push it
  to the stow stop and the bow is cocked. The trigger is live (one coordinate, fixed 10 µs steps, toy pack
  part=trigger): grab it and pull; while the nut holds the string, the string pushes it back through the nut and the
  sear (latch_contact's statics, friction assumed), with nothing latched it has its spring alone. Past the break the nut
  and sear replay TRIG-STOPS' release model (a separate model). Not live yet: the shot.`;
const LATCH_NOTES = {
  sweep: `Turned back before the sear got in front of the nut: the string, coming back with the carriage, pushes the nut
    open again (the toy pack's reversal rule, from runs of latch_contact). While the nut sweeps the sear (and the
    trigger, if the closing had moved the sear) back to rest, latch_contact moves them in 0.25° spring steps whose
    phase depends on the history: their angles are known only to within 0.5° here (no model). The nut is the sim's.`,
  reapproach: `Going back towards the rear stop after turning back: no run of the latch sim covers this stroke. The parts
    are kept where the last stroke left them until the closing table's nut reaches their angle again (no model).`,
  trigger_blocks: (L, d) => `Trigger held at ${d.toFixed(2)}°: from ${L.noCatchFrom}° on, the sear is kept out of the
    nut's path and cannot get in front of it (latch_contact's kinematic engagement: it still gets in at ${L.catchesUpTo}°,
    not at ${L.noCatchFrom}°). Nothing catches; let go of the lever and it snaps back. A geometric rule, not a force
    result. The trigger is where your hand holds it (assumed); the sear's pose with the trigger held is not in the pack
    (no model).`,
  trigger_held: (L, d) => `Trigger held at ${d.toFixed(2)}°: below ${L.catchesUpTo}° the sear still gets in front of the
    nut (latch_contact's geometry). Whether it would then hold the load is the trigger's break, not modelled here. The
    sear's pose with the trigger held is not in the pack (no model).`,
};
function latchNote(marks, lt, L) {
  return marks.map((m) => (typeof LATCH_NOTES[m] === "function" ? LATCH_NOTES[m](L, lt.trig ?? 0) : LATCH_NOTES[m])).filter(Boolean).join("<br>");
}
const NOTE_STOP = `The stop itself is not modelled: the lever arrives at the stow stop and is clamped there (angle at the
  stop, speed set to zero). The energy it arrives with is shown; where it goes (the stop's give, a rebound, the load on
  the parts) is not computed here. TOY-STOP studies that load separately.`;

// TOY-TRIG: what plays after the break (the strip's marker)
const NOTE_SHOT = (f, R) => `The sear has let the nut go (the break${f && f.record.blocked ? `; <b>${f.record.blocked}</b>: the lever was not
  stowed` : ""}). What you see now is a <b>separate model</b>: TRIG-STOPS' release model (nut, sear and string, rigid bodies,
  frictionless, ${R.rr.bolt_gr} gr bolt assumed) replayed at 1/400 speed: the sear reaches its stop
  ${R.events.sear_stop_ms.toFixed(2)} ms and the nut ${R.events.nut_stop_ms.toFixed(2)} ms after the break. It is not coupled
  to the shot, and <b>the shot is not in this build yet</b>: the string stays where the nut held it. From the break on the
  lever and the latch do not respond; the trigger itself stays live against its spring. Reset or Cocked starts again.`;

// TOY-PLAY-FIX: a pack the server bakes in the background answers 202 {status: "baking", elapsed_s, expected_s,
// retry_after_s} until it is on disk: ask again, say how far it is (progress), and give up with a clear error after
// PACK_WAIT_S (or twice the expected bake time, if longer). A failed bake answers 500 with its reason. onWait(what,
// state) is told each 202 and onWait(what, null) when the pack has come (several packs may bake at once).
export const PACK_WAIT_S = 1800;
const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
async function getPack(url, what, onWait = () => {}) {
  const t0 = performance.now();
  for (;;) {
    const res = await fetch(url);
    if (res.status !== 202) {
      if (!res.ok) {
        let why = `HTTP ${res.status}`;
        try {
          why = (await res.json()).detail || why;
        } catch (_) { /* not JSON */ }
        throw new Error(`the ${what} tables: ${why}`);
      }
      onWait(what, null);
      return res.json();
    }
    const st = await res.json();
    const waited = (performance.now() - t0) / 1000;
    const limit = Math.max(PACK_WAIT_S, 2 * (st.expected_s || 0));
    if (waited > limit) throw new Error(`the ${what} tables were still being baked after ${mmss(waited)} (server: ${st.by || "?"})`);
    onWait(what, { ...st, elapsed_s: st.elapsed_s ?? waited });
    await new Promise((r) => setTimeout(r, 1000 * Math.min(10, Math.max(0.5, st.retry_after_s || 2))));
  }
}

// api: { S, host, canvas, camera, controls, pickAt, draw, setU, applyLive, useLive, endLive, build }
export async function enterPlay(api) {
  const { S } = api;
  if (S.contract?.kind !== "v1" || !S.payload?.samples?.length) throw new Error("Play needs the build's contract v1 timeline");
  const b = encodeURIComponent(api.build || "");
  const progress = api.progress || (() => {});
  // one 'preparing' line for every pack still baking: their names, the longest elapsed and the longest expected time
  const waiting = new Map();
  const onWait = (what, st) => {
    if (st) waiting.set(what, st);
    else waiting.delete(what);
    if (!waiting.size) return;
    const names = [...waiting.keys()];
    const list = names.length > 1 ? `${names.slice(0, -1).join(", ")} and ${names.at(-1)}` : names[0];
    const el = Math.max(...[...waiting.values()].map((q) => q.elapsed_s || 0));
    const ex = Math.max(...[...waiting.values()].map((q) => q.expected_s || 0));
    progress(`Play: preparing… baking the ${list} tables on the server (once per build): ${mmss(el)}${ex ? ` of about ${mmss(ex)}` : ""}`);
  };
  const pk = (part, what) => getPack(`/api/twin/toy_pack?build=${b}&part=${part}`, what, onWait);
  const [pack, lpack, latchPack, tpack, tlpack] = await Promise.all([pk("cocking", "cocking"), pk("lever", "lever"),
    pk("latch", "latch"), pk("trigger", "trigger"), pk("trigger_loads", "trigger load")]);
  const lever = pack.manifest.lever;
  const linkage = makeLinkage(lever, pack.tables.stow);
  const P = leverTables(lpack);
  if (Math.abs(P.h - LEVER_H_S) > 1e-15) throw new Error(`lever pack substep ${P.h} s, Play runs ${LEVER_H_S} s`);
  const hooksT = cockingTable(pack.tables.hooks);
  const row = newRow(hooksT);
  const qsSrc = hooksT.cols.pull_hand_N.source;
  const gripMm = lever.grip_radius_mm;
  // half draw: the lever angle at half the full draw's rear-pin travel (bisection on the linkage, straight slots)
  const xHalf = lever.catch_xR_B + 0.5 * (lever.full_draw_xR_B - lever.catch_xR_B);
  let lo = lever.catch_deg, hi = lever.full_draw_deg;
  for (let k = 0; k < 80; k++) {
    const m = 0.5 * (lo + hi);
    if (linkage.place(m).xR > xHalf) lo = m;
    else hi = m;
  }
  const halfDeg = 0.5 * (lo + hi);
  const LP = latchTables(latchPack);
  const xRof = makeXR(lever);
  const PL = latchedLeverTables(P, lpack, LP, xRof);
  const presets = { rest: { th: P.th_stow, held: false }, half_draw: { th: halfDeg * DEG, held: true }, cocked: { th: P.th_stow, held: false, set: "latched" } };
  // the build's latched state as the timeline holds it through its stow segment (the nut holds the string; the bow
  // and the latch parts are held there, only the carriage tilts)
  const latchedTs = S.payload.samples.filter((q) => q.phase === "stow").at(-1);
  const base = S.payload.samples[0]; // the timeline's rest sample (lever stowed, string at brace)
  const live = new LiveSample(base);
  live.initBow(hooksT, `${pack.manifest.sim_versions?.draw_force ? `draw_force ${pack.manifest.sim_versions.draw_force}` : "draw_force"}; carriage_statics`);
  const models = () => {
    const la = latchModel(LP, { lever, latchedP: PL, catchRad: P.th_catch, stowRad: P.th_stow, rearRad: P.th_rear });
    return [leverDynModel(P, { lo: linkage.lo, hi: linkage.hi, presets, sets: { latched: PL }, follower: la }), la];
  };
  const core = new ToyCore({ h: LEVER_H_S, models: models() });
  const lm = () => core.model("lever");
  const loop = new FrameLoop(core, { maxSubsteps: MAX_SUBSTEPS_PER_FRAME, maxFrame_s: MAX_FRAME_S, slow: SLOW_FACTORS[0] });
  const u0 = S.u;

  // ---------------------------------------------------------------- TOY-TRIG: the trigger's own core and frame loop
  const TT = triggerTables(tpack, tlpack);
  if (Math.abs(TT.h - TRIG_H_S) > 1e-15) throw new Error(`trigger pack substep ${TT.h} s, Play runs ${TRIG_H_S} s`);
  const RR = replayTables(tpack);
  const tPresets = { rest: {}, half_draw: {}, cocked: { latched: true } };
  const tmodels = () => [triggerModel(TT, { presets: tPresets })];
  const tcore = new ToyCore({ h: TRIG_H_S, models: tmodels() });
  const tm = () => tcore.model("trigger");
  // the free-flight factor: the reduced model's return time from 2 deg (pack return_times_ms) over TRIG_RETURN_WALL_S
  const ret2 = (tpack.manifest.return_times_ms?.rows || []).find((r) => r.x0_deg === 2.0)?.I;
  const TRIG_SLOW0 = ret2 ? (ret2 * 1e-3) / TRIG_RETURN_WALL_S : 1 / 250;
  const TRIG_SLOWS = [TRIG_SLOW0, 1 / 100, 1 / 20, 1];
  const tloop = new FrameLoop(tcore, { part: "trigger", maxSubsteps: TRIG_MAX_SUBSTEPS, maxFrame_s: MAX_FRAME_S, slow: TRIG_SLOW0 });
  const rMm = tpack.manifest.finger_radius_mm;
  const Flat = tpack.manifest.string_force_N; // the build's latched string force (latch_contact's input), the pack's tables
  // the friction-held band at the build's force: where the returning finger force crosses zero, to the break
  const band = (() => {
    let lo = null, prev = null;
    for (let i = 0; i <= 4000; i++) {
      const x = (TT.breakDeg * i) / 4000;
      const r = trigLoads(TT, x, Flat, "return").finger_N;
      if (prev && prev.r > 0 && r <= 0) {
        lo = prev.x + ((x - prev.x) * prev.r) / (prev.r - r);
        break;
      }
      prev = { x, r };
    }
    const fr = tpack.manifest.friction;
    return { lo: lo ?? TT.breakDeg, hi: TT.breakDeg, mu_ns: fr.mu_ns, mu_st: fr.mu_st };
  })();
  // after the break: the frozen latch, the replay clock and the break record
  let fired = null; // { step, record, latchAt: { nut_deg, sear_deg }, tReplay_ms }
  let tevSeen = 0;
  let trigSynced = 0; // the live trigger angle last handed to the latch's catch rule (deg)

  // ---------------------------------------------------------------- strip (replaces the timeline bar, same height)
  const foot = document.querySelector("footer.timeline");
  const tlrow = foot?.querySelector(".ws-tl-row");
  const tray = foot?.querySelector("#va-tray");
  const rowH = tlrow ? tlrow.getBoundingClientRect().height : 52;
  const css = el("link", { rel: "stylesheet", href: "/web/3d/toy/toy.css", id: "toy-css" });
  document.head.append(css);
  const strip = el("div", { id: "toy-strip", class: "toy-strip", role: "group", "aria-label": "Play state" });
  strip.style.height = `${rowH}px`;
  strip.innerHTML = `<b class="toy-name">Play</b>
    <span class="badge" id="toy-chip-holder" title="who holds the string: brace below the catch angle, the carriage hooks above it">string: brace</span>
    <span class="badge" id="toy-chip-lever" title="the lever angle (0 deg = crank along +X; stow stop to rear stop) and who holds it">lever</span>
    <span class="badge" id="toy-chip-bow" title="string force (draw_force on the hooks, toy pack)">string 0 N</span>
    <span class="badge" id="toy-chip-latch" title="latch state (toy pack part=latch: latch_contact on carriage travel)">latch: open</span>
    <button type="button" class="toy-why toy-mark" id="toy-latch-mark" hidden aria-expanded="false" title="no model here: why">≈</button>
    <button type="button" class="badge" id="toy-chip-time" title="toy time scale while the lever flies free (click: change it)">time 1×</button>
    <span class="badge" id="toy-chip-trig" title="the trigger angle (0 = rest, + = pull) and who holds it">trigger 0.00°</span>
    <button type="button" class="badge" id="toy-chip-ttime" title="toy time scale while the trigger moves free (default: its return from 2 deg lasts about half a second; click: change it)">trigger time</button>
    <span class="badge" id="toy-chip-shot" hidden title="the break: the sear let the nut go">break</span>
    <button type="button" class="toy-why toy-mark" id="toy-shot-mark" hidden aria-expanded="false" title="what plays after the break">≈</button>
    <span class="badge" id="toy-chip-stop" hidden title="energy the lever arrived with at the stow stop (simulated, reduced model)"></span>
    <button type="button" class="toy-why toy-mark" id="toy-stop-mark" hidden aria-expanded="false" title="the stop is not modelled">!</button>
    <span class="badge" id="toy-chip-phys" title="physics time per frame (measured on this machine, mean over the last second)">phys –</span>
    <button type="button" class="badge" id="toy-chip-lite" title="lite drawing: the FE display's lite detail level and a pixel ratio of 1 (no number changes); turns itself on when frames stay over 20 ms for 2 s (click: on / off)">lite off</button>
    <span class="badge" id="toy-chip-bolt" title="bolt on the rail">bolt: none</span>
    <button type="button" class="toy-why" id="toy-why" aria-expanded="false" title="what is live in Play">?</button>
    <span class="toy-sp"></span>
    <button type="button" class="va-ib" id="toy-reset" title="back to rest (stowed): a teleport, not a motion">Reset</button>
    <button type="button" class="va-ib" id="toy-half" title="the lever held at half draw by the hand: a teleport, not a motion">Half draw</button>
    <button type="button" class="va-ib" id="toy-cocked" title="cocked: latched, the nut holds the string, lever stowed (a teleport, not a motion)">Cocked</button>
    <button type="button" class="va-ib" id="toy-leave" title="back to the timeline">Timeline</button>
    <div class="toy-note" id="toy-note" hidden></div>`;
  if (tlrow) tlrow.style.display = "none"; // the page CSS sets display on it: [hidden] would not hide it
  if (tray) tray.style.display = "none";
  (foot || document.body).append(strip);
  const $ = (id) => strip.querySelector(`#${id}`);
  const note = $("toy-note");
  const toggleNote = (what, html, btn) => {
    const open = note.hidden || note.dataset.what !== what;
    note.innerHTML = html;
    note.dataset.what = what;
    note.hidden = !open;
    btn.setAttribute("aria-expanded", String(open));
  };
  $("toy-why").addEventListener("click", () => toggleNote("why", NOTE_WHY, $("toy-why")));
  $("toy-stop-mark").addEventListener("click", () => toggleNote("stop", NOTE_STOP, $("toy-stop-mark")));
  let latchMarks = [];
  $("toy-latch-mark").addEventListener("click", () => toggleNote("latch", latchNote(latchMarks, core.state.parts.latch, LP), $("toy-latch-mark")));
  $("toy-chip-ttime").addEventListener("click", () => {
    const i = TRIG_SLOWS.indexOf(tloop.slow);
    tloop.setSlow(TRIG_SLOWS[(i + 1) % TRIG_SLOWS.length]);
    shownTTime = null;
  });
  $("toy-shot-mark").addEventListener("click", () => toggleNote("shot", NOTE_SHOT(fired, RR), $("toy-shot-mark")));
  $("toy-chip-time").addEventListener("click", () => {
    const i = SLOW_FACTORS.indexOf(loop.slow);
    loop.setSlow(SLOW_FACTORS[(i + 1) % SLOW_FACTORS.length]);
    shownTime = null;
  });

  const gauge = new Gauge(api.host, { limitN: P.tau_max / P.grip_m, handK_N_per_mm: lpack.manifest.constants.hand_K_N_per_mm, qsSrc });
  const tgauge = new TriggerGauge(api.host, { K: TT.K, rMm, breakDeg: TT.breakDeg, band, src: `toy pack part=trigger, latch_contact ${tpack.manifest.sim_versions?.latch_contact || ""} ${tpack.manifest.play_model} at ${Flat} N` });

  // ---------------------------------------------------------------- the live sample into the Animator
  api.useLive(live.payload);
  let pl = null;
  let drawn = null; // what is on screen: nothing is re-placed or redrawn while the lever stands still
  const gaugeV = { F: 0, onHooks: false, qsPull: 0, qsReturn: 0, why: null, note: null };
  const row2 = newRow(hooksT);
  let lastView = null;
  // rear-pin x where the cocking table's Tp equals v (Tp falls monotonically along x on the hooks: checked here)
  const tpOff = hooksT.cols.Tp_N.off;
  for (let i = 1; i < hooksT.n; i++) if (!(hooksT.data[i * hooksT.width + tpOff] < hooksT.data[(i - 1) * hooksT.width + tpOff])) throw new Error("cocking table Tp not monotone");
  const xAtTp = (v) => {
    const d = hooksT.data, w = hooksT.width;
    let i = 0, j = hooksT.n - 1;
    if (v >= d[tpOff]) return hooksT.x0;
    if (v <= d[j * w + tpOff]) return hooksT.x1;
    while (j - i > 1) {
      const m = (i + j) >> 1;
      if (d[m * w + tpOff] >= v) i = m;
      else j = m;
    }
    const a = d[i * w + tpOff], b = d[j * w + tpOff];
    return hooksT.x0 + (i + (a - v) / (a - b)) / hooksT.inv;
  };
  const gripScreen = () => {
    const node = S.anim?.rigid?.lever?.nodes?.[0]?.mesh;
    if (!node || !pl) return null;
    const a = -pl.theta * DEG;
    const v = node.position.clone().set(linkage.pivot[0] + gripMm * Math.cos(a), 0, linkage.pivot[1] + gripMm * Math.sin(a)).project(api.camera);
    if (v.z > 1) return null;
    const r = api.canvas.getBoundingClientRect(), hr = api.host.getBoundingClientRect();
    return [r.left - hr.left + ((v.x + 1) / 2) * r.width, r.top - hr.top + ((1 - v.y) / 2) * r.height];
  };
  // TOY-PERF: the read-out tick. Every DOM write of Play's read-outs (strip chips, gauge numbers and position) happens
  // here, at most every 100 ms (10 Hz) unless forced (a teleport, a test step); between ticks a frame writes nothing.
  // The gauge glides between its tick positions (CSS transition, toy.css).
  let lastTick = -Infinity, ticks = 0, lastDrew = false, fullNext = false;
  const pending = new Map(); // chip id -> write, done at the next tick
  const later = (id, fn) => pending.set(id, fn);
  const shownText = {};
  const setText = (id, t) => {
    if (shownText[id] === t) return;
    shownText[id] = t;
    $(id).textContent = t;
  };
  let hud = null; // what the last drawn frame has to show: { theta, held, holder, latch, marks }
  let thud = null; // TOY-TRIG: the trigger's read-out of the last drawn frame: { show, g }
  // TOY-TRIG: the trigger's screen point (the centre of its meshes' bounding box), relative to the host
  const trigScreen = () => {
    const r = tgrab.rect();
    if (!r) return null;
    const hr = api.host.getBoundingClientRect();
    return [r.x1 - hr.left, (r.y0 + r.y1) / 2 - hr.top];
  };
  function hudTick(now, force) {
    if (!force && now - lastTick < 100) return false;
    if (!force && !pending.size && !hud) return false;
    lastTick = now;
    ticks++;
    if (hud) {
      gauge.place(gripScreen());
      gauge.update(gaugeV, now, true);
      setText("toy-chip-lever", `lever ${hud.theta.toFixed(1)}° · ${hud.held ? "hand" : "free"}`);
      setText("toy-chip-holder", `string: ${hud.holder === "hooks+nut" ? "hooks + nut" : hud.holder}`);
      setText("toy-chip-latch", `latch: ${hud.latch}`);
      $("toy-chip-latch").dataset.state = hud.latch;
      latchMarks = hud.marks;
      $("toy-latch-mark").hidden = hud.marks.length === 0;
      setText("toy-chip-bow", `string ${live.sample.scalars.string_force_N.value.toFixed(1)} N`);
      hud = null;
    }
    if (thud) {
      tgauge.place(thud.show ? trigScreen() : null);
      if (thud.show) tgauge.update(thud.g);
      setText("toy-chip-trig", `trigger ${thud.g.x.toFixed(2)}° · ${thud.g.state}`);
      thud = null;
    }
    for (const fn of pending.values()) fn();
    pending.clear();
    return true;
  }

  function render(alpha = 1, force = true, now = 0, inFrame = false, talpha = 1) {
    const p = core.state.parts.lever, q = core.prev.parts.lever;
    const theta = q.x + (p.x - q.x) * alpha; // drawn: between the last two states
    const lq = core.state.parts.latch;
    const tp = tcore.state.parts.trigger, tq = tcore.prev.parts.trigger;
    const phi = tq.x + (tp.x - tq.x) * talpha; // the trigger drawn between its last two states
    const tRep = fired ? fired.tReplay_ms : -1;
    const sig = `${theta}|${p.held}|${p.tau}|${lq.t}|${lq.dir}|${lq.holder}|${lq.latch}|${lq.trig}|${lq.cocked}|${phi}|${tp.held}|${tp.tau}|${tp.latched}|${tRep}`;
    lastDrew = false;
    if (!force && sig === drawn) return;
    drawn = sig;
    lastDrew = true;
    // TOY-PERF: the frame's stages are timed (perf.time: nothing but one boolean check unless ?perf=1)
    const lt = lq;
    const holder = lt.holder;
    const onHooks = holder === "hooks" || holder === "hooks+nut";
    let view = null;
    prof.time("toy.live", () => {
      pl = linkage.place(theta);
      live.set(pl);
      view = latchView(LP, lt); // the latch at the state (a pose has no in-between either: drawn at the last step)
      let share = 1; // the carriage's share of the string's force (the hand-over), scales the quasi-static hand values
      gaugeV.why = gaugeV.note = null;
      if (holder === "nut") {
        live.setBowHeld(latchedTs, "the nut holds the string: the build's latched state, as the timeline's stow segment holds it");
        gaugeV.why = "string on the nut";
        gaugeV.note = NOTE_NUT;
      } else if (onHooks) {
        sampleRow(hooksT, pl.xR, row);
        if (holder === "hooks+nut") share = (view.F_carriage_N ?? 0) / row[hooksT.cols.string_force_N.off];
        if (holder === "hooks+nut") {
          // shared by the teeth and the nut: the bow at the draw where draw_force's Tp equals the hand-over's Tp
          live.setBow(sampleRow(hooksT, xAtTp(handover(LP, lt.t).Tp), row2));
        } else live.setBow(row);
      } else live.setBow(null);
      const F = p.tau / P.grip_m; // the hand now (the state, not interpolated: a force has no in-between)
      gaugeV.F = F;
      gaugeV.onHooks = onHooks;
      gaugeV.qsPull = onHooks ? row[hooksT.cols.pull_hand_N.off] * share : 0;
      gaugeV.qsReturn = onHooks ? row[hooksT.cols.return_hand_N.off] * share : 0;
      live.setHand({ F, gripMm, qsPull: gaugeV.qsPull, qsReturn: gaugeV.qsReturn, qsSrc: share === 1 ? qsSrc : `${qsSrc} x the hand-over's carriage share (statics linear in the load)`, onHooks });
      live.setLatch(view, { holder: holder === "nut" ? "nut" : holder === "brace" ? "brace" : "carriage", hoPhase: lt.searIn ? (holder === "hooks" ? "carriage" : holder === "hooks+nut" ? "carriage+nut" : "nut") : null, tmm: lt.t });
      thud = trigLive(phi, tp, view);
    });
    lastView = view;
    // TOY-PERF: the fast path (only what moved is placed, the bow only when it changed) and, in the frame loop, the
    // render in this same frame; a forced redraw after something else changed the scene takes the full update
    api.applyLive(live.payload, fullNext ? null : { fast: true, now: inFrame });
    fullNext = false;
    hud = { theta, held: p.held, holder, latch: lt.cocked ? "cocked" : lt.latch, marks: view.marks };
    prof.time("toy.hud", () => hudTick(now, force));
  }

  // TOY-TRIG: the trigger into the live sample (poses, finger force) and its read-out. Untouched at rest with nothing
  // fired, the sample is left exactly as the latch wrote it (the cocked state stays the timeline's).
  function trigLive(phi, tp, view) {
    const Fnow = tp.tau / TT.r_m; // the finger now (the state, not interpolated: a force has no in-between)
    const lat = tp.latched && !tp.broken;
    const ld = lat ? trigLoads(TT, phi, Flat, "pull") : null;
    const lr = lat ? trigLoads(TT, phi, Flat, "return") : null;
    const active = tp.held || phi > 0 || !!fired;
    if (fired) {
      const r = replayAt(RR, fired.tReplay_ms);
      setTriggerPoses(live, { nut_deg: fired.latchAt.nut_deg + r.nut_open, sear_deg: fired.latchAt.sear_deg - r.sear_open, trigger_deg: phi }, "replay");
    } else if (lat && phi > 0) setTriggerPoses(live, trigPose(TT, phi), "creep");
    else if (!lat && phi > 0) setTriggerPoses(live, { trigger_deg: phi }, "spring");
    if (active) setFinger(live, { F: Fnow, rMm, qs: ld ? ld.finger_N : null, latched: lat, phiDeg: phi });
    else clearFinger(live);
    const vel = tp.w;
    const state = fired ? (tp.held ? "finger · after the break" : "free · after the break") : tp.held ? "finger" : phi === 0 ? "rest" : vel === 0 ? "held by friction" : vel < 0 ? "coming back" : "free";
    lastTrig = { phi, F: Fnow, loads: ld, loadsReturn: lr, latched: lat, broken: tp.broken, state };
    return { show: active, g: { F: Fnow, latched: tp.latched, broken: tp.broken, qsPull: ld ? ld.finger_N : null, qsReturn: lr ? lr.finger_N : null, springN: TT.springN, x: phi, state } };
  }
  let lastTrig = null;

  const reassert = () => {
    drawn = null;
    fullNext = true;
  };
  S.hooks.frame.push(reassert);

  // ---------------------------------------------------------------- frame loop (only while Play is on)
  let lastT = null;
  let raf = 0;
  let paused = false; // tests drive frames with their own clock (toy.frame(dt))
  let testNow = 0;
  let shownTime = "time 1×";
  let shownTTime = null;
  let evSeen = 0;
  const perf = { sum: 0, n: 0, max: 0, shownAt: 0, last: 0, meanMs: null, substeps: 0 };
  // how far the lever went since the last grab (for the tests: a released lever flies on, so its angle after a
  // gesture no longer says where the hand took it)
  const reach = { start: null, min: null, max: null };
  const track = () => {
    if (reach.start === null) return;
    const x = core.state.parts.lever.x;
    if (x < reach.min) reach.min = x;
    if (x > reach.max) reach.max = x;
  };
  function showEvents() {
    const ev = lm().ev;
    for (; evSeen < ev.length; evSeen++) {
      const e = ev[evSeen];
      if (e[0] === "stow_stop" && e[2] > 0) {
        const J = e[2];
        later("toy-chip-stop", () => {
          const c = $("toy-chip-stop");
          c.textContent = `stow stop: arrived with ${J >= 0.01 ? J.toFixed(2) : J.toExponential(1)} J`;
          c.hidden = false;
          c.dataset.J = String(J);
          $("toy-stop-mark").hidden = false;
        });
      }
    }
  }
  // TOY-TRIG: the trigger's load follows the latch (the string on the nut: the pack's tables; otherwise its spring
  // alone), and a live trigger pulled with nothing latched is the trigger the latch's catch rule reads
  function syncTrigger() {
    const lt = core.state.parts.latch, tp = tcore.state.parts.trigger;
    const lat = lt.holder === "nut" && !!lt.searIn;
    let will = tp.latched;
    for (const e of tcore.queue) if (e.kind === "load") will = e.latched; // a load change already queued
    if (!fired && will !== lat) tcore.push({ kind: "load", part: "trigger", latched: lat });
    if (!fired && !lat && tp.x !== trigSynced) {
      trigSynced = tp.x;
      core.push({ kind: "trigger", part: "latch", value: tp.x > 0 ? tp.x : null });
    }
  }
  // TOY-TRIG: the break, read from the trigger model's events: logged with the full state, the latch and the lever
  // frozen there, the release replay started
  function checkBreak() {
    const ev = tm().ev;
    for (; tevSeen < ev.length; tevSeen++) {
      const e = ev[tevSeen];
      if (e[0] !== "break" || fired) continue;
      const lt = core.state.parts.latch, lv = core.state.parts.lever, tp = tcore.state.parts.trigger;
      const at = trigPose(TT, e[2] / TDEG);
      const ld = trigLoads(TT, e[2] / TDEG, Flat, "pull");
      const record = {
        kind: "break", part: "trigger", step: e[4], t_s: e[1], phi_deg: e[2] / TDEG, w_rad_s: e[3], finger_N: tp.tau / TT.r_m,
        held: tp.held, target_deg: tp.target === null ? null : tp.target / TDEG, F_string_N: Flat, N_ns_N: ld.N_ns, N_st_N: ld.N_st,
        nut_deg: at.nut_deg, sear_deg: at.sear_deg, trigger_body_deg: at.trigger_deg, break_deg: TT.breakDeg,
        holder: lt.holder, latch: lt.latch, cocked: lt.cocked, lever_deg: lv.x, lever_held: lv.held, string_force_N: live.sample.scalars.string_force_N?.value ?? null,
        ledger_J: { W_hand: tp.W_hand, E_fric: tp.E_fric, E_stop: tp.E_stop, E_stored: tp.E_stored, created: trigCreated(TT, tp) },
        blocked: lt.cocked ? null : "carriage in the string path, no model",
        replay: { model: "TRIG-STOPS release_model (separate model)", slow: REPLAY_SLOW },
      };
      tcore.happened.push(record);
      fired = { step: e[4], record, latchAt: { nut_deg: at.nut_deg, sear_deg: at.sear_deg }, tReplay_ms: 0 };
      if (lv.held) core.push({ kind: "release", part: "lever" }); // the lever is frozen from here (not stepped)
      later("toy-chip-shot", () => {
        const c = $("toy-chip-shot");
        c.textContent = `break${record.blocked ? " (blocked: carriage in the string path)" : ""} · shot: not in this build yet`;
        c.hidden = false;
        $("toy-shot-mark").hidden = false;
      });
    }
  }
  function doFrame(dt, now) {
    const t0 = performance.now();
    syncTrigger();
    let r = null, tr = null; // the lever's loop (frozen after the break) and the trigger's, timed as one stage
    prof.time("toy.physics", () => {
      r = fired ? { n: 0, alpha: 1 } : loop.frame(dt);
      tr = tloop.frame(dt);
    });
    if (tr.n > 0) checkBreak();
    if (fired) fired.tReplay_ms = Math.min(RR.end, fired.tReplay_ms + Math.min(MAX_FRAME_S, Math.max(0, dt)) * REPLAY_SLOW * 1e3);
    const ms = performance.now() - t0;
    track();
    if (r.n > 0 || tr.n > 0) {
      perf.sum += ms;
      perf.n += 1;
      perf.substeps += r.n + tr.n;
      perf.max = Math.max(perf.max, ms);
      perf.last = ms;
    }
    if (now - perf.shownAt >= 1000 && perf.n >= 10) {
      // mean over the last second's frames (the page's timer can be as coarse as 0.1 ms: one frame alone is not read)
      perf.meanMs = perf.sum / perf.n;
      const ms = perf.meanMs, sub = perf.substeps / perf.n;
      later("toy-chip-phys", () => {
        $("toy-chip-phys").textContent = `phys ${ms.toFixed(2)} ms/frame`;
        $("toy-chip-phys").dataset.ms = String(ms);
        $("toy-chip-phys").dataset.substeps = String(sub);
      });
      perf.sum = perf.n = perf.substeps = 0;
      perf.shownAt = now;
    }
    const p = core.state.parts.lever;
    const sc = p.held || loop.sleeping ? loop.scale : loop.slow;
    const tt = `time ${fmtScale(loop.capped ? loop.realScale : sc)}${loop.capped ? " (slowed: frame cap)" : sc < 1 ? " · slow motion" : ""}`;
    if (tt !== shownTime) {
      shownTime = tt;
      later("toy-chip-time", () => ($("toy-chip-time").textContent = tt));
    }
    const tp = tcore.state.parts.trigger;
    const tsc = tp.held || tloop.sleeping ? tloop.scale : tloop.slow;
    const ttt = `trigger time ${fmtScale(tloop.capped ? tloop.realScale : tsc)}${tloop.capped ? " (slowed: frame cap)" : tsc < 1 ? " · slow motion" : ""}`;
    if (ttt !== shownTTime) {
      shownTTime = ttt;
      later("toy-chip-ttime", () => ($("toy-chip-ttime").textContent = ttt));
    }
    showEvents();
    render(r.alpha, false, now, true, tr.alpha);
    if (!lastDrew) prof.time("toy.hud", () => hudTick(now, false)); // chips waiting for the tick while nothing moves
    return r;
  }
  // ---------------------------------------------------------------- lite (TOY-PERF)
  // The switch drives the FE display's existing lite detail level and the pixel-ratio cap (viewer.js setLiteRender);
  // no number changes. Off by default; on with ?toylite=1 or a click on the chip; it turns itself on when the frame
  // interval stays over 20 ms for 2 s (not on a software renderer: the test machine is not a phone) and says so.
  const lite = { on: false, auto: false, userOff: false, slowSince: null };
  function setLite(on, auto = false) {
    lite.on = !!on;
    lite.auto = !!on && auto;
    const r = api.setLiteRender ? api.setLiteRender(lite.on) : null;
    lite.pixelRatio = r?.pixelRatio ?? null;
    lite.feDetail = r?.feDetail ?? null;
    const t = lite.on ? (lite.auto ? "lite on (auto: frames over 20 ms)" : "lite on") : "lite off";
    later("toy-chip-lite", () => ($("toy-chip-lite").textContent = t));
    drawn = null;
    return { ...lite };
  }
  $("toy-chip-lite").addEventListener("click", () => {
    lite.userOff = lite.on;
    setLite(!lite.on);
    hudTick(performance.now(), true);
  });
  const software = api.isSoftware ? api.isSoftware() : false;
  function autoLite(dtMs, now) {
    if (lite.on || lite.userOff || software || measuring) return;
    if (dtMs > 20) {
      if (lite.slowSince === null) lite.slowSince = now;
      else if (now - lite.slowSince >= 2000) setLite(true, true);
    } else lite.slowSince = null;
  }
  let measuring = false;

  function frame(now) {
    raf = requestAnimationFrame(frame);
    if (paused) return;
    const dt = lastT === null ? 0 : (now - lastT) / 1000;
    if (lastT !== null) autoLite(now - lastT, now);
    lastT = now;
    doFrame(dt, now);
  }

  // ---------------------------------------------------------------- input
  const leverNodes = () => (fired ? [] : (S.anim?.rigid?.lever?.nodes || []).map((p) => p.node)); // TOY-TRIG: frozen after the break
  leverNodes.meshes = () => (S.anim?.rigid?.lever?.nodes || []).map((p) => p.mesh);
  const grab = wireGrab({
    host: api.host, canvas: api.canvas, camera: api.camera, controls: api.controls, pickAt: api.pickAt, leverNodes, linkage,
    onGrab: () => {
      core.push({ kind: "grab", part: "lever" });
      reach.start = reach.min = reach.max = core.state.parts.lever.x;
      return core.state.parts.lever.x;
    },
    // TOY-PLAY-FIX: a pointer target that is not a finite angle (a ray from a canvas of zero size, a degenerate camera)
    // is dropped: it would make the hand torque, then the lever angle, NaN until a Reset
    onTarget: (t) => {
      if (Number.isFinite(t)) loop.pending = t;
    },
    onRelease: () => {
      // The hand lets go where it last was: a move not yet taken by a frame becomes the target of one last held
      // substep (also when the grab itself is still queued: the gesture ended before any frame ran), then the
      // release. Step-stamped, so a replay does the same. Released, the lever flies on its own equations.
      const lv = core.state.parts.lever;
      const grabQueued = core.queue.some((e) => e.part === "lever" && e.kind === "grab");
      if (loop.pending !== null && (lv.held || grabQueued)) {
        core.push({ kind: "target", part: "lever", value: loop.pending });
        core.step(1);
        loop.acc -= core.h; // the frame clock counts that substep
        track();
      }
      loop.pending = null;
      core.push({ kind: "release", part: "lever" });
      loop.released();
    },
    onHover: (on) => (api.canvas.style.cursor = on ? "grab" : ""),
  });

  // TOY-TRIG: the trigger's grab (precision drag: rest to the break spans PRECISION_PX)
  const triggerNodes = () => (S.anim?.rigid?.trigger?.nodes || []).map((p) => p.node);
  triggerNodes.meshes = () => (S.anim?.rigid?.trigger?.nodes || []).map((p) => p.mesh);
  const tgrab = wireTriggerGrab({
    host: api.host, canvas: api.canvas, camera: api.camera, controls: api.controls, pickAt: api.pickAt, triggerNodes,
    degPerPx: () => TT.breakDeg / PRECISION_PX,
    onGrab: () => {
      const tp = tcore.state.parts.trigger;
      tcore.push({ kind: "grab", part: "trigger", value: tp.x });
      return tp.x;
    },
    onTarget: (t) => (tloop.pending = Math.max(-1, Math.min(TT.x_over / TDEG, t))),
    onRelease: () => {
      const tp = tcore.state.parts.trigger;
      const grabQueued = tcore.queue.some((e) => e.part === "trigger" && e.kind === "grab");
      if (tloop.pending !== null && (tp.held || grabQueued)) {
        tcore.push({ kind: "target", part: "trigger", value: tloop.pending });
        tcore.step(1);
        tloop.acc -= tcore.h;
        checkBreak();
      }
      tloop.pending = null;
      tcore.push({ kind: "release", part: "trigger" });
      tloop.released();
    },
    onHover: (on) => (api.canvas.style.cursor = on ? "grab" : ""),
  });

  function leave() {
    cancelAnimationFrame(raf);
    grab.unwire();
    tgrab.unwire();
    tgauge.remove();
    const hi = S.hooks.frame.indexOf(reassert);
    if (hi >= 0) S.hooks.frame.splice(hi, 1);
    api.canvas.style.cursor = "";
    strip.remove();
    gauge.remove();
    css.remove();
    if (tlrow) tlrow.style.display = "";
    if (tray) tray.style.display = "";
    api.endLive();
    api.setU(u0); // the timeline at the u it had
    document.body.dataset.play = "0";
    const p = new URLSearchParams(location.search);
    if (p.has("play")) {
      p.delete("play");
      history.replaceState(null, "", `${location.pathname}?${p}`);
    }
    toy.on = false;
  }
  const doReset = (name) => {
    core.push({ kind: "reset", name });
    core.step(1);
    // TOY-TRIG: the trigger back to rest, loaded as the preset says; the break, the replay and the events cleared
    tcore.push({ kind: "reset", name });
    tcore.step(1);
    tm().ev.length = 0;
    tcore.happened.length = 0;
    tevSeen = 0;
    tloop.acc = 0;
    tloop.scale = 1;
    tloop.pending = null;
    fired = null;
    trigSynced = 0;
    pending.delete("toy-chip-shot");
    $("toy-chip-shot").hidden = true;
    $("toy-chip-shot").textContent = "break";
    $("toy-shot-mark").hidden = true;
    $("toy-shot-mark").setAttribute("aria-expanded", "false");
    if (note.dataset.what === "shot") {
      note.hidden = true;
      note.innerHTML = "";
      note.dataset.what = "";
    }
    lm().ev.length = 0; // the events shown are those since the reset
    core.happened.length = 0; // the latch's events too
    evSeen = 0;
    loop.acc = 0;
    loop.scale = 1;
    $("toy-chip-stop").hidden = true;
    $("toy-stop-mark").hidden = true;
    $("toy-latch-mark").hidden = true;
    render();
  };
  $("toy-leave").addEventListener("click", () => leave());
  $("toy-reset").addEventListener("click", () => doReset("rest"));
  $("toy-half").addEventListener("click", () => doReset("half_draw"));
  $("toy-cocked").addEventListener("click", () => doReset("cocked"));

  // ---------------------------------------------------------------- PX2V.toy (tests drive step(n) / frame(dt) directly)
  const toy = {
    on: true,
    h: core.h,
    linkage,
    live,
    core,
    loop,
    P,
    halfDeg,
    state: () => clone(core.state),
    // step(n): n substeps; the parts are drawn at the new state
    step(n = 1) {
      core.step(n);
      showEvents(); // queued first: the forced render's read-out tick writes them (a test step is a forced tick)
      render();
      return clone(core.state);
    },
    events: () => ({ log: clone(core.log), happened: clone(core.happened), lever: clone(lm().ev), trigger: clone(tm().ev), triggerHappened: clone(tcore.happened) }),
    grab(part, angle) {
      if (part === "trigger") {
        tcore.push({ kind: "grab", part, value: angle });
        return tcore.state.step;
      }
      if (part !== "lever") throw new Error(`Play: only the lever and the trigger can be grabbed (${part})`);
      if (fired) return null; // TOY-TRIG: after the break the lever does not respond
      core.push({ kind: "grab", part, value: angle });
      return core.state.step;
    },
    target(part, angle) {
      if (part === "trigger") tcore.push({ kind: "target", part, value: angle });
      else if (!fired) core.push({ kind: "target", part, value: angle });
    },
    release(part) {
      if (part === "trigger") {
        tcore.push({ kind: "release", part });
        tloop.released();
        return;
      }
      if (fired) return;
      core.push({ kind: "release", part });
      loop.released();
    },
    // TOY-TRIG: the trigger's own core, step and read-outs
    tcore,
    tloop,
    TT,
    RR,
    band,
    tstep(n = 1) {
      syncTrigger();
      tcore.step(n);
      checkBreak();
      render();
      return clone(tcore.state.parts.trigger);
    },
    trig: () => clone(tcore.state.parts.trigger),
    trigRead: () => clone(lastTrig),
    trigLoads: (phiDeg, sense = "pull") => trigLoads(TT, phiDeg, Flat, sense),
    trigPose: (phiDeg) => trigPose(TT, phiDeg),
    fired: () => (fired ? clone({ step: fired.step, record: fired.record, latchAt: fired.latchAt, tReplay_ms: fired.tReplay_ms }) : null),
    tgauge: () => ({ ...tgauge.shown, text: tgauge.el.textContent, visible: tgauge.el.style.visibility !== "hidden" }),
    trigRect: () => {
      const r = tgrab.rect();
      return r && { x0: r.x0, y0: r.y0, x1: r.x1, y1: r.y1, u: r.u };
    },
    trigScreen: () => trigScreen(),
    trigReplayCheck() {
      const c = ToyCore.replay({ h: tcore.h, models: tmodels(), events: tcore.log, steps: tcore.state.step });
      return firstDifference(c.state, tcore.state);
    },
    reset: (name = "rest") => doReset(name),
    // TOY-LATCH: the trigger held by the user at deg (null: let go). No trigger dynamics: it only decides the catch
    trigger(deg) {
      if (fired) return; // TOY-TRIG: after the break the latch does not respond
      core.push({ kind: "trigger", part: "latch", value: deg });
    },
    LP,
    PL,
    xRof,
    latch: () => clone(core.state.parts.latch),
    latchView: () => clone(lastView),
    happened: () => clone(core.happened),
    // the test clock: pause the page's own rAF clock, then drive frames of dt seconds through the same frame loop
    pause(on = true) {
      paused = on;
      lastT = null;
    },
    frame: (dt, pointerDeg = null, trigDeg = null) => {
      if (pointerDeg !== null) loop.pending = pointerDeg;
      if (trigDeg !== null) tloop.pending = trigDeg;
      testNow += dt * 1000;
      return doFrame(dt, testNow);
    },
    // a pose for the tests and the agreement table: the lever teleported to theta (deg), held there by the hand
    // (target = theta), drawn without a step
    pose(thetaDeg) {
      const p = core.state.parts.lever;
      const th = thetaDeg * DEG;
      Object.assign(p, newLeverState(lm().sets[p.set], th), { x: thetaDeg, v: 0, held: true, target: lm().holdTarget(th, p.set), ramp: null });
      core.prev = clone(core.state);
      render();
      return clone(live.sample);
    },
    ledger: () => {
      const p = core.state.parts.lever;
      return { residual_J: ledgerResidual(p), created_J: p.E_created, E: p.E, E0: p.E0, W_hand: p.W_hand, E_fric: p.E_fric, E_stop: p.E_stop, E_bow: p.E_bow, E_pick: p.E_pick, E_num: p.E_num };
    },
    perf: () => ({ meanMs: perf.meanMs, lastMs: perf.last, maxMs: perf.max }),
    // TOY-PERF
    scriptFrame: (t, dt) => scriptFrame(toy, t, dt), // one frame of the scripted Play session (toy/perf_play.js)
    ticks: () => ticks,
    lastDrew: () => lastDrew,
    setLite: (on) => {
      const r = setLite(on);
      hudTick(testNow, true);
      return r;
    },
    lite: () => ({ ...lite }),
    measuring: (on) => (measuring = !!on),
    reach: () => ({ ...reach }),
    gauge: () => ({ ...gauge.shown, text: gauge.el.textContent, visible: gauge.el.style.visibility !== "hidden" }),
    strip: () => strip.textContent.replace(/\s+/g, " "),
    // replay the recorded event list on a fresh core to the same step; null when bit-identical, else the first difference
    replayCheck() {
      const c = ToyCore.replay({ h: core.h, models: models(), events: core.log, steps: core.state.step });
      return firstDifference(c.state, core.state);
    },
    placement: () => (pl ? clone({ theta: pl.theta, J: pl.J, q: pl.q, xR: pl.xR, tilt_deg: pl.tilt_deg, range: pl.range }) : null),
    sample: () => clone(live.sample),
    leave,
    stripHeight: () => strip.getBoundingClientRect().height,
    rowHeight: rowH,
  };
  document.body.dataset.play = "1";
  if (new URLSearchParams(location.search).get("toylite") === "1") setLite(true);
  render();
  raf = requestAnimationFrame(frame);
  return toy;
}
