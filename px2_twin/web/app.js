import { observeCanvas } from "/web/panels/canvas_util.js";
import { renderTopXY } from "/web/panels/top_xy.js";
import { renderSideXZ } from "/web/panels/side_xz.js";
import { renderLatchXZ } from "/web/panels/latch_xz.js";
import { initLatchLayers } from "/web/panels/latch_layers.js";
import { renderBeamY } from "/web/panels/beam_y.js";
import { invalidateChartsCache, renderCharts } from "/web/panels/charts.js";
import { renderScorecard } from "/web/panels/scorecard.js";

const PARAM_DEFS = [
  { path: "limbs_strings.limb_width_mm", label: "Limb width (mm)", step: 1, min: 10, max: 35 },
  { path: "limbs_strings.E_GPa", label: "Limb E (GPa)", step: 1, min: 20, max: 55 },
  { path: "limbs_strings.delta_Lp_mm", label: "Primary +dL/half (mm)", step: 2, min: -10, max: 40 },
  { path: "carriage.dx", label: "Pin dx (mm)", step: 1, min: 4, max: 30 },
  { path: "plates_sliders.t_mid_mm", label: "MidPlate thick (mm)", step: 0.5, min: 1.5, max: 6 },
  { path: "plates_sliders.t_out_mm", label: "OutPlate thick (mm)", step: 0.5, min: 1.5, max: 5 },
  { path: "plates_sliders.slider_flat_mm", label: "Slider flat Lf (mm)", step: 0.2, min: 1.2, max: 5 },
  { path: "plates_sliders.mu", label: "Slot friction mu", step: 0.02, min: 0, max: 0.4 },
  { path: "lever.midarm_length_mm", label: "Midarm L (mm)", step: 1, min: 110, max: 140 },
  { path: "stow.Rc_mm", label: "Front arc Rc (mm)", step: 1, min: 8, max: 30 },
  { path: "stow.arc_deg", label: "Front arc sweep (deg)", step: 2, min: 40, max: 120 },
  { path: "latch.mu", label: "Latch friction mu", step: 0.02, min: 0, max: 0.6 },
  { path: "latch.nut_pivot_B.1", label: "Nut pivot z_B (mm)", step: 0.5, min: 15, max: 18 },
];

const state = {
  presets: {},
  currentPreset: "frozen_2026_11_29",
  overrides: {},
  result: null,
  cycle: 0.64,
  playing: false,
  rafId: null,
  lastTs: 0,
};

function getByPath(obj, path) {
  return path.split(".").reduce((acc, k) => (acc == null ? undefined : acc[isNaN(k) ? k : Number(k)]), obj);
}

function setOverride(path, val) {
  const parts = path.split(".");
  if (parts.length === 3 && !isNaN(parts[2])) {
    const arrPath = `${parts[0]}.${parts[1]}`;
    const baseArr = [...getByPath(state.presets[state.currentPreset], arrPath)];
    const curArr = state.overrides[arrPath] ? [...state.overrides[arrPath]] : baseArr;
    curArr[Number(parts[2])] = val;
    state.overrides[arrPath] = curArr;
  } else {
    state.overrides[path] = val;
  }
}

function lerp(a, b, f) {
  return a + (b - a) * f;
}

function lerpAngleDeg(a, b, f) {
  const d = ((b - a + 540) % 360) - 180;
  return a + d * f;
}

function lerpPair(a, b, f) {
  return [lerp(a[0], b[0], f), lerp(a[1], b[1], f)];
}

function solveLeverJoint(lv, rearPinB) {
  const P = lv.pivot_B;
  const r = lv.crank_radius_mm;
  const L = lv.midarm_length_mm;
  const dx = rearPinB[0] - P[0];
  const dz = rearPinB[1] - P[1];
  const d = Math.hypot(dx, dz) || 1e-6;
  const a = (r * r - L * L + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, r * r - a * a));
  const ex = dx / d;
  const ez = dz / d;
  const nx = -ez;
  const nz = ex;
  const c1 = [P[0] + a * ex + h * nx, P[1] + a * ez + h * nz];
  const c2 = [P[0] + a * ex - h * nx, P[1] + a * ez - h * nz];
  return c1[1] < c2[1] ? c1 : c2;
}

