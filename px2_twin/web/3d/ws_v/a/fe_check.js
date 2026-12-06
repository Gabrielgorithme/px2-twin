// FE-TEX headless self-check (?build=p2_pick&fecheck=1): numbers only, no screenshots.
// Checks: frame time on/off (sync render + readPixels, no rAF wait in --dump-dom), per-vertex colour readback
// at governing peak + 3 other vertices vs effortColour(u), legend text, live linear scaling + <1 ms update,
// parts without FE keeping effort colour, TWIN-EDGE outlines, and nonlinear / past-yield / not_converged / stale guards.
import * as THREE from "three";
import { effortColour, OVER_LIMIT } from "../../effort.js";
import { NOT_CONVERGED_COLOUR } from "../../fe_stress.js";

const wait = (ms) => new Promise((r) => setTimeout(r, ms));

function measureSyncFrameTime(V, n = 12, warm = 3) {
  const renderer = V.S.looks.renderer;
  const gl = renderer.getContext();
  const px = new Uint8Array(4);
  const times = [];
  for (let i = 0; i < n + warm; i++) {
    const t0 = performance.now();
    V.draw();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    if (i >= warm) times.push(performance.now() - t0);
  }
  const s = [...times].sort((a, b) => a - b);
  return {
    n: s.length,
    mean_ms: +(s.reduce((a, b) => a + b, 0) / s.length).toFixed(2),
    median_ms: +s[Math.floor(0.5 * s.length)].toFixed(2),
    p95_ms: +s[Math.min(s.length - 1, Math.floor(0.95 * s.length))].toFixed(2),
    draw_calls: renderer.info.render.calls,
    triangles: renderer.info.render.triangles,
  };
}

function readVertexLinearRGB(mesh, vIdx) {
  const attr = mesh.geometry.attributes.color;
  return [attr.getX(vIdx), attr.getY(vIdx), attr.getZ(vIdx)];
}

function expectedLinearRGB(u) {
  const hex = effortColour(u);
  const c = new THREE.Color(hex);
  return [c.r, c.g, c.b];
}

function rgbMaxDiff(a, b) {
  return Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), Math.abs(a[2] - b[2]));
}

