// TOY-SHELL (Play mode, step 2, Gabriel 12-14): entering and leaving Play, the state strip, the frame loop.
// Loaded by dynamic import() only when Play is entered (?play=1 or the Play link in More > Modes).
//
// What runs: the toy core (core.js) at a fixed substep, the lever as geometry only (it follows the hand directly
// between the stow stop and the rear stop), lever / midarm / carriage placed by the linkage (linkage.js) into one
// live sample in the contract's format (live_sample.js), handed to the viewer's Animator and overlays through
// api.applyLive. The bow (limbs, string, cams, latch) does not move yet and the strip says so.
// Extension points for the next tasks (named, not built): TOY-LEVER swaps core.followHand for the hand model and adds
// the lever's torque tables; TOY-TRIG registers a "trigger" sub-model and a trigger grab in input.js; TOY-SHOT
// replays the baked shot after the break; the strip's chips "latch", "bolt" and "time" are already there.

import { ToyCore, leverModel, firstDifference, clone } from "./core.js";
import { makeLinkage } from "./linkage.js";
import { LiveSample } from "./live_sample.js";
import { wireGrab } from "./input.js";

export const LEVER_H_S = 50e-6; // the lever's fixed substep (TOY_PLAN section 5: lever 50 microseconds)
export const MAX_SUBSTEPS_PER_FRAME = 2000; // 0.1 s of toy time per frame; past it the clock slows (chip shows it)
export const MAX_FRAME_S = 0.1; // a frame longer than this (tab in the background) counts as 0.1 s

function el(tag, attrs = {}, html = "") {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (html) e.innerHTML = html;
  return e;
}

