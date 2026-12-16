// TOY-PERF: a scripted Play session as the moving frame of the speed measurements (Gabriel 12-14: "it should run
// smoothly on any modern laptop or phone").
//
// The script (session time t, seconds, period 5 s, so a 10 s run does it twice): rest 0.3 s; the hand grabs the lever
// and the pointer goes from the stow angle to 120 deg in 2.2 s (pull); held still 0.8 s (hold); let go (release:
// slow motion, the lever snaps back to the stow stop on its own equations); rest until the next cycle. The hand only
// gives targets, as the mouse does (toy.frame(dt, pointer)); nothing here writes the lever's angle.
//
// Used by: ws_v/a/perf_real.js (the ?perf=1 Measure entry, in Play), PX2V.frameTime(n, true) in Play (viewer.js)
// and checks/toy_perf_real.py (the real-GPU run). Loaded only in Play with ?perf=1 or by those callers.

import { perf } from "../perf.js";

export const PERIOD_S = 5.0;
const T_GRAB = 0.3, T_PULL = 2.2, T_HOLD = 0.8, PULL_TO_DEG = 120;

// What the hand does at session time t: { grab, release } edges between t0 and t1, the pointer target (or null)
export function scriptAt(t0, t1, stowDeg) {
  const c0 = Math.floor(t0 / PERIOD_S), c1 = Math.floor(t1 / PERIOD_S);
  const ev = [];
  for (let c = c0; c <= c1; c++) {
    const g = c * PERIOD_S + T_GRAB, r = g + T_PULL + T_HOLD;
    if (g > t0 && g <= t1) ev.push("grab");
    if (r > t0 && r <= t1) ev.push("release");
  }
  const tc = t1 - c1 * PERIOD_S;
  let pointer = null;
  if (tc > T_GRAB && tc <= T_GRAB + T_PULL + T_HOLD) {
    const f = Math.min(1, (tc - T_GRAB) / T_PULL);
    pointer = stowDeg + (PULL_TO_DEG - stowDeg) * f;
  }
  return { ev, pointer };
}

// One scripted frame of dt seconds at session time t (toy paused: the caller is the clock)
export function scriptFrame(toy, t, dt) {
  const stowDeg = toy.P.th_stow / (Math.PI / 180);
  const { ev, pointer } = scriptAt(t, t + dt, stowDeg);
  for (const e of ev) {
    if (e === "grab") toy.grab("lever");
    else toy.release("lever");
  }
  return toy.frame(dt, pointer);
}

function stats(arr) {
  if (!arr.length) return { n: 0, median_ms: null, p95_ms: null, mean_ms: null, max_ms: null };
  const s = [...arr].sort((a, b) => a - b);
  const q = (f) => s[Math.min(s.length - 1, Math.floor(f * s.length))];
  return {
    n: s.length,
    median_ms: +q(0.5).toFixed(3),
    p95_ms: +q(0.95).toFixed(3),
    mean_ms: +(s.reduce((a, b) => a + b, 0) / s.length).toFixed(3),
    max_ms: +s[s.length - 1].toFixed(3),
  };
}

const med = (a) => (a.length ? +[...a].sort((x, y) => x - y)[Math.floor(a.length / 2)].toFixed(3) : null);

// The per-frame stages (perf.time names) grouped as the spec's table: physics, live sample, parts, overlays, HUD, render
export const STAGES = {
  physics: ["toy.physics"],
  live_sample: ["toy.live"],
  parts: ["toy.parts"],
  overlays: ["toy.overlays"],
  hud: ["toy.hud"],
  render: ["draw.syncOutlines", "draw.syncFeMesh", "draw.syncLimbRoot", "draw.render", "draw.positionLabels"],
};

