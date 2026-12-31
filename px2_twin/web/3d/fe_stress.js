// FE-TEX: per-vertex 3D FE stress colour mode (reads pre-baked CalculiX fields from /api/fe_fields and applies
// backend-supplied linear scaling factors from POST /api/fe_fields/scale).
// Rule: the page computes no stress and no allowable; it only multiplies stored u by backend-supplied scale
// and maps u through FE_STOPS / FE_OVER_LIMIT (below).
import { answerJSON } from "./retry.js";
import * as THREE from "three";
import { NO_VALUE, effortBands, fmtU } from "./effort.js";
import { SCALE_BANDS, SCALE_OVER_LIMIT, SCALE_STOPS, SCALE_STOPS_255, scaleBandX, scaleColour } from "./colour_scale.js";
import { isSmallScreen, isSoftwareRenderer } from "./polish.js";
import { FE_LIMB_KEY_PCT, limbFieldAt } from "./limb_load.js";
import { tipsify } from "./tri_order.js";
import { tipsifySteps } from "./tri_order.js"; // the same, in slices
import { faceRange, sortFaces, sortFacesSteps } from "./tri_order.js"; // FE-VIEW-SPEED
// TWIN-GAB5: a field that cannot follow the cycle's load says so plainly in the panel
const FIXED_LOAD_NOTE = " · the colour is for this one fixed load: it does not follow the cycle";
import { FE_MV_PINS, FE_MV_VERT_MAIN, FE_MV_VERT_PARS, FE_MV_WMAX, bindMoving, buildMovingSteps, movingTexels, mvU, setPins, uploadMovingSteps, uploadTextureSteps } from "./fe_moving.js";
import { loadBytes } from "./load_bytes.js";
import { runSteps, slices } from "./slices.js"; // PLAY-FIRST-PULL-SMOOTH: loading work, a few ms per frame
export { FE_MV_PINS } from "./fe_moving.js";

export const NOT_CONVERGED_COLOUR = "#3a3a3a"; // distinct mark for vertices with no valid value (flag 3; never a value colour).
// Gabriel 12-20 ("Fill them, and same for the limbs"): a not_converged vertex (flag 1, inside the manifest's
// not_converged spheres) has a stored value, higher than its neighbours' and still rising with the mesh, so it shows that
// value's colour under a diagonal screen-space hatch (FE_HATCH_*; drawn where the flag interpolates past 0.5, i.e. up to
// halfway to the next vertex), never a value filled from neighbours. Only a vertex whose stored
// value is not a number (flag 3) keeps the dark grey. Flag 1 is still left out of the peak / histogram as before.
export const FE_HATCH_PERIOD = 8.0, FE_HATCH_ON = 3.0, FE_HATCH_DARK = 0.7; // screen px period, dark px, mix to black
export const NC_HATCH_NOTE = "hatched: mesh-dependent, still rising (not converged)";
export const NC_HATCH_CSS = "repeating-linear-gradient(135deg, rgba(0,0,0,0.55) 0 2px, transparent 2px 5px), #cfd4da";
// Gabriel 12-09: no purple in the twin, so dark grey (was magenta #ff00ff): darker than the no-value grey #6f747c and
// the held dim, and no hue, so never read as a rainbow value.

// FE stress colour scale (Gabriel 12-09): the classic Abaqus 12-band rainbow, blue -> light blue -> cyan -> green ->
// yellow -> orange -> red, no purple. One table for the whole twin (colour_scale.js), shared with the effort colours
// (effort.js; "Yes, same rainbow", Gabriel 12-09), so the two scales can never drift apart.
// Continuous: linear in sRGB between the 12 stops, placed at u = k / 11. Banded (when the page bands the effort
// scale): 12 bands of u, each 1/12 wide, band k shows stop k exactly. Above 1.0: dark red, set apart from the top
// band's red. The shader table (makeLut), the outline luminance, the legend, the contour swatches and the self-check
// (ws_v/a/fe_check.js) all read this one table, so the legend is the picture.
export const FE_STOPS = SCALE_STOPS;
const WEAK_TOP = SCALE_STOPS[SCALE_STOPS.length - 1][1]; // TWIN-GAB5: Weak point has no over-limit colour (top band red)
export const FE_OVER_LIMIT = SCALE_OVER_LIMIT; // u > 1.0: stress above the allowable
export const FE_BANDS = SCALE_BANDS;
export const feBands = () => (effortBands() ? FE_BANDS : 0); // banded with the effort scale's switch, 12 bands
// u (0..1) -> where it is read on the stops: banded, band k -> stop k (u = k / (bands - 1)).
export const feBandX = scaleBandX;
const hexRgb255 = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
const STOPS_255 = SCALE_STOPS_255;
// The one FE colour function: "#rrggbb" for u (bands 0 = continuous). Not a number -> null.
export const feColour = (u, bands = 0) => scaleColour(u, bands);
export const FE_KMAX = 8;

// PROF-CLEAN part 2: FE_MODE 13 is the display meshes' (flat) program for both the baked field (mode 1) and the moving
// lines (mode 3), chosen per material by the uniform uFeMv (0 baked, 1 moving): the same text as modes 1 and 3 in two
// branches, so the picture is the same, and the lines arriving early or late add no shader program (they made a fifth,
// realistic FE_MODE 3, when they landed before test_perf's count: TWIN-GAB5 decision 15).
export const FE_VERT_PARS = `
attribute float feFlag;
varying float vFeU;
varying vec2 vFeMark;
#if FE_MODE == 1
  attribute float feU;
  uniform float uFeScale;
#elif FE_MODE == 13
  attribute float feU;
  uniform float uFeScale;
  uniform float uFeMv;
  #ifndef FE_MV_PINS
  #define FE_MV_PINS ${FE_MV_PINS}
  #endif
  #define FE_MV_WMAX ${FE_MV_WMAX}
  uniform float uFeInvAllow;
${FE_MV_VERT_PARS}
#elif FE_MODE == 3
  #ifndef FE_MV_PINS
  #define FE_MV_PINS ${FE_MV_PINS}
  #endif
  #define FE_MV_WMAX ${FE_MV_WMAX}
  uniform float uFeInvAllow;
${FE_MV_VERT_PARS}
#else
  uniform highp sampler2D uFeBasis;
  uniform int uFeK;
  uniform int uFeTexW;
  uniform float uFeW[FE_KMAX];
  uniform float uFeInvAllow;
#endif`;
export const FE_VERT_MAIN = `
#if FE_MODE == 1
  vFeU = feU * uFeScale;
#elif FE_MODE == 13
  if (uFeMv > 0.5) {
${FE_MV_VERT_MAIN}
  } else {
    vFeU = feU * uFeScale;
  }
#elif FE_MODE == 3
${FE_MV_VERT_MAIN}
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
  vFeMark = vec2(feFlag == 1.0 ? 1.0 : (feFlag == 3.0 ? -1.0 : 0.0), feFlag == 2.0 ? 1.0 : 0.0);`;
// GPU-3: uFeEdgeAA (1 on, 0 off) blends the two neighbouring band colours over the half pixel each side of a band
// edge (box filter on fwidth(x * bands)): a pixel whose centre is more than half a pixel from an edge is unchanged.
// uFeEdgeLine (0 = off, the default) darkens the band edges by up to that fraction. uFeHeldDim fades flag-2 (held)
// vertices toward grey (FE_HELD_DIM when "Fade support artefacts" is on). uFeTrue: legend-true colours (FE_TRUE_CHUNK).
// The edge code is compiled only under #define FE_EDGE (set on the materials while "Smooth band edges" is on, never on a
// check page): with the option off the colour code is main's text, so the off picture and its per-frame cost are
// unchanged (one compile on the switch, none per sample). uFeEdgeLine therefore acts only with FE_EDGE defined.
export const FE_FRAG_PARS = `
uniform sampler2D uFeLut;
uniform float uFeBands;
uniform vec3 uFeOver;
uniform vec3 uFeNc;
uniform float uFeHeldDim;
uniform float uFeEdgeAA;
uniform float uFeEdgeLine;
uniform float uFeTrue;
varying float vFeU;
varying vec2 vFeMark;
vec3 feLut(float x) { return texture2D(uFeLut, vec2((x * 1000.0 + 0.5) / 1001.0, 0.5)).rgb; }
vec3 feColour(float u) {
#ifdef FE_EDGE
  float xb = max(u, 0.0) * uFeBands;
  float w = fwidth(xb); // before any return: derivatives in uniform control flow
#endif
  if (u > 1.0) return uFeOver;
  float x = max(u, 0.0);
#ifndef FE_EDGE
  if (uFeBands > 0.5) x = min(uFeBands - 1.0, floor(x * uFeBands)) / max(uFeBands - 1.0, 1.0);
  return texture2D(uFeLut, vec2((x * 1000.0 + 0.5) / 1001.0, 0.5)).rgb;
#else
  if (uFeBands > 0.5) {
    float k = min(uFeBands - 1.0, floor(xb));
    float den = max(uFeBands - 1.0, 1.0);
    vec3 c = feLut(k / den);
    if ((uFeEdgeAA > 0.5 || uFeEdgeLine > 0.0) && w > 0.0) {
      float f = xb - k;
      float d = min(f, 1.0 - f);
      float nb = f < 0.5 ? k - 1.0 : k + 1.0;
      if (nb >= 0.0 && nb <= uFeBands - 1.0) {
        if (uFeEdgeAA > 0.5) c = mix(c, feLut(nb / den), clamp(0.5 - d / w, 0.0, 0.5));
        c *= 1.0 - uFeEdgeLine * clamp(1.0 - d / w, 0.0, 1.0);
      }
    }
    return c;
  }
  return feLut(x);
#endif
}`;
export const FE_FRAG_MAIN = `
  vec3 feCol = feColour(vFeU);
  if (vFeMark.y > 0.0) feCol = mix(feCol, vec3(0.35), uFeHeldDim);
  if (vFeMark.x > 0.5 && mod(floor(gl_FragCoord.x + gl_FragCoord.y), ${FE_HATCH_PERIOD.toFixed(1)}) < ${FE_HATCH_ON.toFixed(1)}) feCol = mix(feCol, vec3(0.0), ${FE_HATCH_DARK.toFixed(2)});
  if (vFeMark.x < 0.0) feCol = uFeNc;
  diffuseColor.rgb = feCol;`;
