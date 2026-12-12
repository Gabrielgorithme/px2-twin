window.__res = null; window.__p = "side2";
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const V = window.PX2V, S = V.S, fe = S.feStress, renderer = S.looks.renderer, T3 = await import("three");
  const gl = renderer.getContext(); const px = new Uint8Array(4);
  const NODE = "SliderBody_MidPlateV2#1";
  const clickFe = async (on) => { document.querySelector(`#va-colour [data-colour="${on ? 'fe' : 'effort'}"]`)?.click(); if (on) for (let k = 0; k < 100 && fe.state[NODE]?.kind !== "fe"; k++) await wait(25); await wait(50); };
  const gpu = (n = 11) => { const a = []; for (let i = 0; i < n + 2; i++) { const t0 = performance.now(); renderer.render(S.looks.scene, V.camera); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); if (i >= 2) a.push(performance.now() - t0); } a.sort((x, y) => x - y); return +a[n >> 1].toFixed(1); };
  const feMats = (flatOnly) => [...new Set(S.parts.map((p) => p.mesh.material).filter((m) => m?.userData?.feStress && (!flatOnly || m.flatShading)))];
  const setSide = (s, flatOnly) => { for (const m of feMats(flatOnly)) { m.side = s; m.needsUpdate = true; } };
  V.overlays.holdOff("fe_mesh"); V.setSample(40);
  const keepW = renderer.domElement.clientWidth || 1600, keepH = renderer.domElement.clientHeight || 1000;
  const out = { t: [], px: [] };
  try {
    renderer.setSize(320, 200, false);
    for (let rep = 0; rep < 3; rep++) {
      await clickFe(false); const off = gpu();
      await clickFe(true); setSide(T3.DoubleSide, false); gpu(2); const on = gpu();
      setSide(T3.FrontSide, true); gpu(2); const onFlatFront = gpu();
      setSide(T3.FrontSide, false); gpu(2); const onAllFront = gpu(); setSide(T3.DoubleSide, false);
      out.t.push({ off, on, onFlatFront, onAllFront });
    }
    const W = 800, H = 500; const a = new Uint8Array(W * H * 4), b = new Uint8Array(W * H * 4);
    renderer.setSize(W, H, false);
    for (const look of ["realistic", "engineering"]) { V.setLook(look); await wait(300); await clickFe(true);
      for (const idx of [0, 40, 100]) { V.setSample(idx); S.looks.syncOutlines(S.parts);
        setSide(T3.DoubleSide, false); renderer.render(S.looks.scene, V.camera); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, a);
        setSide(T3.FrontSide, true); renderer.render(S.looks.scene, V.camera); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, b); setSide(T3.DoubleSide, false);
        let npx = 0, mx = 0; for (let i = 0; i < a.length; i += 4) { let d = 0; for (let c = 0; c < 3; c++) d = Math.max(d, Math.abs(a[i + c] - b[i + c])); if (d) { npx++; if (d > mx) mx = d; } }
        out.px.push({ look, idx, flatFront_diff_px: npx, max_diff: mx }); } }
    out.progs = renderer.info.programs.length;
  } finally { renderer.setSize(keepW, keepH, false); }
  return out;
})().then((r) => { window.__res = JSON.stringify(r); }, (e) => { window.__res = JSON.stringify({ err: String(e && e.stack || e) }); });
0
