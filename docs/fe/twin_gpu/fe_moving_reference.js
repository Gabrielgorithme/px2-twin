// Moving-load FE fields on the graphics card ("influence lines"): reference shader, textures and self-test.
// Written and run by the coordinator on 2026-12-06 on the live workstation page (RTX 3060 Laptop). The data side
// (what the two textures hold, how they are made) is fe_moving_reference.py in this folder: read its header first.
//
// Per vertex the card holds a COARSE influence line (n_coarse stations along the pin's path) and, for vertices near
// the path, a FINE window of the residual. Per time step the page sets, for each pin, two numbers: where it is
// (q, in fine stations, a float) and its force. Nothing else moves between the page and the card.
//
//   FE_MV_VERT_PARS / FE_MV_VERT_MAIN   the shader text, to add to FE_VERT_PARS / FE_VERT_MAIN as mode 3
//   movingTextures(THREE, meta, coarse, fine)   the two files -> two textures, no value touched
//   movingUniforms(THREE, meta, tex)            the uniform objects (one set per material)
//   movingSelfTest(THREE, renderer, base)       the run whose numbers are at the bottom

export const FE_MV_PINS = 4;

// After `#include <common>` in the vertex shader. `feMoving` ADDS to the two tensor halves, so it composes with the
// fixed bases of mode 2 (a plate that also carries a load that does not move): run the mode-2 loop, then this.
export const FE_MV_VERT_PARS = `
uniform highp sampler2D uFeMvC;      // coarse lines:  per vertex 2*nc texels (normal part, then shear part)
uniform highp sampler2D uFeMvF;      // fine windows:  per row    2*W  texels; alpha of the row's first texel = j0
uniform ivec4 uFeMvDim;              // x: width of uFeMvC, y: width of uFeMvF, z: n_coarse, w: window W
uniform float uFeMvRatio;            // fine stations per coarse step
uniform float uFeMvLast;             // n_fine - 1
uniform int uFeMvPins;
uniform vec2 uFeMvPin[FE_MV_PINS];   // x: position q in fine stations, y: force in N (signed)
attribute float feRow;               // 1 + the vertex's row in uFeMvF, 0 = no fine window
vec4 feMvC(int i) { return texelFetch(uFeMvC, ivec2(i % uFeMvDim.x, i / uFeMvDim.x), 0); }
vec4 feMvF(int i) { return texelFetch(uFeMvF, ivec2(i % uFeMvDim.y, i / uFeMvDim.y), 0); }
void feMoving(inout vec3 sn, inout vec3 ss) {
  int nc = uFeMvDim.z, W = uFeMvDim.w;
  int c0 = gl_VertexID * 2 * nc;
  bool near = feRow > 0.5;
  int r0 = (int(feRow + 0.5) - 1) * 2 * W;
  float j0 = near ? feMvF(r0).a : 0.0;
  for (int p = 0; p < FE_MV_PINS; p++) {
    if (p >= uFeMvPins) break;
    float q = clamp(uFeMvPin[p].x, 0.0, uFeMvLast);
    float w = uFeMvPin[p].y;
    float qc = q / uFeMvRatio;
    int a = min(int(qc), nc - 2);
    float f = qc - float(a);
    sn += w * mix(feMvC(c0 + a).xyz, feMvC(c0 + a + 1).xyz, f);
    ss += w * mix(feMvC(c0 + nc + a).xyz, feMvC(c0 + nc + a + 1).xyz, f);
    float ql = q - j0;
    if (near && ql >= 0.0 && ql <= float(W - 1)) {
      int b = min(int(ql), W - 2);
      float g = ql - float(b);
      sn += w * mix(feMvF(r0 + b).xyz, feMvF(r0 + b + 1).xyz, g);
      ss += w * mix(feMvF(r0 + W + b).xyz, feMvF(r0 + W + b + 1).xyz, g);
    }
  }
}`;

// In FE_VERT_MAIN, mode 3 (uFeInvAllow as in mode 2):
export const FE_MV_VERT_MAIN = `
  vec3 sn = vec3(0.0), ss = vec3(0.0);
  feMoving(sn, ss);
  vec3 d = sn - sn.yzx;
  vFeU = sqrt(0.5 * dot(d, d) + 3.0 * dot(ss, ss)) * uFeInvAllow;`;