function interpStowSample(samples, prog) {
  const u = Math.max(0, Math.min(1, prog)) * (samples.length - 1);
  const i = Math.floor(u);
  const f = u - i;
  const a = samples[i];
  const b = samples[Math.min(i + 1, samples.length - 1)];
  return {
    rear_pin_x_B: lerp(a.rear_pin_x_B, b.rear_pin_x_B, f),
    rear_pin_z_B: lerp(a.rear_pin_z_B, b.rear_pin_z_B, f),
    tilt_deg: lerp(a.tilt_deg, b.tilt_deg, f),
    lever_joint_B: lerpPair(a.lever_joint_B, b.lever_joint_B, f),
  };
}

function interpDrawByStringX(df, stringX) {
  const b = df.brace;
  const bracePt = {
    ...b,
    string_x_B: b.x_B,
    draw_mm: 0,
    hook_N: 0,
  };
  const pts = [bracePt, ...df.points];
  if (stringX >= pts[0].string_x_B) {
    return { ...pts[0], isBrace: true };
  }
  const last = pts[pts.length - 1];
  if (stringX <= last.string_x_B) {
    return { ...last, draw_mm: b.x_B - stringX, isBrace: false };
  }
  let lo = 0;
  let hi = pts.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (pts[mid].string_x_B >= stringX) lo = mid;
    else hi = mid;
  }
  const p0 = pts[lo];
  const p1 = pts[hi];
  const denom = p1.string_x_B - p0.string_x_B || -1;
  const f = Math.max(0, Math.min(1, (stringX - p0.string_x_B) / denom));
  const limb_xy = p0.limb_xy.map((pt, k) => lerpPair(pt, p1.limb_xy[k], f));
  return {
    string_x_B: stringX,
    draw_mm: lerp(p0.draw_mm, p1.draw_mm, f),
    hook_N: lerp(p0.hook_N, p1.hook_N, f),
    Tp_N: lerp(p0.Tp_N, p1.Tp_N, f),
    Ts_N: lerp(p0.Ts_N, p1.Ts_N, f),
    strain_pct: lerp(p0.strain_pct, p1.strain_pct, f),
    axle_xy: lerpPair(p0.axle_xy, p1.axle_xy, f),
    phi_deg: lerpAngleDeg(p0.phi_deg, p1.phi_deg, f),
    primary_tangent_xy: lerpPair(p0.primary_tangent_xy, p1.primary_tangent_xy, f),
    secondary_tangent_xy: lerpPair(p0.secondary_tangent_xy, p1.secondary_tangent_xy, f),
    limb_xy,
    isBrace: false,
  };
}

function interpCarriageByStringX(cs, stringX) {
  const pts = cs.points;
  if (!pts.length) return null;
  if (stringX >= pts[0].string_x_B) return pts[0];
  if (stringX <= pts[pts.length - 1].string_x_B) return pts[pts.length - 1];
  let lo = 0;
  let hi = pts.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (pts[mid].string_x_B >= stringX) lo = mid;
    else hi = mid;
  }
  const a = pts[lo];
  const b = pts[hi];
  const f = Math.max(0, Math.min(1, (stringX - a.string_x_B) / (b.string_x_B - a.string_x_B || -1)));
  return {
    ...a,
    F_N: lerp(a.F_N, b.F_N, f),
    C_N: lerp(a.C_N, b.C_N, f),
    N1_N: lerp(a.N1_N, b.N1_N, f),
    N2_N: lerp(a.N2_N, b.N2_N, f),
    hand_N: lerp(a.hand_N, b.hand_N, f),
  };
}

