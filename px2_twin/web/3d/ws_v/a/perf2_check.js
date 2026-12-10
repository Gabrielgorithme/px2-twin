// PERF-2 checks (overlay pooling): numbers only, no screenshots. Run inside ?perfcheck=1 (test_perf.py) and alone with
// ?perfcheck=perf2. snapOverlays() is also what recorded perf2_reference.json from the pre-PERF-2 code.
import * as THREE from "three";
import { perf } from "../../perf.js";
import { arrowLength } from "../../overlays.js";

const r9 = (x) => +Number(x).toFixed(9);

// Every overlay that draws in 3D on (or only the force ones: frame + forces); every force family on.
export function allOverlaysOn(V, keys = ["frame", "forces", "contacts", "simlines"]) {
  const reg = V.overlays;
  for (const d of reg.defs) if (["frame", "forces", "contacts", "simlines"].includes(d.key)) reg.state[d.key].enabled = keys.includes(d.key);
  V.S.forceFamiliesOff?.clear?.();
}

// The five samples spread over the timeline.
export function fiveSamples(V) {
  const N = V.S.payload.samples.length;
  return [0, 1, 2, 3, 4].map((k) => Math.round((k * (N - 1)) / 4));
}

function arrowRec(a, kind) {
  const o = a.getWorldPosition(new THREE.Vector3());
  const d = new THREE.Vector3(0, 1, 0).applyQuaternion(a.getWorldQuaternion(new THREE.Quaternion()));
  const head = a.children[a.children.length - 1];
  const m = head.material;
  return {
    kind, name: a.name, key: a.userData.forceKey ?? a.userData.extraKey ?? null, N: a.userData.N ?? null,
    o: o.toArray().map(r9), d: d.toArray().map(r9), len: r9(arrowLength(a)), meshes: a.children.length,
    colour: m.color.getHex(), opacity: m.opacity, transparent: m.transparent, emissive: m.emissive.getHex(),
    ei: m.emissiveIntensity, depthTest: m.depthTest,
  };
}

// Every force arrow (frame forces, extra, legend) and every label on the page, as drawn now.
export function snapOverlays(V) {
  const g = V.overlays.groups.forces;
  g.updateMatrixWorld(true);
  const arrows = [];
  for (const c of g.children) {
    if (c.userData.forceKey) arrows.push(arrowRec(c, "frame"));
    else if (c.name === "force-extra") for (const x of c.children) arrows.push(arrowRec(x, "extra"));
    else if (c.name === "force-legend") arrows.push(arrowRec(c, "legend"));
  }
  const labels = V.overlays.labels
    .map((l) => ({ ov: l.el.dataset.overlay, cls: l.el.className, html: l.el.innerHTML, pos: l.pos.toArray().map(r9) }))
    .map((x) => JSON.stringify(x))
    .sort();
  return { visible: g.visible, arrows, labels };
}

// At each of the five samples: unpinned, then the first frame arrow pinned, then the first extra arrow pinned.
export function snapFive(V) {
  allOverlaysOn(V);
  const out = [];
  for (const idx of fiveSamples(V)) {
    V.pinForce(null);
    V.setSample(idx);
    const a = snapOverlays(V);
    const g = V.overlays.groups.forces;
    const k1 = g.children.find((c) => c.userData.forceKey)?.userData.forceKey || null;
    const k2 = g.getObjectByName("force-extra")?.children[0]?.userData.extraKey || null;
    let b = null;
    let c = null;
    if (k1) { V.pinForce(k1); b = snapOverlays(V); }
    if (k2) { V.pinForce(k2); c = snapOverlays(V); }
    V.pinForce(null);
    out.push({ idx, u: V.S.u, unpinned: a, pin_frame: { key: k1, snap: b }, pin_extra: { key: k2, snap: c } });
  }
  return out;
}

// Largest difference between two snapFive() results: numbers by absolute difference, everything else must be equal.
export function compareFive(ref, got) {
  let maxDev = 0;
  const mism = [];
  const cmp = (a, b, path) => {
    if (typeof a === "number" && typeof b === "number") {
      const d = Math.abs(a - b);
      if (d > maxDev) maxDev = d;
      if (!(d <= 1e-6)) mism.push({ path, ref: a, got: b });
    } else if (Array.isArray(a) && Array.isArray(b)) {
      if (a.length !== b.length) mism.push({ path: `${path}.length`, ref: a.length, got: b.length });
      for (let i = 0; i < Math.min(a.length, b.length); i++) cmp(a[i], b[i], `${path}[${i}]`);
    } else if (a && b && typeof a === "object" && typeof b === "object") {
      for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) {
        if (k === "u") continue; // same sample index
        cmp(a[k], b[k], `${path}.${k}`);
      }
    } else if (a !== b) mism.push({ path, ref: a, got: b });
  };
  cmp(ref, got, "");
  return { max_abs_dev: maxDev, mismatches: mism.length, first: mism.slice(0, 8) };
}

