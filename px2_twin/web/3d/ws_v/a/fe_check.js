// GPU-1 / FE-TEX headless self-check (?build=p2_pick&fecheck=1): numbers only, no screenshots.
// Checks: vertexProbe (all vertices at 3 scales), rampProbe (continuous + 12 bands + >1.0 dark red + flag 3 dark grey + flag 1 hatch),
// zero GL uploads over 60 sample steps, <= 2 FE shader programs across both looks, paint() medians (demo + synthetic),
// outline contrast lumFromHist vs exact mean at 5 scales, one flat-lit screen pixel at governing peak, legend,
// mirror part, non-FE parts, outlines, and past_yield / not_converged / nonlinear / superposition / stale guards.
import * as THREE from "three";
import {
  basisTexture,
  expandScales,
  FE_BANDS,
  FE_FRAG_MAIN,
  FE_FRAG_PARS,
  FE_HATCH_DARK,
  FE_HATCH_ON,
  FE_HATCH_PERIOD,
  FE_HELD_DIM,
  FE_KMAX,
  FE_OVER_LIMIT,
  feBands,
  feColour,
  FE_VERT_MAIN,
  FE_VERT_PARS,
  FEStressView,
  feUniforms,
  lumFromHist,
  NOT_CONVERGED_COLOUR,
  patchFe,
  pickOnTwinGeometry,
  restorePick,
} from "../../fe_stress.js";
import { isSoftwareRenderer } from "../../polish.js";
import { bindMoving, buildMoving, FE_MV_PINS, mvLines, mvU, setPins } from "../../fe_moving.js";

const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// Vertex probe (from docs/fe/twin_gpu/fe_gpu_reference.js): the geometry drawn as points, each vertex in its own
// pixel, writing u packed in 24 bits (u / 4). Reads back the u the GPU computed for EVERY vertex.
export function vertexProbe(geom, mode, U, R = window.PX2V.S.looks.renderer) {
  const n = geom.attributes.position.count, W = 256, H = Math.ceil(n / W);
  const mat = new THREE.ShaderMaterial({ defines: { FE_MODE: mode, FE_KMAX }, uniforms: { ...U, uSize: { value: new THREE.Vector2(W, H) } },
    vertexShader: `${FE_VERT_PARS}\nuniform vec2 uSize;\nvoid main() {${FE_VERT_MAIN}\n  float id = float(gl_VertexID);\n  vec2 px = vec2(mod(id, uSize.x), floor(id / uSize.x)) + 0.5;\n  gl_Position = vec4(px / uSize * 2.0 - 1.0, 0.0, 1.0);\n  gl_PointSize = 1.0;\n}`,
    fragmentShader: `varying float vFeU;\nvarying vec2 vFeMark;\nvoid main() {\n  float v = floor(clamp(vFeU / 4.0, 0.0, 1.0) * 16777215.0 + 0.5);\n  float r = floor(v / 65536.0);\n  float g = floor((v - r * 65536.0) / 256.0);\n  float b = v - r * 65536.0 - g * 256.0;\n  gl_FragColor = vec4(r, g, b, 255.0 * (1.0 - 0.5 * vFeMark.x)) / 255.0;\n}` });
  const pts = new THREE.Points(geom, mat); pts.frustumCulled = false;
  const sc = new THREE.Scene(); sc.add(pts);
  const rt = new THREE.WebGLRenderTarget(W, H, { depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  const px = new Uint8Array(W * H * 4), keepClear = R.getClearAlpha();
  R.setRenderTarget(rt); R.setClearAlpha(0); R.clear(); R.render(sc, new THREE.Camera()); R.readRenderTargetPixels(rt, 0, 0, W, H, px); R.setRenderTarget(null); R.setClearAlpha(keepClear);
  rt.dispose(); mat.dispose();
  const u = new Float32Array(n), nc = new Uint8Array(n);
  for (let v = 0; v < n; v++) { u[v] = ((px[4 * v] * 65536 + px[4 * v + 1] * 256 + px[4 * v + 2]) / 16777215) * 4; nc[v] = px[4 * v + 3] < 200 ? 1 : 0; }
  return { u, nc, drawn: px.reduce((a, _, i) => a + (i % 4 === 3 && px[i] > 0 ? 1 : 0), 0) };
}

// Ramp probe (from docs/fe/twin_gpu/fe_gpu_reference.js): a quad where u runs from -0.1 to 1.3 over 1400 pixels,
// coloured by the same fragment text, written as sRGB bytes by its own four-line encoder.
// GPU-3 opts: held (flag 2 on every pixel), heldDim (uFeHeldDim), edgeAA (uFeEdgeAA, 0 unless given), edgeLine.
export function rampProbe(bands, mark, R = window.PX2V.S.looks.renderer, opts = {}) {
  const W = 1400, U = feUniforms(); U.uFeBands.value = bands; U.uFeHeldDim.value = opts.heldDim ?? 0;
  U.uFeEdgeAA.value = opts.edgeAA ?? 0; U.uFeEdgeLine.value = opts.edgeLine ?? 0;
  // GPU-3: the edge code is compiled only under FE_EDGE (as on the twin's materials while the option is on)
  const mat = new THREE.ShaderMaterial({ defines: opts.edgeAA || opts.edgeLine ? { FE_EDGE: "" } : {},
    uniforms: { ...U, uMark: { value: new THREE.Vector2(mark, opts.held ? 1 : 0) } },
    vertexShader: `varying float vFeU;\nvarying vec2 vFeMark;\nuniform vec2 uMark;\nvoid main() {\n  vFeU = mix(-0.1, 1.3, uv.x);\n  vFeMark = uMark;\n  gl_Position = vec4(position.xy, 0.0, 1.0);\n}`,
    fragmentShader: `${FE_FRAG_PARS}\nvec3 oetf(vec3 c) { return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }\nvoid main() {\n  vec4 diffuseColor = vec4(1.0);${FE_FRAG_MAIN}\n  gl_FragColor = vec4(oetf(diffuseColor.rgb), 1.0);\n}` });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat); q.frustumCulled = false;
  const sc = new THREE.Scene(); sc.add(q);
  const rt = new THREE.WebGLRenderTarget(W, 1, { depthBuffer: false });
  const px = new Uint8Array(W * 4);
  R.setRenderTarget(rt); R.render(sc, new THREE.Camera()); R.readRenderTargetPixels(rt, 0, 0, W, 1, px); R.setRenderTarget(null);
  rt.dispose(); mat.dispose(); q.geometry.dispose();
  return { px, W, uAt: (j) => -0.1 + (1.4 * (j + 0.5)) / W };
}

const hex = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));

export function buildSyntheticSet(S) {
  const byCount = [...S.parts].sort(
    (a, b) => b.mesh.geometry.attributes.position.count - a.mesh.geometry.attributes.position.count
  );
  const picked = [];
  let totalVerts = 0;
  for (const p of byCount) {
    picked.push(p);
    totalVerts += p.mesh.geometry.attributes.position.count;
    if (picked.length >= 20 && totalVerts >= 100000) break;
  }
  const items = [];
  for (const p of picked) {
    const pos = p.mesh.geometry.attributes.position;
    const n = pos.count;
    const u = new Float32Array(n);
    const flags = new Uint8Array(n);
    const ncVerts = [];
    let uPeak = 0;
    for (let v = 0; v < n; v++) {
      const x = pos.getX(v), y = pos.getY(v), z = pos.getZ(v);
      let val = 0.5 + 0.45 * Math.sin(x / 7) * Math.cos(z / 5);
      if (v % 251 === 3) val = 1.12 + 0.05 * Math.cos(y);
      if (v === 1 || v === Math.floor(n / 2)) {
        flags[v] = 1;
        ncVerts.push(v);
      } else if (val > uPeak) {
        uPeak = val;
      }
      u[v] = val;
    }
    const bases = Array.from({ length: 3 }, (_, k) => {
      const b = new Float32Array(n * 6);
      for (let v = 0; v < n; v++) {
        const x = pos.getX(v), y = pos.getY(v), z = pos.getZ(v);
        b[6 * v] = 80 * Math.sin(x / 9 + k);
        b[6 * v + 1] = 60 * Math.cos(y / 8 - k);
        b[6 * v + 2] = 50 * Math.sin(z / 7 + 2 * k);
        b[6 * v + 3] = 25 * Math.cos((x + y) / 11 + k);
        b[6 * v + 4] = 20 * Math.sin((y + z) / 10 - k);
        b[6 * v + 5] = 15 * Math.cos((z + x) / 12 + k);
      }
      return b;
    });
    const id = `synthetic/${p.node}`;
    const notConverged = ncVerts.length ? [{ where: "synthetic corner", radius_mm: 1.0, vertices: ncVerts, note: "synthetic test data" }] : [];
    const summary = {
      id,
      part: p.node,
      case_id: "synthetic",
      case_group: "latched",
      load_case: "synthetic",
      allowable_MPa: 460,
      allowable_name: "synthetic test data",
      label: "synthetic test data",
      scales_linearly: true,
      scaling: { mode: "linear", channel: "slot_front_N", ref_load_N: 150, valid_u_max: 1.0 },
      governing_peak: { twin_u: +uPeak.toFixed(4) },
      not_converged: notConverged,
      stale: false,
    };
    const meta = { ...summary, version: "1.1", n_vertices: n };
    const mesh = new THREE.Mesh(p.mesh.geometry.clone(), p.mesh.material);
    items.push({ part: { node: p.node, mesh }, summary, meta, u, flags, bases });
  }
  const synScales = { fields: {} };
  for (const it of items) {
    synScales.fields[it.summary.id] = {
      samples: Array.from({ length: 60 }, (_, i) => ({
        scale: 0.7 + 0.6 * (i / 59),
        live_load_N: 105 + 90 * (i / 59),
        ref_load_N: 150,
        status: "scaled",
        reason: "synthetic test data",
      })),
    };
  }
  return { items, parts: items.map((x) => x.part), scales: synScales, n_parts: items.length, total_verts: totalVerts };
}

function measureSyntheticPaint(S, look, selected, payload) {
  const syn = buildSyntheticSet(S);
  const synFe = new FEStressView();
  try {
    for (const it of syn.items) synFe.addField(it.summary, it.meta, it.u, it.flags, it.bases);
    synFe.scales = syn.scales;
    const times = [];
    const batched = [];
    for (let i = 0; i < 35; i++) {
      const t0 = performance.now();
      synFe.paint(syn.parts, look, selected, i % 60, payload);
      const dt = performance.now() - t0;
      if (i >= 5) times.push(dt);
    }
    const B = 20;
    for (let i = 0; i < 35; i++) {
      const t0 = performance.now();
      for (let k = 0; k < B; k++) synFe.paint(syn.parts, look, selected, (i + k) % 60, payload);
      const dt = (performance.now() - t0) / B;
      if (i >= 5) batched.push(dt);
    }
    times.sort((a, b) => a - b);
    batched.sort((a, b) => a - b);
    return {
      n_parts: syn.n_parts,
      total_verts: syn.total_verts,
      label: syn.items[0]?.summary.label,
      median_ms: +times[Math.floor(times.length / 2)].toFixed(4),
      batched_median_ms: +batched[Math.floor(batched.length / 2)].toFixed(4),
    };
  } finally {
    for (const it of syn.items) it.part.mesh.geometry.dispose();
    for (const m of synFe.mats.values()) m.dispose();
  }
}

