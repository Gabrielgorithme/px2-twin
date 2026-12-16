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
// the lever to the stow stop gives the state `cocked`. Not live yet: the trigger's dynamics and the shot.

import { ToyCore, FrameLoop, firstDifference, clone } from "./core.js";
import { leverTables, cockingTable, newRow, sampleRow } from "./tables.js";
import { leverDynModel, ledgerResidual, newState as newLeverState, DEG } from "./lever.js";
import { makeLinkage } from "./linkage.js";
import { LiveSample } from "./live_sample.js";
import { wireGrab } from "./input.js";
import { Gauge, NOTE_NUT } from "./gauge.js";
import { latchTables, latchedLeverTables, latchModel, latchView, makeXR, handover } from "./latch.js";
import { perf as prof } from "../perf.js";
import { scriptFrame } from "./perf_play.js";

export const LEVER_H_S = 50e-6; // the lever's fixed substep (TOY_PLAN section 5; the lever pack's constants.h_s)
export const MAX_SUBSTEPS_PER_FRAME = 2000; // 0.1 s of toy time per frame; past it the clock slows (chip shows it)
export const MAX_FRAME_S = 0.1; // a frame longer than this (tab in the background) counts as 0.1 s
export const SLOW_FACTORS = [1 / 20, 1 / 10, 1 / 5, 1 / 2, 1];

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
  to the stow stop and the bow is cocked. Not live yet: the trigger and the shot.`;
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

async function getJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`);
  return res.json();
}

// api: { S, host, canvas, camera, controls, pickAt, draw, setU, applyLive, useLive, endLive, build }
export async function enterPlay(api) {
  const { S } = api;
  if (S.contract?.kind !== "v1" || !S.payload?.samples?.length) throw new Error("Play needs the build's contract v1 timeline");
  const b = encodeURIComponent(api.build || "");
  const [pack, lpack, latchPack] = await Promise.all([getJson(`/api/twin/toy_pack?build=${b}&part=cocking`), getJson(`/api/twin/toy_pack?build=${b}&part=lever`),
    getJson(`/api/twin/toy_pack?build=${b}&part=latch`)]);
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
  $("toy-chip-time").addEventListener("click", () => {
    const i = SLOW_FACTORS.indexOf(loop.slow);
    loop.setSlow(SLOW_FACTORS[(i + 1) % SLOW_FACTORS.length]);
    shownTime = null;
  });

  const gauge = new Gauge(api.host, { limitN: P.tau_max / P.grip_m, handK_N_per_mm: lpack.manifest.constants.hand_K_N_per_mm, qsSrc });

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
    for (const fn of pending.values()) fn();
    pending.clear();
    return true;
  }

  function render(alpha = 1, force = true, now = 0, inFrame = false) {
    const p = core.state.parts.lever, q = core.prev.parts.lever;
    const theta = q.x + (p.x - q.x) * alpha; // drawn: between the last two states
    const lq = core.state.parts.latch;
    const sig = `${theta}|${p.held}|${p.tau}|${lq.t}|${lq.dir}|${lq.holder}|${lq.latch}|${lq.trig}|${lq.cocked}`;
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
    });
    lastView = view;
    // TOY-PERF: the fast path (only what moved is placed, the bow only when it changed) and, in the frame loop, the
    // render in this same frame; a forced redraw after something else changed the scene takes the full update
    api.applyLive(live.payload, fullNext ? null : { fast: true, now: inFrame });
    fullNext = false;
    hud = { theta, held: p.held, holder, latch: lt.cocked ? "cocked" : lt.latch, marks: view.marks };
    prof.time("toy.hud", () => hudTick(now, force));
  }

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
  function doFrame(dt, now) {
    const t0 = performance.now();
    const r = prof.time("toy.physics", () => loop.frame(dt));
    const ms = performance.now() - t0;
    track();
    if (r.n > 0) {
      perf.sum += ms;
      perf.n += 1;
      perf.substeps += r.n;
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
    showEvents();
    render(r.alpha, false, now, true);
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
  const leverNodes = () => (S.anim?.rigid?.lever?.nodes || []).map((p) => p.node);
  leverNodes.meshes = () => (S.anim?.rigid?.lever?.nodes || []).map((p) => p.mesh);
  const grab = wireGrab({
    host: api.host, canvas: api.canvas, camera: api.camera, controls: api.controls, pickAt: api.pickAt, leverNodes, linkage,
    onGrab: () => {
      core.push({ kind: "grab", part: "lever" });
      reach.start = reach.min = reach.max = core.state.parts.lever.x;
      return core.state.parts.lever.x;
    },
    onTarget: (t) => (loop.pending = t),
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

  function leave() {
    cancelAnimationFrame(raf);
    grab.unwire();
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
    events: () => ({ log: clone(core.log), happened: clone(core.happened), lever: clone(lm().ev) }),
    grab(part, angle) {
      if (part !== "lever") throw new Error(`Play step 3: only the lever can be grabbed (${part})`);
      core.push({ kind: "grab", part, value: angle });
      return core.state.step;
    },
    target(part, angle) {
      core.push({ kind: "target", part, value: angle });
    },
    release(part) {
      core.push({ kind: "release", part });
      loop.released();
    },
    reset: (name = "rest") => doReset(name),
    // TOY-LATCH: the trigger held by the user at deg (null: let go). No trigger dynamics: it only decides the catch
    trigger(deg) {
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
    frame: (dt, pointerDeg = null) => {
      if (pointerDeg !== null) loop.pending = pointerDeg;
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