// GPU-3 legend-true: just before the output the lit colour is replaced by the FE colour (plus the selection glow), and
// the material is drawn with toneMapped = false (FEStressView.setLegendTrue), so the screen pixel is the legend swatch.
export const FE_TRUE_CHUNK = `
#ifdef FE_TRUE
  if (uFeTrue > 0.5) outgoingLight = diffuseColor.rgb + totalEmissiveRadiance;
#endif`;
// GPU-3: set or clear one compile-time switch on a material (keeps three's own defines, e.g. STANDARD); true if changed.
export function setFeDefine(m, name, on) {
  const has = !!(m.defines && name in m.defines);
  if (has === !!on) return false;
  if (on) m.defines = { ...(m.defines || {}), [name]: "" };
  else { const d = { ...m.defines }; delete d[name]; m.defines = d; }
  m.needsUpdate = true;
  return true;
}
export const FE_HELD_DIM = 0.7; // the fade of held (support) vertices when the toggle is on
// PERF-FE3 (Gabriel 12-12, option b): FE-coloured parts skip their hidden back faces when their mesh is closed and
// outward-wound (feClosed). Set false to draw every FE part double-sided again (the pre-PERF-FE3 picture).
export const FE_CULL_BACK = true;
// PLAY-FIRST-PULL-SMOOTH: the bodies of these requests, one after the other, into `out`, as they arrive and
// READ_SLICE bytes per frame at most: response.arrayBuffer() puts a 45 MB body together in one go on the page's thread
// (20 to 30 ms, measured 12-22). Returns the bytes received (what does not fit in `out` is dropped), 0 when one failed.
const READ_SLICE = 2 << 20;
async function readInto(out, requests) {
  let at = 0, since = 0;
  const rs = await Promise.all(requests);
  if (rs.some((r) => !r.ok)) return 0;
  for (const r of rs) {
    const rd = r.body.getReader();
    for (;;) {
      const { done, value } = await rd.read();
      if (done) break;
      if (at < out.length) out.set(at + value.length > out.length ? value.subarray(0, out.length - at) : value, at);
      at += value.length;
      if ((since += value.length) >= READ_SLICE) { since = 0; await slices.turn(); }
    }
  }
  return at;
}
// FE parts kept double-sided even when closed (the PERF-FE3 per-part pixel check found their cull reaching past the rim)
export const FE_CULL_KEEP = new Set([]);
const closedCache = new WeakMap(); // geometry -> true / false, or null while its check is running
const FE_CLOSED_TOL = 1e-6; // vertices closer than this fraction of the part's largest box side are one vertex
// closed = the mesh bounds a solid with outward winding, which is what makes skipping back faces lossless: every
// edge (vertices merged by position) is walked as often in one direction as in the other (edges where two lumps touch
// may carry 4 or 6 triangles), an edge left unmatched is a T-junction crack (it lies along unmatched edges walked the
// other way, so the crack has no width), and the enclosed signed volume is positive; null for an empty geometry
export const feClosedInfo = (geom, tol, crackTol) => runSteps(feClosedSteps(geom, tol, crackTol));
// the same check as a generator (PLAY-FIRST-PULL-SMOOTH: 20 to 150 ms per mesh in one go, measured 12-22)
const FE_CLOSED_CHUNK = 256; // vertices, triangles or edges per step (the result does not depend on it)
export function* feClosedSteps(geom, tol = FE_CLOSED_TOL, crackTol = 1e-4) {
  const idx = geom.index, nT = idx ? idx.count / 3 : geom.attributes.position.count / 3;
  if (!nT) return null;
  geom.computeBoundingBox();
  const pos = geom.attributes.position.clone(); // one pose throughout: a limb's vertices move between two steps
  yield;
  const bb = geom.boundingBox, size = Math.max(bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z), q = size * tol || 1e-9;
  const ids = new Map(), vid = new Int32Array(pos.count), P = [];
  for (let i = 0; i < pos.count; i++) {
    const k = `${Math.round(pos.getX(i) / q)},${Math.round(pos.getY(i) / q)},${Math.round(pos.getZ(i) / q)}`;
    let v = ids.get(k); if (v === undefined) { v = ids.size; ids.set(k, v); P.push([pos.getX(i), pos.getY(i), pos.getZ(i)]); } vid[i] = v;
    if (i % FE_CLOSED_CHUNK === 0) yield;
  }
  const nV = ids.size, dir = new Map(); let degenerate = 0, vol = 0;
  for (let t = 0; t < nT; t++) {
    if (t % FE_CLOSED_CHUNK === 0) yield;
    const i0 = idx ? idx.getX(3 * t) : 3 * t, i1 = idx ? idx.getX(3 * t + 1) : 3 * t + 1, i2 = idx ? idx.getX(3 * t + 2) : 3 * t + 2;
    const a = vid[i0], b = vid[i1], c = vid[i2];
    if (a === b || b === c || a === c) { degenerate++; continue; }
    const [ax, ay, az] = P[a], [bx, by, bz] = P[b], [cx, cy, cz] = P[c];
    vol += (ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx)) / 6;
    for (const [u, w] of [[a, b], [b, c], [c, a]]) { const k = u * nV + w; dir.set(k, (dir.get(k) || 0) + 1); }
  }
  let nonManifold = 0, flipped = 0, nE = 0; const loose = []; // unmatched directed edges [u, w] (one per unmatched walk)
  for (const [k, n] of dir) {
    if (nE++ % FE_CLOSED_CHUNK === 0) yield;
    const u = Math.floor(k / nV), w = k - u * nV, back = dir.get(w * nV + u) || 0;
    if (n > 1 || back > 1) nonManifold++;
    if (n > back) { for (let j = 0; j < n - back; j++) loose.push([u, w]); if (back) flipped++; }
  }
  // T-junction test: each unmatched edge u->w is covered, over its whole length, by unmatched edges walked w->u side
  // that lie on its line (within 1e-4 of the part's size)
  const eps = size * crackTol; let cracks = 0, open = 0;
  const sub = (A, B) => [A[0] - B[0], A[1] - B[1], A[2] - B[2]], dot = (A, B) => A[0] * B[0] + A[1] * B[1] + A[2] * B[2];
  for (const [u, w] of loose) {
    yield;
    const A = P[u], D = sub(P[w], A), L2 = dot(D, D), L = Math.hypot(D[0], D[1], D[2]), iv = [];
    const onLine = (X) => { const r = sub(X, A), t = dot(r, D) / L2, e = sub(r, D.map((d) => d * t)); return dot(e, e) <= eps * eps ? t : null; };
    for (const [u2, w2] of loose) {
      if (u2 === u && w2 === w) continue;
      const t0 = onLine(P[u2]), t1 = onLine(P[w2]);
      if (t0 === null || t1 === null || t1 >= t0) continue; // collinear and walked the other way
      iv.push([Math.max(0, t1), Math.min(1, t0)]);
    }
    iv.sort((x, y) => x[0] - y[0]); let reach = 0;
    for (const [s0, s1] of iv) { if (s0 * L > reach * L + eps) break; reach = Math.max(reach, s1); }
    if (reach * L >= L - eps) cracks++; else open++;
  }
  return { tris: nT, verts: nV, degenerate, open, cracks, nonManifold, flipped, volume: vol, closed: open === 0 && vol > 0 };
}
// The FE materials stay DoubleSide, so their shader programs (keyed on side) are the same with or without the cull and
// whether or not a part is closed. A culled part's material turns to FrontSide only around its own draw call, once its
// program is picked: three.js reads side for the face-culling state after it has picked the program, and a front face
// shades the same in the DOUBLE_SIDED program (face direction +1).
// PLAY-PROGRAMS (12-23): "picked" is __version === version, not "has a program". three picks the program again at a
// material's first draw, even after renderer.compile (which does not note the version it compiled), and with FrontSide
// set it built a second program of that mode there: up to 3 more, by whether the closed check had ended before the draw.
function feCullBefore(renderer, scene, camera, geometry, object) {
  const p = renderer.properties.get(this);
  if (this.userData.feCull && p.currentProgram && p.__version === this.version) { this.side = THREE.FrontSide; object.onAfterRender = feCullAfter; feSkipFace(camera, geometry, object); }
}
// FE-VIEW-SPEED: a plate's flat face that points away from the camera is not sent at all (tri_order.js sortFaces). Only
// for a part whose back faces are skipped anyway, so the same pixels; three reads drawRange after onBeforeRender, and
// feCullAfter puts it back (picking and the shadow pass see the whole mesh).
const _inv = new THREE.Matrix4(), _cam = new THREE.Vector3();
function feSkipFace(camera, geometry, object) {
  const f = geometry.userData.feFaces, s = geometry.boundingSphere;
  if (!f || !s || !camera.isPerspectiveCamera) return;
  _cam.setFromMatrixPosition(camera.matrixWorld).applyMatrix4(_inv.copy(object.matrixWorld).invert());
  geometry.setDrawRange(...faceRange(f, geometry.index.count, _cam.x, _cam.y, _cam.z, _cam.distanceTo(s.center) + s.radius));
}
// renderer.compile for an FE mesh, noting the version as three's own draw does: the first draw takes this program and
// skips the back faces already (the rim pixels of a double-sided first picture differ: fe_check.js 10c)
function feCompile(R, mesh, cam, scene) {
  R.compile(mesh, cam, scene);
  R.properties.get(mesh.material).__version = mesh.material.version;
}
// TWIN-FE-TIME: dispose the FE materials whose switch changed (three.js keeps every program a material compiled until
// dispose), then compile their new program at once, mesh by mesh with the scene's lights, so the next frame already has
// it and the back-face cull above applies from that frame on (no double-sided first frame after a switch).
function feRecompile(mats) {
  if (!mats.size) return;
  const V = typeof window !== "undefined" ? window.PX2V : null, R = V?.S?.looks?.renderer, scene = V?.S?.looks?.scene, cam = V?.camera;
  const ok = !!(R && scene && cam && typeof R.compile === "function");
  const drawn = new Set(ok ? [...mats].filter((m) => R.properties.get(m).currentProgram !== undefined) : []); // compiled before: re-made now
  for (const m of mats) m.dispose();
  if (!drawn.size) return;
  scene.traverseVisible((o) => { if (o.isMesh && drawn.has(o.material) && R.properties.get(o.material).currentProgram === undefined) feCompile(R, o, cam, scene); });
}
function feCullAfter(renderer, scene, camera, geometry, material) {
  if (material && material.userData?.feStress) material.side = THREE.DoubleSide;
  if (geometry?.userData.feFaces) geometry.setDrawRange(0, Infinity);
}
// PLAY-FIRST-PULL-SMOOTH: true once the mesh is known to be closed. The first call starts the check in slices, and until
// it is done the part is drawn double-sided (the same picture: the cull only saves the graphics card work); then
// onClosed() runs if the mesh is closed.
export const feClosed = (geom, onClosed) => {
  const c = closedCache.get(geom);
  if (c === undefined) {
    closedCache.set(geom, null);
    slices.run(feClosedSteps(geom), 2).then((i) => { closedCache.set(geom, !!i?.closed); if (i?.closed) onClosed?.(); }, () => closedCache.set(geom, false));
  }
  return c === true;
};
// The check flag: a *check=1 page (the exact-pixel self-checks) draws band edges hard (uFeEdgeAA 0).
export const feCheckPage = () => typeof location !== "undefined" && [...new URLSearchParams(location.search).keys()].some((k) => /check$/.test(k));

let _lut = null;
// Shared colour table (one for the whole page, made on first use).
export function makeLut() {
  if (_lut) return _lut;
  const N = 1001, d = new Uint8Array(N * 4);
  for (let i = 0; i < N; i++) { const h = feColour(i / 1000); for (let c = 0; c < 3; c++) d[4 * i + c] = parseInt(h.slice(1 + 2 * c, 3 + 2 * c), 16); d[4 * i + 3] = 255; }
  const t = new THREE.DataTexture(d, N, 1, THREE.RGBAFormat, THREE.UnsignedByteType);
  t.colorSpace = THREE.SRGBColorSpace; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false;
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true;
  return (_lut = t);
}

export const feUniforms = () => ({ uFeScale: { value: 1 }, uFeLut: { value: makeLut() }, uFeBands: { value: 0 }, uFeOver: { value: new THREE.Color(FE_OVER_LIMIT) }, uFeNc: { value: new THREE.Color(NOT_CONVERGED_COLOUR) },
  uFeHeldDim: { value: 0 }, uFeEdgeAA: { value: 0 }, uFeEdgeLine: { value: 0 }, uFeTrue: { value: 0 }, uFeBasis: { value: null }, uFeK: { value: 0 }, uFeTexW: { value: 1 }, uFeW: { value: new Float32Array(FE_KMAX) }, uFeInvAllow: { value: 0 },
  // mode 3 (GPU-MOVE): moving loads; textures and dimensions from bindMoving, pins from setPins
  uFeMvC: { value: null }, uFeMvF: { value: null }, uFeMvDim: { value: [1, 1, 2, 2] }, uFeMvRatio: { value: 1 }, uFeMvLast: { value: 0 },
  uFeMvPins: { value: 0 }, uFeMvPin: { value: new Float32Array(2 * FE_MV_PINS) }, uFeMv: { value: 0 } });

// shared: (mode 1 or 3, flat display mesh) -> one FE_MODE 13 program; the material's mode stays in uFeMv
export function patchFe(m, mode, shared = false) {
  const U = feUniforms();
  m.userData.fe = U;
  const prog = shared && (mode === 1 || mode === 3) ? 13 : mode;
  U.uFeMv.value = prog === 13 && mode === 3 ? 1 : 0;
  m.defines = { ...(m.defines || {}), FE_MODE: prog, FE_KMAX, FE_MV_PINS };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + FE_VERT_PARS).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + FE_VERT_MAIN);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + FE_FRAG_PARS).replace('#include <color_fragment>', '#include <color_fragment>\n' + FE_FRAG_MAIN)
      .replace('#include <opaque_fragment>', FE_TRUE_CHUNK + '\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => `px2-fe-${prog === 13 ? "1m" : mode}${m.defines && "FE_EDGE" in m.defines ? "-e" : ""}${m.defines && "FE_TRUE" in m.defines ? "-t" : ""}`;
  return m;
}

export function basisTexture(bases, n) {
  const K = bases.length, W = 2048, H = Math.ceil((n * 2 * K) / W), d = new Uint16Array(W * H * 4);
  for (let v = 0; v < n; v++) for (let k = 0; k < K; k++) { const o = 4 * (v * 2 * K + 2 * k), b = bases[k];
    for (let c = 0; c < 3; c++) { d[o + c] = THREE.DataUtils.toHalfFloat(b[6 * v + c]); d[o + 4 + c] = THREE.DataUtils.toHalfFloat(b[6 * v + 3 + c]); } }
  const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat, THREE.HalfFloatType);
  t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true;
  return { tex: t, W, K, bits: d };
}

// GPU-2: the same texture from the files' raw half-float bits (copied, never converted): raws[k] is the Uint16Array
// of _basis_<k>(.dmesh).stress.f16, 6 values per vertex in the order xx yy zz xy yz zx (tensor_order), MPa.
export const basisTextureFromBits = (raws, n) => runSteps(basisTextureSteps(raws, n));
const LIVE_RANK = -1; // TOY-FE-SHOT: what a landed field needs to follow the live load (basis tensors, moving lines) goes before the other loading work
export function* basisTextureSteps(raws, n) { // the same in slices (PLAY-FIRST-PULL-SMOOTH)
  const K = raws.length, W = 2048, H = Math.max(1, Math.ceil((n * 2 * K) / W)), d = new Uint16Array(W * H * 4);
  for (let v = 0; v < n; v++) {
    if (v % 4096 === 0) yield;
    for (let k = 0; k < K; k++) { const o = 4 * (v * 2 * K + 2 * k), r = raws[k], a = 6 * v;
      d[o] = r[a]; d[o + 1] = r[a + 1]; d[o + 2] = r[a + 2]; d[o + 4] = r[a + 3]; d[o + 5] = r[a + 4]; d[o + 6] = r[a + 5]; }
  }
  const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat, THREE.HalfFloatType);
  t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true;
  return { tex: t, W, K, bits: d };
}

// GPU-2: mode-2 uniforms from a basis record; the 1 / allowable is the server's (summary.superposition_inv_allow).
export function bindBasis(U, b) {
  const src = { uFeBasis: b.tex, uFeK: b.K, uFeTexW: b.W, uFeInvAllow: b.invAllow };
  for (const k of Object.keys(src)) U[k].value = src[k];
}

let _lum = null;
let _lumNc = 0;
function ensureLum() {
  if (_lum) return _lum;
  _lum = new Float32Array(1002);
  const c = new THREE.Color();
  for (let i = 0; i < 1001; i++) {
    c.set(feColour(i / 1000));
    _lum[i] = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
  }
  c.set(FE_OVER_LIMIT);
  _lum[1001] = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
  c.set(NOT_CONVERGED_COLOUR);
  _lumNc = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
  return _lum;
}

export function buildHist(u, flags) {
  let uMax = 0;
  let nFlag = 0;
  for (let v = 0; v < u.length; v++) {
    if (flags[v] === 1 || flags[v] === 3) nFlag++;
    else if (u[v] > uMax) uMax = u[v];
  }
  const H = new Uint32Array(64);
  for (let v = 0; v < u.length; v++) {
    if (flags[v] !== 1 && flags[v] !== 3) H[Math.min(63, Math.floor((Math.max(0, u[v]) / (uMax || 1)) * 64))]++;
  }
  return { H, uMax, nFlag, n: u.length };
}

export function lumFromHist(h, scale, bands = 0) {
  if (!h || h.n <= 0) return 0.2;
  const lum = ensureLum();
  let s = h.nFlag * _lumNc;
  for (let b = 0; b < 64; b++) {
    const cnt = h.H[b];
    if (!cnt) continue;
    let x = ((b + 0.5) / 64) * h.uMax * scale;
    if (x > 1.0) {
      s += cnt * lum[1001];
    } else {
      x = Math.max(0, x);
      x = feBandX(x, bands > 0.5 ? bands : 0);
      s += cnt * lum[Math.round(x * 1000)];
    }
  }
  return s / h.n;
}

// Mean outline luminance from a few vertices' u (moving fields: the decoded lines of up to 256 vertices).
export function lumFromU(uArr, verts, flags, bands = 0) {
  if (!uArr || !uArr.length) return 0.2;
  const lum = ensureLum();
  let s = 0;
  for (let i = 0; i < uArr.length; i++) {
    if (flags && (flags[verts[i]] === 1 || flags[verts[i]] === 3)) { s += _lumNc; continue; }
    const x = uArr[i];
    s += x > 1.0 ? lum[1001] : lum[Math.round(feBandX(Math.max(0, x), bands > 0.5 ? bands : 0) * 1000)];
  }
  return s / uArr.length;
}

