// GPU-MOVE: moving-load FE fields on the graphics card ("influence lines"), the page side.
// Copied from docs/fe/twin_gpu/fe_moving_reference.js (shader text and helpers). One change, forced by the files
// FE-MOVE exported (docs/handoffs/FE-MOVE.md, "What GPU-MOVE must read", item 3): a vertex may own up to
// `max_windows` contiguous fine rows (chunks) instead of one. n_win sits in the alpha of texel 1 of the vertex's
// first row (0 read as 1), each row keeps its own start j0 in the alpha of its texel 0; the first chunk whose
// window holds q is used, as px2_twin/twin/fe_moving.py decode() does.
//
// Per time step the page sets two numbers per pin, both from the server (`pins` of the sample's fe_scales entry):
// where it is (q, in fine stations) and its force. The page computes no position, no force and no status.
//
//   FE_MV_VERT_PARS / FE_MV_VERT_MAIN   shader text, used by fe_stress.js FE_VERT_PARS / FE_VERT_MAIN as mode 3
//   movingTextures, movingUniforms, setPins  as in the reference
//   buildMoving    the three files -> textures (no value touched), the feRow attribute, the outline lines
//   mvLines / mvU  the JavaScript copy of decode() for a few vertices (outline contrast and checks only)
import * as THREE from "three";
import { mvLines, mvU } from "./fe_moving_math.js";
import { ALONE, runSteps } from "./slices.js";

export { mvLines, mvU }; // fe_moving_math.js (pure: a worker imports it too)

export const FE_MV_PINS = 4;
export const FE_MV_WMAX = 16; // loop bound for the chunks of one vertex (FE-MOVE: max_windows 9)
export const FE_MV_TEXW_LOG2 = 11;
export const FE_MV_TEXW = 1 << FE_MV_TEXW_LOG2; // width of both moving textures (the shader's texel index split relies on it)

export const FE_MV_VERT_PARS = `
uniform highp sampler2D uFeMvC;      // coarse lines:  per vertex 2*nc texels (normal part, then shear part)
uniform highp sampler2D uFeMvF;      // fine windows:  per row    2*W  texels; alpha of texel 0 = j0, of texel 1 (first row) = n_win
uniform ivec4 uFeMvDim;              // x: width of uFeMvC, y: width of uFeMvF (both FE_MV_TEXW), z: n_coarse, w: window W
uniform float uFeMvRatio;            // fine stations per coarse step
uniform float uFeMvLast;             // n_fine - 1
uniform int uFeMvPins;
uniform vec2 uFeMvPin[FE_MV_PINS];   // x: position q in fine stations, y: force in N (signed)
attribute float feRow;               // 1 + the vertex's first row in uFeMvF, 0 = no fine window
// PERF-FLAKE: both textures are FE_MV_TEXW = 2048 texels wide (movingTextures), so a texel index i >= 0 splits into
// (i & 2047, i >> 11), the same texel as (i % W, i / W). An integer % and / by a uniform has no SIMD instruction on the
// CPU renderer (SwiftShader runs it lane by lane), and this program did two per fetch, about 9 fetches per pin.
vec4 feMvC(int i) { return texelFetch(uFeMvC, ivec2(i & ${FE_MV_TEXW - 1}, i >> ${FE_MV_TEXW_LOG2}), 0); }
vec4 feMvF(int i) { return texelFetch(uFeMvF, ivec2(i & ${FE_MV_TEXW - 1}, i >> ${FE_MV_TEXW_LOG2}), 0); }
void feMoving(inout vec3 sn, inout vec3 ss) {
  int nc = uFeMvDim.z, W = uFeMvDim.w;
  int c0 = gl_VertexID * 2 * nc;
  bool near = feRow > 0.5;
  int r0 = int(feRow + 0.5) - 1;
  int nWin = near ? max(1, int(feMvF(r0 * 2 * W + 1).a + 0.5)) : 0;
  // FE-MOVE3: a vertex's rows rise in j0 (export order, path by path) and setPins sorts the pins by q, so the scan
  // carries its row from one pin to the next and stops at the first row starting past q. It skips only rows that end
  // before q (so before every later pin), so it finds the same first row holding q as a scan from row 0, with about
  // one read per row per vertex instead of one per row per pin.
  int kS = 0;
  for (int p = 0; p < FE_MV_PINS; p++) {
    if (p >= uFeMvPins) break;
    float q = clamp(uFeMvPin[p].x, 0.0, uFeMvLast);
    float w = uFeMvPin[p].y;
    float qc = q / uFeMvRatio;
    int a = min(int(qc), nc - 2);
    float f = qc - float(a);
    sn += w * mix(feMvC(c0 + a).xyz, feMvC(c0 + a + 1).xyz, f);
    ss += w * mix(feMvC(c0 + nc + a).xyz, feMvC(c0 + nc + a + 1).xyz, f);
    int k0 = kS;                           // this pin's first row (kS moves inside the loop)
    for (int k = 0; k < FE_MV_WMAX; k++) {
      int kk = k0 + k;
      if (kk >= nWin) break;
      int rb = (r0 + kk) * 2 * W;
      float ql = q - feMvF(rb).a;
      if (ql < 0.0) break;                 // this row and every later one start past q
      if (ql <= float(W - 1)) {
        int b = min(int(ql), W - 2);
        float g = ql - float(b);
        sn += w * mix(feMvF(rb + b).xyz, feMvF(rb + b + 1).xyz, g);
        ss += w * mix(feMvF(rb + W + b).xyz, feMvF(rb + W + b + 1).xyz, g);
        kS = kk;                           // the next pin (q not smaller) starts here
        break;
      }
      kS = kk + 1;                         // the row ends before q, so before every later pin too
    }
  }
}`;

