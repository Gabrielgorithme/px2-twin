// TWIN-GPU reference implementation (coordinator, 2026-12-06). VERIFIED: this exact text was run in the page console of
// the workstation page of the twin server, /web/3d/ws.html?build=p2_pick (Three r170, NVIDIA RTX 3060 through ANGLE/D3D11) and returned:
//   linear        GPU u vs CPU u at all 2,684 vertices of SliderBody_MidPlateV2#1: max error 1.8e-7
//   superposition K = 3 random tensors, weights [0.7, -0.3, 1.2]: max error 4.4e-7 (reference peak u 2.44)
//   colour ramp   continuous: worst channel difference 1 / 255; 10 bands: 0 / 255; flag 1 -> (255, 0, 255)
//   lit materials Standard + Lambert, modes 1 and 2: 0 shader errors, 5 materials -> 4 programs (shared)
//   uploads       300 renders with changing scale and weights: 0 bufferData, 0 texImage2D, 0 compileShader
// NOT verified here: SwiftShader (the headless test browser), a phone, an integrated GPU.
//
// How to use it: the four FE_* strings, makeLut, feUniforms, patchFe and basisTexture go into fe_stress.js as they are;
// vertexProbe and rampProbe go into ws_v/a/fe_check.js. The "run" part at the bottom is the self-test that produced the
// numbers above: paste the whole file in the page console to repeat it. In fe_stress.js, import THREE and effort.js
// normally instead of the two dynamic imports.
const THREE = await import('/web/3d/vendor/three/three.module.min.js');
const EF = await import('/web/3d/effort.js');
const S = window.PX2V.S, R = S.looks.renderer, gl = R.getContext();
const out = { webgl2: R.capabilities.isWebGL2, gpu: (() => { const e = gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : '?'; })() };

// ------------------------------------------------------------------ the four shader blocks of the plan
const FE_VERT_PARS = `
attribute float feFlag;
varying float vFeU;
varying vec2 vFeMark;
#if FE_MODE == 1
  attribute float feU;
  uniform float uFeScale;
#else
  uniform highp sampler2D uFeBasis;
  uniform int uFeK;
  uniform int uFeTexW;
  uniform float uFeW[FE_KMAX];
  uniform float uFeInvAllow;
#endif`;
const FE_VERT_MAIN = `
#if FE_MODE == 1
  vFeU = feU * uFeScale;
#else
  vec3 sn = vec3(0.0), ss = vec3(0.0);
  int t0 = gl_VertexID * 2 * uFeK;
  for (int k = 0; k < FE_KMAX; k++) {
    if (k >= uFeK) break;
    int t = t0 + 2 * k;
    sn += uFeW[k] * texelFetch(uFeBasis, ivec2(t % uFeTexW, t / uFeTexW), 0).xyz;
    t += 1;
    ss += uFeW[k] * texelFetch(uFeBasis, ivec2(t % uFeTexW, t / uFeTexW), 0).xyz;
  }
  vec3 d = sn - sn.yzx;
  vFeU = sqrt(0.5 * dot(d, d) + 3.0 * dot(ss, ss)) * uFeInvAllow;
#endif
  vFeMark = vec2(feFlag == 1.0 ? 1.0 : 0.0, feFlag == 2.0 ? 1.0 : 0.0);`;
const FE_FRAG_PARS = `
uniform sampler2D uFeLut;
uniform float uFeBands;
uniform vec3 uFeOver;
uniform vec3 uFeNc;
uniform float uFeHeldDim;
varying float vFeU;
varying vec2 vFeMark;
vec3 feColour(float u) {
  if (u > 1.0) return uFeOver;
  float x = max(u, 0.0);
  if (uFeBands > 0.5) x = (min(uFeBands - 1.0, floor(x * uFeBands)) + 0.5) / uFeBands;
  return texture2D(uFeLut, vec2((x * 1000.0 + 0.5) / 1001.0, 0.5)).rgb;
}`;
const FE_FRAG_MAIN = `
  vec3 feCol = feColour(vFeU);
  if (vFeMark.y > 0.0) feCol = mix(feCol, vec3(0.35), uFeHeldDim);
  if (vFeMark.x > 0.0) feCol = uFeNc;
  diffuseColor.rgb = feCol;`;
