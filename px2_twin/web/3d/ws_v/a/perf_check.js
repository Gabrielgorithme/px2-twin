// PERF-0 headless self-check (?build=p2_pick&perfcheck=1): numbers only, no screenshots.
// Measures 5 warm-up + 60 sample steps (setSample + sync draw + 1 px readPixels) across:
//   A: colours off (realistic look)
//   B: effort colours
//   C: FE stress on (real demo field)
// plus 60 orbit steps on a still sample, and the draw-call split (meshes / outlines / shadow pass).
import * as THREE from "three";
import { perf } from "../../perf.js";

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const DOM_IDS = ["tree", "effort-legend", "effort-panel", "ws-contour", "labels"];
const GL_KEYS = ["bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D", "compileShader"];

function stats(arr) {
  if (!arr || !arr.length) return { median_ms: 0, p95_ms: 0, mean_ms: 0 };
  const s = [...arr].sort((a, b) => a - b);
  const q = (f) => s[Math.min(s.length - 1, Math.floor(f * s.length))];
  const mean = s.reduce((a, b) => a + b, 0) / s.length;
  return {
    median_ms: +q(0.5).toFixed(3),
    p95_ms: +q(0.95).toFixed(3),
    mean_ms: +mean.toFixed(3),
  };
}

function measureScenario(V, renderer, gl, steps60, { isOrbit = false } = {}) {
  const px = new Uint8Array(4);
  const N = steps60.length;
  const warmIdx = [0, 1, 2, 3, 4].map((k) => steps60[Math.min(N - 1, k * 12)]);

  const cam = V.camera;
  const target = V.controls.target;
  const zAxis = new THREE.Vector3(0, 0, 1);
  const off = new THREE.Vector3();
  const orbitStep = () => {
    off.subVectors(cam.position, target).applyAxisAngle(zAxis, 0.03);
    cam.position.copy(target).add(off);
    cam.lookAt(target);
    cam.updateMatrixWorld();
  };

  // 5 warm-up steps
  if (!isOrbit) V.setSample(steps60[N - 1]);
  for (const idx of warmIdx) {
    if (isOrbit) orbitStep();
    else V.setSample(idx);
    V.draw();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  }
  if (!isOrbit) {
    // Ensure step 0 triggers sample change (idx !== S.lastIdx)
    V.setSample(steps60[N - 1]);
    V.draw();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  }

  perf.watchDom(DOM_IDS);
  perf.spyGl(gl);
  perf.reset();

  const wholeSamples = [];
  const scriptSamples = [];
  const readSamples = [];
  const stageSamples = {};
  let prevRep = perf.report();

  try {
    for (let k = 0; k < N; k++) {
      const idx = steps60[k];
      const t0 = performance.now();
      if (isOrbit) orbitStep();
      else V.setSample(idx);
      V.draw();
      const tBeforeRead = performance.now();
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
      const t1 = performance.now();

      const curRep = perf.report();
      const wholeMs = t1 - t0;
      const readMs = t1 - tBeforeRead;
      const curRender = curRep.stages["draw.render"]?.total_ms || 0;
      const prevRender = prevRep.stages["draw.render"]?.total_ms || 0;
      const renderMs = curRender - prevRender;

      wholeSamples.push(wholeMs);
      scriptSamples.push(Math.max(0, wholeMs - renderMs - readMs));
      readSamples.push(renderMs + readMs);

      for (const [name, info] of Object.entries(curRep.stages)) {
        const prevMs = prevRep.stages[name]?.total_ms || 0;
        (stageSamples[name] ||= []).push(Math.max(0, info.total_ms - prevMs));
      }
      prevRep = curRep;
    }
  } finally {
    var glFinal = perf.unspyGl() || {};
  }

  const finalRep = perf.report();
  const domFinal = perf.domCounts();

  const stagesOut = {};
  for (const [name, info] of Object.entries(finalRep.stages)) {
    const arr = stageSamples[name] || [];
    while (arr.length < N) arr.unshift(0);
    stagesOut[name] = {
      ...stats(arr),
      calls_per_step: +(info.calls / N).toFixed(3),
    };
  }

  const countsPerStep = {};
  for (const [k, v] of Object.entries(finalRep.counts)) {
    if (k.startsWith("gl:")) continue;
    countsPerStep[k] = +(v / N).toFixed(3);
  }
  if (!("hook:frame" in countsPerStep)) countsPerStep["hook:frame"] = 0;
  if (!("looks.apply" in countsPerStep)) countsPerStep["looks.apply"] = 0;

  const domPerStep = {};
  for (const id of DOM_IDS) {
    domPerStep[`#${id}`] = +((domFinal[id] || 0) / N).toFixed(3);
  }

  const glPerStep = {};
  for (const k of GL_KEYS) {
    glPerStep[k] = +((glFinal[k] || 0) / N).toFixed(3);
  }

  const info = renderer.info;
  return {
    steps: N,
    whole_step: stats(wholeSamples),
    script_part: stats(scriptSamples),
    render_finish: stats(readSamples),
    stages: stagesOut,
    counts_per_step: countsPerStep,
    dom_mutations_per_step: domPerStep,
    gl_uploads_per_step: glPerStep,
    renderer_info: {
      calls: info.render.calls,
      triangles: info.render.triangles,
      programs: info.programs ? info.programs.length : 0,
      geometries: info.memory.geometries,
      textures: info.memory.textures,
    },
  };
}

