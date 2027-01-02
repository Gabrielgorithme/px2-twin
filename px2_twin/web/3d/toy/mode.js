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
// the pack's release replay (a separate model) and the lever, latch and string are frozen.
// TOY-SHOT: past the break the shot fires: Play's clock indexes the shot sim's own baked run for the loaded bolt (toy
// pack part=shot, replay.js = toy_shot_pack.replay ported; shot_play.js the controller, shot_live.js the sample), in slow
// motion to the end of the ring-down, then a marked display blend to rest; the state becomes `rest, uncocked` and the
// lever can cock again. No bolt: the dry fire's run to its settle test, then the same marked display blend. Lever above
// its shot's own limit (clearDeg) at the break: no model, nothing fired, the page says so (PLAY-SHOT-START; also when the pack is not there).
// "Load bolt" follows the timeline's rule (toy pack part=bolt_rail).
// TOY-LOADS: with the effort colours on, every drawn frame builds the load vector the models give in the state you hold
// (loads.js PLAY_LOADS: the model's own load, a marked quasi-static stand-in, or nothing), picks the rows by the contact
// state (loads.js applies) and evaluates them (u = k |load|^n / allowable, the answer's rows); the peak since the reset
// is kept every drawn frame; the viewer's EffortView draws the block at the read-out tick (10 Hz).
// TOY-POLISH: the finishing pass (polish_play.js): a 44 px touch pad on the lever (input.js), the phone layout of the
// strip and the gauges (toy.css), keys (Escape lets go, R resets, the timeline's keys stopped while Play is on), a
// first-use hint, the haptic tick (?haptic=1), a session saved and replayed from its event lists, and a link that
// carries the start point and Play's settings. No number changes.
// TOY-ACC: the accuracy chip and card (accuracy.js: each model in use for the state you hold, its source, tested bounds,
// valid range, step, the physics time and the energy ledger, all read from the packs or the live state), one quiet
// marker per active assumption (accuracy.js ASSUME), and PX2V.toy.readouts(): every number Play shows, with its value,
// unit, provenance, basis and source.

import { ToyCore, FrameLoop, firstDifference, clone } from "./core.js";
import { leverTables, cockingTable, newRow, sampleRow } from "./tables.js";
import { leverDynModel, ledgerResidual, potential as leverPotential, newState as newLeverState, DEG } from "./lever.js";
import { makeLinkage } from "./linkage.js";
import { LiveSample } from "./live_sample.js";
import { wireGrab } from "./input.js";
import { makeHandle } from "./handle.js"; // TOY-HANDLE
import { Gauge, NOTE_NUT } from "./gauge.js";
import { latchTables, latchedLeverTables, decockLeverTables, heldBowEnergy, energyNow, latchModel, latchView, makeXR, handover } from "./latch.js";
import { triggerTables, triggerModel, trigLoads, trigLoadsStill, trigPose, replayTables, replayAt, rollFloorDeg, created as trigCreated, DEG as TDEG } from "./trigger.js";
import { wireTriggerGrab, PRECISION_PX } from "./input.js";
import { TriggerGauge, MIN_N, TARGET_N, CAP_N } from "./trigger_gauge.js";
import { LiveArrows } from "./arrows.js"; // PLAY-LOAD-FORCES
import { setTriggerPoses, setFinger, clearFinger, REPLAY_SRC } from "./trigger_live.js";
import { perf as prof } from "../perf.js";
import { scriptFrame } from "./perf_play.js";
import { ShotPlay, shotConstants, shotHudData, keyOf, label as boltLabel, BLOCKED } from "./shot_play.js";
import { replay as replayShot, bowAt } from "./replay.js";
import { SLOWMO, DEFAULT_SLOWMO, EA_KN } from "../shot.js";
import { loadTwinTimeline } from "../cycle.js";
import { renderHud, checksSummary, dryPeak } from "../hud.js";
import { liveScales, feSample, peakInstants, timelineHolder, noDataEntry, supPeak, mvPeak, peakPending, LEVER_CHAIN, LEVER_CHAIN_NOTE } from "./fe_live.js";
import { CandidateBuilder } from "./fe_cand.js"; // PLAY-CONTACT-FREEZE
import { mvU, mvLines } from "../fe_moving.js";
import { wireKeys, Hint, Haptic, hapticWanted, store, HAPTIC_KEY, STARTS, SESSION_KIND, SESSION_V, encodeSession, decodeSession, playLink, denom, factorFrom } from "./polish_play.js";
import { ASSUME, ASSUME_KEYS, activeAssumptions, cardModels, cardHtml } from "./accuracy.js";
import { auditState } from "../cycle.js";
import { fmtU } from "../effort.js";
import { SLIDE_S as SAFE_SLIDE_S, placeSafetyBolt } from "../safety_bolt.js";
import { slices } from "../slices.js";
import { LoadVector, LivePeaks, latchWindow, BOW_LOADS, putBowRow, playState, rowsOn, evaluate, liveBlock, shotPointLoads, MARK_FLIGHT, MARK_HELD, MARK_STATIC_FRICTION } from "./loads.js";

export const LEVER_H_S = 50e-6; // the lever's fixed substep (TOY_PLAN section 5; the lever pack's constants.h_s)
export const MAX_SUBSTEPS_PER_FRAME = 2000; // 0.1 s of toy time per frame; past it the clock slows (chip shows it)
export const MAX_FRAME_S = 0.1; // a frame longer than this (tab in the background) counts as 0.1 s
export const SLOW_FACTORS = [1 / 20, 1 / 10, 1 / 5, 1 / 2, 1];
export const TRIG_H_S = 10e-6; // the trigger's fixed substep (TOY_PLAN section 5; the trigger pack's constants.dt_s)
export const TRIG_MAX_SUBSTEPS = 5000; // 50 ms of trigger time per frame (a held trigger at 30 Hz needs 3334)
export const TRIG_RETURN_WALL_S = 0.5; // the trigger's default free-flight factor makes its return from 2 deg last this
// PLAY-SHOT-START: up to this lever angle (stow stop: 7.0) the carriage is out of the shot's way, so a shot runs. Friction
// holds a lever let go at rest anywhere, so one left a hair above the stop looked home and refused every shot. Each limit
// is where bolt and string keep 1 mm to the carriage (drawn CAD meshes; test_toy_shot.py measures it). At 9.0 the carriage
// is 1.5 mm under the bolt, which it meets at 10.4 (BOLT-CARRIAGE: with a bolt on, the lever stops there; toy pack
// part=bolt_rail). After the bolt has left, the string swings forward past its rest:
export const CLEAR_DEG = 9.0;
// as long as it stays behind this x (its farthest forward point, over the whole run) it passes only over the carriage's low
// rear part, 1.5 mm or more clear (250 gr: x -20, over 13 mm). Some runs, 400 gr for one (x -6), go over the carriage's hump:
export const CLEAR_FRONT_X = -8.5;
// there the string is 2.3 mm clear at this angle (1.03 mm for the 100 gr run before the lighter tips of 12-29, x +33, touching from about 8.2)
export const CLEAR_OVER_DEG = 7.2;
// DRYFIRE-RING: a dry fire's string swings forward over the carriage on its rebounds, so it is 1.2 mm
// under the string at the stow stop, touched just above 8 (measured on the drawn CAD meshes, same test). No bolt loaded:
export const CLEAR_DRY_DEG = 7.1;
// the highest lever angle a shot may start at, from its own run P (preparePack; not here yet: judged when it arrives)
export const clearDeg = (P) => (!P ? CLEAR_DEG : P.dry ? CLEAR_DRY_DEG : P.xFront > CLEAR_FRONT_X ? CLEAR_OVER_DEG : CLEAR_DEG);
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
  sear (latch_contact's statics, friction assumed), with nothing latched it has its spring alone. The handle folds with
  the lever, or by hand: drag its grip (a display rule, no force). Past the break the nut and sear replay TRIG-STOPS' release model (a separate model). Past the break the shot fires: the shot sim's own run for
  the loaded bolt (toy pack part=shot: BAL-03 shot_dynamics, then ringdown.py), replayed in slow motion; no bolt is a dry
  fire. After the run the bow comes to rest (a marked display blend), the bow is uncocked and the lever can cock again.
  To let a cocked bow down without a shot: with no bolt on, pull the lever to the rear stop again (the hooks take the string back), hold
  the trigger past its break and ease the lever forward (toy pack part=decock).`;
const DECOCK_SRC = "toy pack part=decock (px2_twin/decock: latch_contact with the trigger held; forces by moment balances, friction and springs assumed)";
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
    nut (latch_contact's geometry). It holds the load only below the trigger's break (${L.breakDeg.toFixed(2)}°): from there
    on, easing the lever forward lets the string down. The sear's pose with the trigger held is not in the pack (no
    model).`,
  decock: (L, d, dc) => {
    const h = L.decM.hang, b = L.decM.by_mu.find((q) => q.mu === L.decM.mu), l = dc.ledger;
    return `Letting the string down: the trigger is past its break and the hooks have the string, so going forward the string
    pushes the nut open. The nut takes up to ${b.peak_nut_N.toFixed(0)} N of it on the way, ${b.at_travel_mm.toFixed(1)} mm from the rear stop, the hooks the
    rest (simulated; friction ${L.decM.mu} at the nut, the sear and their pins, and the springs, are assumed).
    <b>Where it can hang:</b> let down slowly, the nut jams on the sear at a friction of ${h.same_everywhere.mu.toFixed(2)} or more (all contacts
    alike; ${h.pivots_dry_030.mu.toFixed(2)} with dry pins at 0.30), with the string left on the nut and nothing but friction holding it. Then pull
    back to the rear stop. Play uses ${L.decM.mu} and does not show the jam; part tolerances move the limit and are not in it.
    <br>Energy since the start (simulated): bow ${l.start_J.toFixed(2)} J + hand ${l.W_hand_J.toFixed(2)} J = friction ${l.friction_J.toFixed(2)} + nut
    ${l.nut_J.toFixed(2)} + stops, catch and rounding ${(l.stops_J + l.step_loss_J).toFixed(2)} + still in the bow and lever ${l.now_J.toFixed(2)}${l.drop_J > 0 ? ` + string falling onto the hooks ${l.drop_J.toFixed(2)}` : ""};
    ${(100 * Math.abs(l.residual_J) / L.decM.stored_J).toFixed(1)} % of the cocked bow's energy is not accounted for.${l.drop_J > 0 ? ` The trigger was pulled
    while the nut still had part of the string: it falls onto the hooks, and that knock is counted as lost, not
    modelled (assumed).` : ""} While the hooks have any of the string the trigger is shown on its spring alone. Going back towards
    the stop the parts stay as they are until the closer reaches the nut (a display rule, no model).`;
  },
};
function latchNote(marks, lt, L, dc) {
  return marks.map((m) => (typeof LATCH_NOTES[m] === "function" ? LATCH_NOTES[m](L, lt.trig ?? 0, dc) : LATCH_NOTES[m])).filter(Boolean).join("<br>");
}
const NOTE_STOP = `The stop itself is not modelled: the lever arrives at the stow stop and is clamped there (angle at the
  stop, speed set to zero). The energy it arrives with is shown; where it goes (the stop's give, a rebound, the load on
  the parts) is not computed here. TOY-STOP studies that load separately.
  <b>After the click keep your hand on the lever until it stops pushing (about 6 cm, hand calculation), then swing it
  home gently:</b> letting go right after the click can bend the body (simulated, LEVER-LAND).`;

// TOY-TRIG: what plays after the break (the strip's marker)
const NOTE_SHOT = (f, R) => f && f.record.blocked ? `The trigger reached its break with the lever not fully home (<b>${f.record.blocked}</b>):
  the carriage is still in the string's path. <b>No model exists for that case</b> (no sim runs a shot into the
  carriage), so nothing was fired: the string stays on the nut and the trigger goes back to rest. Push the lever fully
  home, then shoot.` : f && f.record.shot && f.record.shot.started === false ? `The trigger reached its break, but no shot was fired:
  ${esc(f.record.shot.why)}. The string stays on the nut and the trigger goes back to rest. Shoot again; the lever is free.` : `The sear has let the nut go (the break). The nut
  and sear opening is a <b>separate model</b>: TRIG-STOPS' release model (nut and sear, rigid bodies, frictionless),
  driven by this shot's own string and played on the shot's clock: the sear reaches its stop ${R.events.sear_stop_ms.toFixed(2)} ms and
  the nut ${R.events.nut_stop_ms.toFixed(2)} ms after the break. The shot sim releases the string instantly; the release model
  estimates the opening's own cost at about -0.010 of efficiency (assumed), not in the shot's numbers. From the break on
  the lever and the latch do not respond until the bolt has left; the trigger itself stays live against its spring.`;
// PLAY-SHOT-START (Gabriel 12-21, "shooting only affects the trigger mechanism and not string"): what the page says beside
// the trigger when a break does not shoot at once, and what to do. No shot ran: nothing was fired.
const esc = (t) => String(t).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
export const SAY = {
  blocked: "Not fired: the lever is not fully home. Push the lever fully home, then shoot.",
  wait: "Loading this shot… it fires when it is ready (up to a minute for a new bolt weight)",
  failed: "Not fired: this shot could not be loaded from the server. Pull the trigger to try again.",
  late: "Not fired: the server is still computing this shot. The page will say when it is ready.",
  ready: "The shot is ready now: pull the trigger again.",
  nut: "Before you cock again: roll the nut fully open by hand. It has no spring.",
  bolt: "The bolt is in the carriage's way. Unload it before you pull the lever back.",
};
const NOTE_SEAM = (s) => `The release seam, as on the timeline (TWIN-SMOOTH): two models of the same latched bow. draw_force's
  latched state (what Play holds while cocked) and the shot sim's start differ by ${s ? `${Math.abs(s.nock_mm).toFixed(3)} mm of
  string and ${Math.abs(s.cam_deg).toFixed(2)}° of cam` : "a fraction of a millimetre"}. The drawn string, bow and bolt are blended from one to the
  other inside the shot sim's own slack interval (release to the string's first tension, ${s ? s.slack_ms.toFixed(3) : "–"} ms), where
  the string carries no load. Display only: every number shown is the replay's.`;
const NOTE_END = (dry, P) => dry
  ? `Dry fire: the run ends at ${(P.tEnd_s * 1e3).toFixed(1)} ms (${P.pack.headline.ring_summary?.stop_reason_text || "its stop rule"}).
  Simulated on assumed inputs. ${P.pack.manifest.not_modelled_after_end}`
  : `The ring-down's run ends at ${(P.tEnd_s * 1e3).toFixed(1)} ms (${P.pack.headline.ring_summary?.stop_reason_text || "its stop rule"}). From
  there to the rest state the drawing is a display blend (not a sim), like the timeline's loop back. ${P.pack.manifest.settle_note}.`;
const NOTE_EFF = (P) => `Efficiency per shot: the shot sim's own number. BAL-03 is lumped, an <b>upper estimate</b>
  (SHOT-FLEX: limb modes, distributed string, axle friction, hysteresis; best estimate 0.04-0.08 lower; nothing measured).
  The sim releases the string instantly; the latch's opening (TRIG-STOPS' release model) is estimated to cost about
  -0.010 of efficiency (assumed), not included. ${P ? `Pack: ${P.src}.` : ""}`;
// PLAY-LOAD-FORCES: "Load bolt" slides the bolt in from SLIDE_MM ahead of its nocked place, along its own rest line, in
// SLIDE_S of wall time: the rear face starts ahead of the bolt-hold arm's foot (x -154.8), which lifts as the tang passes
// under it (the SMALL-MOVERS rule reads the drawn bolt)
export const SLIDE_S = 0.5, SLIDE_MM = 60;
export const slideAhead = (t) => {
  const w = Math.min(1, Math.max(0, t / SLIDE_S));
  return SLIDE_MM * (1 - w * w * (3 - 2 * w));
};
const NOTE_SLIDE = `<b>Display rule, not a simulation.</b> When you load it, the bolt slides ${SLIDE_MM} mm back along the
  guide in ${SLIDE_S} s and stops at the string; the hold arm lifts just enough to let it pass. Your hand's push, the friction
  and the time are not modelled. For the shot the bolt counts as loaded from the click.`;

const NOTE_HANDLE = `<b>Display rule, not a simulation.</b> You fold the handle by its grip, along its CAD's own hinge links. No force and
  no hand feel is simulated, and the time it takes is not modelled. It stays clear of the cocking arm. Folded by hand, it
  stays folded until you unfold it or press Reset.`;

const NOTE_LOAD = (L) => !L.latched
  ? `No bolt can go on the rail: the bow is not cocked (the string is not held by the nut). Cock it first.`
  : L.clr === null
    ? `The carriage is in the bolt's place all along the straight slots. Push the lever to within ${L.boltDeg.toFixed(1)}° (the
      stow stop is at ${L.lo.toFixed(1)}°), then load.`
    : `The carriage is in the bolt's place: it stands ${(-L.clr).toFixed(1)} mm too high here (the drawn CAD parts; the
      timeline follows the same rule). Push the lever to within ${L.boltDeg.toFixed(1)}° (the stow stop is at ${L.lo.toFixed(1)}°), then load.`;