// The files are the textures: RGBA half floats in vertex (or row) order. Only the tail of the last texture row
// is padding, so the bytes are copied once into an array of the texture's size (or used as they are when they fit).
export function movingTextures(THREE, meta, coarseBuf, fineBuf, nVertices = meta.n_vertices, nRows = meta.n_rows) {
  const make = (buf, texels) => {
    const W = 2048, H = Math.max(1, Math.ceil(texels / W)), need = W * H * 4;
    const src = new Uint16Array(buf, 0, Math.min(texels * 4, Math.floor(buf.byteLength / 2)));
    let data = src;
    if (src.length !== need) { data = new Uint16Array(need); data.set(src); }
    const t = new THREE.DataTexture(data, W, H, THREE.RGBAFormat, THREE.HalfFloatType);
    t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true;
    return { tex: t, W, bytes: need * 2 };
  };
  return { coarse: make(coarseBuf, nVertices * 2 * meta.n_coarse), fine: make(fineBuf, Math.max(1, nRows) * 2 * meta.window) };
}

export function movingUniforms(THREE, meta, tex, invAllow) {
  return {
    uFeMvC: { value: tex.coarse.tex }, uFeMvF: { value: tex.fine.tex },
    uFeMvDim: { value: [tex.coarse.W, tex.fine.W, meta.n_coarse, meta.window] },
    uFeMvRatio: { value: meta.ratio }, uFeMvLast: { value: meta.n_fine - 1 },
    uFeMvPins: { value: 0 }, uFeMvPin: { value: new Float32Array(2 * FE_MV_PINS) },
    uFeInvAllow: { value: invAllow },
  };
}
// Per sample, per part (pins = [[q, force], ...], at most FE_MV_PINS):
export function setPins(U, pins) {
  U.uFeMvPins.value = pins.length;
  for (let i = 0; i < pins.length; i++) { U.uFeMvPin.value[2 * i] = pins[i][0]; U.uFeMvPin.value[2 * i + 1] = pins[i][1]; }
}

