// TWIN-SPEED: triangle order for the graphics card's vertex cache (Tipsify, Sander, Nehab & Barczak 2007).
// The FE display meshes come in element order, which reuses almost no shaded vertex (measured 2.76-2.80 vertex
// shadings per triangle against 3.0 for none; 12-17). The same triangles, each with its own corners in its own order
// (winding kept), are emitted fanning round recently used vertices, so a vertex shaded once serves its neighbouring
// triangles from the cache. Only the order of whole triangles changes: no vertex, attribute or triangle is added,
// removed or moved, so the picture of an opaque, depth-tested mesh is the same.
import { runSteps } from "./slices.js";

export const TRI_ORDER_CACHE = 24; // the cache size the order is made for (SwiftShader and desktop GPUs hold at least this)

// Mean vertex shadings per triangle with a FIFO cache of `cache` entries (3 = no reuse).
export function acmr(idx, cache = TRI_ORDER_CACHE) {
  const nT = Math.floor(idx.length / 3);
  if (!nT) return 0;
  const fifo = new Int32Array(cache).fill(-1);
  const inCache = new Map();
  let head = 0, miss = 0;
  for (let i = 0; i < 3 * nT; i++) {
    const v = idx[i];
    if (inCache.has(v)) continue;
    miss++;
    const old = fifo[head];
    if (old >= 0) inCache.delete(old);
    fifo[head] = v;
    inCache.set(v, 1);
    head = (head + 1) % cache;
  }
  return miss / nT;
}

// Returns a new index array of the same type and length holding the same triangles in cache order.
export function tipsify(idx, nVerts, cache = TRI_ORDER_CACHE) {
  return runSteps(tipsifySteps(idx, nVerts, cache));
}
// the same as a generator (PLAY-FIRST-PULL-SMOOTH: 15 to 90 ms per plate in one go, measured 12-22)
const STEP = 4096; // vertices or triangles per step (the result does not depend on it)
export function* tipsifySteps(idx, nVerts, cache = TRI_ORDER_CACHE) {
  const nT = Math.floor(idx.length / 3);
  const out = new idx.constructor(idx.length);
  if (!nT) return out;
  const live = new Int32Array(nVerts);
  for (let i = 0; i < 3 * nT; i++) {
    if (i % (3 * STEP) === 0) yield;
    live[idx[i]]++;
  }
  const off = new Int32Array(nVerts + 1);
  for (let v = 0; v < nVerts; v++) off[v + 1] = off[v] + live[v];
  const adj = new Int32Array(3 * nT);
  const fill = off.slice(0, nVerts);
  for (let t = 0; t < nT; t++) {
    if (t % STEP === 0) yield;
    for (let j = 0; j < 3; j++) adj[fill[idx[3 * t + j]]++] = t;
  }
  const stamp = new Int32Array(nVerts); // time a vertex last entered the cache
  const emitted = new Uint8Array(nT);
  const dead = new Int32Array(3 * nT); // a stack of nDead vertices
  let nDead = 0;
  let s = cache + 1, o = 0, cursor = 0, f = 0, k = 0;
  while (f >= 0) {
    if (k++ % 512 === 0) yield;
    const o0 = o;
    for (let p = off[f]; p < off[f + 1]; p++) {
      const t = adj[p];
      if (emitted[t]) continue;
      emitted[t] = 1;
      for (let j = 0; j < 3; j++) {
        const v = idx[3 * t + j];
        out[o++] = v;
        dead[nDead++] = v;
        live[v]--;
        if (s - stamp[v] > cache) stamp[v] = s++;
      }
    }
    // next fanning vertex: the candidate still in cache after its remaining triangles, oldest first
    let best = -1, next = -1;
    for (let i = o0; i < o; i++) { // the vertices just emitted
      const v = out[i];
      if (live[v] <= 0) continue;
      const age = s - stamp[v];
      const pr = age + 2 * live[v] <= cache ? age : 0;
      if (pr > best) { best = pr; next = v; }
    }
    if (next < 0) {
      while (nDead) { const v = dead[--nDead]; if (live[v] > 0) { next = v; break; } }
      if (next < 0) {
        while (cursor < nVerts && live[cursor] <= 0) cursor++;
        next = cursor < nVerts ? cursor : -1;
      }
    }
    f = next;
  }
  return out;
}

// FE-VIEW-SPEED: the slider plates' FE display meshes hold half to three quarters of their triangles on the plate's two
// flat faces, and one of the two always points away from the camera. The triangles are put in the order [face +n] [all
// others] [face -n] (each part keeps the cache order above), so a draw can leave out the face that points away by its
// draw range alone: no more draw calls, no upload. Such triangles are thrown away by the graphics card's back-face
// culling anyway, after their vertex work, so the picture is the same.
export const FACE_TOL = 1e-3; // a triangle belongs to a face when its unit normal is this close to n
const DIR_Q = 50; // normals are binned to 1/50 to find n