// TOY-SAFE: the safety switch's marker: why it will not go to Safe, or how sure its stop is
const SAFE_WHY = {
  none: (F) => `The safety has no stop angle here: ${F?.why || "the trigger tables carry none"}.`,
  shot: () => `The trigger has just released: it is past the pocket, and the bolt would meet it.`,
  open: () => `The latch is open: the sear's roller holds the trigger pulled back, so the bolt meets the trigger instead of its
    pocket. Cock the bow first (the real safety also goes in only then).`,
  pulled: (F, x) => `The trigger is pulled to ${x.toFixed(2)}°, past the pocket (it ends at ${F.stop_deg.toFixed(2)}°): the bolt meets the
    trigger. Let the trigger go first.`,
  rest: (F) => `The trigger's rest is outside the pocket (${F.window_deg.map((a) => a.toFixed(2)).join(" to ")}°): the bolt does not go in.`,
};
const NOTE_SAFE = (F, brk) => `On Safe the cross-bolt stops the trigger at <b>${F.stop_deg.toFixed(2)}°</b> of pull; this build releases at
  ${brk.toFixed(2)}°. The stop is geometry, cut from the CAD (SAFE-REAL). With the hole and the pocket each
  ${F.position_band_mm} mm off (assumed) it lies anywhere from ${F.band_deg.map((a) => a.toFixed(2)).join(" to ")}°. At the bow's 408 N SAFE-REAL leaves
  ${F.margin_408N_deg.nominal.toFixed(2)}° before the release, ${F.margin_408N_deg.hole_and_pocket_late.toFixed(2)}° with those two errors, and
  ${F.margin_408N_deg.everything_worst.toFixed(2)}° with every error at its worst at once${F.margin_408N_deg.everything_worst < 0 ? ": that bow would fire on Safe, so the real parts are checked on the bench first" : ""}.
  <b>The bolt's own motion is not modelled</b>: it is drawn sliding ${F.slide_mm.toFixed(1)} mm (its two detent grooves), without its
  push or its friction.`;

// TOY-PLAY-FIX: a pack the server bakes in the background answers 202 {status: "baking", elapsed_s, expected_s,
// retry_after_s} until it is on disk: ask again, say how far it is (progress), and give up with a clear error after
// PACK_WAIT_S (or twice the expected bake time, if longer). A failed bake answers 500 with its reason. onWait(what,
// state) is told each 202 and onWait(what, null) when the pack has come (several packs may bake at once).
export const PACK_WAIT_S = 1800;
export const SHOT_FETCH_S = 300; // one request for a shot pack (the server bakes an off-grid bolt inside it, 10-50 s idle)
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