function interpLatchFrames(frames, frac) {
  if (!frames.length) return null;
  const u = Math.max(0, Math.min(1, frac)) * (frames.length - 1);
  const i = Math.floor(u);
  const f = u - i;
  const a = frames[i];
  const b = frames[Math.min(i + 1, frames.length - 1)];
  return {
    phase: f < 0.5 ? a.phase : b.phase,
    t_mm: lerp(a.t_mm, b.t_mm, f),
    rear_pin_B: lerpPair(a.rear_pin_B, b.rear_pin_B, f),
    carriage_tilt_deg: lerp(a.carriage_tilt_deg, b.carriage_tilt_deg, f),
    nut_deg: lerp(a.nut_deg, b.nut_deg, f),
    sear_deg: a.sear_deg == null ? null : lerp(a.sear_deg, b.sear_deg ?? a.sear_deg, f),
    trigger_deg: a.trigger_deg == null ? null : lerp(a.trigger_deg, b.trigger_deg ?? a.trigger_deg, f),
    string_B: lerpPair(a.string_B, b.string_B, f),
    holder: f < 0.5 ? a.holder : b.holder,
    bushings_B: a.bushings_B.map((poly, bi) =>
      poly.map((pt, pi) => lerpPair(pt, b.bushings_B[bi][pi], f))
    ),
    F_trigger_N: lerp(a.F_trigger_N || 0, b.F_trigger_N || 0, f),
    N_ns_N: lerp(a.N_ns_N || 0, b.N_ns_N || 0, f),
    N_st_N: lerp(a.N_st_N || 0, b.N_st_N || 0, f),
    contact_ns_B: f < 0.5 ? a.contact_ns_B : b.contact_ns_B,
    contact_st_B: f < 0.5 ? a.contact_st_B : b.contact_st_B,
    fn_ns_B: f < 0.5 ? a.fn_ns_B : b.fn_ns_B,
    fn_st_B: f < 0.5 ? a.fn_st_B : b.fn_st_B,
  };
}

function interpLatchByRearPinX(frames, xR) {
  if (xR >= frames[0].rear_pin_B[0]) return frames[0];
  const last = frames[frames.length - 1];
  if (xR <= last.rear_pin_B[0]) return last;
  let lo = 0;
  let hi = frames.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (frames[mid].rear_pin_B[0] >= xR) lo = mid;
    else hi = mid;
  }
  const a = frames[lo];
  const b = frames[hi];
  const f = Math.max(0, Math.min(1, (xR - a.rear_pin_B[0]) / (b.rear_pin_B[0] - a.rear_pin_B[0] || -1)));
  return interpLatchFrames([a, b], f);
}

function interpLatchByTravel(frames, tTarget) {
  if (!frames.length) return null;
  if (frames.length === 1) return frames[0];
  const desc = frames[0].t_mm >= frames[frames.length - 1].t_mm;
  if (desc ? tTarget >= frames[0].t_mm : tTarget <= frames[0].t_mm) return frames[0];
  const last = frames[frames.length - 1];
  if (desc ? tTarget <= last.t_mm : tTarget >= last.t_mm) return last;
  let lo = 0;
  let hi = frames.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    const cond = desc ? frames[mid].t_mm >= tTarget : frames[mid].t_mm <= tTarget;
    if (cond) lo = mid;
    else hi = mid;
  }
  const a = frames[lo];
  const b = frames[hi];
  const denom = b.t_mm - a.t_mm;
  const f = Math.abs(denom) > 1e-9 ? Math.max(0, Math.min(1, (tTarget - a.t_mm) / denom)) : 0;
  return interpLatchFrames([a, b], f);
}

function buildControls() {
  const box = document.getElementById("controls-container");
  box.innerHTML = "";
  const base = state.presets[state.currentPreset];
  if (!base) return;
  for (const def of PARAM_DEFS) {
    const row = document.createElement("label");
    row.className = "ctrl-row";
    const span = document.createElement("span");
    span.textContent = def.label;
    const inp = document.createElement("input");
    inp.type = "number";
    inp.step = String(def.step);
    inp.min = String(def.min);
    inp.max = String(def.max);
    inp.value = String(getByPath(state.result?.design || base, def.path));
    inp.addEventListener("change", () => {
      const v = Number(inp.value);
      if (Number.isFinite(v)) {
        setOverride(def.path, v);
        runTwin();
      }
    });
    row.appendChild(span);
    row.appendChild(inp);
    box.appendChild(row);
  }
}

