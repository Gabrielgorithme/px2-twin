// LIMB-ROOT-TWIN (Gabriel asked for the root to be shown): LIMB-ROOT's solved 2D root and tip fields on the four
// limbs (the root re-solved by LIMB-CROWN2 on the retainer crown f_R300e, 12-12), in place of FE-LIMB's dark-grey (formerly magenta) mask, and the limbs' elements in the mesh view.
//
// Data: GET /api/fe_fields/limb_root/twin_limb_root.json (tools/fe/limb_root_twin.py, px2.limb_root_twin v1): per
// LIMB-ROOT state the fibre strain on its (s, n) grid (root s -58..30 from the clamp point; tip a -2.66..17, a = s - 182),
// with the tables' face extrema at their own s, the limb element columns of LIMB-ROOT's 2D decks and FE-LIMB's beam
// stations. A 2D plane-stress section result: the same value across the width (the 25 mm flats and the R 2.5 rounds
// take the value at their n), as the 2D model defines it.
// Pose: every overlay vertex has a station on the CAD limb centreline and an offset from it, and goes through the
// limb's own rule (Animator.poseLimbPoints), re-posed whenever the limb is (poseSerial), so it moves with the limb.
// Colour: |eps| / 0.78 % (TWIN-GAB4's display allowable on the limbs) as the overlay's feU, drawn by the FE view's own
// baked-mode material for the look (FEStressView.overlayMaterial: the same shader program as the parts, so turning the
// fields on compiles nothing new; same scale, bands, edge smoothing and legend-true colours as the rest of the FE view).
// Which state: the one beside the FE-LIMB case the FE view picks for the limb at this sample (case_map); a limb case
// with no LIMB-ROOT state (dry fire) keeps the mask.
// Mesh view (same toggle and line colours as fe_mesh.js): the 2D element edges at the root and tip (column lines across
// the flats and round the R 2.5 ends, layer lines along the ends), and the beam's element stations along the free
// length as section rings.
import * as THREE from "three";
import { limbRootStateAt } from "./limb_load.js";
import { LR_NMAX, limbPoseUniforms, meshMaterial } from "./fe_mesh.js";

const HW = 12.5; // half-width of the 25 mm flat
const RR = 2.5; // edge round radius (= half the thickness)
const NR = 9; // points on each R 2.5 round
const LIFT = 0.012; // mm outward: the overlay sits on the limb's face without fighting it
const TAU = Math.PI;

// the stadium ring at the CAD section: [n, dz] (round + from top to bottom, round - from bottom to top)
function ring(lift = LIFT) {
  const r = RR + lift;
  const out = [];
  for (let k = 0; k < NR; k++) {
    const p = (TAU * k) / (NR - 1);
    out.push([r * Math.cos(p), HW + r * Math.sin(p)]);
  }
  for (let k = 0; k < NR; k++) {
    const p = TAU + (TAU * k) / (NR - 1);
    out.push([r * Math.cos(p), -HW + r * Math.sin(p)]);
  }
  return out;
}

// Columns of the patch: the union grid thinned where every state's field is linear along the limb to within
// THIN_TOL_PCT at every n level (1/6 of a 0.06 % colour band: a band edge moves by at most a sixth of a band), keeping
// each state's own max and min column, so the drawn peaks stay the tables', and the column at the pose rule's boundary
// (root s 0, tip a 0). Span length: a span is kept while the posed limb sags from its chord by no more than
// THIN_SAG_MM, the patch ring's own chord sag across the R 2.5 rounds (the same faceting along the limb as across it):
// the CAD centreline's sag (spanOk, sampled on the posed-at-CAD limb) plus, where the limb bends (root s > 0,
// tip a < 0), the bending sag kappa L^2 / 8 with kappa = the largest |eps| of every state / c (LIMB-ROOT's own data,
// 0.88 % / 2.5 mm = 0.0035 /mm). LIMB-ROOT-TWIN: the patches' share of the FE-on sample step is proportional to their
// triangles (SwiftShader, fe_check dmesh.sample_ratio_ok, decisions 10-11).
const THIN_TOL_PCT = 0.01;
const THIN_SAG_MM = (RR + LIFT) * (1 - Math.cos(TAU / (2 * (NR - 1)))); // 0.048 mm

export function bendKappa(D) {
  let e = 0;
  for (const st of Object.values(D.states)) for (const k of ["root", "tip"]) for (const r of st[k].eps_pct) for (const v of r) e = Math.max(e, Math.abs(v));
  return e / 100 / RR;
}