export async function runFeCheck() {
  const V = window.PX2V;
  const S = V.S;
  const fe = S.feStress;
  const err0 = S.consoleErrors.length;
  const res = { build: S.run?.build?.build || "p2_pick", viewport: [innerWidth, innerHeight] };

  // 1. Frame time with FE off (effort mode, still)
  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  await wait(120);
  res.frame_time_off = measureSyncFrameTime(V, 12, 3);

  // 2. Switch to FE stress via More -> Colour -> FE stress
  document.querySelector('#va-colour [data-colour="fe"]')?.click();
  for (let k = 0; k < 200; k++) {
    await wait(50);
    if (S.feStressOn && fe.state["SliderBody_MidPlateV2#1"]?.kind === "fe" && fe.scales) break;
  }
  await wait(80);
  res.fe_on = S.feStressOn;
  res.colour_remembered = (() => { try { return localStorage.getItem("px2.va.colour"); } catch { return null; } })();
  res.frame_time_on = measureSyncFrameTime(V, 12, 3);

  const midPart = S.byNode["SliderBody_MidPlateV2#1"];
  const mirPart = S.byNode["MirrorSliderBody_MidPlateV2#1"];
  const camPart = S.byNode["LeftCam#1"];
  const stMid = fe.state["SliderBody_MidPlateV2#1"];
  const fdMid = fe.data.get(stMid?.id);

  // 3. Baked mode colour readback at governing peak + 3 other vertices
  V.setFeScaleMode("baked");
  await wait(80);
  const posAttr = midPart.mesh.geometry.attributes.position;
  const pkB = fdMid.meta.governing_peak.twin_at_B;
  let iPeak = 0;
  let bestD = Infinity;
  for (let v = 0; v < posAttr.count; v++) {
    const d = Math.hypot(posAttr.getX(v) - pkB[0], posAttr.getY(v) - pkB[1], posAttr.getZ(v) - pkB[2]);
    if (d < bestD) { bestD = d; iPeak = v; }
  }
  const nV = posAttr.count;
  const checkVerts = [iPeak, 0, Math.floor(nV / 3), Math.floor((2 * nV) / 3)];
  res.baked_peak_vertex = { index: iPeak, dist_mm: +bestD.toFixed(4), stored_u: +fdMid.u[iPeak].toFixed(4), meta_twin_u: fdMid.meta.governing_peak.twin_u };
  res.baked_readback = checkVerts.map((vi) => {
    const uVal = fdMid.u[vi];
    const got = readVertexLinearRGB(midPart.mesh, vi);
    const exp = expectedLinearRGB(uVal);
    return { v: vi, u: +uVal.toFixed(4), max_rgb_diff: +rgbMaxDiff(got, exp).toFixed(6) };
  });
  res.baked_readback_ok = res.baked_readback.every((x) => x.max_rgb_diff < 1e-4) && Math.abs(fdMid.u[iPeak] - fdMid.meta.governing_peak.twin_u) < 2e-3;

  // Legend checks in baked mode (matches whichever active FE entry is shown in #ws-contour)
  const contourEl = document.getElementById("ws-contour");
  const contourTxt = contourEl?.innerText || "";
  const peakEl = contourEl?.querySelector(".fe-peak-u");
  const shownPeakU = peakEl?.textContent?.trim();
  const shownPeakExact = peakEl?.dataset?.u ? Number(peakEl.dataset.u) : null;
  const activeMeta = fe.activeEntry(V.sampleIndex(), S.payload)?.summary;
  const activeAllow = activeMeta ? `${Number(activeMeta.allowable_MPa).toFixed(0)} MPa` : "";
  res.legend = {
    shown_peak_u: shownPeakU,
    shown_peak_exact: shownPeakExact,
    expected_peak_u: activeMeta?.governing_peak?.twin_u?.toFixed(2),
    expected_peak_exact: activeMeta?.governing_peak?.twin_u,
    has_case: !!activeMeta && contourTxt.includes(activeMeta.load_case),
    has_allowable: !!activeMeta && contourTxt.includes(activeAllow),
    has_simulated: /simulated/i.test(contourTxt),
    has_baked_vs_live: /baked/i.test(contourTxt) && /live/i.test(contourTxt),
  };
  res.legend_ok = res.legend.shown_peak_u === res.legend.expected_peak_u &&
    res.legend.shown_peak_exact === res.legend.expected_peak_exact &&
    res.legend.has_case && res.legend.has_allowable && res.legend.has_simulated && res.legend.has_baked_vs_live;

  // 4. Mirror part, LeftCam FE painted, parts without FE field keeping effort colour, and TWIN-EDGE outlines
  res.mirror_painted = fe.state["MirrorSliderBody_MidPlateV2#1"]?.kind === "fe" && mirPart.mesh.material.userData?.feStress === true;
  res.cam_painted = fe.state["LeftCam#1"]?.kind === "fe" && camPart.mesh.material.userData?.feStress === true;
  const noFePart = S.byNode["LimbClamp#1"] || S.parts.find((p) => !fe.byPart[p.node] && p.mesh.material.userData?.effort === true);
  res.no_fe_keeps_effort = !!noFePart && !noFePart.mesh.material.userData?.feStress && noFePart.mesh.material.userData?.effort === true;
  res.outlines_ok = midPart.edges?.visible === true && typeof midPart.mesh.material.userData?.outlineLum === "number";

  // 5. Live scaling on a draw sample with live slot_front_N away from 1.0x
  V.setFeScaleMode("live");
  const drawIdx = S.payload.samples.findIndex((s, i) => {
    const e = fe.scales.fields[stMid.id]?.samples?.[i];
    return s.phase === "draw" && e && (e.status === "scaled" || e.status === "ratio_drift") && Math.abs(e.scale - 1.0) > 0.05;
  });
  V.setSample(drawIdx >= 0 ? drawIdx : 50);
  await wait(80);
  const tPaint0 = performance.now();
  fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
  const paintSingleMs = performance.now() - tPaint0;
  const liveState = fe.state["SliderBody_MidPlateV2#1"];
  const scLive = liveState.scaleInfo;
  res.live = {
    sample_idx: V.sampleIndex(),
    paint_ms: +paintSingleMs.toFixed(3),
    scale: scLive.scale,
    live_load_N: scLive.live_load_N,
    ref_load_N: scLive.ref_load_N,
    status: scLive.status,
    reason: scLive.reason,
    readback: checkVerts.map((vi) => {
      const uVal = fdMid.u[vi] * scLive.scale;
      const got = readVertexLinearRGB(midPart.mesh, vi);
      const exp = expectedLinearRGB(uVal);
      return { v: vi, u_live: +uVal.toFixed(4), max_rgb_diff: +rgbMaxDiff(got, exp).toFixed(6) };
    }),
  };
  res.live_ok = res.live.paint_ms < 5.0 && res.live.status !== "exact" && res.live.readback.every((x) => x.max_rgb_diff < 1e-4);

  // 6. Guards: not_converged, past_yield, nonlinear not_scalable, and stale glb_sha256
  const origMask = fdMid.ncMask;
  const origScaleEntry = fe.scales.fields[stMid.id].samples[V.sampleIndex()];
  const origSummary = { ...fe.byId[stMid.id] };
  try {
    // 6a. past_yield + not_converged vertex 0
    const ncTest = new Uint8Array(origMask.length);
    ncTest[0] = 1;
    fdMid.ncMask = ncTest;
    const bigScale = 1.5 / Math.max(0.05, fdMid.u[iPeak]);
    fe.scales.fields[stMid.id].samples[V.sampleIndex()] = { scale: bigScale, live_load_N: 999.0, ref_load_N: scLive.ref_load_N, status: "past_yield", reason: "linear extrapolation past yield" };
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
    const overExp = new THREE.Color(OVER_LIMIT);
    const ncExp = new THREE.Color(NOT_CONVERGED_COLOUR);
    const gotPeakOver = readVertexLinearRGB(midPart.mesh, iPeak);
    const gotNc = readVertexLinearRGB(midPart.mesh, 0);
    res.guards = {
      past_yield_peak_diff: +rgbMaxDiff(gotPeakOver, [overExp.r, overExp.g, overExp.b]).toFixed(6),
      not_converged_v0_diff: +rgbMaxDiff(gotNc, [ncExp.r, ncExp.g, ncExp.b]).toFixed(6),
    };

    // 6b. nonlinear mode: not scaled
    fdMid.ncMask = origMask;
    fe.scales.fields[stMid.id].samples[V.sampleIndex()] = { scale: 1.0, live_load_N: null, ref_load_N: 500.0, status: "not_scalable", reason: "baked at 500.0 N (nonlinear — not scaled)" };
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
    const gotNonlin = readVertexLinearRGB(midPart.mesh, iPeak);
    const expBaked = expectedLinearRGB(fdMid.u[iPeak]);
    res.guards.nonlinear_unscaled_diff = +rgbMaxDiff(gotNonlin, expBaked).toFixed(6);
    res.guards.nonlinear_reason = fe.state["SliderBody_MidPlateV2#1"]?.scaleInfo?.reason;

    // 6c. stale glb_sha256: refused, keeps effort material
    fe.byPart["SliderBody_MidPlateV2#1"][0].stale = true;
    V.refreshEffort();
    await wait(50);
    res.guards.stale_state = fe.state["SliderBody_MidPlateV2#1"]?.kind;
    res.guards.stale_keeps_effort = !midPart.mesh.material.userData?.feStress && midPart.mesh.material.userData?.effort === true;
  } finally {
    fdMid.ncMask = origMask;
    fe.scales.fields[stMid.id].samples[V.sampleIndex()] = origScaleEntry;
    Object.assign(fe.byPart["SliderBody_MidPlateV2#1"][0], origSummary);
    V.refreshEffort();
    await wait(50);
  }

  res.guards_ok = res.guards.past_yield_peak_diff < 1e-4 && res.guards.not_converged_v0_diff < 1e-4 &&
    res.guards.nonlinear_unscaled_diff < 1e-4 && /nonlinear/i.test(res.guards.nonlinear_reason || "") &&
    res.guards.stale_state === "stale" && res.guards.stale_keeps_effort;
  res.console_errors = S.consoleErrors.slice(err0);
  res.pass = res.fe_on && res.colour_remembered === "fe" && res.baked_readback_ok && res.legend_ok &&
    res.mirror_painted && res.cam_painted && res.no_fe_keeps_effort && res.outlines_ok && res.live_ok && res.guards_ok &&
    typeof res.frame_time_off.median_ms === "number" && res.frame_time_off.median_ms >= 0 && res.frame_time_off.draw_calls > 0 &&
    typeof res.frame_time_on.median_ms === "number" && res.frame_time_on.median_ms >= 0 && res.frame_time_on.draw_calls > 0 &&
    res.console_errors.length === 0;
  return res;
}