export const FE_MV_NOTE = "under the pin the picture is the FE load patch; the contact itself is the pin pressure row";

const _tmpCol = new THREE.Color();
const SRGB_TO_LIN = Float32Array.from({ length: 256 }, (_, i) => _tmpCol.setRGB(i / 255, 0, 0, THREE.SRGBColorSpace).r);
const OVER_LIN = hexRgb255(FE_OVER_LIMIT).map((v) => SRGB_TO_LIN[v]);

const esc = (t) => String(t ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

// Decode IEEE-754 little-endian float16 buffer into Float32Array.
export function decodeFloat16(buffer, count = null) {
  const n = count != null ? Math.min(count, Math.floor(buffer.byteLength / 2)) : Math.floor(buffer.byteLength / 2);
  const u16 = new Uint16Array(buffer, 0, n);
  const out = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const h = u16[i];
    const s = h & 0x8000 ? -1 : 1;
    const e = (h & 0x7c00) >> 10;
    const f = h & 0x03ff;
    if (e === 0) out[i] = f ? s * 6.103515625e-5 * (f / 1024) : s * 0;
    else if (e === 31) out[i] = f ? NaN : s * Infinity;
    else out[i] = s * 2 ** (e - 15) * (1 + f / 1024);
  }
  return out;
}

// Picking override (docs/fe/twin_gpu/fe_live_reference.js): a part drawn with the fine FE surface is still picked on its coarse CAD mesh.
export function pickOnTwinGeometry(THREE_ref, mesh, twinGeometry) {
  mesh.raycast = function (raycaster, hits) {
    mesh.userData.pickOverrideCalls = (mesh.userData.pickOverrideCalls || 0) + 1;
    const shown = this.geometry;
    this.geometry = twinGeometry;
    try {
      THREE_ref.Mesh.prototype.raycast.call(this, raycaster, hits);
    } finally {
      this.geometry = shown;
    }
  };
}

export function restorePick(mesh) {
  delete mesh.raycast;
}

// Fast sRGB-interpolated FE_STOPS lookup -> Three.js linear RGB written to out[idx..idx+2].
// Matches new THREE.Color(feColour(u, bands)) to < 1e-6 while running in < 0.2 ms per mesh.
export function uToLinearRGB(u, out, idx, bands = 0) {
  if (!(typeof u === "number" && Number.isFinite(u))) {
    out[idx] = 0.5; out[idx + 1] = 0.5; out[idx + 2] = 0.5;
    return;
  }
  if (u > 1.0) {
    out[idx] = OVER_LIN[0]; out[idx + 1] = OVER_LIN[1]; out[idx + 2] = OVER_LIN[2];
    return;
  }
  const x = feBandX(u < 0 ? 0 : u, bands);
  let r = STOPS_255[STOPS_255.length - 1][1];
  let g = STOPS_255[STOPS_255.length - 1][2];
  let b = STOPS_255[STOPS_255.length - 1][3];
  for (let k = 1; k < STOPS_255.length; k++) {
    const s1 = STOPS_255[k];
    if (x <= s1[0]) {
      const s0 = STOPS_255[k - 1];
      const t = (x - s0[0]) / (s1[0] - s0[0]);
      r = Math.round(s0[1] + (s1[1] - s0[1]) * t);
      g = Math.round(s0[2] + (s1[2] - s0[2]) * t);
      b = Math.round(s0[3] + (s1[3] - s0[3]) * t);
      break;
    }
  }
  out[idx] = SRGB_TO_LIN[r];
  out[idx + 1] = SRGB_TO_LIN[g];
  out[idx + 2] = SRGB_TO_LIN[b];
}

const MISSING = "\u0000missing";

export function expandRows(t) {
  const rows = new Array(t.n);
  for (let i = 0; i < t.n; i++) {
    const row = {};
    for (const k of t.keys) {
      let v;
      if (Object.prototype.hasOwnProperty.call(t.const, k)) v = t.const[k];
      else {
        v = t.cols[k][i];
        if (t.dict[k]) v = t.dict[k][v];
      }
      if (v !== MISSING) row[k] = v;
    }
    rows[i] = row;
  }
  return rows;
}

export function expandScales(block) {
  const fields = {};
  for (const [id, e] of Object.entries(block.fields)) fields[id] = { peak: e.peak, samples: expandRows(e.samples_t) };
  return { mesh_set: block.mesh_set, glb_sha256: block.glb_sha256, n_samples: block.n_samples, fields };
}

// TWIN-FE-PICK: one key per moving file set, used by the cache and by the self-check. LIMB-TWIN added coarse2 to
// the cache key only, so the check's lookup (9f) found no set on any build; the coarse2 slot is now written only
// when the coarse texture is split, so an unsplit set keeps its earlier key.
export function mvSetKey(urls) {
  return `${urls.coarse}${urls.coarse2 ? `|${urls.coarse2}` : ""}|${urls.fine}|${urls.fine2 || ""}|${urls.row}`;
}

// PLAY-CONTACT-FREEZE: the peak u a legend shows for an entry: the live one, else the field's governing one; while Play
// is still preparing a moving field's live peak, words and no number.
export const PEAK_PENDING = "being prepared";
export function shownPeak(entry) {
  if (entry?.scaleInfo?.peak_pending) return { u: null, text: PEAK_PENDING };
  const u = typeof entry?.uLive === "number" ? entry.uLive : entry?.summary?.governing_peak?.twin_u;
  return { u, text: fmtU(u) };
}

// PLAY-SMALL-FAULTS: a limb whose long facets were halved (animate.js splitLimb) has vertices the field's file does not
// know: each takes the mean of its two parents' values (the colour the flat facet had there)
function splitField(u, split) {
  if (!split || u.length !== split.n0) return u;
  const { n0, pairs } = split, out = new Float32Array(n0 + pairs.length / 2);
  out.set(u);
  for (let j = 0; j < pairs.length; j += 2) out[n0 + j / 2] = (out[pairs[j]] + out[pairs[j + 1]]) / 2;
  return out;
}

export class FEStressView {
  constructor({ onReady = () => {} } = {}) {
    this.onReady = onReady;
    this.catalog = null; // GET /api/fe_fields response
    this.byPart = {}; // part node -> [summary, ...]
    this.byId = {}; // field id -> summary
    this.data = new Map(); // field id -> { meta, u: Float32Array, flags: Float32Array (0 to 3), attrU, attrFlag, hist, bases }
    this._dmeshData = new Map(); // `${fieldId}|${level}` -> dmesh field record
    this.dmeshGeoms = new Map(); // `${part}|${key}|${level}` -> { geometry, nVerts, nTris, key, level }
    this.dmeshLoading = new Map(); // `${part}|${key}|${level}` -> Promise
    this.twinGeoms = new Map(); // node -> twin BufferGeometry
    this.swapped = new Map(); // node -> part
    this.savedMats = new Map(); // node -> non-FE Material
    this.loading = new Set();
    this.priorityLoading = new Set();
    this._limbAsked = new Set(); // TWIN-GAB5: limbs whose brace / latched / shot fields were asked for together
    this._pending = new Map(); // TWIN-GAB5: key -> the in-flight load's promise (a caller can wait for a load already running)
    this._prefetchScheduled = false;
    this._feActive = false;
    this.detailOverride = null; // null | "lite" | "full"
    this.scales = null; // POST /api/fe_fields/scale response
    // TOY-FE (Play only): { payload, scales, stateExtra(sum) } built by toy/fe_live.js from the loads Play holds; while set,
    // the view reads its one-sample payload and scales instead of the timeline's. null (always outside Play): unchanged.
    this.live = null;
    this.scaleReqKey = null;
    this.mats = new Map(); // `${node}|${look}|${mode}|${dmesh}` -> Material
    this.mvCache = new Map(); // `${mvSetKey(moving_urls)}|${level}` -> Promise<moving record | null> (plate + mirror share)
    this.mvSetKey = mvSetKey; // TWIN-FE-PICK: the self-check (fe_check.js 9f) looks a file set up by this same key
    this.bound = new Map(); // node -> { fieldId, geometry }
    this.feParts = null;
    this._fePartsSrc = null;
    this.caseOverride = "auto"; // "auto" | case_id | case_group
    this.scaleMode = "live"; // "live" | "baked"
    this._state = {}; // node -> state shown now
    this.lastPaintMs = 0;
    // GPU-3 picture options, all off by default (Gabriel 12-09: the twin's look is locked at tag twin-look-2026-12-09,
    // any visual change is an option); ws_v/a/va_look.js sets them from the remembered choices.
    this.fadeHeld = false; // "Fade support artefacts"
    this.edgeAA = false; // "Smooth band edges" (never on a *check=1 page: the exact-pixel checks draw hard edges)
    this.colourMode = "margin"; // TWIN-GAB5: "margin" (stress / allowable, default) | "weak" (each part / its own cycle maximum)
    this._weakMax = null; // TWIN-GAB5: { sig, max: Map node -> { u, at, sample } } for the shown payload
    this._weakK = new Map(); // TWIN-GAB5: node -> the weak-point factor 1 / max painted this frame (1 in Margin)
    this.legendTrue = false; // GPU-3: "Legend-true colours" (off by default: a look choice for Gabriel)
  }

  get state() {
    return this._state;
  }

  set state(v) {
    this._state = v || {};
    if (!v || Object.keys(v).length === 0) {
      this.restoreAll();
    }
  }

  detailLevel(renderer = null) {
    if (this.detailOverride === "lite" || this.detailOverride === "full") return this.detailOverride;
    if (typeof location !== "undefined") {
      const f = new URLSearchParams(location.search).get("fedetail");
      if (f === "lite" || f === "full") return f;
    }
    if (typeof window !== "undefined" && typeof window.matchMedia === "function" && isSmallScreen()) return "lite";
    const R = renderer || (typeof window !== "undefined" ? window.PX2V?.S?.looks?.renderer : null);
    if (R && isSoftwareRenderer(R)) return "lite";
    return "full";
  }

  setDetailLevel(level) {
    const next = level === "lite" || level === "full" ? level : null;
    if (next === this.detailOverride) return;
    this.detailOverride = next;
    const lvl = this.detailLevel();
    for (const p of this.swapped.values()) this._restorePart(p);
    this.bound.clear();
    for (const [fid, rec] of [...this.data.entries()]) {
      if (rec?.isDmesh) {
        const cached = this._dmeshData.get(`${fid}|${lvl}`);
        if (cached) this.data.set(fid, cached);
        else this.data.delete(fid);
      }
    }
  }

  isDeformedPart(p) {
    if (!p) return false;
    if (p.P0) return true;
    const S = typeof window !== "undefined" ? window.PX2V?.S : null;
    if (S?.partmap?.limbs?.nodes?.includes(p.node)) return true;
    const limbs = S?.anim?.limbs;
    if (limbs && Object.values(limbs).some((lb) => lb?.node === p.node)) return true;
    return false;
  }

  _restorePart(p) {
    if (!p || !this.swapped.has(p.node)) return;
    const twin = this.twinGeoms.get(p.node);
    if (twin && p.mesh.geometry !== twin) p.mesh.geometry = twin;
    restorePick(p.mesh);
    this.swapped.delete(p.node);
    this.bound.delete(p.node);
  }

  // LIMB-GREY (Gabriel 12-20 "why are the whole limbs this solid color except for the clamped part?"): a part with an FE
  // field whose field is not drawn at this sample (still loading, stale, refused, no data) shows the legend's "no sim
  // value" grey in the FE view, not its effort colour: the limbs' effort colour is one uniform red near the latch, which
  // read as a solved stress over the whole free span beside LIMB-ROOT's real root / tip gradient. Bug fix of the
  // default display (not a look option).
  // The grey is a clone of the part's own material with only its colour changed (a uniform): the same shader program,
  // so a part turning grey mid-session compiles nothing (TOY-FE counters).
  _noField(p) {
    const base = this.savedMats.get(p.node);
    this._greyMats ||= new Map();
    let g = base ? this._greyMats.get(base) : null;
    if (!g) {
      if (base?.isMaterial && base.color && !base.userData?.feStress) {
        g = base.clone();
        g.color.set(NO_VALUE);
        if (g.emissive) g.emissive.set(0x000000);
      } else {
        g = this._greyMat ||= new THREE.MeshStandardMaterial({ color: NO_VALUE, metalness: 0.1, roughness: 0.7, side: THREE.DoubleSide });
      }
      g.userData = { ...(g.userData || {}), feNoField: true }; // never saved as the part's own material (paint below)
      if (base) this._greyMats.set(base, g);
    }
    p.mesh.material = g;
  }

  restoreAll() {
    this._feActive = false;
    for (const p of [...this.swapped.values()]) {
      this._restorePart(p);
    }
    this.bound.clear();
  }

  // GPU-3 toggles: set on every FE material made so far (no upload, no new program); later ones read them in paint().
  setEdgeAA(on) {
    this.edgeAA = !!on;
    const v = this.edgeAA && !feCheckPage() ? 1 : 0;
    const gone = new Set();
    for (const m of this.mats.values()) { m.userData.fe.uFeEdgeAA.value = v; if (setFeDefine(m, "FE_EDGE", v === 1)) gone.add(m); }
    feRecompile(gone);
  }

  // TWIN-GAB5 (Gabriel 12-12): "a display mode that shows the color relative to max stress for each part, so even the
  // parts far from their margins light up ... so we can clearly see the weak point in any of them".
  setColourMode(m) {
    this.colourMode = m === "weak" ? "weak" : "margin";
    const over = new THREE.Color(this.colourMode === "weak" ? WEAK_TOP : FE_OVER_LIMIT);
    for (const mm of this.mats.values()) mm.userData.fe?.uFeOver?.value?.copy(over); // no dark red in Weak point
  }

