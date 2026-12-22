// TOY-PERF: three.js r170's BufferGeometry.computeVertexNormals, computeBoundingBox and computeBoundingSphere on
// typed arrays, for an indexed geometry with a float position attribute (plain or interleaved) and no morph targets.
// Same arithmetic in the same order as three's (face normal = (C - B) x (A - B), accumulated per vertex into the
// Float32 normal array, then each normal times 1 / its length; box from min / max; sphere centre = box centre,
// radius = sqrt of the largest squared distance), so the result is three's to the last bit, without the Vector3
// method calls per vertex that made the limb re-placement the largest cost of a Play frame (6 of 10 ms, measured).
// Used by the Animator on Play's live path only; the timeline keeps three's own methods.

import * as THREE from "three";

function posView(g) {
  const a = g.attributes.position;
  if (a.isInterleavedBufferAttribute) return { arr: a.data.array, stride: a.data.stride, off: a.offset, count: a.count };
  return { arr: a.array, stride: a.itemSize, off: 0, count: a.count };
}

export function fastVertexNormals(g) {
  const idx = g.index;
  if (!idx || g.morphAttributes.position) return g.computeVertexNormals();
  const { arr: P, stride: S, off: O, count } = posView(g);
  let na = g.attributes.normal;
  if (!na) { // first time: the attribute as three creates it (no per-frame allocation after)
    na = new THREE.BufferAttribute(new Float32Array(3 * count), 3);
    g.setAttribute("normal", na);
  }
  const N = na.array;
  N.fill(0, 0, 3 * count);
  const I = idx.array, ni = idx.count;
  for (let u = 0; u < ni; u += 3) {
    const a = I[u], b = I[u + 1], c = I[u + 2];
    const pa = a * S + O, pb = b * S + O, pc = c * S + O;
    const bx = P[pb], by = P[pb + 1], bz = P[pb + 2];
    const cx = P[pc] - bx, cy = P[pc + 1] - by, cz = P[pc + 2] - bz;
    const hx = P[pa] - bx, hy = P[pa + 1] - by, hz = P[pa + 2] - bz;
    const x = cy * hz - cz * hy, y = cz * hx - cx * hz, z = cx * hy - cy * hx;
    let k = 3 * a;
    N[k] = N[k] + x; N[k + 1] = N[k + 1] + y; N[k + 2] = N[k + 2] + z;
    k = 3 * b;
    N[k] = N[k] + x; N[k + 1] = N[k + 1] + y; N[k + 2] = N[k + 2] + z;
    k = 3 * c;
    N[k] = N[k] + x; N[k + 1] = N[k + 1] + y; N[k + 2] = N[k + 2] + z;
  }
  for (let i = 0, k = 0; i < count; i++, k += 3) {
    const x = N[k], y = N[k + 1], z = N[k + 2];
    const s = 1 / (Math.sqrt(x * x + y * y + z * z) || 1);
    N[k] = x * s; N[k + 1] = y * s; N[k + 2] = z * s;
  }
  na.needsUpdate = true;
}

export function fastBounds(g, box = true) {
  if (g.morphAttributes.position) {
    if (box) g.computeBoundingBox();
    g.computeBoundingSphere();
    return;
  }
  const { arr: P, stride: S, off: O, count } = posView(g);
  let x0 = Infinity, y0 = Infinity, z0 = Infinity, x1 = -Infinity, y1 = -Infinity, z1 = -Infinity;
  for (let i = 0, p = O; i < count; i++, p += S) {
    const x = P[p], y = P[p + 1], z = P[p + 2];
    x0 = Math.min(x0, x); y0 = Math.min(y0, y); z0 = Math.min(z0, z);
    x1 = Math.max(x1, x); y1 = Math.max(y1, y); z1 = Math.max(z1, z);
  }
  if (box) {
    if (!g.boundingBox) g.boundingBox = new THREE.Box3();
    g.boundingBox.min.set(x0, y0, z0);
    g.boundingBox.max.set(x1, y1, z1);
  }
  if (!g.boundingSphere) g.boundingSphere = new THREE.Sphere();
  const c = g.boundingSphere.center;
  if (x1 < x0 || y1 < y0 || z1 < z0) c.set(0, 0, 0);
  else c.set((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5);
  let r = 0;
  for (let i = 0, p = O; i < count; i++, p += S) {
    const dx = c.x - P[p], dy = c.y - P[p + 1], dz = c.z - P[p + 2];
    r = Math.max(r, dx * dx + dy * dy + dz * dz);
  }
  g.boundingSphere.radius = Math.sqrt(r);
}