// api: { S, host, canvas, camera, controls, pickAt, draw, setU, applyLive, endLive, build }
export async function enterPlay(api) {
  const { S } = api;
  if (S.contract?.kind !== "v1" || !S.payload?.samples?.length) throw new Error("Play needs the build's contract v1 timeline");
  const res = await fetch(`/api/twin/toy_pack?build=${encodeURIComponent(api.build || "")}&part=cocking`);
  if (!res.ok) throw new Error(`toy pack: HTTP ${res.status}`);
  const pack = await res.json();
  const lever = pack.manifest.lever;
  const linkage = makeLinkage(lever, pack.tables.stow);
  // the rest sample: the timeline's first sample (return.rest: lever stowed, string at brace)
  const base = S.payload.samples[0];
  const live = new LiveSample(base);
  const models = () => [leverModel({ lo: linkage.lo, hi: linkage.hi, x0: linkage.lo })];
  const core = new ToyCore({ h: LEVER_H_S, models: models() });
  const u0 = S.u;
  const timeScale = 1;

  // ---------------------------------------------------------------- strip (replaces the timeline bar, same height)
  const foot = document.querySelector("footer.timeline");
  const row = foot?.querySelector(".ws-tl-row");
  const tray = foot?.querySelector("#va-tray");
  const rowH = row ? row.getBoundingClientRect().height : 52;
  const css = el("link", { rel: "stylesheet", href: "/web/3d/toy/toy.css", id: "toy-css" });
  document.head.append(css);
  const strip = el("div", { id: "toy-strip", class: "toy-strip", role: "group", "aria-label": "Play state" });
  strip.style.height = `${rowH}px`;
  strip.innerHTML = `<b class="toy-name">Play</b>
    <span class="badge" id="toy-chip-holder" title="who holds the lever">holder: none</span>
    <span class="badge" id="toy-chip-lever" title="the lever angle (0 deg = crank along +X; stow stop to rear stop)">lever: geometry only</span>
    <span class="badge assumed" id="toy-chip-bow" title="limbs, string, cams and latch">bow: not moving yet</span>
    <span class="badge" id="toy-chip-latch" title="latch state">latch: not live yet</span>
    <span class="badge" id="toy-chip-time" title="toy time scale">time 1×</span>
    <span class="badge" id="toy-chip-bolt" title="bolt on the rail">bolt: none</span>
    <button type="button" class="toy-why" id="toy-why" aria-expanded="false" title="what is live in Play">?</button>
    <span class="toy-sp"></span>
    <button type="button" class="va-ib" id="toy-reset" title="back to rest (stowed): a teleport, not a motion">Reset</button>
    <button type="button" class="va-ib" id="toy-leave" title="back to the timeline">Timeline</button>
    <div class="toy-note" id="toy-note" hidden>Play, step 2: drag the lever. Lever, midarm and carriage follow it by the
    linkage (straight slots: closed form of the design's crank and midarm; stow range: stow_kinematics' table). The bow
    does not move yet: limbs, string, cams and latch stay at rest, and no force is live yet, so the hand feels nothing.
    Forces, snap-back and the trigger come in the next steps.</div>`;
  if (row) row.style.display = "none"; // the page CSS sets display on it: [hidden] would not hide it
  if (tray) tray.style.display = "none";
  (foot || document.body).append(strip);
  const $ = (id) => strip.querySelector(`#${id}`);
  $("toy-why").addEventListener("click", () => {
    const n = $("toy-note");
    n.hidden = !n.hidden;
    $("toy-why").setAttribute("aria-expanded", String(!n.hidden));
  });

  // ---------------------------------------------------------------- the live sample into the Animator
  api.useLive(live.payload);
  let pl = null;
  let drawn = null; // what is on screen: nothing is re-placed or redrawn while the lever stands still
  function render(alpha = 1, force = true) {
    const p = core.state.parts.lever, q = core.prev.parts.lever;
    const theta = q.x + (p.x - q.x) * alpha; // drawn: between the last two states
    const sig = `${theta}|${p.held}`;
    if (!force && sig === drawn) return;
    drawn = sig;
    pl = linkage.place(theta);
    live.set(pl);
    api.applyLive(live.payload);
    $("toy-chip-lever").textContent = `lever: ${theta.toFixed(1)}° · geometry only`;
    $("toy-chip-holder").textContent = `holder: ${p.held ? "hand" : "none"}`;
  }

  // a timeline call while Play is on (a key that steps the timeline) re-placed the parts from the timeline: draw the
  // live sample again at the next frame
  const reassert = () => {
    drawn = null;
  };
  S.hooks.frame.push(reassert);

  // ---------------------------------------------------------------- frame loop (only while Play is on)
  let acc = 0;
  let lastT = null;
  let raf = 0;
  let pendingTarget = null;
  let slowed = false;
  let shownTime = "time 1×";
  function frame(now) {
    raf = requestAnimationFrame(frame);
    const dt = lastT === null ? 0 : Math.min(MAX_FRAME_S, (now - lastT) / 1000);
    lastT = now;
    acc += dt * timeScale;
    let n = Math.floor(acc / core.h);
    if (n > MAX_SUBSTEPS_PER_FRAME) {
      n = MAX_SUBSTEPS_PER_FRAME;
      acc = n * core.h; // the clock slows; no physics step is dropped
      slowed = true;
    } else slowed = false;
    if (n <= 0 && pendingTarget === null && drawn !== null) return;
    const lv = core.state.parts.lever;
    if (pendingTarget !== null && lv.held) {
      core.push({ kind: "ramp", part: "lever", from: lv.target, to: pendingTarget, n: Math.max(1, n) });
      pendingTarget = null;
    }
    if (n > 0) {
      core.step(n);
      acc -= n * core.h;
    }
    const tt = slowed ? "time 1× (slowed: frame cap)" : "time 1×";
    if (tt !== shownTime) $("toy-chip-time").textContent = shownTime = tt;
    render(Math.min(1, acc / core.h), false);
  }

  // ---------------------------------------------------------------- input
  const leverNodes = () => (S.anim?.rigid?.lever?.nodes || []).map((p) => p.node);
  leverNodes.meshes = () => (S.anim?.rigid?.lever?.nodes || []).map((p) => p.mesh);
  const grab = wireGrab({
    host: api.host, canvas: api.canvas, camera: api.camera, controls: api.controls, pickAt: api.pickAt, leverNodes, linkage,
    onGrab: () => {
      core.push({ kind: "grab", part: "lever" });
      return core.state.parts.lever.x;
    },
    onTarget: (t) => (pendingTarget = t),
    onRelease: () => {
      // The hand lets go where it last was: its final target (a move not yet taken by a frame, else the end of the
      // ramp in flight) is set and one substep is run while still held, then the release. Without that step a drag
      // that starts and ends between two frames (slow frames, a quick flick) or a release mid-ramp left the lever
      // short of the hand. One substep of toy time; step-stamped, so a replay does the same.
      // A gesture that ends before any frame has stepped its grab (frames of 200-400 ms on a loaded PC) has the grab
      // still queued: the target goes in behind it at the same step, so that substep takes the grab, then the hand.
      const lv = core.state.parts.lever;
      const grabQueued = core.queue.some((e) => e.part === "lever" && e.kind === "grab");
      const fin = pendingTarget !== null ? pendingTarget : !lv.held ? lv.x : lv.ramp ? lv.ramp.to : lv.target;
      pendingTarget = null;
      if (lv.held || grabQueued) {
        core.push({ kind: "target", part: "lever", value: fin });
        core.step(1);
        acc -= core.h; // the frame clock counts that substep
      }
      core.push({ kind: "release", part: "lever" });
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
    css.remove();
    if (row) row.style.display = "";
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
  $("toy-leave").addEventListener("click", () => leave());
  $("toy-reset").addEventListener("click", () => {
    core.push({ kind: "reset", name: "rest" });
    core.step(1);
    render();
  });

  // ---------------------------------------------------------------- PX2V.toy (tests drive step(n) directly)
  const toy = {
    on: true,
    h: core.h,
    linkage,
    live,
    core,
    state: () => clone(core.state),
    // step(n): n substeps; the parts are drawn at the new state
    step(n = 1) {
      core.step(n);
      render();
      return clone(core.state);
    },
    events: () => ({ log: clone(core.log), happened: clone(core.happened) }),
    grab(part, angle) {
      if (part !== "lever") throw new Error(`Play step 2: only the lever can be grabbed (${part})`);
      core.push({ kind: "grab", part, value: angle });
      return core.state.step;
    },
    target(part, angle) {
      core.push({ kind: "target", part, value: angle });
    },
    release(part) {
      core.push({ kind: "release", part });
    },
    reset(name = "rest") {
      core.push({ kind: "reset", name });
      core.step(1);
      render();
    },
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
  render();
  raf = requestAnimationFrame(frame);
  return toy;
}