  // The part's highest converged governing u over the whole shown cycle (every sample, the field and scale the view
  // picks there; not-converged spots are not in governing_peak). Computed once per payload / scales / case choice from
  // data the page already has (the payload and /api/fe_fields/scale's samples): no request per frame.
  // Gabriel 12-22 ("in play mode, weak point fea display, the riser colors don't animate during ringing"): Play's payload is
  // the one sample of now, so this maximum was the value of now and every part's peak stayed at the top colour. In Play
  // the maximum is over the cycle Play gives (live.cycle: toy/mode.js), or the value of now where that is higher.
  weakMax(node, payload) {
    const live = this.live, cyc = live?.cycle;
    if (!cyc) return this._cycleMax(node, payload, live ? live.scales : this.scales);
    let best = this._weakMemo(cyc.payload, cyc).get(node);
    if (!best) {
      const own = this.scales;
      try {
        this.live = null; // the cycle's samples and scales go through the timeline's own rules
        this.scales = cyc.scalesOf(this.byPart[node] || []);
        best = this._cycleMax(node, cyc.payload, cyc);
      } finally {
        this.live = live;
        this.scales = own;
      }
    }
    const sum = this.pickSummary(node, payload, 0);
    const u = sum && !sum.stale ? this.liveU(node, sum, payload, 0) : null;
    return typeof u === "number" && u > best.u ? { u, sample: null, at: "now", field: sum.load_case } : best;
  }

  // node -> its maximum, kept while the payload, the scales (src) and the case choice stay; with Play's cycle as src, kept
  // on that cycle (a second shot of the same bolt computes nothing)
  _weakMemo(payload, src) {
    const sig = `${payload?.build ?? ""}|${payload?.samples?.length ?? 0}|${this.scaleMode}|${this.caseOverride}`;
    const box = src?.scalesOf ? src : this;
    if (!box._weakMax || box._weakMax.sig !== sig || box._weakMax.payload !== payload || box._weakMax.scales !== src) {
      box._weakMax = { sig, payload, scales: src, max: new Map() };
    }
    return box._weakMax.max;
  }

  _cycleMax(node, payload, src) {
    const memo = this._weakMemo(payload, src);
    if (memo.has(node)) return memo.get(node);
    let best = { u: 0, sample: null, field: null };
    const n = payload?.samples?.length || 0;
    for (let i = 0; i < n; i++) {
      const sum = this.pickSummary(node, payload, i);
      if (!sum || sum.stale) continue;
      const u = this.liveU(node, sum, payload, i);
      if (typeof u === "number" && u > best.u) best = { u, sample: i, at: src?.at?.(i), field: sum.load_case };
    }
    // a part drawn with extra patches (the limbs' LIMB-ROOT root and tip, set by the viewer) counts their peaks too
    const ex = typeof this.weakExtra === "function" ? this.weakExtra(node, payload) : 0;
    if (ex > best.u) best = { u: ex, sample: best.sample, at: best.at, field: `${best.field ?? ""} (root / tip patch)` };
    if (ex !== null) memo.set(node, best);
    return best;
  }

  // The governing converged u of a part's field at a sample (the colour scale's own number: display factor included).
  liveU(node, sum, payload, i) {
    const dispF = typeof sum.u_display_factor === "number" && sum.u_display_factor > 0 ? sum.u_display_factor : 1.0;
    const uB = sum.governing_peak?.twin_u;
    const lf = this.limbFollows(node, payload, i) ? limbFieldAt(this.byPart[node], payload, i) : null;
    if (lf && lf.field === sum) return typeof uB === "number" ? uB * lf.scale * dispF : null;
    const sc = this.scaleFor(sum, i);
    if ((sc.no_data === true || sc.status === "no_data")) return null; // TWIN-FE-TIME: no valid value at this sample
    if (sc.peak_pending) return null; // PLAY-CONTACT-FREEZE: not known yet
    const multi = sum.scaling?.mode === "superposition" || sum.scaling?.mode === "moving";
    if (multi && this.scaleMode === "live" && typeof sc.u_peak_live === "number") return sc.u_peak_live;
    const k = typeof sc.scale === "number" && Number.isFinite(sc.scale) ? sc.scale : 1.0;
    return typeof uB === "number" ? uB * (sum.scaling?.mode === "superposition" ? 1.0 : k) * dispF : null;
  }

  setFadeHeld(on) {
    this.fadeHeld = !!on;
    for (const m of this.mats.values()) m.userData.fe.uFeHeldDim.value = this.fadeHeld ? FE_HELD_DIM : 0;
  }

  // Legend-true colours: unlit FE colour and no tone mapping. toneMapped is part of three's program key, so turning it
  // on or off compiles each FE material once (on the switch, never per sample).
  // TWIN-FE-TIME: a material whose switch changed is disposed, so three.js frees the variant it no longer draws (it keeps
  // every program a material compiled until dispose): a toggled page holds the same FE programs as before the toggle
  // (3 at a shot sample: px2-fe-1, px2-fe-1m, px2-fe-2), not one more per variant (10, then 14 after the edge toggle).
  setLegendTrue(on) {
    this.legendTrue = !!on;
    const gone = new Set();
    for (const m of this.mats.values()) {
      m.userData.fe.uFeTrue.value = this.legendTrue ? 1 : 0;
      let changed = setFeDefine(m, "FE_TRUE", this.legendTrue);
      if (m.toneMapped === this.legendTrue) { m.toneMapped = !this.legendTrue; m.needsUpdate = true; changed = true; }
      if (changed) gone.add(m);
    }
    feRecompile(gone);
  }

  // Shown fields with held regions: [{ part, regions }]
  heldShown() {
    const out = [];
    for (const [node, st] of Object.entries(this.state)) {
      if (st?.kind === "fe" && st.bcRegions?.length) out.push({ part: node, regions: st.bcRegions });
    }
    return out;
  }

  hasFields() {
    return !!(this.catalog && this.catalog.fields && this.catalog.fields.length > 0);
  }

  async loadCatalog(meshSet = null, build = null) {
    const q = new URLSearchParams();
    if (meshSet) q.set("mesh_set", meshSet);
    if (build) q.set("build", build);
    const url = `/api/fe_fields${q.toString() ? `?${q}` : ""}`;
    this.catalogError = null;
    try {
      this.setCatalog(await answerJSON(await fetch(url), url));
      return this.catalog;
    } catch (e) {
      this.catalogError = e; // PLAY-EDGES: the page asks again (viewer.js loadFeCatalogue)
      return null;
    }
  }

  setCatalog(cat) {
    this.restoreAll();
    this.catalog = cat || null;
    this.byPart = {};
    this.byId = {};
    this.feParts = null;
    this._fePartsSrc = null;
    this.bound.clear();
    for (const f of cat?.fields || []) {
      (this.byPart[f.part] ||= []).push(f);
      this.byId[f.id] = f;
    }
  }

  _buildRecord(meta, uArr, flagArr, bases = null, extra = null) {
    const u = uArr instanceof Float32Array ? uArr : new Float32Array(uArr);
    // PLAY-FIRST-PULL-SMOOTH: the flags (0 to 3) as floats, what the shader reads them as. As bytes, Direct3D builds the
    // field's vertex shader a second time at its first draw, and no frame is drawn for 130 to 170 ms (measured 12-22).
    const flags = flagArr instanceof Uint8Array ? Float32Array.from(flagArr) : new Float32Array(u.length);
    const ncList = extra?.notConverged ?? meta?.not_converged ?? [];
    // GPU-3: the solve's held faces (exporter bc_regions) -> flag 2, faded by uFeHeldDim; a not-converged vertex keeps
    // flag 1 (hatched). A field without bc_regions loads as before (no flag 2). A non-number value -> flag 3 (dark grey).
    const bcList = extra?.bcRegions ?? meta?.bc_regions ?? [];
    for (const bc of bcList) {
      for (const vi of bc.vertices || []) {
        if (vi >= 0 && vi < flags.length && flags[vi] === 0) flags[vi] = 2;
      }
    }
    for (const nc of ncList) {
      for (const vi of nc.vertices || []) {
        if (vi >= 0 && vi < flags.length) flags[vi] = 1;
      }
    }
    if (extra?.split) { // a new vertex is flagged where both its parents are
      const { n0, pairs } = extra.split;
      for (let j = 0; j < pairs.length; j += 2) if (flags[pairs[j]] === flags[pairs[j + 1]]) flags[n0 + j / 2] = flags[pairs[j]];
    }
    for (let v = 0; v < u.length; v++) {
      if (!Number.isFinite(u[v])) {
        flags[v] = 3;
        u[v] = 0;
      }
    }
    return {
      meta,
      u,
      flags,
      attrU: new THREE.BufferAttribute(u, 1),
      attrFlag: new THREE.BufferAttribute(flags, 1),
      hist: buildHist(u, flags),
      bases,
      notConverged: ncList,
      bcRegions: bcList,
      isDmesh: !!extra?.isDmesh,
      level: extra?.level || null,
      dmeshKey: extra?.dmeshKey || null,
      dmeshGeom: extra?.dmeshGeom || null,
      moving: extra?.moving || null, // GPU-MOVE: shared textures + feRow + outline lines (buildMoving), or null
    };
  }

  addField(summary, meta, u, flags, bases = null, opts = null) {
    if (!summary) return null;
    if (!this.catalog) this.catalog = { fields: [] };
    if (!Array.isArray(this.catalog.fields)) this.catalog.fields = [];
    if (!this.byId[summary.id]) {
      this.catalog.fields.push(summary);
    }
    this.byId[summary.id] = summary;
    const list = (this.byPart[summary.part] ||= []);
    const idx = list.findIndex((f) => f.id === summary.id);
    if (idx >= 0) list[idx] = summary;
    else list.push(summary);
    this.feParts = null;
    this._fePartsSrc = null;
    this.bound.delete(summary.part);
    const rec = this._buildRecord(meta, u, flags, bases, opts);
    this.data.set(summary.id, rec);
    if (rec.isDmesh && rec.level) {
      this._dmeshData.set(`${summary.id}|${rec.level}`, rec);
    }
    return rec;
  }

  async loadScales(req = {}, block = null) {
    if (block && block.format === "px2.fe_scales") {
      this.scaleReqKey = null;
      this.scales = expandScales(block);
      this.onReady();
      return this.scales;
    }
    if (!req?.build) return null;
    const body = {
      build: req.build,
      bolt_gr: req.dry_fire ? null : req.bolt_gr,
      dry_fire: !!req.dry_fire,
      ea_kN: req.ea_kN,
      n: req.n ?? 241,
      ringdown: !!req.ringdown,
      smooth: !!req.smooth,
      include_samples: true,
    };
    const key = JSON.stringify(body);
    this.scaleReqKey = key;
    try {
      const r = await fetch("/api/fe_fields/scale", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!r.ok) return null;
      const sc = await r.json();
      if (this.scaleReqKey === key) {
        this.scales = sc;
        this.onReady();
      }
      return sc;
    } catch (_) {
      return null;
    }
  }

  targetGroup(payload, sampleIdx) {
    if (payload?.shot?.mode === "dry_fire") return "dry_fire";
    const ph = payload?.samples?.[sampleIdx]?.phase;
    if (ph === "launch" || ph === "after_shot") return "shot_peak";
    return "latched";
  }

  // TWIN-GAB5: true when this limb's field at this sample is chosen and scaled by its own limb strain (limb_load.js)
  limbFollows(node, payload, sampleIdx) {
    if (this.scaleMode !== "live" || (this.caseOverride && this.caseOverride !== "auto")) return false;
    return !!limbFieldAt(this.byPart[node], payload, sampleIdx);
  }

  pickSummary(node, payload, sampleIdx) {
    const list = this.byPart[node];
    if (!list || !list.length) return null;
    if (this.caseOverride && this.caseOverride !== "auto") {
      const exact = list.find((f) => f.case_id === this.caseOverride || f.load_case === this.caseOverride || f.id === this.caseOverride);
      if (exact) return exact;
      const grp = list.find((f) => f.case_group === this.caseOverride);
      if (grp) return grp;
    }
    // TWIN-GAB5: a limb shows the solved state nearest to the sample's own limb strain (limb_load.js)
    const lf = this.scaleMode === "live" ? limbFieldAt(list, payload, sampleIdx) : null;
    if (lf?.field) return lf.field;
    const want = this.targetGroup(payload, sampleIdx);
    // TWIN-FE-TIME: a superposed field (riser, rear limb holders: bending pair + butt push from two solves) is exact at
    // every load state of its channels, so it beats a single-load field (whose ratio drifts off its state) in every
    // phase of a normal shot; a dry fire keeps its own rule below
    if (want !== "dry_fire" && this.scaleMode === "live") {
      const sup = list.find((f) => f.scaling?.mode === "superposition" && !f.stale);
      if (sup) return sup;
    }
    if (want === "dry_fire" && this.scaleMode === "live") {
      // TWIN-DRYFIRE: the dry-fire fields were shown for the whole cycle at their baked peak. Now: loading phases (the
      // same loads as a normal shot) use the latched field; launch / after-shot use the dry-fire field when it scales
      // with the load, else the linear shot field while it is valid, and the baked elastic-plastic dry-fire field only
      // at the samples where the linear field passes yield.
      const ph = payload?.samples?.[sampleIdx]?.phase;
      const D = list.find((f) => f.case_group === "dry_fire");
      const Sh = list.find((f) => f.case_group === "shot_peak");
      // Gabriel 12-20 ("during play, moving load doesn't show on the plates"): Play with no bolt loaded is a dry fire, and
      // this branch took the first latched field (OutPlateV2: FE-COCK's fixed rear-stop field) over the moving-load one;
      // the FE-MOVE3 rule below (a moving field beats a fixed one of its group) holds here too
      const L = list.find((f) => f.case_group === "latched" && f.scaling?.mode === "moving") || list.find((f) => f.case_group === "latched");
      if (ph !== "launch" && ph !== "after_shot") return L || Sh || D || list[0];
      if (!D) return Sh || L || list[0];
      const plastic = (D.governing_peak?.twin_u ?? 0) > (D.scaling?.valid_u_max ?? 1.0);
      if (D.scales_linearly !== false && D.scaling?.mode !== "none" || !plastic) return D;
      if (Sh && Sh.scales_linearly !== false && Sh.scaling?.mode === "linear" && this.scaleFor(Sh, sampleIdx).status !== "past_yield") return Sh;
      return D;
    }
    const order = want === "dry_fire" ? ["dry_fire", "shot_peak", "latched"] : want === "shot_peak" ? ["shot_peak", "latched"] : ["latched", "shot_peak"];
    for (const g of order) {
      // FE-MOVE3: a moving-load field (stress following the pins over the cycle) beats a fixed one of the same group on
      // the same part (OutPlateV2: FE-COCK's rear-stop field stays registered, selectable by load case). In baked mode it
      // shows its own reference load (FE-COCK's rear stop on the 12-12 shape) on the same display mesh as in live mode.
      const hit = list.find((f) => f.case_group === g && f.scaling?.mode === "moving") ||
        list.find((f) => f.case_group === g);
      if (hit) return hit;
    }
    return list[0];
  }