// In FE_VERT_MAIN, mode 3 (as in the reference):
export const FE_MV_VERT_MAIN = `
  vec3 sn = vec3(0.0), ss = vec3(0.0);
  feMoving(sn, ss);
  vec3 d = sn - sn.yzx;
  vFeU = sqrt(0.5 * dot(d, d) + 3.0 * dot(ss, ss)) * uFeInvAllow;`;

// The length of a moving texture's data (Uint16) for this many texels: whole rows of FE_MV_TEXW.
export const movingTexels = (texels) => FE_MV_TEXW * Math.max(1, Math.ceil(texels / FE_MV_TEXW)) * 4;

// The files are the textures: RGBA half floats in vertex (or row) order (reference, unchanged).
export function movingTextures(THREE_, meta, coarseBuf, fineBuf, nVertices = meta.n_vertices, nRows = meta.n_rows) {
  const make = (buf, texels) => {
    const W = FE_MV_TEXW, H = Math.max(1, Math.ceil(texels / W)), need = W * H * 4;
    let data = buf; // a Uint16Array: the whole texture already (movingTexels)
    if (!(buf instanceof Uint16Array)) {
      const src = new Uint16Array(buf, 0, Math.min(texels * 4, Math.floor(buf.byteLength / 2)));
      data = src;
      if (src.length !== need) { data = new Uint16Array(need); data.set(src); }
    }
    const t = new THREE_.DataTexture(data, W, H, THREE_.RGBAFormat, THREE_.HalfFloatType);
    t.minFilter = t.magFilter = THREE_.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true;
    return { tex: t, W, bytes: need * 2 };
  };
  return { coarse: make(coarseBuf, nVertices * 2 * meta.n_coarse), fine: make(fineBuf, Math.max(1, nRows) * 2 * meta.window) };
}