export function thinColumns(X, D, kind, spanOk = null) {
  const nX = X.length;
  if (nX < 3) return X;
  const V = []; // [state][level] -> Float64Array over X
  const keep = new Set([0, nX - 1]);
  const free = kind === "root" ? (a, b) => b > 1e-9 : (a, b) => a < -1e-9; // the span touches the bending length
  for (let i = 0; i < nX; i++) if (Math.abs(X[i]) < 1e-9) keep.add(i); // the pose rule's boundary column
  for (const st of Object.values(D.states)) {
    const x = st[kind].x, E = st[kind].eps_pct;
    let best = -Infinity, worst = Infinity, iB = 0, iW = 0;
    const rows = E.map((row) => {
      const out = new Float64Array(nX);
      let k = 0;
      for (let i = 0; i < nX; i++) {
        while (k < x.length - 2 && x[k + 1] < X[i]) k++;
        const t = Math.max(0, Math.min(1, (X[i] - x[k]) / (x[k + 1] - x[k])));
        const v = row[k] + (row[k + 1] - row[k]) * t;
        out[i] = v;
        if (v > best) { best = v; iB = i; }
        if (v < worst) { worst = v; iW = i; }
      }
      return out;
    });
    keep.add(iB);
    keep.add(iW);
    V.push(rows);
  }
  const kappa = bendKappa(D);
  const ok = (i, j) => {
    const L = X[j] - X[i];
    const budget = THIN_SAG_MM - (free(X[i], X[j]) ? (kappa * L * L) / 8 : 0);
    if (budget < 0) return false;
    if (spanOk && !spanOk(X[i], X[j], budget)) return false;
    for (let q = i + 1; q < j; q++) {
      if (keep.has(q)) return false;
      const t = (X[q] - X[i]) / (X[j] - X[i]);
      for (const rows of V) for (const r of rows) if (Math.abs(r[i] + (r[j] - r[i]) * t - r[q]) > THIN_TOL_PCT) return false;
    }
    return true;
  };
  const out = [X[0]];
  let i = 0;
  while (i < nX - 1) {
    let j = i + 1;
    while (j + 1 < nX && !keep.has(j) && ok(i, j + 1)) j++;
    out.push(X[j]);
    i = j;
  }
  return out;
}

const noRaycast = () => {};

// TWIN-GAB5: where each patch's x = 0 sits on the limb: root at the clamp point (s0); the grip band (beam strain from the
// free length to the tip field) at s 182; the tip field's a = 0 at the CAD clamp mouth (tip_exit_s_mm, 212.158 on
// px2_2026-12-12; LIMB-ROOT's original 182 if a pack has none). cadLimbPoint extends the CAD centreline straight past its
// end, so both are counted from sT in CAD mm.
// LIMB-DRAW-OFF: sT is the limb-tip frame's origin, and that sits at s 182 on the mesh sets up to px2_2026-12-14 and at the
// clamp mouth since px2_2026-12-17 (LIMB-TWIN: TipGrip's frame, the s 212 end). Taken as 182 on both, the default build's
// grip and tip patches stood 30 mm further out, the tip past the limb's end. The limb's own free length tells which.
export function tipFrameS(D, lb) {
  const free = D.free_length_mm, exit = D.tip_exit_s_mm ?? free;
  return Math.abs(lb.Lcad - exit) < Math.abs(lb.Lcad - free) ? exit : free;
}
export function patchBase(D, lb, kind) {
  if (kind === "root") return lb.s0;
  return lb.sT + (kind === "grip" ? D.free_length_mm : D.tip_exit_s_mm ?? D.free_length_mm) - tipFrameS(D, lb);
}
export const patchKinds = (D) => (D?.states && Object.values(D.states).every((st) => st.grip) ? ["root", "grip", "tip"] : ["root", "tip"]);

export class LimbRootView {
  constructor(scene, { base = "/api/fe_fields", onReady = () => {} } = {}) {
    this.base = base;
    this.onReady = onReady;
    this.data = null;
    this.loading = null;
    this.error = null;
    this.rigs = new Map(); // limb shape id -> { lb, sign, patches, lines, serial }
    this.group = new THREE.Group();
    this.group.name = "limb-root-fe";
    this.meshGroup = new THREE.Group();
    this.meshGroup.name = "limb-root-mesh";
    scene.add(this.group, this.meshGroup);
    this.group.visible = this.meshGroup.visible = false;
    this.mat = null; // FEStressView.overlayMaterial(look), set by applyLook
    this.smooth = false; // the material's shading is smooth: the posed patches need vertex normals
    this.lastPoseMs = 0;
    this.poses = 0;
    this.patchMeshes = []; // one per limb (FIX-PERF2), built by _merge
    this.patchList = [];
    this._state = {};
  }

  ensure() {
    if (this.data || this.loading) return this.loading;
    this.loading = fetch(`${this.base}/limb_root/twin_limb_root.json`)
      .then((r) => (r.ok ? r.json() : null))
      .then((j) => {
        if (j && j.format === "px2.limb_root_twin") this.data = j;
        else this.error = "no twin_limb_root.json";
        this.onReady();
      })
      .catch((e) => { this.error = String(e); });
    return this.loading;
  }

  // ---------------------------------------------------------------- building (CAD pose, once per limb rig)
  _sign(anim, lb) {
    // LIMB-ROOT's n points to the tension face: (-sin15, +cos15) on the y > 0 limbs, mirrored in y on the others
    const q = anim.cadLimbPoint(lb, lb.s0, 0);
    const a = (15 * Math.PI) / 180;
    const ny = q[1] >= 0 ? Math.cos(a) : -Math.cos(a);
    return q[2] * -Math.sin(a) + q[3] * ny >= 0 ? 1 : -1;
  }