  // one file's bytes, null when the request failed; in Play a worker downloads it (load_bytes.js)
  _file(url, opts) {
    const own = () => fetch(url, opts).then((r) => (r.ok ? r.arrayBuffer() : null));
    if (!this.live) return own();
    return loadBytes([{ url, headers: opts?.headers }], null, null, () => own().then((b) => ({ buffer: b, bytes: b?.byteLength || 0 }))).then((r) => r.buffer);
  }

  ensureDmeshGeometry(part, dm, level) {
    const key = `${part}|${dm.key}|${level}`;
    if (this.dmeshGeoms.has(key)) return Promise.resolve(this.dmeshGeoms.get(key));
    if (this.dmeshLoading.has(key)) return this.dmeshLoading.get(key);
    const nVerts = level === "lite" ? dm.n_lite : dm.n_full;
    const nTris = level === "lite" ? dm.n_tri_lite : dm.n_tri_full;
    const idxUrl = level === "lite" ? dm.urls.lite : dm.urls.full;
    const isU32 = (level === "lite" ? dm.index_dtype_lite : dm.index_dtype_full) === "u32";
    const posOpts = level === "lite" ? { headers: { Range: `bytes=0-${12 * nVerts - 1}` } } : undefined;
    const p = Promise.all([
      this._file(dm.urls.pos, posOpts),
      this._file(idxUrl),
    ])
      .then(async ([posBuf, idxBuf]) => {
        if (!posBuf || !idxBuf) return null;
        if (posBuf.byteLength < nVerts * 12) return null;
        const elemBytes = isU32 ? 4 : 2;
        if (idxBuf.byteLength < nTris * 3 * elemBytes) return null;
        const pos = new Float32Array(posBuf, 0, nVerts * 3);
        const fileIdx = isU32 ? new Uint32Array(idxBuf, 0, nTris * 3) : new Uint16Array(idxBuf, 0, nTris * 3);
        // TWIN-SPEED: the same triangles in vertex-cache order (2.78 -> 0.61 vertex shadings per triangle, the FE
        // frame's extra cost over the materials view from 10 to 1.5 ms in SwiftShader, 12-17); the picture is unchanged
        // FE-VIEW-SPEED: on the desktop PC this order alone costs time in SwiftShader (step ratio 1.157 with it, 1.07
        // without, 12-31); sortFaces spreads it in blocks, which keeps the reuse and takes that cost away
        // FE-VIEW-SPEED: then the flat faces first and last, so the one that points away can be left out (feSkipFace)
        const make = (idxArr, faces) => {
          const geom = new THREE.BufferGeometry();
          geom.setAttribute("position", new THREE.BufferAttribute(pos, 3));
          geom.setIndex(new THREE.BufferAttribute(idxArr, 1));
          geom.computeBoundingSphere();
          geom.userData.feFaces = faces;
          const rec = { geometry: geom, nVerts, nTris, key: dm.key, level };
          this.dmeshGeoms.set(key, rec);
          return rec;
        };
        if (this.live) { // Play: a lever may be moving
          const cut = await slices.run(tipsifySteps(fileIdx, nVerts));
          return make(cut, await slices.run(sortFacesSteps(cut, pos)));
        }
        const idxArr = tipsify(fileIdx, nVerts);
        return make(idxArr, sortFaces(idxArr, pos));
      })
      .catch(() => null)
      .finally(() => this.dmeshLoading.delete(key));
    this.dmeshLoading.set(key, p);
    return p;
  }

  _schedulePrefetch() {
    if (this._prefetchScheduled || !this._feActive || this.priorityLoading.size > 0 || !this.feParts) return;
    this._prefetchScheduled = true;
    const run = () => {
      this._prefetchScheduled = false;
      if (!this._feActive || this.priorityLoading.size > 0 || !this.feParts) return;
      const lvl = this.detailLevel();
      for (const p of this.feParts) {
        if (this.isDeformedPart(p)) continue;
        for (const sum of this.byPart[p.node] || []) {
          if (sum.stale) continue;
          if (sum.display_mesh) {
            const ck = `${sum.id}|${lvl}`;
            if (!this._dmeshData.has(ck) && !this.loading.has(ck)) {
              this.ensureFieldData(sum, { level: lvl, priority: false });
              return;
            }
          } else if (!this.data.has(sum.id) && !this.loading.has(sum.id)) {
            this.ensureFieldData(sum, { priority: false });
            return;
          }
        }
      }
    };
    if (typeof requestIdleCallback === "function") requestIdleCallback(run, { timeout: 250 });
    else setTimeout(run, 150);
  }

  // LIMB-GREY (Gabriel 12-20, limbs without their field "still loading or fully bugged?"): a field fetch that failed
  // (server busy baking, a dropped request) was only asked again by the next repaint, so a still view (Play, a paused
  // sample) kept the part without its field for good. Now a failed load repaints itself a few seconds later (which asks
  // again), up to 6 times per field.
  _retryLater(key, summary) {
    this._retries ||= new Map();
    const n = (this._retries.get(key) || 0) + 1;
    if (n > 6) return;
    this._retries.set(key, n);
    setTimeout(() => { if (this._feActive && this._state[summary.part]?.kind === "loading") this.onReady(); }, 1500 * n);
  }

  ensureFieldData(summary, { level = null, priority = true } = {}) {
    if (!summary) return null;
    if (summary.display_mesh) {
      const dm = summary.display_mesh;
      const lvl = level || this.detailLevel();
      const ck = `${summary.id}|${lvl}`;
      if (this._dmeshData.has(ck)) {
        const rec = this._dmeshData.get(ck);
        if (lvl === this.detailLevel()) this.data.set(summary.id, rec);
        return Promise.resolve(rec);
      }
      if (this.loading.has(ck)) return this._pending.get(ck) || null;
      this.loading.add(ck);
      if (priority) this.priorityLoading.add(ck);
      const nVerts = lvl === "lite" ? dm.n_lite : dm.n_full;
      const uOpts = lvl === "lite" ? { headers: { Range: `bytes=0-${2 * nVerts - 1}` } } : undefined;
      const pr = Promise.all([
        this.ensureDmeshGeometry(summary.part, dm, lvl),
        fetch(summary.urls.meta).then((r) => (r.ok ? r.json() : null)),
        this._file(dm.urls.u, uOpts),
      ])
        .then(async ([geomRec, meta, uBuf]) => {
          if (!geomRec || !meta || !uBuf || uBuf.byteLength < nVerts * 2) return null;
          await slices.turn(); // one field lands per frame
          const u = decodeFloat16(uBuf, nVerts);
          await slices.turn();
          const flags = new Uint8Array(nVerts);
          const ncList = meta?.dmesh_not_converged ?? dm.not_converged ?? [];
          const rec = this._buildRecord(meta, u, flags, null, {
            isDmesh: true,
            level: lvl,
            dmeshKey: dm.key,
            dmeshGeom: geomRec.geometry,
            notConverged: ncList,
            bcRegions: meta?.dmesh_bc_regions ?? [],
          });
          await this._compiled(summary, rec, 1);
          this._dmeshData.set(ck, rec);
          this._attachBasis(summary, rec, dm.urls.basis, nVerts, lvl);
          // GPU-MOVE: the baked field shows at once; the moving lines (lite 10.6 MB, full 42.3 MB) attach when they
          // arrive, and the next paint draws the loaded samples in mode 3.
          this._attachMoving(summary, rec, lvl, nVerts);
          if (lvl === this.detailLevel()) this.data.set(summary.id, rec);
          if (priority || this._state[summary.part]?.summary?.id === summary.id) this.onReady();
          return rec;
        })
        .catch(() => null)
        .finally(() => {
          this.loading.delete(ck);
          this._pending.delete(ck);
          if (priority) this.priorityLoading.delete(ck);
          if (!this._dmeshData.has(ck)) this._retryLater(ck, summary);
          if (this._feActive && this.priorityLoading.size === 0) this._schedulePrefetch();
        });
      this._pending.set(ck, pr);
      return pr;
    }

    if (this.data.has(summary.id)) return null;
    if (this.loading.has(summary.id)) return this._pending.get(summary.id) || null;
    this.loading.add(summary.id);
    if (priority) this.priorityLoading.add(summary.id);
    const pr = Promise.all([
      fetch(summary.urls.meta).then((r) => (r.ok ? r.json() : null)),
      this._file(summary.urls.u),
    ])
      .then(async ([meta, buf]) => {
        if (!meta || !buf) return null;
        await slices.turn();
        const split = this.twinGeoms.get(summary.part)?.userData.limbSplit || null;
        const u = splitField(decodeFloat16(buf), split);
        await slices.turn();
        const flags = new Uint8Array(u.length);
        const rec = this._buildRecord(meta, u, flags, null, { isDmesh: false, split });
        await this._compiled(summary, rec, 1);
        this.data.set(summary.id, rec);
        this._attachBasis(summary, rec, summary.urls?.basis, u.length, "twin");
        if (priority || this._state[summary.part]?.summary?.id === summary.id) this.onReady();
        return rec;
      })
      .catch(() => null)
      .finally(() => {
        this.loading.delete(summary.id);
        this._pending.delete(summary.id);
        if (priority) this.priorityLoading.delete(summary.id);
        if (!this.data.has(summary.id)) this._retryLater(summary.id, summary);
        if (this._feActive && this.priorityLoading.size === 0) this._schedulePrefetch();
      });
    this._pending.set(summary.id, pr);
    return pr;
  }

  // PLAY-CONTACT-FREEZE: going from full to lite detail (Play's automatic lite on a slow PC does), the browser answers some
  // of the Range requests short from its cached full file (measured 12-22: 19561 of 59364 bytes, whole when asked
  // again); such a field kept its reference picture for good. Asked again as _retryLater does, up to 6 times.
  _attachMoving(summary, rec, lvl, nVerts, tries = 0) {
    const wanted = summary?.scaling?.mode === "moving" && !!summary.moving_urls;
    rec.movingPending = wanted; // TOY-FE-SHOT: paint() in Play waits for it
    const giveUp = () => { // the reference picture, as before
      rec.movingPending = false;
      if (wanted && this._state[summary.part]?.summary?.id === summary.id) this.onReady();
    };
    this._movingRec(summary, lvl, nVerts).then(async (mv) => {
      if (mv) {
        const R = typeof window !== "undefined" ? window.PX2V?.S?.looks?.renderer : null;
        if (this._feActive && !mv.uploaded && R?.initTexture) { // else paint() uploads it when it is first shown
          mv.upload ||= slices.run(uploadMovingSteps(R, mv), LIVE_RANK); // a plate and its mirror share the record
          await mv.upload.catch(() => null);
        }
        await this._compiled(summary, rec, 3, LIVE_RANK);
        rec.moving = mv;
        rec.movingPending = false;
        if (this._state[summary.part]?.summary?.id === summary.id) this.onReady();
      } else if (tries < 6 && wanted) {
        setTimeout(() => this._attachMoving(summary, rec, lvl, nVerts, tries + 1), 1500 * (tries + 1));
      } else giveUp();
    }).catch(giveUp);
  }

  // GPU-MOVE: a moving field's three files at this level (lite: the prefixes, by Range), built once per file set
  // and level, so a plate and its mirror (same URLs) share one texture pair and one feRow attribute.
  _movingRec(summary, lvl, nVerts) {
    const ax = summary?.scaling?.axis, urls = summary?.moving_urls, invAllow = summary?.moving_inv_allow;
    if (summary?.scaling?.mode !== "moving" || !ax || !urls?.coarse || !urls?.fine || !urls?.row || typeof invAllow !== "number") return Promise.resolve(null);
    const n = lvl === "lite" ? ax.n_lite : ax.n_vertices, rows = lvl === "lite" ? ax.n_rows_lite : ax.n_rows;
    if (n !== nVerts || (ax.max_windows || 1) > FE_MV_WMAX) return Promise.resolve(null);
    const key = `${mvSetKey(urls)}|${lvl}`;
    if (this.mvCache.has(key)) return this.mvCache.get(key);
    const cB = 8 * 2 * ax.n_coarse * n, fB = 8 * 2 * ax.window * rows, rB = 4 * n;
    const opts = (len) => (lvl === "lite" ? { headers: { Range: `bytes=0-${len - 1}` } } : undefined);
    // FE-MOVE2: a fine texture over 45 MB comes as two files (rows split once; the lite prefix lies in the first,
    // checked at export), so full detail reads both and joins them; lite reads its Range prefix of the first.
    // LIMB-TWIN: a coarse texture over 45 MB likewise comes as coarse + coarse2 (split on a vertex; lite prefix in the first).
    // The bodies go straight into the texture's own data (load_bytes_worker.js in Play, else readInto).
    const read = async (u1, u2, len, texels) => {
      const size = movingTexels(texels) * 2, us = len <= 0 ? [] : u2 && lvl !== "lite" ? [u1, u2] : [u1];
      const own = async () => {
        const buffer = new ArrayBuffer(size);
        return { buffer, bytes: await readInto(new Uint8Array(buffer, 0, len), us.map((u) => fetch(u, opts(len)))) };
      };
      const { buffer, bytes } = await (this.live && us.length ? loadBytes(us.map((url) => ({ url, headers: opts(len)?.headers })), size, len, own) : own());
      return buffer && bytes >= len ? { data: new Uint16Array(buffer), bytes } : null;
    };
    const p = Promise.all([read(urls.coarse, urls.coarse2, cB, n * 2 * ax.n_coarse), read(urls.fine, urls.fine2, fB, Math.max(1, rows) * 2 * ax.window),
      this._file(urls.row, opts(rB))])
      .then(([c, f, r]) => {
        if (!c || !f || !r || r.byteLength < rB) return null;
        return slices.run(buildMovingSteps({ meta: { ...ax, n_vertices: n, n_rows: rows }, coarse: c.data, fine: f.data, row: new Float32Array(r, 0, n), invAllow,
          bytes: { coarse: c.bytes, fine: f.bytes, row: r.byteLength } }), LIVE_RANK);
      })
      .catch(() => null);
    this.mvCache.set(key, p);
    p.then((rec) => { if (!rec) this.mvCache.delete(key); });
    return p;
  }

