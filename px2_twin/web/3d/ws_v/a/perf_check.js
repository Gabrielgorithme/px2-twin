// PERF-0 / PERF-5 headless self-check (?build=p2_pick&perfcheck=1): numbers only, no screenshots.
// Measures 5+ warm-up + 60 sample steps (setSample + sync draw + 1 px readPixels) across:
//   A: colours off (realistic look)
//   B: effort colours
//   C: FE stress on (real demo fields)
//   D: FE stress on (synthetic 20-part / 100k+ vertex set from fe_check.js)
// plus E: scaleTest15 (15 parts x 40k verts, 12 single-load + 3 multi-load, 3 cases),
// 60 orbit steps on a still sample, draw-call split, interleaved same-run ratios, FE-LIVE, PERF-1, and PERF-3 checks.
import * as THREE from "three";
import { perf } from "../../perf.js";
import { FEStressView, basisTexture, patchFe } from "../../fe_stress.js";
import { isSoftwareRenderer } from "../../polish.js";
import { buildSyntheticSet, scaleTest15 } from "./fe_check.js";
import { measurePerf2Checks } from "./perf2_check.js";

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

function buildScenarioResult(N, wholeSamples, scriptSamples, readSamples, stageSamples, stageCalls, countsSum, domSum, glSum, infoSnap) {
  const stagesOut = {};
  for (const [name, calls] of Object.entries(stageCalls)) {
    const arr = stageSamples[name] || [];
    while (arr.length < N) arr.unshift(0);
    stagesOut[name] = {
      ...stats(arr),
      calls_per_step: +(calls / N).toFixed(3),
    };
  }

  const countsPerStep = {};
  for (const [k, v] of Object.entries(countsSum)) {
    if (k.startsWith("gl:") || k.startsWith("overlay:")) continue;
    countsPerStep[k] = +(v / N).toFixed(3);
  }
  if (!("hook:frame" in countsPerStep)) countsPerStep["hook:frame"] = 0;
  if (!("looks.apply" in countsPerStep)) countsPerStep["looks.apply"] = 0;

  const overlayAllocsPerStep = {
    geometries: +((countsSum["overlay:geometries"] || 0) / N).toFixed(3),
    materials: +((countsSum["overlay:materials"] || 0) / N).toFixed(3),
    labels: +((countsSum["overlay:labels"] || 0) / N).toFixed(3),
  };

  const domPerStep = {};
  for (const id of DOM_IDS) {
    domPerStep[`#${id}`] = +((domSum[id] || 0) / N).toFixed(3);
  }

  const glPerStep = {};
  for (const k of GL_KEYS) {
    glPerStep[k] = +((glSum[k] || 0) / N).toFixed(3);
  }

  return {
    steps: N,
    whole_step: stats(wholeSamples),
    script_part: stats(scriptSamples),
    render_finish: stats(readSamples),
    stages: stagesOut,
    counts_per_step: countsPerStep,
    overlay_allocations_per_step: overlayAllocsPerStep,
    dom_mutations_per_step: domPerStep,
    gl_uploads_per_step: glPerStep,
    renderer_info: infoSnap,
  };
}

