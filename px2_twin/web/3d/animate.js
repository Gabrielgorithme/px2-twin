// TWIN-7: the CAD parts move with the simulation.
//
// The mesh is baked at the CAD Load pose. The part map (twin/partmap_<mesh>.json, TWIN-3) gives,
// for every moving part, its contract pose in the mesh (`cad_pose`). At a cycle sample:
//   - rigid parts: nodes move by T = pose(u) o cad_pose^-1 (px2_twin/core/cycle.py place_rigid
//     conventions: right-handed rotation angle_deg about axis_B through origin_B);
//   - limbs: every vertex keeps its arc-length station on the CAD limb's own centreline and its
//     offset from it; the free length is re-placed on the contract's limb shape, the clamped root
//     (station <= the contract's first point) stays where it is (on a build simulated on the crown + TPU root it bends
//     with the simulated root instead: rootBend), the straight tip beyond the elastica end rides the limb-tip pose;
//   - strings and cables: the CAD bodies are hidden; tubes are drawn along the contract shapes with
//     the strings' real diameters (TWIN-UI2: stringRun() below, from GET /api/twin/string_spec, i.e.
//     data/string_spec.json or its marked Ø2.0 placeholder). The CAD cord diameter is kept for reference only.
//     The contract shapes are the sims' string centrelines (draw_force: cam pitch curves, hook arc "of the string
//     centreline"; shot_dynamics: the nock centre), so the tube is centred on them with no offset.
// A pose or shape the contract does not give at a sample is held from the last sample that gave it
// (marked "held"); a part with no pose before that stays at its CAD pose. Between two samples of one
// segment the pose is blended (origin and angle linearly) for drawing only; across a segment or a
// gap edge nothing is blended, so the contract's seams stay jumps. The viewer computes no physics.
import * as THREE from "three";
import { fastVertexNormals, fastBounds } from "./fast_normals.js";

export const AMBER = 0xf5a524; // the assumed colour of the overlays (overlays.js NOT_SIM_COLOUR)
const isSim = (b) => b === "sim" || b === "derived";

// TWIN-UI2: the one reader of the strings' diameters and centreline offsets on the page. spec = the answer of
// GET /api/twin/string_spec (px2_twin/twin/string_spec.py, the one reader of data/string_spec.json); null or a failed
// fetch gives the same clearly marked placeholder (Ø2.0, offset 1.0) the server gives while the file is absent.
export const STRING_PLACEHOLDER_D_MM = 2.0;
export function stringRun(spec, role) {
  const r = spec?.runs?.[role];
  if (r && typeof r.d_mm === "number" && r.d_mm > 0) {
    return { d_mm: r.d_mm, offset_mm: typeof r.offset_mm === "number" ? r.offset_mm : r.d_mm / 2, placeholder: !!r.placeholder, source: spec.source };
  }
  return { d_mm: STRING_PLACEHOLDER_D_MM, offset_mm: STRING_PLACEHOLDER_D_MM / 2, placeholder: true, source: `placeholder Ø${STRING_PLACEHOLDER_D_MM.toFixed(1)} mm (no string spec read)` };
}

// ------------------------------------------------------------------ rigid maths
// Matrix of a contract pose: x -> origin + R(axis, angle) x.
export function poseMatrix(pose) {
  const ax = new THREE.Vector3(...pose.axis_B).normalize();
  const m = new THREE.Matrix4().makeRotationAxis(ax, THREE.MathUtils.degToRad(pose.angle_deg));
  m.setPosition(pose.origin_B[0], pose.origin_B[1], pose.origin_B[2]);
  return m;
}

// T = pose(u) o cad_pose^-1: moves a mesh point from the CAD Load pose to the pose at u.
export function deltaMatrix(pose, cadPose) {
  return poseMatrix(pose).multiply(poseMatrix(cadPose).invert());
}

function blendPose(a, b, t) {
  let da = b.angle_deg - a.angle_deg;
  if (da > 180) da -= 360;
  else if (da < -180) da += 360;
  return {
    origin_B: a.origin_B.map((v, k) => v + (b.origin_B[k] - v) * t),
    axis_B: a.axis_B,
    angle_deg: a.angle_deg + da * t,
    basis: t < 0.5 ? a.basis : b.basis,
  };
}

// ------------------------------------------------------------------ polylines
// TWIN-GAB4: wrap tubes are drawn with a fixed point count (geometry kept from frame to frame)
const WRAP_N = 96;

function polyLen(P) {
  let L = 0;
  for (let j = 1; j < P.length; j++) L += Math.hypot(P[j][0] - P[j - 1][0], P[j][1] - P[j - 1][1], (P[j][2] ?? 0) - (P[j - 1][2] ?? 0));
  return L;
}

// n points along polyline C (2D) at equal arc-length steps, ends kept.
function resample(C, n) {
  const L = [0];
  for (let j = 1; j < C.length; j++) L.push(L[j - 1] + Math.hypot(C[j][0] - C[j - 1][0], C[j][1] - C[j - 1][1]));
  const tot = L[L.length - 1], out = [];
  let j = 1;
  for (let m = 0; m < n; m++) {
    const s = (tot * m) / (n - 1);
    while (j < C.length - 1 && L[j] < s) j++;
    const seg = L[j] - L[j - 1], t = seg > 0 ? Math.min(1, Math.max(0, (s - L[j - 1]) / seg)) : 0;
    out.push([C[j - 1][0] + t * (C[j][0] - C[j - 1][0]), C[j - 1][1] + t * (C[j][1] - C[j - 1][1])]);
  }
  return out;
}

function cumLen(pts) {
  const L = [0];
  for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return L;
}

// closest point of (x, y) on a 2D polyline: station s, signed offset n (left normal), distance d
function project2(pts, L, x, y) {
  let best = { d: Infinity, s: 0, n: 0 };
  for (let i = 0; i + 1 < pts.length; i++) {
    const ax = pts[i][0], ay = pts[i][1];
    const ex = pts[i + 1][0] - ax, ey = pts[i + 1][1] - ay;
    const l2 = ex * ex + ey * ey;
    if (l2 < 1e-18) continue;
    let t = ((x - ax) * ex + (y - ay) * ey) / l2;
    t = Math.max(0, Math.min(1, t));
    const qx = ax + t * ex, qy = ay + t * ey;
    const d = Math.hypot(x - qx, y - qy);
    if (d < best.d) {
      const l = Math.sqrt(l2);
      best = { d, s: L[i] + t * l, n: ((x - qx) * -ey + (y - qy) * ex) / l };
    }
  }
  return best;
}

// Unit tangents at the nodes of a 2D polyline (mean of the two adjacent segments).
function nodeTangents(pts) {
  const n = pts.length;
  const seg = [];
  for (let i = 0; i + 1 < n; i++) {
    const dx = pts[i + 1][0] - pts[i][0], dy = pts[i + 1][1] - pts[i][1];
    const l = Math.hypot(dx, dy) || 1;
    seg.push([dx / l, dy / l]);
  }
  const t = [];
  for (let i = 0; i < n; i++) {
    const a = seg[Math.max(0, i - 1)], b = seg[Math.min(n - 2, i)];
    const x = a[0] + b[0], y = a[1] + b[1];
    const l = Math.hypot(x, y) || 1;
    t.push([x / l, y / l]);
  }
  return t;
}

// Point and unit normal at station s of a 2D polyline (position linear, tangent blended per segment).
function along(pts, L, T, s) {
  const n = pts.length;
  // TWIN-FE-TIME: the same segment the old linear scan found (the first i <= n-2 with L[i+1] >= s, else n-2), by a
  // binary search: the limb and its root/tip patches pose every vertex through here each step (draw.syncLimbRoot)
  let i;
  if (s >= L[n - 1]) i = n - 2;
  else {
    let lo = 0, hi = n - 2; // answer in [lo, hi]; L non-decreasing
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (L[mid + 1] < s) lo = mid + 1;
      else hi = mid;
    }
    i = lo;
  }
  const l = L[i + 1] - L[i] || 1;
  const t = (s - L[i]) / l; // may leave [0, 1] only at the ends (clamped by the caller)
  const x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t;
  const y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t;
  const tc = Math.max(0, Math.min(1, t));
  let tx = T[i][0] + (T[i + 1][0] - T[i][0]) * tc;
  let ty = T[i][1] + (T[i + 1][1] - T[i][1]) * tc;
  const tl = Math.hypot(tx, ty) || 1;
  tx /= tl;
  ty /= tl;
  return [x, y, -ty, tx];
}

// ------------------------------------------------------------------ limb rig
// CAD-TOUCH (Gabriel 12-13: "limb should be clipping the TPU instead of the limb retainer, same in the twin"): the sims
// clamp the limb at the clamp exit and never see the retainer crown, so the drawn free length near the root went
// 0.43-0.92 mm into the crown. Drawing only (no sim number changes): the free length is pushed away from the crown,
// toward the TPU pad, by a raised-cosine offset of arc length s from the clamp exit (0 at s_start, amp from s_full to
// s_hold, back to 0 at s_end). amp = the worst crown penetration over every p2_sized / p2_pick sample (0.932 mm) + 0.03 mm.
// Checked at every sample by docs/cad_touch/twin_limb_overlap.py (crown 0 mm at every sample).
// Only for the builds on the rigid clamp. Since LIMB-TWIN (12-18) p2_sized is simulated on the crown + TPU root (build
// definition limb_root "crown_tpu"): its shape already bears on the crown, and the offset on top of it drew the limb
// 0.96 mm off its seat, bent back to the shape by s 60 (coord/limb-root 12-23, Gabriel 12-22: "they warp a bit at rest").
export const LIMB_CROWN_OFFSET = { amp_mm: 0.96, s_start: 2.5, s_full: 15.0, s_hold: 28.0, s_end: 60.0 };
export function limbCrownOffset(s) {
  const o = LIMB_CROWN_OFFSET;
  const up = Math.min(1, Math.max(0, (s - o.s_start) / (o.s_full - o.s_start)));
  const dn = Math.min(1, Math.max(0, (o.s_end - s) / (o.s_end - o.s_hold)));
  return o.amp_mm * Math.min(0.5 - 0.5 * Math.cos(Math.PI * up), 0.5 - 0.5 * Math.cos(Math.PI * dn));
}

// The limb behind the clamp exit on the crown + TPU root (draw_force/root.py). It is not clamped there: it rests on the
// rear holder at one line, 41.5 mm (full draw) to 42.5 mm (brace) behind the clamp exit, and on the crown past it, and
// bends in between with the load. The contract's shape starts at the clamp exit and the CAD limb is drawn at full draw,
// so the root is moved from the CAD's bend to the sample's by the beam's own solution: no load between the rear holder
// and the clamp exit, no moment at the rear holder, so the change is a x + b x^3 (x from the rear holder), straight
// behind it; a and b from the place and slope of the shape's first point. Within 0.025 mm of RootModel's own deflection (brace, mid-draw, full draw).
export const LIMB_REAR_CONTACT_MM = 42;
export function rootBend(cad, C0, T0, L = LIMB_REAR_CONTACT_MM) {
  const [x0, y0, nx, ny] = cad; // the CAD centreline's point and left normal at the clamp exit; tangent (ny, -nx)
  const d = (C0[0] - x0) * nx + (C0[1] - y0) * ny;
  const g = (T0[0] * nx + T0[1] * ny) / (T0[0] * ny - T0[1] * nx);
  const b = (g * L - d) / (2 * L * L * L);
  return { x0, y0, nx, ny, L, a: d / L - b * L * L, b };
}

// PLAY-SMALL-FAULTS (12-23): the CAD mesh follows the CAD's bend, so where that is nearly straight the limb has no
// vertices (px2_2026-12-14: none from 47.6 to 97.8 mm along the free length) and a bent limb was drawn there as one flat
// facet, 0.55 mm off its own bend rule. The limb's edges longer than this along the free length are halved, once, when the
// rig is built: new vertices behind the mesh's own, on its flat facets (same CAD shape). A mesh with no such edge (p2_sized)
// is left as it is.
export const LIMB_SPAN_MAX_MM = 20;

// idx: triangles; long(a, b): is this edge to be halved; mid(a, b): its midpoint's vertex (the same for both triangles
// on the edge, so the surface stays closed). -> the new triangles
export function halveEdges(idx, long, mid) {
  const out = [];
  const tri = (a, b, c) => {
    const ab = long(a, b), bc = long(b, c), ca = long(c, a), w = Math.max(ab, bc, ca);
    if (!(w > 0)) { out.push(a, b, c); return; }
    if (w === bc) [a, b, c] = [b, c, a];
    else if (w === ca) [a, b, c] = [c, a, b];
    const m = mid(a, b);
    tri(a, m, c);
    tri(m, b, c);
  };
  for (let f = 0; f + 2 < idx.length; f += 3) tri(idx[f], idx[f + 1], idx[f + 2]);
  return out;
}