const FE_KMAX = 8, NC = '#ff00ff';

// ------------------------------------------------------------------ shared colour table (one for the whole page)
// Texel i = effortColour(i / 1000) with bands off; the shader does the banding itself, so one table serves both modes.
function makeLut() {
  const N = 1001, d = new Uint8Array(N * 4), keep = EF.effortBands();
  EF.setEffortBands(0);
  for (let i = 0; i < N; i++) { const h = EF.effortColour(i / 1000); for (let c = 0; c < 3; c++) d[4 * i + c] = parseInt(h.slice(1 + 2 * c, 3 + 2 * c), 16); d[4 * i + 3] = 255; }
  EF.setEffortBands(keep);
  const t = new THREE.DataTexture(d, N, 1, THREE.RGBAFormat, THREE.UnsignedByteType);
  t.colorSpace = THREE.SRGBColorSpace; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false;
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true;
  return t;
}
const LUT = makeLut();
// One set of uniform objects per material. Per sample the viewer writes .value of uFeScale (or the floats of uFeW).
const feUniforms = () => ({ uFeScale: { value: 1 }, uFeLut: { value: LUT }, uFeBands: { value: 0 }, uFeOver: { value: new THREE.Color(EF.OVER_LIMIT) }, uFeNc: { value: new THREE.Color(NC) },
  uFeHeldDim: { value: 0 }, uFeBasis: { value: null }, uFeK: { value: 0 }, uFeTexW: { value: 1 }, uFeW: { value: new Float32Array(FE_KMAX) }, uFeInvAllow: { value: 0 } });