function measureScenario(V, renderer, gl, steps, { isOrbit = false } = {}) {
  const px = new Uint8Array(4);
  const N = steps.length;
  const keepW = renderer.domElement.clientWidth || 1600;
  const keepH = renderer.domElement.clientHeight || 1000;
  const warmIdx = Array.from({ length: 5 }, (_, k) => steps[Math.min(N - 1, Math.floor((k * N) / 5))]);
  if (!isOrbit && V.S?.payload?.samples) {
    const seenPh = new Set();
    V.S.payload.samples.forEach((s, i) => {
      if (s?.phase && !seenPh.has(s.phase)) {
        seenPh.add(s.phase);
        if (!warmIdx.includes(i)) warmIdx.push(i);
      }
    });
  }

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

  renderer.setSize(320, 200, false);
  let glFinal = {};
  let finalRep;
  let domFinal;
  const wholeSamples = [];
  const scriptSamples = [];
  const readSamples = [];
  const stageSamples = {};
  try {
    if (!isOrbit) V.setSample(steps[N - 1]);
    for (const idx of warmIdx) {
      if (isOrbit) orbitStep();
      else V.setSample(idx);
      V.draw();
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    }
    if (!isOrbit) {
      V.setSample(steps[N - 1]);
      V.draw();
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    }

    perf.watchDom(DOM_IDS);
    perf.spyGl(gl);
    perf.reset();

    let prevRep = perf.report();

    try {
      for (let k = 0; k < N; k++) {
        const idx = steps[k];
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
      glFinal = perf.unspyGl() || {};
    }

    finalRep = perf.report();
    domFinal = perf.domCounts();
  } finally {
    renderer.setSize(keepW, keepH, false);
  }

  const stageCalls = {};
  for (const [name, info] of Object.entries(finalRep.stages)) stageCalls[name] = info.calls;
  const info = renderer.info;
  const infoSnap = {
    calls: info.render.calls,
    triangles: info.render.triangles,
    programs: info.programs ? info.programs.length : 0,
    geometries: info.memory.geometries,
    textures: info.memory.textures,
  };
  return buildScenarioResult(N, wholeSamples, scriptSamples, readSamples, stageSamples, stageCalls, finalRep.counts, domFinal, glFinal, infoSnap);
}

export function measureDrawCallSplit(V, renderer) {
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

async function preloadAllFeFields(fe, S, renderer) {
  if (!fe?.catalog?.fields?.length) return;
  const lvl = fe.detailLevel(renderer);
  const ps = [];
  for (const sum of fe.catalog.fields) {
    if (sum.stale) continue;
    if (fe.isDeformedPart(S.byNode[sum.part])) continue;
    const p = fe.ensureFieldData(sum, { level: lvl, priority: true });
    if (p) ps.push(p);
  }
  if (ps.length) await Promise.all(ps);
}

async function waitFeReady(S) {
  for (let k = 0; k < 200; k++) {
    await wait(50);
    const fe = S.feStress;
    if (
      S.feStressOn &&
      fe?.scales &&
      fe.feParts?.length > 0 &&
      fe.feParts.every((p) => fe.state[p.node]?.kind === "fe")
    ) {
      return true;
    }
  }
  return false;
}

export function createSyntheticFeSetup(V) {
  const S = V.S;
  const origFe = S.feStress;
  origFe?.restoreAll?.();
  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  V.refreshEffort();

  const syn = buildSyntheticSet(S);
  const synFe = new FEStressView({
    onReady: () => {
      S._feReadyGen = (S._feReadyGen || 0) + 1;
    },
  });
  for (const it of syn.items) {
    synFe.addField(it.summary, it.meta, it.u, it.flags, it.bases);
  }
  const nSamples = S.payload.samples.length;
  const expandedFields = {};
  for (const [fid, entry] of Object.entries(syn.scales.fields)) {
    const orig = entry.samples;
    expandedFields[fid] = {
      ...entry,
      samples: Array.from({ length: nSamples }, (_, i) => orig[i % orig.length]),
    };
  }
  synFe.scales = { fields: expandedFields };

  const activate = () => {
    origFe?.restoreAll?.();
    S.feStress = synFe;
    S._feReadyGen = (S._feReadyGen || 0) + 1;
    document.querySelector('#va-colour [data-colour="fe"]')?.click();
    V.refreshEffort();
  };

  const cleanup = () => {
    synFe.restoreAll();
    for (const it of syn.items) it.part.mesh.geometry.dispose();
    for (const m of synFe.mats.values()) m.dispose();
    S.feStress = origFe;
    S._feReadyGen = (S._feReadyGen || 0) + 1;
    document.querySelector('#va-colour [data-colour="effort"]')?.click();
    V.refreshEffort();
  };

  return { syn, synFe, origFe, activate, cleanup };
}

export async function runScale15Real(THREE_ref, renderer, opts = {}) {
  const extraTex = [];
  const sw = isSoftwareRenderer(renderer);
  const scaleOpts = sw
    ? { width: 64, height: 64, samples: 0, seg: 49, ...opts }
    : { width: 1920, height: 1080, samples: 4, seg: 199, ...opts };
  try {
    return await scaleTest15(THREE_ref, renderer, {
      ...scaleOpts,
      makeMaterial: (_nc, p, nVerts) => {
        const mode = p < 12 ? 1 : 2;
        const m = patchFe(new THREE_ref.MeshLambertMaterial({ color: 0xffffff, side: THREE_ref.DoubleSide, flatShading: true }), mode);
        if (mode === 1) {
          return { material: m, setScale: (s) => { m.userData.fe.uFeScale.value = s; } };
        }
        const bases = Array.from({ length: 3 }, (_, k) => {
          const b = new Float32Array(nVerts * 6);
          for (let v = 0; v < nVerts; v++) {
            b[6 * v] = 80 + k * 20;
            b[6 * v + 1] = -30;
            b[6 * v + 2] = 10;
            b[6 * v + 3] = 15;
          }
          return b;
        });
        const bt = basisTexture(bases, nVerts);
        extraTex.push(bt.tex);
        const U = m.userData.fe;
        U.uFeBasis.value = bt.tex;
        U.uFeK.value = 3;
        U.uFeTexW.value = bt.W;
        U.uFeInvAllow.value = 1 / 455;
        U.uFeW.value.set([0.7, 0.3, 0.2]);
        return { material: m, setScale: (s) => { U.uFeW.value[0] = s; } };
      },
    });
  } finally {
    for (const tx of extraTex) tx.dispose();
  }
}

function buildWarmIdx(steps, samples) {
  const N = steps.length;
  const warmIdx = Array.from({ length: 5 }, (_, k) => steps[Math.min(N - 1, Math.floor((k * N) / 5))]);
  if (samples) {
    const seenPh = new Set();
    samples.forEach((s, i) => {
      if (s?.phase && !seenPh.has(s.phase)) {
        seenPh.add(s.phase);
        if (!warmIdx.includes(i)) warmIdx.push(i);
      }
    });
  }
  return warmIdx;
}

function makeAcc() {
  return {
    wholeSamples: [],
    scriptSamples: [],
    readSamples: [],
    stageSamples: {},
    stageCalls: {},
    countsSum: {},
    domSum: {},
    glSum: {},
    infoSnap: null,
  };
}

async function measureInterleavedBCD(V, renderer, gl, steps30, synSetup) {
  const S = V.S;
  const { synFe, origFe } = synSetup;
  const px = new Uint8Array(4);
  const keepW = renderer.domElement.clientWidth || 1600;
  const keepH = renderer.domElement.clientHeight || 1000;
  const warmIdx = buildWarmIdx(steps30, S.payload?.samples);

  const warmMode = () => {
    V.setSample(steps30[steps30.length - 1]);
    for (const idx of warmIdx) {
      V.setSample(idx);
      V.draw();
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    }
    V.setLook("realistic");
    V.draw();
  };

  let feShaderPrograms = 0;
  let feActive = false;
  let synActive = false;
  const accs = { effort: makeAcc(), fe_stress: makeAcc(), fe_synthetic: makeAcc() };

  const runChunk = (chunk, acc) => {
    V.setSample(steps30[steps30.length - 1]);
    V.draw();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    V.setSample(chunk[0]);
    V.draw();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    V.setSample(steps30[steps30.length - 1]);
    V.draw();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);

    perf.watchDom(DOM_IDS);
    perf.spyGl(gl);
    perf.reset();
    let prevRep = perf.report();
    let glFinal = {};
    try {
      for (const idx of chunk) {
        const t0 = performance.now();
        V.setSample(idx);
        V.draw();
        const tBeforeRead = performance.now();
        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
        const t1 = performance.now();

        const curRep = perf.report();
        const wholeMs = t1 - t0;
        const readMs = t1 - tBeforeRead;
        const renderMs = (curRep.stages["draw.render"]?.total_ms || 0) - (prevRep.stages["draw.render"]?.total_ms || 0);
        acc.wholeSamples.push(wholeMs);
        acc.scriptSamples.push(Math.max(0, wholeMs - renderMs - readMs));
        acc.readSamples.push(renderMs + readMs);
        for (const [name, info] of Object.entries(curRep.stages)) {
          const prevMs = prevRep.stages[name]?.total_ms || 0;
          (acc.stageSamples[name] ||= []).push(Math.max(0, info.total_ms - prevMs));
        }
        prevRep = curRep;
      }
    } finally {
      glFinal = perf.unspyGl() || {};
    }
    const finalRep = perf.report();
    const domFinal = perf.domCounts();
    for (const [name, info] of Object.entries(finalRep.stages)) {
      acc.stageCalls[name] = (acc.stageCalls[name] || 0) + info.calls;
    }
    for (const [k, v] of Object.entries(finalRep.counts)) {
      acc.countsSum[k] = (acc.countsSum[k] || 0) + v;
    }
    for (const id of DOM_IDS) {
      acc.domSum[id] = (acc.domSum[id] || 0) + (domFinal[id] || 0);
    }
    for (const k of GL_KEYS) {
      acc.glSum[k] = (acc.glSum[k] || 0) + (glFinal[k] || 0);
    }
    const info = renderer.info;
    acc.infoSnap = {
      calls: info.render.calls,
      triangles: info.render.triangles,
      programs: info.programs ? info.programs.length : 0,
      geometries: info.memory.geometries,
      textures: info.memory.textures,
    };
  };

  try {
    // Warm up B (effort), C (real FE), and D (synthetic FE) across all phases & both looks at 320x200
    renderer.setSize(320, 200, false);
    synFe.restoreAll();
    S.feStress = origFe;
    S._feReadyGen = (S._feReadyGen || 0) + 1;
    document.querySelector('#va-colour [data-colour="effort"]')?.click();
    await wait(80);
    warmMode();
    const progBeforeFe = renderer.info.programs.length;

    await preloadAllFeFields(origFe, S, renderer);
    document.querySelector('#va-colour [data-colour="fe"]')?.click();
    V.refreshEffort();
    await waitFeReady(S);
    warmMode();
    feActive = S.feStress?.state["SliderBody_MidPlateV2#1"]?.kind === "fe";

    synSetup.activate();
    await waitFeReady(S);
    warmMode();
    feShaderPrograms = renderer.info.programs.length - progBeforeFe;
    synActive = synSetup.syn.items.every((it) => S.feStress?.state[it.part.node]?.kind === "fe");

    renderer.setSize(800, 500, false);
    const orders = [
      ["effort", "fe_stress", "fe_synthetic"],
      ["fe_stress", "fe_synthetic", "effort"],
      ["fe_synthetic", "effort", "fe_stress"],
    ];
    for (let round = 0; round < 3; round++) {
      const chunk = steps30.slice(round * 10, (round + 1) * 10);
      for (const mode of orders[round]) {
        if (mode === "effort") {
          synFe.restoreAll();
          S.feStress = origFe;
          S._feReadyGen = (S._feReadyGen || 0) + 1;
          document.querySelector('#va-colour [data-colour="effort"]')?.click();
          await wait(25);
          runChunk(chunk, accs.effort);
        } else if (mode === "fe_stress") {
          S.feStress = origFe;
          S._feReadyGen = (S._feReadyGen || 0) + 1;
          document.querySelector('#va-colour [data-colour="fe"]')?.click();
          await waitFeReady(S);
          runChunk(chunk, accs.fe_stress);
        } else {
          synSetup.activate();
          await waitFeReady(S);
          runChunk(chunk, accs.fe_synthetic);
        }
      }
    }
  } finally {
    renderer.setSize(keepW, keepH, false);
  }

  const N = steps30.length;
  const toSc = (a) => buildScenarioResult(N, a.wholeSamples, a.scriptSamples, a.readSamples, a.stageSamples, a.stageCalls, a.countsSum, a.domSum, a.glSum, a.infoSnap);
  const scenB = toSc(accs.effort);
  const scenC = toSc(accs.fe_stress);
  const scenD = toSc(accs.fe_synthetic);
  scenD.synthetic_meta = {
    n_parts: synSetup.syn.n_parts,
    total_verts: synSetup.syn.total_verts,
    label: synSetup.syn.items[0]?.summary.label,
  };

  const med = (a) => {
    const s = [...a].sort((x, y) => x - y);
    return s[Math.floor(s.length / 2)];
  };
  const bMed = med(accs.effort.wholeSamples);
  const cMed = med(accs.fe_stress.wholeSamples);
  const dMed = med(accs.fe_synthetic.wholeSamples);
  const sbMed = med(accs.effort.scriptSamples);
  const scMed = med(accs.fe_stress.scriptSamples);
  const sdMed = med(accs.fe_synthetic.scriptSamples);

  return {
    scenB,
    scenC,
    scenD,
    feShaderPrograms,
    feActive,
    synActive,
    sameRunRatios: {
      steps_per_condition: N,
      b_median_ms: +bMed.toFixed(3),
      c_median_ms: +cMed.toFixed(3),
      d_median_ms: +dMed.toFixed(3),
      fe_on_vs_off: +(cMed / Math.max(0.01, bMed)).toFixed(4),
      scen_d_vs_c: +(dMed / Math.max(0.01, cMed)).toFixed(4),
      script_b_median_ms: +sbMed.toFixed(3),
      script_c_median_ms: +scMed.toFixed(3),
      script_d_median_ms: +sdMed.toFixed(3),
      script_fe_on_vs_off: +(scMed / Math.max(0.01, sbMed)).toFixed(4),
      script_scen_d_vs_c: +(sdMed / Math.max(0.01, scMed)).toFixed(4),
      // PERF-FLAKE: the timed steps themselves, in measuring order per condition (reported only, not gated)
      raw_ms: {
        effort: accs.effort.wholeSamples.map((v) => +v.toFixed(1)),
        fe_stress: accs.fe_stress.wholeSamples.map((v) => +v.toFixed(1)),
        fe_synthetic: accs.fe_synthetic.wholeSamples.map((v) => +v.toFixed(1)),
      },
    },
  };
}

function deltaUploads(scOn, scOff) {
  const out = {};
  for (const k of ["bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D"]) {
    out[k] = +((scOn.gl_uploads_per_step[k] || 0) - (scOff.gl_uploads_per_step[k] || 0)).toFixed(3);
  }
  return out;
}

async function runPhonePerfCheck(V, renderer, gl, steps10, err0, drawBuf, gpu) {
  const S = V.S;
  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  await wait(80);
  const scenB = measureScenario(V, renderer, gl, steps10);

  await preloadAllFeFields(S.feStress, S, renderer);
  document.querySelector('#va-colour [data-colour="fe"]')?.click();
  V.refreshEffort();
  await waitFeReady(S);
  const feActive = S.feStress?.state["SliderBody_MidPlateV2#1"]?.kind === "fe";
  const detailLevel = S.feStress?.detailLevel?.(renderer) || "unknown";
  const scenC = measureScenario(V, renderer, gl, steps10);

  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  await wait(60);
  V.setSample(steps10[Math.floor(steps10.length / 2)]);
  V.draw();
  const scenOrbit = measureScenario(V, renderer, gl, steps10, { isOrbit: true });

  // Quick 10-step shadow-enabled orbit check on phone
  const dirLight = S.looks.scene.children.find((o) => o.isDirectionalLight && o.shadow);
  const ground = S.looks.scene.getObjectByName("ground-shadow");
  const keepSh = renderer.shadowMap.enabled;
  const keepCast = dirLight ? dirLight.castShadow : false;
  const keepGr = ground ? ground.visible : false;
  const keepAutoReset = renderer.info.autoReset;
  let orbShadowRenders = 0;
  let orbDrawCalls = 0;
  try {
    renderer.shadowMap.enabled = true;
    if (dirLight) dirLight.castShadow = true;
    if (ground) ground.visible = true;
    V.draw();
    renderer.info.autoReset = true;
    V.draw();
    const mainCalls = renderer.info.render.calls;
    const cam = V.camera;
    const target = V.controls.target;
    const zAxis = new THREE.Vector3(0, 0, 1);
    const off = new THREE.Vector3();
    let sumCalls = 0;
    for (let k = 0; k < steps10.length; k++) {
      off.subVectors(cam.position, target).applyAxisAngle(zAxis, 0.03);
      cam.position.copy(target).add(off);
      cam.lookAt(target);
      cam.updateMatrixWorld();
      renderer.info.autoReset = false;
      renderer.info.reset();
      V.draw();
      const calls = renderer.info.render.calls;
      sumCalls += calls;
      if (calls > mainCalls) orbShadowRenders++;
    }
    orbDrawCalls = +(sumCalls / steps10.length).toFixed(3);
  } finally {
    renderer.info.autoReset = keepAutoReset;
    renderer.shadowMap.enabled = keepSh;
    if (dirLight) dirLight.castShadow = keepCast;
    if (ground) ground.visible = keepGr;
    V.shadowDirty?.();
    V.draw();
  }

  const consoleErrors = S.consoleErrors.slice(err0);
  return {
    mode: "phone",
    build: S.run?.build?.build || "p2_pick",
    viewport: [innerWidth, innerHeight],
    drawing_buffer: [drawBuf.x, drawBuf.y],
    pixel_ratio: renderer.getPixelRatio(),
    small: V.small,
    detail_level: detailLevel,
    gpu,
    steps: steps10.length,
    scenarios: { effort: scenB, fe_stress: scenC, orbit: scenOrbit },
    fe_uploads_delta: { fe_stress: deltaUploads(scenC, scenB) },
    orbit_shadow_renders: orbShadowRenders,
    orbit_draw_calls_per_step: orbDrawCalls,
    console_errors: consoleErrors,
    pass: !!(feActive && V.small === true && detailLevel === "lite" && orbShadowRenders === 0 && consoleErrors.length === 0),
  };
}

// PERF-2: overlay pooling gates, against the values recorded from the pre-PERF-2 code (perf2_reference.json)
async function runPerf2(V, renderer) {
  let ref = null;
  try {
    const r = await fetch("/web/3d/ws_v/a/perf2_reference.json", { cache: "no-store" });
    if (r.ok) ref = await r.json();
  } catch {
    ref = null;
  }
  return measurePerf2Checks(V, renderer, ref);
}

export async function runPerfCheck(mode = "1") {
  const V = window.PX2V;
  const S = V.S;
  // TWIN-GAB4: the FE mesh overlay follows the FE stress view; ratio_fe_on_vs_off_max (GPU-1 / FE-DMESH) is the FE
  // colours' cost, so the mesh is held off here (its cost is VIEW-MESH's check, stated in TWIN-GAB4.md).
  V.overlays.holdOff("fe_mesh");
  const renderer = S.looks.renderer;
  const gl = renderer.getContext();
  const err0 = S.consoleErrors.length;
  const N = S.payload.samples.length;
  const steps60 = Array.from({ length: 60 }, (_, k) => Math.floor((k * (N - 1)) / 59));
  const steps30 = Array.from({ length: 30 }, (_, k) => Math.floor((k * (N - 1)) / 29));
  const steps10 = Array.from({ length: 10 }, (_, k) => Math.floor((k * (N - 1)) / 9));
  const dbg = gl.getExtension("WEBGL_debug_renderer_info");
  const gpu = String(dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
  const drawBuf = renderer.getDrawingBufferSize(new THREE.Vector2());

  perf.on = true;
  if (mode === "perf2") return { perf2_checks: await runPerf2(V, renderer), console_errors: S.consoleErrors.slice(err0) };
  if (mode === "phone") {
    return runPhonePerfCheck(V, renderer, gl, steps10, err0, drawBuf, gpu);
  }

  // Scenario A: colours off (realistic look)
  document.querySelector('#va-colour [data-colour="materials"]')?.click();
  if (S.look !== "realistic") V.setLook("realistic");
  await wait(100);
  const scenA = measureScenario(V, renderer, gl, steps30);

  // Scenarios B (effort), C (real FE), D (synthetic 20-part FE): unified 30-step interleaved pass
  const synSetup = createSyntheticFeSetup(V);
  let bcd;
  try {
    bcd = await measureInterleavedBCD(V, renderer, gl, steps30, synSetup);
  } finally {
    synSetup.cleanup();
    await wait(50);
  }
  const { scenB, scenC, scenD, feShaderPrograms, feActive, synActive, sameRunRatios } = bcd;

  // FE-LIVE check: changing bolt setting must issue 0 requests to /api/fe_fields/scale
  const origFetch = window.fetch.bind(window);
  let scaleRequests = 0;
  window.fetch = async (input, init) => {
    const url = typeof input === "string" ? input : input?.url || "";
    if (url.includes("/api/fe_fields/scale")) scaleRequests++;
    return origFetch(input, init);
  };
  try {
    await V.shot.setBolt(300);
    await wait(50);
  } finally {
    window.fetch = origFetch;
  }
  await V.shot.setBolt(250);
  await wait(50);
  const feLiveChecks = { scale_requests_on_setting_change: scaleRequests, bolt_tested_gr: 300 };

  // Scenario E: 15 FE parts x 40k verts (12 single-load + 3 multi-load, 3 cases)
  const feScale15 = await runScale15Real(THREE, renderer);

  // Orbit: 30 steps on a still sample (effort colours)
  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  await wait(80);
  const drawIdx = steps30[Math.floor(steps30.length / 2)];
  V.setSample(drawIdx);
  V.draw();
  const scenOrbit = measureScenario(V, renderer, gl, steps30, { isOrbit: true });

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

  const perf3Checks = measurePerf3Checks(V, renderer, gl, steps30, drawIdx);
  const perf2Checks = await runPerf2(V, renderer);

  const feUploadsDelta = {
    fe_stress: deltaUploads(scenC, scenB),
    fe_synthetic: deltaUploads(scenD, scenB),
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
    steps: 30,
    scenarios: {
      colours_off: scenA,
      effort: scenB,
      fe_stress: scenC,
      fe_synthetic: scenD,
      orbit: scenOrbit,
    },
    fe_scale15: feScale15,
    fe_shader_programs: feShaderPrograms,
    fe_uploads_delta: feUploadsDelta,
    fe_live_checks: feLiveChecks,
    same_run_ratios: sameRunRatios,
    draw_call_split: drawSplit,
    perf1_checks: perf1Checks,
    perf3_checks: perf3Checks,
    perf2_checks: perf2Checks,
    console_errors: consoleErrors,
    pass: !!(
      feActive &&
      synActive &&
      feScale15?.pass &&
      feLiveChecks.scale_requests_on_setting_change === 0 &&
      scenA.whole_step.median_ms >= 0 &&
      scenB.whole_step.median_ms >= 0 &&
      scenC.whole_step.median_ms >= 0 &&
      scenD?.whole_step.median_ms >= 0 &&
      scenOrbit.whole_step.median_ms >= 0 &&
      scenA.renderer_info.calls > 0 &&
      scenB.renderer_info.calls > 0 &&
      scenC.renderer_info.calls > 0 &&
      scenD?.renderer_info.calls > 0 &&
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
      (perf3Checks.hide_show_shadow_pixel?.restore_diff ?? 999) <= 1 &&
      perf2Checks.pass
    ) && consoleErrors.length === 0,
  };
}