function computeCycleSnapshot(result, u) {
  const df = result.sims.draw_force;
  const cs = result.sims.carriage_statics;
  const sk = result.sims.stow_kinematics;
  const lc = result.sims.latch_contact;
  const cg = result.design.carriage;
  const lv = result.design.lever;

  const approachFrames = lc.frames.filter((f) => f.phase === "approach" || f.phase === "rear_stop");
  const pullFrames = lc.frames.filter((f) => f.phase === "pull_away");
  const trigPullFrames = lc.frames.filter((f) => f.phase === "trigger_pull");
  const fireFrames = lc.frames.filter((f) => f.phase === "fire");
  const entryFrame = approachFrames[0] || lc.frames[0];
  const rearStopFrame = approachFrames[approachFrames.length - 1] || entryFrame;
  const pullChain = [rearStopFrame, ...pullFrames];
  const pullEndFrame = pullFrames[pullFrames.length - 1] || rearStopFrame;
  const trigEndFrame = trigPullFrames[trigPullFrames.length - 1] || pullEndFrame;
  const fireChain = [trigEndFrame, ...fireFrames];
  const fireEndFrame = fireChain[fireChain.length - 1] || pullEndFrame;
  const stowedSample = sk.samples[sk.samples.length - 1];
  const latchZoomSpanMm = Math.min(12.0, Math.max(0.0, entryFrame.t_mm - rearStopFrame.t_mm));

  // Phase 1: 0.00 -> 0.12  Stow -> Catch
  if (u < 0.12) {
    const prog = 1 - u / 0.12;
    const s = interpStowSample(sk.samples, prog);
    const rearPinB = [s.rear_pin_x_B, s.rear_pin_z_B];
    const stringB = [df.brace.x_B, cg.zs];
    return {
      phaseName: u < 0.02 ? "Stowed" : "Stow -> Catch",
      drawMm: 0,
      drawPt: interpDrawByStringX(df, stringB[0]),
      carriagePt: cs.points[0],
      rearPinB,
      tiltDeg: s.tilt_deg,
      leverJointB: solveLeverJoint(lv, rearPinB),
      stringB,
      latchFrame: entryFrame,
    };
  }

  // Phase 2a: 0.12 -> 0.44  Continuous Draw up to 12 mm before Rear Stop
  if (u < 0.44) {
    const f = (u - 0.12) / 0.32;
    const xStart = sk.catch_rear_pin_x_B;
    const xEnd = rearStopFrame.rear_pin_B[0] + latchZoomSpanMm;
    const xR = lerp(xStart, xEnd, f);
    const xLatchEntry = entryFrame.rear_pin_B[0];

    let rearPinB, tiltDeg, stringB, lf;
    if (xR >= xLatchEntry) {
      rearPinB = [xR, cg.zR];
      tiltDeg = 0;
      stringB = [xR + cg.hx, cg.zs];
      lf = entryFrame;
    } else {
      lf = interpLatchByRearPinX(approachFrames, xR);
      rearPinB = lf.rear_pin_B;
      tiltDeg = lf.carriage_tilt_deg;
      const bBlend = Math.min(1, Math.max(0, (xLatchEntry - xR) / 6.0));
      stringB = lerpPair([rearPinB[0] + cg.hx, cg.zs], lf.string_B, bBlend);
    }
    const drawPt = interpDrawByStringX(df, stringB[0]);
    return {
      phaseName: xR < xLatchEntry ? "Draw (Latch Approach)" : "Drawing",
      drawMm: drawPt.draw_mm,
      drawPt,
      carriagePt: interpCarriageByStringX(cs, stringB[0]),
      rearPinB,
      tiltDeg,
      leverJointB: solveLeverJoint(lv, rearPinB),
      stringB,
      latchFrame: lf,
    };
  }

  // Phase 2b: 0.44 -> 0.58  Latch Closing (t = 12 -> 0 mm)
  if (u <= 0.58) {
    const f = (u - 0.44) / 0.14;
    const t = lerp(rearStopFrame.t_mm + latchZoomSpanMm, rearStopFrame.t_mm, f);
    const lf = interpLatchByTravel(approachFrames, t);
    const rearPinB = lf.rear_pin_B;
    const tiltDeg = lf.carriage_tilt_deg;
    const xLatchEntry = entryFrame.rear_pin_B[0];
    const bBlend = Math.min(1, Math.max(0, (xLatchEntry - rearPinB[0]) / 6.0));
    const stringB = lerpPair([rearPinB[0] + cg.hx, cg.zs], lf.string_B, bBlend);
    const drawPt = interpDrawByStringX(df, stringB[0]);
    return {
      phaseName: f > 0.96 ? "Rear Stop (Latching)" : "Nut Closing",
      drawMm: drawPt.draw_mm,
      drawPt,
      carriagePt: interpCarriageByStringX(cs, stringB[0]),
      rearPinB,
      tiltDeg,
      leverJointB: solveLeverJoint(lv, rearPinB),
      stringB,
      latchFrame: lf,
    };
  }

  // Phase 3: 0.58 -> 0.80  Pull-Away & Lock, Exit, Return & Stow while Nut Holds String Cocked
  if (u <= 0.80) {
    let rearPinB, tiltDeg, lf, stringB, phaseName;
    const tLockEnd = Math.min(12.0, pullEndFrame.t_mm);
    if (u <= 0.66) {
      const f = (u - 0.58) / 0.08;
      const t = lerp(rearStopFrame.t_mm, tLockEnd, f);
      lf = interpLatchByTravel(pullChain, t);
      rearPinB = lf.rear_pin_B;
      tiltDeg = lf.carriage_tilt_deg;
      stringB = lf.string_B;
      phaseName = lf.holder === "nut" ? "Locked on Sear" : "Pull-Away (Transferring)";
    } else if (u <= 0.72) {
      const f = (u - 0.66) / 0.06;
      const t = lerp(tLockEnd, pullEndFrame.t_mm, f);
      lf = interpLatchByTravel(pullChain, t);
      rearPinB = lf.rear_pin_B;
      tiltDeg = lf.carriage_tilt_deg;
      stringB = lf.string_B;
      phaseName = "Pull-Away Exit";
    } else if (u <= 0.76) {
      const f = (u - 0.72) / 0.04;
      const xR = lerp(pullEndFrame.rear_pin_B[0], sk.catch_rear_pin_x_B, f);
      rearPinB = [xR, cg.zR];
      tiltDeg = 0;
      lf = pullEndFrame;
      stringB = pullEndFrame.string_B;
      phaseName = "Carriage Return (Cocked)";
    } else {
      const f = (u - 0.76) / 0.04;
      const s = interpStowSample(sk.samples, f);
      rearPinB = [s.rear_pin_x_B, s.rear_pin_z_B];
      tiltDeg = s.tilt_deg;
      lf = pullEndFrame;
      stringB = pullEndFrame.string_B;
      phaseName = f > 0.9 ? "Cocked & Stowed" : "Stowing (Cocked)";
    }
    const drawPt = interpDrawByStringX(df, stringB[0]);
    return {
      phaseName,
      drawMm: drawPt.draw_mm,
      drawPt,
      carriagePt: null,
      rearPinB,
      tiltDeg,
      leverJointB: solveLeverJoint(lv, rearPinB),
      stringB,
      latchFrame: lf,
    };
  }

  // Phase 4: 0.80 -> 1.00  Incremental Trigger Pull -> Sear Break -> Fire Over Stowed Carriage
  const rearPinB = [stowedSample.rear_pin_x_B, stowedSample.rear_pin_z_B];
  const tiltDeg = stowedSample.tilt_deg;
  const leverJointB = solveLeverJoint(lv, rearPinB);
  if (u <= 0.90) {
    const f = (u - 0.80) / 0.10;
    const frames = trigPullFrames.length ? trigPullFrames : [pullEndFrame];
    const lf = interpLatchFrames(frames, f);
    const stringB = lf.string_B;
    const drawPt = interpDrawByStringX(df, stringB[0]);
    return {
      phaseName: `Trigger Pull (${(lf.trigger_deg || 0).toFixed(1)}°)`,
      drawMm: drawPt.draw_mm,
      drawPt,
      carriagePt: null,
      rearPinB,
      tiltDeg,
      leverJointB,
      stringB,
      latchFrame: lf,
    };
  }
  if (u <= 0.95) {
    const f = (u - 0.90) / 0.05;
    const lf = interpLatchFrames(fireChain, f);
    const stringB = lf.string_B;
    const drawPt = interpDrawByStringX(df, stringB[0]);
    return {
      phaseName: "Nut Open & String Exit",
      drawMm: drawPt.draw_mm,
      drawPt,
      carriagePt: null,
      rearPinB,
      tiltDeg,
      leverJointB,
      stringB,
      latchFrame: lf,
    };
  }
  const f = (u - 0.95) / 0.05;
  const stringX = lerp(fireEndFrame.string_B[0], df.brace.x_B, f);
  const stringZ = lerp(fireEndFrame.string_B[1], cg.zs, Math.min(1, f * 4));
  const stringB = [stringX, stringZ];
  const drawPt = interpDrawByStringX(df, stringX);
  return {
    phaseName: f > 0.95 ? "Fired (At Brace)" : "Firing (String Forward)",
    drawMm: drawPt.draw_mm,
    drawPt,
    carriagePt: null,
    rearPinB,
    tiltDeg,
    leverJointB,
    stringB,
    latchFrame: fireEndFrame,
  };
}