function memGeoms(renderer) {
  return renderer.info.memory.geometries;
}

// The PERF-2 gates. ref: perf2_reference.json (recorded from the pre-PERF-2 code), or null.
export async function measurePerf2Checks(V, renderer, ref) {
  const reg = V.overlays;
  const S = V.S;
  const N = S.payload.samples.length;
  const res = {};
  const saved = Object.fromEntries(reg.defs.map((d) => [d.key, reg.state[d.key].enabled]));
  try {
    // 1. parity with the old code: recorded reference (if its timeline matches) and the same-run legacy path
    const got = snapFive(V);
    reg.legacy = true;
    let legacy;
    try {
      legacy = snapFive(V);
    } finally {
      reg.legacy = false;
    }
    const again = snapFive(V); // pooled again after the legacy pass (pool survives a switch)
    res.parity_legacy_same_run = compareFive(legacy, got);
    res.parity_after_switch = compareFive(got, again);
    if (ref) {
      const fp = (x) => x.map((s) => s.idx).join(",") + `|${N}`;
      res.reference = { n_samples: ref.n_samples, samples: ref.five.map((s) => s.idx), timeline_match: ref.n_samples === N && fp(ref.five) === fp(got) };
      res.parity_reference = compareFive(ref.five, got);
      res.reference.arrows = ref.five.reduce((a, s) => a + s.unpinned.arrows.length, 0);
      res.reference.labels = ref.five.reduce((a, s) => a + s.unpinned.labels.length + (s.pin_frame.snap?.labels.length || 0) + (s.pin_extra.snap?.labels.length || 0), 0);
    }

    // 2. 200 setU steps, every force overlay on (all families) and the frame; contacts and simlines (rebuilt at
    //    every step, not force arrows) off as by default
    V.pinForce(null);
    const steps = Array.from({ length: 205 }, (_, k) => Math.floor(((k * 37) % 200) * (N - 1) / 199));
    allOverlaysOn(V, ["frame", "forces"]);
    for (let k = 0; k < 5; k++) V.setSample(steps[k]); // warm-up of the overlays: 5 steps
    V.draw();
    const builds0 = { ...reg.builds };
    const frameKids0 = reg.groups.frame.children.map((c) => c.uuid).join(",");
    const lab = document.getElementById("labels");
    let childList = 0;
    const mo = new MutationObserver((recs) => { for (const r of recs) if (r.type === "childList") childList++; });
    mo.observe(lab, { childList: true });
    const ovGeoms = () => {
      const u = new Set();
      for (const d of reg.defs) reg.groups[d.key].traverse((o) => { if (o.geometry) u.add(o.geometry.uuid); });
      return u;
    };
    const o0 = ovGeoms();
    const g0 = memGeoms(renderer);
    const m0 = reg.materialsCreated();
    const l0 = lab.children.length;
    let gMin = g0, gMax = g0, mMax = m0, lMax = l0;
    const forceGeoms = new Set();
    const forceMats = new Set();
    const ovSeen = new Set();
    let oMin = Infinity;
    let oMax = 0;
    for (let k = 5; k < 205; k++) {
      V.setSample(steps[k]);
      V.draw(); // uploads and disposals both settle at render: count after it
      const og = ovGeoms();
      og.forEach((u) => ovSeen.add(u));
      oMin = Math.min(oMin, og.size); oMax = Math.max(oMax, og.size);
      const g = memGeoms(renderer);
      gMin = Math.min(gMin, g); gMax = Math.max(gMax, g);
      mMax = Math.max(mMax, reg.materialsCreated());
      lMax = Math.max(lMax, lab.children.length);
      reg.groups.forces.traverse((o) => { if (o.geometry) forceGeoms.add(o.geometry.uuid); if (o.material) forceMats.add(o.material.uuid); });
    }
    V.draw();
    mo.takeRecords().forEach((r) => { if (r.type === "childList") childList++; });
    mo.disconnect();
    res.steps_200 = {
      // geometries held by the overlay groups: per step (min / max) and every one seen over the 200 steps
      overlay_geometries_before: o0.size, overlay_geometries_min: oMin, overlay_geometries_max: oMax, overlay_geometries_seen: ovSeen.size,
      // renderer.info.memory.geometries, information only: animate.js rebuilds the string tubes at every step and their
      // number changes with the sample (solid / dashed), overlays on or off
      steps: 200, warmup: 5,
      geometries_before: g0, geometries_min: gMin, geometries_max: Math.max(gMax, memGeoms(renderer)),
      materials_created_before: m0, materials_created_max: mMax,
      label_elements_before: l0, label_elements_max: lMax, labels_childlist_mutations: childList,
      force_geometries_seen: forceGeoms.size, force_materials_seen: forceMats.size,
      frame_rebuilds: (reg.builds.frame || 0) - (builds0.frame || 0),
      frame_same_objects: reg.groups.frame.children.map((c) => c.uuid).join(",") === frameKids0,
    };

    // 3. toggles: off and on restores the same arrows / the same static objects; picking still works
    const idx = steps[100];
    V.setSample(idx);
    const before = snapOverlays(V);
    reg.setEnabled("forces", false);
    const offVisible = reg.groups.forces.visible;
    const offLabels = reg.labels.filter((l) => l.el.dataset.overlay === "forces").length;
    reg.setEnabled("forces", true);
    const after = snapOverlays(V);
    reg.setEnabled("frame", false);
    const frameOff = reg.groups.frame.visible;
    reg.setEnabled("frame", true);
    const frameBack = reg.groups.frame.visible && reg.groups.frame.children.map((c) => c.uuid).join(",") === frameKids0 &&
      reg.labels.filter((l) => l.el.dataset.overlay === "frame").length === 4;
    // force pick at the middle of the longest arrow; part pick at the same pixel sees the part behind it
    V.draw();
    const host = renderer.domElement.getBoundingClientRect();
    const arrows = reg.groups.forces.children.filter((c) => c.userData.forceKey);
    let pick = { force: null, expected: null, part: null };
    const longest = [...arrows].sort((a, b) => arrowLength(b) - arrowLength(a))[0];
    if (longest) {
      const p = longest.localToWorld(new THREE.Vector3(0, arrowLength(longest) * 0.6, 0)).project(V.camera);
      const cx = host.left + ((p.x + 1) / 2) * host.width;
      const cy = host.top + ((1 - p.y) / 2) * host.height;
      const fk = V.pickForceAt(cx, cy);
      const pk = V.pickAt(cx, cy);
      pick = { force: fk, expected: longest.userData.forceKey, on_an_arrow: !!fk, part: pk };
      // a part pick where no arrow is: still a part
      reg.setEnabled("forces", false);
      pick.part_without_arrows = V.pickAt(cx, cy);
      reg.setEnabled("forces", true);
    }
    res.toggles = {
      forces_off_hidden: offVisible === false && offLabels === 0,
      forces_back_equal: compareFive([before], [after]),
      frame_off_hidden: frameOff === false,
      frame_back_same_objects: frameBack,
      pick,
    };

    // 4. overlay stage time: same-run legacy vs pooled, 3 rounds x 60 steps (default overlays, as PERF-0 scenario A)
    for (const d of reg.defs) reg.state[d.key].enabled = saved[d.key];
    const s60 = Array.from({ length: 60 }, (_, k) => Math.floor((k * (N - 1)) / 59));
    const bench = (legacy) => {
      reg.legacy = legacy;
      for (let k = 0; k < 5; k++) V.setSample(s60[k]);
      perf.reset();
      for (const i of s60) V.setSample(i);
      const rep = perf.report();
      return (rep.stages["setU.overlays"]?.total_ms || 0) / s60.length;
    };
    const bR = [];
    const aR = [];
    const wasOn = perf.on;
    perf.on = true;
    try {
      for (let r = 0; r < 3; r++) { bR.push(bench(true)); aR.push(bench(false)); }
    } finally {
      reg.legacy = false;
      perf.on = wasOn;
    }
    const med = (a) => [...a].sort((x, y) => x - y)[1];
    const b = +med(bR).toFixed(3);
    const a = +med(aR).toFixed(3);
    res.paired_overlays = { rounds: 3, steps: 60, legacy_ms: b, pooled_ms: a, reduction_pct: b > 0 ? +(((b - a) / b) * 100).toFixed(1) : 0 };
  } finally {
    for (const d of reg.defs) reg.state[d.key].enabled = saved[d.key];
    reg.legacy = false;
    V.pinForce(null);
  }
  const p = res.parity_legacy_same_run;
  const s = res.steps_200;
  const t = res.toggles;
  res.pass = !!(
    p.mismatches === 0 && res.parity_after_switch.mismatches === 0 &&
    (!res.reference || !res.reference.timeline_match || res.parity_reference.mismatches === 0) &&
    s.overlay_geometries_min === s.overlay_geometries_before && s.overlay_geometries_max === s.overlay_geometries_before &&
    s.overlay_geometries_seen === s.overlay_geometries_before &&
    s.materials_created_max === s.materials_created_before && s.labels_childlist_mutations === 0 &&
    s.label_elements_max === s.label_elements_before && s.frame_rebuilds === 0 && s.frame_same_objects &&
    t.forces_off_hidden && t.forces_back_equal.mismatches === 0 && t.frame_off_hidden && t.frame_back_same_objects &&
    (!t.pick.expected || (t.pick.on_an_arrow && t.pick.part === t.pick.part_without_arrows))
  );
  return res;
}
