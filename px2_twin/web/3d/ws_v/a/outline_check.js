// TOY-OUTLINE self-check (read by test_outline_merge.py): numbers only, no picture leaves the page.
//   static   : the static set computed from the payload (outline_merge.js) against Animator.update itself: every
//              merged part is at its CAD pose (identity) at every sample, every part a rigid pose or rule moves does
//              move at some sample
//   calls    : draw calls with the merged outlines and with one outline per part, same page, same view
//   uploads  : buffer / texture uploads and shader compiles while the effort colours flip and three static parts
//              are hidden and shown through the part tree (after one warm-up round)
//   pixels   : 6 views (default page, the 5 camera presets incl. the trigger cut-away; 3 samples; effort colours on
//              and off) plus the tree toggle, a selected part and the Outlines switch, each rendered with both paths
//              in this session: pixels differing by more than 3/255 in any channel
import { nearIdentity, sameMatrix, outlineGroups, OUTLINE_LAYER } from "../../outline_merge.js";

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const UPLOAD_KEYS = ["bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D", "texImage3D", "texSubImage3D", "compressedTexImage2D"];
const DIFF_LEVEL = 3; // a pixel differs when a channel differs by more than 3/255 (TOY-OUTLINE spec, fixed)

function countGl(gl) {
  const counts = Object.fromEntries([...UPLOAD_KEYS, "compileShader"].map((k) => [k, 0]));
  const orig = {};
  for (const k of Object.keys(counts)) {
    if (typeof gl[k] !== "function") continue;
    orig[k] = gl[k];
    gl[k] = function (...a) {
      counts[k] += 1;
      return orig[k].apply(this, a);
    };
  }
  return { counts, restore: () => Object.assign(gl, orig) };
}

function colour(c) {
  document.querySelector(`#va-colour [data-colour="${c}"]`).click();
}

function treeBox(node) {
  return document.querySelector(`#tree li[data-node="${CSS.escape(node)}"] input`);
}

function setTree(node, on) {
  const cb = treeBox(node);
  cb.checked = on;
  cb.dispatchEvent(new Event("change"));
}