  // GPU-2: a multi-load field's basis tensors at this level (lite: the prefix of each file, by Range), packed once
  // into one texture from the raw half-float bits; keeps the tensors of up to 256 evenly spaced vertices (probes).
  _basisRec(summary, urls, nVerts, lvl) {
    const invAllow = summary?.superposition_inv_allow;
    if (summary?.scaling?.mode !== "superposition" || !Array.isArray(urls) || !urls.length || typeof invAllow !== "number") return Promise.resolve(null);
    const K = urls.length;
    if (K > FE_KMAX || K !== (summary.scaling.basis || []).length) return Promise.resolve(null);
    const key = `${urls.join("|")}|${lvl}|${nVerts}`;
    this.basisCache ||= new Map();
    if (this.basisCache.has(key)) return this.basisCache.get(key);
    const len = 12 * nVerts;
    const opts = lvl === "lite" ? { headers: { Range: `bytes=0-${len - 1}` } } : undefined;
    const p = Promise.all(urls.map((u) => this._file(u, opts)))
      .then(async (bufs) => {
        if (bufs.some((b) => !b || b.byteLength < len)) return null;
        const raws = bufs.map((b) => new Uint16Array(b, 0, 6 * nVerts));
        const bt = await slices.run(basisTextureSteps(raws, nVerts), LIVE_RANK);
        const nP = Math.min(256, nVerts), idx = new Uint32Array(nP), probe = new Float32Array(nP * K * 6);
        for (let i = 0; i < nP; i++) {
          const v = Math.floor((i * nVerts) / nP); idx[i] = v;
          for (let k = 0; k < K; k++) for (let c = 0; c < 6; c++) probe[(i * K + k) * 6 + c] = THREE.DataUtils.fromHalfFloat(raws[k][6 * v + c]);
        }
        return { ...bt, invAllow, n: nVerts, level: lvl, probe: { idx, s: probe }, bytes: bufs.reduce((a, b) => a + b.byteLength, 0), uploaded: false };
      })
      .catch(() => null);
    this.basisCache.set(key, p);
    p.then((rec) => { if (!rec) this.basisCache.delete(key); });
    return p;
  }

  // TOY-FE-SHOT: a failed or short answer is asked again as _attachMoving does, up to 6 times (before: never, and the part
  // kept its reference load for good)
  _attachBasis(summary, rec, urls, nVerts, lvl, tries = 0) {
    if (summary?.scaling?.mode !== "superposition") return;
    rec.basisPending = true; // TOY-FE-SHOT: paint() in Play waits for it
    const landed = (b) => {
      rec.basisPending = false;
      if (b) rec.basis = b;
      if (this._state[summary.part]?.summary?.id === summary.id) this.onReady();
    };
    this._basisRec(summary, urls, nVerts, lvl).then(async (b) => {
      if (!b) {
        const K = Array.isArray(urls) ? urls.length : 0;
        if (tries < 6 && K && K <= FE_KMAX && K === (summary.scaling.basis || []).length && typeof summary.superposition_inv_allow === "number") {
          setTimeout(() => this._attachBasis(summary, rec, urls, nVerts, lvl, tries + 1), 1500 * (tries + 1));
        } else landed(null); // failed: the reference picture, and the panel says so
        return;
      }
      const R = typeof window !== "undefined" ? window.PX2V?.S?.looks?.renderer : null;
      if (this._feActive && !b.uploaded && R?.initTexture) { // else paint() uploads it when it is first shown
        b.upload ||= slices.run(uploadTextureSteps(R, b.tex), LIVE_RANK).then(() => (b.uploaded = true));
        await b.upload.catch(() => null);
      }
      await this._compiled(summary, rec, 2, LIVE_RANK);
      landed(b);
    }).catch(() => landed(null));
  }

  // TOY-FE: Play's live entry hook (null gives the timeline's payload and scales back)
  setLive(live) {
    this.live = live || null;
  }

  // TOY-FE: the field record a part shows now (Play's live peaks read its probes); null until loaded
  shownData(sum) {
    if (!sum) return null;
    if (sum.display_mesh) return this._dmeshData.get(`${sum.id}|${this.detailLevel()}`) || this.data.get(sum.id) || null;
    return this.data.get(sum.id) || null;
  }

  // LATCH-FILL: the field's scale at a latch-phase sample with no data, blended between the nearest samples with data
  // before and after the gap (by sample position); null outside the latch phase or without data on both sides.
  latchFill(summary, payload, i) {
    const S = payload?.samples;
    if (!S || S[i]?.phase !== "latch" || this.scaleMode !== "live") return null;
    const ok = (j) => { const e = this.scaleFor(summary, j); return e && !e.no_data && e.status !== "no_data" && typeof e.scale === "number" ? e : null; };
    let a = null, b = null, ia = -1, ib = -1;
    for (let j = i - 1; j >= Math.max(0, i - 120); j--) if ((a = ok(j))) { ia = j; break; }
    for (let j = i + 1; j < Math.min(S.length, i + 120); j++) if ((b = ok(j))) { ib = j; break; }
    if (!a || !b) return null;
    const t = (i - ia) / (ib - ia);
    const mix = (x, y) => (typeof x === "number" && typeof y === "number" ? x + (y - x) * t : t < 0.5 ? x : y);
    const near = t < 0.5 ? a : b;
    const w = Array.isArray(a.weights) && Array.isArray(b.weights) && a.weights.length === b.weights.length ? a.weights.map((x, k) => mix(x, b.weights[k])) : near.weights;
    return { ...near, scale: mix(a.scale, b.scale), weights: w, u_peak_live: mix(a.u_peak_live, b.u_peak_live), no_data: false,
      status: "interpolated", interpolated: true,
      reason: `interpolated (latching): no sim load here, blended between samples ${ia + 1} and ${ib + 1} (display fill, Gabriel 12-20)` };
  }

  scaleFor(summary, sampleIdx) {
    if (this.live) sampleIdx = 0; // TOY-FE: Play's one live sample
    if (this.scaleMode === "baked") {
      const ref = summary?.scaling?.ref_load_N ?? null;
      return {
        scale: 1.0,
        live_load_N: ref,
        ref_load_N: ref,
        u_peak_live: summary?.governing_peak?.twin_u ?? null,
        status: "exact",
        reason: "baked reference (1.0x, scaling off)",
      };
    }
    const entry = (this.live ? this.live.scales : this.scales)?.fields?.[summary.id];
    const s = typeof sampleIdx === "number" ? entry?.samples?.[sampleIdx] : null;
    if (s) return s;
    if (entry?.peak) return entry.peak;
    return {
      scale: 1.0,
      live_load_N: null,
      ref_load_N: summary?.scaling?.ref_load_N ?? null,
      u_peak_live: summary?.governing_peak?.twin_u ?? null,
      status: summary?.scales_linearly === false || summary?.scaling?.mode === "none" ? "not_scalable" : "exact",
      reason: summary?.scales_linearly === false || summary?.scaling?.mode === "none"
        ? `baked at ${summary?.scaling?.ref_load_N ?? "reference"} N (nonlinear — not scaled)`
        : "at reference load",
    };
  }