let pendingRaf = false;

function scheduleFrameRender() {
  if (!pendingRaf) {
    pendingRaf = true;
    requestAnimationFrame(() => {
      pendingRaf = false;
      renderFrame();
    });
  }
}

function renderStatic() {
  if (!state.result) return;
  const df = state.result.sims.draw_force;
  document.getElementById("charts-info").textContent =
    `E_stored=${df.stored_energy_J.toFixed(1)}J | stroke=${df.stroke_mm.toFixed(1)}mm`;
  renderBeamY(document.getElementById("cv-beam-y"), state.result);
  invalidateChartsCache(document.getElementById("cv-charts"));
  renderScorecard(state.result);
  renderSummarySidebar(state.result);
}

function renderFrame() {
  if (!state.result) return;
  const cyc = computeCycleSnapshot(state.result, state.cycle);
  document.getElementById("cycle-readout").textContent =
    `${cyc.phaseName} | draw ${cyc.drawMm.toFixed(1)} mm | tilt ${cyc.tiltDeg.toFixed(1)}°`;

  renderTopXY(document.getElementById("cv-top-xy"), state.result, cyc);
  renderSideXZ(document.getElementById("cv-side-xz"), state.result, cyc);
  renderLatchXZ(document.getElementById("cv-latch-xz"), state.result, cyc);
  renderCharts(document.getElementById("cv-charts"), state.result, cyc);
}