function measureDrawCallSplit(V, renderer) {
  const S = V.S;
  const looks = S.looks;
  const scene = looks.scene;
  const keepOutlines = looks.outlines;
  const keepShadowEnabled = renderer.shadowMap.enabled;
  const keepAutoReset = renderer.info.autoReset;

  const dirLight = scene.children.find((o) => o.isDirectionalLight && o.shadow);
  const ground = scene.getObjectByName("ground-shadow");
  const keepCast = dirLight ? dirLight.castShadow : false;
  const keepGroundVis = ground ? ground.visible : false;

  const snap = (includeShadowPass = false) => {
    if (includeShadowPass) {
      renderer.info.autoReset = false;
      renderer.info.reset();
    } else {
      renderer.info.autoReset = true;
    }
    V.draw();
    const out = {
      calls: renderer.info.render.calls,
      triangles: renderer.info.render.triangles,
      lines: renderer.info.render.lines,
    };
    renderer.info.autoReset = keepAutoReset;
    return out;
  };

  // 1. As currently configured (main pass, matching renderer_info.calls, plus shadow pass if active)
  const base = snap(false);
  const baseWithShadows = snap(true);

  // 2. Outlines off, shadows off
  looks.setOutlines(false);
  renderer.shadowMap.enabled = false;
  if (ground) ground.visible = false;
  const meshesOnly = snap(false);

  // 3. Outlines on, shadows off
  looks.setOutlines(true);
  const withOutlines = snap(false);

  // 4. Meshes + shadow pass (outlines off, shadows forced on, autoReset=false so shadow pass calls are included)
  looks.setOutlines(false);
  let meshesPlusGround = meshesOnly;
  let meshesPlusShadow = meshesOnly;
  if (dirLight) {
    renderer.shadowMap.enabled = true;
    dirLight.castShadow = false;
    if (ground) ground.visible = true;
    meshesPlusGround = snap(true);
    dirLight.castShadow = true;
    meshesPlusShadow = snap(true);
  }

  // Restore exact original state
  renderer.shadowMap.enabled = keepShadowEnabled;
  if (dirLight) dirLight.castShadow = keepCast;
  if (ground) ground.visible = keepGroundVis;
  looks.setOutlines(keepOutlines);
  renderer.info.autoReset = keepAutoReset;
  V.draw();

  const outlinesCalls = Math.max(0, withOutlines.calls - meshesOnly.calls);
  const groundCallsIfEnabled = Math.max(0, meshesPlusGround.calls - meshesOnly.calls);
  const shadowPassIfEnabled = Math.max(0, meshesPlusShadow.calls - meshesPlusGround.calls);
  const shadowPassActive = Math.max(0, baseWithShadows.calls - base.calls);

  return {
    shadows_enabled: keepShadowEnabled,
    outlines_enabled: keepOutlines,
    total_calls: baseWithShadows.calls,
    main_pass_calls: base.calls,
    meshes_calls: meshesOnly.calls,
    outlines_calls: outlinesCalls,
    ground_calls_if_enabled: groundCallsIfEnabled,
    shadow_pass_calls_active: shadowPassActive,
    shadow_pass_calls_if_enabled: shadowPassIfEnabled,
    total_calls_if_shadows_enabled: meshesOnly.calls + outlinesCalls + groundCallsIfEnabled + shadowPassIfEnabled,
    cast_shadow_parts: S.parts.filter((p) => p.mesh.visible && p.mesh.castShadow).length,
    visible_parts: S.parts.filter((p) => p.mesh.visible).length,
    outline_parts: S.parts.filter((p) => p.edges && p.edges.visible).length,
    triangles_total: base.triangles,
    triangles_meshes: meshesOnly.triangles,
    lines_outlines: withOutlines.lines,
  };
}