export function movingUniforms(THREE_, meta, tex, invAllow) {
  return {
    uFeMvC: { value: tex.coarse.tex }, uFeMvF: { value: tex.fine.tex },
    uFeMvDim: { value: [tex.coarse.W, tex.fine.W, meta.n_coarse, meta.window] },
    uFeMvRatio: { value: meta.ratio }, uFeMvLast: { value: meta.n_fine - 1 },
    uFeMvPins: { value: 0 }, uFeMvPin: { value: new Float32Array(2 * FE_MV_PINS) },
    uFeInvAllow: { value: invAllow },
  };
}
// Per sample, per part (pins = [[q, force], ...], at most FE_MV_PINS), as in the reference.
// FE-MOVE3: sent in rising q (the shader's row scan relies on it; the sum does not depend on the order).
export function setPins(U, pins) {
  const ps = pins.length > 1 ? [...pins].sort((a, b) => a[0] - b[0]) : pins;
  U.uFeMvPins.value = ps.length;
  for (let i = 0; i < ps.length; i++) { U.uFeMvPin.value[2 * i] = ps[i][0]; U.uFeMvPin.value[2 * i + 1] = ps[i][1]; }
}

// Point a material's uniform objects (fe_stress.js feUniforms) at one moving record. Values only, no new objects,
// so a program compiled once keeps working when the record changes (lite <-> full).
export function bindMoving(U, mv) {
  const src = movingUniforms(THREE, mv.meta, mv.tex, mv.invAllow);
  for (const k of ["uFeMvC", "uFeMvF", "uFeMvDim", "uFeMvRatio", "uFeMvLast", "uFeInvAllow"]) U[k].value = src[k].value;
}

export const MV_OUTLINE_N = 256;

// The three files (as downloaded: full, or the lite prefix) -> one record shared by a plate and its mirror.
// coarse, fine: the file's ArrayBuffer, or the texture's whole data as a Uint16Array (movingTexels long, rest zero).
export const buildMoving = (files) => runSteps(buildMovingSteps(files));
export function* buildMovingSteps({ meta, coarse, fine, row, invAllow, bytes }) {
  const n = meta.n_vertices, tex = movingTextures(THREE, meta, coarse, fine, n, meta.n_rows);
  const c = tex.coarse.tex.image.data, f = tex.fine.tex.image.data;
  const step = Math.max(1, n / MV_OUTLINE_N), verts = [];
  for (let i = 0; i < Math.min(MV_OUTLINE_N, n); i++) verts.push(Math.min(n - 1, Math.floor(i * step)));
  const lines = [];
  for (let a = 0; a < verts.length; a += 16) {
    for (const L of mvLines(meta, c.buffer, f.buffer, row, verts.slice(a, a + 16))) lines.push(L);
    yield;
  }
  return { meta, tex, invAllow, bytes, uploaded: false, attrRow: new THREE.BufferAttribute(row, 1), lines };
}

// PLAY-FIRST-PULL-SMOOTH: a texture to the graphics card, MV_UP_ROWS rows (4 MB) per frame: the same bytes as
// renderer.initTexture, which sends 45 to 78 MB in one go (30 to 46 ms of the page's work; a band under 2, measured
// 12-22, read back bit for bit). The texture is made empty first. Straight to WebGL: renderer.copyTextureToTexture reads
// the card's state back, 40 to 300 ms of waiting per call (measured).
export const MV_UP_ROWS = 256;
export function* uploadTextureSteps(renderer, tex) {
  const gl = renderer.getContext(), { width: W, height: H, data } = tex.image;
  yield ALONE;
  tex.source.dataReady = false;
  try { renderer.initTexture(tex); } finally { tex.source.dataReady = true; }
  let y = 0;
  try {
    for (; y < H; y += MV_UP_ROWS) {
      yield ALONE;
      renderer.state.activeTexture(gl.TEXTURE0);
      renderer.state.bindTexture(gl.TEXTURE_2D, renderer.properties.get(tex).__webglTexture);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      gl.pixelStorei(gl.UNPACK_ALIGNMENT, tex.unpackAlignment);
      gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, W, Math.min(H - y, MV_UP_ROWS), gl.RGBA, gl.HALF_FLOAT, data, 4 * W * y);
      renderer.state.unbindTexture();
    }
  } finally {
    if (y < H) tex.needsUpdate = true; // broken off: three sends it whole at its first use
  }
}
export function* uploadMovingSteps(renderer, mv) {
  yield* uploadTextureSteps(renderer, mv.tex.coarse.tex);
  yield* uploadTextureSteps(renderer, mv.tex.fine.tex);
  mv.uploaded = true;
}