function renderAll() {
  renderStatic();
  renderFrame();
}

function renderSummarySidebar(res) {
  const s = res.summary;
  const rows = [
    ["Peak hook", `${(s.peak_hook_N ?? 0).toFixed(0)} N`],
    ["Stored energy", `${(s.stored_energy_J ?? 0).toFixed(1)} J`],
    ["Limb strain", `${(s.limb_strain_pct ?? 0).toFixed(2)} %`],
    ["Brace string x", `${(s.brace_x_B ?? 0).toFixed(1)} mm`],
    ["Flank (concept)", `${(s.carriage_max_flank_MPa ?? 0).toFixed(1)} MPa`],
    ["Flank (Winkler)", `${(s.beam_worst_flank_MPa ?? 0).toFixed(1)} MPa`],
    ["Hand force", `${(s.max_hand_force_N ?? 0).toFixed(1)} N`],
    ["Lever @ draw", `${(s.full_draw_lever_deg ?? 0).toFixed(1)} °`],
    ["Stowed tilt / z", `${(s.stowed_tilt_deg ?? 0).toFixed(1)}° / ${(s.stowed_top_z_B ?? 0).toFixed(1)} mm`],
    ["Nut-sear / Hertz", `${(s.latch_N_ns_N ?? 0).toFixed(0)} N / ${(s.latch_hertz_MPa ?? 0).toFixed(0)} MPa`],
    ["Trig pull / break", `${(s.latch_trigger_pull_N ?? 0).toFixed(1)} N @ ${(s.latch_sear_break_deg ?? 0).toFixed(1)}°`],
    ["Latch cap / rel", `${s.latch_captured} / ${s.latch_released}`],
  ];
  document.getElementById("summary-metrics").innerHTML = rows
    .map(([k, v]) => `<span class="k">${k}</span><span class="v">${v}</span>`)
    .join("");

  const tele = Object.entries(res.timings_ms)
    .map(([k, ms]) => `${k}: ${ms.toFixed(1)} ms ${res.cache_hits[k] ? "(cache)" : "(run)"}`)
    .join("<br>");
  document.getElementById("dag-telemetry").innerHTML = tele;
}