// Halve the long edges of limb part p (st: its vertices' stations, s0 to sT the free length). The new vertices' parents go
// to geometry.userData.limbSplit { n0, pairs }: the FE view gives a new vertex the mean of its two parents' values.
function splitLimb(p, st, s0, sT) {
  const g = p.mesh.geometry, n0 = st.length, S = Array.from(st), pairs = [], made = new Map();
  const long = (a, b) => {
    const span = Math.min(sT, Math.max(S[a], S[b])) - Math.max(s0, Math.min(S[a], S[b]));
    return span > LIMB_SPAN_MAX_MM ? span : 0;
  };
  const mid = (a, b) => {
    const key = a < b ? `${a},${b}` : `${b},${a}`;
    let m = made.get(key);
    if (m === undefined) {
      made.set(key, (m = S.length));
      S.push((S[a] + S[b]) / 2);
      pairs.push(a, b);
    }
    return m;
  };
  const old = g.index ? Array.from(g.index.array) : Array.from({ length: n0 }, (_, v) => v);
  const idx = halveEdges(old, long, mid);
  if (!pairs.length) return;
  for (const [name, at] of Object.entries(g.attributes)) {
    const w = at.itemSize, A = new at.array.constructor(w * S.length);
    for (let v = 0; v < n0; v++) for (let c = 0; c < w; c++) A[w * v + c] = at.array[at.isInterleavedBufferAttribute ? v * at.data.stride + at.offset + c : w * v + c];
    for (let j = 0; j < pairs.length; j += 2) for (let c = 0; c < w; c++) A[w * (n0 + j / 2) + c] = (A[w * pairs[j] + c] + A[w * pairs[j + 1] + c]) / 2;
    g.setAttribute(name, new THREE.BufferAttribute(A, w, at.normalized));
  }
  g.setIndex(idx);
  g.userData.limbSplit = { n0, pairs };
  const eg = p.edges?.geometry; // the outline draws the limb's own vertices: its long lines are halved with them
  if (eg) {
    const E = [], line = (a, b) => {
      if (!long(a, b)) { E.push(a, b); return; }
      const m = mid(a, b);
      line(a, m);
      line(m, b);
    };
    const nP = pairs.length, src = eg.index.array;
    for (let k = 0; k < src.length; k += 2) line(src[k], src[k + 1]);
    if (pairs.length !== nP) throw new Error("limb outline edge not in the limb's mesh");
    eg.setAttribute("position", g.attributes.position);
    eg.setIndex(E);
  }
}

// Mesh section by the plane z = zc: segments chained into loops, the longest returned (2D).
function sectionLoop(geom, zc) {
  const pos = geom.attributes.position.array;
  const idx = geom.index ? geom.index.array : null;
  const nTri = idx ? idx.length / 3 : pos.length / 9;
  const key = (p) => `${p[0].toFixed(4)},${p[1].toFixed(4)}`;
  const adj = new Map();
  const add = (a, b) => {
    const ka = key(a), kb = key(b);
    if (ka === kb) return;
    if (!adj.has(ka)) adj.set(ka, { p: a, n: [] });
    if (!adj.has(kb)) adj.set(kb, { p: b, n: [] });
    adj.get(ka).n.push(kb);
    adj.get(kb).n.push(ka);
  };
  for (let f = 0; f < nTri; f++) {
    const v = [0, 1, 2].map((k) => (idx ? idx[3 * f + k] : 3 * f + k));
    const P = v.map((i) => [pos[3 * i], pos[3 * i + 1], pos[3 * i + 2]]);
    const d = P.map((p) => p[2] - zc);
    const cut = [];
    for (let k = 0; k < 3; k++) {
      const a = P[k], b = P[(k + 1) % 3], da = d[k], db = d[(k + 1) % 3];
      if ((da < 0 && db > 0) || (da > 0 && db < 0)) {
        const t = da / (da - db);
        cut.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
      }
    }
    if (cut.length === 2) add(cut[0], cut[1]);
  }
  const seen = new Set();
  let bestLoop = [];
  for (const k0 of adj.keys()) {
    if (seen.has(k0)) continue;
    const loop = [];
    let prev = null;
    let cur = k0;
    while (cur && !seen.has(cur)) {
      seen.add(cur);
      const node = adj.get(cur);
      loop.push(node.p);
      const nxt = node.n.find((x) => x !== prev && !seen.has(x));
      prev = cur;
      cur = nxt;
    }
    if (loop.length > bestLoop.length) bestLoop = loop;
  }
  return bestLoop;
}

// The CAD limb's centreline in the section plane: the loop is split at its two ends (extreme
// along the root -> tip chord) into its two long sides; each vertex of one side is paired with
// its closest point on the other; the midpoints of pairs at the limb thickness form the line.
export function cadCentreline(loop, root, tip) {
  const dx = tip[0] - root[0], dy = tip[1] - root[1];
  const dl = Math.hypot(dx, dy);
  const ux = dx / dl, uy = dy / dl;
  const pr = loop.map((p) => p[0] * ux + p[1] * uy);
  const iMin = pr.indexOf(Math.min(...pr));
  const iMax = pr.indexOf(Math.max(...pr));
  const n = loop.length;
  const A = [];
  for (let i = iMin; ; i = (i + 1) % n) {
    A.push(loop[i]);
    if (i === iMax) break;
  }
  const B = [];
  for (let i = iMax; ; i = (i + 1) % n) {
    B.push(loop[i]);
    if (i === iMin) break;
  }
  B.reverse();
  const LB = cumLen(B);
  const pairs = A.map((p) => {
    const q = project2(B, LB, p[0], p[1]);
    return { p, d: q.d };
  });
  const ds = pairs.map((x) => x.d).sort((a, b) => a - b);
  const thick = ds[Math.floor(ds.length / 2)];
  const mid = [];
  for (const { p, d } of pairs) {
    if (Math.abs(d - thick) > 0.1 * thick) continue; // end faces and corners
    // closest point on B again (the midpoint of p and it)
    let best = null;
    for (let i = 0; i + 1 < B.length; i++) {
      const ax = B[i][0], ay = B[i][1], ex = B[i + 1][0] - ax, ey = B[i + 1][1] - ay;
      const l2 = ex * ex + ey * ey;
      if (l2 < 1e-18) continue;
      const t = Math.max(0, Math.min(1, ((p[0] - ax) * ex + (p[1] - ay) * ey) / l2));
      const qx = ax + t * ex, qy = ay + t * ey;
      const dd = Math.hypot(p[0] - qx, p[1] - qy);
      if (!best || dd < best[2]) best = [qx, qy, dd];
    }
    const m = [(p[0] + best[0]) / 2, (p[1] + best[1]) / 2];
    if (!mid.length || Math.hypot(m[0] - mid[mid.length - 1][0], m[1] - mid[mid.length - 1][1]) > 1e-3) mid.push(m);
  }
  return { points: mid, thickness: thick };
}

// ------------------------------------------------------------------ tubes
// Tube along a 3D polyline, rings in the plane bisecting each corner (mitre, scale capped at 2).
// TWIN-STRINGS: r is one radius or one per point (served / bare diameters); u (optional) is the cord's own
// coordinate per point (mm, data/string_look.json u_axis), written as the 4th float of each vertex (TUBE_STRIDE), in the
// same buffer as the position: the strand and serving detail costs no extra buffer upload.
const TUBE_STRIDE = 4;
// PLAY-FIRST-PULL-SMOOTH: numbers in place of a Vector3 per point and step (three's own arithmetic in its order, so the
// result is the same to the last bit; it was the largest single cost of a Play frame, 3 of 28 ms, measured 12-22).
let tubeWork = new Float64Array(0); // per point: the segment's direction (0-2) and whether it is real (3), the tangent (4-6)
function tubePositions(pts, r, radial, out, u = null) {
  const n = pts.length, W = 7;
  if (tubeWork.length < W * n) tubeWork = new Float64Array(2 * W * n);
  const w = tubeWork;
  // TWIN-STRINGS: a repeated point (zero-length segment, e.g. the string centre in the return and shot samples) takes
  // the direction of the nearest real segment on each side, so its ring is neither collapsed nor doubled by the mitre.
  for (let i = 0; i + 1 < n; i++) {
    const p = pts[i], q = pts[i + 1], x = q[0] - p[0], y = q[1] - p[1], z = q[2] - p[2], l2 = x * x + y * y + z * z;
    const real = l2 > 1e-18, s = real ? 1 / (Math.sqrt(l2) || 1) : 0, k = W * i;
    w[k] = x * s; w[k + 1] = y * s; w[k + 2] = z * s; w[k + 3] = real ? 1 : 0;
  }
  // prev / next: the segment (its offset in w) whose direction arrives at and leaves point i, -1 when there is none
  const prevOf = (i) => { for (let s = i - 1; s >= 0; s--) if (w[W * s + 3]) return W * s; return -1; };
  const nextOf = (i) => { for (let s = i; s < n - 1; s++) if (w[W * s + 3]) return W * s; return -1; };
  for (let i = 0; i < n; i++) {
    const a = prevOf(i), b = nextOf(i), k = W * i + 4;
    let x = 1, y = 0, z = 0;
    if (a >= 0 && b >= 0) {
      x = w[a] + w[b]; y = w[a + 1] + w[b + 1]; z = w[a + 2] + w[b + 2];
      const s = 1 / (Math.sqrt(x * x + y * y + z * z) || 1);
      x *= s; y *= s; z *= s;
      if (x * x + y * y + z * z < 1e-12) { x = w[b]; y = w[b + 1]; z = w[b + 2]; }
    } else if (a >= 0 || b >= 0) {
      const c = a >= 0 ? a : b;
      x = w[c]; y = w[c + 1]; z = w[c + 2];
    }
    w[k] = x; w[k + 1] = y; w[k + 2] = z;
  }
  const cos = [], sin = [];
  for (let j = 0; j < radial; j++) {
    const th = (2 * Math.PI * j) / radial;
    cos.push(Math.cos(th)); sin.push(Math.sin(th));
  }
  // parallel-transported normal
  let Nx = 0, Ny = 0, Nz = 0;
  const across = (tx, ty, tz) => { // N less its part along the tangent, unit length
    const d = Nx * tx + Ny * ty + Nz * tz;
    Nx -= tx * d; Ny -= ty * d; Nz -= tz * d;
    const s = 1 / (Math.sqrt(Nx * Nx + Ny * Ny + Nz * Nz) || 1);
    Nx *= s; Ny *= s; Nz *= s;
  };
  const start = (tz) => { Nx = Math.abs(tz) < 0.9 ? 0 : 1; Ny = 0; Nz = Math.abs(tz) < 0.9 ? 1 : 0; };
  start(w[6]);
  across(w[4], w[5], w[6]);
  let k = 0;
  for (let i = 0; i < n; i++) {
    const o = W * i + 4, tx = w[o], ty = w[o + 1], tz = w[o + 2];
    if (i > 0) {
      const d = Nx * tx + Ny * ty + Nz * tz;
      Nx -= tx * d; Ny -= ty * d; Nz -= tz * d;
      if (Nx * Nx + Ny * Ny + Nz * Nz < 1e-12) start(tz);
      across(tx, ty, tz);
    }
    let bx = ty * Nz - tz * Ny, by = tz * Nx - tx * Nz, bz = tx * Ny - ty * Nx;
    const bs = 1 / (Math.sqrt(bx * bx + by * by + bz * bz) || 1);
    bx *= bs; by *= bs; bz *= bs;
    const ri = typeof r === "number" ? r : r[i], ui = u ? u[i] : 0;
    let sc = 1;
    if (i > 0 && i < n - 1) {
      const a = prevOf(i);
      if (a >= 0 && nextOf(i) >= 0) {
        const c = Math.abs(w[a] * tx + w[a + 1] * ty + w[a + 2] * tz);
        sc = c > 0.5 ? 1 / c : 2;
      }
    }
    const p = pts[i];
    for (let j = 0; j < radial; j++) {
      const cx = cos[j] * ri * sc, cy = sin[j] * ri * sc;
      out[k++] = p[0] + Nx * cx + bx * cy;
      out[k++] = p[1] + Ny * cx + by * cy;
      out[k++] = p[2] + Nz * cx + bz * cy;
      out[k++] = ui;
    }
  }
}

