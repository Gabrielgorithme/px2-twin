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

  // PERF-1 checks:
  // 1. 60 sample steps with a part selected (drawers closed): 0 new materials, 0 looks.apply, 0 hidden-drawer DOM mutations
  const snapTreeTags = () => [...document.querySelectorAll("#tree li[data-node]")].map((li) => {
    const m = li.querySelector(".efmark");
    return {
      node: li.dataset.node,
      exists: !!m,
      cls: m?.className || "",
      text: m?.textContent || "",
      dataU: m?.dataset?.u || "",
      bg: m?.style?.background || "",
      color: m?.style?.color || "",
      title: m?.title || "",
    };
  });
  const setDrawer = (side, open) => {
    const isOpen = document.body.classList.contains(`open-${side}`);
    if (isOpen !== open) document.querySelector(`.drawer-btn[data-drawer="${side}"]`)?.click();
  };

  setDrawer("left", false);
  setDrawer("right", false);
  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  await wait(100);
  const selNode = S.byNode["LeftCam#1"] ? "LeftCam#1" : S.parts[0].node;
  V.select(selNode);
  for (let k = 0; k < 5; k++) V.setSample(steps60[k]);
  perf.watchDom(DOM_IDS);
  perf.reset();
  const mats0 = S.looks.materialsCreated;
  for (const idx of steps60) V.setSample(idx);
  const selRep = perf.report();
  const selDom = perf.domCounts();
  const selMatsCreated = S.looks.materialsCreated - mats0;
  V.select(null);

  const selected60Steps = {
    selected: selNode,
    new_materials: selMatsCreated,
    looks_apply_calls: selRep.counts["looks.apply"] || 0,
    hook_frame_per_step: +((selRep.counts["hook:frame"] || 0) / steps60.length).toFixed(3),
    dom_mutations: {
      "#tree": selDom["tree"] || 0,
      "#effort-legend": selDom["effort-legend"] || 0,
      "#effort-panel": selDom["effort-panel"] || 0,
      "#ws-contour": +((selDom["ws-contour"] || 0) / steps60.length).toFixed(3),
    },
  };

  // 2. Open Parts & Inspect drawers after hidden sweep -> parity with full repaint
  setDrawer("left", false);
  setDrawer("right", false);
  V.select(selNode);
  const sweepSamples = [steps60[5], steps60[12], steps60[20], steps60[25]];
  for (const idx of sweepSamples) V.setSample(idx);
  setDrawer("left", true);
  setDrawer("right", true);
  const gotTree = snapTreeTags();
  const gotLegendHtml = document.getElementById("effort-legend")?.innerHTML || "";
  const gotPanelHtml = document.getElementById("effort-panel")?.innerHTML || "";

  S._legacyAppearance = true;
  try {
    V.refreshEffort();
  } finally {
    S._legacyAppearance = false;
  }
  const expTree = snapTreeTags();
  const expLegendHtml = document.getElementById("effort-legend")?.innerHTML || "";
  const expPanelHtml = document.getElementById("effort-panel")?.innerHTML || "";
  const treeMismatches = [];
  for (let k = 0; k < expTree.length; k++) {
    const a = gotTree[k];
    const b = expTree[k];
    if (JSON.stringify(a) !== JSON.stringify(b)) treeMismatches.push({ got: a, exp: b });
  }
  setDrawer("left", false);
  setDrawer("right", false);
  V.select(null);

  // 3. Input burst coalescing (#tl-slider input + #ws-strip pointermove -> 1 setU/hook per animation frame)
  const nextRaf = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  V.setSample(steps60[0]);
  await nextRaf();
  perf.reset();
  const sl = document.getElementById("tl-slider");
  if (sl) {
    for (let k = 1; k <= 20; k++) {
      sl.value = String((0.1 + 0.02 * k).toFixed(4));
      sl.dispatchEvent(new Event("input", { bubbles: true }));
    }
  }
  await nextRaf();
  const sliderRep = perf.report();
  const sliderHooks = sliderRep.counts["hook:frame"] || 0;
  const sliderUOk = Math.abs(S.u - 0.5) < 1e-4;

  let stripHooks = 1;
  const strip = document.getElementById("ws-strip");
  const hadShotOpen = document.body.classList.contains("shot-open");
  if (strip && window.PX2WS?.plots?.strip?.[0]?.plot) {
    if (!hadShotOpen) document.body.classList.add("shot-open");
    const sr = strip.getBoundingClientRect();
    const pad = window.PX2WS.plots.strip[0].plot.o.pad;
    if (sr.width > pad.l + pad.r + 10) {
      perf.reset();
      const xStart = sr.left + pad.l + 2;
      const xSpan = sr.width - pad.l - pad.r - 4;
      strip.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, clientX: xStart, clientY: sr.top + 5, pointerId: 1 }));
      for (let k = 1; k <= 15; k++) {
        strip.dispatchEvent(new PointerEvent("pointermove", { bubbles: true, clientX: xStart + (xSpan * k) / 20, clientY: sr.top + 5, pointerId: 1 }));
      }
      strip.dispatchEvent(new PointerEvent("pointerup", { bubbles: true, clientX: xStart + 0.75 * xSpan, clientY: sr.top + 5, pointerId: 1 }));
      await nextRaf();
      stripHooks = perf.report().counts["hook:frame"] || 0;
    }
    if (!hadShotOpen) document.body.classList.remove("shot-open");
  }

  // 4. Same-run paired benchmark for targeted stages (refreshEffort, drawers closed, effort mode)
  for (const idx of steps60) V.setSample(idx);
  const bRounds = [];
  const aRounds = [];
  const benchOne = (legacy) => {
    S._legacyAppearance = legacy;
    for (let k = 0; k < 5; k++) V.setSample(steps60[k]);
    perf.reset();
    for (const idx of steps60) V.setSample(idx);
    const rep = perf.report();
    return (rep.stages["setU.refreshEffort"]?.total_ms || 0) / steps60.length;
  };
  try {
    for (let r = 0; r < 3; r++) {
      bRounds.push(benchOne(true));
      aRounds.push(benchOne(false));
    }
  } finally {
    S._legacyAppearance = false;
  }
  const medOf = (arr) => [...arr].sort((x, y) => x - y)[Math.floor(arr.length / 2)];
  const bMed = +medOf(bRounds).toFixed(3);
  const aMed = +medOf(aRounds).toFixed(3);
  const pairedPct = bMed > 0 ? +(((bMed - aMed) / bMed) * 100).toFixed(1) : 0;

  const perf1Checks = {
    selected_60_steps: selected60Steps,
    drawer_open_tree_parity: {
      checked: expTree.length,
      mismatches: treeMismatches.slice(0, 10),
    },
    drawer_open_right_parity: {
      legend_match: gotLegendHtml === expLegendHtml,
      panel_match: gotPanelHtml === expPanelHtml,
    },
    input_burst_coalescing: {
      slider_hooks: sliderHooks,
      slider_u_ok: sliderUOk,
      strip_hooks: stripHooks,
    },
    paired_targeted: {
      rounds: 3,
      steps: steps60.length,
      before_refresh_effort_ms: bMed,
      after_refresh_effort_ms: aMed,
      reduction_pct: pairedPct,
    },
  };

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
    perf1_checks: perf1Checks,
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
      scenOrbit.renderer_info.calls > 0 &&
      selMatsCreated === 0 &&
      selected60Steps.looks_apply_calls === 0 &&
      selected60Steps.hook_frame_per_step === 1 &&
      selected60Steps.dom_mutations["#tree"] === 0 &&
      selected60Steps.dom_mutations["#effort-legend"] === 0 &&
      selected60Steps.dom_mutations["#effort-panel"] === 0 &&
      selected60Steps.dom_mutations["#ws-contour"] <= 3 &&
      treeMismatches.length === 0 &&
      gotLegendHtml === expLegendHtml &&
      gotPanelHtml === expPanelHtml &&
      sliderHooks === 1 &&
      sliderUOk &&
      stripHooks === 1
    ) && consoleErrors.length === 0,
  };
}
