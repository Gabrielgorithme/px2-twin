// PERF-FE3: closure of the FE meshes that fail feClosedInfo at its default tolerance, at looser vertex merges, and
// what their open edges look like (count of open edges, longest open edge, duplicate triangles)
window.__res = null; window.__p = "tol";
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const FS = await import("/web/3d/fe_stress.js");
  for (let k = 0; k < 600 && !window.PX2V.ready; k++) await wait(100);
  const V = window.PX2V, S = V.S, fe = S.feStress;
  document.querySelector(`#va-colour [data-colour="fe"]`)?.click();
  for (let k = 0; k < 200 && fe.state["SliderBody_MidPlateV2#1"]?.kind !== "fe"; k++) await wait(25);
  await wait(300);
  const out = {};
  for (const p of S.parts.filter((q) => q.mesh.material?.userData?.feStress)) {
    const g = p.mesh.geometry; if (FS.feClosedInfo(g).closed) continue;
    g.computeBoundingBox(); const bb = g.boundingBox; const size = Math.max(bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z);
    const r = { size: +size.toFixed(2), indexed: !!g.index };
    for (const t of [1e-4, 3e-4, 1e-3, 3e-3, 1e-2]) { const i = FS.feClosedInfo(g, 1e-6, t); r["crack" + t] = [i.open, i.cracks, i.closed]; }
    // duplicate triangles (same three merged vertices) and open edge lengths at 1e-6
    const pos = g.attributes.position, idx = g.index, nT = idx ? idx.count / 3 : pos.count / 3, q = size * 1e-6;
    const key = (i) => `${Math.round(pos.getX(i) / q)},${Math.round(pos.getY(i) / q)},${Math.round(pos.getZ(i) / q)}`;
    const tri = new Map(), E = new Map(); let dup = 0;
    for (let t = 0; t < nT; t++) { const ii = [0, 1, 2].map((k) => idx ? idx.getX(3 * t + k) : 3 * t + k), ks = ii.map(key);
      const s = [...ks].sort().join("|"); if (tri.has(s)) dup++; else tri.set(s, t);
      for (let e = 0; e < 3; e++) { const a = ks[e], b = ks[(e + 1) % 3]; const k2 = a < b ? a + "#" + b : b + "#" + a; const L = Math.hypot(pos.getX(ii[e]) - pos.getX(ii[(e + 1) % 3]), pos.getY(ii[e]) - pos.getY(ii[(e + 1) % 3]), pos.getZ(ii[e]) - pos.getZ(ii[(e + 1) % 3])); const v = E.get(k2) || [0, L]; v[0]++; E.set(k2, v); } }
    const open = [...E.values()].filter((v) => v[0] === 1).map((v) => v[1]).sort((a, b) => b - a);
    r.dupTris = dup; r.openEdges = open.length; r.openLenSum = +open.reduce((a, b) => a + b, 0).toFixed(3); r.openLenMax = +(open[0] || 0).toFixed(3);
    r.edgeUse = {}; for (const v of E.values()) r.edgeUse[v[0]] = (r.edgeUse[v[0]] || 0) + 1;
    out[p.node] = r;
  }
  return out;
})().then((r) => { window.__res = JSON.stringify(r); }, (e) => { window.__res = JSON.stringify({ err: String(e && e.stack || e) }); });
0