function tubeGeometry(nPts, radial) {
  const g = new THREE.BufferGeometry();
  const ib = new THREE.InterleavedBuffer(new Float32Array(nPts * radial * TUBE_STRIDE), TUBE_STRIDE);
  g.setAttribute("position", new THREE.InterleavedBufferAttribute(ib, 3, 0));
  g.setAttribute("aU", new THREE.InterleavedBufferAttribute(ib, 1, 3)); // TWIN-STRINGS: the cord coordinate
  g.setIndex(tubeIndex(nPts, radial));
  return g;
}
const tubeArray = (g) => g.attributes.position.data.array;

function tubeIndex(nPts, radial) {
  const ix = [];
  for (let i = 0; i + 1 < nPts; i++) {
    for (let j = 0; j < radial; j++) {
      const a = i * radial + j, b = i * radial + ((j + 1) % radial), c = (i + 1) * radial + j, d = (i + 1) * radial + ((j + 1) % radial);
      ix.push(a, c, b, b, c, d);
    }
  }
  return ix;
}

// ------------------------------------------------------------------ TWIN-STRINGS: how the cords look
// Gabriel 12-12: "get the strings in the twin looking like how the actual strings will be, with serving and all".
// cordLook(spec) turns GET /api/twin/string_spec's `look` (data/string_look.json, the one colour file) and the run
// diameters (data/string_spec.json, STR-SIZE) into, per role: L (mm, the far throat / string centre on u) and the zones
// along u, each { name, uEnd, d (mm), kind, pitch (thread diameter, 0 when bare), colour, rough, source }.
// null without a look in the answer (the cords are then drawn as before).
export const CORD_ZONES = 6;
export function cordLook(spec) {
  const look = spec?.look;
  if (!look?.runs) return null;
  const threads = look.threads || {}; // thread diameter (mm) by name: close-wound, one diameter per turn
  const out = {};
  for (const [role, lr] of Object.entries(look.runs)) {
    const run = spec.runs?.[role];
    if (!run || run.placeholder || !(lr.L_mm > 0) || !Array.isArray(lr.zones)) continue;
    const L = lr.L_mm;
    const cols = look.colours?.[role === "cable_secondary" ? "cable" : "primary"] || {};
    const at = (v) => (v === "inf" ? 1e9 : v === "L" ? L : typeof v === "string" && /^L-/.test(v) ? L - Number(v.slice(2)) : Number(v));
    const zones = lr.zones.slice(0, CORD_ZONES).map((z) => {
      const d = typeof z.d_mm === "number" ? z.d_mm : z.d_key === "bare" ? run.d_bare_mm : run.d_served_mm?.[z.d_key];
      const bare = z.kind === "bare";
      return {
        name: z.name, uEnd: at(z.u_end_mm), d: typeof d === "number" && d > 0 ? d : run.d_mm, kind: z.kind,
        pitch: bare ? 0 : threads[z.thread] || 0.432, thread: z.thread || null,
        colour: cols[z.colour] || "#151515", rough: bare ? look.sheen?.cord_roughness ?? 0.55 : look.sheen?.serving_roughness ?? 0.4,
        source: z.source || "assumed", d_label: z.d_label || (z.d_key ? `string_spec ${z.d_key}` : null),
      };
    });
    const edges = zones.slice(0, -1).map((z) => z.uEnd).filter((e) => e < 1e8);
    out[role] = { L, strands: lr.strands || 10, twist: look.detail?.strand_twist_mm_per_turn || 30, zones, edges };
  }
  return Object.keys(out).length ? out : null;
}
export function cordZone(run, u) {
  for (const z of run.zones) if (u < z.uEnd) return z;
  return run.zones[run.zones.length - 1];
}
// TWIN-STRINGS: the drawn points of a cord piece with two extra points DELTA either side of every zone edge (so a serving
// starts or ends in a 2 x DELTA step, not across a whole span), all on the same polyline (the centreline is unchanged).
// Always 2 points per edge of the run: an edge that is not on this piece puts its pair inside the piece's longest
// stretch instead, so the point count (and the geometry) stays the same from frame to frame.
const CORD_DELTA = 0.05;
function cordPoints(pts, u, edges) {
  const cum = cumLen3(pts), tot = cum[cum.length - 1];
  const ins = [];
  let spare = 0;
  for (const e of edges) {
    let at = null;
    for (let j = 1; j < u.length; j++) {
      const a = u[j - 1], b = u[j];
      if (a !== b && (a - e) * (b - e) <= 0) { at = cum[j - 1] + ((e - a) / (b - a)) * (cum[j] - cum[j - 1]); break; }
    }
    if (at === null) spare++;
    else ins.push(at - CORD_DELTA, at + CORD_DELTA);
  }
  for (let m = 0; m < spare; m++) { const at = (tot * (m + 1)) / (spare + 1); ins.push(at - CORD_DELTA, at + CORD_DELTA); }
  const eps = Math.min(2e-3, tot / 1e4);
  const S = ins.map((x) => {
    let v = Math.min(tot - eps, Math.max(eps, x));
    for (const c of cum) if (Math.abs(v - c) < eps) v = c + (v >= c ? eps : -eps);
    return v;
  }).sort((a, b) => a - b);
  const P = [], U = [];
  let j = 1, k = 0;
  for (let i = 0; i < pts.length; i++) {
    while (k < S.length && S[k] < cum[i]) {
      while (j < cum.length - 1 && cum[j] < S[k]) j++;
      const seg = cum[j] - cum[j - 1], t = seg > 0 ? (S[k] - cum[j - 1]) / seg : 0;
      P.push([0, 1, 2].map((c) => pts[j - 1][c] + t * (pts[j][c] - pts[j - 1][c])));
      U.push(u[j - 1] + t * (u[j] - u[j - 1]));
      k++;
    }
    P.push(pts[i]);
    U.push(u[i]);
  }
  while (k < S.length) { P.push(pts[pts.length - 1]); U.push(u[u.length - 1]); k++; } // not reached (S < tot)
  return { P, U };
}
function cumLen3(P) {
  const L = [0];
  for (let j = 1; j < P.length; j++) L.push(L[j - 1] + Math.hypot(P[j][0] - P[j - 1][0], P[j][1] - P[j - 1][1], (P[j][2] ?? 0) - (P[j - 1][2] ?? 0)));
  return L;
}