// In the cache order, thousands of triangles in a row land on the same few pixels, and a software renderer's threads (and
// any renderer that works by screen tile) then wait for one another. Runs of FACE_BLOCK triangles keep the cache reuse
// (0.68 -> 0.74 vertex shadings per triangle) and are taken from all over the face in turn. Measured 31 December,
// SwiftShader, the five meshes alone: 37 ms before, 32 with the hidden face left out, 24 with the blocks as well.
export const FACE_BLOCK = 128;
export function spreadBlocks(idx, from, count, block = FACE_BLOCK) {
  const src = idx.slice(from, from + count), nB = Math.ceil(count / (3 * block));
  const gcd = (a, b) => (b ? gcd(b, a % b) : a);
  let hop = Math.max(1, Math.round(0.382 * nB)); // golden-section steps; no common factor with nB, so every block once
  while (gcd(hop, nB) > 1) hop++;
  for (let k = 0, o = from; k < nB; k++) {
    const b = ((k * hop) % nB) * 3 * block, part = src.subarray(b, b + 3 * block);
    idx.set(part, o);
    o += part.length;
  }
}

// Reorders idx in place; returns { n, lo, hi, plus, minus }: the face normal, the lowest n.v of face +n's vertices, the
// highest of face -n's, and the two faces' index counts. null: no flat faces (idx unchanged).
export const sortFaces = (idx, pos) => runSteps(sortFacesSteps(idx, pos));
export function* sortFacesSteps(idx, pos) {
  const nT = Math.floor(idx.length / 3), N = new Float64Array(3 * nT), bins = new Map();
  for (let t = 0; t < nT; t++) {
    if (t % STEP === 0) yield;
    const a = 3 * idx[3 * t], b = 3 * idx[3 * t + 1], c = 3 * idx[3 * t + 2];
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2];
    const vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, L = Math.hypot(x, y, z);
    if (!(L > 0)) continue; // no area: stays among the others
    N[3 * t] = x / L; N[3 * t + 1] = y / L; N[3 * t + 2] = z / L;
    const k = `${Math.round((DIR_Q * x) / L)},${Math.round((DIR_Q * y) / L)},${Math.round((DIR_Q * z) / L)}`;
    const e = bins.get(k);
    if (e) e.n++; else bins.set(k, { n: 1, t, L });
    if (e && L > e.L) { e.t = t; e.L = L; } // the largest triangle has the best normal
  }
  let top = null;
  for (const e of bins.values()) if (!top || e.n > top.n) top = e;
  if (!top || top.n < nT / 10) return null; // not a plate
  const n = [N[3 * top.t], N[3 * top.t + 1], N[3 * top.t + 2]];
  const near = (t, s) => Math.hypot(N[3 * t] - s * n[0], N[3 * t + 1] - s * n[1], N[3 * t + 2] - s * n[2]) < FACE_TOL;
  const src = idx.slice(), group = new Int8Array(nT), count = [0, 0, 0];
  let lo = Infinity, hi = -Infinity;
  for (let t = 0; t < nT; t++) {
    if (t % STEP === 0) yield;
    const g = (group[t] = near(t, 1) ? 0 : near(t, -1) ? 2 : 1);
    count[g]++;
    if (g === 1) continue;
    for (let j = 0; j < 3; j++) {
      const v = 3 * src[3 * t + j], d = n[0] * pos[v] + n[1] * pos[v + 1] + n[2] * pos[v + 2];
      if (g === 0) lo = Math.min(lo, d); else hi = Math.max(hi, d);
    }
  }
  const at = [0, 3 * count[0], 3 * (count[0] + count[1])];
  for (let t = 0; t < nT; t++) {
    if (t % STEP === 0) yield;
    const g = group[t];
    for (let j = 0; j < 3; j++) idx[at[g]++] = src[3 * t + j];
  }
  yield;
  for (let g = 0, from = 0; g < 3; from += 3 * count[g++]) spreadBlocks(idx, from, 3 * count[g]);
  return { n, lo, hi, plus: 3 * count[0], minus: 3 * count[2] };
}

// The index range to draw from a camera at (x, y, z), in the mesh's own frame; `far` is at least the distance from the
// camera to the mesh's farthest vertex. A face is left out only when every triangle in it points away: a normal may be
// FACE_TOL off n, which moves the test by at most FACE_TOL * far (taken twice).
export function faceRange(f, total, x, y, z, far) {
  const d = f.n[0] * x + f.n[1] * y + f.n[2] * z, slack = 2 * FACE_TOL * far;
  const start = d < f.lo - slack ? f.plus : 0;
  const end = -d < -f.hi - slack ? total - f.minus : total;
  return [start, end - start];
}