export async function outlineCheck() {
  const V = window.PX2V;
  const S = V.S;
  const L = S.looks;
  const R = L.renderer;
  const gl = R.getContext();
  const res = { errors: [] };

  // ---- static set and bodies against Animator.update at every sample
  const G = outlineGroups(S.parts, S.anim);
  const st = { nodes: G.static, moving: G.moving, samples: G.samples };
  const n = st.samples;
  const mergedNodes = new Set([...G.static, ...G.bodies.flatMap((b) => [...b.nodes])]);
  res.n_parts = S.parts.length;
  res.n_static = st.nodes.size;
  res.bodies = G.bodies.map((b) => [b.key, b.nodes.size]);
  res.n_body_parts = G.bodies.reduce((a, b) => a + b.nodes.size, 0);
  res.n_samples = n;
  res.moving_by_kind = {};
  for (const why of Object.values(st.moving)) {
    const k = why.split(" ")[0];
    res.moving_by_kind[k] = (res.moving_by_kind[k] || 0) + 1;
  }
  res.merged_built = !!L.merged && L.merged.nodes.size === mergedNodes.size && [...mergedNodes].every((x) => L.merged.nodes.has(x)) &&
    L.merged.groups.length === G.bodies.length + (G.static.size ? 1 : 0);
  let idxSum = 0;
  let idxGot = 0;
  let posBad = 0;
  for (const grp of L.merged?.groups || []) {
    const g = grp.line.geometry;
    idxGot += g.index.count;
    const P = g.attributes.position.array;
    const slot = g.attributes.outlinePart.array;
    const I = g.index.array;
    let w = 0;
    for (let k = 0; k < S.parts.length; k++) {
      const p = S.parts[k];
      if (!grp.nodes.has(p.node)) continue;
      const src = p.edges.geometry.attributes.position;
      idxSum += p.edges.geometry.index.count;
      for (const v of p.edges.geometry.index.array) {
        const m = I[w++];
        if (slot[m] !== k || P[3 * m] !== src.getX(v) || P[3 * m + 1] !== src.getY(v) || P[3 * m + 2] !== src.getZ(v)) posBad += 1;
      }
    }
  }
  res.merged_index = idxGot;
  res.merged_index_expected = idxSum;
  res.merged_vertex_mismatch = posBad;
  res.merged_uniform_vec4 = L._mergedMat ? L._mergedMat.userData.outlineState.length / 4 : 0;

  const everMoved = new Set();
  const staticMoved = new Set();
  const bodySplit = new Set();
  for (let i = 0; i < n; i++) {
    V.setSample(i);
    for (const p of S.parts) {
      if (nearIdentity(p.mesh.matrix)) continue;
      everMoved.add(p.node);
      if (st.nodes.has(p.node)) staticMoved.add(p.node);
    }
    for (const b of G.bodies) {
      const m = S.parts.filter((p) => b.nodes.has(p.node));
      for (const p of m) if (!sameMatrix(p.mesh.matrix, m[0].mesh.matrix)) bodySplit.add(p.node);
    }
  }
  res.static_moved_in_animator = [...staticMoved];
  res.body_parts_apart_in_animator = [...bodySplit];
  res.rigid_or_rule_never_moved = Object.entries(st.moving).filter(([node, why]) => /^(rigid|rule)/.test(why) && !everMoved.has(node)).map(([x]) => x);

  // ---- draw calls, both paths, same view
  const calls = () => {
    V.draw();
    return R.info.render.calls;
  };
  const both = () => {
    L.setOutlineMerge(true);
    const on = calls();
    L.setOutlineMerge(false);
    const off = calls();
    L.setOutlineMerge(true);
    return { merged: on, per_part: off, fewer: off - on };
  };
  colour("materials");
  V.setSample(100);
  await V.setCameraPreset("hero", 0);
  await wait(300);
  res.calls = { materials_s100: both() };
  colour("effort");
  V.setSample(100);
  await wait(300);
  res.calls.effort_s100 = both();
  // per-part path: one draw per shown member; merged path: one draw per group
  res.expected_fewer = (L.merged?.groups || []).reduce((a, g) => a + S.parts.filter((p) => g.nodes.has(p.node) && p.edges.visible).length - 1, 0);

  // ---- uploads while colours flip and three static parts are hidden and shown (after one warm-up round)
  const three = S.parts.filter((p) => st.nodes.has(p.node) && p.mesh.visible && treeBox(p.node)).slice(0, 3).map((p) => p.node);
  res.toggled_parts = three;
  const slotOf = (node) => S.byNode[node].edges.userData.slot;
  const state = () => Array.from(L._mergedMat.userData.outlineState);
  const round = async (rec) => {
    colour("materials");
    await wait(300);
    V.draw();
    const sMat = state();
    colour("effort");
    await wait(300);
    V.draw();
    const sEff = state();
    for (const x of three) setTree(x, false);
    V.draw();
    const sHid = state();
    for (const x of three) setTree(x, true);
    V.draw();
    const sShow = state();
    if (rec) {
      rec.state_changed_by_colour = sMat.filter((v, k) => v !== sEff[k]).length;
      const hist = (a) => a.reduce((h, v) => ((h[v] = (h[v] || 0) + 1), h), {});
      rec.state_hist = { materials: hist(sMat), effort: hist(sEff) };
      rec.hidden_state = three.map((x) => sHid[slotOf(x)]);
      rec.shown_state = three.map((x) => sShow[slotOf(x)]);
      rec.shown_matches_before = three.every((x) => sShow[slotOf(x)] === sEff[slotOf(x)]);
    }
    await wait(50);
  };
  await round(null);
  const c = countGl(gl);
  const rec = {};
  try {
    await round(rec);
  } finally {
    c.restore();
  }
  rec.gl = c.counts;
  res.uploads = rec;

  // ---- pixels: both paths, same session
  const W = gl.drawingBufferWidth;
  const H = gl.drawingBufferHeight;
  const a = new Uint8Array(W * H * 4);
  const b = new Uint8Array(W * H * 4);
  const grab = (buf) => {
    V.draw();
    gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, buf);
  };
  const compare = () => {
    L.setOutlineMerge(true);
    grab(a);
    const layersOk = !L.outlines || S.parts.every((p) => !p.edges?.userData.merged || p.edges.layers.mask === 1 << OUTLINE_LAYER);
    L.setOutlineMerge(false);
    grab(b);
    L.setOutlineMerge(true);
    let nd = 0;
    let maxd = 0;
    let lit = 0;
    for (let k = 0; k < a.length; k += 4) {
      const d = Math.max(Math.abs(a[k] - b[k]), Math.abs(a[k + 1] - b[k + 1]), Math.abs(a[k + 2] - b[k + 2]), Math.abs(a[k + 3] - b[k + 3]));
      if (d > maxd) maxd = d;
      if (d > DIFF_LEVEL) nd += 1;
      if (a[k] || a[k + 1] || a[k + 2]) lit += 1;
    }
    return { px: W * H, differ: nd, differ_pct: +((100 * nd) / (W * H)).toFixed(5), max_diff: maxd, lit, layers_ok: layersOk };
  };
  const pix = {};
  // default page: the camera the page opened with (kept by the test before any preset), materials, sample 0
  colour("materials");
  V.setSample(0);
  if (window.__outlineHome) {
    V.camera.position.fromArray(window.__outlineHome.pos);
    V.controls.target.fromArray(window.__outlineHome.tgt);
    V.controls.update();
  }
  await wait(300);
  pix.default_s0_materials = compare();
  const views = [["hero", 40, "materials"], ["side", 120, "effort"], ["top", 200, "effort"], ["trigger", 120, "materials"], ["cam", 200, "effort"]];
  for (const [view, i, col] of views) {
    colour(col);
    V.setSample(Math.min(i, n - 1));
    await V.setCameraPreset(view, 0);
    await wait(300);
    pix[`${view}_s${i}_${col}`] = compare();
    if (view === "trigger") {
      res.cutaway = { n: S.cutaway?.nodes.length || 0, merged_state_zero: (S.cutaway?.nodes || []).filter((x) => S.byNode[x].edges?.userData.merged).every((x) => L._mergedMat.userData.outlineState[slotOf(x)] === 0) };
    }
  }
  res.pixels = pix;

  // ---- behaviours, each compared path against path
  const beh = {};
  colour("effort");
  V.setSample(100);
  await V.setCameraPreset("hero", 0);
  await wait(300);
  for (const x of three) setTree(x, false);
  beh.tree_hidden = compare();
  for (const x of three) setTree(x, true);
  V.select(three[0]);
  await wait(200);
  beh.selected_static = compare();
  beh.selected_state = L._mergedMat.userData.outlineState[slotOf(three[0])];
  V.select(null);
  document.querySelector('#va-outlines [data-outlines="off"]').click();
  await wait(200);
  beh.switch_off = compare();
  beh.switch_off_calls = { merged: calls(), group_visible: L.edgeGroup.visible };
  L.setOutlineMerge(false);
  beh.switch_off_calls.per_part = calls();
  L.setOutlineMerge(true);
  document.querySelector('#va-outlines [data-outlines="on"]').click();
  await wait(200);
  beh.switch_on = compare();
  res.behaviours = beh;
  return res;
}