// The cord shader: MeshStandardMaterial with the zone colour and roughness by u, and a bump of either the twisted
// strands (bare: n strands on a helix of the twist pitch) or the close-wound serving thread (one thread diameter per
// turn), faded out where the pattern is finer than a pixel (no shimmer at whole-bow zoom). The angle round the tube
// comes from the vertex index (ring-major, `radial` per ring), so the only per-vertex input is u.
const CORD_VERT_HEAD = `attribute float aU;
uniform float uRadial;
varying float vU;
varying vec2 vCS;
`;
const CORD_FRAG_HEAD = `uniform float uZEnd[${CORD_ZONES}];
uniform vec3 uZCol[${CORD_ZONES}];
uniform float uZPitch[${CORD_ZONES}];
uniform float uZRough[${CORD_ZONES}];
uniform float uStrands;
uniform float uTwist;
varying float vU;
varying vec2 vCS;
float cordH;
float cordFade;
int cordZone(float u) {
  for (int i = 0; i < ${CORD_ZONES - 1}; i++) if (u < uZEnd[i]) return i;
  return ${CORD_ZONES - 1};
}
`;
function cordMaterial(run, radial) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 0, roughness: 0.5, side: THREE.DoubleSide });
  const n = run.zones.length;
  const pad = (f, v) => Array.from({ length: CORD_ZONES }, (_, i) => (i < n ? f(run.zones[i]) : v));
  const uniforms = {
    uRadial: { value: radial },
    uZEnd: { value: pad((z) => Math.min(z.uEnd, 1e9), 1e9) },
    uZCol: { value: pad((z) => new THREE.Color(z.colour), new THREE.Color(0x151515)) },
    uZPitch: { value: pad((z) => z.pitch, 0) },
    uZRough: { value: pad((z) => z.rough, 0.5) },
    uStrands: { value: run.strands },
    uTwist: { value: run.twist },
  };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, uniforms);
    sh.vertexShader = CORD_VERT_HEAD + sh.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
  vU = aU;
  float cordTh = 6.28318530718 * float(gl_VertexID % int(uRadial + 0.5)) / uRadial;
  vCS = vec2(cos(cordTh), sin(cordTh));`);
    sh.fragmentShader = CORD_FRAG_HEAD + sh.fragmentShader
      .replace("#include <color_fragment>", `#include <color_fragment>
  {
    int zi = cordZone(vU);
    float pitch = uZPitch[zi];
    float th = atan(vCS.y, vCS.x) / 6.28318530718;
    float fwU = fwidth(vU);
    float fwT = length(fwidth(vCS)) / 6.28318530718;
    if (pitch > 0.0) {
      float ph = vU / pitch + th;
      float f = 2.0 * fract(ph) - 1.0;
      cordH = 0.5 * pitch * sqrt(max(0.0, 1.0 - f * f));
      cordFade = 1.0 - smoothstep(0.12, 0.35, fwU / pitch);
    } else {
      float ph = uStrands * (th - vU / uTwist);
      float f = 2.0 * fract(ph) - 1.0;
      float w = 3.14159265 * 0.95 / uStrands;
      cordH = 0.5 * w * sqrt(max(0.0, 1.0 - f * f));
      cordFade = 1.0 - smoothstep(0.12, 0.35, max(fwT * uStrands, fwU * uStrands / uTwist));
    }
    float rel = cordH / max(1e-4, (pitch > 0.0 ? 0.5 * pitch : 0.5 * 3.14159265 * 0.95 / uStrands));
    vec3 col = uZCol[zi] * mix(1.0, 0.45 + 0.55 * rel, cordFade);
    // the step where a serving starts or ends: a fine dark ring at the zone edge
    float edge = 1e9;
    for (int i = 0; i < ${CORD_ZONES - 1}; i++) edge = min(edge, abs(vU - uZEnd[i]));
    col *= mix(1.0, 0.35, 1.0 - smoothstep(0.08, 0.2, edge));
    diffuseColor.rgb = col;
  }`)
      .replace("#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>
  roughnessFactor = uZRough[cordZone(vU)];`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
  if (cordFade > 0.0) {
    vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition);
    vec3 r1 = cross(sy, normal), r2 = cross(normal, sx);
    float det = dot(sx, r1) * faceDirection;
    vec2 dh = vec2(dFdx(cordH), dFdy(cordH)) * cordFade;
    vec3 grad = sign(det) * (dh.x * r1 + dh.y * r2);
    normal = normalize(abs(det) * normal - grad);
  }`);
  };
  m.customProgramCacheKey = () => `px2-cord-1-${CORD_ZONES}`;
  m.userData = { tube: true, sim: true, cord: true };
  return m;
}

// ------------------------------------------------------------------ animator
export class Animator {
  // parts: the viewer's S.parts; byNode: S.byNode; map: the part map JSON; group: scene group for tubes
  constructor({ map, byNode, group }) {
    this.map = map;
    this.byNode = byNode;
    this.group = group;
    this.rigid = {}; // part id -> { id, plane, cad, nodes: [part], animated, reason, M, basis, held }
    this.limbs = {}; // shape id -> rig
    this.tubes = {}; // shape id -> { mesh, line, n, diameter (string spec), cadDiameter, placeholder, basis, held }
    this.stringSpec = null; // GET /api/twin/string_spec (TWIN-UI2); null = the marked placeholder
    this.payload = null;
    this.src = {}; // pose/shape id -> per sample: index of the sample that supplies it (hold), or -1
    this.gaps = []; // { id, kind, i0, i1, u0, u1 }: samples where the contract gives no pose / shape
    this.state = { idx: null, held: [], notSim: [], cadPose: [] };
    this.rules = {}; // TWIN-UI4-C: parts turned by a stated display rule (not a sim): id -> { nodes, pivot, table, M, deg }
    this.movers = {}; // SMALL-MOVERS: the small parts on their contact rule: id -> { ...rule, nodes, M, value }
    this.boltX = null; // SMALL-MOVERS: () => x of the drawn bolt's rear face (mm), or null with no bolt drawn (viewer.js)
    this.tubeRadial = 16;
    this.look = "realistic";
    this.wrapGeo = null; // TWIN-GAB4: mechanism_geometry cam tracks (cam frame) + knob_eye (CAD-STR); null = no wrap drawn
    this.wraps = {}; // key -> { key, part: "cam" | "knob", kind, tb, side, mesh, n, points, length_mm, angle_deg }
    this.ends = {}; // TWIN-FIX4 item 4: key -> { key, kind, tb, side, mesh, n, points, wrap } (string end to its cam post eye)
    this.knobs = null; // side -> knob centre [x, y, z] of the mesh's CableKnob bodies (static parts)
    this.cordLook = null; // TWIN-STRINGS: cordLook(string spec) or null (cords drawn as before)
    this.plainCords = false; // TWIN-STRINGS: true under the effort and FE stress views (the cords keep today's colour)
    for (const [id, p] of Object.entries(map.parts)) {
      const nodes = p.nodes.map((n) => byNode[n]).filter(Boolean);
      const plane = Math.abs(p.cad_pose?.axis_B?.[2] ?? 0) > 0.5 ? "XY" : "XZ";
      // TWIN-COCK: ride_with (the iglidur cushions): with no pose of its own in the answer, the part moves with that part
      this.rigid[id] = { id, plane, cad: p.cad_pose, nodes, animated: p.animated === true, reason: p.reason || null, M: new THREE.Matrix4(), basis: "cad", held: false, rideWith: p.ride_with || null, displayRule: p.display_rule || null };
      for (const q of nodes) q.mesh.matrixAutoUpdate = false;
    }
    this.missingNodes = Object.values(map.parts).flatMap((p) => p.nodes).filter((n) => !byNode[n]);
  }

  // ---------------------------------------------------------------- setup on a payload
  // Called when contract v1 is loaded: hold tables and limb rigs (the rig needs the contract's
  // limb root point, the clamp exit, which is the first point of every limb shape).
  usePayload(payload) {
    this.payload = payload;
    const S = payload.samples;
    const ids = new Set();
    for (const s of S) {
      Object.keys(s.poses || {}).forEach((k) => ids.add(k));
      Object.keys(s.shapes || {}).forEach((k) => ids.add(k));
    }
    this.src = {};
    this.gaps = [];
    for (const id of ids) {
      const src = new Array(S.length).fill(-1);
      let last = -1;
      let gap = null;
      for (let i = 0; i < S.length; i++) {
        const has = !!(S[i].poses?.[id] || (S[i].shapes?.[id]?.points_B?.length >= 2 ? S[i].shapes[id] : null));
        if (has) {
          last = i;
          if (gap) {
            gap.i1 = i - 1;
            gap.u1 = S[i - 1].u;
            this.gaps.push(gap);
            gap = null;
          }
        } else if (!gap) gap = { id, kind: S[i].poses && id in (this.rigid) ? "pose" : "shape", i0: i, u0: S[i].u };
        src[i] = last;
      }
      if (gap) {
        gap.i1 = S.length - 1;
        gap.u1 = S[S.length - 1].u;
        this.gaps.push(gap);
      }
      this.src[id] = src;
    }
    this.buildLimbs();
    this.buildTubes();
    this.hideCadBolt();
  }

  // TOY-SHELL: Play hands the Animator a one-sample live payload (toy/live_sample.js), mutated in place every frame.
  // Nothing is rebuilt (usePayload would rebuild the limb rigs and tubes): the hold tables point every id at sample 0.
  // endLive() puts the timeline's payload and tables back.
  useLive(live) {
    if (!this._timeline) this._timeline = { payload: this.payload, src: this.src, gaps: this.gaps };
    const s = live.samples[0];
    this.payload = live;
    this.forgetPlaced();
    this.src = {};
    for (const k of Object.keys(s.poses || {})) this.src[k] = [0];
    for (const k of Object.keys(s.shapes || {})) if (s.shapes[k].points_B?.length >= 2) this.src[k] = [0];
    this.gaps = [];
  }

  // Play's live payload while Play is on, else null
  livePayload() {
    return this._timeline ? this.payload : null;
  }

  endLive() {
    if (!this._timeline) return;
    Object.assign(this, this._timeline);
    this._timeline = null;
    this.forgetPlaced();
  }

  // TOY-PERF: Play's fast path remembers what it placed; anything else that places a part makes it place it again
  forgetPlaced() {
    for (const r of [...Object.values(this.rigid), ...Object.values(this.rules), ...Object.values(this.movers)]) r._pm = null;
    this._liveShapes = undefined;
  }

  // TOY-PERF (for the tests): one signature per placed thing (rigid matrices, shapes' points)
  poseSigs() {
    const o = {};
    for (const r of [...Object.values(this.rigid), ...Object.values(this.rules)]) o[r.id ?? r.key] = Array.from(r.M.elements).join(",");
    for (const d of Object.values(this.movers)) o[d.id] = `${Array.from(d.M.elements).join(",")}|${d.sig ?? ""}`;
    return o;
  }

  // CAD-SYNC2: the CAD bolt and its printed fletch (Bolt_B250@B250, BoltFletch, in the CAD since BOLT-VANES) are static
  // CAD bodies at the rest pose. shot.js already draws that bolt, nock groove and vanes from the bolt sim's own meshes
  // and moves it with the payload, so the CAD copies stay hidden (as the twin was before they were in the mesh set).
  hideCadBolt() {
    for (const p of Object.values(this.byNode)) {
      if (!/^Bolt_B\d+|^BoltFletch$/.test(p.product || "")) continue;
      p.mesh.visible = false;
      if (p.edges) p.edges.visible = false;
      p.hiddenFor = "shot";
    }
  }

  pose(id, i) {
    const j = this.src[id]?.[i] ?? -1;
    return j >= 0 ? { pose: this.payload.samples[j].poses[id], from: j } : null;
  }

  shape(id, i) {
    const j = this.src[id]?.[i] ?? -1;
    return j >= 0 ? { shape: this.payload.samples[j].shapes[id], from: j } : null;
  }

  buildLimbs() {
    const L = this.map.limbs;
    if (!L?.shapes) return;
    const S = this.payload.samples;
    for (const [sid, node] of Object.entries(L.shapes)) {
      const p = this.byNode[node];
      const i0 = (this.src[sid] || []).findIndex((j) => j >= 0);
      if (!p || i0 < 0) continue;
      const side = sid.includes("left") ? "left" : "right";
      const tipPart = this.map.parts[`limb_tip_${side}`];
      const sh = S[i0].shapes[sid].points_B;
      const root = [sh[0][0], sh[0][1]];
      // root drift over the cycle: the contract's clamp exit should not move
      let rootDrift = 0;
      for (const s of S) {
        const q = s.shapes?.[sid]?.points_B?.[0];
        if (q) rootDrift = Math.max(rootDrift, Math.hypot(q[0] - root[0], q[1] - root[1]));
      }
      const g = p.mesh.geometry;
      // the rig is built on the CAD positions, kept once (a second payload must not see a bent limb)
      const first = !p.P0;
      if (first) p.P0 = Float32Array.from(g.attributes.position.array);
      else {
        g.attributes.position.array.set(p.P0);
        g.attributes.position.needsUpdate = true;
      }
      const b = p.info.bbox_B;
      const zc = (b[0][2] + b[1][2]) / 2;
      const loop = sectionLoop(g, zc);
      const tipStart = [tipPart.cad_pose.origin_B[0], tipPart.cad_pose.origin_B[1]];
      const cl = cadCentreline(loop, root, tipStart);
      const C = cl.points;
      const LC = cumLen(C);
      const pr = project2(C, LC, root[0], root[1]);
      const pt = project2(C, LC, tipStart[0], tipStart[1]);
      const stations = (P) => {
        const st = new Float64Array(P.length / 3), off = new Float64Array(P.length / 3);
        for (let v = 0; v < st.length; v++) {
          const q = project2(C, LC, P[3 * v], P[3 * v + 1]);
          st[v] = q.s;
          off[v] = q.n;
        }
        return { st, off };
      };
      if (first) {
        splitLimb(p, stations(p.P0).st, pr.s, pt.s);
        p.P0 = Float32Array.from(g.attributes.position.array);
      }
      const P0 = p.P0;
      const { st, off } = stations(P0);
      const tip = this.rigid[`limb_tip_${side}`];
      this.limbs[sid] = {
        sid, node, part: p, side, zc, P0, st, off, s0: pr.s, sT: pt.s, Lcad: pt.s - pr.s,
        rootGap: pr.d, tipGap: pt.d, rootDrift, thickness: cl.thickness, centreline: C, tip,
        nRoot: Array.from(st).filter((s) => s <= pr.s).length, nTip: Array.from(st).filter((s) => s >= pt.s).length,
        basis: "cad", held: false, Lsim: null,
        crownRoot: this.payload.build?.definition?.limb_root?.value === "crown_tpu", // simulated on the crown + TPU root
      };
      p.mesh.matrixAutoUpdate = false;
    }
  }

  buildTubes() {
    const body = this.map.string;
    if (!body?.bodies) return;
    for (const tb of Object.values(this.tubes)) {
      this.group.remove(tb.mesh, tb.line);
      tb.mesh.geometry.dispose();
    }
    this.tubes = {};
    for (const b of body.bodies) {
      const p = this.byNode[b.node];
      if (p && body.hide) {
        p.mesh.visible = false;
        if (p.edges) p.edges.visible = false;
        p.hiddenFor = "tube";
      }
      for (const sid of b.contract_shapes) {
        if (!this.src[sid]) continue;
        const mesh = new THREE.Mesh(new THREE.BufferGeometry(), this.tubeMaterial(true));
        mesh.name = `tube:${sid}`;
        mesh.userData = { tube: sid, role: b.role };
        const line = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineDashedMaterial({ color: AMBER, dashSize: 3, gapSize: 2, depthTest: false, transparent: true }));
        line.name = `tube-dash:${sid}`;
        line.renderOrder = 5;
        this.group.add(mesh, line);
        const run = stringRun(this.stringSpec, b.role);
        this.tubes[sid] = { sid, node: b.node, role: b.role, mesh, line, n: 0, diameter: run.d_mm, cadDiameter: b.diameter_mm, placeholder: run.placeholder, basis: null, held: false, points: null };
      }
    }
    this.buildWraps();
  }

  // ---------------------------------------------------------------- TWIN-GAB4 item 1: strings round the cams and knobs
  // The contract's string and cable shapes end at the cam tangent point (and the cable starts at the knob post). The
  // wrapped parts are drawn as their own tubes, so the contract tubes stay exactly the served shapes:
  //   - cam: the cam track the run solved with (GET mechanism_geometry cam.primary / cam.cable, cam frame, left cam;
  //     the right cam is its y-mirror), from the tangent station of this frame's shape to the track's anchor end
  //     (index 0: draw_force's s_wrap is the track's arc length from there), placed by this frame's contract pose
  //     cam_<side> (the pose that moves the cam mesh), at the z of the shape's last point;
  //   - knob: the cable's eye round its CableKnob (mechanism_geometry knob_eye from CAD-STR: groove radius, throat
  //     distance on the span line, eye z step), about the centre of the mesh's own knob body, opened toward this
  //     frame's cam tangent point.
  setWrapGeometry(mg) {
    this.wrapGeo = mg?.cam?.primary?.length > 1 && mg?.cam?.cable?.length > 1
      ? { primary: mg.cam.primary, cable: mg.cam.cable, knob: mg.knob_eye || null, ends: mg.cam_ends || null } : null;
    this.buildWraps();
  }

  buildWraps() {
    for (const w of Object.values(this.wraps)) {
      this.group.remove(w.mesh);
      w.mesh.geometry.dispose();
    }
    this.wraps = {};
    for (const e of Object.values(this.ends || {})) {
      this.group.remove(e.mesh);
      e.mesh.geometry.dispose();
    }
    this.ends = {};
    if (!this.wrapGeo) return;
    for (const tb of Object.values(this.tubes)) {
      const side = tb.sid.endsWith("_left") ? "left" : tb.sid.endsWith("_right") ? "right" : null;
      const kind = tb.role === "string_primary" ? "primary" : tb.role === "cable_secondary" ? "cable" : null;
      if (!side || !kind) continue;
      const list = [{ key: `wrap:${tb.sid}`, part: "cam" }];
      if (kind === "cable" && this.wrapGeo.knob && this.knobCentre(side)) list.push({ key: `knob:${tb.sid}`, part: "knob" });
      for (const w of list) {
        const mesh = new THREE.Mesh(new THREE.BufferGeometry(), this.tubeMaterial(true));
        mesh.name = `tube:${w.key}`;
        mesh.userData = { wrapOf: tb.sid, part: w.part };
        mesh.visible = false;
        this.group.add(mesh);
        this.wraps[w.key] = { ...w, kind, tb, side, mesh, n: 0, points: null, length_mm: null, angle_deg: null };
      }
      // TWIN-FIX4 item 4: the string's end past the track (CAD-STR), to its eye round the cam post. Kept out of
      // this.wraps so the wrap tubes (and their length check against the string model) are unchanged.
      if (this.wrapGeo.ends?.[kind]) {
        const mesh = new THREE.Mesh(new THREE.BufferGeometry(), this.tubeMaterial(true));
        mesh.name = `tube:end:${tb.sid}`;
        mesh.userData = { endOf: tb.sid, part: "cam_end" };
        mesh.visible = false;
        this.group.add(mesh);
        this.ends[`end:${tb.sid}`] = { key: `end:${tb.sid}`, kind, tb, side, mesh, n: 0, points: null, wrap: `wrap:${tb.sid}` };
      }
    }
  }

  // Centre of the mesh's CableKnob body on this side (static part: its CAD placement), or null.
  knobCentre(side) {
    if (!this.knobs) {
      this.knobs = {};
      const box = new THREE.Box3(), c = new THREE.Vector3();
      for (const [node, p] of Object.entries(this.byNode)) {
        if (!/cableknob/i.test(node) || !p.mesh?.geometry) continue;
        p.mesh.geometry.computeBoundingBox();
        box.copy(p.mesh.geometry.boundingBox).applyMatrix4(p.mesh.matrixWorld).getCenter(c);
        this.knobs[c.y >= 0 ? "left" : "right"] = [c.x, c.y, c.z];
      }
    }
    return this.knobs[side] || null;
  }

  camPose(side, i, bl) {
    const id = `cam_${side}`;
    const got = this.pose(id, i);
    if (!got) return null;
    if (bl && got.from === i) {
      const pa = this.payload.samples[bl.a.idx].poses?.[id], pb = this.payload.samples[bl.b.idx].poses?.[id];
      if (pa && pb) return blendPose(pa, pb, bl.t);
    }
    return got.pose;
  }

  updateWraps(i, bl) {
    for (const w of Object.values(this.wraps)) {
      const tb = w.tb;
      const pts = this.wrapsOn !== false && tb.mesh.visible && tb.points?.length >= 2 ? (w.part === "cam" ? this.camWrap(w, i, bl) : this.knobEye(w)) : null;
      if (!pts) {
        w.mesh.visible = false;
        w.points = null;
        continue;
      }
      if ((w.n !== pts.length || w.d !== tb.diameter) && !this.cordLook?.[tb.role]) {
        w.mesh.geometry.dispose();
        w.mesh.geometry = tubeGeometry(pts.length, this.tubeRadial);
        w.n = pts.length;
        w.d = tb.diameter;
      }
      const g = w.mesh.geometry;
      if (!this.cordLook?.[tb.role]) { // TWIN-STRINGS: with the cord look, dressCords writes the rings (one write a frame)
        tubePositions(pts, tb.diameter / 2, this.tubeRadial, tubeArray(g));
        g.attributes.position.needsUpdate = true;
        g.computeVertexNormals();
        g.computeBoundingSphere();
      }
      w.mesh.material = tb.mesh.material; // same look and basis as the string it belongs to
      w.mesh.visible = true;
      w.points = pts;
    }
    for (const e of Object.values(this.ends || {})) {
      const w = this.wraps[e.wrap];
      const pts = w && w.points && w.mesh.visible ? this.camEnd(e, w) : null;
      if (!pts) {
        e.mesh.visible = false;
        e.points = null;
        continue;
      }
      if ((e.n !== pts.length || e.d !== e.tb.diameter) && !this.cordLook?.[e.tb.role]) {
        e.mesh.geometry.dispose();
        e.mesh.geometry = tubeGeometry(pts.length, this.tubeRadial);
        e.n = pts.length;
        e.d = e.tb.diameter;
      }
      const g = e.mesh.geometry;
      if (!this.cordLook?.[e.tb.role]) {
        tubePositions(pts, e.tb.diameter / 2, this.tubeRadial, tubeArray(g));
        g.attributes.position.needsUpdate = true;
        g.computeVertexNormals();
        g.computeBoundingSphere();
      }
      e.mesh.material = e.tb.mesh.material;
      e.mesh.visible = true;
      e.points = pts;
    }
  }

  // TWIN-FIX4 item 4 (Gabriel 12-11): the string from the track's anchor end (index 0, where the cam wrap and the
  // string model's wrap end) to its eye on the cam post, in the cam frame from CAD-STR (server cam_ends): the CAD
  // path past the track (primary: the R9.836 turn and the straight to the throat), its start shifted onto the served
  // track's end and the shift faded to 0 at the throat; then the eye: tangent legs from the throat to the post circle
  // and the arc round its far side (as the knob eye). Placed by the same cam pose as the wrap, mirrored for the right.
  camEnd(e, w) {
    const E = this.wrapGeo.ends[e.kind], tr = this.wrapGeo[e.kind];
    if (!E || !tr || !w.M) return null;
    const t0 = tr[0], T = E.tail || [], Kc = E.post_c, r = E.post_r;
    const F = E.throat_at_track_end ? [t0[0], t0[1]] : E.throat; // cable: the eye starts at the model's anchor
    const C = [[t0[0], t0[1]]];
    if (E.throat_at_track_end) {
      e.shift_mm = Math.hypot(t0[0] - E.throat[0], t0[1] - E.throat[1]); // model anchor to the CAD throat
    } else if (T.length) {
      const dx = t0[0] - T[0][0], dy = t0[1] - T[0][1];
      const L = [0];
      for (let j = 1; j < T.length; j++) L.push(L[j - 1] + Math.hypot(T[j][0] - T[j - 1][0], T[j][1] - T[j - 1][1]));
      const tot = L[L.length - 1] || 1;
      for (let j = 1; j < T.length; j++) C.push([T[j][0] + dx * (1 - L[j] / tot), T[j][1] + dy * (1 - L[j] / tot)]);
      e.shift_mm = Math.hypot(dx, dy);
    } else {
      C.push([F[0], F[1]]);
      e.shift_mm = 0;
    }
    e.lead_n = C.length; // points up to the throat
    let ux = F[0] - Kc[0], uy = F[1] - Kc[1];
    const d = Math.hypot(ux, uy) || 1;
    ux /= d;
    uy /= d;
    const beta = Math.acos(Math.min(1, r / d)), a0 = Math.atan2(uy, ux), nArc = 40;
    for (let j = 0; j <= nArc; j++) {
      const a = a0 + beta + (2 * Math.PI - 2 * beta) * (j / nArc);
      C.push([Kc[0] + r * Math.cos(a), Kc[1] + r * Math.sin(a)]);
    }
    C.push([F[0], F[1]]);
    const sg = w.sg, z = w.z, v = new THREE.Vector3();
    const out = C.map((p) => {
      v.set(p[0], sg * p[1], 0).applyMatrix4(w.M);
      return [v.x, v.y, z];
    });
    v.set(Kc[0], sg * Kc[1], 0).applyMatrix4(w.M);
    e.post_B = [v.x, v.y, z];
    e.post_r = r;
    e.length_mm = polyLen(out);
    return out;
  }

  // Numbers of the string ends as drawn at the last update (TWIN-FIX4 item 4).
  endReport() {
    const out = {};
    for (const e of Object.values(this.ends || {})) {
      const P = e.points, w = this.wraps[e.wrap];
      out[e.key] = {
        side: e.side, kind: e.kind, visible: e.mesh.visible, n: P ? P.length : 0, drawn_mm: P ? e.length_mm : null,
        first: P ? P[0] : null, wrap_last: w && w.points ? w.points[w.points.length - 1] : null,
        throat: P ? P[e.lead_n - 1] : null, post_B: P ? e.post_B : null, post_r: P ? e.post_r : null,
        eye: P ? P.slice(e.lead_n, P.length - 1) : null, shift_mm: P ? e.shift_mm : null,
      };
    }
    return { idx: this.state.idx, ends: out };
  }

  // Numbers of the wraps as drawn at the last update (no screenshots needed to check them).
  wrapReport() {
    const out = {};
    for (const w of Object.values(this.wraps)) {
      const P = w.points;
      out[w.key] = {
        part: w.part, side: w.side, kind: w.kind, visible: w.mesh.visible, n: P ? P.length : 0,
        drawn_mm: P ? w.length_mm : null, model_mm: P ? w.track_len_mm : null, angle_deg: P ? w.angle_deg : null,
        offset_mm: P ? w.offset_mm : null, first: P ? P[0] : null, last: P ? P[P.length - 1] : null,
        shape_end: w.tb.points ? (w.part === "cam" ? w.tb.points[w.tb.points.length - 1] : w.tb.points[0]) : null,
        pose: P && w.pose ? { origin_B: w.pose.origin_B, angle_deg: w.pose.angle_deg } : null,
        sim_post: w.part === "knob" ? w.tb.simPost || null : undefined,
        throat: P && w.part === "knob" ? w.throat : undefined, knob_centre: P && w.part === "knob" ? w.knob_centre : undefined,
      };
    }
    return { idx: this.state.idx, wraps: out };
  }

  // Cam wrap: the track from this frame's tangent station to its anchor end, resampled to a fixed count by arc length.
  camWrap(w, i, bl) {
    const pose = this.camPose(w.side, i, bl);
    const tr = this.wrapGeo[w.kind];
    if (!pose || !tr) return null;
    const sg = w.side === "right" ? -1 : 1;
    const tp = w.tb.points[w.tb.points.length - 1];
    w.pose = pose; // the pose used (held from an earlier sample where this one has none, as the cam mesh)
    const M = poseMatrix(pose), Mi = M.clone().invert();
    w.M = M; // TWIN-FIX4 item 4: the string end (camEnd) is placed by the same pose, side and plane
    w.sg = sg;
    w.z = tp[2];
    const q = new THREE.Vector3(tp[0], tp[1], pose.origin_B[2]).applyMatrix4(Mi);
    const qx = q.x, qy = sg * q.y;
    let best = Infinity, k = 0, f = 0;
    for (let j = 0; j + 1 < tr.length; j++) {
      const ax = tr[j][0], ay = tr[j][1], dx = tr[j + 1][0] - ax, dy = tr[j + 1][1] - ay;
      const L2 = dx * dx + dy * dy || 1e-12;
      const t = Math.min(1, Math.max(0, ((qx - ax) * dx + (qy - ay) * dy) / L2));
      const ex = ax + t * dx - qx, ey = ay + t * dy - qy, d2 = ex * ex + ey * ey;
      if (d2 < best) { best = d2; k = j; f = t; }
    }
    // cam-frame polyline: tangent station, then back along the track to index 0
    const C = [[tr[k][0] + f * (tr[k + 1][0] - tr[k][0]), tr[k][1] + f * (tr[k + 1][1] - tr[k][1])]];
    for (let j = k; j >= 0; j--) C.push(tr[j]);
    let len = 0, turn = 0;
    for (let j = 1; j < C.length; j++) len += Math.hypot(C[j][0] - C[j - 1][0], C[j][1] - C[j - 1][1]);
    for (let j = 2; j < C.length; j++) {
      const a0 = Math.atan2(C[j - 1][1] - C[j - 2][1], C[j - 1][0] - C[j - 2][0]), a1 = Math.atan2(C[j][1] - C[j - 1][1], C[j][0] - C[j - 1][0]);
      if (Math.hypot(C[j - 1][0] - C[j - 2][0], C[j - 1][1] - C[j - 2][1]) < 1e-9) continue;
      let da = a1 - a0;
      da -= 2 * Math.PI * Math.round(da / (2 * Math.PI));
      turn += da;
    }
    w.track_len_mm = len; // the track's own arc length (the model's s_wrap on the served track)
    w.angle_deg = Math.abs(THREE.MathUtils.radToDeg(turn));
    w.offset_mm = Math.sqrt(best); // tangent point of the shape to the served track
    const R = resample(C, WRAP_N);
    const v = new THREE.Vector3();
    const out = R.map((p) => {
      v.set(p[0], sg * p[1], 0).applyMatrix4(M);
      return [v.x, v.y, tp[2]];
    });
    w.length_mm = polyLen(out);
    return out;
  }

  // Knob eye: throat on the line knob centre -> cam tangent point, tangent legs to the groove circle, arc round the
  // far side (the CAD-STR teardrop, rigid: its length is the CAD-STR knob_eye_loop).
  knobEye(w) {
    const P = w.tb.points;
    const th = this.knobThroat(w.side, P[P.length - 1], w.tb.simPost || P[0]);
    if (!th) return null;
    const { K, F, ux, uy, z } = th, e = this.wrapGeo.knob;
    const d = e.throat_mm, r = e.r_mm, beta = Math.acos(Math.min(1, r / d));
    const a0 = Math.atan2(uy, ux);
    const out = [F];
    const nArc = WRAP_N - 2;
    for (let j = 0; j <= nArc; j++) {
      const a = a0 + beta + (2 * Math.PI - 2 * beta) * (j / nArc);
      out.push([K[0] + r * Math.cos(a), K[1] + r * Math.sin(a), z]);
    }
    out.push([...F]);
    w.length_mm = polyLen(out);
    w.track_len_mm = e.loop_mm;
    w.angle_deg = 360 - 2 * THREE.MathUtils.radToDeg(beta);
    const sp = w.tb.simPost || P[0];
    w.offset_mm = Math.hypot(K[0] - sp[0], K[1] - sp[1]); // mesh knob centre to the contract's cable post (sim)
    w.throat = F;
    w.knob_centre = K;
    return out;
  }

  // TWIN-FIX4 item 0 (Gabriel 12-11): the eye's throat, where the cable's free span leaves the eye. The eye turns
  // about the knob, so its throat lies on the line knob centre -> cam tangent point T, throat_mm out from the centre,
  // at the eye's CAD height (CAD-STR Path_EyeKnob z, the knob groove's mid-plane). Both the eye and the drawn cable
  // leg start there, so loop, line and knob groove are one cable. null without the knob mesh or the CAD-STR eye.
  knobThroat(side, T, post) {
    const K = this.knobCentre(side), e = this.wrapGeo?.knob;
    if (!K || !e || !T) return null;
    let ux = T[0] - K[0], uy = T[1] - K[1];
    const un = Math.hypot(ux, uy) || 1;
    ux /= un; uy /= un;
    const z = typeof e.z_mm === "number" ? e.z_mm : (post ? post[2] : T[2]) + (e.dz_mm || 0);
    return { K, ux, uy, z, F: [K[0] + e.throat_mm * ux, K[1] + e.throat_mm * uy, z] };
  }

  // TWIN-UI2: the strings' diameters from the string spec (stringRun); the next frame redraws the tubes with them.
  setStringSpec(spec) {
    this.stringSpec = spec || null;
    this.cordLook = cordLook(this.stringSpec);
    this._cm = {};
    for (const tb of Object.values(this.tubes)) {
      const run = stringRun(this.stringSpec, tb.role);
      tb.diameter = run.d_mm;
      tb.placeholder = run.placeholder;
      tb.n = -1; // force the geometry to be rebuilt at the new radius
    }
  }

  tubeMaterial(sim, role = null) {
    // TWIN-STRINGS: the served / stranded cord look, realistic look only, not under the effort and FE views
    // (plainCords). An assumed shape (the mirrored -Y half) keeps its translucency and dashed line, with the cord look.
    const run = role && this.cordLook?.[role];
    if (run && this.look === "realistic" && !this.plainCords) {
      this._cm ||= {};
      const ck = `${role}:${sim}`;
      if (!this._cm[ck]) {
        const m = cordMaterial(run, this.tubeRadial);
        if (!sim) {
          m.transparent = true;
          m.opacity = 0.4;
          m.depthWrite = false;
          m.userData.sim = false;
        }
        this._cm[ck] = m;
      }
      return this._cm[ck];
    }
    const key = `${this.look}:${sim}`;
    this._tm ||= {};
    if (!this._tm[key]) {
      const m = new THREE.MeshStandardMaterial({ color: new THREE.Color(0.93, 0.93, 0.9), metalness: 0, roughness: 0.85, side: THREE.DoubleSide });
      if (!sim) {
        m.transparent = true;
        m.opacity = 0.4;
        m.depthWrite = false;
      }
      m.userData = { tube: true, sim };
      this._tm[key] = m;
    }
    return this._tm[key];
  }

  setLook(look) {
    this.look = "realistic"; // TWIN-CLEAN-UI: the only look
    this.restyleCords();
  }

  // TWIN-STRINGS: the effort and FE stress views keep the cords' plain colour of today (viewer.js applyAppearance).
  setPlainCords(on) {
    if (this.plainCords === !!on) return;
    this.plainCords = !!on;
    this.restyleCords();
  }

  restyleCords() {
    for (const tb of Object.values(this.tubes)) tb.mesh.material = this.tubeMaterial(isSim(tb.basis), tb.role);
    for (const w of Object.values(this.wraps)) w.mesh.material = w.tb.mesh.material;
    for (const e of Object.values(this.ends || {})) e.mesh.material = e.tb.mesh.material;
  }

  // ---------------------------------------------------------------- per frame
  // cur: frameAt() result ({ frameIndex, blend: {a, b, t} | null }); drawFrame: blended frame.
  // TOY-PERF: opts { live: true, shapes } is Play's frame (toy/mode.js through viewer.js applyLive): parts whose matrix
  // did not change are not placed again, the bow's shapes (limbs, strings, cables, wraps, cords) are not redrawn while
  // `shapes` (the live sample's bow serial) is the one last drawn, and normals / bounds come from fast_normals.js (three's
  // arithmetic, same result). Without opts (the timeline) this is the update as it was. PLAY-FIRST-PULL-SMOOTH:
  // opts.full (Play's forced redraw, once per FE field that lands) places and redraws everything, as without opts, with
  // the same fast normals, bounds and kept geometries: three's cost 15 to 40 ms in each such frame.
  update(cur, drawFrame, opts = null) {
    if (!this.payload || !cur || cur.frameIndex === undefined || cur.frameIndex === null) return this.reset();
    const fast = !!(opts && opts.live && this._timeline);
    this._fast = fast;
    const all = !fast || !!opts.full;
    this._placed = all ? null : [];
    try {
      return this.updateInner(cur, drawFrame, all ? null : opts);
    } finally {
      this.lastPlaced = this._placed;
      this._placed = null;
      this._fast = false;
    }
  }

  updateInner(cur, drawFrame, opts) {
    const i = cur.frameIndex;
    const bl = cur.blend;
    const held = [];
    const notSim = [];
    const cadPose = [];
    for (const r of Object.values(this.rigid)) {
      r.angle = null;
      if (!r.animated && !r.display) {
        r.M.identity();
        r.basis = "static";
        this.applyRigid(r);
        continue;
      }
      const got = this.pose(r.id, i);
      const par = !got && r.rideWith ? this.rigid[r.rideWith] : null;
      if (par && par.basis !== "cad") {
        // map order puts the carriage before the cushions, so its matrix of this frame is set
        r.M.copy(par.M);
        r.basis = par.basis;
        r.held = par.held;
        r.angle = null;
        this.applyRigid(r);
        continue;
      }
      if (!got) {
        r.M.identity();
        r.basis = "cad";
        r.held = false;
        cadPose.push(r.id);
        this.applyRigid(r);
        continue;
      }
      let pose = got.pose;
      if (bl && got.from === i) {
        const ia = bl.a.idx, ib = bl.b.idx;
        const pa = this.payload.samples[ia].poses?.[r.id];
        const pb = this.payload.samples[ib].poses?.[r.id];
        if (pa && pb) pose = blendPose(pa, pb, bl.t);
      }
      r.held = got.from !== i;
      r.basis = r.held ? "held" : pose.basis;
      if (r.held) held.push(r.id);
      else if (!isSim(pose.basis)) notSim.push(`${r.id} (${pose.basis})`);
      r.angle = pose.angle_deg; // the drawn (blended) contract angle, read by the display rules below
      r.M.copy(deltaMatrix(pose, r.display ? r.display.cad : r.cad));
      this.applyRigid(r);
    }
    for (const d of Object.values(this.rules)) this.applyRule(d);
    this.applyMovers();
    const skipShapes = !!opts && opts.shapes !== undefined && opts.shapes === this._liveShapes && this._shapeState;
    this._liveShapes = opts ? opts.shapes : undefined;
    if (skipShapes) {
      held.push(...this._shapeState.held);
      notSim.push(...this._shapeState.notSim);
      cadPose.push(...this._shapeState.cadPose);
      this.state = { idx: i, held, notSim, cadPose };
      return this.state;
    }
    const n0 = { held: held.length, notSim: notSim.length, cadPose: cadPose.length };
    for (const lb of Object.values(this.limbs)) {
      const got = this.shape(lb.sid, i);
      if (!got) {
        this.restoreLimb(lb);
        cadPose.push(lb.sid);
        continue;
      }
      let pts = got.shape.points_B;
      if (got.from === i && drawFrame?.polylines?.[lb.sid]) pts = drawFrame.polylines[lb.sid];
      lb.held = got.from !== i;
      lb.basis = lb.held ? "held" : got.shape.basis;
      if (lb.held) held.push(lb.sid);
      else if (!isSim(lb.basis)) notSim.push(`${lb.sid} (${lb.basis})`);
      this.deformLimb(lb, pts);
    }
    for (const tb of Object.values(this.tubes)) {
      const got = this.shape(tb.sid, i);
      if (!got) {
        tb.mesh.visible = tb.line.visible = false;
        cadPose.push(tb.sid);
        continue;
      }
      let pts = got.shape.points_B;
      if (got.from === i && drawFrame?.polylines?.[tb.sid]) pts = drawFrame.polylines[tb.sid];
      tb.held = got.from !== i;
      tb.basis = tb.held ? "held" : got.shape.basis;
      if (tb.held) held.push(tb.sid);
      else if (!isSim(tb.basis)) notSim.push(`${tb.sid} (${tb.basis})`);
      // TWIN-FIX4 item 0: with the knob eye drawn, the cable leg starts at the eye's throat on the CAD knob (the
      // contract leg starts at draw_force's point post; tb.simPost keeps it for the reports).
      tb.simPost = null;
      if (tb.role === "cable_secondary" && this.wrapsOn !== false && pts.length >= 2 && this.wrapGeo?.knob) {
        const side = tb.sid.endsWith("_left") ? "left" : tb.sid.endsWith("_right") ? "right" : null;
        const th = side ? this.knobThroat(side, pts[pts.length - 1], pts[0]) : null;
        if (th) {
          tb.simPost = [...pts[0]];
          pts = [th.F, ...pts.slice(1)];
        }
      }
      this.drawTube(tb, pts, this.payload.samples[got.from]);
    }
    this.updateWraps(i, bl);
    this.dressCords();
    this._shapeState = { held: held.slice(n0.held), notSim: notSim.slice(n0.notSim), cadPose: cadPose.slice(n0.cadPose) };
    this.state = { idx: i, held, notSim, cadPose };
    return this.state;
  }

  applyRigid(r) {
    if (this._placed) {
      // TOY-PERF, Play: a part whose matrix is the one it was last placed with stays where it is
      const e = r.M.elements;
      let q = r._pm, same = !!q;
      for (let k = 0; same && k < 16; k++) same = q[k] === e[k];
      if (same) return;
      if (!q) q = r._pm = new Float64Array(16);
      for (let k = 0; k < 16; k++) q[k] = e[k];
      this._placed.push(r.id ?? r.key);
    } else r._pm = null;
    for (const p of r.nodes) {
      p.mesh.matrix.copy(r.M);
      p.mesh.matrixWorld.copy(r.M); // partsRoot is the identity
      if (p.edges) p.edges.matrix.copy(r.M);
    }
  }

  deformLimb(lb, pts) {
    const C = pts.map((p) => [p[0], p[1]]);
    const LS = cumLen(C);
    lb.Lsim = LS[LS.length - 1];
    lb.posed = { C, LS, T: nodeTangents(C), k: lb.Lsim / lb.Lcad }; // LIMB-ROOT-TWIN: the root/tip overlays reuse it
    // CAD-TOUCH: the crown is on the inside of the limb's bend, so the offset goes against the shape's turning
    // (left normal times minus the sign of cross(first tangent, last tangent)).
    const n0 = C.length - 1;
    const tx0 = C[1][0] - C[0][0], ty0 = C[1][1] - C[0][1];
    const tx1 = C[n0][0] - C[n0 - 1][0], ty1 = C[n0][1] - C[n0 - 1][1];
    lb.posed.crownSign = lb.crownRoot ? 0 : -Math.sign(tx0 * ty1 - ty0 * tx1) || 0;
    lb.posed.root = lb.crownRoot ? rootBend(this.cadLimbPoint(lb, lb.s0, 0), C[0], lb.posed.T[0]) : null;
    lb.poseSerial = (lb.poseSerial || 0) + 1;
    const pos = lb.part.mesh.geometry.attributes.position;
    this.poseLimbPoints(lb, lb.P0, lb.st, lb.off, pos.array);
    pos.needsUpdate = true;
    const g = lb.part.mesh.geometry;
    if (this._fast) {
      fastVertexNormals(g);
      fastBounds(g, true);
    } else {
      g.computeVertexNormals();
      g.computeBoundingSphere();
      g.computeBoundingBox();
    }
    lb.part.mesh.matrix.identity();
    lb.part.mesh.matrixWorld.identity();
  }

  // The limb rule on any points given at the CAD pose by station st (on the CAD centreline) and offset off:
  // root (st <= s0) stays (crown + TPU root: rootBend), tip (st >= sT) rides the limb-tip pose, the free length is
  // re-placed on the shape.
  // LIMB-ROOT-TWIN: the limb mesh and the root / tip overlays (fe_limb_root.js) go through this one rule.
  poseLimbPoints(lb, P0, st, off, a) {
    const ps = lb.posed;
    if (!ps) {
      a.set(P0);
      return;
    }
    const { C, LS, T, k, crownSign, root } = ps;
    const Mt = lb.tip?.M;
    const e = Mt ? Mt.elements : null;
    for (let v = 0; v < st.length; v++) {
      const s = st[v];
      const x0 = P0[3 * v], y0 = P0[3 * v + 1], z0 = P0[3 * v + 2];
      if (s <= lb.s0) {
        a[3 * v] = x0;
        a[3 * v + 1] = y0;
        a[3 * v + 2] = z0;
        if (root) {
          const dx = x0 - root.x0, dy = y0 - root.y0, { nx, ny } = root;
          const x = root.L + dx * ny - dy * nx, bent = x > 0 ? root.b * x * x : 0;
          const n = (root.a + bent) * x, t = -(root.a + 3 * bent) * (dx * nx + dy * ny); // the section turns with the slope
          a[3 * v] += n * nx + t * ny;
          a[3 * v + 1] += n * ny - t * nx;
        }
      } else if (s >= lb.sT && e) {
        a[3 * v] = e[0] * x0 + e[4] * y0 + e[8] * z0 + e[12];
        a[3 * v + 1] = e[1] * x0 + e[5] * y0 + e[9] * z0 + e[13];
        a[3 * v + 2] = e[2] * x0 + e[6] * y0 + e[10] * z0 + e[14];
      } else {
        const sd = Math.min(lb.Lsim, (s - lb.s0) * k);
        const q = along(C, LS, T, sd);
        const n = off[v] + (crownSign ? crownSign * limbCrownOffset(sd) : 0); // CAD-TOUCH crown clearance
        a[3 * v] = q[0] + n * q[2];
        a[3 * v + 1] = q[1] + n * q[3];
        a[3 * v + 2] = z0;
      }
    }
  }

  // LIMB-ROOT-TWIN: the CAD-pose point at station st (on the CAD centreline, extended straight past its ends) and
  // left-normal offset off: [x, y, nx, ny].
  cadLimbPoint(lb, st, off) {
    if (!lb._cad) {
      const C = lb.centreline;
      lb._cad = { C, L: cumLen(C), T: nodeTangents(C) };
    }
    const { C, L, T } = lb._cad;
    const q = along(C, L, T, st);
    return [q[0] + off * q[2], q[1] + off * q[3], q[2], q[3]];
  }

  restoreLimb(lb) {
    lb.posed = null;
    lb.poseSerial = (lb.poseSerial || 0) + 1;
    const pos = lb.part.mesh.geometry.attributes.position;
    pos.array.set(lb.P0);
    pos.needsUpdate = true;
    lb.part.mesh.geometry.computeVertexNormals();
    lb.part.mesh.geometry.computeBoundingSphere();
    lb.basis = "cad";
    lb.held = false;
  }

  // STR-SEAT: `sample` is the cycle sample the shape comes from. Its seat channel (string_seat: "sliders" while the
  // carriage holds the string, "nut" once latched, null at brace / free / in the shot; string_seat_width_mm and the
  // kink of the served cord's centreline) is kept on the primary string's tube. The shape itself is already drawn on
  // that seat (core/cycle_adapters.py: centre run, arc round the plates' outer edges or the nut's roll-out, legs).
  drawTube(tb, pts, sample = null) {
    const sc = sample?.scalars || {};
    const seat = tb.role === "string_primary" ? sc.string_seat?.value ?? null : null;
    tb.seat = seat ? {
      name: seat,
      width_mm: sc.string_seat_width_mm?.value ?? null,
      edge_y_B: sc.string_seat_edge_y_B?.value ?? null,
      kink_y_B: sc.string_seat_kink_y_B?.value ?? null,
      kink_r_mm: sc.string_seat_kink_r_mm?.value ?? null,
      held: sample ? tb.held : false,
    } : null;
    tb.mesh.userData.seat = tb.seat;
    const n = pts.length;
    if (n < 2) {
      tb.mesh.visible = tb.line.visible = false;
      return;
    }
    if (tb.n !== n && !this.cordLook?.[tb.role]) {
      if (this._fast) tb.mesh.geometry = this.cachedGeometry(tb, tb.mesh.geometry, n);
      else {
        tb.mesh.geometry.dispose();
        tb.mesh.geometry = tubeGeometry(n, this.tubeRadial);
      }
      tb.n = n;
    }
    const g = tb.mesh.geometry;
    if (!this.cordLook?.[tb.role]) { // TWIN-STRINGS: dressCords writes the rings after the wraps (one write a frame)
      tubePositions(pts, tb.diameter / 2, this.tubeRadial, tubeArray(g));
      g.attributes.position.needsUpdate = true;
      if (this._fast) {
        fastVertexNormals(g);
        fastBounds(g, false);
      } else {
        g.computeVertexNormals();
        g.computeBoundingSphere();
      }
    }
    const sim = isSim(tb.basis);
    tb.mesh.material = this.tubeMaterial(sim, tb.role);
    tb.mesh.visible = true;
    tb.points = pts.map((p) => [...p]);
    // assumed shapes (mirrored, held, adapter): translucent tube with an amber dashed centre line
    tb.line.visible = !sim;
    if (!sim && this._fast) this.lineInPlace(tb.line, pts);
    else if (!sim) {
      tb.line.geometry.dispose();
      tb.line.geometry = new THREE.BufferGeometry().setFromPoints(pts.map((p) => new THREE.Vector3(...p)));
      tb.line.computeLineDistances();
    }
  }

  // TOY-PERF, Play: a tube's geometry per point count, kept (the string goes from 2 to 10 points at the catch and back):
  // after the first pull and release nothing new is made. The geometry left is kept in the cache, not disposed.
  cachedGeometry(o, old, n) {
    const C = (o._geoCache ||= new Map());
    const pos = old?.attributes?.position;
    if (pos) C.set(pos.count / this.tubeRadial, old);
    let g = C.get(n);
    if (!g) {
      g = tubeGeometry(n, this.tubeRadial);
      C.set(n, g);
    }
    return g;
  }

  // TOY-PERF, Play: the amber dashed centre line rewritten in its own buffers (three's setFromPoints and
  // computeLineDistances make new ones every frame); same values: float32 points, distances summed from them
  lineInPlace(line, pts) {
    const n = pts.length;
    let g = line.geometry;
    const pa = g.attributes.position;
    if (!pa || pa.count !== n || pa.isInterleavedBufferAttribute) {
      const C = (line._geoCache ||= new Map());
      if (pa && !pa.isInterleavedBufferAttribute) C.set(pa.count, g);
      g = C.get(n);
      if (!g) {
        g = new THREE.BufferGeometry();
        g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(3 * n), 3));
        g.setAttribute("lineDistance", new THREE.BufferAttribute(new Float32Array(n), 1));
        C.set(n, g);
      }
      line.geometry = g;
    }
    if (!g.attributes.lineDistance) g.setAttribute("lineDistance", new THREE.BufferAttribute(new Float32Array(n), 1));
    const P = g.attributes.position.array, D = g.attributes.lineDistance.array;
    for (let i = 0; i < n; i++) {
      P[3 * i] = pts[i][0];
      P[3 * i + 1] = pts[i][1];
      P[3 * i + 2] = pts[i][2];
    }
    let d = 0;
    D[0] = 0;
    for (let i = 1; i < n; i++) {
      const dx = P[3 * i - 3] - P[3 * i], dy = P[3 * i - 2] - P[3 * i + 1], dz = P[3 * i - 1] - P[3 * i + 2];
      d += Math.sqrt(dx * dx + dy * dy + dz * dz);
      D[i] = d;
    }
    g.attributes.position.needsUpdate = true;
    g.attributes.lineDistance.needsUpdate = true;
    fastBounds(g, false);
  }

  // TWIN-STRINGS: the cord's own coordinate u on every drawn point (data/string_look.json u_axis) and the diameter of
  // its zone (served / bare / eye legs, data/string_spec.json), rewritten into the same position buffers the frame
  // already uploads. Chain per cord: the cam-end eye (u < 0), the tail to the track anchor, the cam wrap, the free span
  // (scaled so the far end sits at L: the string centre or the knob throat), the knob eye (u > L). Centrelines and end
  // points are unchanged; only the ring radii and the 4th float change.
  dressCords() {
    const C = this.cordLook;
    if (!C) return;
    for (const tb of Object.values(this.tubes)) {
      const run = C[tb.role];
      tb.cord = null;
      if (!run || !tb.mesh.visible || !tb.points || tb.points.length < 2) continue;
      const w = this.wraps[`wrap:${tb.sid}`], e = this.ends?.[`end:${tb.sid}`], kw = this.wraps[`knob:${tb.sid}`];
      const P = tb.points, cP = cumLen3(P), Sl = cP[cP.length - 1];
      let Ut = run.L - Sl, k = 1, lead = null, wl = null;
      if (w && w.points && w.mesh.visible) {
        lead = 0;
        if (e && e.points && e.mesh.visible) {
          const cE = cumLen3(e.points);
          lead = cE[e.lead_n - 1];
          this.writeCord(e, e.points, cE.map((c) => lead - c), run);
        }
        const cW = cumLen3(w.points);
        wl = cW[cW.length - 1];
        this.writeCord(w, w.points, cW.map((c) => lead + wl - c), run);
        Ut = lead + wl;
        k = Sl > 0 ? (run.L - Ut) / Sl : 1;
      }
      this.writeCord(tb, P, cP.map((c) => Ut + (Sl - c) * k), run);
      if (kw && kw.points && kw.mesh.visible) this.writeCord(kw, kw.points, cumLen3(kw.points).map((c) => run.L + c), run);
      tb.cord = { L: run.L, k, u_tangent: Ut, lead_mm: lead, wrap_mm: wl, span_mm: Sl, anchored: lead !== null };
    }
  }

  writeCord(o, pts0, u0, run) {
    const { P: pts, U: u } = cordPoints(pts0, u0, run.edges);
    const g = o.mesh.geometry;
    let g2 = g;
    if (!g.attributes.position || g.attributes.position.count !== pts.length * this.tubeRadial) {
      if (this._fast) g2 = o.mesh.geometry = this.cachedGeometry(o, g, pts.length);
      else {
        g.dispose();
        g2 = o.mesh.geometry = tubeGeometry(pts.length, this.tubeRadial);
      }
      o.n = pts.length;
    }
    const r = u.map((x) => cordZone(run, x).d / 2);
    tubePositions(pts, r, this.tubeRadial, tubeArray(g2), u);
    g2.attributes.position.needsUpdate = true;
    if (this._fast) {
      fastVertexNormals(g2);
      fastBounds(g2, false);
    } else {
      g2.computeVertexNormals();
      g2.computeBoundingSphere();
    }
    o.cordU = u;
    o.cordR = r;
    o.cordP = pts;
  }

  // Numbers of the cords as drawn (TWIN-STRINGS): per drawn piece, u and the drawn diameter at each point, the zone
  // edges' positions in frame B (interpolated on the centreline) and the span scale k. No screenshots needed.
  cordReport() {
    const C = this.cordLook, out = {};
    if (!C) return { idx: this.state.idx, look: false, cords: out };
    const pieces = [...Object.values(this.tubes).map((t) => ({ key: `tube:${t.sid}`, o: t, tb: t, P: t.points })),
      ...Object.values(this.wraps).map((w) => ({ key: w.key, o: w, tb: w.tb, P: w.points })),
      ...Object.values(this.ends || {}).map((e) => ({ key: e.key, o: e, tb: e.tb, P: e.points }))];
    for (const { key, o, tb, P: P0 } of pieces) {
      const P = o.cordP || P0;
      const run = C[tb.role];
      if (!run || !o.mesh.visible || !P || !o.cordU) continue;
      const u = o.cordU, edges = [];
      for (const z of run.zones) {
        for (let j = 1; j < u.length; j++) {
          const a = u[j - 1], b = u[j];
          if ((a - z.uEnd) * (b - z.uEnd) <= 0 && a !== b) {
            const t = (z.uEnd - a) / (b - a);
            edges.push({ zone: z.name, u: z.uEnd, at_B: [0, 1, 2].map((c) => P[j - 1][c] + t * (P[j][c] - P[j - 1][c])), seg_mm: Math.hypot(P[j][0] - P[j - 1][0], P[j][1] - P[j - 1][1], P[j][2] - P[j - 1][2]) });
            break;
          }
        }
      }
      out[key] = { role: tb.role, side: tb.sid.endsWith("_left") ? "left" : "right", u0: u[0], u1: u[u.length - 1], n: u.length,
        d: o.cordR.map((r) => 2 * r), u, edges, cord: o === tb ? tb.cord : undefined, material: o.mesh.material.userData?.cord ? "cord" : "plain" };
    }
    return { idx: this.state.idx, look: true, cords: out };
  }

  reset() {
    for (const r of Object.values(this.rigid)) {
      r.M.identity();
      r.basis = "cad";
      r.angle = null;
      this.applyRigid(r);
    }
    for (const d of Object.values(this.rules)) this.applyRule(d);
    this.applyMovers();
    for (const lb of Object.values(this.limbs)) this.restoreLimb(lb);
    for (const tb of Object.values(this.tubes)) tb.mesh.visible = tb.line.visible = false;
    for (const w of Object.values(this.wraps)) w.mesh.visible = false;
    for (const e of Object.values(this.ends || {})) e.mesh.visible = false;
    this.state = { idx: null, held: [], notSim: [], cadPose: Object.keys(this.rigid) };
    return this.state;
  }

  // A part listed animated: false in the map (or switched off here) stays at its CAD pose.
  setAnimated(id, on, reason = null) {
    const r = this.rigid[id];
    if (!r) return;
    r.animated = !!on;
    r.reason = on ? null : reason || r.reason || "not animated";
    if (!on) {
      r.M.identity();
      this.applyRigid(r);
    }
  }

  // ---------------------------------------------------------------- TWIN-UI4-C display drivers
  // A part the map leaves static because its CAD outline differs from the sim's (the trigger of the 2026-12-04
  // export, TWIN-13 section 4) is still turned by its own contract pose (the same payload channel the trigger
  // section draws) about the contract pivot. refAngleDeg is the contract angle at which the CAD body is drawn as
  // exported. Marked "sim angle" everywhere: the pose is simulated, the outline is the CAD's.
  driveBySimAngle(id, refAngleDeg, note) {
    const r = this.rigid[id];
    if (!r || r.animated) return false;
    r.display = { kind: "sim_angle", ref_angle_deg: refAngleDeg, cad: { ...r.cad, angle_deg: refAngleDeg }, note };
    return true;
  }

  // A part no sim poses, turned about its pivot by a stated rule of another part's drawn angle (rule: the JSON of
  // checks/swivel_clearance.py, a table driver angle -> part angle, interpolated). Not a simulation: marked
  // "display rule" with its rule text. Static (identity) wherever the driver has no pose.
  addRule(rule) {
    const nodes = (rule.nodes || []).map((n) => this.byNode[n]).filter(Boolean);
    const T = [...(rule.table || [])].sort((a, b) => a.lever_deg - b.lever_deg);
    if (!nodes.length || T.length < 2 || !this.rigid[rule.driver_part || "lever"]) return false;
    for (const q of nodes) q.mesh.matrixAutoUpdate = false;
    const d = { id: rule.part, nodes, rule, driver: rule.driver_part || "lever", x: T.map((t) => t.lever_deg), y: T.map((t) => t.turn_deg ?? t.swivel_deg),
      dx: T.map((t) => t.dx_mm || 0), dz: T.map((t) => t.dz_mm || 0), pivot: rule.pivot, M: new THREE.Matrix4(), deg: null, driverDeg: null };
    this.rules[d.id] = d;
    return true;
  }

  ruleAngle(d, a, y = d.y) {
    const { x } = d;
    if (a <= x[0]) return y[0];
    if (a >= x[x.length - 1]) return y[y.length - 1];
    let k = 0;
    while (k < x.length - 2 && x[k + 1] < a) k++;
    return y[k] + ((y[k + 1] - y[k]) * (a - x[k])) / (x[k + 1] - x[k]);
  }

  // The rule's matrix at driver angle a: the turn about its pivot, then the pivot's own shift (CAD-RESYNC-HANDLE: the
  // folding handle's parts hang on moving pins; a swivel's shift is 0).
  ruleMatrix(d, a, M = new THREE.Matrix4()) {
    const o = d.pivot.origin_B;
    const to = [o[0] + this.ruleAngle(d, a, d.dx), o[1], o[2] + this.ruleAngle(d, a, d.dz)];
    return M.copy(poseMatrix({ ...d.pivot, origin_B: to, angle_deg: this.ruleAngle(d, a) }).multiply(poseMatrix({ ...d.pivot, angle_deg: 0 }).invert()));
  }

  applyRule(d) {
    const a = d.over ? d.over(this.rigid[d.driver]?.angle) : this.rigid[d.driver]?.angle; // over: TOY-HANDLE, in Play only
    d.driverDeg = typeof a === "number" ? a : null;
    d.deg = d.driverDeg === null ? null : this.ruleAngle(d, d.driverDeg);
    if (d.deg === null) d.M.identity();
    else this.ruleMatrix(d, d.driverDeg, d.M);
    this.applyRigid(d);
  }

  // ---------------------------------------------------------------- SMALL-MOVERS: parts that rest on a moving part
  // file: twin/movers_rule_<mesh>.json (checks/small_movers.py): the bolt-hold arm, the trigger plunger and the springs,
  // each placed so that it touches what it rests on and never enters it. Not a simulation: marked "display rule". The
  // drivers are read from the parts as drawn in this frame, so the timeline and Play share this one rule.
  addMovers(file) {
    this.movers = {};
    for (const rule of file.rules) {
      const nodes = rule.nodes.map((n) => this.byNode[n]).filter(Boolean);
      if (nodes.length !== rule.nodes.length) continue;
      for (const q of nodes) q.mesh.matrixAutoUpdate = false;
      // the rule places these nodes, not the body the part map lists them with
      for (const r of Object.values(this.rigid)) r.nodes = r.nodes.filter((q) => !nodes.includes(q));
      const d = { ...rule, id: rule.part, nodes, M: new THREE.Matrix4(), value: 0 };
      if (rule.kind === "twist") {
        const g = nodes[0].mesh.geometry;
        d.P0 = Float32Array.from(g.attributes.position.array);
        d.N0 = g.attributes.normal ? Float32Array.from(g.attributes.normal.array) : null;
      }
      this.movers[d.id] = d;
    }
    return Object.keys(this.movers).length > 0;
  }

  // What the rules read, from the drawn matrices: a turn is about axis -Y from the CAD pose (deg).
  moverDriver(name) {
    if (name === "bolt_x") return this.boltX ? this.boltX() : null;
    if (name === "carriage_x") {
      const r = this.rigid.carriage;
      return r ? new THREE.Vector3(...r.cad.origin_B).applyMatrix4(r.M).x : null;
    }
    const e = this.rigid[name === "sear_turn" ? "sear" : "trigger"]?.M.elements;
    return e ? THREE.MathUtils.radToDeg(Math.atan2(e[2], e[0])) : null;
  }

  applyMovers() {
    for (const d of Object.values(this.movers)) {
      const from = d.follows ? this.movers[d.follows]?.value ?? 0 : 0;
      if (d.tables) {
        d.drivers = d.tables.map((t) => this.moverDriver(t.driver));
        d.value = Math.max(...d.tables.map((t, k) => (d.drivers[k] === null ? -Infinity : this.ruleAngle(t, d.drivers[k]))));
        if (!Number.isFinite(d.value)) d.value = 0;
      }
      if (d.kind === "turn") d.M.copy(deltaMatrix({ ...d.pivot, angle_deg: d.value }, { ...d.pivot, angle_deg: 0 }));
      else if (d.kind === "slide") {
        const [x, y, z] = d.axis.dir_B;
        d.M.makeTranslation(x * d.value, y * d.value, z * d.value).premultiply(this.rigid[d.rides].M);
      } else if (d.kind === "stretch") {
        // I + (k - 1) dir dir^T about the channel floor, then with the part it rides in
        d.value = d.length_mm + from;
        const k = d.value / d.drawn_length_mm - 1, a = d.axis.dir_B, o = d.axis.origin_B;
        const c = a[0] * o[0] + a[1] * o[1] + a[2] * o[2];
        const m = (i, j) => (i === j ? 1 : 0) + k * a[i] * a[j];
        d.M.set(m(0, 0), m(0, 1), m(0, 2), -k * a[0] * c, m(1, 0), m(1, 1), m(1, 2), -k * a[1] * c, m(2, 0), m(2, 1), m(2, 2), -k * a[2] * c, 0, 0, 0, 1)
          .premultiply(this.rigid[d.rides].M);
      } else if (d.kind === "twist") {
        d.value = d.ends.map((e) => (e.follows ? this.movers[e.follows]?.value ?? 0 : e.driver ? this.ruleAngle({ x: e.x, y: e.y_deg }, this.moverDriver(e.driver) ?? 0) : e.deg));
        this.twist(d);
      }
      this.applyRigid(d);
    }
  }

  // A torsion spring: the leg at each end (up to its y) turned as a whole about the coil axis, the coil between shared
  // out along y. The outline indexes the same position buffer, so it follows.
  twist(d) {
    const sig = d.value.join(",");
    if (sig === d.sig) return;
    d.sig = sig;
    if (this._placed) this._placed.push(d.id);
    const g = d.nodes[0].mesh.geometry, P = g.attributes.position, N = d.N0 ? g.attributes.normal : null;
    const [a, b] = d.ends, [va, vb] = d.value, [ox, , oz] = d.pivot.origin_B;
    for (let i = 0; i < P.count; i++) {
      const x = d.P0[3 * i] - ox, y = d.P0[3 * i + 1], z = d.P0[3 * i + 2] - oz;
      const w = Math.min(1, Math.max(0, (y - a.y) / (b.y - a.y)));
      const t = THREE.MathUtils.degToRad(va + (vb - va) * w), c = Math.cos(t), s = Math.sin(t);
      P.setXYZ(i, ox + c * x - s * z, y, oz + s * x + c * z);
      if (N) N.setXYZ(i, c * d.N0[3 * i] - s * d.N0[3 * i + 2], d.N0[3 * i + 1], s * d.N0[3 * i] + c * d.N0[3 * i + 2]);
    }
    P.needsUpdate = true;
    if (N) N.needsUpdate = true;
    g.computeBoundingSphere();
    g.computeBoundingBox();
  }

  // Matrix applied to a rigid part's nodes (row-major, 16 numbers), null for parts that bend.
  partMatrix(id) {
    const r = this.rigid[id] || this.rules[id] || this.movers[id];
    if (!r) return null;
    return new THREE.Matrix4().copy(r.M).transpose().elements.slice();
  }

  // What each CAD node does: "rigid:<part>", "static: not animated (<reason>)", "display" (sim angle on the CAD body),
  // "rule" (a stated display rule, not a sim), "bends:<shape>", "tube:<shapes>" (CAD body hidden), or "static".
  nodeRoles() {
    const out = {};
    for (const r of Object.values(this.rigid)) {
      for (const p of r.nodes) {
        out[p.node] = r.animated && r.displayRule ? { kind: "rule", part: r.id, reason: r.displayRule } : r.animated ? { kind: "rigid", part: r.id } : r.display ? { kind: "display", part: r.id, reason: r.display.note } : { kind: "static_na", part: r.id, reason: r.reason };
      }
    }
    for (const d of Object.values(this.rules)) for (const p of d.nodes) out[p.node] = { kind: "rule", part: d.id, reason: d.overNote ? `${d.rule.rule}. ${d.overNote}` : d.rule.rule };
    for (const d of Object.values(this.movers)) for (const p of d.nodes) out[p.node] = { kind: "rule", part: d.id, reason: d.rule };
    for (const lb of Object.values(this.limbs)) out[lb.node] = { kind: "bends", part: lb.sid };
    for (const tb of Object.values(this.tubes)) {
      const o = out[tb.node] || { kind: "tube", part: [] };
      o.part.push(tb.sid);
      out[tb.node] = o;
    }
    return out;
  }
}