  // vertices at (station on the CAD centreline, field n, dz) -> P0, st, off (offset along the rig's left normal)
  _points(anim, lb, sign, list) {
    const n = list.length;
    const P0 = new Float32Array(3 * n), st = new Float64Array(n), off = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const [s, nf, dz] = list[i];
      const o = sign * nf;
      const q = anim.cadLimbPoint(lb, s, o);
      P0[3 * i] = q[0];
      P0[3 * i + 1] = q[1];
      P0[3 * i + 2] = lb.zc + dz;
      st[i] = s;
      off[i] = o;
    }
    return { P0, st, off };
  }

  // The station of the limb's end pole on the CAD centreline extended straight past its ends (cadLimbPoint's own
  // extension). Not min / max of lb.st: Animator's projection clamps to the centreline, which stops short of both ends
  // (the end pairs are dropped), so those were the centreline's ends and squeezed whole columns to n = 0 (root s < -28,
  // tip a > ~1: zero-width ribbons inside the limb, the 1.53 mm vertex of the browser check, continuation 4).
  _endPole(anim, lb, kind) {
    anim.cadLimbPoint(lb, 0, 0);
    const L = lb._cad.L;
    const sR = kind === "root" ? 0 : L[L.length - 1];
    // the extension's direction (+s), from two of its points (cadLimbPoint's [2], [3] are the normal, not the tangent)
    const q = anim.cadLimbPoint(lb, sR, 0), b = anim.cadLimbPoint(lb, kind === "root" ? sR - 1 : sR + 1, 0);
    const k = kind === "root" ? 1 : -1;
    const ux = k * (q[0] - b[0]), uy = k * (q[1] - b[1]);
    const P = lb.P0;
    let e = kind === "root" ? Infinity : -Infinity;
    for (let v = 0; v < P.length / 3; v++) {
      const s = sR + (P[3 * v] - q[0]) * ux + (P[3 * v + 1] - q[1]) * uy;
      e = kind === "root" ? Math.min(e, s) : Math.max(e, s);
    }
    return e;
  }

  _patch(anim, lb, sign, kind) {
    const D = this.data;
    // the states' columns differ only by the tables' extrema inserted at their own s: the patch takes their union
    const all = new Set();
    for (const stn of Object.keys(D.states)) for (const x of D.states[stn][kind].x) all.add(x);
    const base = patchBase(D, lb, kind);
    // the CAD centreline's sag from the chord within the budget, sampled every 0.25 mm (the field grid)
    const spanOk = (x0, x1, budget) => {
      const a = anim.cadLimbPoint(lb, base + x0, 0), b = anim.cadLimbPoint(lb, base + x1, 0);
      const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy);
      if (L < 1e-9) return true;
      const n = Math.max(2, Math.ceil((x1 - x0) / 0.25));
      for (let k = 1; k < n; k++) {
        const q = anim.cadLimbPoint(lb, base + x0 + ((x1 - x0) * k) / n, 0);
        if (Math.abs((q[0] - a[0]) * dy - (q[1] - a[1]) * dx) / L > budget) return false;
      }
      return true;
    };
    // the grip band keeps every beam station: its |strain| changes slope where the moment crosses zero (TWIN-GAB5)
    const X = kind === "grip" ? [...all].sort((a, b) => a - b) : thinColumns([...all].sort((a, b) => a - b), D, kind, spanOk);
    const R = ring();
    // the limb's ends are full R 2.5 rounds in plan (GLB): a column within RR of the end pole has its n squeezed to the
    // round's half-thickness there, so the patch does not stand proud of the rounded end (root s -58 sits 0.27 mm
    // behind the pole: its flat corners were 0.85 mm off the limb)
    const sEnd = this._endPole(anim, lb, kind);
    const list = [];
    for (const x of X) {
      const d = kind === "root" ? base + x - sEnd : sEnd - (base + x);
      const h = d >= RR ? 1 : Math.sqrt(Math.max(0, RR * RR - (RR - Math.max(0, d)) ** 2)) / RR;
      for (const [nf, dz] of R) list.push([base + x, nf * h, dz]);
    }
    const pts = this._points(anim, lb, sign, list);
    const m = R.length;
    const ix = [];
    for (let i = 0; i + 1 < X.length; i++) {
      for (let j = 0; j < m; j++) {
        const j2 = (j + 1) % m;
        const a = i * m + j, b = i * m + j2, c = (i + 1) * m + j, d = (i + 1) * m + j2;
        ix.push(a, c, b, b, c, d);
      }
    }
    // placed in the shared patch mesh by _merge (v0: its first vertex there)
    const p = { kind, node: lb.node, X, ringN: R.map((r) => Math.max(-RR, Math.min(RR, r[0] / (RR + LIFT) * RR))), ...pts, ix, v0: 0, visible: false, painted: null };
    p.positions = () => p.pos.array.subarray(3 * (p.base + p.v0), 3 * (p.base + p.v0 + p.st.length));
    return p;
  }

  // FIX-PERF2: each limb's root and tip patches ride in the tail of that limb's OWN position and normal buffers, which
  // the limb's deformation uploads at every sample step anyway; the attributes keep count = the limb's vertices, so the
  // limb (its draw, normals, bounds, picking, FE field) sees only its own vertices, and the patch mesh draws the tail by
  // its index. Posing the patches then adds no GL upload to a sample step (perf gate fe_uploads_per_step_vs_off = 0:
  // a separate patch buffer cost 2 bufferSubData per step, position + normal). null when the limb's buffers do not
  // match its rig (the patches then get their own buffers, as before).
  _extend(lb, m) {
    const g = lb.part.mesh.geometry;
    const nL = lb.st.length;
    const pos0 = g.attributes.position;
    let ext = g.userData.limbRootExt;
    if (ext && ext.nL === nL && ext.m === m && pos0 === ext.pos && g.attributes.normal === ext.nor) return ext;
    if (!pos0 || pos0.count !== nL || pos0.isInterleavedBufferAttribute) return null;
    const P = new Float32Array(3 * (nL + m));
    P.set(pos0.array.subarray(0, 3 * nL));
    const n0 = g.attributes.normal;
    const N = new Float32Array(3 * (nL + m));
    if (n0 && n0.count === nL && !n0.isInterleavedBufferAttribute) N.set(n0.array.subarray(0, 3 * nL));
    const pos = new THREE.BufferAttribute(P, 3).setUsage(pos0.usage);
    const nor = new THREE.BufferAttribute(N, 3);
    if (n0) nor.setUsage(n0.usage);
    pos.count = nL; // the limb's own vertices; the tail is the patches'
    nor.count = nL;
    g.setAttribute("position", pos);
    g.setAttribute("normal", nor);
    if (!n0 || n0.count !== nL) g.computeVertexNormals();
    ext = { nL, m, pos, nor };
    g.userData.limbRootExt = ext;
    return ext;
  }

  // One patch mesh per limb (its root and tip; the limb's buffers are per limb, so one draw call each). The colour of
  // every LIMB-ROOT state is laid out once in one interleaved buffer (stride = the number of states); a state change
  // switches the feU attribute's offset, which uploads nothing (a repaint was a bufferSubData at each state change).
  _merge() {
    for (const m of this.patchMeshes) this.group.remove(m); // geometries share the limbs' buffers: never disposed
    this.patchMeshes = [];
    this.patchList = [];
    const states = Object.keys(this.data.states);
    for (const r of this.rigs.values()) {
      const P = Object.values(r.patches); // root, (grip,) tip
      let n = 0;
      for (const p of P) { p.v0 = n; n += p.st.length; p.painted = null; p.drawn = null; }
      const ext = this._extend(r.lb, n);
      const base = ext ? ext.nL : 0;
      const pos = ext ? ext.pos : new THREE.BufferAttribute(new Float32Array(3 * n), 3);
      const nor = ext ? ext.nor : new THREE.BufferAttribute(new Float32Array(3 * n), 3);
      for (const p of P) { p.base = base; p.pos = pos; p.nor = nor; pos.array.set(p.P0, 3 * (base + p.v0)); }
      pos.needsUpdate = true;
      const nV = base + n;
      const ib = new THREE.InterleavedBuffer(new Float32Array(nV * states.length), states.length); // |eps| / display allowable
      r.feU = {};
      states.forEach((stn, k) => {
        for (const p of P) this._paint(p, stn, ib.array, k, states.length);
        r.feU[stn] = new THREE.InterleavedBufferAttribute(ib, 1, k);
      });
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", pos);
      g.setAttribute("normal", nor);
      g.setAttribute("feU", r.feU[states[0]]);
      g.setAttribute("feFlag", new THREE.BufferAttribute(new Float32Array(nV), 1)); // 0: plain (not held, not masked)
      const mesh = new THREE.Mesh(g, this.mat || undefined);
      mesh.visible = false;
      mesh.name = `limbroot:patches:${r.node}`;
      mesh.matrixAutoUpdate = false;
      mesh.raycast = noRaycast; // picking stays on the limb
      mesh.frustumCulled = false;
      // drawn before the opaque parts: the limb's pixels under the patch then fail the depth test instead of being shaded
      // twice (in SwiftShader that second shading, not the vertices or the draw call, was the patches' step cost)
      mesh.renderOrder = -1;
      this.group.add(mesh);
      this.patchMeshes.push(mesh);
      this.patchList.push(...P);
      r.patchMesh = mesh;
      r.shownState = states[0];
      r.indexKey = null;
      r.serial = -1;
      r.lineSerial = -1;
      r.normals = false;
    }
  }

  _setIndex(r) {
    const P = Object.values(r.patches); // root, (grip,) tip
    const key = P.map((p) => (p.visible ? 1 : 0)).join("");
    if (key === r.indexKey) return false;
    let len = 0;
    for (const p of P) if (p.visible) len += p.ix.length;
    const g = r.patchMesh.geometry;
    // 16-bit indices when they fit: gl.UNSIGNED_SHORT, half the index bytes
    const I = g.attributes.feFlag.count < 65536 ? new Uint16Array(len) : new Uint32Array(len);
    let o = 0;
    for (const p of P) if (p.visible) { const b = p.base + p.v0; for (let i = 0; i < p.ix.length; i++) I[o + i] = p.ix[i] + b; o += p.ix.length; }
    g.setIndex(new THREE.BufferAttribute(I, 1));
    r.indexKey = key;
    return true;
  }

  // Smooth shading: the patches' vertex normals (area-weighted face normals, as BufferGeometry.computeVertexNormals),
  // written to the tail of the limb's normal buffer only (computeVertexNormals would zero the limb's own normals).
  _normals(r) {
    const P = Object.values(r.patches); // root, (grip,) tip
    const A = P[0].pos.array, N = P[0].nor.array;
    for (const p of P) N.fill(0, 3 * (p.base + p.v0), 3 * (p.base + p.v0 + p.st.length));
    const ab = new THREE.Vector3(), cb = new THREE.Vector3(), pa = new THREE.Vector3(), pb = new THREE.Vector3(), pc = new THREE.Vector3();
    for (const p of P) {
      if (!p.visible) continue;
      const b = p.base + p.v0, ix = p.ix;
      for (let i = 0; i < ix.length; i += 3) {
        const va = b + ix[i], vb = b + ix[i + 1], vc = b + ix[i + 2];
        pa.fromArray(A, 3 * va); pb.fromArray(A, 3 * vb); pc.fromArray(A, 3 * vc);
        cb.subVectors(pc, pb); ab.subVectors(pa, pb); cb.cross(ab);
        for (const v of [va, vb, vc]) { N[3 * v] += cb.x; N[3 * v + 1] += cb.y; N[3 * v + 2] += cb.z; }
      }
    }
    for (const p of P) {
      for (let v = p.base + p.v0, e = v + p.st.length; v < e; v++) {
        const x = N[3 * v], y = N[3 * v + 1], z = N[3 * v + 2], l = Math.hypot(x, y, z);
        const q = l || 1; // Vector3.normalize()
        N[3 * v] = x / q; N[3 * v + 1] = y / q; N[3 * v + 2] = z / q;
      }
    }
    P[0].nor.needsUpdate = true;
  }

  _lines(anim, lb, sign) {
    const D = this.data;
    const R = ring(0.02);
    const segs = [];
    const addCol = (s) => { // one column: across both flats and round both ends
      for (let j = 0; j < R.length; j++) {
        const a = R[j], b = R[(j + 1) % R.length];
        segs.push([s, a[0], a[1]], [s, b[0], b[1]]);
      }
    };
    for (const kind of ["root", "tip"]) {
      const M = D.mesh[kind];
      const lo = kind === "root" ? D.root_s_range[0] : D.tip_a_range[0];
      const hi = kind === "root" ? D.root_s_range[1] : D.tip_a_range[1];
      const base = patchBase(D, lb, kind);
      const cols = M.cols.filter((c) => c >= lo - 1e-6 && c <= hi + 1e-6);
      for (const c of cols) addCol(base + c);
      // layer lines along both round ends (the 2D section's element rows), column to column
      for (const nl of M.layer_n) {
        const c2 = Math.min(1, Math.max(-1, nl / RR));
        const w = Math.sqrt(Math.max(0, 1 - c2 * c2)) * (RR + 0.02);
        const nn = c2 * (RR + 0.02);
        for (const dz of [HW + w, -HW - w]) {
          for (let i = 0; i + 1 < cols.length; i++) segs.push([base + cols[i], nn, dz], [base + cols[i + 1], nn, dz]);
        }
      }
    }
    // the beam's element stations on the free length between the root and tip fields
    const hasGrip = patchKinds(D).includes("grip");
    const sHi = hasGrip ? D.free_length_mm : D.free_length_mm + D.tip_a_range[0];
    for (const s of D.mesh.beam_stations_s) if (s > D.root_s_range[1] + 1e-6 && s < sHi - 1e-6) addCol(lb.s0 + s * (lb.Lcad / tipFrameS(D, lb)));
    // TWIN-GAB5: the grip band's beam stations (every 2 mm, s 182 to the tip field)
    if (hasGrip) for (const x of Object.values(D.states)[0].grip.x) addCol(patchBase(D, lb, "grip") + x);
    const pts = this._points(anim, lb, sign, segs);
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(Float32Array.from(pts.P0), 3));
    // TWIN-SPEED: station and offset per point, for the pose on the graphics card (fe_mesh.js lrPose)
    g.setAttribute("lrSt", new THREE.BufferAttribute(Float32Array.from(pts.st), 1));
    g.setAttribute("lrOff", new THREE.BufferAttribute(Float32Array.from(pts.off), 1));
    const line = new THREE.LineSegments(g, null);
    line.name = `limbroot-mesh:${lb.node}`;
    line.matrixAutoUpdate = false;
    line.raycast = noRaycast;
    line.frustumCulled = false;
    this.meshGroup.add(line);
    const pose = limbPoseUniforms();
    pose.uLrOn.value = 1;
    return { line, ...pts, nSegments: segs.length / 2, pose, mats: new Map(), cpuPosed: false };
  }

  _attach(anim) {
    const limbs = anim?.limbs || {};
    let changed = false;
    for (const [sid, lb] of Object.entries(limbs)) {
      const r = this.rigs.get(sid);
      if (r && r.lb === lb) continue;
      changed = true;
      if (r) this._dispose(r);
      const sign = this._sign(anim, lb);
      this.rigs.set(sid, {
        sid, lb, sign, node: lb.node, serial: -1,
        patches: Object.fromEntries(patchKinds(this.data).map((k) => [k, this._patch(anim, lb, sign, k)])),
        lines: this._lines(anim, lb, sign),
      });
    }
    if (changed) this._merge();
  }

  _dispose(r) {
    this.meshGroup.remove(r.lines.line);
    r.lines.line.geometry.dispose();
    for (const m of r.lines.mats.values()) m.dispose();
  }

  // TWIN-SPEED: the rig's own copy of the FE mesh line material `mesh` (same colour and opacity, same program), whose
  // pose uniforms are this limb's; null when `mesh` is not an FE mesh material (then the lines take it as before).
  _lineMat(r, mesh) {
    const src = mesh?.userData?.lrSrc;
    if (!src) return null;
    let m = r.lines.mats.get(mesh);
    if (!m) {
      m = meshMaterial(src, r.lines.pose);
      r.lines.mats.set(mesh, m);
    }
    return m;
  }

  // TWIN-SPEED: the limb's current pose into the rig's line uniforms (no upload: uniforms only). False when the posed
  // centreline has more points than the uniforms hold (then the CPU poses the lines, as before).
  _poseUniforms(lb, U) {
    const ps = lb.posed;
    if (!ps) {
      U.uLrN.value = 0; // the CAD pose, as poseLimbPoints without a pose
      return true;
    }
    const n = ps.C.length;
    if (n > LR_NMAX || n < 2) return false;
    const C = U.uLrC.value, L = U.uLrL.value;
    for (let i = 0; i < n; i++) {
      C[4 * i] = ps.C[i][0]; C[4 * i + 1] = ps.C[i][1]; C[4 * i + 2] = ps.T[i][0]; C[4 * i + 3] = ps.T[i][1];
      L[i] = ps.LS[i];
    }
    U.uLrN.value = n;
    U.uLrPar.value.set(lb.s0, lb.sT, ps.k, lb.Lsim);
    U.uLrCrown.value = ps.crownSign || 0;
    const Mt = lb.tip?.M;
    U.uLrHasTip.value = Mt ? 1 : 0;
    if (Mt) U.uLrTip.value.copy(Mt);
    return true;
  }

  // ---------------------------------------------------------------- painting
  // State stn's |eps| / display allowable at the patch's vertices, into slot k of the rig's interleaved feU buffer (A,
  // stride S); called once per state when the patch mesh is built (_merge). Bands, edge and legend-true are the
  // material's uniforms.
  _paint(p, stn, A, k0, S) {
    const F = this.data.states[stn][p.kind];
    const x = F.x, E = F.eps_pct, nLev = this.data.n;
    const o = p.base + p.v0;
    const m = p.ringN.length;
    const disp = this.data.display_allowable_pct;
    let vMax = -Infinity, vMin = Infinity, iMax = 0, iMin = 0;
    let k = 0;
    for (let i = 0; i < p.X.length; i++) {
      // column of this state at X[i] (states share most columns; linear between the state's own otherwise)
      const xi = p.X[i];
      while (k < x.length - 2 && x[k + 1] < xi) k++;
      const t = Math.max(0, Math.min(1, (xi - x[k]) / (x[k + 1] - x[k])));
      for (let j = 0; j < m; j++) {
        const nf = p.ringN[j];
        const f = (nf - nLev[0]) / (nLev[1] - nLev[0]);
        const r0 = Math.max(0, Math.min(nLev.length - 2, Math.floor(f)));
        const tr = Math.max(0, Math.min(1, f - r0));
        const a = E[r0][k] + (E[r0][k + 1] - E[r0][k]) * t;
        const b = E[r0 + 1][k] + (E[r0 + 1][k + 1] - E[r0 + 1][k]) * t;
        const eps = a + (b - a) * tr;
        const v = i * m + j;
        if (eps > vMax) { vMax = eps; iMax = v; }
        if (eps < vMin) { vMin = eps; iMin = v; }
        A[(o + v) * S + k0] = Math.abs(eps) / disp;
      }
    }
    (p.drawnBy ||= {})[stn] = { state: stn, max_pct: vMax, min_pct: vMin, iMax, iMin };
  }

  // Show state stn on the rig's patches: the feU attribute at that state's offset (no upload), and its drawn extrema.
  _showState(r, stn) {
    if (r.shownState !== stn) {
      r.patchMesh.geometry.setAttribute("feU", r.feU[stn]);
      r.shownState = stn;
    }
    for (const p of Object.values(r.patches)) {
      p.painted = stn;
      p.drawn = p.drawnBy[stn];
    }
  }

  _pose(anim, r, withLines) {
    const lb = r.lb;
    // TWIN-FE-TIME: the mesh-view lines (most of a rig's posed points) are posed only while the mesh view draws them,
    // on their own serial, so FE colours alone no longer pose ~4 x 40 k points a step for lines nobody sees
    if (withLines && r.lineSerial !== lb.poseSerial) {
      const la = r.lines.line.geometry.attributes.position;
      // TWIN-SPEED: posed on the graphics card from uniforms when its material can (fe_mesh.js lrPose); the CPU path
      // (4 x 474 kB uploaded a step) only for a centreline longer than the uniforms or a foreign line material
      const gpu = r.lines.line.material?.userData?.lrPose === r.lines.pose && this._poseUniforms(lb, r.lines.pose);
      r.lines.pose.uLrOn.value = gpu ? 1 : 0;
      if (!gpu) {
        anim.poseLimbPoints(lb, r.lines.P0, r.lines.st, r.lines.off, la.array);
        la.needsUpdate = true;
        r.lines.cpuPosed = true;
      } else if (r.lines.cpuPosed) {
        la.array.set(r.lines.P0); // back to the CAD-pose points the shader poses
        la.needsUpdate = true;
        r.lines.cpuPosed = false;
      }
      r.lineSerial = lb.poseSerial;
    }
    if (r.serial === lb.poseSerial && (!this.smooth || r.normals)) return false;
    for (const p of Object.values(r.patches)) anim.poseLimbPoints(lb, p.P0, p.st, p.off, p.positions());
    r.patches.root.pos.needsUpdate = true; // the limb's own position buffer (FIX-PERF2): one upload with the limb's
    // flat shading (the FE view's choice when its parts draw flat) takes its normals from the screen: none to compute;
    // smooth: this rig's patch normals in sync (_normals), after it is posed
    r.normals = this.smooth;
    r.serial = lb.poseSerial;
    return true;
  }

  // The FE view's overlay material for this look on the patches (also called when the look changes, before any render).
  // TWIN-GAB5: one material per limb (the same shader program: same key), so each limb's uFeScale follows its load.
  applyLook(look, feStress) {
    const m = feStress?.overlayMaterial ? feStress.overlayMaterial(look) : null;
    if (!m) return;
    this.mat = m;
    this.smooth = !m.flatShading;
    for (const r of this.rigs.values()) {
      const mr = feStress.overlayMaterial(look, r.sid);
      if (r.patchMesh && r.patchMesh.material !== mr) r.patchMesh.material = mr;
    }
  }

  // Before every render. feOn: the FE stress colours are shown; mesh: the FE mesh overlay's material, or null (off).
  sync({ anim, feOn, mesh, feStress, payload, sampleIdx, look }) {
    const want = (feOn || !!mesh) && anim && Object.keys(anim.limbs || {}).length > 0;
    if (!want) {
      this.group.visible = this.meshGroup.visible = false;
      return;
    }
    if (!this.data) {
      this.ensure();
      this.group.visible = this.meshGroup.visible = false;
      return;
    }
    const t0 = performance.now();
    this.anim = anim;
    this._attach(anim);
    if (feOn) this.applyLook(look, feStress);
    let posed = false;
    this._state = {};
    for (const r of this.rigs.values()) {
      const sum = feStress?.pickSummary?.(r.node, payload, sampleIdx) || null;
      // TWIN-GAB5: in the live Auto view the root and tip show the LIMB-ROOT state nearest to the sample's limb strain,
      // scaled by strain / the state's (limb_load.js); a chosen case or the baked view keeps the case map at 1.0x
      const auto = feStress && feStress.scaleMode === "live" && (!feStress.caseOverride || feStress.caseOverride === "auto");
      const ls = auto && sum && feStress.limbFollows?.(r.node, payload, sampleIdx) ? limbRootStateAt(payload, sampleIdx, this.data.case_map[sum.load_case]) : null;
      const stn = ls && this.data.states[ls.name] ? ls.name : sum ? this.data.case_map[sum.load_case] || null : null;
      const kScale = ls && stn === ls.name ? ls.scale : 1.0;
      const um = r.patchMesh.material?.userData?.fe;
      // Weak point (TWIN-GAB5): the limb's own cycle maximum (beam and these patches, FEStressView.weakMax) is 1.0
      const wk = feStress?.colourMode === "weak" ? (feStress._weakK?.get(r.node) ?? 1) : 1;
      if (um && r.patchMesh.material !== this.mat) um.uFeScale.value = kScale * wk; // never the shared material
      const vis = r.lb.part.mesh.visible && !r.lb.part.hiddenFor;
      const show = feOn && !!stn && vis && !!this.mat;
      for (const p of Object.values(r.patches)) p.visible = show;
      if (show) this._showState(r, stn);
      r.lines.line.visible = !!mesh && vis;
      const lm = mesh ? this._lineMat(r, mesh) || mesh : null;
      if (lm && r.lines.line.material !== lm) {
        r.lines.line.material = lm;
        r.lineSerial = -1; // the new material's pose uniforms (or the CPU path) are filled at this pose
      }
      const rPosed = show || (mesh && vis) ? this._pose(anim, r, !!mesh && vis) : false;
      posed = rPosed || posed;
      const reindexed = this._setIndex(r);
      r.patchMesh.visible = show;
      if ((rPosed || reindexed) && this.smooth && show) this._normals(r);
      this._state[r.node] = { limb: r.sid, case: sum?.load_case ?? null, state: stn, shown: show, sign: r.sign,
        scale: kScale, limb_strain_pct: ls?.eps ?? null, key_strain_pct: ls?.key ?? null,
        reason: feOn && !stn ? `no LIMB-ROOT state beside ${sum?.load_case ?? "this case"}: root and tip stay masked (dark grey)` : null };
    }
    this.group.visible = !!feOn;
    this.meshGroup.visible = !!mesh;
    if (posed) {
      this.lastPoseMs = performance.now() - t0;
      this.poses += 1;
    }
  }

  // TWIN-GAB5 Weak point: the highest |strain| / display allowable the root and tip patches show over the cycle for this
  // limb (each sample's state and scale, as sync picks them), so the limb's own maximum includes its root and tip.
  cycleMaxU(node, payload, feStress) {
    if (!this.data || !payload?.samples) return 0;
    const disp = this.data.display_allowable_pct;
    let best = 0;
    const auto = feStress && feStress.scaleMode === "live" && (!feStress.caseOverride || feStress.caseOverride === "auto");
    for (let i = 0; i < payload.samples.length; i++) {
      const sum = feStress?.pickSummary?.(node, payload, i);
      const base = sum ? this.data.case_map[sum.load_case] : null;
      if (!base) continue;
      const ls = auto && feStress.limbFollows?.(node, payload, i) ? limbRootStateAt(payload, i, base) : null;
      const stn = ls && this.data.states[ls.name] ? ls.name : base;
      const S = this.data.states[stn];
      if (!S) continue;
      const k = ls && stn === ls.name ? ls.scale : 1.0;
      for (const kind of patchKinds(this.data)) {
        const e = Math.max(Math.abs(S[kind].drawn_max_pct), Math.abs(S[kind].drawn_min_pct));
        best = Math.max(best, (e * k) / disp);
      }
    }
    return best;
  }

  // The FE panel's lines for a limb (what the root and tip show, labelled).
  panelHtml(node) {
    const st = this._state[node];
    if (!st || !this.data) return "";
    if (!st.state) return st.reason ? `<div class="muted fe-limbroot">Root / tip: ${st.reason}</div>` : "";
    const S = this.data.states[st.state];
    const f = (v) => (typeof v === "number" ? v.toFixed(4) : "—");
    const cs = S.root.contact_strain || {};
    return `<div class="fe-limbroot"><b>Root and tip (LIMB-ROOT, ${st.state}):</b> 2D plane-stress section result, the same across the width; ` +
      `<span class="prov prov-simulated">simulated</span> loads (p2_sized), material assumed (nominal; ${this.data.material_range}). ` +
      `Root s ${this.data.root_s_range[0]}..${this.data.root_s_range[1]} mm: tension face ${f(S.root.peaks.top_max_pct)} % (s ${S.root.peaks.top_at.toFixed(2)}), ` +
      `compression face ${f(S.root.peaks.bot_min_pct)} % (s ${S.root.peaks.bot_at.toFixed(2)}, base mesh` +
      (cs.hertz_total_min_pct != null ? `; under the crown contact with its surface term ${f(cs.hertz_total_min_pct)} % against 0.77 %: ${cs.verdict}` : "") +
      `; root on the retainer crown f_R300e, LIMB-CROWN2). ` +
      `Tip a ${this.data.tip_a_range[0].toFixed(2)}..${this.data.tip_a_range[1]} mm: ${f(S.tip.peaks.top_max_pct)} / ${f(S.tip.peaks.bot_min_pct)} %. ` +
      (st.limb_strain_pct != null ? `Shown at ${st.scale.toFixed(3)} x this state: the sample's limb strain ${st.limb_strain_pct.toFixed(4)} % over the state's ${st.key_strain_pct.toFixed(4)} % (nearest solved state). ` : "") +
      `Colour |strain| / 0.78 % (display only).</div>`;
  }

  // LIMB-DRAW-OFF: `shown` and `visible` say what is on the screen. With the FE colours (or the mesh view) off the patches
  // (or lines) are hidden and no longer follow the limb: their positions are then those of the last sample shown.
  state() {
    const limbs = {}, on = this.group.visible, meshOn = this.meshGroup.visible;
    for (const r of this.rigs.values()) {
      const P = {};
      for (const [k, p] of Object.entries(r.patches)) {
        const a = p.positions();
        const at = (i) => (i == null ? null : [a[3 * i], a[3 * i + 1], a[3 * i + 2]].map((v) => Number(v.toFixed(3))));
        P[k] = { visible: on && p.visible, n_vertices: p.st.length, drawn: p.drawn ? { state: p.drawn.state, max_pct: p.drawn.max_pct, min_pct: p.drawn.min_pct, at_max: at(p.drawn.iMax), at_min: at(p.drawn.iMin), st_max: p.st[p.drawn.iMax] - patchBase(this.data, r.lb, k), st_min: p.st[p.drawn.iMin] - patchBase(this.data, r.lb, k) } : null,
          x0_station: patchBase(this.data, r.lb, k), x_range: [p.X[0], p.X[p.X.length - 1]] };
      }
      const cur = this.anim?.limbs?.[r.sid];
      const part = typeof window !== "undefined" ? window.PX2V?.S?.byNode?.[r.node] : null;
      const diag = { current: cur === r.lb, posed: !!r.lb.posed, lb_serial: r.lb.poseSerial ?? null, s0: r.lb.s0, sT: r.lb.sT,
        c0: r.lb.centreline[0], cur_s0: cur?.s0 ?? null, cur_c0: cur?.centreline?.[0] ?? null, cur_posed: !!cur?.posed,
        cur_serial: cur?.poseSerial ?? null, part_same: part ? part === r.lb.part : null,
        geom_same: part ? part.mesh.geometry === r.lb.part.mesh.geometry : null };
      limbs[r.node] = { sid: r.sid, sign: r.sign, serial: r.serial, diag, lines: { visible: meshOn && r.lines.line.visible, n_segments: r.lines.nSegments }, patches: P, ...this._state[r.node], shown: on && !!this._state[r.node]?.shown };
    }
    return { loaded: !!this.data, error: this.error, poses: this.poses, lastPoseMs: this.lastPoseMs, tip_exit_s_mm: this.data?.tip_exit_s_mm ?? null, limbs };
  }
}