export async function runPerfCheck() {
  const V = window.PX2V;
  const S = V.S;
  const renderer = S.looks.renderer;
  const gl = renderer.getContext();
  const err0 = S.consoleErrors.length;
  const N = S.payload.samples.length;
  const steps60 = Array.from({ length: 60 }, (_, k) => Math.floor((k * (N - 1)) / 59));
  const dbg = gl.getExtension("WEBGL_debug_renderer_info");
  const gpu = String(dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
  const drawBuf = renderer.getDrawingBufferSize(new THREE.Vector2());

  perf.on = true;

  // Scenario A: colours off (realistic look)
  document.querySelector('#va-colour [data-colour="materials"]')?.click();
  if (S.look !== "realistic") V.setLook("realistic");
  await wait(120);
  const scenA = measureScenario(V, renderer, gl, steps60);

  // Scenario B: effort colours
  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  await wait(120);
  const scenB = measureScenario(V, renderer, gl, steps60);

  // Scenario C: FE stress on, real demo field
  document.querySelector('#va-colour [data-colour="fe"]')?.click();
  for (let k = 0; k < 200; k++) {
    await wait(50);
    if (S.feStressOn && S.feStress?.state["SliderBody_MidPlateV2#1"]?.kind === "fe" && S.feStress?.scales) break;
  }
  await wait(100);
  const feActive = S.feStress?.state["SliderBody_MidPlateV2#1"]?.kind === "fe";
  const scenC = measureScenario(V, renderer, gl, steps60);

  // Orbit: 60 steps on a still sample (keep effort colours or current; use effort for consistent still pose)
  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  await wait(100);
  const drawIdx = steps60[Math.floor(steps60.length / 2)];
  V.setSample(drawIdx);
  V.draw();
  const scenOrbit = measureScenario(V, renderer, gl, steps60, { isOrbit: true });

  // Draw-call split on still sample
  const drawSplit = measureDrawCallSplit(V, renderer);

  const consoleErrors = S.consoleErrors.slice(err0);
  return {
    build: S.run?.build?.build || "p2_pick",
    viewport: [innerWidth, innerHeight],
    drawing_buffer: [drawBuf.x, drawBuf.y],
    pixel_ratio: renderer.getPixelRatio(),
    small: V.small,
    gpu,
    shadows_enabled: renderer.shadowMap.enabled,
    n_samples_timeline: N,
    warmup: 5,
    steps: 60,
    scenarios: {
      colours_off: scenA,
      effort: scenB,
      fe_stress: scenC,
      orbit: scenOrbit,
    },
    draw_call_split: drawSplit,
    console_errors: consoleErrors,
    pass: !!(
      feActive &&
      scenA.whole_step.median_ms >= 0 &&
      scenB.whole_step.median_ms >= 0 &&
      scenC.whole_step.median_ms >= 0 &&
      scenOrbit.whole_step.median_ms >= 0 &&
      scenA.renderer_info.calls > 0 &&
      scenB.renderer_info.calls > 0 &&
      scenC.renderer_info.calls > 0 &&
      scenOrbit.renderer_info.calls > 0
    ) && consoleErrors.length === 0,
  };
}
