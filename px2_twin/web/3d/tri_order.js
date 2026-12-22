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