function measureSyncFrameTime(V, n = 12, warm = 3) {
  const renderer = V.S.looks.renderer;
  const gl = renderer.getContext();
  const px = new Uint8Array(4);
  const times = [];
  for (let i = 0; i < n + warm; i++) {
    const t0 = performance.now();
    V.S.looks.syncOutlines(V.S.parts);
    renderer.render(V.S.looks.scene, V.camera);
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

function countSampleSweepUploads(V, steps = 60) {
  const renderer = V.S.looks.renderer;
  const gl = renderer.getContext();
  const keepW = renderer.domElement.clientWidth || 1600;
  const keepH = renderer.domElement.clientHeight || 1000;
  const names = ["bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D", "compileShader"];
  const orig = {};
  const cnt = {};
  const nSamples = V.S.payload.samples.length;
  renderer.setSize(64, 64, false);
  V.setSample(0);
  V.S.looks.syncOutlines(V.S.parts);
  renderer.render(V.S.looks.scene, V.camera);
  for (const k of names) {
    orig[k] = gl[k];
    cnt[k] = 0;
    gl[k] = function (...a) {
      cnt[k]++;
      return orig[k].apply(this, a);
    };
  }
  try {
    for (let i = 0; i < steps; i++) {
      V.setSample((i * 4) % nSamples);
      V.S.looks.syncOutlines(V.S.parts);
      renderer.render(V.S.looks.scene, V.camera);
    }
    gl.finish();
  } finally {
    for (const k of names) gl[k] = orig[k];
    renderer.setSize(keepW, keepH, false);
  }
  return cnt;
}

function exactMeanLum(uArr, flags, scale, bands) {
  const overC = new THREE.Color(FE_OVER_LIMIT);
  const ncC = new THREE.Color(NOT_CONVERGED_COLOUR);
  const tmp = new THREE.Color();
  let sum = 0;
  for (let v = 0; v < uArr.length; v++) {
    if (flags[v] === 1) {
      sum += 0.2126 * ncC.r + 0.7152 * ncC.g + 0.0722 * ncC.b;
    } else {
      const uVal = uArr[v] * scale;
      const c = uVal > 1.0 ? overC : tmp.set(feColour(uVal, bands));
      sum += 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
    }
  }
  return sum / uArr.length;
}

function findPeakTriangle(geom, iPeak) {
  const pos = geom.attributes.position;
  const idx = geom.index;
  const n = idx ? idx.count : pos.count;
  const at = idx ? (k) => idx.getX(k) : (k) => k;
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), nm = new THREE.Vector3();
  let best = null;
  for (let t = 0; t + 2 < n; t += 3) {
    const tri = [at(t), at(t + 1), at(t + 2)];
    const k = tri.indexOf(iPeak);
    if (k < 0) continue;
    const o1 = tri[(k + 1) % 3], o2 = tri[(k + 2) % 3];
    a.fromBufferAttribute(pos, iPeak);
    b.fromBufferAttribute(pos, o1);
    c.fromBufferAttribute(pos, o2);
    e1.subVectors(b, a);
    e2.subVectors(c, a);
    nm.crossVectors(e1, e2);
    const area2 = nm.length();
    if (area2 < 1e-8) continue;
    nm.divideScalar(area2);
    if (!best || area2 > best.area2) best = { pPeak: a.clone(), pB: b.clone(), pC: c.clone(), normal: nm.clone(), area2 };
  }
  return best;
}

// 15-part scale test (moved from docs/fe/twin_gpu/fe_live_reference.js)
export async function scaleTest15(THREE_ref, renderer, opts = {}) {
  const NP = opts.np ?? 15, SEG = opts.seg ?? 199, NCASE = opts.cases ?? 3, W = opts.width ?? 1920, H = opts.height ?? 1080;
  const SAMPLES = opts.samples ?? 4;
  const gl = renderer.getContext(), out = {}, trash = [];
  const med = (a) => { const s = [...a].sort((x, y) => x - y); return +s[Math.floor(s.length / 2)].toFixed(2); };
  const p95 = (a) => { const s = [...a].sort((x, y) => x - y); return +s[Math.floor(s.length * 0.95)].toFixed(2); };
  const spy = { bufferData: 0, bufferSubData: 0, texImage2D: 0, texSubImage2D: 0, texStorage2D: 0, compileShader: 0, bytes: 0 }, orig = {};
  for (const k of Object.keys(spy)) if (typeof gl[k] === "function") {
    orig[k] = gl[k];
    gl[k] = function (...a) { spy[k]++; if (k === "bufferData" && a[1] && a[1].byteLength) spy.bytes += a[1].byteLength; return orig[k].apply(this, a); };
  }
  const reset = () => { for (const k of Object.keys(spy)) spy[k] = 0; };
  const keepTM = renderer.toneMapping;
  try {
    const scene = new THREE_ref.Scene();
    scene.add(new THREE_ref.HemisphereLight(0xffffff, 0x444444, 2));
    const parts = [];
    for (let p = 0; p < NP; p++) {
      const g0 = new THREE_ref.PlaneGeometry(60, 60, SEG, SEG), n = g0.attributes.position.count;
      const g = new THREE_ref.BufferGeometry();
      g.setAttribute("position", g0.attributes.position);
      g.setIndex(new THREE_ref.BufferAttribute(new Uint16Array(g0.index.array), 1));
      g0.dispose();
      const cases = [];
      for (let c = 0; c < NCASE; c++) cases.push(new THREE_ref.BufferAttribute(new Float32Array(n).fill((c + 1) * 0.3), 1));
      g.setAttribute("feU", cases[0]);
      g.setAttribute("feFlag", new THREE_ref.BufferAttribute(new Uint8Array(n), 1));
      let material, setScale;
      if (opts.makeMaterial) ({ material, setScale } = opts.makeMaterial(NCASE, p, n));
      else {
        const U = { uFeScale: { value: 1 } };
        material = new THREE_ref.MeshLambertMaterial({ side: THREE_ref.DoubleSide, flatShading: true });
        material.onBeforeCompile = (sh) => {
          sh.uniforms.uFeScale = U.uFeScale;
          sh.vertexShader = sh.vertexShader
            .replace("#include <common>", "#include <common>\nattribute float feU; attribute float feFlag; uniform float uFeScale; varying float vFeU;")
            .replace("#include <begin_vertex>", "#include <begin_vertex>\nvFeU = feU * uFeScale + feFlag;");
          sh.fragmentShader = sh.fragmentShader
            .replace("#include <common>", "#include <common>\nvarying float vFeU;")
            .replace("#include <opaque_fragment>", "gl_FragColor = vec4(vFeU, 0.0, 0.0, 1.0);");
        };
        material.customProgramCacheKey = () => "px2-scale-test-15";
        setScale = (s) => { U.uFeScale.value = s; };
      }
      const mesh = new THREE_ref.Mesh(g, material);
      mesh.frustumCulled = false;
      mesh.position.set((p % 5) * 64 - 128, (Math.floor(p / 5) % 3) * 64 - 64, -Math.floor(p / 15) * 5);
      mesh.updateMatrixWorld();
      scene.add(mesh);
      parts.push({ mesh, g, cases, n, setScale });
      trash.push(g, material);
    }
    const cam = new THREE_ref.PerspectiveCamera(35, W / H, 1, 5000);
    cam.position.set(0, -200, 330); cam.up.set(0, 0, 1); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
    const rt = new THREE_ref.WebGLRenderTarget(W, H, SAMPLES > 0 ? { samples: SAMPLES } : {});
    trash.push(rt);
    const px = new Uint8Array(4);
    renderer.toneMapping = THREE_ref.NoToneMapping;
    const cx = Math.floor(W / 2), cy = Math.floor(H / 2);
    const frame = () => { renderer.setRenderTarget(rt); renderer.render(scene, cam); renderer.readRenderTargetPixels(rt, cx, cy, 1, 1, px); return px[0]; };
    const useCase = (c) => { for (const p of parts) p.g.setAttribute("feU", p.cases[c]); };

    reset(); for (let i = 0; i < 5; i++) frame();
    out.first_frames = { ...spy };
    reset(); for (let c = 1; c < NCASE; c++) { useCase(c); frame(); }
    out.first_visit_other_cases = { ...spy };
    const seen = [];
    for (let c = 0; c < NCASE; c++) { useCase(c); seen.push(frame()); }
    useCase(0); for (const p of parts) p.setScale(2); seen.push(frame());
    out.red_at_centre_cases_then_scale2 = seen;
    reset(); const t = [];
    for (let i = 0; i < 300; i++) {
      const s = 0.5 + (i % 40) / 40, t0 = performance.now();
      if (i % 10 === 0) useCase((i / 10) % NCASE);
      for (const p of parts) p.setScale(s);
      frame(); t.push(performance.now() - t0);
    }
    out.steady_300_frames = { ...spy, triangles: renderer.info.render.triangles, draw_calls: renderer.info.render.calls, frame_ms_median: med(t), frame_ms_p95: p95(t) };
    renderer.setRenderTarget(null);

    const coarseGeo = new THREE_ref.PlaneGeometry(60, 60, 36, 35); trash.push(coarseGeo);
    const rc = new THREE_ref.Raycaster(), meshes = parts.map((p) => p.mesh), tf = [], to = [];
    const rays = Array.from({ length: 12 }, (_, i) => new THREE_ref.Vector2((i % 4) / 4 - 0.4, Math.floor(i / 4) / 4 - 0.3));
    const hitsFine = rays.map((v) => { rc.setFromCamera(v, cam); const t0 = performance.now(); const h = rc.intersectObjects(meshes, false); tf.push(performance.now() - t0); return h[0]?.point; });
    for (const p of parts) pickOnTwinGeometry(THREE_ref, p.mesh, coarseGeo);
    const hitsOver = rays.map((v) => { rc.setFromCamera(v, cam); const t0 = performance.now(); const h = rc.intersectObjects(meshes, false); to.push(performance.now() - t0); return h[0]?.point; });
    let worst = 0, both = 0;
    hitsFine.forEach((a, i) => { const b = hitsOver[i]; if (a && b) { both++; worst = Math.max(worst, a.distanceTo(b)); } else if (a || b) worst = Infinity; });
    for (const p of parts) restorePick(p.mesh);
    out.pick = { fine_ms: med(tf), override_ms: med(to), rays_hitting: both, largest_hit_point_difference_mm: +worst.toFixed(6),
      geometry_untouched: parts.every((p) => p.mesh.geometry === p.g), restored: parts.every((p) => !Object.prototype.hasOwnProperty.call(p.mesh, "raycast")) };
    out.gpu_bytes = { positions: NP * parts[0].n * 12, index_u16: NP * SEG * SEG * 6 * 2, values: NP * NCASE * parts[0].n * 4, flags: NP * parts[0].n };
    out.pass = out.steady_300_frames.bufferData === 0 && out.steady_300_frames.bufferSubData === 0 && out.steady_300_frames.texImage2D === 0
      && out.steady_300_frames.compileShader === 0 && seen[0] !== seen[1] && seen[1] !== seen[2] && seen[3] === seen[1]
      && out.pick.largest_hit_point_difference_mm < 1e-3 && out.pick.geometry_untouched && out.pick.restored;
  } finally {
    renderer.setRenderTarget(null);
    renderer.toneMapping = keepTM;
    for (const k of Object.keys(orig)) gl[k] = orig[k];
    for (const d of trash) d.dispose?.();
  }
  return out;
}

// GPU-MOVE: a generated moving field (two paths end to end, chunked fine rows as FE-MOVE writes them) on a flat
// grid, labelled synthetic test data; the card's u at every vertex against mvU (the JavaScript decode()).
function syntheticMoving(renderer) {
  const toH = THREE.DataUtils.toHalfFloat;
  const g = new THREE.PlaneGeometry(60, 20, 59, 19), n = g.attributes.position.count, pos = g.attributes.position;
  const ratio = 8, nf = 8 * 17 + 1, nc = (nf - 1) / ratio + 1, W = 16, paths = [[0, 64], [72, 136]]; // second path starts on a coarse station
  const c16 = new Uint16Array(n * 2 * nc * 4), rowsJ0 = [], rowsV = [], row = new Float32Array(n);
  const stationX = (j) => (j <= 64 ? -28 + (56 * j) / 64 : -28 + (56 * (j - 72)) / 64);
  const tens = (v, j, k) => {
    const dx = pos.getX(v) - stationX(j), dy = pos.getY(v) - (j <= 64 ? 6 : -6);
    return (k + 1) * 0.6 / (1 + (dx * dx + dy * dy) / 16) * (k % 2 ? -1 : 1) + 0.05 * Math.sin(v + k);
  };
  for (let v = 0; v < n; v++) for (let j = 0; j < nc; j++) for (let k = 0; k < 3; k++) {
    c16[4 * (v * 2 * nc + j) + k] = toH(tens(v, j * ratio, k));
    c16[4 * (v * 2 * nc + nc + j) + k] = toH(0.5 * tens(v, j * ratio, k + 3));
  }
  for (let v = 0; v < n; v++) {
    if (v % 3) continue;
    row[v] = rowsJ0.length + 1;
    const chunks = v % 2 ? [paths[0][0] + (v % 40), paths[0][0] + (v % 40) + W - 1] : [paths[1][0] + (v % 50)]; // 2 chunks sharing a station, or 1
    for (const j0 of chunks) { rowsJ0.push(Math.min(j0, nf - W)); rowsV.push(v); }
  }
  const nRows = rowsJ0.length, f16b = new Uint16Array(nRows * 2 * W * 4);
  for (let r = 0; r < nRows; r++) {
    const v = rowsV[r];
    for (let b = 0; b < W; b++) for (let k = 0; k < 3; k++) {
      f16b[4 * (r * 2 * W + b) + k] = toH(0.3 * Math.sin(0.7 * b + v + k));
      f16b[4 * (r * 2 * W + W + b) + k] = toH(0.2 * Math.cos(0.5 * b + v - k));
    }
    f16b[4 * (r * 2 * W) + 3] = toH(rowsJ0[r]);
    if (r === 0 || rowsV[r - 1] !== v) f16b[4 * (r * 2 * W + 1) + 3] = toH(rowsV[r + 1] === v ? 2 : 1);
  }
  const meta = { ratio, n_fine: nf, n_coarse: nc, window: W, n_rows: nRows, n_vertices: n, max_windows: 2 };
  const mv = buildMoving({ meta, coarse: c16.buffer, fine: f16b.buffer, row, invAllow: 1 / 3, bytes: null });
  g.setAttribute("feRow", mv.attrRow);
  g.setAttribute("feFlag", new THREE.BufferAttribute(new Uint8Array(n), 1));
  const all = mvLines(meta, c16.buffer, f16b.buffer, row, Array.from({ length: n }, (_, v) => v));
  const U = feUniforms();
  bindMoving(U, mv);
  const cases = [[[20.3, 1.5], [95.7, -0.8]], [[64, 2.0], [72, 1.0]], [[0, 1.0], [136, 0.7]], [[37.9, -1.2], [110.25, 0.9]]];
  const out = { n_vertices: n, n_rows: nRows, label: "synthetic test data", cases: [] };
  try {
    for (const pins of cases) {
      setPins(U, pins);
      const vp = vertexProbe(g, 3, U, renderer), exp = mvU(meta, all, pins, mv.invAllow);
      let worst = 0, uMax = 0;
      for (let v = 0; v < n; v++) { worst = Math.max(worst, Math.abs(vp.u[v] - exp[v])); uMax = Math.max(uMax, exp[v]); }
      out.cases.push({ pins, drawn: vp.drawn, u_max: +uMax.toFixed(4), max_abs_err: +worst.toExponential(2) });
    }
  } finally {
    g.dispose(); mv.tex.coarse.tex.dispose(); mv.tex.fine.tex.dispose();
  }
  out.ok = out.cases.every((c) => c.drawn === n && c.max_abs_err < 2e-4 && c.u_max > 0.05 && c.u_max < 4);
  return out;
}

async function movingChecks(V, S, fe, renderer, midPart, mirPart) {
  const out = {};
  const MID = "SliderBody_MidPlateV2#1", MIR = "MirrorSliderBody_MidPlateV2#1";
  const gl = renderer.getContext();
  const names = ["bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D", "compileShader"];
  const spyOn = () => {
    const orig = {}, cnt = {};
    for (const k of names) { orig[k] = gl[k]; cnt[k] = 0; gl[k] = function (...a) { cnt[k]++; return orig[k].apply(this, a); }; }
    return { cnt, off: () => { for (const k of names) gl[k] = orig[k]; } };
  };
  const show = (idx) => { V.setSample(idx); fe.paint(S.parts, S.look, S.selected, idx, S.payload); S.looks.syncOutlines(S.parts); renderer.render(S.looks.scene, V.camera); };
  const prog = (k) => { window.__mvProgress = { step: k, t: +(performance.now() / 1000).toFixed(1) }; };
  prog("synthetic");
  out.synthetic = syntheticMoving(renderer);
  prog("real");

  if (!S.feStressOn) { document.querySelector('#va-colour [data-colour="fe"]')?.click(); await wait(80); }
  V.setFeScaleMode("live");
  // TOY-FE decision 17 (coordinator 12-19): the list recorded for the mesh set of the build being drawn (the catalogue's
  // active set); the server answers 404 when no list was recorded on that set, never another set's list.
  out.check_mesh_set = fe.catalog?.mesh_set ?? null;
  const chkQ = `?mesh_set=${encodeURIComponent(out.check_mesh_set ?? "")}`;
  const chkJson = await (await fetch(`/api/fe_check/SliderBody_MidPlateV2/moving_5samples.json${chkQ}`)).json();
  const chkU = new Float32Array(await (await fetch(`/api/fe_check/SliderBody_MidPlateV2/moving_5samples.f32${chkQ}`)).arrayBuffer());
  out.check_n_vertices = chkJson.n_vertices;
  const NV = chkJson.n_vertices;
  const sumMid = fe.byPart[MID]?.find((f) => f.scaling?.mode === "moving");
  out.field_id = sumMid?.id;
  out.refused_publicly = (await fetch("/api/fe_fields/SliderBody_MidPlateV2/_check/moving_5samples.json")).status;
  const entry = fe.scales?.fields?.[sumMid?.id];
  out.pins_match = chkJson.samples.every((s) => {
    const e = entry?.samples?.[s.sample_index];
    return e && Array.isArray(e.pins) && e.pins.length === s.pins.length && e.pins.every((p, i) => Math.abs(p[0] - s.pins[i][0]) < 1e-4 && Math.abs(p[1] - s.pins[i][1]) < 1e-4);
  });
  const waitLevel = async (lvl) => {
    fe.setDetailLevel(lvl);
    V.refreshEffort();
    for (let k = 0; k < 600; k++) {
      const st = fe.state[MID], fd = st && fe.data.get(st.id);
      if (st?.kind === "fe" && st.detailLevel === (lvl || fe.detailLevel(renderer)) && fd?.moving && fe.state[MIR]?.kind === "fe") break;
      await wait(50);
      fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
    }
  };
  const probeLevel = (lvl) => {
    const rows = [];
    for (let k = 0; k < chkJson.samples.length; k++) {
      const s = chkJson.samples[k];
      show(s.sample_index);
      const st = fe.state[MID], n = midPart.mesh.geometry.attributes.position.count;
      const vp = vertexProbe(midPart.mesh.geometry, 3, midPart.mesh.material.userData.fe, renderer);
      let worst = 0;
      for (let v = 0; v < n; v++) worst = Math.max(worst, Math.abs(vp.u[v] - chkU[k * NV + v]));
      const row = { sample: s.sample_index, name: s.name, level: lvl, fe_mode: st?.feMode, n_verts: n, drawn: vp.drawn, max_abs_err: +worst.toExponential(2), u_peak_live: st?.uLive, status: st?.scaleInfo?.status };
      if (k === 2) {
        const vm = vertexProbe(mirPart.mesh.geometry, 3, mirPart.mesh.material.userData.fe, renderer);
        let wm = 0;
        for (let v = 0; v < n; v++) wm = Math.max(wm, Math.abs(vm.u[v] - chkU[k * NV + v]));
        row.mirror_max_abs_err = +wm.toExponential(2);
        row.mirror_mode = fe.state[MIR]?.feMode;
        row.shared_textures = mirPart.mesh.material.userData.fe.uFeMvC.value === midPart.mesh.material.userData.fe.uFeMvC.value
          && mirPart.mesh.geometry.attributes.feRow === midPart.mesh.geometry.attributes.feRow;
      }
      rows.push({ row, u: vp.u });
    }
    return rows;
  };

  prog("9a");
  // 9a. full: probe at the five samples + hot spot under the front pin
  await waitLevel("full");
  const full = probeLevel("full");
  out.probe_full = full.map((x) => x.row);
  const pos = midPart.mesh.geometry.attributes.position;
  const ld = sumMid.scaling.loads.find((l) => l.id === "front_pin_lower_wall");
  const FRONT_WALL_Z = 14.9; // FE-MOVE handoff, path front_pin_lower_wall (slot lower wall, frame B)
  const hot = [2, 3, 4].map((k) => {
    const s = chkJson.samples[k], xPin = s.rear_pin_x_B + ld.position.offset_mm, u = full[k].u;
    let best = -1, bu = -1;
    for (let v = 0; v < pos.count; v++) {
      if (Math.abs(pos.getZ(v) - FRONT_WALL_Z) > 5 || Math.abs(pos.getX(v) - xPin) > 5) continue;
      if (u[v] > bu) { bu = u[v]; best = v; }
    }
    return { sample: s.sample_index, x_pin: +xPin.toFixed(3), hot_vertex: best, hot_x: +pos.getX(best).toFixed(3), hot_z: +pos.getZ(best).toFixed(3), hot_u: +bu.toFixed(4) };
  });
  const step = Math.abs(ld.path.step_mm);
  out.hot_spot = hot.map((h, i) => {
    if (i === 0) return h;
    const dPin = h.x_pin - hot[i - 1].x_pin, dHot = h.hot_x - hot[i - 1].hot_x;
    return { ...h, pin_travel: +dPin.toFixed(3), hot_travel: +dHot.toFixed(3), diff: +Math.abs(dHot - dPin).toFixed(3), station_mm: step };
  });
  // Tolerance 2.5 mm (one station plus the display mesh's wall point spacing): DESIGN_LOCK section 5, Gabriel 12-10
  // "Fix-fetex : A". The hot spot is the highest vertex on a flat stress top, so it hops between mesh points: the old
  // one-station rule (0.95 mm) failed 27.2 % / 29.5 % of pin pairs 15-40 mm apart on the new / old fields, 2.5 mm fails
  // 0.8 % / 9.0 % (FIX-FETEX handoff, simulated).
  const HOT_SPOT_TOL_MM = 2.5;
  out.hot_spot = out.hot_spot.map((h, i) => (i === 0 ? h : { ...h, tol_mm: HOT_SPOT_TOL_MM }));
  out.hot_spot_ok = out.hot_spot.slice(1).every((h) => h.diff <= HOT_SPOT_TOL_MM && Math.sign(h.hot_travel) === Math.sign(h.pin_travel));

  prog("9b");
  // 9b. lite (auto on SwiftShader): the prefix of the five samples
  await waitLevel("lite");
  const lite = probeLevel("lite");
  out.probe_lite = lite.map((x) => x.row);
  const probeOk = (rows) => rows.every((r) => r.fe_mode === 3 && r.drawn === r.n_verts && r.max_abs_err < 2e-4 && (r.mirror_max_abs_err ?? 0) < 2e-4 && r.shared_textures !== false && (r.mirror_mode ?? 3) === 3);
  out.probe_ok = out.probe_full.length === 5 && out.probe_lite.length === 5 && probeOk(out.probe_full) && probeOk(out.probe_lite)
    && out.probe_full[0].n_verts === NV && out.probe_lite[0].n_verts === sumMid.scaling.axis.n_lite;

  prog("9c");
  // 9c. 60 sample steps through the draw: uploads with FE colours off vs the moving field on
  const draw = chkJson.samples.map((s) => s.sample_index);
  const d0 = Math.min(...draw), d1 = Math.max(...draw);
  const steps = Array.from({ length: 60 }, (_, i) => d0 + Math.round((i * (d1 - d0)) / 59));
  const keepW = renderer.domElement.clientWidth || 1600, keepH = renderer.domElement.clientHeight || 1000;
  renderer.setSize(64, 64, false);
  const sweep = () => {
    show(steps[0]);
    const sp = spyOn();
    let moving = 0;
    try { for (const i of steps) { show(i); if (fe.state[MID]?.feMode === 3) moving++; } gl.finish(); } finally { sp.off(); }
    return { ...sp.cnt, moving_steps: moving };
  };
  try {
    document.querySelector('#va-colour [data-colour="effort"]')?.click();
    await wait(60);
    out.uploads_off = sweep();
    document.querySelector('#va-colour [data-colour="fe"]')?.click();
    for (let k = 0; k < 100 && fe.state[MID]?.kind !== "fe"; k++) await wait(25);
    await wait(50);
    out.uploads_on = sweep();
  } finally {
    renderer.setSize(keepW, keepH, false);
  }
  // the page itself compiles 2 shaders per sample step with FE colours off too (outside FE): compared, not zero
  out.uploads_ok = ["bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D", "compileShader"].every((k) => out.uploads_on[k] <= out.uploads_off[k])
    && out.uploads_on.moving_steps === 60;

  prog("9d");
  // 9d. a sample without pin load shows the baked field (mode 1, probe = .dmesh.u.f16), then a loaded one: no compile
  const noLoad = entry.samples.findIndex((e, i) => i > d1 && e?.status === "no_load");
  {
    const feKeys = () => renderer.info.programs.filter((p) => /px2-fe-/.test(p.cacheKey || "")).map((p) => p.cacheKey).sort().join("|");
    show(draw[1]);
    const base = spyOn();
    try { show(draw[3]); show(draw[2]); } finally { base.off(); } // baseline: two loaded samples, mode 3 -> mode 3
    const keys0 = feKeys(), mat3 = midPart.mesh.material;
    let st1, vp1, fd1, mat1;
    const sp = spyOn();
    try { show(noLoad); } finally { sp.off(); }
    st1 = fe.state[MID]; fd1 = fe.data.get(st1.id); mat1 = midPart.mesh.material;
    vp1 = vertexProbe(midPart.mesh.geometry, 1, midPart.mesh.material.userData.fe, renderer);
    const sp2 = spyOn();
    try { show(draw[2]); } finally { sp2.off(); }
    sp.cnt.compileShader += sp2.cnt.compileShader;
    let worst = 0;
    for (let v = 0; v < fd1.u.length; v++) worst = Math.max(worst, Math.abs(vp1.u[v] - fd1.u[v]));
    out.no_load = { sample: noLoad, status: st1.scaleInfo?.status, fe_mode: st1.feMode, max_abs_err_vs_u_f16: +worst.toExponential(2),
      next_sample: draw[2], next_mode: fe.state[MID]?.feMode, compiles: sp.cnt.compileShader, compiles_baseline_two_loaded_steps: base.cnt.compileShader,
      fe_programs_unchanged: feKeys() === keys0, material_swapped_back: midPart.mesh.material === mat3 && mat1 !== mat3 };
    out.no_load_ok = out.no_load.status === "no_load" && out.no_load.fe_mode === 1 && worst < 1e-4 && out.no_load.next_mode === 3
      && out.no_load.compiles <= out.no_load.compiles_baseline_two_loaded_steps && out.no_load.fe_programs_unchanged && out.no_load.material_swapped_back;
  }
  const feProgs = renderer.info.programs.filter((p) => /px2-fe-/.test(p.cacheKey || ""));
  out.fe_programs = feProgs.length;
  out.fe_program_modes = feProgs.map((p) => (/px2-fe-(\d)/.exec(p.cacheKey) || [])[1]).sort().join(",");
  out.programs_ok = out.fe_programs <= 5;

  prog("9e");
  // 9e. same-run frame: the moving field on both plates vs the plain (baked, mode 1) field, interleaved
  {
    const px = new Uint8Array(4), times = { moving: [], plain: [] };
    renderer.setSize(320, 200, false);
    try {
      V.setSample(draw[2]);
      for (let round = 0; round < 4; round++) {
        for (const kind of ["moving", "plain"]) {
          V.setFeScaleMode(kind === "moving" ? "live" : "baked");
          fe.paint(S.parts, S.look, S.selected, draw[2], S.payload);
          if ((fe.state[MID]?.feMode === 3) !== (kind === "moving")) throw new Error(`frame ratio: wrong mode for ${kind}`);
          for (let i = 0; i < 10; i++) {
            const t0 = performance.now();
            S.looks.syncOutlines(S.parts);
            renderer.render(S.looks.scene, V.camera);
            gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
            if (i >= 2) times[kind].push(performance.now() - t0);
          }
        }
      }
    } finally {
      V.setFeScaleMode("live");
      renderer.setSize(keepW, keepH, false);
    }
    const med = (a) => { const s = [...a].sort((x, y) => x - y); return s[Math.floor(s.length / 2)]; };
    out.frame_moving_ms = +med(times.moving).toFixed(2);
    out.frame_plain_ms = +med(times.plain).toFixed(2);
    out.frame_ratio = +(med(times.moving) / Math.max(0.01, med(times.plain))).toFixed(3);
    out.frame_ratio_ok = out.frame_ratio <= 1.15;
  }

  prog("9f");
  // 9f. bytes of the moving files: lite prefix vs full, and the texture sizes
  // FE-MOVE3: per file set (a plate and its mirror share one); the mid plate's set is the one reported, and every
  // set with both levels loaded must pass too (two moving plates since FE-MOVE3: one set's lite never meets another's full)
  const sets = new Map();
  for (const [k, p] of fe.mvCache.entries()) {
    const parts = k.split("|"), lvl = parts.pop(), set = parts.join("|");
    if (!sets.has(set)) sets.set(set, {});
    sets.get(set)[lvl] = await p;
  }
  const tot = (r) => (r?.bytes ? r.bytes.coarse + r.bytes.fine + r.bytes.row : 0);
  const midUrls = fe.state[MID]?.summary?.moving_urls;
  const midSet = midUrls ? fe.mvSetKey(midUrls) : null; // TWIN-FE-PICK: the viewer's own key (coarse2 since LIMB-TWIN)
  const recs = sets.get(midSet) || {};
  out.moving_bytes = { lite: tot(recs.lite), full: tot(recs.full) };
  out.moving_lite_ratio = +(out.moving_bytes.lite / Math.max(1, out.moving_bytes.full)).toFixed(4);
  out.texture_bytes = Object.fromEntries(Object.entries(recs).map(([k, r]) => [k, r ? { coarse: r.tex.coarse.bytes, fine: r.tex.fine.bytes } : null]));
  out.moving_lite_ratio_sets = [...sets.values()].filter((r) => tot(r.lite) > 0 && tot(r.full) > 0)
    .map((r) => +(tot(r.lite) / tot(r.full)).toFixed(4));
  out.lite_ok = out.moving_bytes.full > 0 && out.moving_lite_ratio <= 0.30 && out.moving_lite_ratio_sets.every((x) => x <= 0.30);
  show(draw[2]);
  out.status_note = fe.panelHtml(MID, draw[2], S.payload).includes("under the pin the picture is the FE load patch") && fe.state[MID]?.moving === true;
  out.pass = out.synthetic.ok && out.pins_match && out.refused_publicly === 403 && out.probe_ok && out.hot_spot_ok && out.uploads_ok
    && out.no_load_ok && out.programs_ok && out.frame_ratio_ok && out.lite_ok && out.status_note;
  await waitLevel(null);
  return out;
}

// GPU-2: a multi-load field drawn live (mode 2). Synthetic test data on the mid plate's drawn geometry: three basis
// tensor sets (MPa, xx yy zz xy yz zx) whose reference combination (weights 1, 1, 1) is the plate's baked .u.f16 x 460,
// served from blob: URLs through the page's own loader (_basisRec: fetch, raw half-float bits into the texture).
// Checks: GPU u vs the CPU reference at every vertex for three weight sets (reference, changed ratio, a zero weight),
// the reference also vs .u.f16; two probe vertices whose order swaps; no upload over 60 sample steps; FE programs.
async function superpositionChecks(V, S, fe, renderer, midPart) {
  const out = { label: "synthetic test data" };
  const MID = "SliderBody_MidPlateV2#1";
  const gl = renderer.getContext();
  const st = fe.state[MID];
  const sum = fe.byId[st?.id];
  const fd = fe.data.get(st?.id);
  const keep = { scaling: sum.scaling, inv: sum.superposition_inv_allow, entry: fe.scales.fields[sum.id], basis: fd.basis, mode: fe.scaleMode };
  const urls = [];
  const H = THREE.DataUtils.fromHalfFloat;
  const ALLOW = 460;
  try {
    const n = fd.u.length;
    out.n = n;
    const pos = midPart.mesh.geometry.attributes.position;
    const raws = [0, 1, 2].map(() => new Uint16Array(6 * n));
    const T = THREE.DataUtils.toHalfFloat;
    for (let v = 0; v < n; v++) {
      const sig = fd.u[v] * ALLOW, x = pos.getX(v), y = pos.getY(v);
      const pp = 60 * Math.sin(x / 7), c = 40 * Math.cos(y / 9);
      raws[0][6 * v] = T(0.5 * sig + pp);
      raws[1][6 * v] = T(0.5 * sig - pp - c);
      raws[2][6 * v] = T(c);
      raws[2][6 * v + 3] = T(0); // shear slots stay zero: the reference combination is uniaxial, vM = |sum xx|
    }
    for (const r of raws) urls.push(URL.createObjectURL(new Blob([r.buffer])));
    sum.scaling = { mode: "superposition", valid_u_max: 1.0, basis: [0, 1, 2].map((k) => ({ channel: `syn_${k}`, ref_load_N: 100, ref_weight: 1 })) };
    sum.superposition_inv_allow = 1 / ALLOW; // in a real field the server sends it (catalogue)
    const b = await fe._basisRec(sum, urls, n, "probe");
    out.basis_loaded = !!b && b.K === 3 && b.n === n && b.probe.idx.length === Math.min(256, n);
    fd.basis = b;
    V.setFeScaleMode("live");
    const idx = V.sampleIndex();
    const rows = fe.scales.fields[sum.id] = { peak: { scale: 1, weights: [1, 1, 1], u_peak_live: null, status: "scaled", reason: "linear superposition weights" }, samples: [] };
    const nS = S.payload.samples.length;
    const setW = (w) => { for (let i = 0; i < nS; i++) rows.samples[i] = { scale: Math.max(...w), weights: w.slice(), live_load_N: null, ref_load_N: null, u_peak_live: 0.5, status: "scaled", reason: "linear superposition weights" }; };
    const sets = { reference: [1, 1, 1], ratio: [1.4, 0.5, 1.0], zero: [1.2, 0, 0.8] };
    const cpu = (w) => {
      const u = new Float32Array(n);
      for (let v = 0; v < n; v++) {
        const s = [0, 0, 0, 0, 0, 0];
        for (let k = 0; k < 3; k++) for (let c = 0; c < 6; c++) s[c] += w[k] * H(raws[k][6 * v + c]);
        u[v] = Math.sqrt(0.5 * ((s[0] - s[1]) ** 2 + (s[1] - s[2]) ** 2 + (s[2] - s[0]) ** 2) + 3 * (s[3] ** 2 + s[4] ** 2 + s[5] ** 2)) / ALLOW;
      }
      return u;
    };
    const gpuU = {};
    out.probe = {};
    for (const [name, w] of Object.entries(sets)) {
      setW(w);
      fe.paint(S.parts, S.look, S.selected, idx, S.payload);
      const stw = fe.state[MID];
      const vp = vertexProbe(midPart.mesh.geometry, 2, midPart.mesh.material.userData.fe, renderer);
      const ref = cpu(w);
      let e = 0, eBaked = 0;
      for (let v = 0; v < n; v++) {
        if (fd.flags[v] === 1) continue;
        e = Math.max(e, Math.abs(vp.u[v] - ref[v]));
        if (name === "reference") eBaked = Math.max(eBaked, Math.abs(vp.u[v] - fd.u[v]));
      }
      gpuU[name] = vp.u;
      out.probe[name] = { weights: w, fe_mode: stw?.feMode, max_abs_err: +e.toExponential(3), points_drawn: vp.drawn };
      if (name === "reference") out.probe[name].vs_u_f16 = +eBaked.toExponential(3);
    }
    out.probe_ok = Object.values(out.probe).every((r) => r.fe_mode === 2 && r.max_abs_err <= 2e-3) && out.probe.reference.vs_u_f16 <= 2e-3;
    // two probe vertices (of the kept 256) whose order of u swaps between the reference and the changed ratio
    const pi = b.probe.idx;
    let swap = null;
    for (let i = 0; i < pi.length && !swap; i++) for (let j = i + 1; j < pi.length; j++) {
      const a = pi[i], c = pi[j];
      const d0 = gpuU.reference[a] - gpuU.reference[c], d1 = gpuU.ratio[a] - gpuU.ratio[c];
      if (Math.abs(d0) > 0.01 && Math.abs(d1) > 0.01 && Math.sign(d0) !== Math.sign(d1)) {
        swap = { a, b: c, u_ref: [+gpuU.reference[a].toFixed(4), +gpuU.reference[c].toFixed(4)], u_ratio: [+gpuU.ratio[a].toFixed(4), +gpuU.ratio[c].toFixed(4)] };
        break;
      }
    }
    out.swap = swap;
    out.swap_ok = !!swap;
    // baked (1.0x) still draws mode 1 and .u.f16
    V.setFeScaleMode("baked");
    fe.paint(S.parts, S.look, S.selected, idx, S.payload);
    out.baked_mode = fe.state[MID]?.feMode;
    const vpB = vertexProbe(midPart.mesh.geometry, 1, midPart.mesh.material.userData.fe, renderer);
    let eb = 0; for (let v = 0; v < n; v++) if (fd.flags[v] !== 1) eb = Math.max(eb, Math.abs(vpB.u[v] - fd.u[v]));
    out.baked_err = +eb.toExponential(3);
    V.setFeScaleMode("live");
    // no upload per sample: 60 steps, new weights on every sample, both looks compiled first
    const progs = (re) => renderer.info.programs.filter((pr) => re.test(pr.cacheKey || "")).length;
    const keepLook = S.look;
    for (const lk of ["realistic"]) { /* TWIN-CLEAN-UI: one look */ if (V.setLook) V.setLook(lk); fe.paint(S.parts, S.look, S.selected, idx, S.payload); renderer.render(S.looks.scene, V.camera); }
    if (V.setLook) V.setLook(keepLook);
    // page total of mode 1 + 2 programs, and the ones mode 2 adds (FE-DMESH's flat display meshes already give mode 1
    // four variants: 2 looks x smooth/flat); a multi-load part draws with 2 looks x 2 modes = 4 programs at most
    out.fe_programs_mode12 = progs(/px2-fe-[12]/);
    out.fe_programs_mode2 = progs(/px2-fe-2/);
    out.fe_programs_mode1 = progs(/px2-fe-1/);
    out.fe_programs_per_part = out.fe_programs_mode2 + 2;
    for (let i = 0; i < nS; i++) rows.samples[i] = { scale: 1, weights: [0.5 + (i % 7) / 7, 1 - (i % 5) / 5, (i % 3) / 3], live_load_N: null, ref_load_N: null, u_peak_live: 0.5, status: "scaled", reason: "linear superposition weights" };
    fe.paint(S.parts, S.look, S.selected, 0, S.payload); renderer.render(S.looks.scene, V.camera);
    const names = ["bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D", "compileShader"], orig = {}, cnt = {};
    for (const k of names) { orig[k] = gl[k]; cnt[k] = 0; gl[k] = function (...a) { cnt[k]++; return orig[k].apply(this, a); }; }
    try {
      for (let i = 0; i < 60; i++) { const k = (i * 4) % nS; fe.paint(S.parts, S.look, S.selected, k, S.payload); renderer.render(S.looks.scene, V.camera); }
      gl.finish();
    } finally { for (const k of names) gl[k] = orig[k]; }
    out.uploads_60_steps = cnt;
    out.uploads_ok = cnt.texImage2D === 0 && cnt.texSubImage2D === 0 && cnt.texStorage2D === 0 && cnt.compileShader === 0 && fe.state[MID]?.feMode === 2;
    out.programs_ok = out.fe_programs_mode2 <= 2 && out.fe_programs_per_part <= 4;
    out.pass = out.basis_loaded && out.probe_ok && out.swap_ok && out.baked_mode === 1 && out.baked_err <= 2e-3 && out.uploads_ok && out.programs_ok;
  } catch (err) {
    out.error = String(err && err.stack ? err.stack : err).slice(0, 600);
    out.pass = false;
  } finally {
    sum.scaling = keep.scaling;
    if (keep.inv === undefined) delete sum.superposition_inv_allow; else sum.superposition_inv_allow = keep.inv;
    fe.scales.fields[sum.id] = keep.entry;
    if (fd.basis?.tex && fd.basis !== keep.basis) fd.basis.tex.dispose();
    fd.basis = keep.basis;
    fe.basisCache?.clear();
    for (const u of urls) URL.revokeObjectURL(u);
    V.setFeScaleMode(keep.mode);
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
  }
  return out;
}

// ------------------------------------------------------------------ GPU-3: held faces, band-edge smoothing, legend-true
const s2l = (b) => { const c = b / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
const l2s = (c) => Math.round(255 * (c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055));
const maxDiff = (a, b) => Math.max(...[0, 1, 2].map((c) => Math.abs(a[c] - b[c])));
function fnv(px) { let h = 0x811c9dc5; for (let i = 0; i < px.length; i++) { h ^= px[i]; h = Math.imul(h, 0x01000193) >>> 0; } return h.toString(16).padStart(8, "0"); }

async function gpu3Checks(V, S, fe, renderer, midPart, stMid, fdMid, iPeak, uploadsOff) {
  const out = {}, t0 = performance.now();
  // seconds spent in each sub-section (diagnostic only)
  out.t_s = {};
  const tm = (k) => { out.t_s[k] = +((performance.now() - t0) / 1000).toFixed(1); };
  // the picture options are off by default (look lock 12-09): the defaults first, then the fade turned on for 10a-10c
  const fadeKeep = fe.fadeHeld, edgeKeep = fe.edgeAA, legKeep = fe.legendTrue;
  out.defaults_off = { fade: fadeKeep, edge: edgeKeep, legend_true: legKeep };
  fe.setEdgeAA(true); // on the check page the uniform stays 0 even with the option on
  fe.setFadeHeld(true);
  fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
  // 10a. Held faces in the ramp probe: flag 2 faded (fade on), plain (fade off), flag 3 + 2 the no-value dark grey; three u values
  const at = (r, u) => { const j = Math.round(((u + 0.1) / 1.4) * r.W - 0.5); return [r.px[4 * j], r.px[4 * j + 1], r.px[4 * j + 2]]; };
  const us = [0.2, 0.5, 0.8];
  const rOn = rampProbe(0, 0, renderer, { held: true, heldDim: FE_HELD_DIM });
  const rOff = rampProbe(0, 0, renderer, { held: true, heldDim: 0 });
  const rBoth = rampProbe(0, -1, renderer, { held: true, heldDim: FE_HELD_DIM }); // no-value grey wins over the fade
  out.held_probe = us.map((u) => {
    const plain = hex(feColour(u, 0));
    const faded = plain.map((b) => l2s(s2l(b) * (1 - FE_HELD_DIM) + 0.35 * FE_HELD_DIM));
    const gOn = at(rOn, u), gOff = at(rOff, u), gBoth = at(rBoth, u);
    return { u, faded_expected: faded, faded_got: gOn, fade_on_diff: maxDiff(gOn, faded), plain_got: gOff, fade_off_diff: maxDiff(gOff, plain),
      both_flags_got: gBoth, both_flags_diff: maxDiff(gBoth, hex(NOT_CONVERGED_COLOUR)) };
  });
  tm("probes_10a");
  out.held_probe_ok = out.held_probe.every((r) => r.fade_on_diff <= 1 && r.fade_off_diff <= 1 && r.both_flags_diff === 0);
  // the mid plate's held vertices carry flag 2 (exporter bc_regions, display or twin vertices)
  const bcVerts = new Set((fdMid.bcRegions || []).flatMap((b) => b.vertices || []));
  let nFlag2 = 0, nFlag2NotListed = 0;
  for (let v = 0; v < fdMid.flags.length; v++) if (fdMid.flags[v] === 2) { nFlag2++; if (!bcVerts.has(v)) nFlag2NotListed++; }
  out.mid_held = { regions: (fdMid.bcRegions || []).map((b) => [b.where, (b.vertices || []).length]), flag2: nFlag2, flag2_not_listed: nFlag2NotListed,
    peak_vertex_flag: fdMid.flags[iPeak], dim_uniform: midPart.mesh.material.userData.fe.uFeHeldDim.value };
  out.mid_held_ok = nFlag2 > 0 && nFlag2NotListed === 0 && fdMid.flags[iPeak] !== 2 && out.mid_held.dim_uniform === (fe.fadeHeld ? FE_HELD_DIM : 0);
  // a v1.1 field without bc_regions loads as before: no flag 2
  const legacy = fe._buildRecord({ ...fdMid.meta, bc_regions: undefined, dmesh_bc_regions: undefined }, new Float32Array(fdMid.u), null, { notConverged: [] });
  out.legacy_no_flag2 = !legacy.flags.some((f) => f === 2) && legacy.bcRegions.length === 0;
  // legend line, part panel, legend peak = governing_peak
  fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
  const leg = fe.legendHtml(V.sampleIndex(), S.payload), con = fe.contourHtml(V.sampleIndex(), S.payload);
  const pan = fe.panelHtml("SliderBody_MidPlateV2#1", V.sampleIndex(), S.payload);
  const where0 = fdMid.bcRegions?.[0]?.where || "?";
  out.legend_line = /faded: held faces \(model artefact\)/.test(leg) && /faded: held faces \(model artefact\)/.test(con);
  out.panel_names = pan.includes(where0) && /Held faces/.test(pan);
  fe.setFadeHeld(false);
  fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
  out.legend_line_gone_when_off = !/faded: held faces/.test(fe.legendHtml(V.sampleIndex(), S.payload)) && midPart.mesh.material.userData.fe.uFeHeldDim.value === 0;
  fe.setFadeHeld(true);
  fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
  const gp = fdMid.meta.governing_peak, pm = fdMid.meta.part_max;
  out.peak = { governing_twin_u: gp?.twin_u, part_max_vm: pm?.vm_MPa, governing_vm: gp?.twin_vm_MPa, legend_uBaked: fe.state["SliderBody_MidPlateV2#1"]?.uBaked };
  out.peak_ok = fe.state["SliderBody_MidPlateV2#1"]?.uBaked === gp?.twin_u;
  tm("held_10a");

  // 10b. Band-edge smoothing: off = the exact bands; on = only pixels within one pixel of an edge change, and those lie
  // between the two neighbouring band colours
  {
    const a0 = rampProbe(FE_BANDS, 0, renderer, { edgeAA: 0 }), a1 = rampProbe(FE_BANDS, 0, renderer, { edgeAA: 1 });
    const pxPerBand = a0.W / (1.4 * FE_BANDS);
    let changed = 0, farChanged = 0, notBetween = 0, worstFar = 0, offExact = 0;
    for (let j = 0; j < a0.W; j++) {
      const u = a0.uAt(j);
      const g0 = [a0.px[4 * j], a0.px[4 * j + 1], a0.px[4 * j + 2]], g1 = [a1.px[4 * j], a1.px[4 * j + 1], a1.px[4 * j + 2]];
      const edgeDistPx = u > 0 && u < 1 ? Math.abs(u * FE_BANDS - Math.round(u * FE_BANDS)) * pxPerBand : Infinity;
      if (u > 0.002 && u < 0.998 && !(edgeDistPx < 1.0) && maxDiff(g0, hex(feColour(u, FE_BANDS))) > 1) offExact++;
      const d = maxDiff(g0, g1);
      if (d === 0) continue;
      changed++;
      if (!(edgeDistPx <= 1.0)) { farChanged++; worstFar = Math.max(worstFar, d); continue; }
      const k = Math.round(u * FE_BANDS);
      const lo = hex(feColour((k - 0.5) / FE_BANDS, FE_BANDS)), hi = hex(feColour((k + 0.5) / FE_BANDS, FE_BANDS));
      if (![0, 1, 2].every((c) => g1[c] >= Math.min(lo[c], hi[c]) - 1 && g1[c] <= Math.max(lo[c], hi[c]) + 1)) notBetween++;
    }
    out.edge_aa = { px_per_band: +pxPerBand.toFixed(2), changed_px: changed, changed_further_than_1px: farChanged, worst_far_diff: worstFar,
      edge_px_not_between_bands: notBetween, aa_off_px_off_legend: offExact, check_flag_uniform: midPart.mesh.material.userData.fe.uFeEdgeAA.value };
    tm("edge_10b");
    out.edge_aa_ok = changed > 0 && farChanged === 0 && notBetween === 0 && offExact === 0 && out.edge_aa.check_flag_uniform === 0;
  }

  // 10c. Legend-true colours: the projected governing-peak pixel equals its legend swatch (both looks, real lights,
  // no flat-light trick); off -> the picture is unchanged (hash of one view before and after a round trip)
  const keep = { look: S.look, scale: fe.scaleMode, outl: S.looks.outlines, sel: S.selected, pos: V.camera.position.clone(), tgt: V.controls.target.clone(),
    up: V.camera.up.clone(), near: V.camera.near, far: V.camera.far, vis: S.parts.map((p) => p.mesh.visible) };
  const gl = renderer.getContext();
  out.legend_true = {};
  try {
    V.select(null);
    V.setFeScaleMode("baked");
    S.looks.setOutlines(false);
    for (const p of S.parts) p.mesh.visible = p === midPart;
    midPart.mesh.updateMatrixWorld(true);
    const tri = findPeakTriangle(midPart.mesh.geometry, iPeak);
    const pAimWorld = tri.pPeak.clone().multiplyScalar(0.96).addScaledVector(tri.pB, 0.02).addScaledVector(tri.pC, 0.02).applyMatrix4(midPart.mesh.matrixWorld);
    const nWorld = tri.normal.clone().transformDirection(midPart.mesh.matrixWorld).normalize();
    if (Math.abs(nWorld.z) > 0.9) V.camera.up.set(1, 0, 0);
    V.camera.position.copy(pAimWorld).addScaledVector(nWorld, stMid.usingDmesh ? 2.0 : 25);
    V.controls.target.copy(pAimWorld);
    V.camera.near = stMid.usingDmesh ? 0.1 : 0.5; V.camera.far = 200; V.camera.updateProjectionMatrix(); V.controls.update(); V.camera.updateMatrixWorld();
    const shot = () => {
      renderer.setRenderTarget(null);
      renderer.render(S.looks.scene, V.camera);
      const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, ndc = pAimWorld.clone().project(V.camera);
      const x = Math.max(0, Math.min(w - 1, Math.floor((ndc.x * 0.5 + 0.5) * w))), y = Math.max(0, Math.min(h - 1, Math.floor((ndc.y * 0.5 + 0.5) * h)));
      const all = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, all);
      const o = 4 * (y * w + x);
      return { px: [all[o], all[o + 1], all[o + 2]], hash: fnv(all), xy: [x, y] };
    };
    const swatch = hex(feColour(fdMid.u[iPeak], feBands()));
    let progs0 = null;
    for (const look of ["realistic"]) { // TWIN-CLEAN-UI: the engineering look is gone
      fe.setLegendTrue(false);
      V.setLook(look);
      fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
      const off1 = shot();
      fe.setLegendTrue(true);
      fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
      const on = shot();
      if (progs0 === null) progs0 = renderer.info.programs.length;
      fe.setLegendTrue(false);
      fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
      const off2 = shot();
      out.legend_true[look] = { swatch, on_px: on.px, on_diff_255: maxDiff(on.px, swatch), off_px: off1.px, off_diff_255: maxDiff(off1.px, swatch),
        hash_off_before: off1.hash, hash_off_after: off2.hash, hash_on: on.hash, xy: on.xy };
      tm(`legend_true_${look}`);
    }
    // 60 sample steps with legend-true on and the fade on: no upload, no shader compile (realistic look)
    fe.setLegendTrue(true);
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
    renderer.render(S.looks.scene, V.camera);
    for (const p of S.parts) p.mesh.visible = true;
    tm("before_sweep");
    out.sweep_on = countSampleSweepUploads(V, 60);
    tm("sweep_10c");
    fe.setLegendTrue(false);
    out.programs_on_switch = renderer.info.programs.length - (progs0 ?? 0);
  } finally {
    fe.setLegendTrue(false);
    S.parts.forEach((p, i) => { p.mesh.visible = keep.vis[i]; });
    S.looks.setOutlines(keep.outl);
    V.camera.position.copy(keep.pos); V.controls.target.copy(keep.tgt); V.camera.up.copy(keep.up);
    V.camera.near = keep.near; V.camera.far = keep.far; V.camera.updateProjectionMatrix(); V.controls.update(); V.camera.updateMatrixWorld();
    V.setLook(keep.look); V.setFeScaleMode(keep.scale);
    if (keep.sel) V.select(keep.sel);
    V.draw();
  }
  fe.setFadeHeld(fadeKeep); fe.setEdgeAA(edgeKeep); fe.setLegendTrue(legKeep);
  fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
  tm("restored");
  const lt = out.legend_true;
  out.legend_true_ok = ["realistic"].every((k) => lt[k] && lt[k].on_diff_255 <= 2 && lt[k].hash_off_before === lt[k].hash_off_after);
  out.sweep_on_ok = !!out.sweep_on && ["bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D", "compileShader"].every((k) => out.sweep_on[k] <= (uploadsOff?.[k] ?? 0));
  out.defaults_off_ok = !out.defaults_off.fade && !out.defaults_off.edge && !out.defaults_off.legend_true;
  out.pass = out.defaults_off_ok && out.held_probe_ok && out.mid_held_ok && out.legacy_no_flag2 && out.legend_line && out.panel_names && out.legend_line_gone_when_off && out.peak_ok &&
    out.edge_aa_ok && out.legend_true_ok && out.sweep_on_ok;
  return out;
}

export async function runFeCheck() {
  for (let k = 0; k < 3600 && !(window.PX2V?.ready && document.body.dataset.wsReady === "1") && !window.PX2V?.error; k++) {
    await wait(50);
  }
  const V = window.PX2V;
  if (!V?.ready || typeof V.setLook !== "function") {
    return {
      pass: false,
      v_ready: !!V?.ready,
      v_error: V?.error || "viewer boot timed out before ready",
      ws_ready: document.body?.dataset?.wsReady || null,
      console_errors: V?.S?.consoleErrors || [],
    };
  }
  const S = V.S;
  // TWIN-GAB4: the FE mesh overlay now turns on with the FE stress view. This check's probes (screen pixel, shader
  // programs, dmesh FE on/off step ratio) measure the FE colours alone, as when their limits were set: the mesh is held
  // off here. Its own fetches, pixels and frame cost are test_view_mesh.py's (VIEW-MESH), stated in TWIN-GAB4.md.
  V.overlays.holdOff("fe_mesh");
  const fe = S.feStress;
  const renderer = S.looks.renderer;
  const err0 = S.consoleErrors.length;
  const res = { build: S.run?.build?.build || "p2_pick", viewport: [innerWidth, innerHeight] };
  // seconds since navigation at each step (diagnostic only: where the self-test spends its time)
  res.phase_s = { ready: +(performance.now() / 1000).toFixed(1) };
  const mark = (k) => { res.phase_s[k] = +(performance.now() / 1000).toFixed(1); window.__feCheckPhase = res.phase_s; };
  try {
  if (new URLSearchParams(location.search).get("femoveonly") === "1") {
    // development aid: section 9 alone (the test runs the whole check)
    document.querySelector('#va-colour [data-colour="fe"]')?.click();
    for (let k = 0; k < 400 && !(fe.scales && fe.state["SliderBody_MidPlateV2#1"]?.kind === "fe" && fe.state["MirrorSliderBody_MidPlateV2#1"]?.kind === "fe"); k++) await wait(50);
    res.moving = await movingChecks(V, S, fe, renderer, S.byNode["SliderBody_MidPlateV2#1"], S.byNode["MirrorSliderBody_MidPlateV2#1"]);
    res.console_errors = S.consoleErrors.slice(err0);
    res.pass = res.moving.pass === true && res.console_errors.length === 0;
    return res;
  }
  if (new URLSearchParams(location.search).get("fegpu3only") === "1") {
    // development aid: section 10 alone (the test runs the whole check)
    document.querySelector('#va-colour [data-colour="effort"]')?.click();
    await wait(120);
    const upOff = countSampleSweepUploads(V, 60);
    document.querySelector('#va-colour [data-colour="fe"]')?.click();
    for (let k = 0; k < 600 && !(fe.scales && fe.state["SliderBody_MidPlateV2#1"]?.kind === "fe"); k++) await wait(50);
    const mid = S.byNode["SliderBody_MidPlateV2#1"], st = fe.state["SliderBody_MidPlateV2#1"], fd = fe.data.get(st?.id);
    const pk = st.usingDmesh ? fd.meta.governing_peak.fe_at_B : fd.meta.governing_peak.twin_at_B, pos = mid.mesh.geometry.attributes.position;
    let ip = 0, bd = Infinity;
    for (let v = 0; v < pos.count; v++) { const d = Math.hypot(pos.getX(v) - pk[0], pos.getY(v) - pk[1], pos.getZ(v) - pk[2]); if (d < bd) { bd = d; ip = v; } }
    res.gpu3 = await gpu3Checks(V, S, fe, renderer, mid, st, fd, ip, upOff);
    res.console_errors = S.consoleErrors.slice(err0);
    res.pass = res.gpu3.pass === true && res.console_errors.length === 0;
    return res;
  }
  mark("before_1");
  // 1. Frame time, shader baseline (both looks), and 60-step GL upload count with FE off
  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  await wait(120);
  V.setLook("realistic");
  S.looks.syncOutlines(S.parts);
  renderer.render(S.looks.scene, V.camera);
  V.setLook("realistic");
  S.looks.syncOutlines(S.parts);
  renderer.render(S.looks.scene, V.camera);
  const progBeforeFe = renderer.info.programs.length;
  res.frame_time_off = measureSyncFrameTime(V, 5, 2);
  res.uploads_off = countSampleSweepUploads(V, 60);

  mark("before_2");
  // 2. Switch to FE stress via More -> Colour -> FE stress, compile both looks, count programs & 60-step uploads
  // Every part's field must land before anything below is read. This waited for all of them to be painted, which never
  // came (the two eccentric bushes have no data at this sample, by design), so it always ran out after 200 turns of 50 ms,
  // on a PC at 90-100 % CPU with fields still loading (12-23: no plate field, or its mirror's not yet). It is harness
  // time, not a limit on the page: FE_LAND_S by the clock, and what has not landed by then fails by name.
  const tFe = performance.now(), FE_LAND_S = 180;
  const noData = (p) => fe.state[p.node]?.kind === "refused" && fe.state[p.node].noData === true;
  const notLanded = () => (fe.feParts || []).filter((p) => fe.state[p.node]?.kind !== "fe" && !noData(p));
  let landed = false;
  document.querySelector('#va-colour [data-colour="fe"]')?.click();
  while (!landed && performance.now() - tFe < FE_LAND_S * 1000) {
    await wait(50);
    if (
      S.feStressOn &&
      fe.scales &&
      fe.state["SliderBody_MidPlateV2#1"]?.kind === "fe" &&
      fe.state["MirrorSliderBody_MidPlateV2#1"]?.kind === "fe" &&
      fe.data.get(fe.state["SliderBody_MidPlateV2#1"].id)?.moving && // GPU-MOVE: moving lines attached (they load after the baked field)
      fe.feParts?.length > 0 &&
      notLanded().length === 0
    ) {
      landed = true;
    }
  }
  res.fe_landed = { all: landed, parts: fe.feParts?.length || 0, seconds: +((performance.now() - tFe) / 1000).toFixed(1),
    no_data: (fe.feParts || []).filter(noData).map((p) => p.node),
    not_landed: notLanded().map((p) => `${p.node}: ${fe.state[p.node]?.kind || "none"}`) };
  if (!landed) throw new Error(`FE fields not all shown after ${FE_LAND_S} s: ${JSON.stringify(res.fe_landed)}`);
  await wait(80);
  res.fe_on = S.feStressOn;
  res.colour_remembered = (() => { try { return localStorage.getItem("px2.va.colour"); } catch { return null; } })();
  V.setLook("realistic");
  S.looks.syncOutlines(S.parts);
  renderer.render(S.looks.scene, V.camera);
  const progAfterFe = renderer.info.programs.length;
  res.new_fe_programs = progAfterFe - progBeforeFe;
  res.frame_time_on = measureSyncFrameTime(V, 5, 2);

  const midPart = S.byNode["SliderBody_MidPlateV2#1"];
  const mirPart = S.byNode["MirrorSliderBody_MidPlateV2#1"];
  const camPart = S.byNode["LeftCam#1"];
  const stMid = fe.state["SliderBody_MidPlateV2#1"];
  const fdMid = fe.data.get(stMid?.id);
  const twinGeomMid = fe.twinGeoms.get("SliderBody_MidPlateV2#1") || midPart.mesh.geometry;
  const twinVertsMid = twinGeomMid.attributes.position.count;

  const verU0 = fdMid.attrU.version;
  const verFlag0 = fdMid.attrFlag.version;
  res.uploads_on = countSampleSweepUploads(V, 60);
  const verU1 = fdMid.attrU.version;
  const verFlag1 = fdMid.attrFlag.version;
  res.no_upload_ok =
    res.uploads_on.bufferData <= res.uploads_off.bufferData &&
    res.uploads_on.bufferSubData <= res.uploads_off.bufferSubData &&
    res.uploads_on.texImage2D <= res.uploads_off.texImage2D &&
    verU1 === verU0 && verFlag1 === verFlag0;
  const feShadingModes = new Set(Object.values(fe.state).filter((x) => x.kind === "fe").map((x) => !!x.usingDmesh)).size || 1;
  res.fe_shading_modes = feShadingModes;
  res.max_fe_programs = 2 * feShadingModes;
  res.programs_ok = res.new_fe_programs <= res.max_fe_programs;

  mark("before_3");
  // 3. Vertex probe at 3 scales (1.0 baked, live draw sample, and 2.5) + legend check
  const posAttr = midPart.mesh.geometry.attributes.position;
  const pkB = stMid.usingDmesh ? fdMid.meta.governing_peak.fe_at_B : fdMid.meta.governing_peak.twin_at_B;
  const expPeakU = stMid.usingDmesh
    ? fdMid.meta.governing_peak.fe_vm_MPa / fdMid.meta.allowable_MPa
    : fdMid.meta.governing_peak.twin_u;
  let iPeak = 0;
  let bestD = Infinity;
  for (let v = 0; v < posAttr.count; v++) {
    const d = Math.hypot(posAttr.getX(v) - pkB[0], posAttr.getY(v) - pkB[1], posAttr.getZ(v) - pkB[2]);
    if (d < bestD) { bestD = d; iPeak = v; }
  }
  // FE-EXPORT Decision 11: a display mesh's lite level holds the FE corner nodes only. When the governing peak sits on
  // a C3D10 mid-side node it is not a drawn lite vertex (MidPlateV2 on 0be9d: nearest lite vertex 0.04 mm away), so the
  // peak value is checked on the full level (8a) instead, where every boundary node is drawn.
  const peakOnDrawnVertex = !stMid.usingDmesh || bestD < 1e-3;
  res.baked_peak_vertex = { index: iPeak, dist_mm: +bestD.toFixed(4), stored_u: +fdMid.u[iPeak].toFixed(4), expected_u: +expPeakU.toFixed(4), meta_twin_u: fdMid.meta.governing_peak.twin_u, on_drawn_vertex: peakOnDrawnVertex };

  function checkVertexScale(targetScale) {
    const U = midPart.mesh.material.userData.fe;
    const vp = vertexProbe(midPart.mesh.geometry, 1, U, renderer);
    let maxErr = 0;
    for (let v = 0; v < fdMid.u.length; v++) {
      maxErr = Math.max(maxErr, Math.abs(vp.u[v] - fdMid.u[v] * targetScale));
    }
    return {
      uniform_scale: U.uFeScale.value,
      expected_scale: targetScale,
      points_drawn: vp.drawn,
      n_verts: fdMid.u.length,
      max_abs_err: +maxErr.toExponential(3),
    };
  }

  V.setFeScaleMode("baked");
  await wait(80);
  const vpBaked = checkVertexScale(1.0);

  // Legend checks in baked mode
  const contourEl = document.getElementById("ws-contour");
  // textContent, not innerText: the case/allowable/status line (.cmax) is in the legend's DOM but not drawn since
  // 53c1a592 (Gabriel 12-20 ~17:25, overlaps at 1920x1080: that long line ran over the model; it shows in Inspect)
  const contourTxt = contourEl?.textContent || "";
  const peakEl = contourEl?.querySelector(".fe-peak-u");
  const shownPeakU = peakEl?.textContent?.trim();
  const shownPeakExact = peakEl?.dataset?.u ? Number(peakEl.dataset.u) : null;
  const activeEntry = fe.activeEntry(V.sampleIndex(), S.payload);
  const activeMeta = fe.data.get(activeEntry?.id)?.meta || activeEntry?.summary;
  const expectedAllow = `${Number(activeMeta.allowable_MPa).toFixed(0)} MPa`;
  res.legend = {
    active_part: activeMeta.part,
    shown_peak_u: shownPeakU,
    shown_peak_exact: shownPeakExact,
    expected_peak_u: activeMeta.governing_peak.twin_u.toFixed(2),
    expected_peak_exact: activeMeta.governing_peak.twin_u,
    has_case: contourTxt.includes(activeMeta.load_case),
    has_allowable: contourTxt.includes(expectedAllow),
    has_simulated: /simulated/i.test(contourTxt),
    has_baked_vs_live: /baked/i.test(contourTxt) && /live/i.test(contourTxt),
  };
  res.legend_ok = res.legend.shown_peak_u === res.legend.expected_peak_u &&
    res.legend.shown_peak_exact === res.legend.expected_peak_exact &&
    res.legend.has_case && res.legend.has_allowable && res.legend.has_simulated && res.legend.has_baked_vs_live;

  mark("before_4");
  // 4. Mirror part, parts without FE field, and TWIN-EDGE outlines
  res.mirror_painted = fe.state["MirrorSliderBody_MidPlateV2#1"]?.kind === "fe" && mirPart.mesh.material.userData?.feStress === true;
  res.cam_painted = fe.state["LeftCam#1"]?.kind === "fe" && camPart.mesh.material.userData?.feStress === true;   // FE-CAM registers LeftCam fields
  res.outlines_ok = midPart.edges?.visible === true && typeof midPart.mesh.material.userData?.outlineLum === "number";

  mark("before_5");
  // 5. Live scaling on a draw sample with live slot_front_N away from 1.0x
  V.setFeScaleMode("live");
  const drawIdx = S.payload.samples.findIndex((s, i) => {
    const e = fe.scales.fields[stMid.id]?.samples?.[i];
    return s.phase === "draw" && e && (e.status === "scaled" || e.status === "ratio_drift") && Math.abs(e.scale - 1.0) > 0.05;
  });
  V.setSample(drawIdx >= 0 ? drawIdx : 50);
  await wait(80);
  const liveState = fe.state["SliderBody_MidPlateV2#1"];
  const scLive = liveState.scaleInfo;
  const vpLive = checkVertexScale(scLive.scale);

  // Scale 2.5 vertex probe
  const origDrawEntry = fe.scales.fields[stMid.id].samples[V.sampleIndex()];
  let vp25;
  try {
    fe.scales.fields[stMid.id].samples[V.sampleIndex()] = { scale: 2.5, live_load_N: 375.8, ref_load_N: scLive.ref_load_N, status: "past_yield", reason: "linear extrapolation past yield" };
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
    vp25 = checkVertexScale(2.5);
  } finally {
    fe.scales.fields[stMid.id].samples[V.sampleIndex()] = origDrawEntry;
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
  }
  res.vertex_probe = { baked: vpBaked, live: vpLive, scale_2_5: vp25 };
  res.vertex_probe_ok =
    [vpBaked, vpLive, vp25].every((x) => x.points_drawn === x.n_verts && x.max_abs_err < 1e-4) &&
    (peakOnDrawnVertex ? Math.abs(fdMid.u[iPeak] - expPeakU) < 2e-3 : true);
  res.live = {
    sample_idx: V.sampleIndex(),
    scale: scLive.scale,
    live_load_N: scLive.live_load_N,
    ref_load_N: scLive.ref_load_N,
    status: scLive.status,
    reason: scLive.reason,
  };
  res.live_ok = res.live.status !== "exact" && res.vertex_probe.live.max_abs_err < 1e-4;

  mark("before_5b");
  // 5b. Ramp probe: continuous, the FE scale's 12 bands, dark red above 1.0, dark grey flag 3, hatched flag 1
  {
    const rampRes = {};
    for (const bands of [0, FE_BANDS]) {
      const r = rampProbe(bands, 0, renderer);
      let worst = 0, skipped = 0, bad = 0, redWorst = 0;
      const expRed = hex(FE_OVER_LIMIT);
      for (let j = 0; j < r.W; j++) {
        const u = r.uAt(j);
        const edge = Math.abs(u - 1) < 0.0012 || (bands && u > 0 && u < 1 && Math.abs(u * bands - Math.round(u * bands)) < 0.012);
        if (edge) { skipped++; continue; }
        const ex = hex(feColour(u, bands));
        const d = Math.max(...[0, 1, 2].map((c) => Math.abs(r.px[4 * j + c] - ex[c])));
        worst = Math.max(worst, d);
        if (d > 1) bad++;
        if (u > 1.01) {
          redWorst = Math.max(redWorst, ...[0, 1, 2].map((c) => Math.abs(r.px[4 * j + c] - expRed[c])));
        }
      }
      rampRes[bands ? "bands12" : "continuous"] = { worst_diff_255: worst, pixels_over_1: bad, red_above_1_diff: redWorst, edge_skipped: skipped };
    }
    // Gabriel 12-20: flag 3 (no valid value, mark -1) is the dark grey; flag 1 (not converged, mark 1) is the value's
    // colour under the screen-space diagonal hatch (a 1-px ramp row: gl_FragCoord = (j + 0.5, 0.5))
    const rn = rampProbe(FE_BANDS, -1, renderer);
    const expNc = hex(NOT_CONVERGED_COLOUR);
    const rh = rampProbe(0, 1, renderer);
    let hatchWorst = 0, hatchDark = 0, hatchPlain = 0;
    for (let j = 0; j < rh.W; j++) {
      const u = rh.uAt(j);
      if (u < 0.02 || u > 0.98) continue;
      const plain = hex(feColour(u, 0)), dark = (j + 1) % FE_HATCH_PERIOD < FE_HATCH_ON;
      const ex = dark ? plain.map((b) => l2s(s2l(b) * (1 - FE_HATCH_DARK))) : plain;
      hatchWorst = Math.max(hatchWorst, ...[0, 1, 2].map((c) => Math.abs(rh.px[4 * j + c] - ex[c])));
      if (dark) hatchDark++; else hatchPlain++;
    }
    rampRes.nc_hatch = { worst_diff_255: hatchWorst, dark_px: hatchDark, plain_px: hatchPlain };
    const ncDiff = Math.max(...[0, 1, 2].map((c) => Math.abs(rn.px[2800 + c] - expNc[c])));
    rampRes.not_converged_rgb = [rn.px[2800], rn.px[2801], rn.px[2802]];
    rampRes.not_converged_diff = ncDiff;
    res.ramp_probe = rampRes;
    res.ramp_probe_ok =
      rampRes.continuous.pixels_over_1 === 0 && rampRes.continuous.red_above_1_diff <= 1 &&
      rampRes.bands12.pixels_over_1 === 0 && rampRes.bands12.red_above_1_diff <= 1 &&
      ncDiff === 0 && hatchWorst <= 1 && hatchDark > 0 && hatchPlain > 0;
  }

  mark("before_5c");
  // 5c. Demo field and synthetic 20-part / 100k+ vertex paint() timing (median of 30 after warm-up)
  const demoTimes = [];
  const demoBatched = [];
  for (let i = 0; i < 35; i++) {
    const idx = Math.max(0, Math.min(S.payload.samples.length - 1, (drawIdx >= 0 ? drawIdx : 50) + (i % 10) - 5));
    const t0 = performance.now();
    fe.paint(S.parts, S.look, S.selected, idx, S.payload);
    const dt = performance.now() - t0;
    if (i >= 5) demoTimes.push(dt);
  }
  const DB = 100;
  for (let i = 0; i < 35; i++) {
    const t0 = performance.now();
    for (let k = 0; k < DB; k++) {
      const idx = Math.max(0, Math.min(S.payload.samples.length - 1, (drawIdx >= 0 ? drawIdx : 50) + ((i + k) % 10) - 5));
      fe.paint(S.parts, S.look, S.selected, idx, S.payload);
    }
    const dt = (performance.now() - t0) / DB;
    if (i >= 5) demoBatched.push(dt);
  }
  demoTimes.sort((a, b) => a - b);
  demoBatched.sort((a, b) => a - b);
  const demoMed = demoTimes[Math.floor(demoTimes.length / 2)];
  const demoBatchMed = demoBatched[Math.floor(demoBatched.length / 2)];
  const nFeParts = Object.values(fe.state).filter((x) => x.kind === "fe").length || 1;
  res.demo_paint_ms = {
    n_fe_parts: nFeParts,
    median_ms: +demoMed.toFixed(4),
    per_part_ms: +(demoMed / nFeParts).toFixed(4),
    batched_median_ms: +demoBatchMed.toFixed(4),
    batched_per_part_ms: +(demoBatchMed / nFeParts).toFixed(4),
  };
  fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
  res.synthetic_paint_ms = measureSyntheticPaint(S, S.look, S.selected, S.payload);

  mark("before_5d");
  // 5d. Outline contrast: lumFromHist within 0.02 of exact mean luminance at 5 scales
  const histScales = [0.5, 1.0, 1.5, 2.5, 5.0];
  const activeBands = feBands();
  res.outline_hist = histScales.map((s) => {
    const hLum = lumFromHist(fdMid.hist, s, activeBands);
    const exLum = exactMeanLum(fdMid.u, fdMid.flags, s, activeBands);
    return { scale: s, hist_lum: +hLum.toFixed(4), exact_lum: +exLum.toFixed(4), diff: +Math.abs(hLum - exLum).toFixed(5) };
  });
  res.outline_hist_ok = res.outline_hist.every((x) => x.diff < 0.02);

  mark("before_5e");
  // 5e. One screen pixel: legend-true FE colours (unlit, not tone mapped; TWIN-CLEAN-UI: was the engineering look's flat light) -> projected governing-peak vertex within 3/255
  const keepLook = S.look;
  const keepLegendTrue = fe.legendTrue;
  const keepScaleMode = fe.scaleMode;
  const keepOutlines = S.looks.outlines;
  const keepSelected = S.selected;
  const keepCamPos = V.camera.position.clone();
  const keepTarget = V.controls.target.clone();
  const keepUp = V.camera.up.clone();
  const keepNear = V.camera.near;
  const keepFar = V.camera.far;
  const keepVis = S.parts.map((p) => p.mesh.visible);
  const lights = [];
  S.looks.scene.traverse((o) => { if (o.isLight) lights.push({ light: o, intensity: o.intensity }); });
  const flatAmb = new THREE.AmbientLight(0xffffff, Math.PI);
  try {
    V.select(null);
    fe.setLegendTrue(true);
    V.setFeScaleMode("baked");
    S.looks.setOutlines(false);
    for (const p of S.parts) p.mesh.visible = p === midPart;
    for (const x of lights) x.light.intensity = 0;
    S.looks.scene.add(flatAmb);
    midPart.mesh.updateMatrixWorld(true);
    const tri = findPeakTriangle(midPart.mesh.geometry, iPeak);
    if (!tri) throw new Error("No non-degenerate triangle at governing peak vertex");
    const pAim = tri.pPeak.clone().multiplyScalar(0.96).addScaledVector(tri.pB, 0.02).addScaledVector(tri.pC, 0.02);
    const pAimWorld = pAim.applyMatrix4(midPart.mesh.matrixWorld);
    const nWorld = tri.normal.clone().transformDirection(midPart.mesh.matrixWorld).normalize();
    if (Math.abs(nWorld.z) > 0.9) V.camera.up.set(1, 0, 0);
    V.camera.position.copy(pAimWorld).addScaledVector(nWorld, stMid.usingDmesh ? 2.0 : 25);
    V.controls.target.copy(pAimWorld);
    V.camera.near = stMid.usingDmesh ? 0.1 : 0.5;
    V.camera.far = 200;
    V.camera.updateProjectionMatrix();
    V.controls.update();
    V.camera.updateMatrixWorld();
    renderer.setRenderTarget(null);
    renderer.render(S.looks.scene, V.camera);
    const gl = renderer.getContext();
    const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
    const ndc = pAimWorld.clone().project(V.camera);
    const pxX = Math.max(0, Math.min(w - 1, Math.floor((ndc.x * 0.5 + 0.5) * w)));
    const pxY = Math.max(0, Math.min(h - 1, Math.floor((ndc.y * 0.5 + 0.5) * h)));
    const pix = new Uint8Array(4);
    gl.readPixels(pxX, pxY, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pix);
    const expPix = hex(feColour(fdMid.u[iPeak], feBands()));
    const pixDiff = Math.max(Math.abs(pix[0] - expPix[0]), Math.abs(pix[1] - expPix[1]), Math.abs(pix[2] - expPix[2]));
    res.screen_pixel = {
      px: [pxX, pxY],
      got_rgb: [pix[0], pix[1], pix[2]],
      expected_rgb: expPix,
      max_diff_255: pixDiff,
    };
    res.screen_pixel_ok = pixDiff <= 3;
  } finally {
    S.looks.scene.remove(flatAmb);
    for (const x of lights) x.light.intensity = x.intensity;
    S.parts.forEach((p, idx) => { p.mesh.visible = keepVis[idx]; });
    S.looks.setOutlines(keepOutlines);
    V.camera.position.copy(keepCamPos);
    V.controls.target.copy(keepTarget);
    V.camera.up.copy(keepUp);
    V.camera.near = keepNear;
    V.camera.far = keepFar;
    V.camera.updateProjectionMatrix();
    V.controls.update();
    V.camera.updateMatrixWorld();
    V.setLook(keepLook);
    fe.setLegendTrue(keepLegendTrue);
    // TWIN-CLEAN-UI: release the legend-true program variant 5e compiled (three.js keeps it on the material until dispose),
    // so the later program counts (moving.programs_ok <= 5) see the page as before; the next draw recompiles the normal one
    if (!keepLegendTrue && !Array.isArray(midPart.mesh.material)) midPart.mesh.material.dispose();
    V.setFeScaleMode(keepScaleMode);
    if (keepSelected) V.select(keepSelected);
    V.draw();
  }

  mark("before_6");
  // 6. Guards: not_converged, past_yield, nonlinear not_scalable, superposition guard, and stale glb_sha256
  const origFlag0 = fdMid.flags[0];
  const origScaleEntry = fe.scales.fields[stMid.id].samples[V.sampleIndex()];
  const origSummary = { ...fe.byId[stMid.id] };
  try {
    // 6a. past_yield + not_converged vertex 0 (mutating flags[0] + attrFlag.needsUpdate)
    fdMid.flags[0] = 1;
    fdMid.attrFlag.needsUpdate = true;
    const bigScale = 1.5 / Math.max(0.05, fdMid.u[iPeak]);
    fe.scales.fields[stMid.id].samples[V.sampleIndex()] = { scale: bigScale, live_load_N: 999.0, ref_load_N: scLive.ref_load_N, status: "past_yield", reason: "linear extrapolation past yield" };
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
    const vpOver = vertexProbe(midPart.mesh.geometry, 1, midPart.mesh.material.userData.fe, renderer);
    res.guards = {
      past_yield_peak_u: +vpOver.u[iPeak].toFixed(4),
      past_yield_over_1: vpOver.u[iPeak] > 1.0,
      not_converged_v0_flag: vpOver.nc[0],
    };

    // 6b. nonlinear mode: not scaled
    fdMid.flags[0] = origFlag0;
    fdMid.attrFlag.needsUpdate = true;
    fe.scales.fields[stMid.id].samples[V.sampleIndex()] = { scale: 1.0, live_load_N: null, ref_load_N: 500.0, status: "not_scalable", reason: "baked at 500.0 N (nonlinear — not scaled)" };
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
    const vpNonlin = vertexProbe(midPart.mesh.geometry, 1, midPart.mesh.material.userData.fe, renderer);
    res.guards.nonlinear_peak_diff = +Math.abs(vpNonlin.u[iPeak] - fdMid.u[iPeak]).toExponential(3);
    res.guards.nonlinear_reason = fe.state["SliderBody_MidPlateV2#1"]?.scaleInfo?.reason;

    // 6c. superposition multi-load guard: always drawn at baked load (scale 1) with plain status
    fe.byPart["SliderBody_MidPlateV2#1"][0].scaling = { mode: "superposition", basis: [{ channel: "Tp_N", ref_load_N: 400 }] };
    fe.scales.fields[stMid.id].samples[V.sampleIndex()] = { scale: 2.5, weights: [2.5], status: "scaled", reason: "linear superposition weights" };
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
    const vpSup = vertexProbe(midPart.mesh.geometry, 1, midPart.mesh.material.userData.fe, renderer);
    res.guards.superposition_scale = fe.state["SliderBody_MidPlateV2#1"]?.scale;
    res.guards.superposition_peak_diff = +Math.abs(vpSup.u[iPeak] - fdMid.u[iPeak]).toExponential(3);
    res.guards.superposition_reason = fe.state["SliderBody_MidPlateV2#1"]?.scaleInfo?.reason;

    // 6d. stale glb_sha256: refused, keeps effort material
    Object.assign(fe.byPart["SliderBody_MidPlateV2#1"][0], origSummary);
    fe.byPart["SliderBody_MidPlateV2#1"][0].stale = true;
    V.refreshEffort();
    await wait(50);
    res.guards.stale_state = fe.state["SliderBody_MidPlateV2#1"]?.kind;
    res.guards.stale_keeps_effort = !midPart.mesh.material.userData?.feStress && midPart.mesh.material.userData?.effort === true;
  } finally {
    fdMid.flags[0] = origFlag0;
    fdMid.attrFlag.needsUpdate = true;
    fe.scales.fields[stMid.id].samples[V.sampleIndex()] = origScaleEntry;
    Object.assign(fe.byPart["SliderBody_MidPlateV2#1"][0], origSummary);
    V.refreshEffort();
    await wait(50);
  }

  res.guards_ok =
    res.guards.past_yield_over_1 === true &&
    res.guards.not_converged_v0_flag === 1 &&
    res.guards.nonlinear_peak_diff < 1e-4 &&
    /nonlinear/i.test(res.guards.nonlinear_reason || "") &&
    res.guards.superposition_scale === 1 &&
    res.guards.superposition_peak_diff < 1e-4 &&
    res.guards.superposition_reason === "multi-load field: basis tensors not loaded, shown at its baked load" &&
    res.guards.stale_state === "stale" &&
    res.guards.stale_keeps_effort;

  mark("before_7");
  // 7. FE-LIVE: scales in shot answer, zero /api/fe_fields/scale calls, simulated old server fallback, >= 3x revisit speedup
  const origFetch = window.fetch.bind(window);
  const feLive = {};
  const checkSampleIdx = drawIdx >= 0 ? drawIdx : 50;
  try {
    let scaleCalls = 0;
    window.fetch = async (input, init) => {
      const url = typeof input === "string" ? input : input?.url || "";
      if (url.includes("/api/fe_fields/scale")) scaleCalls++;
      return origFetch(input, init);
    };
    const p300 = await V.shot.setBolt(300);
    window.fetch = origFetch;
    await wait(50);
    feLive.scale_calls_after_setting = scaleCalls;
    feLive.has_fe_scales = p300?.fe_scales?.format === "px2.fe_scales";

    const req300 = p300.twin_request;
    const oldScaleReq = {
      build: req300.build,
      bolt_gr: req300.dry_fire ? null : req300.bolt_gr,
      dry_fire: !!req300.dry_fire,
      ea_kN: req300.ea_kN,
      n: req300.n ?? 241,
      ringdown: !!req300.ringdown,
      smooth: !!req300.smooth,
      include_samples: true,
    };
    const oldResp = await origFetch("/api/fe_fields/scale", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(oldScaleReq),
    });
    const oldJson = await oldResp.json();
    feLive.fields_json_equal = JSON.stringify(fe.scales?.fields) === JSON.stringify(oldJson?.fields);

    V.setSample(checkSampleIdx);
    await wait(50);
    const vpNew = vertexProbe(midPart.mesh.geometry, 1, midPart.mesh.material.userData.fe, renderer);

    // Simulated old server: wrapper deletes fe_scales from /api/twin/timeline
    let fallbackScaleCalls = 0;
    let fallbackScaleDone = false;
    fe.scales = null;
    window.fetch = async (input, init) => {
      const url = typeof input === "string" ? input : input?.url || "";
      const resp = await origFetch(input, init);
      if (url.includes("/api/twin/timeline")) {
        const data = await resp.json();
        delete data.fe_scales;
        return new Response(JSON.stringify(data), {
          status: resp.status,
          statusText: resp.statusText,
          headers: { "Content-Type": "application/json" },
        });
      }
      if (url.includes("/api/fe_fields/scale")) {
        fallbackScaleCalls++;
        const data = await resp.json();
        fallbackScaleDone = true;
        return new Response(JSON.stringify(data), {
          status: resp.status,
          statusText: resp.statusText,
          headers: { "Content-Type": "application/json" },
        });
      }
      return resp;
    };
    await V.shot.setBolt(300);
    // TWIN-GAB4: wait up to 10 s (was 2 s) for the fallback /api/fe_fields/scale answer: harness time only, on a PC loaded
    // by other agents the server can take > 2 s; fallback_ok (exactly one call, max diff < 1e-6) is unchanged.
    for (let k = 0; k < 500 && !(fallbackScaleDone && fe.scales); k++) await wait(20);
    await wait(80);
    window.fetch = origFetch;
    V.setSample(checkSampleIdx);
    await wait(50);
    const vpFallback = vertexProbe(midPart.mesh.geometry, 1, midPart.mesh.material.userData.fe, renderer);
    let maxFallbackDiff = 0;
    for (let v = 0; v < vpNew.u.length; v++) maxFallbackDiff = Math.max(maxFallbackDiff, Math.abs(vpNew.u[v] - vpFallback.u[v]));
    feLive.fallback_scale_calls = fallbackScaleCalls;
    feLive.fallback_max_diff = +maxFallbackDiff.toExponential(3);
    feLive.fallback_ok = fallbackScaleCalls === 1 && maxFallbackDiff < 1e-6;

    // Same-run revisited-setting round trips (6x median): new path vs old path
    const tlNewBody = JSON.stringify({
      build: req300.build, bolt_gr: 300, dry_fire: false, ea_kN: req300.ea_kN,
      n: req300.n ?? 241, include_shapes: true, effort: true, ringdown: !!req300.ringdown, smooth: !!req300.smooth, fe: true,
    });
    const tlOldBody = JSON.stringify({
      build: req300.build, bolt_gr: 300, dry_fire: false, ea_kN: req300.ea_kN,
      n: req300.n ?? 241, include_shapes: true, effort: true, ringdown: !!req300.ringdown, smooth: !!req300.smooth, fe: false,
    });
    const scOldBody = JSON.stringify(oldScaleReq);
    // Warm both server caches (first hit builds kept gz bytes for tlNew)
    await origFetch("/api/twin/timeline", { method: "POST", headers: { "Content-Type": "application/json" }, body: tlNewBody }).then((r) => r.json());
    await origFetch("/api/twin/timeline", { method: "POST", headers: { "Content-Type": "application/json", "X-Fe-Live-Old": "1" }, body: tlOldBody }).then((r) => r.json());

    const medOf = (arr) => { const s = [...arr].sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };
    const newTimes = [], oldTimes = [], expandTimes = [];
    for (let i = 0; i < 6; i++) {
      const t0 = performance.now();
      const p = await origFetch("/api/twin/timeline", { method: "POST", headers: { "Content-Type": "application/json" }, body: tlNewBody }).then((r) => r.json());
      const te0 = performance.now();
      expandScales(p.fe_scales);
      expandTimes.push(performance.now() - te0);
      newTimes.push(performance.now() - t0);

      const t1 = performance.now();
      await origFetch("/api/twin/timeline", { method: "POST", headers: { "Content-Type": "application/json", "X-Fe-Live-Old": "1" }, body: tlOldBody }).then((r) => r.json());
      await origFetch("/api/fe_fields/scale", { method: "POST", headers: { "Content-Type": "application/json" }, body: scOldBody }).then((r) => r.json());
      oldTimes.push(performance.now() - t1);
    }
    const newMed = medOf(newTimes);
    const oldMed = medOf(oldTimes);
    const ratio = oldMed / Math.max(0.01, newMed);
    feLive.new_median_ms = +newMed.toFixed(2);
    feLive.old_median_ms = +oldMed.toFixed(2);
    feLive.expand_median_ms = +medOf(expandTimes).toFixed(3);
    feLive.speedup_ratio = +ratio.toFixed(2);
    feLive.speedup_ok = ratio >= 3.0;
  } finally {
    window.fetch = origFetch;
    await V.shot.setBolt(250);
    await wait(50);
  }
  res.fe_live = feLive;
  res.fe_live_ok =
    feLive.scale_calls_after_setting === 0 &&
    feLive.has_fe_scales === true &&
    feLive.fields_json_equal === true &&
    feLive.fallback_ok === true &&
    feLive.speedup_ok === true;

  mark("before_8");
  // 8. FE-DMESH: both detail levels, FE-off twin restore, outlines unchanged, <=1.15x sample step,
  // <=30% lite bytes, shared geometry across load cases, click picking, bending-part refusal,
  // v1.1 fallback without display_mesh, and scaleTest15 with real FE materials (12 single + 3 multi).
  const dmesh = {};
  const origSummary8 = JSON.parse(JSON.stringify(fe.byId[stMid.id]));
  const detail0 = fe.detailLevel(renderer);
  dmesh.auto_detail_level = detail0;
  dmesh.is_software_renderer = isSoftwareRenderer(renderer);
  dmesh.lite_verts = midPart.mesh.geometry.attributes.position.count;
  dmesh.lite_tris = midPart.mesh.geometry.index ? midPart.mesh.geometry.index.count / 3 : 0;
  dmesh.outlines_twin_verts = midPart.edges?.geometry?.attributes?.position?.count ?? null;
  dmesh.vertex_probe_lite_ok = res.vertex_probe_ok === true && stMid.usingDmesh === true && dmesh.lite_verts === origSummary8.display_mesh.n_lite;

  mark("before_8a");
  // 8a. Full detail vertex probe + outlines unchanged
  fe.setDetailLevel("full");
  V.refreshEffort();
  for (let k = 0; k < 200; k++) {
    await wait(50);
    if (fe.state["SliderBody_MidPlateV2#1"]?.kind === "fe" && fe.state["SliderBody_MidPlateV2#1"]?.detailLevel === "full") break;
  }
  await wait(40);
  const stFull = fe.state["SliderBody_MidPlateV2#1"];
  const fdFull = fe.data.get(stFull?.id);
  dmesh.full_verts = midPart.mesh.geometry.attributes.position.count;
  dmesh.full_tris = midPart.mesh.geometry.index ? midPart.mesh.geometry.index.count / 3 : 0;
  const vpFull = vertexProbe(midPart.mesh.geometry, 1, midPart.mesh.material.userData.fe, renderer);
  let errFull = 0;
  const scFull = midPart.mesh.material.userData.fe.uFeScale.value;
  for (let v = 0; v < fdFull.u.length; v++) errFull = Math.max(errFull, Math.abs(vpFull.u[v] - fdFull.u[v] * scFull));
  dmesh.full_probe = { points_drawn: vpFull.drawn, n_verts: fdFull.u.length, max_abs_err: +errFull.toExponential(3) };
  const posFull = midPart.mesh.geometry.attributes.position;
  let iPkFull = 0;
  let dPkFull = Infinity;
  for (let v = 0; v < posFull.count; v++) {
    const d = Math.hypot(posFull.getX(v) - pkB[0], posFull.getY(v) - pkB[1], posFull.getZ(v) - pkB[2]);
    if (d < dPkFull) { dPkFull = d; iPkFull = v; }
  }
  dmesh.full_peak_vertex = { index: iPkFull, dist_mm: +dPkFull.toFixed(4), stored_u: +fdFull.u[iPkFull].toFixed(4), expected_u: +expPeakU.toFixed(4) };
  const fullPeakOk = peakOnDrawnVertex || (dPkFull < 1e-3 && Math.abs(fdFull.u[iPkFull] - expPeakU) < 2e-3);
  dmesh.vertex_probe_full_ok =
    stFull?.usingDmesh === true &&
    dmesh.full_verts === origSummary8.display_mesh.n_full &&
    vpFull.drawn === fdFull.u.length &&
    errFull < 1e-4 &&
    fullPeakOk &&
    midPart.edges?.geometry?.attributes?.position?.count === twinVertsMid;

  // Return to auto (lite on SwiftShader)
  fe.setDetailLevel(null);
  V.refreshEffort();
  for (let k = 0; k < 100 && fe.state["SliderBody_MidPlateV2#1"]?.detailLevel !== detail0; k++) await wait(25);
  await wait(40);

  mark("before_8b");
  // 8b. FE off restores twin geometry and removes pick override
  document.querySelector('#va-colour [data-colour="effort"]')?.click();
  await wait(80);
  dmesh.fe_off_verts = midPart.mesh.geometry.attributes.position.count;
  dmesh.fe_off_restored =
    midPart.mesh.geometry === twinGeomMid &&
    dmesh.fe_off_verts === twinVertsMid &&
    !Object.prototype.hasOwnProperty.call(midPart.mesh, "raycast");

  mark("before_8c");
  // 8c. Same-run sample-step ratio: interleaved 2x15 steps with FE off vs FE on (display mesh)
  document.querySelector('#va-colour [data-colour="fe"]')?.click();
  for (let k = 0; k < 100 && fe.state["SliderBody_MidPlateV2#1"]?.kind !== "fe"; k++) await wait(25);
  await wait(50);
  const keepStepW = renderer.domElement.clientWidth || 1600;
  const keepStepH = renderer.domElement.clientHeight || 1000;
  const measureSteps = (nSteps, warmSteps) => {
    const gl = renderer.getContext();
    const px = new Uint8Array(4);
    const nS = S.payload.samples.length;
    const arr = [];
    for (let i = 0; i < nSteps + warmSteps; i++) {
      const idx = (i * 4) % nS;
      const t0 = performance.now();
      V.setSample(idx);
      S.looks.syncOutlines(S.parts);
      renderer.render(S.looks.scene, V.camera);
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
      if (i >= warmSteps) arr.push(performance.now() - t0);
    }
    return arr;
  };
  const offTimes = [], onTimes = [];
  renderer.setSize(320, 200, false);
  try {
    for (let round = 0; round < 2; round++) {
      document.querySelector('#va-colour [data-colour="effort"]')?.click();
      await wait(50);
      offTimes.push(...measureSteps(15, 3));
      document.querySelector('#va-colour [data-colour="fe"]')?.click();
      for (let k = 0; k < 100 && fe.state["SliderBody_MidPlateV2#1"]?.kind !== "fe"; k++) await wait(25);
      await wait(50);
      onTimes.push(...measureSteps(15, 3));
    }
  } finally {
    renderer.setSize(keepStepW, keepStepH, false);
  }
  offTimes.sort((a, b) => a - b);
  onTimes.sort((a, b) => a - b);
  const stepOffMed = offTimes[Math.floor(offTimes.length / 2)];
  const stepOnMed = onTimes[Math.floor(onTimes.length / 2)];
  const stepRatio = stepOnMed / Math.max(0.01, stepOffMed);
  dmesh.sample_step_off_ms = +stepOffMed.toFixed(2);
  dmesh.sample_step_on_ms = +stepOnMed.toFixed(2);
  dmesh.sample_step_ratio = +stepRatio.toFixed(3);
  dmesh.sample_ratio_ok = stepRatio <= 1.15;

  mark("before_8d");
  // 8d. lite downloaded bytes <= 30% of full downloaded bytes
  const tmpBytesFe = new FEStressView();
  let dlMode = null;
  const dlBytes = { lite: 0, full: 0 };
  const dlStatuses = { lite: [], full: [] };
  window.fetch = async (input, init) => {
    const resp = await origFetch(input, init);
    const url = typeof input === "string" ? input : input?.url || "";
    if (dlMode && url.includes("/api/fe_fields/")) {
      const buf = await resp.clone().arrayBuffer();
      dlBytes[dlMode] += buf.byteLength;
      dlStatuses[dlMode].push(resp.status);
    }
    return resp;
  };
  try {
    dlMode = "lite";
    await tmpBytesFe.ensureFieldData(origSummary8, { level: "lite", priority: true });
    await Promise.all([...tmpBytesFe.mvCache.values()]); // GPU-MOVE: the moving files are the plate's files too
    tmpBytesFe.dmeshGeoms.clear();
    tmpBytesFe._dmeshData.clear();
    tmpBytesFe.data.clear();
    dlMode = "full";
    await tmpBytesFe.ensureFieldData(origSummary8, { level: "full", priority: true });
    await Promise.all([...tmpBytesFe.mvCache.values()]);
  } finally {
    window.fetch = origFetch;
    for (const gRec of tmpBytesFe.dmeshGeoms.values()) gRec.geometry.dispose();
  }
  dmesh.lite_bytes = dlBytes.lite;
  dmesh.full_bytes = dlBytes.full;
  dmesh.lite_bytes_ratio = +(dlBytes.lite / Math.max(1, dlBytes.full)).toFixed(4);
  dmesh.lite_statuses = dlStatuses.lite;
  dmesh.lite_bytes_ok = dmesh.lite_bytes_ratio <= 0.30 && dlStatuses.lite.includes(206);

  mark("before_8e");
  // 8e. Two load cases of one part share one BufferGeometry in the page
  const case2Sum = JSON.parse(JSON.stringify(origSummary8));
  case2Sum.id = "SliderBody_MidPlateV2/dmesh_case2";
  case2Sum.case_id = "dmesh_case2";
  case2Sum.load_case = "dmesh_case2";
  case2Sum.case_group = "shot_peak";
  const lvlNow = fe.detailLevel(renderer);
  const rec1 = fe.data.get(origSummary8.id);
  fe.byPart["SliderBody_MidPlateV2#1"].push(case2Sum);
  fe.byId[case2Sum.id] = case2Sum;
  try {
    await fe.ensureFieldData(case2Sum, { level: lvlNow, priority: true });
    V.setFeCase(origSummary8.case_id);
    V.refreshEffort();
    await wait(30);
    const g1 = midPart.mesh.geometry;
    const attrU1 = g1.attributes.feU;
    V.setFeCase(case2Sum.case_id);
    V.refreshEffort();
    await wait(30);
    const g2 = midPart.mesh.geometry;
    const attrU2 = g2.attributes.feU;
    const distinctCount = new Set([g1, g2]).size;
    dmesh.shared_geom_count = distinctCount;
    dmesh.shared_geom_ok = distinctCount === 1 && g1 === rec1.dmeshGeom && attrU1 !== attrU2;
  } finally {
    V.setFeCase("auto");
    const list = fe.byPart["SliderBody_MidPlateV2#1"];
    const idx2 = list.findIndex((x) => x.id === case2Sum.id);
    if (idx2 >= 0) list.splice(idx2, 1);
    delete fe.byId[case2Sum.id];
    fe.data.delete(case2Sum.id);
    fe._dmeshData.delete(`${case2Sum.id}|${lvlNow}`);
    V.refreshEffort();
    await wait(30);
  }

  mark("before_8f");
  // 8f. Click picking on display mesh hits same part as FE off, and pick override runs
  const keepSel8 = S.selected;
  const keepCtrl8 = V.controls.enabled;
  V.controls.enabled = false;
  try {
    const posT = twinGeomMid.attributes.position;
    const rc8 = new THREE.Raycaster();
    const visMeshes = S.parts.filter((p) => p.mesh.visible).map((p) => p.mesh);
    let clickClient = null;
    const rect8 = renderer.domElement.getBoundingClientRect();
    midPart.mesh.updateMatrixWorld(true);
    const wp = new THREE.Vector3();
    for (let v = 0; v < posT.count; v += Math.max(1, Math.floor(posT.count / 120))) {
      wp.fromBufferAttribute(posT, v).applyMatrix4(midPart.mesh.matrixWorld);
      const ndc = wp.clone().project(V.camera);
      if (ndc.x < -0.95 || ndc.x > 0.95 || ndc.y < -0.95 || ndc.y > 0.95 || ndc.z < -1 || ndc.z > 1) continue;
      rc8.setFromCamera(new THREE.Vector2(ndc.x, ndc.y), V.camera);
      const hits = rc8.intersectObjects(visMeshes, false);
      if (hits.length && hits[0].object === midPart.mesh) {
        clickClient = [rect8.left + (ndc.x * 0.5 + 0.5) * rect8.width, rect8.top + (-ndc.y * 0.5 + 0.5) * rect8.height];
        break;
      }
    }
    if (!clickClient) throw new Error("No visible unoccluded pixel found on SliderBody_MidPlateV2#1");
    const sendClick = ([cx, cy]) => {
      const pe = (type, b) => new PointerEvent(type, {
        bubbles: true, cancelable: true, clientX: cx, clientY: cy,
        pointerId: 1, pointerType: "mouse", isPrimary: true, button: 0, buttons: b,
      });
      renderer.domElement.dispatchEvent(pe("pointerdown", 1));
      renderer.domElement.dispatchEvent(pe("pointerup", 0));
    };
    document.querySelector('#va-colour [data-colour="effort"]')?.click();
    await wait(50);
    V.select(null);
    sendClick(clickClient);
    const pickedOff = S.selected;

    document.querySelector('#va-colour [data-colour="fe"]')?.click();
    for (let k = 0; k < 100 && fe.state["SliderBody_MidPlateV2#1"]?.kind !== "fe"; k++) await wait(25);
    await wait(50);
    V.select(null);
    midPart.mesh.userData.pickOverrideCalls = 0;
    sendClick(clickClient);
    const pickedOn = S.selected;
    dmesh.pick_off = pickedOff;
    dmesh.pick_on = pickedOn;
    dmesh.pick_override_calls = midPart.mesh.userData.pickOverrideCalls;
    dmesh.pick_ok = pickedOff === "SliderBody_MidPlateV2#1" && pickedOn === "SliderBody_MidPlateV2#1" && dmesh.pick_override_calls > 0;
  } finally {
    V.controls.enabled = keepCtrl8;
    V.select(keepSel8);
  }

  mark("before_8g");
  // 8g. Bending part (limb) refused with plain status
  const limbNode = S.partmap?.limbs?.nodes?.[0] || "25mm Limb#1";
  const limbPart = S.byNode[limbNode];
  const limbGeom0 = limbPart.mesh.geometry;
  const limbSum = JSON.parse(JSON.stringify(origSummary8));
  limbSum.id = "test/limb_refused";
  limbSum.part = limbNode;
  fe.byPart[limbNode] = [limbSum];
  fe.byId[limbSum.id] = limbSum;
  fe.feParts = null;
  try {
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
    const stLimb = fe.state[limbNode];
    dmesh.bending_state = { kind: stLimb?.kind, reason: stLimb?.reason, geom_unchanged: limbPart.mesh.geometry === limbGeom0 };
    dmesh.bending_refused_ok =
      stLimb?.kind === "refused" &&
      stLimb?.reason === "display mesh not used: this part bends in the animation" &&
      limbPart.mesh.geometry === limbGeom0;
  } finally {
    delete fe.byPart[limbNode];
    delete fe.byId[limbSum.id];
    fe.feParts = null;
    fe.paint(S.parts, S.look, S.selected, V.sampleIndex(), S.payload);
  }

  mark("before_8h");
  // 8h. Field folder without display_mesh loads and draws on twin vertices as before
  const legFe = new FEStressView();
  const legSum = JSON.parse(JSON.stringify(origSummary8));
  delete legSum.display_mesh;
  const legGeom = twinGeomMid.clone();
  const legMesh = new THREE.Mesh(legGeom, midPart.mesh.material);
  try {
    legFe.setCatalog({ fields: [legSum] });
    await legFe.ensureFieldData(legSum);
    legFe.scales = fe.scales;
    legFe.paint([{ node: "SliderBody_MidPlateV2#1", mesh: legMesh }], "realistic", null, V.sampleIndex(), S.payload);
    const vpLeg = vertexProbe(legMesh.geometry, 1, legMesh.material.userData.fe, renderer);
    const legRec = legFe.data.get(legSum.id);
    const legSc = legMesh.material.userData.fe.uFeScale.value;
    let legErr = 0;
    for (let v = 0; v < legRec.u.length; v++) legErr = Math.max(legErr, Math.abs(vpLeg.u[v] - legRec.u[v] * legSc));
    dmesh.legacy_fallback_verts = legMesh.geometry.attributes.position.count;
    dmesh.legacy_fallback_flat_shading = !!legMesh.material.flatShading;
    dmesh.legacy_fallback_err = +legErr.toExponential(3);
    dmesh.legacy_fallback_ok =
      legMesh.geometry === legGeom &&
      dmesh.legacy_fallback_verts === twinVertsMid &&
      legMesh.material.flatShading === false &&
      vpLeg.drawn === twinVertsMid &&
      legErr < 1e-4;
  } finally {
    legGeom.dispose();
    for (const m of legFe.mats.values()) m.dispose();
  }

  mark("before_8i");
  // 8i. scaleTest15 with real FE materials (12 single-load + 3 multi-load)
  const extraTex = [];
  const scaleOpts = isSoftwareRenderer(renderer) ? { width: 64, height: 64, samples: 0, seg: 49 } : { width: 128, height: 128, samples: 0 };
  try {
    dmesh.scale15 = await scaleTest15(THREE, renderer, {
      ...scaleOpts,
      makeMaterial: (_nc, p, nVerts) => {
        const mode = p < 12 ? 1 : 2;
        const m = patchFe(new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide, flatShading: true }), mode);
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
        U.uFeInvAllow.value = 1 / 460;
        U.uFeW.value.set([0.7, 0.3, 0.2]);
        return { material: m, setScale: (s) => { U.uFeW.value[0] = s; } };
      },
    });
    dmesh.scale15_ok = dmesh.scale15?.pass === true;
  } finally {
    for (const tx of extraTex) tx.dispose();
  }

  res.dmesh = dmesh;
  res.dmesh_ok =
    dmesh.vertex_probe_lite_ok === true &&
    dmesh.vertex_probe_full_ok === true &&
    dmesh.fe_off_restored === true &&
    dmesh.sample_ratio_ok === true &&
    dmesh.lite_bytes_ok === true &&
    dmesh.shared_geom_ok === true &&
    dmesh.pick_ok === true &&
    dmesh.bending_refused_ok === true &&
    dmesh.legacy_fallback_ok === true &&
    dmesh.scale15_ok === true;

  mark("before_9");
  // 9. GPU-MOVE: moving loads (mode 3). Synthetic field first (no FE-MOVE file needed), then the real mid plate:
  // vertex probe at FE-MOVE's five samples (check-only endpoint /api/fe_check, values from fe_moving.live_u) at both
  // levels, the hot spot under the front pin, 60 draw steps of uploads, no compile at a no-load sample, programs,
  // same-run frame ratio (moving vs plain field) and the lite share of the moving files.
  res.moving = await movingChecks(V, S, fe, renderer, midPart, mirPart);
  res.moving_ok = res.moving.pass === true;

  mark("before_10");
  // 10. GPU-2: multi-load field drawn live from weighted basis tensors (mode 2), numbers in docs/handoffs/GPU-2.md
  res.superposition = await superpositionChecks(V, S, fe, renderer, midPart);
  res.superposition_ok = res.superposition.pass === true;

  mark("before_11");
  // 11. GPU-3: held faces faded (exporter bc_regions), band-edge smoothing, legend-true colours (numbers in docs/handoffs/GPU-3.md)
  res.gpu3 = await gpu3Checks(V, S, fe, renderer, midPart, stMid, fdMid, iPeak, res.uploads_off);
  res.gpu3_ok = res.gpu3.pass === true;

  res.console_errors = S.consoleErrors.slice(err0);
  res.pass =
    res.fe_on &&
    res.colour_remembered === "fe" &&
    res.vertex_probe_ok &&
    res.ramp_probe_ok &&
    res.no_upload_ok &&
    res.programs_ok &&
    res.legend_ok &&
    res.mirror_painted &&
    res.cam_painted &&
    res.outlines_ok &&
    res.outline_hist_ok &&
    res.screen_pixel_ok &&
    res.live_ok &&
    res.guards_ok &&
    res.fe_live_ok &&
    res.dmesh_ok &&
    res.moving_ok &&
    res.superposition_ok &&
    res.gpu3_ok &&
    res.synthetic_paint_ms.n_parts >= 20 &&
    res.synthetic_paint_ms.total_verts >= 100000 &&
    res.synthetic_paint_ms.label === "synthetic test data" &&
    typeof res.frame_time_off.median_ms === "number" && res.frame_time_off.median_ms >= 0 && res.frame_time_off.draw_calls > 0 &&
    typeof res.frame_time_on.median_ms === "number" && res.frame_time_on.median_ms >= 0 && res.frame_time_on.draw_calls > 0 &&
    res.console_errors.length === 0;
    mark("end");
  } catch (err) {
    res.error = String(err && err.stack ? err.stack : err);
    res.console_errors = S.consoleErrors.slice(err0);
    res.pass = false;
  }
  return res;
}