// ---------------------------------------------------------------------------------------------------------------
// Self-test. `base` is a folder URL holding the files fe_moving_reference.py wrote (mv_test.*).
// ---------------------------------------------------------------------------------------------------------------
export async function movingSelfTest(THREE, renderer, base) {
  const gl = renderer.getContext(), out = {}, trash = [];
  const med = (a) => { const s = [...a].sort((x, y) => x - y); return +s[Math.floor(s.length / 2)].toFixed(2); };
  const p95 = (a) => { const s = [...a].sort((x, y) => x - y); return +s[Math.floor(s.length * 0.95)].toFixed(2); };
  const errs = [], keepErr = renderer.debug.onShaderError;
  renderer.debug.onShaderError = (g, prog, vs, fs) => errs.push((g.getShaderInfoLog(vs) + " | " + g.getShaderInfoLog(fs)).slice(0, 300));
  try {
    const get = async (n) => (await fetch(base + n)).arrayBuffer();
    const meta = await (await fetch(base + "mv_test.json")).json();
    const [cb, fb, rb, eb] = await Promise.all([get(meta.files.coarse), get(meta.files.fine), get(meta.files.row), get("mv_test.expect.f32")]);
    const V = meta.n_vertices, expect = new Float32Array(eb);

    // --- 1. every vertex against the Python decoder (vertex probe: one pixel per vertex, u packed in 24 bits)
    const probe = (n, nRows, coarseBuf, fineBuf, rowArr, pins) => {
      const tex = movingTextures(THREE, meta, coarseBuf, fineBuf, n, nRows), U = movingUniforms(THREE, meta, tex, meta.inv_allow);
      setPins(U, pins);
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
      g.setAttribute("feRow", new THREE.BufferAttribute(rowArr, 1));
      const W = 256, H = Math.ceil(n / W);
      const mat = new THREE.ShaderMaterial({ defines: { FE_MV_PINS }, uniforms: { ...U, uSize: { value: new THREE.Vector2(W, H) } },
        vertexShader: `uniform float uFeInvAllow;\nvarying float vFeU;\n${FE_MV_VERT_PARS}\nuniform vec2 uSize;\nvoid main() {${FE_MV_VERT_MAIN}\n  float id = float(gl_VertexID);\n  vec2 px = vec2(mod(id, uSize.x), floor(id / uSize.x)) + 0.5;\n  gl_Position = vec4(px / uSize * 2.0 - 1.0, 0.0, 1.0);\n  gl_PointSize = 1.0;\n}`,
        fragmentShader: `varying float vFeU;\nvoid main() {\n  float v = floor(clamp(vFeU / 4.0, 0.0, 1.0) * 16777215.0 + 0.5);\n  float r = floor(v / 65536.0);\n  float g = floor((v - r * 65536.0) / 256.0);\n  float b = v - r * 65536.0 - g * 256.0;\n  gl_FragColor = vec4(r, g, b, 255.0) / 255.0;\n}` });
      const pts = new THREE.Points(g, mat); pts.frustumCulled = false;
      const sc = new THREE.Scene(); sc.add(pts);
      const rt = new THREE.WebGLRenderTarget(W, H, { depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
      const px = new Uint8Array(W * H * 4), keepA = renderer.getClearAlpha();
      renderer.setRenderTarget(rt); renderer.setClearAlpha(0); renderer.clear(); renderer.render(sc, new THREE.Camera());
      renderer.readRenderTargetPixels(rt, 0, 0, W, H, px); renderer.setRenderTarget(null); renderer.setClearAlpha(keepA);
      const u = new Float32Array(n); let drawn = 0;
      for (let v = 0; v < n; v++) { u[v] = ((px[4 * v] * 65536 + px[4 * v + 1] * 256 + px[4 * v + 2]) / 16777215) * 4; if (px[4 * v + 3] > 0) drawn++; }
      rt.dispose(); mat.dispose(); g.dispose(); tex.coarse.tex.dispose(); tex.fine.tex.dispose();
      return { u, drawn };
    };
    const row = new Float32Array(rb);
    out.cases = meta.cases.map((pins, k) => {
      const r = probe(V, meta.n_rows, cb, fb, row, pins); let worst = 0;
      for (let v = 0; v < V; v++) worst = Math.max(worst, Math.abs(r.u[v] - expect[k * V + v]));
      return { pins, vertices_drawn: r.drawn, max_abs_error_u: +worst.toExponential(2) };
    });
    // --- 2. lite = a prefix of every file: the first quarter of the vertices, files cut to that length
    const nl = Math.floor(V / 4), rl = meta.n_rows_lite;
    const lite = probe(nl, rl, cb.slice(0, nl * 2 * meta.n_coarse * 8), fb.slice(0, rl * 2 * meta.window * 8), row.slice(0, nl), meta.cases[1]);
    let wl = 0; for (let v = 0; v < nl; v++) wl = Math.max(wl, Math.abs(lite.u[v] - expect[1 * V + v]));
    out.lite_prefix = { vertices: nl, rows: rl, max_abs_error_u: +wl.toExponential(2) };

    // --- 3. speed and uploads at the real size: parts of 40,000 vertices, generated lines of the measured size
    const SEG = 199, NP = 4, n = (SEG + 1) * (SEG + 1), m2 = { ...meta, n_vertices: n, n_rows: Math.floor(n * 0.4) };
    const rnd = (len) => { const a = new Uint16Array(len); let s = 7; for (let i = 0; i < len; i++) { s = (s * 1664525 + 1013904223) >>> 0; a[i] = 0x3000 + (s >>> 22); } return a; };  // small positive half floats
    const cData = rnd(n * 2 * m2.n_coarse * 4), fData = rnd(m2.n_rows * 2 * m2.window * 4);
    for (let r = 0; r < m2.n_rows; r++) fData[r * 2 * m2.window * 4 + 3] = THREE.DataUtils.toHalfFloat((r * 13) % (m2.n_fine - m2.window));
    const rowAttr = new Float32Array(n); for (let v = 0, r = 0; v < n && r < m2.n_rows; v++) if (v % 5 < 2) rowAttr[v] = ++r;
    const spy = { bufferData: 0, bufferSubData: 0, texImage2D: 0, texSubImage2D: 0, texStorage2D: 0, compileShader: 0 }, orig = {};
    for (const k of Object.keys(spy)) { orig[k] = gl[k]; gl[k] = function (...a) { spy[k]++; return orig[k].apply(this, a); }; }
    const keepTM = renderer.toneMapping;
    try {
      const build = (moving) => {
        const scene = new THREE.Scene(); scene.add(new THREE.HemisphereLight(0xffffff, 0x444444, 2)); const parts = [];
        const tex = moving ? movingTextures(THREE, m2, cData.buffer, fData.buffer) : null;   // one pair shared by the parts (a plate and its mirror share theirs)
        if (tex) trash.push(tex.coarse.tex, tex.fine.tex);
        for (let p = 0; p < NP; p++) {
          const g0 = new THREE.PlaneGeometry(60, 60, SEG, SEG), g = new THREE.BufferGeometry();
          g.setAttribute("position", g0.attributes.position); g.setIndex(new THREE.BufferAttribute(new Uint16Array(g0.index.array), 1)); g0.dispose();
          g.setAttribute("feRow", new THREE.BufferAttribute(rowAttr, 1));
          g.setAttribute("feU", new THREE.BufferAttribute(new Float32Array(n).fill(0.4), 1));
          const U = moving ? movingUniforms(THREE, m2, tex, 0.4) : { uFeScale: { value: 1 } };
          const mat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, flatShading: true });
          mat.defines = { ...(mat.defines || {}), FE_MV_PINS };
          mat.onBeforeCompile = (sh) => {
            Object.assign(sh.uniforms, U);
            sh.vertexShader = sh.vertexShader
              .replace("#include <common>", "#include <common>\nvarying float vFeU;\n" + (moving ? "uniform float uFeInvAllow;\n" + FE_MV_VERT_PARS : "attribute float feU; uniform float uFeScale;"))
              .replace("#include <begin_vertex>", "#include <begin_vertex>\n" + (moving ? FE_MV_VERT_MAIN : "vFeU = feU * uFeScale;"));
            sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vFeU;")
              .replace("#include <opaque_fragment>", "gl_FragColor = vec4(vFeU, 0.0, 0.0, 1.0);");
          };
          mat.customProgramCacheKey = () => "px2-mv-test-" + (moving ? 3 : 1);
          const mesh = new THREE.Mesh(g, mat); mesh.frustumCulled = false; mesh.position.set((p % 2) * 64 - 32, Math.floor(p / 2) * 64 - 32, 0); mesh.updateMatrixWorld(); scene.add(mesh);
          parts.push({ U }); trash.push(g, mat);
        }
        return { scene, parts };
      };
      const W = 1920, H = 1080, cam = new THREE.PerspectiveCamera(35, W / H, 1, 5000);
      cam.position.set(0, -120, 200); cam.up.set(0, 0, 1); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
      const rt = new THREE.WebGLRenderTarget(W, H, { samples: 4 }); trash.push(rt); const px = new Uint8Array(4);
      renderer.toneMapping = THREE.NoToneMapping;
      const run = (moving) => {
        const { scene, parts } = build(moving);
        const frame = () => { renderer.setRenderTarget(rt); renderer.render(scene, cam); renderer.readRenderTargetPixels(rt, W / 2 + 40, H / 2 + 40, 1, 1, px); return px[0]; };
        for (let i = 0; i < 8; i++) frame();
        for (const k of Object.keys(spy)) spy[k] = 0;
        const t = [], seen = new Set();
        for (let i = 0; i < 300; i++) {
          const t0 = performance.now(), q = (i * 0.37) % (m2.n_fine - 21);
          for (const p of parts) { if (moving) setPins(p.U, [[q, 1.0], [q + 20, 0.3]]); else p.U.uFeScale.value = 0.5 + (i % 40) / 80; }
          seen.add(frame()); t.push(performance.now() - t0);
        }
        return { ...spy, frame_ms_median: med(t), frame_ms_p95: p95(t), distinct_pixel_values: seen.size, triangles: renderer.info.render.triangles };
      };
      out.four_parts_40k_scaled_only = run(false);
      out.four_parts_40k_moving_2_pins = run(true);
      out.texture_bytes_per_40k_part = { coarse: n * 2 * m2.n_coarse * 8, fine: m2.n_rows * 2 * m2.window * 8 };
    } finally {
      renderer.setRenderTarget(null); renderer.toneMapping = keepTM;
      for (const k of Object.keys(orig)) gl[k] = orig[k];
    }
    out.shader_errors = errs;
    const st = out.four_parts_40k_moving_2_pins;
    out.pass = errs.length === 0 && out.cases.every((c) => c.vertices_drawn === V && c.max_abs_error_u < 2e-4) && out.lite_prefix.max_abs_error_u < 2e-4
      && st.bufferData === 0 && st.bufferSubData === 0 && st.texImage2D === 0 && st.texSubImage2D === 0 && st.compileShader === 0 && st.distinct_pixel_values > 8;
  } finally {
    renderer.debug.onShaderError = keepErr;
    for (const d of trash) d.dispose?.();
  }
  return out;
}

// ---------------------------------------------------------------------------------------------------------------
// Numbers of the run (2026-12-06): see run2/specs/GPU-MOVE.md, "Numbers of the reference runs"
// ---------------------------------------------------------------------------------------------------------------