// Patch a MeshStandardMaterial or MeshLambertMaterial. mode 1 = linear (attribute feU), 2 = superposition (basis texture).
function patchFe(m, mode) {
  const U = feUniforms();
  m.userData.fe = U;
  m.defines = { ...(m.defines || {}), FE_MODE: mode, FE_KMAX };   // merge: the standard material needs its own STANDARD define
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + FE_VERT_PARS).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + FE_VERT_MAIN);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + FE_FRAG_PARS).replace('#include <color_fragment>', '#include <color_fragment>\n' + FE_FRAG_MAIN);
  };
  m.customProgramCacheKey = () => 'px2-fe-1';
  return m;
}
// Basis tensors -> RGBA16F texture, two texels per (vertex, basis): (xx, yy, zz, 0) then (xy, yz, zx, 0), MPa.
// Here `bases` are Float32Array[K] of n * 6 values (test data). From the files, copy the raw Uint16 half-float bits
// of _basis_<k>.stress.f16 instead of calling toHalfFloat: d[o + c] = raw[k][6 * v + c], d[o + 4 + c] = raw[k][6 * v + 3 + c].
function basisTexture(bases, n) {
  const K = bases.length, W = 2048, H = Math.ceil((n * 2 * K) / W), d = new Uint16Array(W * H * 4);
  for (let v = 0; v < n; v++) for (let k = 0; k < K; k++) { const o = 4 * (v * 2 * K + 2 * k), b = bases[k];
    for (let c = 0; c < 3; c++) { d[o + c] = THREE.DataUtils.toHalfFloat(b[6 * v + c]); d[o + 4 + c] = THREE.DataUtils.toHalfFloat(b[6 * v + 3 + c]); } }
  const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat, THREE.HalfFloatType);
  t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true;
  return { tex: t, W, K, bits: d };
}
// ------------------------------------------------------------------ probes (test only)
// Vertex probe: the geometry drawn as points, each vertex in its own pixel, writing u packed in 24 bits (u / 4).
// Reads back the u the GPU computed for EVERY vertex, with the same vertex text as the real materials.
function vertexProbe(geom, mode, U) {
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
// Ramp probe: a quad where u runs from -0.1 to 1.3 over 1400 pixels, coloured by the same fragment text, written as
// sRGB bytes by its own four-line encoder (independent of tone mapping and of the renderer's output setting).
function rampProbe(bands, mark) {
  const W = 1400, U = feUniforms(); U.uFeBands.value = bands; U.uFeHeldDim.value = 0;
  const mat = new THREE.ShaderMaterial({ uniforms: { ...U, uMark: { value: new THREE.Vector2(mark, 0) } },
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

// ------------------------------------------------------------------ run (the self-test)
const errs = []; const keepErr = R.debug.onShaderError;
R.debug.onShaderError = (g, prog, vs, fs) => errs.push([g.getProgramInfoLog(prog), g.getShaderInfoLog(vs), g.getShaderInfoLog(fs)].join(' | ').slice(0, 600));
const keepBands = EF.effortBands();
try {
  const geom = S.byNode['SliderBody_MidPlateV2#1'].mesh.geometry.clone();
  const n = geom.attributes.position.count; out.n = n;
  let seed = 7; const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
  const uB = new Float32Array(n).map(() => rnd() * 0.9), fl = new Uint8Array(n); fl[5] = 1; fl[77] = 2;
  geom.setAttribute('feU', new THREE.BufferAttribute(uB, 1)); geom.setAttribute('feFlag', new THREE.BufferAttribute(fl, 1));
  const K = 3, bases = Array.from({ length: K }, () => new Float32Array(n * 6).map(() => (rnd() - 0.5) * 400));
  const bt = basisTexture(bases, n);

  // 1. vertex probe, linear
  const scale = 1.37, U1 = feUniforms(); U1.uFeScale.value = scale;
  const p1 = vertexProbe(geom, 1, U1);
  let e1 = 0; for (let v = 0; v < n; v++) e1 = Math.max(e1, Math.abs(p1.u[v] - uB[v] * scale));
  out.linear = { max_abs_err: +e1.toExponential(2), points_drawn: p1.drawn, nc_flag_v5: p1.nc[5], nc_other: p1.nc.reduce((a, b) => a + b, 0) - p1.nc[5] };

  // 2. vertex probe, superposition vs CPU reference on the same half-float values
  const w = [0.7, -0.3, 1.2], allow = 455, U2 = feUniforms();
  U2.uFeBasis.value = bt.tex; U2.uFeK.value = K; U2.uFeTexW.value = bt.W; U2.uFeW.value.set(w); U2.uFeInvAllow.value = 1 / allow;
  const p2 = vertexProbe(geom, 2, U2);
  let e2 = 0, uMax = 0; const H = THREE.DataUtils.fromHalfFloat;
  for (let v = 0; v < n; v++) { const s = [0, 0, 0, 0, 0, 0];
    for (let k = 0; k < K; k++) { const o = 4 * (v * 2 * K + 2 * k); for (let c = 0; c < 3; c++) { s[c] += w[k] * H(bt.bits[o + c]); s[3 + c] += w[k] * H(bt.bits[o + 4 + c]); } }
    const u = Math.sqrt(0.5 * ((s[0] - s[1]) ** 2 + (s[1] - s[2]) ** 2 + (s[2] - s[0]) ** 2) + 3 * (s[3] ** 2 + s[4] ** 2 + s[5] ** 2)) / allow;
    uMax = Math.max(uMax, u); e2 = Math.max(e2, Math.abs(p2.u[v] - u)); }
  out.superposition = { max_abs_err: +e2.toExponential(2), u_max_ref: +uMax.toFixed(3), points_drawn: p2.drawn };

  // 3. ramp probe vs effortColour, continuous and 10 bands; marks
  for (const bands of [0, 10]) {
    const r = rampProbe(bands, 0); EF.setEffortBands(bands);
    let worst = 0, skipped = 0, bad = 0;
    for (let j = 0; j < r.W; j++) { const u = r.uAt(j);
      const edge = Math.abs(u - 1) < 0.0012 || (bands && u > 0 && u < 1 && Math.abs(u * bands - Math.round(u * bands)) < 0.012);
      if (edge) { skipped++; continue; }
      const ex = hex(EF.effortColour(u)); const d = Math.max(...[0, 1, 2].map((c) => Math.abs(r.px[4 * j + c] - ex[c])));
      worst = Math.max(worst, d); if (d > 1) bad++; }
    out[bands ? 'ramp_bands10' : 'ramp_continuous'] = { worst_channel_diff_of_255: worst, pixels_over_1: bad, edge_pixels_skipped: skipped };
  }
  const rn = rampProbe(10, 1); out.ramp_not_converged = [rn.px[2800], rn.px[2801], rn.px[2802]];

  // 4. lit materials compile (both looks x both modes), program count, zero uploads per sample
  const prog0 = R.info.programs.length;
  const mats = [patchFe(new THREE.MeshStandardMaterial({ metalness: 0.15, roughness: 0.55, side: THREE.DoubleSide }), 1), patchFe(new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), 1),
    patchFe(new THREE.MeshStandardMaterial({ metalness: 0.15, roughness: 0.55, side: THREE.DoubleSide }), 2), patchFe(new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), 2),
    patchFe(new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), 1)];
  for (const m of mats) if (m.defines.FE_MODE === 2) { const u = m.userData.fe; u.uFeBasis.value = bt.tex; u.uFeK.value = K; u.uFeTexW.value = bt.W; u.uFeW.value.set(w); u.uFeInvAllow.value = 1 / allow; }
  geom.computeBoundingBox(); const c = geom.boundingBox.getCenter(new THREE.Vector3());
  const cam = new THREE.PerspectiveCamera(35, 1, 1, 5000); cam.position.set(c.x, c.y - 400, c.z + 60); cam.up.set(0, 0, 1); cam.lookAt(c); cam.updateMatrixWorld();
  const sc = new THREE.Scene(); sc.add(new THREE.HemisphereLight(0xffffff, 0x444444, 2)); const mesh = new THREE.Mesh(geom, mats[0]); sc.add(mesh);
  const rt = new THREE.WebGLRenderTarget(256, 256); const px = new Uint8Array(256 * 256 * 4);
  const covered = [];
  for (const m of mats) { mesh.material = m; R.setRenderTarget(rt); R.clear(); R.render(sc, cam); R.readRenderTargetPixels(rt, 0, 0, 256, 256, px); let k = 0; for (let i = 3; i < px.length; i += 4) if (px[i] > 0 && (px[i - 1] + px[i - 2] + px[i - 3]) > 0) k++; covered.push(k); }
  out.lit = { shader_errors: errs.length, first_error: errs[0] || null, new_programs_for_5_materials: R.info.programs.length - prog0, pixels_drawn_per_material: covered,
    standard_keeps_define: 'STANDARD' in mats[0].defines };
  const names = ['bufferData', 'bufferSubData', 'texImage2D', 'texSubImage2D', 'texStorage2D', 'compileShader'], orig = {}, cnt = {};
  for (const k of names) { orig[k] = gl[k]; cnt[k] = 0; gl[k] = function (...a) { cnt[k]++; return orig[k].apply(this, a); }; }
  const t0 = performance.now();
  for (let i = 0; i < 60; i++) { for (const m of mats) { mesh.material = m; m.userData.fe.uFeScale.value = 0.5 + i / 60; m.userData.fe.uFeW.value[0] = i / 60; R.render(sc, cam); } }
  gl.finish(); const dt = performance.now() - t0;
  for (const k of names) gl[k] = orig[k];
  R.setRenderTarget(null); rt.dispose();
  out.uploads_over_300_renders = cnt; out.ms_per_render = +(dt / 300).toFixed(3);
  for (const m of mats) m.dispose(); geom.dispose(); bt.tex.dispose();
} catch (e) { out.exception = String(e && e.stack || e).slice(0, 500); }
finally { R.debug.onShaderError = keepErr; EF.setEffortBands(keepBands); R.setRenderTarget(null); LUT.dispose(); }
out.shader_errors_total = errs.length; out.errs = errs.slice(0, 2);
JSON.stringify(out, null, 1)