  // Paint every CAD part that has a field for the shown case; parts without one keep their existing colour.
  // One FE material (look, mode, flat): the parts' and LIMB-ROOT-TWIN's overlay share this code, so the same key
  // gives the same shader program (no extra program when the limb root / tip fields are on).
  _newMat(look, mode, flat) {
    const base = new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 0.15, roughness: 0.55, envMapIntensity: 0.45, side: THREE.DoubleSide, flatShading: !!flat });
    base.userData = { look, feStress: true, flatShading: !!flat };
    base.toneMapped = !this.legendTrue;
    if (this.legendTrue) setFeDefine(base, "FE_TRUE", true);
    if (this.edgeAA && !feCheckPage()) setFeDefine(base, "FE_EDGE", true);
    return patchFe(base, mode, !!flat); // PROF-CLEAN: display meshes share one program for the baked and moving modes
  }

  // LIMB-ROOT-TWIN: a baked-mode (1) FE material for the limb root / tip overlay in this look, with the shading
  // (flat or smooth) of a mode-1 material the parts already use in it, so its program is one the scene has; its
  // uniforms follow the parts' (bands, edge, legend-true, held fade) and uFeScale stays 1 (the overlay's feU is the
  // LIMB-ROOT state's |strain| / display allowable).
  overlayMaterial(look, tag = "") {
    let flat = 0;
    let have = false;
    for (const k of this.mats.keys()) {
      const f = k.split("|");
      if (f[1] === look && f[2] === "1") { flat = +f[3]; have = true; if (flat === 0) break; }
    }
    const key = `overlay|${look}|1|${flat}${tag ? `|${tag}` : ""}`; // the GPU-3 setters above keep its defines with the parts'
    let m = this.mats.get(key);
    if (!m) {
      m = this._newMat(look, 1, flat);
      m.userData.overlay = true;
      m.polygonOffset = true; // drawn just over the limb face (polygonOffset is a render state, not a program key)
      m.polygonOffsetFactor = -2;
      m.polygonOffsetUnits = -4;
      this.mats.set(key, m);
    }
    const U = m.userData.fe;
    U.uFeBands.value = feBands();
    U.uFeOver.value.set(this.colourMode === "weak" ? WEAK_TOP : FE_OVER_LIMIT);
    if (!tag) U.uFeScale.value = 1.0; // a limb's own material keeps the scale its sync set (TWIN-GAB5)
    U.uFeHeldDim.value = this.fadeHeld ? FE_HELD_DIM : 0;
    U.uFeEdgeAA.value = this.edgeAA && !feCheckPage() ? 1 : 0;
    U.uFeTrue.value = this.legendTrue ? 1 : 0;
    m.userData.sharesProgram = have;
    return m;
  }

  _partMat(node, look, mode, flat) {
    const key = `${node}|${look}|${mode}|${flat}`;
    let m = this.mats.get(key);
    if (!m) {
      m = this._newMat(look, mode, flat);
      m.onBeforeRender = feCullBefore;
      this.mats.set(key, m);
    }
    return m;
  }

  // PLAY-SMALL-FAULTS (12-23): every shader program the catalogue's fields can need, built when the colours come on. Before,
  // a field loaded ahead while its part showed another one was not compiled (_compiled looks at the shown field), so the
  // risers' two-load field built px2-fe-2 at its first draw, which could be in a shot. One material per kind of field
  // stays in this.mats, so its program is never freed. Again when a switch of the page changes the programs.
  _warm(look) {
    const V = typeof window !== "undefined" ? window.PX2V : null, R = V?.S?.looks?.renderer, scene = V?.S?.looks?.scene, cam = V?.camera;
    if (!R?.compile || !R.properties || !scene || !cam) return;
    const sig = [look, this.legendTrue, this.edgeAA, R.shadowMap?.enabled, scene.environment?.uuid].join("|");
    if (this._warmFor?.parts === this.feParts && this._warmFor.sig === sig) return;
    const now = (this._warmFor = { parts: this.feParts, sig });
    const kinds = new Set(); // "mode|flat"
    for (const p of this.feParts) {
      for (const f of this.byPart[p.node] || []) {
        const flat = f.display_mesh ? 1 : 0, mode = f.scaling?.mode;
        if (f.stale || (flat && this.isDeformedPart(p))) continue;
        kinds.add(`1|${flat}`);
        if (mode === "superposition") kinds.add(`2|${flat}`);
        if (mode === "moving" && !flat) kinds.add(`3|${flat}`); // on a display mesh the program is mode 1's (1m)
      }
    }
    (async () => {
      const geom = new THREE.BufferGeometry();
      geom.setAttribute("position", new THREE.BufferAttribute(new Float32Array(9), 3));
      geom.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(9), 3));
      for (const k of kinds) {
        await slices.turn(LIVE_RANK);
        if (this._warmFor !== now) return;
        const [mode, flat] = k.split("|").map(Number);
        const mesh = new THREE.Mesh(geom, this._partMat("warm", look, mode, flat));
        mesh.receiveShadow = true;
        feCompile(R, mesh, cam, scene);
      }
    })().catch((e) => console.warn(`FE programs not built ahead: ${e?.message || e}`));
  }

  // PLAY-FIRST-PULL-SMOOTH: a field that a part waits for lands when its shader is built: the graphics driver builds it
  // beside the page, while drawing with an unfinished one stopped the page (up to 300 ms, measured 12-22). The material is
  // the one paint() then uses. Resolves in a slice of its own.
  async _compiled(summary, rec, mode, rank = 0) {
    const V = typeof window !== "undefined" ? window.PX2V : null, R = V?.S?.looks?.renderer, scene = V?.S?.looks?.scene, cam = V?.camera;
    const p = this._feActive ? this.feParts?.find((x) => x.node === summary.part) : null;
    if (p && this._look && scene && cam && R?.compile && R.properties && this._state[summary.part]?.summary?.id === summary.id) {
      const m = this._partMat(p.node, this._look, mode, rec.isDmesh ? 1 : 0);
      if (!R.properties.get(m).currentProgram) {
        await slices.turn(rank);
        const mesh = new THREE.Mesh(rec.dmeshGeom || this.twinGeoms.get(p.node) || p.mesh.geometry, m);
        mesh.receiveShadow = p.mesh.receiveShadow;
        feCompile(R, mesh, cam, scene);
        const t0 = performance.now();
        while (R.properties.get(m).currentProgram?.isReady?.() === false && performance.now() - t0 < 10000) await new Promise((ok) => setTimeout(ok, 10));
      }
    }
    await slices.turn(rank);
  }

  // a mesh was found closed after it was painted: its parts skip their back faces from the next draw on
  _culled(geom) {
    for (const p of this.feParts || []) {
      const u = p.mesh.material?.userData;
      if (p.mesh.geometry === geom && u?.feStress && "feCull" in u && !FE_CULL_KEEP.has(p.node)) u.feCull = 1;
    }
  }

  paint(parts, look, selected, sampleIdx, payload) {
    const live = this.live; // TOY-FE: read once, not per part (null outside Play)
    if (live) [sampleIdx, payload] = [0, live.payload]; // TOY-FE: Play's one live sample
    const t0 = performance.now();
    this._state = {};
    this._feActive = true;
    this._look = look;
    if (!this.feParts || this._fePartsSrc !== parts) {
      this.feParts = parts.filter((p) => this.byPart[p.node]?.length);
      this._fePartsSrc = parts;
    }
    this._warm(look);
    const level = this.detailLevel();
    const bands = feBands();
    for (const p of this.feParts) {
      if (!this.twinGeoms.has(p.node)) this.twinGeoms.set(p.node, p.mesh.geometry);
      if (!p.mesh.material?.userData?.feStress && !p.mesh.material?.userData?.feNoField) this.savedMats.set(p.node, p.mesh.material);
      const sum = this.pickSummary(p.node, payload, sampleIdx);
      if (!sum) continue;
      // TWIN-GAB5: a limb that follows its strain moves between its brace / latched / shot fields within the cycle:
      // all of them are asked for with the first one (not each on first show), so none lands in the middle of the cycle
      if (!this._limbAsked.has(p.node) && this.limbFollows(p.node, payload, sampleIdx)) {
        this._limbAsked.add(p.node);
        for (const f of this.byPart[p.node]) if (f.load_case in FE_LIMB_KEY_PCT && !f.stale) this.ensureFieldData(f, { level, priority: true });
      }
      if (sum.stale) {
        this._restorePart(p);
        this._noField(p);
        this._state[p.node] = { kind: "stale", summary: sum, usingDmesh: false, reason: `stale: glb_sha256 mismatch (${sum.mesh_set})` };
        continue;
      }
      if (sum.display_mesh && this.isDeformedPart(p)) {
        this._restorePart(p);
        this._noField(p);
        this._state[p.node] = {
          kind: "refused",
          summary: sum,
          usingDmesh: false,
          reason: "display mesh not used: this part bends in the animation",
        };
        continue;
      }
      let fd = sum.display_mesh ? this._dmeshData.get(`${sum.id}|${level}`) : this.data.get(sum.id);
      if (fd && sum.display_mesh && this.data.get(sum.id) !== fd) this.data.set(sum.id, fd);
      if (!fd) {
        this._restorePart(p);
        this._noField(p);
        this.ensureFieldData(sum, { level, priority: true });
        this._state[p.node] = { kind: "loading", summary: sum, usingDmesh: false };
        continue;
      }
      if (fd.isDmesh && fd.dmeshGeom) {
        if (p.mesh.geometry !== fd.dmeshGeom) {
          p.mesh.geometry = fd.dmeshGeom;
          pickOnTwinGeometry(THREE, p.mesh, this.twinGeoms.get(p.node));
          this.swapped.set(p.node, p);
        }
      } else {
        this._restorePart(p);
      }
      const geom = p.mesh.geometry;
      const nVerts = geom.attributes.position.count;
      if (nVerts !== fd.u.length) {
        this._restorePart(p);
        this._noField(p);
        this._state[p.node] = {
          kind: "stale",
          summary: sum,
          usingDmesh: false,
          reason: `stale: vertex count ${fd.u.length} != mesh ${nVerts}`,
        };
        continue;
      }
      let sc = this.scaleFor(sum, sampleIdx);
      // TWIN-GAB5: the limb's field scaled by its own strain over the state's (uniform only; at a solved state 1.0)
      const lf = this.scaleMode === "live" && (!this.caseOverride || this.caseOverride === "auto") ? limbFieldAt(this.byPart[p.node], payload, sampleIdx) : null;
      if (lf && lf.field === sum) {
        sc = { ...sc, scale: lf.scale, status: "follows_limb_strain", limb_strain_pct: lf.eps, key_strain_pct: lf.key,
          reason: `${sum.load_case} x ${lf.scale.toFixed(3)}: the sample's limb strain ${lf.eps.toFixed(4)} % over the solved state's ${lf.key.toFixed(4)} % (nearest solved state, TWIN-GAB5)` };
      }
      // TWIN-FE-TIME: no valid value at this sample (the sims give no load for this field here): the part keeps its own
      // colour and the panel says why; never the field's baked reference or the last colour
      // LATCH-FILL (Gabriel 12-20 ~19:05: "During the latching phase I don't want the fe colors to go away [...]
      // Interpolation to fill the visual gap is allowed as this is not a critical step effort wise"): inside the latch
      // phase a no-data sample takes this field's scale (and weights / pins) blended between the nearest samples with data
      // before and after the gap, marked "interpolated (latching)". Every other no-data case stays grey.
      if ((sc.no_data === true || sc.status === "no_data") && !live) {
        const fill = this.latchFill(sum, payload, sampleIdx);
        if (fill) sc = fill;
      }
      if ((sc.no_data === true || sc.status === "no_data")) {
        this._restorePart(p);
        this._noField(p);
        this._state[p.node] = { kind: "refused", summary: sum, usingDmesh: false, noData: true, scaleInfo: sc, reason: sc.reason || "no data at this sample" };
        continue;
      }
      // TOY-FE-SHOT: in Play a multi-load field (riser, rear limb holders) waits for its basis tensors, and a moving field
      // with live pins (mid and outer plates) for its moving lines, like any field that is still loading. Before, they
      // showed their reference load meanwhile: for seconds of the first pull or of a shot fired soon after the page
      // opened (measured 12-22), once that data was loaded in slices. A failed load still shows the reference, said so.
      const waits = (fd.basisPending && Array.isArray(sc.weights) && sc.status !== "not_scalable")
        || (fd.movingPending && sc.pins?.length > 0 && sc.pins.length <= FE_MV_PINS);
      if (live && waits && this.scaleMode === "live") {
        this._restorePart(p);
        this._noField(p);
        this._state[p.node] = { kind: "loading", summary: sum, usingDmesh: false };
        continue;
      }
      // TWIN-GAB4: a display-only allowable (limbs: strain / 0.78 %, Gabriel 12-10) is the server's factor
      // allowable / display allowable on the shown u; the field's allowable_MPa and every check keep 0.77 %
      const dispF = typeof sum.u_display_factor === "number" && sum.u_display_factor > 0 ? sum.u_display_factor : 1.0;
      const rawScale = typeof sc.scale === "number" && Number.isFinite(sc.scale) ? sc.scale : 1.0;
      const scale = rawScale * dispF;

      // GPU-MOVE: the sample's pins (server) -> mode 3 on the moving lines; no pins (no_load) -> the baked field, mode 1.
      const mv = fd.moving && sum.scaling?.mode === "moving" && this.scaleMode === "live" ? fd.moving : null;
      const pins = mv && Array.isArray(sc.pins) && sc.pins.length > 0 && sc.pins.length <= FE_MV_PINS ? sc.pins : null;
      // GPU-2: a multi-load field in live mode draws the weighted basis tensors (mode 2) with the server's weights;
      // until its basis is loaded (or for a field without tensors) it shows its baked load in mode 1 at 1.0x.
      const sup = sum.scaling?.mode === "superposition";
      const bs = sup && this.scaleMode === "live" && fd.basis && fd.basis.n === fd.u.length && Array.isArray(sc.weights)
        && sc.weights.length === fd.basis.K ? fd.basis : null;
      const mode = pins ? 3 : bs ? 2 : 1;
      const flat = fd.isDmesh ? 1 : 0;
      const cull = FE_CULL_BACK && !FE_CULL_KEEP.has(p.node) && feClosed(geom, () => this._culled(geom)) ? 1 : 0;
      const m = this._partMat(p.node, look, mode, flat);
      m.userData.feCull = cull;
      const b = this.bound.get(p.node);
      if (!b || b.fieldId !== sum.id || b.geometry !== geom || b.moving !== fd.moving) {
        geom.setAttribute("feU", fd.attrU);
        geom.setAttribute("feFlag", fd.attrFlag);
        if (mv) geom.setAttribute("feRow", mv.attrRow);
        else if (geom.attributes.feRow) geom.deleteAttribute("feRow");
        this.bound.set(p.node, { fieldId: sum.id, geometry: geom, moving: fd.moving });
        // PLAY-FIRST-PULL-SMOOTH: three (r170) sends a geometry's new attributes to the card once per frame number, and a
        // frame's shadow pass already counts as the next frame. Without a shadow pass the next frame then draws this part
        // before its field is there and keeps it so (seen 12-22: one limb in the colour of zero). The pass sends them.
        const R = typeof window !== "undefined" ? window.PX2V?.S?.looks?.renderer : null;
        if (R?.shadowMap) R.shadowMap.needsUpdate = true;
      }
      if (mv && !mv.uploaded) {
        // the two textures go to the card when the field is first shown, not on the first sample with a pin load
        const R = typeof window !== "undefined" ? window.PX2V?.S?.looks?.renderer : null;
        if (R?.initTexture) { R.initTexture(mv.tex.coarse.tex); R.initTexture(mv.tex.fine.tex); mv.uploaded = true; }
      }
      if (p.mesh.material !== m) p.mesh.material = m;
      if (bs && !bs.uploaded) {
        // the basis texture goes to the card when the field is first shown, not on a sample step
        const R = typeof window !== "undefined" ? window.PX2V?.S?.looks?.renderer : null;
        if (R?.initTexture) { R.initTexture(bs.tex); bs.uploaded = true; }
      }
      const U = m.userData.fe;
      // TWIN-GAB5 weak point: the part's own cycle maximum is 1.0 (a uniform; mode 2 / 3 through uFeInvAllow below)
      const wm = this.colourMode === "weak" ? this.weakMax(p.node, payload) : null;
      const wk = wm ? (wm.u > 1e-9 ? 1 / wm.u : 0) : 1;
      this._weakK.set(p.node, wk);
      if (wm && wk === 0) { // no load anywhere in the cycle: neutral (its non-FE colour), not a fake 0
        this._restorePart(p);
        if (this.savedMats.has(p.node)) p.mesh.material = this.savedMats.get(p.node);
        this._state[p.node] = { kind: "refused", summary: sum, usingDmesh: false, reason: sc.peak_pending ? "Weak point: this part's peak is being prepared (neutral)" : "Weak point: no load on this part in the shown cycle (neutral)" };
        continue;
      }
      U.uFeOver.value.set(this.colourMode === "weak" ? WEAK_TOP : FE_OVER_LIMIT);
      U.uFeBands.value = bands;
      U.uFeScale.value = (sup ? 1.0 : scale) * wk;
      U.uFeHeldDim.value = this.fadeHeld ? FE_HELD_DIM : 0;
      U.uFeEdgeAA.value = this.edgeAA && !feCheckPage() ? 1 : 0;
      U.uFeTrue.value = this.legendTrue ? 1 : 0;
      if (bs) {
        bindBasis(U, bs);
        U.uFeInvAllow.value *= wk;
        U.uFeW.value.fill(0);
        U.uFeW.value.set(sc.weights);
        // outline contrast: the baked histogram stretched to the server's live peak (no stress computed here)
        const k = typeof sc.u_peak_live === "number" && fd.hist.uMax > 0 ? sc.u_peak_live / fd.hist.uMax : 1.0;
        m.userData.outlineLum = lumFromHist(fd.hist, k, bands);
      } else if (pins) {
        bindMoving(U, mv);
        U.uFeInvAllow.value *= wk;
        setPins(U, pins);
        m.userData.outlineLum = lumFromU(mvU(mv.meta, mv.lines, pins, mv.invAllow), mv.lines.map((L) => L.v), fd.flags, bands);
      } else {
        m.userData.outlineLum = lumFromHist(fd.hist, scale, bands);
      }
      m.userData.fieldId = sum.id;
      if (m.emissive) {
        const isSel = p.node === selected;
        if (m.userData._sel !== isSel) {
          m.userData._sel = isSel;
          m.emissive.setHex(isSel ? 0xff6a00 : 0x000000);
          m.emissiveIntensity = isSel ? 0.45 : 0;
        }
      }

      const uBaked = fd.meta.governing_peak?.twin_u ?? null;
      const uLive = sc.peak_pending ? null // PLAY-CONTACT-FREEZE: no number yet, never the reference one
        : pins || bs ? (typeof sc.u_peak_live === "number" ? sc.u_peak_live : null)
        : sup ? uBaked
        : typeof uBaked === "number" ? Number((uBaked * scale).toFixed(4)) : null;
      const scInfo = sup && !bs && this.scaleMode === "live" && sc.status !== "no_load" && sc.status !== "not_scalable"
        ? { ...sc, scale: 1.0, u_peak_live: uBaked, status: "not_scalable", reason: "multi-load field: basis tensors not loaded, shown at its baked load" }
        : sc;
      this._state[p.node] = {
        kind: "fe",
        id: sum.id,
        summary: sum,
        meta: fd.meta,
        scaleInfo: scInfo,
        scale: sup ? 1.0 : rawScale, // the load scale (MPa); uLive carries the display factor too
        displayFactor: dispF,
        weights: bs ? sc.weights.slice() : null,
        uBaked,
        uLive,
        usingDmesh: !!fd.isDmesh,
        detailLevel: fd.isDmesh ? fd.level : null,
        dmeshKey: fd.dmeshKey || null,
        moving: !!pins,
        feMode: mode,
        weak: wm ? { max_u: wm.u, at_sample: wm.sample, at: wm.at, case: wm.field, factor: wk } : null, // TWIN-GAB5
        ...(live?.stateExtra ? live.stateExtra(sum) : null), // TOY-FE: Play's extra per-part entries (toy/mode.js; opaque here)
        notConverged: fd.notConverged || fd.meta.not_converged || [],
        bcRegions: (fd.bcRegions || []).filter((b) => (b.vertices || []).length > 0),
      };
    }
    if (this.priorityLoading.size === 0) this._schedulePrefetch();
    this.lastPaintMs = performance.now() - t0;
  }

  // All distinct cases discovered for the case selector dropdown.
  caseOptions() {
    const seen = new Map();
    for (const f of this.catalog?.fields || []) {
      if (!seen.has(f.case_id)) seen.set(f.case_id, f);
    }
    return [...seen.values()];
  }

  activeEntry(sampleIdx, payload) {
    if (this.live) [sampleIdx, payload] = [0, this.live.payload]; // TOY-FE
    const vals = Object.values(this.state);
    const fe = vals.find((x) => x.kind === "fe") || vals.find((x) => x.kind === "stale") || vals.find((x) => x.kind === "refused") || null;
    if (fe) return fe;
    const first = this.catalog?.fields?.[0] || null;
    if (!first) return null;
    return {
      kind: first.stale ? "stale" : "pending",
      summary: first,
      scaleInfo: this.scaleFor(first, sampleIdx),
      uBaked: first.governing_peak?.twin_u ?? null,
      uLive: first.governing_peak?.twin_u ?? null,
    };
  }

  // Case / scaling override. Gabriel 12-09 (DESIGN_LOCK §2): never over the 3D view, so it lives
  // collapsed in the drawer legend (legendHtml); the view contour shows it only with ?fedebug=1.
  // Collapsed while the defaults (auto case, live scaling) hold; open when an override is active.
  _controlsHtml() {
    const opts = this.caseOptions();
    const caseOpts = `<option value="auto" ${this.caseOverride === "auto" ? "selected" : ""}>Auto (phase)</option>` +
      opts.map((f) => `<option value="${esc(f.case_id)}" ${this.caseOverride === f.case_id ? "selected" : ""}>${esc(f.load_case)}</option>`).join("");
    const open = (this.caseOverride && this.caseOverride !== "auto") || this.scaleMode !== "live";
    return `<details class="fe-ctrl-box"${open ? " open" : ""}><summary class="muted">FE case / scaling</summary><div class="fe-ctrl">` +
      `<label>Case <select class="fe-case-select" aria-label="FE case">${caseOpts}</select></label>` +
      ` <label>Scaling <select class="fe-scale-mode" aria-label="FE scaling">` +
      `<option value="live" ${this.scaleMode === "live" ? "selected" : ""}>Live</option>` +
      `<option value="baked" ${this.scaleMode === "baked" ? "selected" : ""}>Baked (1.0x)</option></select></label></div></details>`;
  }

  // GPU-3: one muted line when a shown field has held regions and the fade is on (the peak stays governing_peak).
  _heldLine() {
    if (!this.fadeHeld || !this.heldShown().length) return "";
    return `<div class="muted fe-held-line"><i class="sw" style="background:#a1a1a1"></i> faded: held faces (model artefact)</div>`;
  }

  _feDebug() {
    return typeof location !== "undefined" && new URLSearchParams(location.search).get("fedebug") === "1";
  }

  _metaLines(entry) {
    const sum = entry?.summary;
    if (!sum) return `<div class="muted">No FE fields exported under data/fe_fields/.</div>`;
    const sc = entry.scaleInfo || {};
    const allowTxt = `${Number(sum.allowable_MPa).toFixed(0)} MPa${sum.allowable_name ? ` (${esc(sum.allowable_name)})` : ""}` +
      `${sum.display_note ? ` <span class="muted fe-disp" title="${esc(sum.display_note)}">· colour: display only, strain / ${sum.display_allowable_pct} %</span>` : ""}`; // TWIN-GAB4
    const refN = sc.ref_load_N ?? sum.scaling?.ref_load_N;
    const liveN = sc.live_load_N;
    const loadTxt = refN != null
      ? `baked ${Number(refN).toFixed(1)} N · live ${liveN != null ? `${Number(liveN).toFixed(1)} N` : "—"}`
      : esc(sum.load_applied || "reference load");
    const { u: peakU, text: peakTxt } = shownPeak(entry);
    const isRefused = entry?.kind === "refused";
    const statusCls = sc.status === "past_yield" ? "fail" : sc.status === "ratio_drift" || sc.status === "approximate" || sc.status === "not_scalable" || sc.status === "interpolated" || sum.stale || isRefused ? "warn" : "ok";
    const statusTxt = sum.stale ? `STALE (${entry.reason || "glb_sha256 mismatch"})` : isRefused ? entry.reason : (sc.reason || sc.status || "exact") + (sc.status === "not_scalable" ? FIXED_LOAD_NOTE : "");
    const ncCount = (sum.not_converged || []).length;
    return `<div class="fe-meta">` +
      `<div><b>Case:</b> <span class="mono">${esc(sum.load_case)}</span> <span class="prov prov-simulated">${esc(sum.label || "simulated")}</span></div>` +
      `<div><b>Allowable:</b> ${allowTxt}</div>` +
      `<div><b>Load:</b> ${loadTxt}</div>` +
      `<div><b>Scaling:</b> <span class="badge ${statusCls} fe-status">${esc(statusTxt)}</span></div>` +
      (entry?.moving ? `<div class="muted fe-mv-note">${esc(FE_MV_NOTE)}</div>` : "") +
      `<div><b>Governing peak u:</b> <b class="fe-peak-u" data-u="${typeof peakU === "number" ? peakU : ""}">${peakTxt}</b>${ncCount ? ` · <span class="fe-nc-note" title="${esc((sum.not_converged || []).map((x) => x.where).filter(Boolean).join("; "))}">${NC_HATCH_NOTE}, not in the peak (${ncCount} region(s): ${esc((sum.not_converged || []).map((x) => x.beam_region || "").filter(Boolean).join(", ") || "singular spots")})</span>` : ""}</div>` +
      `</div>`;
  }

  // Contour widget for #ws-contour on the workstation page (the FE scale's 12 bands, FE_STOPS).
  contourHtml(sampleIdx, payload) {
    if (this.live) [sampleIdx, payload] = [0, this.live.payload]; // TOY-FE
    const bands = feBands() || FE_BANDS;
    const bandSwatches = Array.from({ length: bands }, (_, k) => `<i style="background:${feColour((k + 0.5) / bands, bands)}"></i>`).join("");
    // ticks on every third band edge (0, 0.25, 0.5, 0.75, 1.0): 13 labels do not fit beside 12 swatches
    const ticks = [0, 0.25, 0.5, 0.75, 1].map((u) => `<span>${u.toFixed(2)}</span>`).join("");
    const entry = this.activeEntry(sampleIdx, payload);
    const sum = entry?.summary;
    const sc = entry?.scaleInfo || {};
    const { u: peakU, text: peakTxt } = shownPeak(entry);
    const isRefused = entry?.kind === "refused";
    const statusCls = sum?.stale || isRefused || sc.status === "ratio_drift" || sc.status === "approximate" || sc.status === "not_scalable" || sc.status === "interpolated" ? "warn" : sc.status === "past_yield" ? "fail" : "ok";
    const statusTxt = sum?.stale ? "STALE (glb_sha256 mismatch)" : isRefused ? entry.reason : (sc.reason || "at reference load") + (sc.status === "not_scalable" ? FIXED_LOAD_NOTE : "");
    const allow = sum ? `${Number(sum.allowable_MPa).toFixed(0)} MPa${sum.allowable_name ? ` (${esc(sum.allowable_name)})` : ""}` : "—";
    const refN = sc.ref_load_N ?? sum?.scaling?.ref_load_N;
    const liveN = sc.live_load_N;
    const loads = refN != null
      ? `baked ${Number(refN).toFixed(1)} N · live ${liveN != null ? `${Number(liveN).toFixed(1)} N` : "—"}`
      : "baked reference";
    const weak = this.colourMode === "weak"; // TWIN-GAB5
    return (weak ? `<div class="ct fe-weak-cap">Weak point: stress / each part's own cycle maximum · not a margin</div>`
      : `<div class="ct">FE stress / allowable (u) <span class="prov prov-simulated">${esc(sum?.label || "simulated")}</span></div>`) +
      `<div class="cbar"><div class="cbands">${bandSwatches}</div><div class="cticks">${ticks}</div></div>` +
      `<div class="cx">${weak ? "" : `<span><i class="sw" style="background:${FE_OVER_LIMIT}"></i>above 1.0</span>`}` +
      `<span class="fe-nc"><i class="sw" style="background:${NC_HATCH_CSS}"></i>${NC_HATCH_NOTE}</span>` +
      `<span class="fe-nv"><i class="sw" style="background:${NOT_CONVERGED_COLOUR}"></i>no value</span>` +
      `<span class="muted">others: effort colour</span></div>` +
      (Object.values(this._state || {}).some((s) => s?.scaleInfo?.interpolated) ? `<div class="cx"><span class="badge warn fe-interp">interpolated (latching): no sim load at this sample, display fill</span></div>` : "") +
      this._heldLine() +
      (sum ? `<div class="cmax fe-cmax">peak u <b class="fe-peak-u" data-u="${typeof peakU === "number" ? peakU : ""}">${peakTxt}</b> · ${esc(sum.load_case)} · allow ${allow}<br>${loads} · <span class="badge ${statusCls} fe-status">${esc(statusTxt)}</span>${entry?.moving ? `<br><span class="muted fe-mv-note">${esc(FE_MV_NOTE)}</span>` : ""}</div>` : `<div class="cmax">no FE field</div>`) +
      (this._feDebug() ? this._controlsHtml() : "");
  }

  // Legend section for the right drawer (#effort-legend).
  legendHtml(sampleIdx, payload) {
    if (this.live) [sampleIdx, payload] = [0, this.live.payload]; // TOY-FE
    // the bar is the picture: smooth between the stops, or the 12 hard bands when the scale is banded
    const nb = feBands();
    const grad = nb
      ? Array.from({ length: nb }, (_, k) => `${feColour((k + 0.5) / nb, nb)} ${((k * 100) / nb).toFixed(3)}% ${(((k + 1) * 100) / nb).toFixed(3)}%`).join(", ")
      : FE_STOPS.map(([u, c]) => `${c} ${(u * 100).toFixed(3)}%`).join(", ");
    const entry = this.activeEntry(sampleIdx, payload);
    const list = (this.catalog?.fields || []).map((f) => {
      const st = this.state[f.part];
      const uVal = st?.kind === "fe" ? st.uLive : f.governing_peak?.twin_u;
      const pend = st?.kind === "fe" && st.scaleInfo?.peak_pending;
      return `<li data-fe-id="${esc(f.id)}" data-stale="${f.stale ? "1" : "0"}">` +
        `<b>${esc(f.part)}</b> · <span class="mono">${esc(f.load_case)}</span> · peak u <span class="v">${pend ? PEAK_PENDING : fmtU(uVal)}</span>` +
        `${f.stale ? ' <span class="badge warn">stale</span>' : ""}</li>`;
    }).join("");
    return `<div class="fe-leg">` +
      `<div class="ef-bar" style="background:linear-gradient(to right, ${grad})"></div>` +
      (this.colourMode === "weak"
        ? `<div class="ef-cap fe-weak-cap">Weak point: each part's stress / its own maximum over this cycle. NOT a margin: red is each part's own peak, whatever its margin</div>` +
          `<div class="ef-sw">`
        : `<div class="ef-cap">FE stress / allowable (3D per-vertex)</div>` +
          `<div class="ef-sw"><span><i class="sw" style="background:${FE_OVER_LIMIT}"></i> above 1.0</span>`) +
      ` <span class="fe-nc"><i class="sw" style="background:${NC_HATCH_CSS}"></i> ${NC_HATCH_NOTE}</span>` +
      ` <span class="fe-nv"><i class="sw" style="background:${NOT_CONVERGED_COLOUR}"></i> no value</span></div>` +
      this._heldLine() +
      `<div class="muted">Parts without an FE field keep their effort colour.</div>` +
      this._controlsHtml() +
      this._metaLines(entry) +
      `<ul class="ef-list">${list}</ul></div>`;
  }

  // Selection panel section for one CAD part.
  // TWIN-GAB5: the selected part's own maximum over the cycle, in MPa (limbs: strain %) and as a margin.
  _weakLine(st, sum) {
    const w = st?.weak;
    if (!w || !(w.max_u > 0)) return "";
    const dispF = typeof sum.u_display_factor === "number" && sum.u_display_factor > 0 ? sum.u_display_factor : 1.0;
    const uA = w.max_u / dispF; // against the real allowable (every check's)
    const val = sum.display_allowable_pct ? `${(w.max_u * sum.display_allowable_pct).toFixed(3)} % strain`
      : `${(uA * Number(sum.allowable_MPa)).toFixed(1)} MPa`;
    return `<div class="fe-weak"><b>Weak point:</b> colour = this part / its maximum over the cycle, ${val} (u ${fmtU(uA)}, ` +
      `margin ${(1 / uA).toFixed(2)} on ${esc(sum.allowable_name ? sum.allowable_name.split(" (")[0] : "the allowable")}) ${w.at ? esc(w.at) : `at sample ${w.at_sample}`}, ${esc(w.case || "")}</div>`;
  }

  panelHtml(node, sampleIdx, payload) {
    if (this.live) [sampleIdx, payload] = [0, this.live.payload]; // TOY-FE
    const st = this.state[node];
    if (!st) {
      return `<div class="fe-panel muted">No FE field exported for ${esc(node)} (keeping effort colour).</div>`;
    }
    const sum = st.summary;
    const sc = st.scaleInfo || {};
    const ncRows = (sum.not_converged || []).map((nc) =>
      `<li><b>${esc(nc.where)}</b> (r=${nc.radius_mm} mm, ${(nc.vertices || []).length} verts): ${esc(nc.note || "not converged: value shown hatched, not in the peak")}</li>`
    ).join("");
    const heldRows = (st.bcRegions || []).map((b) =>
      `<li><b>${esc(b.where)}</b> (${esc(b.dofs || "held")}, ${(b.vertices || []).length} verts, r=${b.radius_mm} mm)</li>`
    ).join("");
    const vmLive = !st.moving && typeof sum.governing_peak?.twin_vm_MPa === "number" && typeof st.scale === "number"
      ? `${(sum.governing_peak.twin_vm_MPa * st.scale).toFixed(1)} MPa` : "—";
    return `<div class="fe-panel">` +
      `<div><b>Case:</b> <span class="mono">${esc(sum.load_case)}</span> <span class="prov prov-simulated">${esc(sum.label || "simulated")}</span></div>` +
      `<div><b>Allowable:</b> ${Number(sum.allowable_MPa).toFixed(0)} MPa (${esc(sum.allowable_name || "")})${sum.display_note ? ` <span class="muted fe-disp" title="${esc(sum.display_note)}">· colour: display only, strain / ${sum.display_allowable_pct} %</span>` : ""}</div>` + // TWIN-GAB4
      `<div><b>Baked peak:</b> ${sum.governing_peak?.twin_vm_MPa ?? "—"} MPa (u ${fmtU(sum.governing_peak?.twin_u)}) · <b>Live:</b> ${vmLive} (u ${sc.peak_pending ? PEAK_PENDING : fmtU(st.uLive)})</div>` +
      `<div><b>Scaling:</b> ${esc(sc.reason || st.reason || "—")}</div>` +
      this._weakLine(st, sum) +
      (st.moving ? `<div class="muted fe-mv-note">${esc(FE_MV_NOTE)}</div>` : "") +
      `<div><b>Source:</b> ${esc(sum.source_study)}</div>` +
      (ncRows ? `<div class="fe-nc-box"><b>Not converged (${NC_HATCH_NOTE}; stored value shown, not in the peak):</b><ul>${ncRows}</ul></div>` : "") +
      (heldRows ? `<div class="fe-held-box"><b>Held faces (FE supports, model artefact${this.fadeHeld ? ", faded" : ""}; values kept, peak is the governing one):</b><ul>${heldRows}</ul>` +
        (sum.part_max?.vm_MPa != null ? `<div class="muted">part max ${sum.part_max.vm_MPa} MPa (may sit on a held face) · governing ${sum.governing_peak?.twin_vm_MPa ?? "—"} MPa</div>` : "") + `</div>` : "") +
      `</div>`;
  }
}