async function runTwin() {
  const badge = document.getElementById("status-badge");
  badge.textContent = "Running…";
  badge.className = "badge";
  const req = { preset: state.currentPreset, overrides: JSON.parse(JSON.stringify(state.overrides)) };
  const resp = await fetch("/api/run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  if (!resp.ok) {
    badge.textContent = "Error";
    badge.className = "badge fail";
    return;
  }
  state.result = await resp.json();
  // What the panels now show, for the 3D view (view_switch.js): same preset, same overrides.
  window.PX2_APP = { lastRun: req };
  window.dispatchEvent(new CustomEvent("px2:run", { detail: req }));
  document.getElementById("cad-badge").textContent = `CAD: ${state.result.cad_version}`;
  const fails = state.result.summary.fail_count;
  const warns = state.result.summary.warn_count;
  badge.textContent = fails > 0 ? `${fails} FAIL, ${warns} WARN` : `${warns} WARN, 0 FAIL`;
  badge.className = fails > 0 ? "badge fail" : (warns > 0 ? "badge warn" : "badge ok");
  buildControls();
  renderAll();
}

function tick(ts) {
  if (!state.playing) return;
  if (!state.lastTs) state.lastTs = ts;
  const dt = (ts - state.lastTs) / 1000;
  state.lastTs = ts;
  state.cycle = (state.cycle + dt * 0.08) % 1.0;
  document.getElementById("cycle-slider").value = String(state.cycle);
  renderFrame();
  state.rafId = requestAnimationFrame(tick);
}

async function init() {
  initLatchLayers(); // VIS-07: layer view of the latch card; static CAD/spec data, independent of the run
  const resp = await fetch("/api/presets");
  const data = await resp.json();
  state.presets = data.presets;

  const sel = document.getElementById("preset-select");
  for (const name of data.names) {
    const opt = document.createElement("option");
    opt.value = name;
    opt.textContent = name;
    sel.appendChild(opt);
  }
  sel.value = state.currentPreset;
  sel.addEventListener("change", () => {
    state.currentPreset = sel.value;
    state.overrides = {};
    runTwin();
  });

  document.getElementById("btn-reset").addEventListener("click", () => {
    state.overrides = {};
    runTwin();
  });
  document.getElementById("btn-run").addEventListener("click", () => runTwin());

  const slider = document.getElementById("cycle-slider");
  slider.addEventListener("input", () => {
    state.cycle = Number(slider.value);
    scheduleFrameRender();
  });

  document.querySelectorAll(".phase-btns button").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.cycle = Number(btn.dataset.phase);
      slider.value = String(state.cycle);
      scheduleFrameRender();
    });
  });

  const playBtn = document.getElementById("btn-play");
  playBtn.addEventListener("click", () => {
    state.playing = !state.playing;
    playBtn.textContent = state.playing ? "Pause" : "Play";
    state.lastTs = 0;
    if (state.playing) state.rafId = requestAnimationFrame(tick);
  });

  observeCanvas(document.getElementById("cv-top-xy"), scheduleFrameRender);
  observeCanvas(document.getElementById("cv-side-xz"), scheduleFrameRender);
  observeCanvas(document.getElementById("cv-latch-xz"), scheduleFrameRender);
  const cvBeamY = document.getElementById("cv-beam-y");
  observeCanvas(cvBeamY, () => {
    if (state.result) renderBeamY(cvBeamY, state.result);
  });
  const cvCharts = document.getElementById("cv-charts");
  observeCanvas(cvCharts, () => {
    invalidateChartsCache(cvCharts);
    scheduleFrameRender();
  });
  await runTwin();
}

init();
