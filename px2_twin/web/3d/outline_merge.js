// TOY-OUTLINE: the outlines of the parts that never move, drawn in one call instead of one call per part; and (the
// spec's floor of 150 fewer draws is out of reach with the static parts alone: 118 of 232 parts are static over the
// p2_pick payload) the outlines of each moving rigid body's parts in one call per body, with the body's matrix.
//
// Which parts: computed from the payload, never listed. A part is static when the matrix the Animator gives it is the
// identity (its CAD pose, partsRoot is the identity) at every sample of the payload: the same branches as
// Animator.update (rigid pose, ride_with, display driver, display rule) evaluated for every sample, within
// STATIC_TOL. A bent limb, a part swapped for a string tube and a part hidden for the shot (hiddenFor) is never static.
// Between two samples a static part stays static: Animator.update blends two poses that both give the identity.
// The browser test (test_outline_merge.py) checks the computation against Animator.update itself at every sample.
//
// How: the static parts' feature-edge vertices (only those the edges use) are copied once per payload into one
// LineSegments, with one integer per vertex: the part's index in S.parts. Per part, what was the outline's `visible`
// plus its dark / light material is one value in a uniform array (0 hidden, 1 on-dark lines, 2 on-light lines), four
// parts per vec4, written in LookManager.syncOutlines. A uniform write is not an upload: no buffer or texture is
// written per frame, nor when a part's colour or visibility changes. The shader takes the colour and opacity of the
// two existing outline materials (looks.js EDGE_ON_DARK / EDGE_ON_LIGHT, the same THREE.Color objects) and drops a
// hidden part's lines by placing them outside the clip volume. Vertex positions and the 0.1 % pull toward the camera
// are the same arithmetic as the per-part path, so a line covers the same pixels.
import * as THREE from "three";
import { deltaMatrix, poseMatrix } from "./animate.js";

export const STATIC_TOL = 1e-9; // largest |M - I| entry (mm for the translation column) still called the CAD pose
export const OUTLINE_LAYER = 31; // a merged part's own LineSegments sits on this layer: kept for its state, not drawn

// true when matrices a and b agree within tol in every entry
export function sameMatrix(a, b, tol = STATIC_TOL) {
  const x = a.elements;
  const y = b.elements;
  for (let k = 0; k < 16; k++) if (Math.abs(x[k] - y[k]) > tol) return false;
  return true;
}

export function nearIdentity(m, tol = STATIC_TOL) {
  const e = m.elements;
  for (let k = 0; k < 16; k++) if (Math.abs(e[k] - (k % 5 === 0 ? 1 : 0)) > tol) return false;
  return true;
}

// The matrix Animator.update gives rigid part r at sample i (no blend), or null for the identity.
function rigidMatrixAt(anim, r, i) {
  if (!r.animated && !r.display) return null;
  const got = anim.pose(r.id, i);
  if (!got) {
    const par = r.rideWith ? anim.rigid[r.rideWith] : null;
    return par ? rigidMatrixAt(anim, par, i) : null;
  }
  return deltaMatrix(got.pose, r.display ? r.display.cad : r.cad);
}

// The angle Animator.update leaves on rigid part r at sample i (read by the display rules), or null.
function rigidAngleAt(anim, r, i) {
  if (!r || (!r.animated && !r.display)) return null;
  const got = anim.pose(r.id, i);
  return got ? got.pose.angle_deg : null;
}

// { nodes: Set of static nodes, moving: { node: reason } } over the payload the Animator holds. Without an Animator
// (no part map) every shown part is static; without a payload nothing is merged (the Animator has nothing to say).
export function staticOverPayload(parts, anim) {
  const moving = {};
  const nodes = new Set();
  if (anim && !anim.payload) return { nodes, moving, samples: 0 };
  const n = anim ? anim.payload.samples.length : 0;
  if (anim) {
    for (const r of Object.values(anim.rigid)) {
      let why = null;
      for (let i = 0; i < n && !why; i++) {
        const M = rigidMatrixAt(anim, r, i);
        if (M && !nearIdentity(M)) why = `rigid ${r.id} moves (sample ${i})`;
      }
      if (why) for (const p of r.nodes) moving[p.node] = why;
    }
    for (const d of Object.values(anim.rules)) {
      let why = null;
      for (let i = 0; i < n && !why; i++) {
        const a = rigidAngleAt(anim, anim.rigid[d.driver], i);
        if (a === null) continue;
        const deg = anim.ruleAngle(d, a);
        const M = poseMatrix({ ...d.pivot, angle_deg: deg }).multiply(poseMatrix({ ...d.pivot, angle_deg: 0 }).invert());
        if (!nearIdentity(M)) why = `rule ${d.id} turns it (sample ${i})`;
      }
      // a rule's matrix is written after the rigid parts' (Animator.update order): it decides for its nodes
      for (const p of d.nodes) {
        if (why) moving[p.node] = why;
        else if (moving[p.node]?.startsWith("rigid")) delete moving[p.node];
      }
    }
    // SMALL-MOVERS: each of them moves somewhere in the cycle (and its rule reads other drawn parts): never static
    for (const d of Object.values(anim.movers)) for (const p of d.nodes) moving[p.node] = `mover ${d.id} moves it`;
    for (const lb of Object.values(anim.limbs)) moving[lb.node] = `bends (${lb.sid})`;
    for (const tb of Object.values(anim.tubes)) moving[tb.node] = `tube (${tb.sid})`;
  }
  for (const p of parts) {
    if (p.hiddenFor && !moving[p.node]) moving[p.node] = `hidden for ${p.hiddenFor}`;
    if (!moving[p.node] && p.edges) nodes.add(p.node);
  }
  return { nodes, moving, samples: n };
}