// A durationMs Play session on the page's real animation frames. Returns frame intervals (rAF timestamps), the share
// over 20 ms, per-stage medians over the frames (ms), draw calls, the GPU string. perf.on is set for the run.
export async function measurePlaySession(V, { durationMs = 10000, warmupMs = 1000 } = {}) {
  const toy = V.toy, S = V.S, renderer = S.looks.renderer;
  if (!toy?.on) throw new Error("measurePlaySession: Play is not on");
  const gl = renderer.getContext();
  const dbg = gl.getExtension("WEBGL_debug_renderer_info");
  const gpu = String(dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
  const keepPerf = perf.on;
  perf.on = true;
  toy.measuring?.(true);
  toy.pause(true);
  toy.reset("rest");
  const raf = () => new Promise((r) => requestAnimationFrame(r));
  const intervals = [], moving = [], calls = [], tris = [];
  const per = Object.fromEntries(Object.keys(STAGES).map((k) => [k, []]));
  const snap = () => {
    const st = perf.report().stages, o = {};
    for (const [k, names] of Object.entries(STAGES)) o[k] = names.reduce((a, n) => a + (st[n]?.total_ms || 0), 0);
    return o;
  };
  try {
    // warm-up: the same script, not recorded (shader compiles, first geometry uploads)
    let t = 0, last = await raf();
    const wEnd = last + warmupMs;
    while (last < wEnd) {
      const ts = await raf();
      const dt = Math.min(0.1, (ts - last) / 1000);
      last = ts;
      scriptFrame(toy, t, dt);
      t += dt;
    }
    toy.reset("rest");
    perf.reset();
    t = 0;
    let prev = snap(), rendered = S.rendered || 0;
    last = await raf();
    const t0 = last;
    while (last - t0 < durationMs) {
      const ts = await raf();
      const dt = (ts - last) / 1000;
      intervals.push(ts - last);
      last = ts;
      const now = snap();
      for (const k of Object.keys(STAGES)) per[k].push(now[k] - prev[k]);
      prev = now;
      const r = S.rendered || 0;
      moving.push(r !== rendered);
      rendered = r;
      calls.push(renderer.info.render.calls);
      tris.push(renderer.info.render.triangles);
      scriptFrame(toy, t, Math.min(0.1, dt));
      t += Math.min(0.1, dt);
    }
  } finally {
    toy.pause(false);
    toy.measuring?.(false);
    perf.on = keepPerf;
  }
  const iv = stats(intervals);
  const ivMoving = stats(intervals.filter((_, i) => moving[i]));
  const stageMed = {}, stageMedMoving = {}, stageMean = {};
  for (const k of Object.keys(STAGES)) {
    stageMed[k] = med(per[k]);
    stageMedMoving[k] = med(per[k].filter((_, i) => moving[i]));
    stageMean[k] = +(per[k].reduce((a, b) => a + b, 0) / Math.max(1, per[k].length)).toFixed(3);
  }
  return {
    kind: "play_session",
    script: `period ${PERIOD_S} s: rest ${T_GRAB} s, pull stow -> ${PULL_TO_DEG} deg in ${T_PULL} s, hold ${T_HOLD} s, release (slow motion ${toy.loop.slow}), snap back, rest`,
    duration_ms: durationMs,
    gpu,
    frames: intervals.length,
    frame_interval: iv,
    over_20ms_share: +(intervals.filter((x) => x > 20).length / Math.max(1, intervals.length)).toFixed(4),
    moving_frames: moving.filter(Boolean).length,
    frame_interval_moving: ivMoving,
    over_20ms_share_moving: +(intervals.filter((x, i) => moving[i] && x > 20).length / Math.max(1, moving.filter(Boolean).length)).toFixed(4),
    stages_median_ms: stageMed,
    stages_median_ms_moving: stageMedMoving,
    stages_mean_ms: stageMean,
    draw_calls_median: med(calls),
    triangles_median: med(tris),
    drawing_buffer: [gl.drawingBufferWidth, gl.drawingBufferHeight],
    pixel_ratio: renderer.getPixelRatio(),
    msaa: gl.getContextAttributes().antialias,
    shadows: renderer.shadowMap.enabled,
    css_size: [renderer.domElement.clientWidth, renderer.domElement.clientHeight],
    lite: toy.lite ? toy.lite() : null,
  };
}
