window.__res = null; window.__p = "split2";
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const V = window.PX2V, S = V.S, fe = S.feStress, renderer = S.looks.renderer;
  const gl = renderer.getContext(); const px = new Uint8Array(4);
  const NODE = "SliderBody_MidPlateV2#1";
  const clickFe = async (on) => { document.querySelector(`#va-colour [data-colour="${on ? 'fe' : 'effort'}"]`)?.click(); if (on) for (let k = 0; k < 100 && fe.state[NODE]?.kind !== "fe"; k++) await wait(25); await wait(50); };
  const gpu = (n = 11) => { const a = []; for (let i = 0; i < n + 2; i++) { const t0 = performance.now(); renderer.render(S.looks.scene, V.camera); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); if (i >= 2) a.push(performance.now() - t0); } a.sort((x, y) => x - y); return +a[n >> 1].toFixed(1); };
  V.overlays.holdOff("fe_mesh"); V.setSample(40);
  const keepW = renderer.domElement.clientWidth || 1600, keepH = renderer.domElement.clientHeight || 1000;
  const out = { t: [] };
  try {
    renderer.setSize(80, 50, false);
    for (let rep = 0; rep < 3; rep++) {
      await clickFe(false); const off = gpu();
      await clickFe(true); const on = gpu();
      const feP = S.parts.filter((p) => p.mesh.material?.userData?.feStress); const mats = feP.map((p) => p.mesh.material);
      feP.forEach((p) => { const lm = fe.savedMats.get(p.node); if (lm) p.mesh.material = lm; }); gpu(2); const lookMat = gpu();
      const geoms = feP.map((p) => p.mesh.geometry);
      feP.forEach((p) => { const tg = fe.twinGeoms?.get(p.node); if (tg) p.mesh.geometry = tg; }); gpu(2); const lookMatTwinGeo = gpu();
      feP.forEach((p, i) => { p.mesh.geometry = geoms[i]; p.mesh.material = mats[i]; });
      out.t.push({ off, on, lookMat, lookMatTwinGeo, info_tris_on: renderer.info.render.triangles });
    }
  } finally { renderer.setSize(keepW, keepH, false); }
  return out;
})().then((r) => { window.__res = JSON.stringify(r); }, (e) => { window.__res = JSON.stringify({ err: String(e && e.stack || e) }); });
0
