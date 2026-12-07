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
    renderer.shadowMap.needsUpdate = true;
    meshesPlusShadow = snap(true);
  }

  // Restore exact original state
  renderer.shadowMap.enabled = keepShadowEnabled;
  if (dirLight) dirLight.castShadow = keepCast;
  if (ground) ground.visible = keepGroundVis;
  looks.setOutlines(keepOutlines);
  renderer.info.autoReset = keepAutoReset;
  V.shadowDirty?.();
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
    total_cad_parts: S.parts.length,
    cast_shadow_parts: S.parts.filter((p) => p.mesh.visible && p.mesh.castShadow).length,
    omitted_small_parts: S.parts.filter((p) => !p.mesh.castShadow).length,
    visible_parts: S.parts.filter((p) => p.mesh.visible).length,
    outline_parts: S.parts.filter((p) => p.edges && p.edges.visible).length,
    triangles_total: base.triangles,
    triangles_meshes: meshesOnly.triangles,
    lines_outlines: withOutlines.lines,
  };
}

function measurePerf3Checks(V, renderer, gl, steps60, drawIdx) {
  const S = V.S;
  const looks = S.looks;
  const scene = looks.scene;
  const cam = V.camera;
  const target = V.controls.target;

  const smallParts = [];
  const badSmall = [];
  const badLarge = [];
  for (const p of S.parts) {
    const g = p.mesh.geometry;
    if (!g.boundingSphere) g.computeBoundingSphere();
    const r = g.boundingSphere?.radius ?? Infinity;
    if (r < 4) {
      smallParts.push({ node: p.node, product: p.product, radius_mm: +r.toFixed(4), castShadow: p.mesh.castShadow });
      if (p.mesh.castShadow !== false) badSmall.push(p.node);
    } else if (p.mesh.castShadow !== true) {
      badLarge.push(p.node);
    }
  }
  smallParts.sort((a, b) => b.radius_mm - a.radius_mm);
  const castShadowVisible = S.parts.filter((p) => p.mesh.visible && p.mesh.castShadow).length;

  const dirLight = scene.children.find((o) => o.isDirectionalLight && o.shadow);
  const ground = scene.getObjectByName("ground-shadow");
  const keepShadowEnabled = renderer.shadowMap.enabled;
  const keepAutoUpdate = renderer.shadowMap.autoUpdate;
  const keepCast = dirLight ? dirLight.castShadow : false;
  const keepGroundVis = ground ? ground.visible : false;
  const keepMapW = dirLight ? dirLight.shadow.mapSize.x : 1024;
  const keepMapH = dirLight ? dirLight.shadow.mapSize.y : 1024;
  const keepRadius = dirLight ? dirLight.shadow.radius : 4;
  const keepBias = dirLight ? dirLight.shadow.bias : -0.0004;
  const keepNormalBias = dirLight ? dirLight.shadow.normalBias : 0.6;
  const keepAutoReset = renderer.info.autoReset;
  const keepOutlines = looks.outlines;
  const keepLook = S.look;
  const keepCamPos = cam.position.clone();
  const keepTarget = target.clone();
  const keepUp = cam.up.clone();
  const keepNear = cam.near;
  const keepFar = cam.far;
  const keepVis = S.parts.map((p) => p.mesh.visible);

  let shadowPassCalls = 0;
  let mainPassCalls = 0;
  let dirtyTotalCalls = 0;
  let orbitDrawCallsPerStep = 0;
  let orbitShadowRenders = 0;
  let orbitDirtyFlags = 0;
  let boltMoveMarksDirty = false;
  let geomSwapMarksDirty = false;
  let poseShadowPixel = null;
  let hideShowShadowPixel = null;

  try {
    renderer.shadowMap.enabled = true;
    if (dirLight) {
      dirLight.castShadow = true;
      if (dirLight.shadow.mapSize.x < 1024 || dirLight.shadow.mapSize.y < 1024) {
        dirLight.shadow.mapSize.set(1024, 1024);
        dirLight.shadow.radius = 4;
        dirLight.shadow.bias = -0.0004;
        dirLight.shadow.normalBias = 0.6;
        if (dirLight.shadow.map) {
          dirLight.shadow.map.dispose();
          dirLight.shadow.map = null;
        }
      }
    }
    if (ground) ground.visible = true;

    // 1. Orbit of a still sample (60 steps): shadow-map render count = 0, draw calls drop by shadow pass
    V.setSample(drawIdx);
    V.draw();

    renderer.info.autoReset = true;
    V.draw();
    mainPassCalls = renderer.info.render.calls;

    V.shadowDirty?.();
    renderer.info.autoReset = false;
    renderer.info.reset();
    V.draw();
    dirtyTotalCalls = renderer.info.render.calls;
    shadowPassCalls = Math.max(0, dirtyTotalCalls - mainPassCalls);

    const zAxis = new THREE.Vector3(0, 0, 1);
    const off = new THREE.Vector3();
    let orbitCallsSum = 0;
    for (let k = 0; k < steps60.length; k++) {
      off.subVectors(cam.position, target).applyAxisAngle(zAxis, 0.03);
      cam.position.copy(target).add(off);
      cam.lookAt(target);
      cam.updateMatrixWorld();
      if (renderer.shadowMap.needsUpdate) orbitDirtyFlags++;
      renderer.info.autoReset = false;
      renderer.info.reset();
      V.draw();
      const calls = renderer.info.render.calls;
      orbitCallsSum += calls;
      if (calls > mainPassCalls) orbitShadowRenders++;
    }
    orbitDrawCallsPerStep = +(orbitCallsSum / steps60.length).toFixed(3);

    // 2. Bolt move in setU marks shadowDirty
    const launchIndices = S.payload.samples
      .map((s, i) => [s, i])
      .filter(([s]) => s.phase === "launch" && s.poses?.bolt)
      .map(([, i]) => i);
    if (launchIndices.length >= 2) {
      V.setSample(launchIndices[0]);
      V.draw();
      V.setSample(launchIndices[launchIndices.length - 1]);
      boltMoveMarksDirty = renderer.shadowMap.needsUpdate === true;
      V.draw();
    }

    // 3. Geometry swap watcher in drawNow (for future FE-DMESH)
    const swapPart = S.byNode["LeftCam#1"] || S.parts.find((p) => p.mesh.visible && p.mesh.castShadow);
    if (swapPart) {
      V.draw();
      renderer.info.autoReset = false;
      renderer.info.reset();
      V.draw();
      const cleanCalls = renderer.info.render.calls;
      const origGeom = swapPart.mesh.geometry;
      const tmpGeom = origGeom.clone();
      try {
        swapPart.mesh.geometry = tmpGeom;
        renderer.info.autoReset = false;
        renderer.info.reset();
        V.draw();
        const swapCalls = renderer.info.render.calls;
        geomSwapMarksDirty = swapCalls - cleanCalls === shadowPassCalls;
      } finally {
        swapPart.mesh.geometry = origGeom;
        tmpGeom.dispose();
        V.draw();
      }
    }

    // 4. Moving sample + hide/show part update ground shadow pixels (same-task render + readPixels)
    if (S.look !== "realistic") V.setLook("realistic");
    looks.setOutlines(false);
    const drawSamples = S.payload.samples
      .map((s, i) => [s, i])
      .filter(([s]) => s.phase === "draw")
      .map(([, i]) => i);
    const sampleA = drawSamples.length ? drawSamples[0] : steps60[0];
    const sampleB = drawSamples.length ? drawSamples[drawSamples.length - 1] : steps60[steps60.length - 1];

    const ray = new THREE.Raycaster();
    const w = gl.drawingBufferWidth;
    const h = gl.drawingBufferHeight;
    const readGroundPixel = (pt) => {
      const ndc = pt.clone().project(cam);
      const pxX = Math.max(0, Math.min(w - 1, Math.floor((ndc.x * 0.5 + 0.5) * w)));
      const pxY = Math.max(0, Math.min(h - 1, Math.floor((ndc.y * 0.5 + 0.5) * h)));
      const buf = new Uint8Array(4);
      gl.readPixels(pxX, pxY, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, buf);
      return { px: [pxX, pxY], rgb: [buf[0], buf[1], buf[2]] };
    };
    const maxRgbDiff = (a, b) => Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), Math.abs(a[2] - b[2]));
    const isUnobstructed = (pt, meshes) => {
      const ndc = pt.clone().project(cam);
      if (Math.abs(ndc.x) > 0.85 || Math.abs(ndc.y) > 0.85 || ndc.z < -1 || ndc.z > 1) return false;
      ray.setFromCamera(new THREE.Vector2(ndc.x, ndc.y), cam);
      const hits = ray.intersectObjects(meshes, false);
      const dGround = cam.position.distanceTo(pt);
      return !hits.length || hits[0].distance > dGround - 1.0;
    };
    const buildShadowGrid = (partMesh) => {
      const box = new THREE.Box3().setFromObject(partMesh);
      const P = box.getCenter(new THREE.Vector3());
      const L = dirLight.target.position.clone().sub(dirLight.position).normalize();
      const gz = ground ? ground.position.z : (S.parts.length ? -207 : 0);
      const t = (gz - P.z) / L.z;
      const G = P.clone().addScaledVector(L, t);
      cam.up.set(0, 0, 1);
      cam.position.set(G.x - 40, G.y + 160, gz + 200);
      target.copy(G);
      cam.near = 10;
      cam.far = 2000;
      cam.updateProjectionMatrix();
      V.controls.update();
      cam.updateMatrixWorld();
      const pts = [];
      for (let dx = -60; dx <= 60; dx += 15) {
        for (let dy = -60; dy <= 60; dy += 15) {
          pts.push(new THREE.Vector3(G.x + dx, G.y + dy, gz));
        }
      }
      return { G, pts };
    };

    const partMeshes = S.parts.map((p) => p.mesh);
    const movePart = S.byNode["ArmSpacer#1"] || S.byNode["LeftCam#1"] || S.parts.find((p) => p.mesh.castShadow && p.mesh.visible);
    if (movePart && dirLight && ground) {
      V.setSample(sampleA);
      const { pts } = buildShadowGrid(movePart.mesh);
      const clearA = pts.filter((pt) => isUnobstructed(pt, partMeshes.filter((m) => m.visible)));
      V.setSample(sampleB);
      const clearBoth = clearA.filter((pt) => isUnobstructed(pt, partMeshes.filter((m) => m.visible)));

      V.setSample(sampleA);
      V.draw();
      const readsA = clearBoth.map((pt) => readGroundPixel(pt));
      V.setSample(sampleB);
      V.draw();
      const readsB = clearBoth.map((pt) => readGroundPixel(pt));

      let best = { diff: -1 };
      for (let k = 0; k < clearBoth.length; k++) {
        const d = maxRgbDiff(readsA[k].rgb, readsB[k].rgb);
        if (d > best.diff) {
          best = {
            part: movePart.node,
            samples: [sampleA, sampleB],
            px: readsA[k].px,
            rgb_a: readsA[k].rgb,
            rgb_b: readsB[k].rgb,
            diff: d,
          };
        }
      }
      poseShadowPixel = best;
    }

    const hidePart = S.byNode["LeftCam#1"] || movePart;
    if (hidePart && dirLight && ground) {
      V.setSample(sampleA);
      const { pts } = buildShadowGrid(hidePart.mesh);
      const clearPts = pts.filter((pt) => isUnobstructed(pt, partMeshes.filter((m) => m.visible)));

      V.draw();
      const shownReads1 = clearPts.map((pt) => readGroundPixel(pt));

      const cb = document.querySelector(`#tree li[data-node="${CSS.escape(hidePart.node)}"] input[type="checkbox"]`);
      const setVis = (on) => {
        if (cb && cb.checked !== on) cb.click();
        else V.setPartVisible?.(hidePart, on);
      };

      setVis(false);
      V.draw();
      const hiddenReads = clearPts.map((pt) => readGroundPixel(pt));

      setVis(true);
      V.draw();
      const shownReads2 = clearPts.map((pt) => readGroundPixel(pt));

      let best = { hide_diff: -1 };
      for (let k = 0; k < clearPts.length; k++) {
        const hd = maxRgbDiff(shownReads1[k].rgb, hiddenReads[k].rgb);
        const rd = maxRgbDiff(shownReads1[k].rgb, shownReads2[k].rgb);
        if (hd > best.hide_diff) {
          best = {
            part: hidePart.node,
            px: shownReads1[k].px,
            rgb_shown_1: shownReads1[k].rgb,
            rgb_hidden: hiddenReads[k].rgb,
            rgb_shown_2: shownReads2[k].rgb,
            hide_diff: hd,
            restore_diff: rd,
          };
        }
      }
      hideShowShadowPixel = best;
    }
  } finally {
    renderer.info.autoReset = keepAutoReset;
    renderer.shadowMap.autoUpdate = keepAutoUpdate;
    renderer.shadowMap.enabled = keepShadowEnabled;
    if (dirLight) {
      dirLight.castShadow = keepCast;
      dirLight.shadow.mapSize.set(keepMapW, keepMapH);
      dirLight.shadow.radius = keepRadius;
      dirLight.shadow.bias = keepBias;
      dirLight.shadow.normalBias = keepNormalBias;
      if (dirLight.shadow.map && !keepShadowEnabled) {
        dirLight.shadow.map.dispose();
        dirLight.shadow.map = null;
      }
    }
    if (ground) ground.visible = keepGroundVis;
    S.parts.forEach((p, idx) => {
      V.setPartVisible?.(p, keepVis[idx]);
      const cb = document.querySelector(`#tree li[data-node="${CSS.escape(p.node)}"] input[type="checkbox"]`);
      if (cb) cb.checked = keepVis[idx];
    });
    cam.position.copy(keepCamPos);
    target.copy(keepTarget);
    cam.up.copy(keepUp);
    cam.near = keepNear;
    cam.far = keepFar;
    cam.updateProjectionMatrix();
    V.controls.update();
    cam.updateMatrixWorld();
    looks.setOutlines(keepOutlines);
    if (S.look !== keepLook) V.setLook(keepLook);
    V.setSample(drawIdx);
    V.shadowDirty?.();
    V.draw();
  }

  return {
    preserve_drawing_buffer: gl.getContextAttributes()?.preserveDrawingBuffer ?? null,
    auto_update_is_false: keepAutoUpdate === false,
    small_parts_ok: badSmall.length === 0 && badLarge.length === 0 && smallParts.length > 0,
    omitted_count: smallParts.length,
    omitted_largest_5: smallParts.slice(0, 5),
    cast_shadow_visible: castShadowVisible,
    main_pass_calls: mainPassCalls,
    dirty_total_calls: dirtyTotalCalls,
    shadow_pass_calls: shadowPassCalls,
    orbit_draw_calls_per_step: orbitDrawCallsPerStep,
    orbit_draw_calls_drop: +(dirtyTotalCalls - orbitDrawCallsPerStep).toFixed(3),
    orbit_shadow_renders: orbitShadowRenders,
    orbit_dirty_flags: orbitDirtyFlags,
    bolt_move_marks_dirty: boltMoveMarksDirty,
    geom_swap_marks_dirty: geomSwapMarksDirty,
    pose_shadow_pixel: poseShadowPixel,
    hide_show_shadow_pixel: hideShowShadowPixel,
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

  const perf3Checks = measurePerf3Checks(V, renderer, gl, steps60, drawIdx);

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
    perf3_checks: perf3Checks,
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
      stripHooks === 1 &&
      perf3Checks.preserve_drawing_buffer === true &&
      perf3Checks.auto_update_is_false &&
      perf3Checks.small_parts_ok &&
      perf3Checks.orbit_shadow_renders === 0 &&
      perf3Checks.orbit_dirty_flags === 0 &&
      perf3Checks.orbit_draw_calls_drop === perf3Checks.shadow_pass_calls &&
      perf3Checks.shadow_pass_calls === perf3Checks.cast_shadow_visible &&
      perf3Checks.bolt_move_marks_dirty &&
      perf3Checks.geom_swap_marks_dirty &&
      (perf3Checks.pose_shadow_pixel?.diff ?? 0) >= 15 &&
      (perf3Checks.hide_show_shadow_pixel?.hide_diff ?? 0) >= 15 &&
      (perf3Checks.hide_show_shadow_pixel?.restore_diff ?? 999) <= 1
    ) && consoleErrors.length === 0,
  };
}