// The merge groups over the payload: { static: Set (drawn with the identity), bodies: [{ key, nodes: Set }] (each a
// moving rigid body or display rule of two parts or more: its parts share one matrix, Animator.applyRigid, so they are
// drawn in one call with that matrix), moving, samples }. A limb, a tube-replaced or hidden part and a body of one part
// keep their own outline. bodies = false: the static set only (?outlines=static).
export function outlineGroups(parts, anim, bodies = true) {
  const st = staticOverPayload(parts, anim);
  const out = { static: st.nodes, bodies: [], moving: st.moving, samples: st.samples };
  if (!anim || !anim.payload || !bodies) return out;
  const own = new Set(parts.filter((p) => p.edges).map((p) => p.node));
  const add = (key, nodes, prefix) => {
    const set = new Set(nodes.map((p) => p.node).filter((n) => own.has(n) && st.moving[n]?.startsWith(prefix)));
    if (set.size >= 2) out.bodies.push({ key, nodes: set });
  };
  for (const r of Object.values(anim.rigid)) add(`rigid:${r.id}`, r.nodes, `rigid ${r.id} `);
  for (const d of Object.values(anim.rules)) add(`rule:${d.id}`, d.nodes, `rule ${d.id} `);
  for (const d of Object.values(anim.movers)) add(`mover:${d.id}`, d.nodes, `mover ${d.id} `);
  return out;
}

// One LineSegments holding the outlines of `parts` whose node is in `nodes` (vertices as in the part's own geometry,
// the CAD frame: drawn with the identity for the static set, with the body's matrix for a body). slots: the part's
// index in the parts array (the state array's index, shared by every merged draw).
export function mergedOutlineGeometry(parts, nodes) {
  let nIdx = 0;
  for (const p of parts) if (nodes.has(p.node)) nIdx += p.edges.geometry.index.count;
  const pos = [];
  const slot = [];
  const index = nIdx > 0 ? new Uint32Array(nIdx) : new Uint32Array(0);
  let w = 0;
  let nv = 0;
  for (let k = 0; k < parts.length; k++) {
    const p = parts[k];
    if (!nodes.has(p.node)) continue;
    const src = p.edges.geometry.attributes.position;
    const idx = p.edges.geometry.index.array;
    const map = new Int32Array(src.count).fill(-1);
    for (let j = 0; j < idx.length; j++) {
      const v = idx[j];
      let m = map[v];
      if (m < 0) {
        m = map[v] = nv++;
        pos.push(src.getX(v), src.getY(v), src.getZ(v));
        slot.push(k);
      }
      index[w++] = m;
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3));
  g.setAttribute("outlinePart", new THREE.BufferAttribute(new Uint16Array(slot), 1));
  g.setIndex(new THREE.BufferAttribute(nv > 65535 ? index : Uint16Array.from(index), 1));
  g.computeBoundingSphere();
  return g;
}

// The merged outline material: the existing outline material's shader (LineBasicMaterial, same pull toward the
// camera), colour and opacity from the part's state. nSlots: parts in the mesh set (fixed per mesh set, so the
// program is compiled once per mesh set). dark / light: looks.js's two outline materials (their colours are read live).
export function mergedOutlineMaterial(nSlots, dark, light, pull) {
  const nVec = Math.max(1, Math.ceil(nSlots / 4));
  const state = { value: new Float32Array(4 * nVec) };
  const m = new THREE.LineBasicMaterial({ color: 0xffffff, opacity: 1, transparent: true, depthWrite: false, toneMapped: false });
  m.onBeforeCompile = (sh) => {
    sh.uniforms.outlineState = state;
    sh.uniforms.outlineDark = { value: dark.color };
    sh.uniforms.outlineLight = { value: light.color };
    sh.uniforms.outlineDarkA = { get value() { return dark.opacity; } };
    sh.uniforms.outlineLightA = { get value() { return light.opacity; } };
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", `#include <common>
attribute float outlinePart;
uniform vec4 outlineState[${nVec}];
uniform vec3 outlineDark;
uniform vec3 outlineLight;
uniform float outlineDarkA;
uniform float outlineLightA;
flat varying vec4 vOutlineCol;`)
      .replace("#include <project_vertex>", `#include <project_vertex>
  mvPosition.xyz *= ${pull};
  gl_Position = projectionMatrix * mvPosition;
  int oSlot = int(outlinePart + 0.5);
  float oState = outlineState[oSlot / 4][oSlot - 4 * (oSlot / 4)];
  vOutlineCol = oState > 1.5 ? vec4(outlineLight, outlineLightA) : vec4(outlineDark, outlineDarkA);
  if (oState < 0.5) gl_Position = vec4(0.0, 0.0, 2.0, 1.0);`);
    sh.fragmentShader = sh.fragmentShader
      .replace("void main() {", "flat varying vec4 vOutlineCol;\nvoid main() {")
      .replace("vec4 diffuseColor = vec4( diffuse, opacity );", "vec4 diffuseColor = vOutlineCol;");
  };
  m.customProgramCacheKey = () => `px2-outline-merged-${nVec}`;
  m.userData.outlineState = state.value;
  return m;
}