// PLAY-CSS-WAIT: Play's style sheet, added to the page; `styled` resolves once it is loaded. Play measures and places its
// strip and hint on it (without it the hint is a line as wide as the page). A missing file, or none after CSS_WAIT_MS, does
// not keep Play from starting. Every rule in it is under a .toy- class: the page before Play does not change.
export const CSS_WAIT_MS = 5000;
function addStyle() {
  document.getElementById("toy-css")?.remove(); // left by a start that failed
  const css = el("link", { rel: "stylesheet", href: "/web/3d/toy/toy.css", id: "toy-css" });
  const styled = new Promise((ok) => {
    const t = setTimeout(() => (console.warn("Play: toy.css not loaded yet, going on without it"), ok(false)), CSS_WAIT_MS);
    const end = (loaded) => () => (clearTimeout(t), ok(loaded));
    css.addEventListener("load", end(true));
    css.addEventListener("error", end(false));
  });
  document.head.append(css);
  return { css, styled };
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
  const { css, styled } = addStyle(); // asked for beside the packs: no wait of its own
  // PLAY-CUSHIONS: mechanism_geometry's `cushions`, the inputs of the timeline's cushion law (the build is warm by now)
  const [pack, lpack, latchPack, tpack, tlpack, railPack, mgeo, decPack] = await Promise.all([pk("cocking", "cocking"), pk("lever", "lever"),
    pk("latch", "latch"), pk("trigger", "trigger"), pk("trigger_loads", "trigger load"), pk("bolt_rail", "bolt rail"),
    getPack(`/api/twin/mechanism_geometry?build=${b}`, "mechanism geometry", onWait),
    pk("decock", "letting-down").catch((e) => (console.warn(`Play: no letting down on this build (${e.message})`), null))]);
  await styled;
  const lever = pack.manifest.lever;
  const linkage = makeLinkage(lever, pack.tables.stow);
  const P = leverTables(lpack);
  if (Math.abs(P.h - LEVER_H_S) > 1e-15) throw new Error(`lever pack substep ${P.h} s, Play runs ${LEVER_H_S} s`);
  const hooksT = cockingTable(pack.tables.hooks);
  const row = newRow(hooksT);
  // BOW-JUMP: the bow's own pose while teeth and nut share the string (null: this build's two force tables do not meet)
  const hb = pack.handover_bow?.table ? cockingTable(pack.handover_bow.table) : null;
  const hbBow = hb && { T: hb, row: newRow(hb), src: `toy pack part=cocking handover_bow (${hb.cols.cam_phi_deg.source})` };
  // OLD-BOW-MARK: that gate's own answer, for the mark on the draw and hand force read-outs (ws/play2d.js)
  const hbGate = pack.handover_bow;
  const bowGap = hbGate && !hbGate.joined && typeof hbGate.off_by === "number" ? { build: api.build || "", off_by: hbGate.off_by, seat_mm: pack.manifest.seat.kink_y_B } : null;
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
  const TT = triggerTables(tpack, tlpack);
  const LP = latchTables(latchPack, decPack, TT.breakDeg);
  const xRof = makeXR(lever);
  const PL = latchedLeverTables(P, lpack, LP, xRof);
  const PD = decockLeverTables(P, lpack, LP, xRof); // PLAY-DECOCK: the lever while the string is let down (null: no pack)
  const heldE = heldBowEnergy(P, PL, LP, xRof);
  const leverSets = PD ? { latched: PL, decock: PD } : { latched: PL };
  const presets = { rest: { th: P.th_stow, held: false }, half_draw: { th: halfDeg * DEG, held: true }, cocked: { th: P.th_stow, held: false, set: "latched" } };
  // the build's latched state as the timeline holds it through its stow segment (the nut holds the string; the bow
  // and the latch parts are held there, only the carriage tilts)
  const latchedTs = S.payload.samples.filter((q) => q.phase === "stow").at(-1);
  const base = S.payload.samples[0]; // the timeline's rest sample (lever stowed, string at brace)
  const live = new LiveSample(base);
  live.useCushions(mgeo.cushions);
  if (bowGap) live.payload.bowGap = bowGap;
  live.initBow(hooksT, `${pack.manifest.sim_versions?.draw_force ? `draw_force ${pack.manifest.sim_versions.draw_force}` : "draw_force"}; carriage_statics`);
  const models = () => {
    const la = latchModel(LP, { lever, latchedP: PL, decockP: PD, freeP: P, heldE, catchRad: P.th_catch, stowRad: P.th_stow, rearRad: P.th_rear });
    return [leverDynModel(P, { lo: linkage.lo, hi: linkage.hi, presets, sets: leverSets, follower: la }), la];
  };
  const core = new ToyCore({ h: LEVER_H_S, models: models() });
  const lm = () => core.model("lever");
  const loop = new FrameLoop(core, { maxSubsteps: MAX_SUBSTEPS_PER_FRAME, maxFrame_s: MAX_FRAME_S, slow: SLOW_FACTORS[0] });
  const u0 = S.u;

  // ---------------------------------------------------------------- TOY-TRIG: the trigger's own core and frame loop
  if (Math.abs(TT.h - TRIG_H_S) > 1e-15) throw new Error(`trigger pack substep ${TT.h} s, Play runs ${TRIG_H_S} s`);
  // the release of a shot: its own pack's (nut and sear driven by that shot's string); with no shot pack, the trigger
  // pack's (TRIG-STOPS' run with a string of its own), which nothing draws
  const RR0 = replayTables(tpack.manifest.release_replay), releases = new WeakMap();
  const releaseOf = (P) => {
    if (!P) return RR0;
    if (!releases.has(P)) releases.set(P, replayTables(P.pack.release));
    return releases.get(P);
  };
  const RR = () => releaseOf(shot.pack());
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
  let trigSynced = null; // the hand-held trigger angle last handed to the latch's catch rule (deg), null: not held

  // ---------------------------------------------------------------- TOY-SHOT: the bolt rail, the packs, the shot
  const rail = (() => {
    const tab = railPack.tables.clearance;
    return { xs: Float64Array.from(tab.x.values), c: Float64Array.from(tab.columns.clearance_mm.values) };
  })();
  // the height between the carriage and a bolt on the rail (px2_twin/core/bolt_carriage.py) at a rear-pin x: linear between
  // the pack's samples; null outside them (straight slots)
  const clearanceAt = (xR) => {
    const xs = rail.xs, n = xs.length;
    if (!(xR >= xs[0] && xR <= xs[n - 1])) return null;
    let lo = 0, hi = n - 1;
    while (hi - lo > 1) {
      const m = (lo + hi) >> 1;
      if (xs[m] <= xR) lo = m;
      else hi = m;
    }
    return rail.c[lo] + ((rail.c[hi] - rail.c[lo]) * (xR - xs[lo])) / (xs[hi] - xs[lo]);
  };
  // BOLT-CARRIAGE: the lever angle where the carriage meets the bolt; with a bolt on, the lever goes back no further
  const boltDeg = (() => {
    const free = (deg) => (clearanceAt(linkage.place(deg).xR) ?? -1) >= 0;
    let a = linkage.lo, c = lever.catch_deg;
    if (!free(a)) return a;
    for (let k = 0; k < 50; k++) {
      const m = 0.5 * (a + c);
      if (free(m)) a = m;
      else c = m;
    }
    return a;
  })();
  const eaOpts = (S.shot?.eaOptions || EA_KN).slice();
  const sel = { gr: S.shot?.req?.bolt_gr ?? 250, ea: S.shot?.req?.ea_kN ?? eaOpts[0] };
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const shot = new ShotPlay({
    constants: shotConstants(S.payload, live.bowGeo.limbs), latched: latchedTs, rest: base, slow0: 1 / DEFAULT_SLOWMO, sleep,
    // the page's timeline had no shot sample when Play opened: the one it has now, or the build's own timeline
    findConstants: async () => shotConstants(S.payload, live.bowGeo.limbs)
      || shotConstants(await loadTwinTimeline({ build: api.build, bolt_gr: 250, dry_fire: false, ea_kN: sel.ea }), live.bowGeo.limbs),
    fetchPack: async (gr, ea) => {
      const url = `/api/twin/toy_pack?build=${b}&part=shot&bolt_gr=${gr === null ? "dry" : Math.round(gr)}&ea_kN=${ea}`;
      const t0 = performance.now();
      for (;;) {
        const res = await fetch(url, { signal: AbortSignal.timeout(SHOT_FETCH_S * 1e3) });
        if (res.status === 202) { // the server is warming the build (restarted): asked again, not for ever
          if (performance.now() - t0 > PACK_WAIT_S * 1e3) throw new Error(`the server was still preparing after ${mmss(PACK_WAIT_S)}`);
          await sleep(2000);
          continue;
        }
        if (!res.ok) throw Object.assign(new Error(`HTTP ${res.status}`), { final: res.status < 500 });
        const j = await res.json();
        j.cache = res.headers.get("X-Toy-Shot-Cache");
        return j;
      }
    },
  });
  const SHOT_SLOWS = SLOWMO.map((x) => 1 / x);
  shot.onArrive = (key) => {
    loadShown = null; // the bolt chip and the Load control say it at the next draw
    drawn = null;
    if (refused && refused.record.shot.key === key && shot.packs.has(key)) say("ready");
  };
  // PLAY-SHOT-START: a break that shot nothing. The string stays on the nut, the lever and the trigger stay live
  let refused = null; // { step, record, latchAt, tReplay_ms: 0, kind: blocked | failed | late }
  let postShot = null; // nut and sear where the release replay left them after a shot, until the lever is grabbed again
  const arrows = new LiveArrows({ samples: S.payload.samples, rest: base, latched: latchedTs }); // PLAY-LOAD-FORCES
  let slide = null; // the bolt sliding in: { t } wall time since "Load bolt" (s), null once nocked
  let handle = null; // TOY-HANDLE: made with the other grabs below; stays null on a mesh set without the folding handle
  let shotNow = null; // what the last drawn frame showed of the shot
  let endMark = null; // { dry, key }: the end marker of the last run (kept until Reset / Cocked / the next break)
  const restDone = []; // a record per finished shot (tests)

  // ---------------------------------------------------------------- strip (replaces the timeline bar, same height)
  const foot = document.querySelector("footer.timeline");
  const tlrow = foot?.querySelector(".ws-tl-row");
  const tray = foot?.querySelector("#va-tray");
  const rowH = tlrow ? tlrow.getBoundingClientRect().height : 52;
  const strip = el("div", { id: "toy-strip", class: "toy-strip", role: "group", "aria-label": "Play state" });
  strip.style.height = `${rowH}px`;
  strip.innerHTML = `<b class="toy-name">Play</b>
    <span class="badge" id="toy-chip-holder" title="who holds the string: brace below the catch angle, the carriage hooks above it">string: brace</span>
    <span class="badge" id="toy-chip-lever" title="the lever angle (0 deg = crank along +X; stow stop to rear stop) and who holds it">lever</span>
    <button type="button" class="toy-why toy-mark" id="toy-as-hand" data-assume="hand" hidden aria-expanded="false" title="your hand is a model: why">≈</button>
    <span class="badge" id="toy-chip-bow" title="string force (draw_force on the hooks, toy pack)">string 0 N</span>
    <button type="button" class="toy-why toy-mark" id="toy-as-unloaded" data-assume="unloaded" hidden aria-expanded="false" title="no load on the lever here: why">≈</button>
    <button type="button" class="toy-why toy-mark" id="toy-as-chain" data-assume="lever_chain" hidden aria-expanded="false" title="lever-chain stress: why">≈</button>
    <span class="badge" id="toy-chip-latch" title="latch state (toy pack part=latch: latch_contact on carriage travel)">latch: open</span>
    <button type="button" class="toy-why toy-mark" id="toy-latch-mark" data-assume="latch_rule" hidden aria-expanded="false" title="no model here: why">≈</button>
    <button type="button" class="toy-why toy-mark" id="toy-as-latch" data-assume="latch_rule" hidden aria-expanded="false" title="the latch closing is a kinematic rule: why">≈</button>
    <button type="button" class="badge" id="toy-chip-time" title="toy time scale while the lever flies free (click: change it)">time 1×</button>
    <span class="badge" id="toy-chip-trig" title="the trigger angle (0 = rest, + = pull) and who holds it">trigger 0.00°</span>
    <button type="button" class="toy-why toy-mark" id="toy-as-band" data-assume="friction_band" hidden aria-expanded="false" title="held by friction: why">≈</button>
    <button type="button" class="badge" id="toy-chip-ttime" title="toy time scale while the trigger moves free (default: its return from 2 deg lasts about half a second; click: change it)">trigger time</button>
    <span class="badge" id="toy-chip-shot" hidden title="the break: the sear let the nut go">break</span>
    <button type="button" class="toy-why toy-mark" id="toy-shot-mark" data-assume="release_replay" hidden aria-expanded="false" title="what plays after the break">≈</button>
    <span class="badge" id="toy-chip-stop" hidden title="energy the lever arrived with at the stow stop (simulated, reduced model)"></span>
    <button type="button" class="toy-why toy-mark" id="toy-stop-mark" data-assume="stop" hidden aria-expanded="false" title="the stop is not modelled">!</button>
    <span class="badge" id="toy-chip-phys" title="physics time per frame (measured on this machine, mean over the last second)">phys –</span>
    <button type="button" class="badge" id="toy-chip-lite" title="lite drawing: the FE display's lite detail level and a pixel ratio of 1 (no number changes); turns itself on when frames stay over 20 ms for 2 s (click: on / off)">lite off</button>
    <span class="badge" id="toy-chip-bolt" title="bolt on the rail">bolt: none</span>
    <button type="button" class="va-ib" id="toy-load" title="put the chosen bolt on the rail (only where the carriage is out of its way: the timeline's rule); click again to take it off">Load bolt</button>
    <button type="button" class="toy-why toy-mark" id="toy-load-mark" hidden aria-expanded="false" title="why no bolt can go on the rail now">?</button>
    <button type="button" class="va-ib" id="toy-safe" role="switch" aria-checked="false" title="the cross-bolt safety: on Safe the trigger stops before it can fire (click: Safe / Fire)">Safety: Fire</button>
    <button type="button" class="toy-why toy-mark" id="toy-safe-mark" hidden aria-expanded="false" title="the safety: how sure, or why not">?</button>
    <button type="button" class="toy-why toy-mark" id="toy-slide-mark" hidden aria-expanded="false" title="how the bolt slides in (display rule)">≈</button>
    <button type="button" class="toy-why toy-mark" id="toy-handle-mark" hidden aria-expanded="false" title="how the handle folds by hand (display rule: no force simulated)">≈</button>
    <input type="range" id="toy-bolt-gr" min="100" max="600" step="1" value="250" title="bolt weight in whole grains (154 / 250 / 400: the designed bolts); each weight is its own run of the shot sim" style="width:84px;vertical-align:middle">
    <span class="badge" id="toy-bolt-out" title="the chosen bolt (whole grains)">250 gr</span>
    <button type="button" class="badge" id="toy-chip-ea" title="string EA of the shot (assumed; click: change it)">EA</button>
    <button type="button" class="badge" id="toy-chip-stime" title="time of the shot, from the break to the end of the ring-down (the timeline's slow motion); 1× is real time (click: change it)">launch time 1/400×</button>
    <button type="button" class="badge" id="toy-chip-rt" aria-pressed="false" title="real time: the lever, the trigger and the shot all at 1× (the shot then lasts a few ms on screen, the ring-down a tenth of a second); click again to go back to the slow-motion settings you had">real time</button>
    <label class="toy-speed" title="sim speed: one clock for the lever, the trigger and the shot (1x is real time); slow-mo is the default mix (lever 1/20, trigger auto, shot and ring-down 1/400)">speed <select id="toy-speed"><option value="auto">slow-mo</option><option value="0.0025">1/400×</option><option value="0.01">1/100×</option><option value="0.05">1/20×</option><option value="0.2">1/5×</option><option value="1">1× real time</option></select></label>
    <span class="badge fail" id="toy-chip-dry" hidden title="no bolt on the string: the dry fire's run (shot_dynamics dry fire + ringdown.py)">DRY FIRE: no bolt on the string</span>
    <button type="button" class="toy-why toy-mark" id="toy-seam-mark" hidden aria-expanded="false" title="the release seam (display blend)">≈</button>
    <button type="button" class="toy-why toy-mark" id="toy-end-mark" hidden aria-expanded="false" title="after the run">!</button>
    <button type="button" class="toy-why" id="toy-why" aria-expanded="false" title="what is live in Play">?</button>
    <button type="button" class="badge" id="toy-chip-acc" aria-expanded="false" title="how far what Play shows is from the full sims, for the state you are in (click; Escape or a click outside closes it)">accuracy</button>
    <span class="toy-sp"></span>
    <button type="button" class="va-ib" id="toy-reset" title="back to rest (stowed): a teleport, not a motion">Reset</button>
    <button type="button" class="va-ib" id="toy-half" title="the lever held at half draw by the hand: a teleport, not a motion">Half draw</button>
    <button type="button" class="va-ib" id="toy-cocked" title="cocked: latched, the nut holds the string, lever stowed (a teleport, not a motion)">Cocked</button>
    <button type="button" class="va-ib" id="toy-ready" title="ready to shoot: cocked, lever stowed, the chosen bolt on the rail (a teleport, not a motion)">Ready</button>
    <button type="button" class="va-ib" id="toy-leave" title="back to the timeline">Timeline</button>
    <div class="toy-note" id="toy-note" hidden></div>
    <div class="toy-note toy-acc-card" id="toy-acc" hidden></div>`;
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
  // TOY-POLISH: the "?" note also holds Play's tools (behind the click: nothing new is always visible)
  const whyHtml = () => `${NOTE_WHY}<div class="toy-tools">
    <button type="button" class="va-ib" id="toy-save" title="download this Play session (its event lists and final state) as a file">Save session</button>
    <label class="va-ib" id="toy-replay-lbl" title="replay a saved session from its event lists">Replay session…<input type="file" id="toy-replay-file" accept=".json,application/json" hidden></label>
    <button type="button" class="va-ib" id="toy-link" title="a link to Play at this start point with these settings (nothing else)">Copy link</button>
    ${haptic.available ? `<label title="a 12 ms vibration at the catch and at the break (changes no number)"><input type="checkbox" id="toy-haptic"${haptic.on ? " checked" : ""}> haptic tick</label>` : ""}
    <span id="toy-tool-out" class="muted"></span></div>`;
  $("toy-why").addEventListener("click", () => toggleNote("why", whyHtml(), $("toy-why")));
  note.addEventListener("click", (e) => {
    const id = e.target?.id;
    if (id === "toy-save") saveSessionFile();
    else if (id === "toy-link") copyLink();
  });
  note.addEventListener("change", (e) => {
    const t = e.target;
    if (t?.id === "toy-haptic") {
      haptic.on = !!t.checked;
      store.set(HAPTIC_KEY, haptic.on ? "1" : "0");
    } else if (t?.id === "toy-replay-file" && t.files?.[0]) {
      t.files[0].text().then((txt) => {
        const r = replaySession(txt, { apply: true });
        toolSay(r.lever === null && r.trigger === null ? `replayed: ${r.steps.lever} + ${r.steps.trigger} steps, the saved final state bit for bit` : `replayed, but it differs from the saved state (${r.lever || r.trigger})`);
      }).catch((err) => toolSay(`could not replay: ${err.message || err}`));
    }
  });
  const toolSay = (t) => {
    const o = note.querySelector("#toy-tool-out");
    if (o) o.textContent = t;
  };
  $("toy-stop-mark").addEventListener("click", () => toggleNote("stop", NOTE_STOP, $("toy-stop-mark")));
  let latchMarks = [];
  // PLAY-SHOT-START: the line beside the trigger (the first-use hint's look): why a break did not shoot, what to do
  const sayEl = el("div", { id: "toy-say", class: "toy-hint", role: "status" });
  sayEl.style.whiteSpace = "normal"; // wraps on a phone
  sayEl.hidden = true;
  api.host.append(sayEl);
  let sayKind = null;
  const say = (kind) => {
    if (kind === sayKind) return;
    sayKind = kind;
    later("toy-say", () => {
      sayEl.textContent = kind ? SAY[kind] : "";
      sayEl.hidden = !kind;
    });
  };
  function placeSay() {
    const xy = (sayKind === "bolt" ? gripScreen() : trigScreen()) || [api.host.clientWidth / 2, 80];
    const w = sayEl.offsetWidth, x = Math.max(4, Math.min(api.host.clientWidth - w - 4, xy[0] - w / 2));
    const y = Math.max(4, Math.min(api.host.clientHeight - sayEl.offsetHeight - 4, xy[1] - 70));
    sayEl.style.transform = `translate(${Math.round(x)}px, ${Math.round(y)}px)`;
  }
  $("toy-latch-mark").addEventListener("click", () => toggleNote("latch", latchNote(latchMarks, core.state.parts.latch, LP, decock()), $("toy-latch-mark")));
  $("toy-chip-ttime").addEventListener("click", () => {
    const i = TRIG_SLOWS.indexOf(tloop.slow);
    tloop.setSlow(TRIG_SLOWS[(i + 1) % TRIG_SLOWS.length]);
    shownTTime = null;
  });
  $("toy-shot-mark").addEventListener("click", () => toggleNote("shot", NOTE_SHOT(lastFired, releaseOf(shot.pack() || lastPack)), $("toy-shot-mark")));
  // TOY-SHOT: the bolt, the EA, the shot's time scale and its markers
  $("toy-load").addEventListener("click", () => toggleLoad(true));
  $("toy-slide-mark").addEventListener("click", () => toggleNote("slide", NOTE_SLIDE, $("toy-slide-mark")));
  $("toy-handle-mark").addEventListener("click", () => toggleNote("handle", NOTE_HANDLE, $("toy-handle-mark")));
  $("toy-load-mark").addEventListener("click", () => toggleNote("load", NOTE_LOAD(loadRule()), $("toy-load-mark")));
  $("toy-safe").addEventListener("click", () => setSafe(!tcore.state.parts.trigger.safe));
  $("toy-safe-mark").addEventListener("click", () => toggleNote("safe", safeNote(), $("toy-safe-mark")));
  $("toy-bolt-gr").value = String(sel.gr);
  $("toy-bolt-out").textContent = `${sel.gr} gr`;
  $("toy-bolt-gr").addEventListener("input", () => ($("toy-bolt-out").textContent = `${$("toy-bolt-gr").value} gr`));
  $("toy-bolt-gr").addEventListener("change", () => selectBolt(Number($("toy-bolt-gr").value)));
  $("toy-chip-ea").textContent = `EA ${sel.ea} kN`;
  $("toy-chip-ea").addEventListener("click", () => setEa(eaOpts[(eaOpts.indexOf(sel.ea) + 1) % eaOpts.length]));
  // TOY-ACC rework (Gabriel 12-20 ~17:10, "I want play mode to be able to run at real time speed"): one click sets the
  // lever's, the trigger's and the shot's clocks to 1x; a second click puts back the factors that were set before.
  // The chips keep saying the factor in use (1x), so nothing is stretched without being shown.
  let rtPrev = null;
  const realTime = () => loop.slow === 1 && tloop.slow === 1 && shot.slow0 === 1;
  const showRt = () => later("toy-chip-rt", () => $("toy-chip-rt").setAttribute("aria-pressed", String(realTime())));
  $("toy-chip-rt").addEventListener("click", () => {
    if (realTime()) {
      const p = rtPrev || [SLOW_FACTORS[0], TRIG_SLOW0, 1 / DEFAULT_SLOWMO];
      loop.setSlow(p[0]);
      tloop.setSlow(p[1]);
      shot.slow0 = p[2];
      rtPrev = null;
    } else {
      rtPrev = [loop.slow, tloop.slow, shot.slow0];
      loop.setSlow(1);
      tloop.setSlow(1);
      shot.slow0 = 1;
    }
    shownTime = shownTTime = shownSTime = null;
    showRt();
  });
  // TOY-MIN (Gabriel 12-20 ~22:35, "this is a minimalistic interface. I want to be able to control sim speed, change bolt
  // wright, load a bolt, reset, and come back to timeline mode and that's it"): the one speed control the bar keeps
  $("toy-speed").addEventListener("change", () => {
    const v = $("toy-speed").value, f = Number(v);
    const p = v === "auto" ? [SLOW_FACTORS[0], TRIG_SLOW0, 1 / DEFAULT_SLOWMO] : [f, f, f];
    loop.setSlow(p[0]);
    tloop.setSlow(p[1]);
    shot.slow0 = p[2];
    rtPrev = null;
    shownTime = shownTTime = shownSTime = null;
    showRt();
  });
  $("toy-chip-stime").addEventListener("click", () => {
    const i = SHOT_SLOWS.indexOf(shot.slow0);
    shot.slow0 = SHOT_SLOWS[(i + 1) % SHOT_SLOWS.length];
    shownSTime = null;
  });
  $("toy-seam-mark").addEventListener("click", () => toggleNote("seam", NOTE_SEAM(shot.seam(shot.pack() || lastPack)), $("toy-seam-mark")));
  $("toy-end-mark").addEventListener("click", () => toggleNote("end", endMark ? NOTE_END(endMark.dry, endMark.P) : "", $("toy-end-mark")));
  const outOfWay = () => core.state.parts.latch.cocked || core.state.parts.lever.x <= clearDeg(shot.loaded ? shot.packs.get(shot.loaded.key) : { dry: true });
  const off = () => !!fired && shot.released(); // the string is off the nut (not while a break waits for its pack)
  let lastFired = null; // the last break (its marker keeps explaining it after the run)
  let lastPack = null;
  $("toy-chip-time").addEventListener("click", () => {
    const i = SLOW_FACTORS.indexOf(loop.slow);
    loop.setSlow(SLOW_FACTORS[(i + 1) % SLOW_FACTORS.length]);
    shownTime = null;
  });

  const gauge = new Gauge(api.host, { capN: P.tau_max / P.grip_m, handK_N_per_mm: lpack.manifest.constants.hand_K_N_per_mm, qsSrc });
  const tgauge = new TriggerGauge(api.host, { K: TT.K, rMm, breakDeg: TT.breakDeg, band, src: `toy pack part=trigger, latch_contact ${tpack.manifest.sim_versions?.latch_contact || ""} ${tpack.manifest.play_model} at ${Flat} N` });

  // ---------------------------------------------------------------- TOY-ACC: the assumption markers and the accuracy card
  const asCtx = () => ({ handK: lpack.manifest.constants.hand_K_N_per_mm, handLimit: lpack.manifest.constants.hand_limit_N,
    fingerMax: tpack.manifest.finger?.max_N, bandLo: band.lo.toFixed(2), bandHi: band.hi.toFixed(2), mu_ns: band.mu_ns, mu_st: band.mu_st,
    chain: LEVER_CHAIN.join(", "), chainNote: LEVER_CHAIN_NOTE });
  const AS_EL = { "toy-as-hand": "hand", "toy-as-unloaded": "unloaded", "toy-as-chain": "lever_chain", "toy-as-band": "friction_band", "toy-as-latch": "latch_rule" };
  for (const [id, k] of Object.entries(AS_EL)) $(id).addEventListener("click", () => toggleNote(`as-${k}`, ASSUME[k].note(asCtx()), $(id)));
  function assumeState() {
    const lt = core.state.parts.latch, tp = tcore.state.parts.trigger;
    return { leverHeld: !!core.state.parts.lever.held && !fired, trigHeld: !!tp.held, holder: lt.holder, latch: lt.cocked ? "cocked" : lt.latch,
      latchMarks, stopShown: !$("toy-chip-stop").hidden, trigState: lastTrig ? lastTrig.state : null, fired: off(),
      blocked: false, dryEnd: !!(endMark && endMark.dry), feOn: !!(api.liveFe && api.feOn && api.feOn()),
      hudEff: !!lastHud && !!document.getElementById("toy-eff-mark") }; // the HUD shows a shot's rows (and its efficiency)
  }
  let asShown = null;
  // the markers of the state: written only when the set changes (no DOM write on a tick that changes nothing)
  function syncAssume() {
    const st = assumeState();
    const on = activeAssumptions(st);
    const want = { "toy-as-hand": on.has("hand"), "toy-as-unloaded": on.has("unloaded"), "toy-as-chain": on.has("lever_chain"),
      "toy-as-band": on.has("friction_band"), "toy-as-latch": on.has("latch_rule") && !(latchMarks && latchMarks.length) };
    const trigHand = st.trigHeld && !st.leverHeld;
    const sig = `${Object.values(want).join()}|${trigHand}|${st.fired}|${st.blocked}|${st.dryEnd}`;
    if (sig === asShown) return on;
    asShown = sig;
    for (const [id, v] of Object.entries(want)) if ($(id).hidden === v) $(id).hidden = !v;
    // the existing markers carry an assumption only while it is the one they explain
    $("toy-shot-mark").dataset.assume = st.fired && !st.blocked ? "release_replay" : ""; // after the run the marker stays, the replay is over
    $("toy-end-mark").dataset.assume = st.dryEnd ? "dry_settle" : "";
    const anchor = trigHand ? $("toy-chip-trig") : $("toy-chip-lever"); // the hand's marker next to the part it holds
    if ($("toy-as-hand").previousElementSibling !== anchor) anchor.after($("toy-as-hand"));
    return on;
  }
  const acc = $("toy-acc"), accChip = $("toy-chip-acc");
  let accHtml = "";
  function accState() {
    const lt = core.state.parts.latch, tp = tcore.state.parts.trigger, p = core.state.parts.lever;
    const P0 = shot.pack();
    return { holder: lt.holder, xR: pl ? pl.xR : null, theta: p.x, latch: lt.latch, latchT: lt.t, phi: tp.x, trigLatched: !!tp.latched && !tp.broken,
      fired: off(), replay_ms: fired ? fired.tReplay_ms : null, replayEnd_ms: RR().end, shot_ms: shot.run ? shot.run.t * 1e3 : null,
      shotEnd_ms: P0 ? P0.tEnd_s * 1e3 : null, dry: !!shot.run?.dry };
  }
  function accModels() {
    const P0 = shot.pack();
    return cardModels({ packs: { cocking: pack, lever: lpack, latch: latchPack, trigger: tpack, shot: fired && P0 ? P0.pack : null },
      audit: (sim) => auditState(S.contract, sim), st: accState(), active: [...activeAssumptions(assumeState())] });
  }
  function accLive() {
    const tp = tcore.state.parts.trigger, lt = core.state.parts.latch;
    return { ledger: toy.ledger(), tledger: { W_hand: tp.W_hand, E_fric: tp.E_fric, E_stop: tp.E_stop, E_stored: tp.E_stored, created: trigCreated(TT, tp) },
      perf: { meanMs: perf.meanMs, substeps: perf.meanMs === null ? null : Number($("toy-chip-phys").dataset.substeps ?? NaN) },
      state: fired ? (shot.run ? `after the break, shot ${shot.run.phase}` : "after the break") : `string: ${lt.holder}, latch: ${lt.cocked ? "cocked" : lt.latch}, lever ${core.state.parts.lever.x.toFixed(1)}°, trigger ${tp.x.toFixed(2)}°` };
  }
  function renderAcc(force = false) {
    if (acc.hidden) return;
    const html = cardHtml(accModels(), accLive());
    if (!force && html === accHtml) return;
    accHtml = html;
    acc.innerHTML = html;
  }
  function setAcc(open) {
    acc.hidden = !open;
    accChip.setAttribute("aria-expanded", String(open));
    if (open) renderAcc(true);
  }
  accChip.addEventListener("click", () => setAcc(acc.hidden));
  const onAccKey = (e) => {
    if (e.key !== "Escape" || acc.hidden) return;
    setAcc(false); // Escape closes the card first (before the lever is let go: wireKeys listens after this)
    e.stopImmediatePropagation();
    e.preventDefault();
  };
  const onAccDown = (e) => {
    if (!acc.hidden && !acc.contains(e.target) && !accChip.contains(e.target)) setAcc(false);
  };
  window.addEventListener("keydown", onAccKey, true);
  document.addEventListener("pointerdown", onAccDown, true);

  // PX2V.toy.readouts(): every number Play shows now, by where it is shown. Each entry: region, id (the element), key,
  // value, unit, text (the number as written on screen), provenance, basis, source. Written where the number is written
  // (RO) or read from the same object the region was drawn from.
  const RO = new Map();
  const ro = (region, id, key, value, unit, text, provenance, basis, source) => ({ region, id, key, value, unit, text, provenance, basis, source });
  const SETTING = "your choice: a display setting of Play's clock, not a bow quantity";
  function readouts() {
    const out = [];
    const vis = (id) => {
      const e = $(id);
      return e && !e.hidden;
    };
    for (const [id, list] of RO) if (vis(id)) out.push(...list);
    const lv = lpack.manifest.lever_model_version;
    if (vis("toy-chip-phys") && $("toy-chip-phys").dataset.ms) {
      const ms = Number($("toy-chip-phys").dataset.ms);
      out.push(ro("strip", "toy-chip-phys", "physics_ms_per_frame", ms, "ms/frame", ms.toFixed(2), "device timing", "measured on this device by the page (mean over the last second): a property of the browser, not of the bow", "performance.now() around Play's physics steps"));
    }
    if (vis("toy-chip-stop") && $("toy-chip-stop").dataset.J) {
      const J = Number($("toy-chip-stop").dataset.J);
      out.push(ro("strip", "toy-chip-stop", "stow_stop_arrival_J", J, "J", J >= 0.01 ? J.toFixed(2) : J.toExponential(1), "simulated", "reduced model (toy lever model): the kinetic energy at the stow stop", `toy lever model ${lv}`));
    }
    const fac = (id, key, f) => out.push(ro("strip", id, key, f, "", fmtScale(f).replace("×", ""), "assumed", SETTING, "Play's time chip"));
    fac("toy-chip-time", "lever_time_scale", Number(timeShown.lever));
    fac("toy-chip-ttime", "trigger_time_scale", Number(timeShown.trigger));
    fac("toy-chip-stime", "shot_time_scale", Number($("toy-chip-stime").dataset.factor ?? shot.slow0));
    if (shot.loaded) out.push(ro("strip", "toy-chip-bolt", "bolt_gr", shot.loaded.gr, "gr", String(shot.loaded.gr), "assumed", "your choice: the bolt on the rail (an input of the shot sim)", "Play's bolt control"));
    const gr = Number($("toy-bolt-gr").value);
    out.push(ro("strip", "toy-bolt-out", "bolt_choice_gr", gr, "gr", String(gr), "assumed", "your choice: the bolt weight to load (an input of the shot sim)", "Play's bolt slider"));
    out.push(ro("strip", "toy-chip-ea", "string_EA_kN", sel.ea, "kN", String(sel.ea), "assumed", "string EA, an input of the shot sim", "Play's EA chip (the build's EA options)"));
    if (vis("toy-chip-shot") && fired && !fired.record.blocked && shot.run && !shot.run.dry && /\d/.test($("toy-chip-shot").textContent)) out.push(ro("strip", "toy-chip-shot", "shot_bolt_gr", shot.run.bolt, "gr", String(shot.run.bolt), "assumed", "the bolt of the running shot (an input of the shot sim)", "toy pack part=shot"));
    // the lever's gauge
    const gs = gauge.shown;
    if (gs && gs.onHooks) {
      out.push(ro("gauge", "toy-g-now", "hand_now_N", gs.F, "N", gs.F.toFixed(1), "simulated", "reduced model: the virtual hand's force (assumed hand, live lever model)", `toy lever model ${lv}`));
      out.push(ro("gauge", "toy-g-qs", "hand_qs_pull_N", gs.qsPull, "N", gs.qsPull.toFixed(1), "simulated", "table: carriage_statics pulling sense, quasi-static", qsSrc));
      out.push(ro("gauge", "toy-g-qs", "hand_qs_return_N", gs.qsReturn, "N", gs.qsReturn.toFixed(1), "simulated", "table: carriage_statics returning sense, quasi-static", qsSrc));
    }
    out.push(ro("gauge", "toy-g-lim", "hand_limit_N", gauge.limitN, "N", String(gauge.limitN), "assumed", "a requirement, not a bow quantity: the hand's force limit the gauge shows (LimitsSpec.hand_force_target, DESIGN_LOCK)", "gauge.js HAND_LIMIT_N"));
    // the trigger's gauge
    const ts = tgauge.shown;
    if (ts) {
      out.push(ro("tgauge", "toy-t-now", "finger_now_N", ts.F, "N", ts.F.toFixed(1), "simulated", "reduced model: the virtual finger's force (assumed finger, live trigger model)", "toy trigger model (trigger pack)"));
      if (ts.spring) out.push(ro("tgauge", "toy-t-qs", "finger_spring_N", ts.springN, "N", ts.springN.toFixed(1), "simulated", "table: the trigger spring alone (latch_contact's constant spring torque)", "trigger pack spring_finger_N"));
      else {
        out.push(ro("tgauge", "toy-t-qs", "finger_qs_pull_N", ts.qsPull, "N", ts.qsPull.toFixed(1), "simulated", "table: latch_contact statics, pulling sense", tgauge.src));
        out.push(ro("tgauge", "toy-t-qs", "finger_qs_return_N", ts.qsReturn, "N", ts.qsReturn.toFixed(1), "simulated", "table: latch_contact statics, returning sense", tgauge.src));
      }
      out.push(ro("tgauge", "toy-t-ang", "trigger_angle_deg", ts.x, "deg", ts.x.toFixed(2), "simulated", "reduced model (toy trigger model, live)", "toy trigger model (trigger pack)"));
    }
    out.push(ro("tgauge", "toy-t-lim", "pull_min_N", MIN_N, "N", String(MIN_N), "assumed", "a requirement, not a bow quantity: the trigger pull's minimum (0_rules_and_sources row 1, Gabriel 12-21)", "trigger_gauge.js MIN_N"));
    out.push(ro("tgauge", "toy-t-lim", "pull_target_N", TARGET_N, "N", String(TARGET_N), "assumed", "a requirement, not a bow quantity: the trigger pull's target (0_rules_and_sources row 1, Gabriel 12-21)", "trigger_gauge.js TARGET_N"));
    out.push(ro("tgauge", "toy-t-lim", "pull_cap_N", CAP_N, "N", String(CAP_N), "assumed", "a requirement, not a bow quantity: the trigger pull's cap (0_rules_and_sources row 2, a guideline)", "trigger_gauge.js CAP_N"));
    out.push(ro("tgauge", "toy-t-band", "band_lo_deg", band.lo, "deg", band.lo.toFixed(2), "assumed", "where the returning finger force crosses zero: latch_contact statics with friction assumed", tgauge.src));
    out.push(ro("tgauge", "toy-t-band", "band_hi_deg", band.hi, "deg", band.hi.toFixed(2), "assumed", "the break: latch_contact statics with friction assumed", tgauge.src));
    // the HUD (the shot's rows, as last rendered) and the build's checks under it
    if (lastHud) {
      for (const [k, rw] of Object.entries(lastHud.rows || {})) {
        for (const part of ["now", "peak"]) {
          const o = rw[part];
          if (!o || o.absent) continue;
          out.push(ro("hud", `hud-${k}-${part}`, `${k}.${part}`, o.shown ?? o.value ?? null, o.shownUnit ?? o.unit ?? "", o.text, o.provenance, o.basis, o.source || o.from || ""));
          if (part === "peak" && o.atText && rw.peakTag) out.push(ro("hud", `hud-${k}-at`, `${k}.peak_t`, o.at?.value ?? null, "ms", o.atText, o.provenance, o.basis, `${o.source || ""} (${o.at?.from || "time of the peak"})`));
        }
      }
      const c = checksSummary(S.run?.checks);
      for (const [k, v] of Object.entries(c)) if (typeof v === "number" && (k !== "other" || v)) out.push(ro("hud", "hud-checks", `checks.${k}`, v, "", String(v), "simulated", "the build's checks of its run (counted)", "the build's run (S.run.checks)"));
    }
    // the effort legend (Play's live block) and the FE legend (Play's live FE scales): their value cells
    if (S.effortOn && S.effort?.E && S.effort.live) {
      for (const part of S.effort.E.parts) {
        const e = S.effort.partEntry(part, 0);
        if (typeof e?.u === "number") out.push(ro("effort", `effort-${part}`, `effort.${part}`, e.u, "u", fmtU(e.u), "simulated", `effort row ${e.row}: u = k |load|^n / allowable, from the loads Play holds (toy/loads.js)${e.marked ? ", marked ≈" : ""}`, "the build's effort rows (answer) on Play's live load vector"));
      }
    }
    if (S.feStressOn && S.feStress?.live && S.feStress.catalog) {
      for (const f of S.feStress.catalog.fields || []) {
        const st = S.feStress.state[f.part];
        const u = st?.kind === "fe" ? st.uLive : f.governing_peak?.twin_u;
        if (typeof u === "number") out.push(ro("fe", `fe-${f.id}`, `fe.${f.part}`, u, "u", fmtU(u), "simulated", st?.kind === "fe" ? `FE field ${f.load_case} scaled by Play's live load${LEVER_CHAIN.includes(f.part) ? " (lever chain: size true, direction not)" : ""}` : "the field's governing peak (catalogue)", `FE field ${f.id}`));
      }
    }
    return out;
  }

  // ---------------------------------------------------------------- the live sample into the Animator
  api.useLive(live.payload);
  // TOY-LOADS: Play's effort block from here on (empty until the first drawn frame evaluates it: grey, never the timeline's)
  if (api.liveEffort) api.liveEffort({ live: true, samples: [{}], sample_rows: [{}], peaks: {}, peak_rows: {}, governing: null });
  let pl = null;
  let safeMm = 0; // TOY-SAFE: how far toward Safe the cross-bolt is drawn
  let drawn = null; // what is on screen: nothing is re-placed or redrawn while the lever stands still
  // Gabriel 12-21 (toy looks alive): a lever that slams into the stow stop is DRAWN bouncing off it, 2-3 shrinking
  // rebounds over ~0.25 s, sized by the impact speed (none for a slow close). Display only: the model's state, every
  // force, load, FE colour, chip and readout stay the stop's clamp; only the lever, midarm and carriage poses drawn
  // are offset (no allocation unless bouncing). Restitution and timings are tuned by eye, not physics.
  const BOUNCE = { on: true, e: 0.5, T0: 0.12, degPerRadS: 0.45, maxDeg: 4, minW: 0.8 };
  let bT = -1, bAmp = 0; // time since the hit (s, display clock; -1: none) and the first rebound's height (deg)
  function bounceOff() {
    if (bT < 0) return 0;
    let t = bT, T = BOUNCE.T0, h = bAmp;
    while (t > T) {
      t -= T;
      T *= BOUNCE.e;
      h *= BOUNCE.e * BOUNCE.e;
      if (h < 0.03) return 0;
    }
    const u = t / T;
    return 4 * h * u * (1 - u);
  }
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
  let shud = null, lastHud = null; // TOY-SHOT: the shot's HUD rows of the last drawn frame (hud.js layout), written at the tick
  // TOY-TRIG: the trigger's screen point (the centre of its meshes' bounding box), relative to the host
  const trigScreen = () => {
    const r = tgrab.rect();
    if (!r) return null;
    const hr = api.host.getBoundingClientRect();
    return [r.x1 - hr.left, (r.y0 + r.y1) / 2 - hr.top];
  };
  // PLAY-FIRST-PULL-SMOOTH: a frame of the running loop that has already worked FRAME_ROOM_MS leaves the read-out tick (at
  // most TICK_HOLD frames) and the 2D windows (one frame) to the next one. The same writes and drawings, a frame later; a
  // frame driven from outside (tests, renderNow) does everything at once.
  const FRAME_ROOM_MS = 24, TICK_HOLD = 3;
  let frameT0 = null, tickHeld = 0, windowsHeld = false; // frameT0: the start of the running loop's frame, else null
  const frameFull = () => frameT0 !== null && performance.now() - frameT0 > FRAME_ROOM_MS;
  function windows() {
    if (!windowsHeld && frameFull()) {
      windowsHeld = true;
      return;
    }
    windowsHeld = false;
    api.liveWindows?.();
  }
  function hudTick(now, force) {
    if (!force && now - lastTick < 100) return false;
    if (!force && !pending.size && !hud) return false;
    if (!force && frameFull() && (windowsHeld || tickHeld < TICK_HOLD)) {
      tickHeld++;
      return false;
    }
    tickHeld = 0;
    lastTick = now;
    ticks++;
    if (hud) {
      const gs = gripScreen();
      gauge.place(hud.held ? gs : null); // Gabriel 12-21: the hand-force window only while the lever is grabbed
      if (hint.shown) hint.place(gs, api.host);
      gauge.update(gaugeV, now, true);
      setText("toy-chip-lever", `lever ${hud.theta.toFixed(1)}° · ${hud.held ? "hand" : "free"}`);
      RO.set("toy-chip-lever", [ro("strip", "toy-chip-lever", "lever_angle_deg", hud.theta, "deg", hud.theta.toFixed(1), "simulated", `reduced model (toy lever model, live; ${hud.held ? "held by the virtual hand" : "free"})`, `toy lever model ${lpack.manifest.lever_model_version}`)]);
      setText("toy-chip-holder", `string: ${hud.holder === "hooks+nut" ? "hooks + nut" : hud.holder}`);
      setText("toy-chip-latch", `latch: ${hud.latch}`);
      $("toy-chip-latch").dataset.state = hud.latch;
      latchMarks = hud.marks;
      $("toy-latch-mark").hidden = hud.marks.length === 0;
      const sfN = live.sample.scalars.string_force_N;
      setText("toy-chip-bow", sfN ? `string ${sfN.value.toFixed(1)} N` : `string: free (Tp ${live.sample.scalars.Tp_N?.value?.toFixed(1) ?? "–"} N per half)`);
      const bo = sfN || live.sample.scalars.Tp_N;
      RO.set("toy-chip-bow", bo && typeof bo.value === "number" ? [ro("strip", "toy-chip-bow", sfN ? "string_force_N" : "Tp_N", bo.value, "N", bo.value.toFixed(1), bo.provenance, bo.basis, bo.source)] : []);
      hud = null;
    }
    if (shud) {
      const el = document.getElementById("hud-body");
      if (el) {
        renderHud(el, { ...shud, checks: checksSummary(S.run?.checks), n_checks: (S.run?.checks || []).length });
        const tag = el.querySelector('tr[data-hud="efficiency"] td.tag');
        if (tag) {
          const mk = document.createElement("button");
          mk.type = "button";
          mk.className = "toy-why toy-mark";
          mk.id = "toy-eff-mark";
          mk.dataset.assume = "bal03"; // TOY-ACC
          mk.title = "how far to trust the efficiency";
          mk.textContent = "≈";
          mk.addEventListener("click", () => toggleNote("eff", NOTE_EFF(shot.pack() || lastPack), mk));
          tag.append(" ", mk);
        }
      }
      lastHud = shud;
      shud = null;
    }
    if (thud) {
      // Gabriel 12-21: the finger-force window only while the trigger is grabbed
      tgauge.place(thud.show && tcore.state.parts.trigger.held ? trigScreen() : null);
      if (thud.show) tgauge.update(thud.g);
      setText("toy-chip-trig", `trigger ${thud.g.x.toFixed(2)}° · ${thud.g.state}`);
      RO.set("toy-chip-trig", [ro("strip", "toy-chip-trig", "trigger_angle_deg", thud.g.x, "deg", thud.g.x.toFixed(2), "simulated", "reduced model (toy trigger model, live)", "toy trigger model (trigger pack)")]);
      thud = null;
    }
    for (const fn of pending.values()) fn();
    pending.clear();
    if (sayKind) placeSay();
    syncAssume(); // TOY-ACC
    renderAcc();
    return true;
  }

  function render(alpha = 1, force = true, now = 0, inFrame = false, talpha = 1) {
    const p = core.state.parts.lever, q = core.prev.parts.lever;
    const theta = q.x + (p.x - q.x) * alpha; // drawn: between the last two states
    // Gabriel 12-21: the drawn rebound off the stow stop (display only); with a bolt on, not into it
    const bo = p.held || fired ? 0 : Math.min(bounceOff(), shot.loaded ? Math.max(0, boltDeg - theta) : Infinity);
    const lq = core.state.parts.latch;
    const tp = tcore.state.parts.trigger, tq = tcore.prev.parts.trigger;
    const phi = tq.x + (tp.x - tq.x) * talpha; // the trigger drawn between its last two states
    const tRep = fired ? fired.tReplay_ms : -1;
    const sr = shot.run;
    feel(); // TOY-POLISH: the haptic tick at the catch (the latch's events since the last frame)
    const sig = `${theta}|${bo}|${p.held}|${p.tau}|${lq.t}|${lq.dir}|${lq.holder}|${lq.latch}|${lq.trig}|${lq.cocked}|${phi}|${tp.held}|${tp.tau}|${tp.latched}|${tRep}|${sr ? `${sr.phase}|${sr.t}|${sr.w}` : "-"}|${shot.loaded?.key}|${slide?.t}|${safeMm}|${tp.safe}|${!!postShot}|${refused?.kind}|${handle?.sig()}|${!!(api.liveFe && api.feOn && api.feOn())}|${!!(api.liveEffort && api.effortOn && api.effortOn())}`; // TOY-ACC: FE or effort switched on with the lever still redraws (loads, markers)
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
      const shotDraws = fired && shot.run && (shot.run.phase === "run" || shot.run.phase === "settle") && shot.pack();
      if (shotDraws) {
        // the shot draws the bow below
      } else if (holder === "nut") {
        live.setBowHeld(latchedTs, "the nut holds the string: the build's latched state, as the timeline's stow segment holds it");
        gaugeV.why = "string on the nut";
        gaugeV.note = NOTE_NUT;
      } else if (onHooks) {
        sampleRow(hooksT, pl.xR, row);
        if (holder === "hooks+nut") share = (view.F_carriage_N ?? 0) / row[hooksT.cols.string_force_N.off];
        if (holder === "hooks+nut") {
          // shared by the teeth and the nut: forces at the draw where draw_force's Tp equals the hand-over's Tp, the
          // bow's pose from its own solve there (without one: that draw's)
          if (hbBow) sampleRow(hb, LP.rs + lt.t, hbBow.row);
          live.setBow(sampleRow(hooksT, xAtTp(handover(LP, lt.t).Tp), row2), hbBow);
        } else live.setBow(row);
        if (lt.dec) { // PLAY-DECOCK: the nut takes view.F_nut_N of the string, the hooks the rest
          const Fs = row[hooksT.cols.string_force_N.off];
          view.F_carriage_N = Fs - view.F_nut_N;
          share = Fs > 0 ? view.F_carriage_N / Fs : 1;
        }
      } else live.setBow(null);
      const F = p.tau / P.grip_m; // the hand now (the state, not interpolated: a force has no in-between)
      gaugeV.F = F;
      gaugeV.onHooks = onHooks;
      gaugeV.qsPull = onHooks ? row[hooksT.cols.pull_hand_N.off] * share : 0;
      gaugeV.qsReturn = onHooks ? row[hooksT.cols.return_hand_N.off] * share : 0;
      live.setHand({ F, gripMm, qsPull: gaugeV.qsPull, qsReturn: gaugeV.qsReturn, qsSrc: share === 1 ? qsSrc : `${qsSrc} x the ${lt.dec ? "hooks' share while the string is let down" : "hand-over's carriage share"} (statics linear in the load)`, onHooks });
      live.setLatch(view, { holder: holder === "nut" ? "nut" : holder === "brace" ? "brace" : "carriage", hoPhase: lt.dec ? (holder === "hooks" ? (view.F_nut_N > 0 ? "carriage+nut" : "carriage") : null) : lt.searIn ? (holder === "hooks" ? "carriage" : holder === "hooks+nut" ? "carriage+nut" : "nut") : null, tmm: lt.t,
        ...(lt.dec ? { src: DECOCK_SRC, hoSrc: DECOCK_SRC } : {}) });
      // TOY-SHOT: from the break on (shot running or settling) the bow, string and bolt are the replay's
      shotNow = fired ? shot.write(live) : null;
      if (shotNow) {
        const P = shot.pack();
        shud = shotHudData(P, shotNow.r, shotNow.b, shotNow.t, dryPeak);
      }
      thud = trigLive(phi, tp, view);
      const Sp = shotNow && shot.pack();
      arrows.set(live, { holder, phi, latched: lt.searIn && !fired && (phi === 0 || lastTrig.latched), carriage_x: pl.carriage.origin_B[0],
        shot: shotNow ? { r: shotNow.r, b: shotNow.b, dry: Sp.dry, src: Sp.src, settle: shot.run.phase === "settle" } : null });
      const effOn = !!(api.liveEffort && api.effortOn()), feOn = !!(api.liveFe && api.feOn());
      if (effOn || feOn) liveLoads(p, lt, holder, onHooks, share, phi, tp, view, effOn, feOn);
    });
    lastView = view;
    if (bo > 0) {
      // the bounce drawn: the three linkage parts' poses at the offset angle (the sample's numbers stay the clamp's)
      const pd = linkage.place(theta + bo), ps = live.sample.poses;
      for (const id of ["lever", "midarm", "carriage"]) {
        const o = ps[id].origin_B, d = pd[id].origin_B;
        o[0] = d[0];
        o[1] = d[1];
        o[2] = d[2];
        ps[id].angle_deg = pd[id].angle_deg;
      }
      live.placeCushions(); // PLAY-CUSHIONS: the cushions ride the drawn carriage
    }
    if (lt.dec && shot.loaded) shot.unload(); // PLAY-DECOCK: no bolt rides the string down
    placeBoltMesh();
    placeSafetyBolt(S, safeMm);
    syncLoad();
    syncSafe();
    // TOY-PERF: the fast path (only what moved is placed, the bow only when it changed) and, in the frame loop, the
    // render in this same frame; a forced redraw after something else changed the scene takes the full update
    api.applyLive(live.payload, fullNext ? null : { fast: true, now: inFrame && !queueDraw, windowsLater: true });
    fullNext = false;
    // Gabriel 12-20 showcase: after the break the latch part keeps its cocked record (the sample is left as it wrote
    // it), so the chip followed that and still read "cocked"; once fired it says so
    hud = { theta, held: p.held, holder, latch: off() ? "fired (uncocked)" : lt.cocked ? "cocked" : lt.dec && holder === "hooks" ? "letting down" : lt.latch, marks: view.marks };
    prof.time("toy.hud", () => hudTick(now, force));
    windows();
  }

  // TOY-TRIG: the trigger into the live sample (poses, finger force) and its read-out. Untouched at rest with nothing
  // fired, the sample is left exactly as the latch wrote it (the cocked state stays the timeline's).
  function trigLive(phi, tp, view) {
    const Fnow = tp.tau / TT.r_m; // the finger now (the state, not interpolated: a force has no in-between)
    const lat = tp.latched && !tp.broken;
    const ld = lat ? trigLoads(TT, phi, Flat, "pull") : null;
    const lr = lat ? trigLoads(TT, phi, Flat, "return") : null;
    // a trigger resting on the open sear's roller (uncocked, after the shot: Gabriel 12-20) has no finger on it: no finger
    // gauge or arrow there (the gauge would also cover the lever's grip at rest)
    const active = tp.held || (phi > 0 && !tp.pushed) || !!fired;
    // the floor reaches the trigger's state at the next frame (an event); the sear drawn now may already have moved on
    // (the replay's sear opens fast): the drawn trigger is held at the floor of the sear drawn with it
    const onFloor = (sd) => Math.max(phi, rollFloorDeg(TT, sd) ?? -Infinity);
    if (off()) {
      const r = replayAt(RR(), fired.tReplay_ms);
      const sd = fired.latchAt.sear_deg - r.sear_open;
      setTriggerPoses(live, { nut_deg: fired.latchAt.nut_deg + r.nut_open, sear_deg: sd, trigger_deg: onFloor(sd), pushed: tp.pushed }, "replay");
    } else if (postShot && core.state.parts.latch.holder === "brace") setTriggerPoses(live, { nut_deg: postShot.nut_deg, sear_deg: postShot.sear_deg, trigger_deg: onFloor(postShot.sear_deg), pushed: tp.pushed }, "replay");
    else if (lat && phi > 0) setTriggerPoses(live, trigPose(TT, phi), "creep");
    else if (tp.latched && phi > 0) {
      // PLAY-SHOT-START: past the break with nothing fired: nut and sear held at the break while the shot loads, then
      // back with the trigger
      const at = trigPose(TT, fired ? fired.record.phi_deg : Math.min(phi, TT.breakDeg));
      setTriggerPoses(live, { nut_deg: at.nut_deg, sear_deg: at.sear_deg, trigger_deg: phi }, "creep");
    }
    else if (!lat && phi > 0) {
      const sp = live.sample.poses?.sear, lt = core.state.parts.latch;
      setTriggerPoses(live, { trigger_deg: !lt.searIn && sp && typeof sp.angle_deg === "number" ? onFloor(-sp.angle_deg) : phi, pushed: tp.pushed }, "spring");
    }
    if (active) setFinger(live, { F: Fnow, rMm, qs: ld ? ld.finger_N : null, latched: lat, phiDeg: phi });
    else clearFinger(live);
    const vel = tp.w;
    const state = tp.pushed ? "pushed by the sear roller" : off() ? (tp.held ? "finger · after the break" : "free · after the break") : tp.held ? (tp.safe && tp.phi >= TT.x_safe ? "finger · stopped by the safety" : "finger") : phi === 0 ? "rest" : vel === 0 ? "held by friction" : vel < 0 ? "coming back" : "free";
    lastTrig = { phi, F: Fnow, loads: ld, loadsReturn: lr, latched: lat, broken: tp.broken, state };
    return { show: active, g: { F: Fnow, latched: tp.latched, broken: tp.broken, qsPull: ld ? ld.finger_N : null, qsReturn: lr ? lr.finger_N : null, springN: TT.springN, x: phi, state } };
  }
  let lastTrig = null;

  // ---------------------------------------------------------------- TOY-LOADS: the effort rows, live
  const LV = new LoadVector();
  const peaks = new LivePeaks();
  const W = latchWindow(latchedTs) ?? LP.near; // latch_contact's travel window (loads.js latchWindow)
  const onRow = (r) => r.point_result === "shot_dynamics";
  let lastEff = null;
  // the bow's loads at one record of the shot's run
  function putShot(V, r, b, src) {
    V.put("Tp_N", r.Tp_N, `${src}: Tp`).put("Ts_N", r.Ts_N, `${src}: Ts`);
    V.put("axle_N", r.pin_N, `${src}: the cam on its axle pin (pin_N)`).put("clamp_N", r.clamp_N, `${src}: the tip on the limb (clamp_N)`);
    return V.put("limb_strain_pct", b.limb_strain_pct, `${src}: bow table on beta`, { basis: b.past_brace_held ? "held" : "derived" });
  }
  function liveLoads(p, lt, holder, onHooks, share, phi, tp, view, effOn = true, feOn = false) {
    const E = S.payload.effort;
    const V = LV.clear();
    const sr = shot.run;
    const shotClock = off();
    const leverFree = !p.held;
    let regime;
    if (shotClock) {
      const Pk = shot.pack();
      if (shotNow && Pk && (sr.phase === "run" || !Pk.dry)) {
        regime = sr.phase === "run" ? "shot running" : "shot's last record (display settle to rest)";
        putShot(V, shotNow.r, shotNow.b, `toy pack part=shot (${Pk.src})`);
      } else regime = "dry fire's end: display blend to rest";
    } else if (holder === "brace") {
      regime = "string at brace";
      V.fromSample(base, BOW_LOADS);
    } else if (holder === "nut") {
      regime = "nut holds the string";
      V.fromSample(latchedTs, [...BOW_LOADS, "nut_string_N"]);
      const lat = tp.latched && !tp.broken;
      if (lat && phi === 0 && tp.w === 0 && !tp.held) V.fromSample(latchedTs, ["N_ns_N", "N_st_N"]); // at rest: latch_contact's own
      else if (lat) {
        const still = tp.w === 0, sense = tp.w > 0 ? "pull" : "return";
        const ld = still ? trigLoadsStill(TT, phi, Flat) : trigLoads(TT, phi, Flat, sense);
        const o = { mark: still ? MARK_STATIC_FRICTION : null };
        const how = (s) => (still ? `the larger of the pull and return senses (${s})` : `${sense} sense`);
        V.put("N_ns_N", ld.N_ns, `toy pack part=trigger_loads at ${phi.toFixed(3)} deg, ${how(ld.sense_ns)} (latch_contact statics)`, o);
        V.put("N_st_N", ld.N_st, `toy pack part=trigger at ${phi.toFixed(3)} deg, ${how(ld.sense_st)} (latch_contact statics)`, o);
      }
    } else if (onHooks) {
      regime = `${holder === "hooks" ? "string on the hooks" : "hand-over (hooks + nut)"}, lever ${leverFree ? "free" : "held"}`;
      const mark = leverFree ? MARK_FLIGHT : null;
      putBowRow(V, hooksT, holder === "hooks+nut" ? row2 : row, `toy pack part=cocking at the ${holder === "hooks+nut" ? "hand-over's Tp" : "rear-pin x"}`, mark);
      if (lt.dec) {
        V.put("hook_N", view.F_carriage_N, "toy pack parts cocking and decock: the string less the nut's share", { mark });
        V.put("nut_string_N", view.F_nut_N, "toy pack part=decock: what the string needs to turn the nut", { mark });
      } else if (holder === "hooks") V.put("hook_N", row[hooksT.cols.string_force_N.off], "toy pack part=cocking: string on the hooks", { mark });
      else {
        V.put("hook_N", view.F_carriage_N, "toy pack part=latch: STR-HAND split, carriage share");
        V.put("nut_string_N", view.F_nut_N, "toy pack part=latch: STR-HAND split, nut share");
      }
      if (!leverFree) {
        V.put("hand_N", p.tau / P.grip_m, "toy lever model: hand torque / grip radius (the hand spring, live)");
        const qp = row[hooksT.cols.pull_hand_N.off] * share, qr = row[hooksT.cols.return_hand_N.off] * share;
        const F = p.tau / P.grip_m;
        const sense = p.v > 0 ? "pull" : p.v < 0 ? "return" : F >= 0.5 * (qp + qr) ? "pull" : "return";
        const c = (k) => row[hooksT.cols[`${sense}_${k}`].off] * share;
        const src = `toy pack part=cocking: carriage_statics ${sense} sense${share !== 1 ? " x the carriage's share" : ""}`;
        V.put("midarm_N", c("C_N"), src, { mark: MARK_HELD }).put("slot_front_N", c("N1_N"), src, { mark: MARK_HELD }).put("slot_rear_N", c("N2_N"), src, { mark: MARK_HELD });
      }
    } else regime = "no load";
    const st = playState({ holder, t: lt.t, W, searIn: lt.searIn, fired: shotClock, blocked: false, shotRunning: shotClock, dry: sr?.dry, trigHeld: tp.held, trigDeg: phi });
    if (feOn) liveFe(st, V.L, holder, shotClock, sr);
    if (!effOn) return;
    const res = evaluate(E, V.L, rowsOn(st));
    const what = `${regime}${shotClock && shotNow ? `, t ${(shotNow.t * 1e3).toFixed(3)} ms` : `, lever ${core.state.parts.lever.x.toFixed(2)} deg, trigger ${phi.toFixed(3)} deg`}`;
    peaks.keep(res, { kind: "play", what });
    if (shotClock && shot.pack()) {
      const Pk = shot.pack();
      const pt = shotPointLoads(Pk.pack.headline.row, shotNow ? shotNow.t * 1e3 : 0, `toy pack part=shot (${Pk.src})`);
      if (Object.keys(pt).length) peaks.keep(evaluate(E, pt, (r) => onRow(r) && !(sr?.dry && r.bolt_only)), { kind: "play", what: `shot_dynamics run maxima (${Pk.src})`, sim: "shot_dynamics" });
    }
    lastEff = { state: st, regime, loads: V.L, block: liveBlock(res, peaks, st) };
    later("toy-effort", () => api.liveEffort(lastEff.block));
  }

  // ---------------------------------------------------------------- TOY-FE: the FE colours, live
  // The loads Play holds (the same load vector as the effort rows) and the contact state -> the one-sample payload the FE
  // view's phase rules read (fe_live.js feSample: field group, limb state, rear-stop state) and the scales entry of
  // every FE field (fe_live.js liveScales, the server's load-to-uniform maths). Drawn by the same FEStressView.paint.
  const fullDrawX = pack.manifest.lever.full_draw_xR_B;
  const zR = pack.manifest.lever.zR_mm;
  let lastFe = null;
  const feOpts = { dry: false, peakSup: null, peakMv: null };
  feOpts.peakSup = (sum, w) => {
    const fd = api.feView()?.shownData(sum);
    return fd?.basis && fd.basis.K === w.length ? supPeak(fd.basis, fd.flags, w) : null;
  };
  feOpts.peakMv = (sum, pins) => {
    const fd = api.feView()?.shownData(sum);
    return fd?.moving?._cand ? mvPeak(fd.moving, fd.flags, sum.scaling, pins, mvLines, mvU) : null; // never built here
  };
  // Gabriel 12-21 ("the very first time the carriage hits the string, the whole twin freezes for 10 sec", and again that
  // night): the live peak of a moving record needs its candidate vertices, 3 to 4 s of work per record, two records (the
  // mid and the outer plates). While Play is up with FE colours on, toy/fe_cand.js builds them for each loaded record, in
  // catalogue order, off the main thread or in slices of a few ms; until then the peak shows as being prepared.
  const cand = new CandidateBuilder({ mvLines, mvU, onReady: () => (drawn = null) }); // redrawn: a held lever shows it too
  const warmMv = () => {
    const fe = api.feView();
    if (!fe?.catalog || !(api.feOn && api.feOn())) return; // (the timer stops when Play is left)
    const list = [];
    for (const sum of fe.catalog.fields) {
      if (sum.scaling?.mode !== "moving") continue;
      const fd = fe.shownData(sum);
      if (fd?.moving?.tex) list.push({ mv: fd.moving, flags: fd.flags, scaling: sum.scaling });
    }
    cand.want(list);
  };
  let mvTimer = 0; // started once Play is up (end of enterPlay)
  // Weak point's cycle in Play (fe_stress.js weakMax): the page's timeline up to the shot (cocking and latch: the same for
  // every bolt) and then the run Play shows, or would shoot now (the loaded bolt's; no bolt: the dry fire's), at the
  // instants where its loads peak (built when Weak point first asks for it). Until that run's pack is here: the page's timeline, its own shot included.
  const weakCycs = new Map(); // run key -> its cycle, kept while the pack, the timeline and its scales stay
  function weakCycle(fe) {
    const key = shot.run?.key || shot.loaded?.key || keyOf(null, sel.ea);
    const Pk = shot.packs.get(key) || null, tl = S.payload, tlScales = fe.scales;
    const had = weakCycs.get(key);
    if (had && had.Pk === Pk && had.tl === tl && had.tlScales === tlScales) return had;
    const pre = [], runs = [];
    tl.samples.forEach((s, i) => { if (!Pk || typeof s.scalars?.time_s?.value !== "number") pre.push(i); });
    if (Pk) {
      const src = `toy pack part=shot (${Pk.src})`, ts = [...Pk.R.T];
      for (const q of Pk.R.cols) for (const k of q.knots) ts.push(k[0]);
      const all = ts.sort((a, b) => a - b).map((t) => {
        const r = replayShot(Pk.R, t);
        return { t, L: putShot(new LoadVector(), r, bowAt(Pk.pack, r.beta_mm, t), src).L };
      });
      const st = playState({ holder: "nut", t: null, W, searIn: false, fired: true, blocked: false, shotRunning: true, dry: Pk.dry, trigHeld: false, trigDeg: 0 });
      for (const i of peakInstants(all.map(({ L }) => Object.fromEntries(Object.entries(L).map(([k, v]) => [k, v.value]))))) {
        const { t, L } = all[i];
        const s = feSample(st, { limbStrain: L.limb_strain_pct?.value ?? null, dry: Pk.dry, holder: timelineHolder(st.holder) }).samples[0];
        runs.push({ t, L, s });
      }
    }
    const opts = { ...feOpts, dry: !!Pk?.dry };
    const cyc = {
      Pk, tl, tlScales,
      payload: { build: tl.build, shot: Pk ? { mode: Pk.dry ? "dry_fire" : "shot" } : tl.shot, samples: [...pre.map((i) => tl.samples[i]), ...runs.map((q) => q.s)] },
      at: (i) => (i < pre.length ? `at the timeline's sample ${pre[i]}` : `${(runs[i - pre.length].t * 1e3).toFixed(2)} ms after the release`),
      // one part's fields at those samples: the server's entries, then Play's own for the run (as liveFe's)
      scalesOf: (list) => ({
        fields: Object.fromEntries(list.map((f) => {
          const e = tlScales?.fields?.[f.id];
          return [f.id, { peak: e?.peak, samples: [...pre.map((i) => e?.samples?.[i]), ...runs.map((q) => liveScales({ fields: [f] }, q.s, q.L, opts).fields[f.id].samples[0])] }];
        })),
      }),
    };
    weakCycs.set(key, cyc);
    return cyc;
  }
  const CHAIN_CH = ["hook_N", "midarm_N", "hand_N", "slot_front_N", "slot_rear_N"]; // fe_fields.CARRIAGE_CHANNELS
  const chainAcc = (sum) => (LEVER_CHAIN.includes(sum.part_dir) ? { level: "approximate", note: LEVER_CHAIN_NOTE } : null);
  function liveFe(st, L, holder, isFired, sr) {
    const fe = api.feView();
    if (!fe?.catalog) return;
    const dry = isFired ? !!sr?.dry : !shot.loaded;
    const lsv = L.limb_strain_pct ? L.limb_strain_pct.value : null;
    const rearStop = holder === "hooks" && !!pl && pl.xR < fullDrawX; // the carriage past full draw (over-travel)
    const payload = feSample(st, { limbStrain: lsv, rearStop, dry, holder: timelineHolder(st.holder) });
    const s = payload.samples[0];
    // what the moving plate fields read: the carriage position, and while the hand holds the lever on the hooks the
    // statics' slot normals, midarm force and hand (MARK_HELD stand-ins) for the slot and lever-pivot pins
    s.poses = { carriage: { origin_B: [pl ? pl.xR : 0, 0, zR] } };
    s.forces = [];
    if (pl && L.midarm_N && L.slot_front_N && L.slot_rear_N && L.hand_N) {
      const dx = pl.J[0] - pl.q[0], dz = pl.J[1] - pl.q[1], n = Math.hypot(dx, dz);
      Object.assign(s.scalars, { carriage_N1_N: { value: L.slot_front_N.value }, carriage_N2_N: { value: L.slot_rear_N.value },
        carriage_lever_angle_deg: { value: pl.theta }, carriage_hand_N: { value: L.hand_N.value } });
      s.forces.push({ id: "midarm_on_carriage", value_N: L.midarm_N.value, point_B: [pl.q[0], 0, pl.q[1]], direction_B: [dx / n, 0, dz / n] });
    }
    feOpts.dry = dry;
    const scales = liveScales(fe.catalog, s, L, feOpts);
    for (const f of fe.catalog.fields) {
      if (f.scaling?.mode !== "moving") continue;
      const e = scales.fields[f.id].samples[0];
      if (!e.pins?.length || e.u_peak_live !== null) continue;
      const ne = peakPending(e, !!fe.shownData(f)?.moving);
      scales.fields[f.id] = { samples: [ne], peak: ne };
    }
    // Play's own words where its models, not a range gap of the sims, give no load on the carriage chain
    if (s.string_holder === "carriage") {
      for (const f of fe.catalog.fields) {
        const e = scales.fields[f.id].samples[0];
        const mv = f.scaling?.mode === "moving" && !(e.pins && e.pins.length) && e.status === "no_load";
        if (mv || (e.no_data && CHAIN_CH.includes(f.scaling?.channel))) {
          const ne = noDataEntry(f.scaling?.ref_load_N ?? null, "no data: Play's lever model gives no midarm, slot, pivot or hand force here (the lever let go: its 1-DOF model has none) - part shown without FE colour");
          scales.fields[f.id] = { samples: [ne], peak: ne };
        }
      }
    }
    lastFe = { state: st, payload, scales, get cycle() { return weakCycle(fe); }, stateExtra: (sum) => ({ liveAccuracy: chainAcc(sum) }) }; // fe_stress.js spreads it into the part's state
    api.liveFe(lastFe);
    later("toy-fe", () => api.liveFe(lastFe, true));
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
  // TOY-SHOT: a test's scripted frames may queue the GPU draw (the page's coalesced draw: one render when the test's call
  // returns) instead of rendering each frame in place. Measured 12-18 on the headless software renderer with the PC at
  // 100 % CPU: single draws of an unchanged scene (273 calls, 267k triangles, the same 24 buffer updates every frame, no
  // new program or texture) blocked 1 to 144 s inside drawElements, hundreds of scripted frames per call. Everything a
  // test reads (sample, HUD, state, scene placement) is computed before the draw; the page's own clock never sets it.
  let queueDraw = false;
  let shownTime = "time 1×";
  let shownTTime = null;
  let shownSTime = null;
  let evSeen = 0;
  const perf = { sum: 0, n: 0, max: 0, shownAt: 0, last: 0, meanMs: null, substeps: 0 };
  const timeShown = { lever: 1, trigger: 1 }; // TOY-ACC: the factors the time chips show (readouts)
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
        const w = Math.abs(e[3]); // the speed it hit with (rad/s): Gabriel 12-21's drawn bounce
        if (BOUNCE.on && w >= BOUNCE.minW) {
          bAmp = Math.min(BOUNCE.maxDeg, BOUNCE.degPerRadS * w);
          bT = 0;
        }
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
    if (!fired && will !== lat) tcore.push({ kind: "load", part: "trigger", latched: lat, ...(lat && tp.broken ? { rearm: true } : {}) });
    // PLAY-SHOT-START: a break that shot nothing left the string on the nut: the trigger back at rest (or, held by the
    // finger, below where friction could hold it) can shoot again
    if (!fired && lat && will && tp.broken && (tp.x <= 0 || (tp.held && tp.x < band.lo)) && !tcore.queue.some((e) => e.kind === "load")) tcore.push({ kind: "load", part: "trigger", latched: true, rearm: true });
    const held = tp.x > 0 && !tp.pushed ? tp.x : null; // a trigger the sear's roller holds back is not held by the hand
    if (!fired && !lat && held !== trigSynced) {
      trigSynced = held;
      core.push({ kind: "trigger", part: "latch", value: held, broken: !!tp.broken });
    }
  }
  // PLAY-DECOCK: the energy since the last start point. The bow's energy cocked is draw_force's own (the pack's stored_J),
  // what comes out is the lever's tables': the residual is what the two disagree by, plus the steps' rounding
  function decock() {
    if (!PD) return null;
    const lv = core.state.parts.lever, lt = core.state.parts.latch;
    const start = core.log.findLast((e) => e.kind === "reset")?.name;
    const start_J = start === "cocked" ? LP.decM.stored_J : start === "half_draw" ? leverPotential(P, presets.half_draw.th) : 0;
    const now_J = energyNow({ ...leverSets, free: P }, heldE, lv, lt);
    const L = { start_J, W_hand_J: lv.W_hand, friction_J: lv.E_fric, nut_J: lt.W_nut, drop_J: lt.E_drop, stops_J: lv.E_stop + lv.E_bow + lv.E_pick, step_loss_J: lv.E_num, now_J };
    L.residual_J = start_J + lv.W_hand - lv.E_fric - lt.W_nut - lt.E_drop - L.stops_J - lv.E_num - now_J;
    return { dec: lt.dec, atRest: lt.dec && lt.decRest, stored_J: LP.decM.stored_J, ledger: L, hang: LP.decM.hang, by_mu: LP.decM.by_mu, mu: LP.decM.mu };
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
        blocked: outOfWay() ? null : BLOCKED,
        replay: { model: "TRIG-STOPS release_model (separate model)", slow: REPLAY_SLOW },
      };
      // TOY-SHOT: the shot of the loaded bolt (its pack fetched when it was loaded), the dry fire with none, or nothing
      // with the carriage in the string's path (no model)
      dropRefused();
      const run = shot.start(!!record.blocked, sel.ea);
      record.shot = run.phase === "blocked" ? { started: false, why: "no model: the carriage is in the string's path" }
        : { started: true, key: run.key, bolt_gr: run.bolt, dry: run.dry, pack_ready: run.phase === "run", slow: shot.slow0 };
      tcore.happened.push(record);
      const brk = { step: e[4], record, latchAt: { nut_deg: at.nut_deg, sear_deg: at.sear_deg }, tReplay_ms: 0 };
      lastFired = brk;
      if (record.blocked) {
        refused = { ...brk, kind: "blocked" }; // nothing fired: the lever goes on, held or free
        say("blocked");
      } else {
        fired = brk;
        if (run.phase === "wait") say("wait");
      }
      if (!replaying) haptic.tick("break", e[4]); // TOY-POLISH
      postShot = null;
      endMark = null;
      $("toy-end-mark").hidden = true;
      if (fired && lv.held) core.push({ kind: "release", part: "lever" }); // the lever is frozen from here (not stepped)
      later("toy-chip-shot", () => {
        const c = $("toy-chip-shot");
        c.textContent = record.blocked ? "break (blocked: carriage in the string path) · no shot: no model" : `break · shot: ${run.dry ? "dry fire" : `${run.bolt} gr`}, replayed`;
        c.hidden = false;
        $("toy-shot-mark").hidden = false;
        $("toy-chip-dry").hidden = !(run.dry && !record.blocked);
        $("toy-seam-mark").hidden = !!record.blocked;
      });
    }
  }
  // PLAY-SHOT-START: the wait for the shot's pack ended without a shot (kind failed | late), or the lever was grabbed
  // during it (kind null), or the pack came and its string would meet the carriage (blocked).
  // Nothing was fired: the string is still on the nut, the lever answers again
  function endWait(kind) {
    const brk = fired, why = { failed: `the shot could not be loaded (${shot.run.why})`, late: "the server was still computing it", blocked: "no model: the carriage is in the string's path" }[kind] || "the lever was taken before the shot had loaded";
    Object.assign(brk.record.shot, { started: false, why });
    fired = null;
    if (kind) refused = { ...brk, kind };
    else shot.end();
    say(kind);
    later("toy-chip-shot", () => {
      $("toy-chip-shot").textContent = `break · no shot: ${why}`;
      $("toy-chip-dry").hidden = true;
      $("toy-seam-mark").hidden = true;
    });
    if (shot.loaded && (shot.loaded.gr !== sel.gr || shot.loaded.ea !== sel.ea)) loadBolt(); // chosen during the wait
    loadShown = null;
    drawn = null;
  }
  function dropRefused() {
    if (refused) {
      refused = null;
      shot.end();
      loadShown = null;
      drawn = null;
    }
    say(null);
  }
  let wasAsleep = true; // the lever's loop was asleep on the last frame (doFrame's forced tick on falling asleep)
  // Gabriel 12-20 (the sear roller clipped the trigger): with the string off the nut the sear's roller holds the trigger
  // at or above the pack's roll_limit at the sear's angle: during the release replay (its sear), after the shot (where
  // the replay left it) and until the sear catches again (the sear the latch writes: open while uncocked, closing as it
  // catches). The timeline's own poses agree: uncocked and after the shot its trigger stands at 15.3-15.5 deg, held back
  // by the open sear. A "floor" event to the trigger's core when it changes (the event log replays it)
  function setRollFloor() {
    const lt = core.state.parts.latch, ps = live.sample.poses?.sear;
    // the sear caught (searIn: in front of the nut, through the hand-over and latched) holds no floor: the trigger is
    // free of the roller there (and on the latched tables once the nut holds the string)
    const sd = off() ? fired.latchAt.sear_deg - replayAt(RR(), fired.tReplay_ms).sear_open
      : !lt.searIn && ps && typeof ps.angle_deg === "number" ? -ps.angle_deg : null;
    const f = sd === null ? null : rollFloorDeg(TT, sd);
    const v = f === null ? null : f * TDEG;
    // against the part's own floor (a reset clears it), once per change (not again while one is queued)
    if ((tcore.state.parts.trigger.floor ?? null) !== v && !tcore.queue.some((e) => e.kind === "floor")) tcore.push({ kind: "floor", part: "trigger", value: v });
  }
  function doFrame(dt, now) {
    const t0 = performance.now();
    syncTrigger();
    setRollFloor();
    syncBolt();
    syncNut();
    let r = null, tr = null; // the lever's loop (frozen after the break) and the trigger's, timed as one stage
    prof.time("toy.physics", () => {
      r = fired ? { n: 0, alpha: 1 } : loop.frame(dt);
      tr = tloop.frame(dt);
    });
    if (tr.n > 0) checkBreak();
    if (slide && (fired || (slide.t += Math.min(MAX_FRAME_S, Math.max(0, dt))) >= SLIDE_S)) slide = null;
    let done = false;
    if (fired && shot.run.phase === "wait" && shot.packs.has(shot.run.key) && !outOfWay()) { // now its string's reach is known
      fired.record.blocked = BLOCKED;
      shot.start(true);
      endWait("blocked");
    }
    if (fired) {
      const waited = shot.run.phase === "wait", ph = shot.frame(Math.max(0, dt)); // the frame's whole time (shot_play.js FRAME_MAX_S)
      done = ph === "done";
      if (ph === "failed" || ph === "late") endWait(ph);
      else if (waited && ph !== "wait") say(null);
    }
    // the nut and sear's release replay on the shot's clock (both start at the break, or when the pack arrives)
    if (off()) fired.tReplay_ms = Math.min(RR().end, Math.max(fired.tReplay_ms, shot.run.t * 1e3));
    if (refused) {
      const lt = core.state.parts.latch;
      if (lt.holder !== "nut" || (refused.kind === "blocked" && outOfWay())) dropRefused(); // the reason is gone
    }
    if (done) finishShot();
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
    if (bT >= 0) bT = p.held || fired ? -1 : bT + Math.min(MAX_FRAME_S, Math.max(0, dt)) * sc; // the bounce on Play's lever clock
    const tt = `time ${fmtScale(loop.capped ? loop.realScale : sc)}${loop.capped ? " (slowed: frame cap)" : sc < 1 ? " · slow motion" : ""}`;
    if (tt !== shownTime) {
      shownTime = tt;
      const f0 = loop.capped ? loop.realScale : sc;
      later("toy-chip-time", () => {
        $("toy-chip-time").textContent = tt;
        timeShown.lever = f0;
      });
    }
    const tp = tcore.state.parts.trigger;
    const tsc = tp.held || tloop.sleeping ? tloop.scale : tloop.slow;
    const ttt = `trigger time ${fmtScale(tloop.capped ? tloop.realScale : tsc)}${tloop.capped ? " (slowed: frame cap)" : tsc < 1 ? " · slow motion" : ""}`;
    if (ttt !== shownTTime) {
      shownTTime = ttt;
      const f1 = tloop.capped ? tloop.realScale : tsc;
      later("toy-chip-ttime", () => {
        $("toy-chip-ttime").textContent = ttt;
        timeShown.trigger = f1;
      });
    }
    const sf = shot.run && shot.run.phase === "run" ? shot.factor() : shot.slow0;
    const st = `launch time ${fmtScale(sf)}${shot.run && shot.run.phase === "run" && sf < 1 ? " · slow motion" : shot.run && shot.run.phase === "wait" ? " · computing" : ""}`;
    if (st !== shownSTime) {
      shownSTime = st;
      showRt();
      later("toy-chip-stime", () => {
        $("toy-chip-stime").textContent = st;
        $("toy-chip-stime").dataset.factor = String(sf);
      });
    }
    showEvents();
    slideSafe(dt);
    handle?.step(Math.max(0, dt)); // TOY-HANDLE
    render(r.alpha, false, now, true, tr.alpha);
    if (!lastDrew) prof.time("toy.hud", () => hudTick(now, false)); // chips waiting for the tick while nothing moves
    if (!lastDrew && windowsHeld) windows(); // left by the frame before
    // The frame the lever's loop falls asleep (e.g. it just hit the stop): chips still waiting (the stop chip that
    // showEvents queued) are written now, in one forced tick, not left for a 10 Hz tick that a stopped loop may
    // never reach. The write stays inside hudTick (TOY-PERF: no DOM writes outside the tick).
    const asleep = !!loop.sleeping;
    if (asleep && !wasAsleep && pending.size) prof.time("toy.hud", () => hudTick(now, true));
    wasAsleep = asleep;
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
    const r = api.setLiteRender ? api.setLiteRender(lite.on) : null; // (leave() turns it off with Play)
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
    frameT0 = performance.now();
    try {
      doFrame(dt, now);
    } finally {
      slices.pageFrame(performance.now() - frameT0);
      frameT0 = null;
    }
  }
  const onHidden = () => { // a tab in the background draws nothing: that time is not the shot's, nor a slow frame's
    lastT = null;
    lite.slowSince = null;
  };
  document.addEventListener("visibilitychange", onHidden);

  // ---------------------------------------------------------------- input
  // TOY-ACC rework (Gabriel 12-20 ~17:20, "you can't touch the lever to reload after shooting"): once the bolt has left
  // (the shot past BAL-03's end: the ring-down, or the settle to rest) the lever can be grabbed again; the grab ends
  // the replay there (finishShot: rest, uncocked) and cocks from rest. Before that the lever stays frozen (TOY-TRIG).
  const shotSkippable = () => {
    const r = fired && shot.run, P = r && shot.pack();
    return !!r && !!P && (r.phase === "settle" || (r.phase === "run" && r.t * 1e3 >= P.endBal03_ms));
  };
  // the lever is locked only while a shot runs and its bolt has not left; a grab ends what is left of the run, or the
  // wait for a pack (nothing fired). False: locked
  const freeLever = () => {
    if (!fired) return true;
    if (!off()) endWait(null);
    else if (shotSkippable()) finishShot();
    else return false;
    return true;
  };
  const leverNodes = () => (off() && !shotSkippable() ? [] : (S.anim?.rigid?.lever?.nodes || []).map((p) => p.node)); // TOY-TRIG: frozen after the break
  leverNodes.meshes = () => (S.anim?.rigid?.lever?.nodes || []).map((p) => p.mesh);
  const grab = wireGrab({
    host: api.host, canvas: api.canvas, camera: api.camera, controls: api.controls, pickAt: api.pickAt, leverNodes, linkage,
    // TOY-POLISH: a press on the trigger, or in its own hit area, is the trigger's (the lever's pad never takes it)
    isOther: (node, x, y) => (!!node && tgrab.isTrigger(node)) || !!handle?.isGrip(node) || tgrab.hits(x, y),
    onGrab: () => {
      hint.seen(); // TOY-POLISH: the first grab ends the first-use hint for good
      freeLever(); // TOY-ACC rework: the ring-down cut short, the bow at rest
      postShot = null; // TOY-SHOT: from the next cocking on the latch model places the nut and sear again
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
    onHover: (on, node) => (api.canvas.style.cursor = on === "grabbing" ? "grabbing" : on || handle?.isGrip(node) ? "grab" : ""),
  });

  // TOY-TRIG: the trigger's grab (precision drag: rest to the break spans PRECISION_PX)
  const triggerNodes = () => (S.anim?.rigid?.trigger?.nodes || []).map((p) => p.node);
  triggerNodes.meshes = () => (S.anim?.rigid?.trigger?.nodes || []).map((p) => p.mesh);
  const tgrab = wireTriggerGrab({
    host: api.host, canvas: api.canvas, camera: api.camera, controls: api.controls, pickAt: api.pickAt, triggerNodes,
    degPerPx: () => TT.breakDeg / PRECISION_PX,
    onGrab: () => {
      hint.seen();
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
    onHover: (on) => (api.canvas.style.cursor = on === "grabbing" ? "grabbing" : on ? "grab" : ""),
  });

  // TOY-HANDLE: the folding handle by its grip (after the lever and the trigger: a press they take is theirs)
  handle = makeHandle({
    anim: S.anim, rule: S.foldRule, host: api.host, canvas: api.canvas, camera: api.camera, controls: api.controls, pickAt: api.pickAt,
    armDeg: () => -core.state.parts.lever.x,
    onGrab: () => hint.seen(),
    onHover: (on) => (api.canvas.style.cursor = on === "grabbing" ? "grabbing" : on ? "grab" : ""),
    onChange: () => later("toy-handle-mark", () => {
      $("toy-handle-mark").hidden = !handle.touched();
      if (!handle.touched() && note.dataset.what === "handle" && !note.hidden) toggleNote("handle", "", $("toy-handle-mark"));
    }),
  });

  function leave() {
    cancelAnimationFrame(raf);
    clearInterval(mvTimer); // the moving-record warm-up (first-contact freeze, 12-21)
    cand.close();
    window.removeEventListener("keydown", onAccKey, true); // TOY-ACC
    document.removeEventListener("pointerdown", onAccDown, true);
    unkeys(); // TOY-POLISH: the timeline's keys work again
    hint.remove();
    sayEl.remove();
    document.removeEventListener("visibilitychange", onHidden);
    grab.unwire();
    tgrab.unwire();
    handle?.unwire();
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
    if (api.liveEffort) api.liveEffort(null); // TOY-LOADS: the timeline's effort block again
    if (api.liveFe) api.liveFe(null); // TOY-FE: the timeline's FE scales again
    if (lite.on && api.setLiteRender) api.setLiteRender(false); // PLAY-EDGES: light drawing is Play's, as its only switch is
    shot.dropWaiting(); // no request goes out after Play
    if (S.shot?.bolt) {
      S.shot.buildBolt(); // TOY-SHOT: the timeline's own bolt design again (Play may have drawn another)
      if (S.shot.bolt) S.shot.bolt.group.visible = false;
    }
    api.setU(u0); // the timeline at the u it had
    if (api.afterLeave) api.afterLeave(); // TOY-POLISH: and playing again if it was
    document.body.dataset.play = "0";
    const p = new URLSearchParams(location.search);
    if (p.has("play")) {
      p.delete("play");
      history.replaceState(null, "", `${location.pathname}?${p}`);
    }
    toy.on = false;
  }
  const doReset = (name) => {
    grab.cancel(); // PLAY-EDGES: a reset with the mouse on the lever or the trigger lets go of it, as Escape does
    tgrab.cancel();
    handle?.reset();
    lastStart = name; // TOY-POLISH: the start point a link carries
    peaks.reset(); // TOY-LOADS: the peak since reset
    live.payload.resetGen = (live.payload.resetGen || 0) + 1; // TOY-2D: the 2D plots' trails start again
    const ready = name === "ready"; // TOY-SHOT: cocked, stowed, the chosen bolt loaded
    if (ready) name = "cocked";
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
    dropRefused();
    trigSynced = null;
    // TOY-SHOT: the run, its markers and the post-shot poses cleared; the loaded bolt follows the preset
    shot.end();
    postShot = null;
    endMark = null;
    shotNow = null;
    slide = null;
    clearShotSample();
    shot.unload();
    $("toy-chip-dry").hidden = true;
    $("toy-seam-mark").hidden = true;
    $("toy-end-mark").hidden = true;
    if (["seam", "end", "eff"].includes(note.dataset.what)) {
      note.hidden = true;
      note.innerHTML = "";
      note.dataset.what = "";
    }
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
    hapSeen = 0;
    evSeen = 0;
    bT = -1;
    loop.acc = 0;
    loop.scale = 1;
    $("toy-chip-stop").hidden = true;
    $("toy-stop-mark").hidden = true;
    $("toy-latch-mark").hidden = true;
    loadShown = null;
    safeRefused = null;
    safeMm = 0;
    if (note.dataset.what === "safe" && !note.hidden) toggleNote("safe", "", $("toy-safe-mark"));
    render();
    if (ready) toggleLoad();
  };
  $("toy-leave").addEventListener("click", () => leave());
  $("toy-reset").addEventListener("click", () => doReset("rest"));
  $("toy-half").addEventListener("click", () => doReset("half_draw"));
  $("toy-cocked").addEventListener("click", () => doReset("cocked"));
  $("toy-ready").addEventListener("click", () => doReset("ready"));

  // ---------------------------------------------------------------- TOY-SHOT: the bolt and the end of a run
  // The timeline's rule (px2_twin/core/bolt_carriage.py, from the toy pack part=bolt_rail): a bolt on the rail only while the
  // string is latched and the carriage at the lever's position is clear of the bolt.
  function loadRule() {
    const lt = core.state.parts.latch;
    const xR = linkage.place(core.state.parts.lever.x).xR;
    const clr = clearanceAt(xR);
    const latched = lt.holder === "nut";
    return { ok: !fired && latched && clr !== null && clr >= 0, latched, xR, clr, boltDeg, lo: linkage.lo, fired: !!fired, theta: core.state.parts.lever.x };
  }
  // TOY-SAFE: the cross-bolt. The real one goes in only with its pocket in front of it: the pack's window holds the
  // trigger's rest and its angle now, and the sear is in (open, its roller holds the trigger back). The stop is the trigger
  // model's; the switch and the drawn slide are all there is here. Reset draws it on Fire, as the CAD does.
  const SF = tpack.manifest.safety ?? null;
  const SAFE_MM = SF?.slide_mm ?? 0;
  function safeWhy() {
    const rest = tpack.manifest.rest_deg;
    if (TT.x_safe === null) return "none";
    if (fired) return "shot";
    if (!core.state.parts.latch.searIn) return "open";
    if (rest < SF.window_deg[0] || rest > SF.window_deg[1]) return "rest";
    return tcore.state.parts.trigger.phi > TT.x_safe ? "pulled" : null;
  }
  let safeRefused = null, safeShown = null;
  const safeNote = () => (safeRefused ? SAFE_WHY[safeRefused](SF, tcore.state.parts.trigger.x) : NOTE_SAFE(SF, TT.breakDeg));
  function setSafe(on) {
    safeRefused = on ? safeWhy() : null;
    if (!safeRefused) {
      tcore.push({ kind: "safe", part: "trigger", on: !!on });
      tcore.step(1); // now, not at the next frame: the switch and the stop go together
      tloop.acc -= tcore.h;
      checkBreak();
    }
    const showing = !note.hidden && note.dataset.what === "safe";
    drawn = null;
    render(); // the marker shows or goes
    if (safeRefused || showing) {
      if (showing) toggleNote("safe", "", $("toy-safe-mark"));
      if (safeRefused) toggleNote("safe", safeNote(), $("toy-safe-mark"));
    }
    return tcore.state.parts.trigger.safe;
  }
  function syncSafe() {
    const on = tcore.state.parts.trigger.safe;
    if (safeRefused && (on || safeWhy() !== safeRefused)) { // the reason is gone, and its note with it
      safeRefused = null;
      if (!note.hidden && note.dataset.what === "safe") toggleNote("safe", "", $("toy-safe-mark"));
    }
    const sig = `${on}|${safeRefused}`;
    if (sig === safeShown) return;
    safeShown = sig;
    $("toy-safe").setAttribute("aria-checked", String(on));
    $("toy-safe").textContent = `Safety: ${on ? "Safe" : "Fire"}`;
    $("toy-safe-mark").hidden = !on && !safeRefused;
    $("toy-safe-mark").textContent = safeRefused ? "?" : "≈";
  }
  // the drawn slide: toward where the switch is, SAFE_SLIDE_S for the whole of it, on the wall clock
  function slideSafe(dt) {
    const to = tcore.state.parts.trigger.safe ? SAFE_MM : 0;
    if (safeMm !== to) {
      const d = (SAFE_MM * Math.max(0, dt)) / SAFE_SLIDE_S;
      safeMm = safeMm < to ? Math.min(to, safeMm + d) : Math.max(to, safeMm - d);
    }
  }

  // BOLT-CARRIAGE: the bolt on the rail is the lever's rear limit (an event to the lever's core, so a replay has it too), and
  // the line that says so while the hand pulls against it
  function syncBolt() {
    if (fired) return; // the lever is frozen
    const want = shot.loaded ? boltDeg * DEG : null, lv = core.state.parts.lever;
    let will = lv.bolt ?? null;
    for (const e of core.queue) if (e.kind === "bolt") will = e.value;
    if (will !== want) core.push({ kind: "bolt", part: "lever", value: want });
    const pulls = want !== null && lv.held && lv.target > want + 0.2 * DEG;
    if (pulls && (!sayKind || sayKind === "nut")) say("bolt");
    else if (!pulls && sayKind === "bolt") say(null);
  }

  // TWIN-TRUTH-FIX: after a shot or a let-down the real nut stays where it stopped, and the string is crushed if it is less
  // than about 28 deg open at the next pull (docs/trigger_hw/nut_start.py). The bench card's first line, until the lever is
  // taken again. Play's own nut is drawn open: the step is the hand's, Play does not wait for it
  function syncNut() {
    const lt = core.state.parts.latch;
    const show = !!(postShot || (lt.dec && lt.decRest)) && !fired && !lt.searIn && !core.state.parts.lever.held;
    if (show && !sayKind) say("nut");
    else if (!show && sayKind === "nut") say(null);
  }

  let loadShown = null;
  function syncLoad() {
    const L = loadRule();
    // the dry fire's pack, fetched once the string is latched, so a break with no bolt does not fetch at the break
    // (a failed one is asked again at the break, not on every draw; a bolt's when it is loaded)
    if (L.latched && !fired && !shot.failed.has(keyOf(null, sel.ea))) shot.want(null, sel.ea);
    const loaded = !!shot.loaded;
    const comp = loaded && shot.computing(shot.loaded.key);
    const ready = loaded && shot.packs.has(shot.loaded.key);
    const failed = loaded && shot.failed.has(shot.loaded.key);
    const sig = `${L.ok}|${loaded}|${comp}|${ready}|${failed}|${!!fired}|${loaded ? shot.loaded.key : ""}`;
    if (sig === loadShown) return;
    loadShown = sig;
    const btn = $("toy-load");
    btn.disabled = fired ? true : loaded ? false : !L.ok;
    btn.textContent = loaded && !fired ? "Unload bolt" : "Load bolt";
    btn.dataset.ok = String(L.ok);
    $("toy-load-mark").hidden = loaded || !!fired || L.ok;
    $("toy-slide-mark").hidden = !loaded || !!fired;
    if ($("toy-slide-mark").hidden && note.dataset.what === "slide") {
      note.hidden = true;
      note.dataset.what = "";
      $("toy-slide-mark").setAttribute("aria-expanded", "false");
    }
    const c = $("toy-chip-bolt");
    c.textContent = !loaded ? "bolt: none" : `bolt: ${shot.loaded.gr} gr${comp ? " · computing…" : ready ? "" : failed ? " · not loaded (asked again when you shoot)" : " · loading"}`;
    c.dataset.state = !loaded ? "none" : comp ? "computing" : ready ? "ready" : failed ? "failed" : "loading";
    c.classList.toggle("warn", comp);
    c.classList.toggle("computing", comp);
  }
  // settle: the weight or the EA is being changed: the server is asked once the changes stop (shot_play.js want)
  function loadBolt(settle = false) {
    if (refused && refused.kind !== "blocked") dropRefused(); // another shot is asked for
    const pr = shot.load(sel.gr, sel.ea, settle);
    if (pr) pr.then(() => (loadShown = null));
    loadShown = null;
    drawn = null;
    return pr;
  }
  // slideIn: the button's: the bolt slides in along the guide (a drawing: it is loaded at once, a shot can break
  // meanwhile); without it (the Ready start, scripts) it is put in place
  function toggleLoad(slideIn = false) {
    if (fired) return false;
    slide = null;
    if (shot.loaded) {
      if (refused && refused.kind !== "blocked") dropRefused();
      shot.unload();
    } else if (loadRule().ok) {
      loadBolt();
      if (slideIn) slide = { t: 0 };
    } else return false;
    loadShown = null;
    drawn = null;
    render();
    return true;
  }
  function selectBolt(gr) {
    sel.gr = Math.round(gr);
    $("toy-bolt-gr").value = String(sel.gr);
    $("toy-bolt-out").textContent = `${sel.gr} gr`;
    if (shot.loaded && !fired) loadBolt(true); // the bolt on the rail is the chosen one: its own run
    render();
  }
  function setEa(ea) {
    sel.ea = ea;
    $("toy-chip-ea").textContent = `EA ${ea} kN`;
    shot.want(null, ea, true);
    if (shot.loaded && !fired) loadBolt(true);
    render();
  }
  // the bolt mesh (the shot tray's drawing, shot.js placeBolt): on the rail at the latched string while loaded, then the
  // replay's bolt x; hidden with no bolt
  let boltShown = null;
  function placeBoltMesh() {
    const sm = S.shot;
    if (!sm || !shot.C) return;
    let gr = null, x = null;
    if (shotNow && shot.run && !shot.run.dry) {
      gr = shot.run.bolt;
      x = shotNow.g.bolt_x;
    } else if (shot.loaded && !off()) {
      gr = shot.loaded.gr;
      x = shot.latchedGeo ? shot.latchedGeo.bolt_x : shot.C.xLatched;
      if (slide) x += slideAhead(slide.t);
    }
    if (gr === null) {
      if (sm.bolt) sm.bolt.group.visible = false; // PLAY-EDGES: the timeline's too, shown again by an answer that landed late
      boltShown = null;
      return;
    }
    sm.buildBolt(gr);
    if (!sm.bolt) return;
    sm.placeBolt([x, 0, shot.C.zNock], { axis_B: [0, -1, 0], angle_deg: 0 });
    sm.bolt.group.visible = true;
    boltShown = { gr, x, design: sm.bolt.design?.id ?? null };
  }
  // the shot's scalars (and the bow's, which the next holder writes again from its own source); the sample's notes as
  // they were before the shot
  const SHOT_SCALARS = ["time_s", "s_mm", "beta_mm", "v_nock_mps", "cam_load_N", "pin_load_N", "clamp_load_N", "string_stretch_mm", "bow_PE_J", "v_bolt_mps", "bolt_x_B",
    "bolt_on_string", "bolt_gr", "Tp_N", "Ts_N", "cam_phi_deg", "limb_tip_deg", "limb_sigma_MPa", "limb_strain_pct"];
  const notes0 = live.sample.notes.slice();
  function clearShotSample() {
    const sc = live.sample.scalars;
    if (sc.time_s === undefined) return; // nothing of a shot in the sample
    for (const k of SHOT_SCALARS) delete sc[k];
    live.sample.notes = notes0.slice();
  }
  // the run is over and the bow drawn at rest: the state is `rest, uncocked` (the lever stowed, the latch open: the latch
  // model's rest; nut and sear where the release replay left them; the trigger untouched, live against its spring)
  function finishShot() {
    const run = shot.run, P = shot.pack();
    const rel = releaseOf(P), r = replayAt(rel, rel.end);
    postShot = { nut_deg: fired.latchAt.nut_deg + r.nut_open, sear_deg: fired.latchAt.sear_deg - r.sear_open };
    endMark = { dry: run.dry, P, key: run.key };
    lastPack = P;
    restDone.push({ key: run.key, dry: run.dry, t_end_ms: run.t * 1e3, step: core.state.step, tstep: tcore.state.step });
    core.push({ kind: "reset", name: "rest" }); // the bow at rest after the run: lever stowed, latch open
    core.step(1);
    lm().ev.length = 0;
    evSeen = 0;
    bT = -1;
    loop.acc = 0;
    loop.scale = 1;
    fired = null;
    shot.end();
    shot.unload();
    shotNow = null;
    clearShotSample();
    later("toy-chip-shot", () => {
      $("toy-chip-shot").textContent = "after the shot: rest, uncocked";
      $("toy-chip-dry").hidden = true;
      $("toy-seam-mark").hidden = true;
      $("toy-end-mark").hidden = false;
    });
    loadShown = null;
    drawn = null;
    fullNext = true;
  }

  // ---------------------------------------------------------------- TOY-POLISH: keys, hint, haptic, session, link
  const params = new URLSearchParams(location.search);
  const hint = new Hint(api.host);
  const haptic = new Haptic(typeof navigator === "undefined" ? null : navigator, hapticWanted(params));
  let hapSeen = 0; // core.happened entries already felt
  let replaying = false; // a replayed session is not felt again
  let lastStart = "rest";
  function feel() {
    const H = core.happened;
    if (hapSeen > H.length) hapSeen = H.length;
    for (; hapSeen < H.length; hapSeen++) if (H[hapSeen].kind === "latch_catch" && !replaying) haptic.tick("catch", H[hapSeen].step);
  }
  const unkeys = wireKeys({
    held: () => grab.dragging() || !!handle?.dragging() || tgrab.dragging() || core.state.parts.lever.held || tcore.state.parts.trigger.held,
    escape: () => {
      // a pointer drag lets go as a pointerup would (its last point taken); a part held without a pointer (the API) too
      if (grab.dragging()) grab.cancel();
      else if (core.state.parts.lever.held && !fired) {
        core.push({ kind: "release", part: "lever" });
        loop.released();
      }
      if (tgrab.dragging()) tgrab.cancel();
      else if (tcore.state.parts.trigger.held) {
        tcore.push({ kind: "release", part: "trigger" });
        tloop.released();
      }
      handle?.cancel();
      api.canvas.style.cursor = "";
    },
    reset: () => doReset("rest"),
  });
  // the settings a link carries (only polish_play.js LINK_KEYS are ever written)
  function settingsNow() {
    return {
      toystart: lastStart, toytime: denom(loop.slow), ttime: tloop.slow === TRIG_SLOW0 ? "auto" : denom(tloop.slow), stime: denom(shot.slow0),
      bolt: sel.gr, ea: sel.ea, haptic: haptic.on ? 1 : null,
    };
  }
  const link = () => playLink(location, api.build || "", settingsNow());
  function copyLink() {
    const u = link();
    const done = () => toolSay(`link copied: ${u}`);
    if (navigator.clipboard?.writeText) navigator.clipboard.writeText(u).then(done, () => toolSay(u));
    else toolSay(u);
    return u;
  }
  // the settings of a link (or ?toystart=... typed by hand), applied once at entry; anything not in its list is ignored
  function applyLinkSettings(q) {
    const f1 = factorFrom(q.get("toytime"), SLOW_FACTORS);
    if (f1) loop.setSlow(f1);
    const f2 = factorFrom(q.get("ttime"), TRIG_SLOWS, TRIG_SLOW0);
    if (f2) tloop.setSlow(f2);
    const f3 = factorFrom(q.get("stime"), [...SHOT_SLOWS, 1]); // TOY-ACC rework: stime=1 is real time (the toggle)
    if (f3) shot.slow0 = f3;
    const gr = Number(q.get("bolt"));
    if (q.has("bolt") && Number.isInteger(gr) && gr >= 100 && gr <= 600) selectBolt(gr);
    const ea = Number(q.get("ea"));
    if (q.has("ea") && eaOpts.includes(ea)) setEa(ea);
    const st = q.get("toystart");
    if (st && STARTS.includes(st)) doReset(st);
  }
  // the session: both cores' event lists, step counts and final states (numbers JSON cannot carry are tagged)
  function session() {
    const hs = handle?.save() ?? null; // TOY-HANDLE: written only when the hand placed it
    return {
      ...(hs ? { handle: hs } : {}),
      kind: SESSION_KIND, v: SESSION_V, build: api.build || null, start: lastStart, settings: settingsNow(),
      lever: { h: core.h, steps: core.state.step, events: core.log }, trigger: { h: tcore.h, steps: tcore.state.step, events: tcore.log },
      final: { lever: core.state, trigger: tcore.state },
    };
  }
  function saveSessionFile() {
    const text = encodeSession(session());
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type: "application/json" }));
    a.download = `px2_play_session_${api.build || "build"}_${core.state.step}.json`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    toolSay(`saved: ${core.log.length} + ${tcore.log.length} events`);
    return text;
  }
  // replay a session's event lists on fresh cores (the same models, the same substeps) and compare with its saved final
  // state, bit for bit (core.js firstDifference: null = identical). apply: the page then shows the replayed state.
  function replaySession(text, { apply = false } = {}) {
    const s = decodeSession(text);
    if (s.build && api.build && s.build !== api.build) throw new Error(`the session is of build ${s.build}, this page shows ${api.build}`);
    if (s.lever.h !== core.h || s.trigger.h !== tcore.h) throw new Error("the session's substeps are not this page's");
    const c = ToyCore.replay({ h: core.h, models: models(), events: s.lever.events, steps: s.lever.steps });
    const t = ToyCore.replay({ h: tcore.h, models: tmodels(), events: s.trigger.events, steps: s.trigger.steps });
    const res = { lever: firstDifference(c.state, s.final.lever), trigger: firstDifference(t.state, s.final.trigger), steps: { lever: c.state.step, trigger: t.state.step } };
    if (apply) adopt(c, t, s.start, s.handle);
    return res;
  }
  // the page takes the replayed cores' models, states and logs (a teleport, as a start point is)
  function adopt(c, t, start, hs = null) {
    replaying = true;
    try {
      doReset("rest");
      for (const [dst, src] of [[core, c], [tcore, t]]) {
        Object.assign(dst, { models: src.models, stepping: src.stepping, state: src.state, prev: src.prev, queue: src.queue, log: src.log, happened: src.happened });
      }
      lastStart = STARTS.includes(start) ? start : "rest";
      hapSeen = core.happened.length;
      evSeen = 0;
      bT = -1;
      { const tq = tcore.state.parts.trigger; trigSynced = tq.x > 0 && !tq.pushed ? tq.x : null; }
      // a session that ends after a break: the shot of its last break starts again from the break
      const ev = tm().ev;
      let lastBreak = -1;
      for (let i = 0; i < ev.length; i++) if (ev[i][0] === "break") lastBreak = i;
      tevSeen = tcore.state.parts.trigger.broken && lastBreak >= 0 ? lastBreak : ev.length;
      checkBreak();
      drawn = null;
      fullNext = true;
      safeMm = tcore.state.parts.trigger.safe ? SAFE_MM : 0;
      handle?.load(hs);
      showEvents();
      render();
    } finally {
      replaying = false;
    }
  }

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
      syncBolt();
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
      if (!freeLever()) return null; // as the pointer's grab; TOY-TRIG: while the shot runs the lever does not respond
      postShot = null; // TOY-SHOT: as the pointer's grab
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
    releaseOf,
    band,
    tstep(n = 1) {
      syncTrigger();
      setRollFloor();
      tcore.step(n);
      checkBreak();
      render();
      return clone(tcore.state.parts.trigger);
    },
    trig: () => clone(tcore.state.parts.trigger),
    trigRead: () => clone(lastTrig),
    cand,
    feCand: () => ({ ...cand.built, building: cand.job?.by ?? null, fails: cand.fails }), // PLAY-CONTACT-FREEZE
    fe: () => (lastFe ? clone({ state: lastFe.state, payload: lastFe.payload, scales: lastFe.scales }) : null), // TOY-FE
    effort: () => (lastEff ? clone({ state: lastEff.state, regime: lastEff.regime, loads: lastEff.loads, now: lastEff.block.samples[0], rows: lastEff.block.sample_rows[0], peaks: lastEff.block.peaks, governing: lastEff.block.governing }) : null), // TOY-LOADS
    trigLoads: (phiDeg, sense = "pull") => trigLoads(TT, phiDeg, Flat, sense),
    trigPose: (phiDeg) => trigPose(TT, phiDeg),
    rollFloor: (searDeg) => rollFloorDeg(TT, searDeg), // the trigger's floor under the sear's roller at a sear angle (deg)
    // the break on record: the shot's, or (refused: blocked | failed | late) one that shot nothing
    fired: () => {
      const f = fired || refused;
      return f ? clone({ step: f.step, record: f.record, latchAt: f.latchAt, tReplay_ms: f.tReplay_ms, refused: f.kind ?? null }) : null;
    },
    say: () => (sayEl.hidden ? null : sayEl.textContent), // PLAY-SHOT-START
    leverNodes: () => leverNodes().length, // the lever's grabbable nodes now (0: locked)
    // TOY-SHOT
    shotCtl: shot,
    // TOY-POLISH: the two chips it reports are written at the 10 Hz read-out tick (later()); a write still waiting is
    // done here first, so the snapshot's chips go with its factor and run (on the test clock the tick falls every 6 or
    // 7 frames depending on the clock's rounding: the chip could be a tick behind the factor it is read with)
    shot: () => {
      for (const id of ["toy-chip-shot", "toy-chip-stime"]) {
        const fn = pending.get(id);
        if (fn) {
          pending.delete(id);
          fn();
        }
      }
      return clone({
      run: shot.run, loaded: shot.loaded, factor: shot.factor(), slow0: shot.slow0, sel, log: shot.log, grid: shot.grid,
      packs: [...shot.packs.keys()], fetching: [...shot.fetching.keys()], restDone, postShot, endMark: endMark && { dry: endMark.dry, key: endMark.key },
      last: shotNow && { t: shotNow.t, r: shotNow.r, g: shotNow.g, g0: shotNow.g0, blend: shotNow.blend }, hud: lastHud, boltShown,
      seam: shot.seam(shot.pack() || lastPack),
      chips: { bolt: $("toy-chip-bolt").textContent, shot: $("toy-chip-shot").textContent, shotHidden: $("toy-chip-shot").hidden, stime: $("toy-chip-stime").textContent,
        dry: !$("toy-chip-dry").hidden, dryText: $("toy-chip-dry").textContent, seamMark: !$("toy-seam-mark").hidden, endMark: !$("toy-end-mark").hidden,
        load: { disabled: $("toy-load").disabled, text: $("toy-load").textContent, markVisible: !$("toy-load-mark").hidden } },
      });
    },
    loadRule: () => loadRule(),
    shotSel: () => ({ ...sel }), // TWIN-RANGES: the bolt (null: dry fire) and cord chosen in Play
    // the running shot drawn at toy time t (s) after the break (tests: Play against the timeline at the same shot time)
    shotAt(tS) {
      if (!fired || !shot.run || !shot.pack()) return null;
      shot.run.t = tS;
      shot.run.phase = "run";
      fired.tReplay_ms = Math.min(RR().end, tS * 1e3); // the release replay at the same time, whatever the frame of the break added at the chosen speed
      drawn = null;
      render();
      return clone(live.sample);
    },
    // TOY-SAFE: safety(true | false) switches (and says whether it is on Safe); without an argument its state
    safety: (on) => {
      if (on !== undefined) setSafe(on);
      return { safe: tcore.state.parts.trigger.safe, refused: safeRefused, drawn_mm: safeMm, block: SF };
    },
    loadBolt: (slideIn = false) => toggleLoad(slideIn),
    slide: () => (slide ? { t: slide.t, ahead_mm: slideAhead(slide.t) } : null), // PLAY-LOAD-FORCES
    selectBolt: (gr) => selectBolt(gr),
    setEa: (ea) => setEa(ea),
    shotWait: (key) => shot.fetching.get(key)?.promise ?? null,
    note: () => ({ hidden: note.hidden, what: note.dataset.what, text: note.textContent }),
    hudText: () => document.getElementById("hud-body")?.innerText ?? null,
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
    PD,
    decock: () => decock(),
    xRof,
    latch: () => clone(core.state.parts.latch),
    latchView: () => clone(lastView),
    happened: () => clone(core.happened),
    // the test clock: pause the page's own rAF clock, then drive frames of dt seconds through the same frame loop
    pause(on = true) {
      paused = on;
      lastT = null;
      if (windowsHeld) windows();
    },
    queueDraw(on = true) {
      queueDraw = !!on;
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
    // TOY-ACC
    readouts: () => readouts(),
    packs: { cocking: pack, lever: lpack, latch: latchPack, trigger: tpack },
    accuracy: () => ({ open: !acc.hidden, models: accModels(), live: accLive(), text: acc.hidden ? null : acc.innerText }),
    openAccuracy: (on = true) => setAcc(!!on),
    assumptions: () => [...activeAssumptions(assumeState())].sort(),
    markers: () => [...document.querySelectorAll("[data-assume]")].filter((e) => e.dataset.assume && e.isConnected && !e.closest("[hidden]")).map((e) => ({ assume: e.dataset.assume, id: e.id, after: e.previousElementSibling?.id ?? null })),
    // TOY-PERF
    scriptFrame: (t, dt) => scriptFrame(toy, t, dt), // one frame of the scripted Play session (toy/perf_play.js)
    ticks: () => ticks,
    // the chip writes still waiting for the 10 Hz read-out tick, done now (the writes the next tick would do, same text):
    // a test reading a chip right after a frame is not a tick behind (on the test clock the tick's phase moves with every
    // frame run before; as shot() does for its two chips, TOY-POLISH)
    flushChips: () => {
      for (const fn of pending.values()) fn();
      pending.clear();
    },
    lastDrew: () => lastDrew,
    // the running loop draws its next frame even if nothing moved (viewer.js onFeReady); false: no loop is running
    redrawNext: () => {
      if (paused || document.hidden) return false;
      drawn = null;
      return true;
    },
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
    // TOY-POLISH
    session: () => encodeSession(session()),
    replaySession: (text, opts) => replaySession(text, opts),
    link: () => link(),
    settings: () => settingsNow(),
    haptic,
    hint: () => ({ shown: hint.shown, el: !!document.getElementById("toy-hint"), visible: !!hint.el && hint.el.style.visibility !== "hidden", text: hint.el?.textContent ?? null }),
    hitTest: (x, y) => (grab.hits(x, y) ? "lever" : tgrab.hits(x, y) ? "trigger" : handle?.hit(x, y) ? "handle" : null),
    handle, // TOY-HANDLE: state(), hold(f) / hold(null) without a pointer (tests)
    gripScreen: () => { // the grip in page (client) px
      const g = gripScreen();
      const hr = api.host.getBoundingClientRect();
      return g && [g[0] + hr.left, g[1] + hr.top];
    },
  };
  document.body.dataset.play = "1";
  if (params.get("toylite") === "1") setLite(true);
  render();
  applyLinkSettings(params); // TOY-POLISH: a link's start point and settings
  // the dry fire's pack, asked for now, not first when the string latches: it is about 2 MB since DRYFIRE-RING and was still
  // arriving when a bolt loaded and shot at once left the nut (syncLoad and setEa ask for it again only if it is not here)
  shot.want(null, sel.ea);
  raf = requestAnimationFrame(frame);
  mvTimer = setInterval(warmMv, 1000); // first-contact freeze (12-21): moving records built off the main thread
  return toy;
}
