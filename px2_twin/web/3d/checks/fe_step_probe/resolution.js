window.__res = null; window.__p = "res";
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const V = window.PX2V, S = V.S, fe = S.feStress, renderer = S.looks.renderer;
  const gl = renderer.getContext(); const px = new Uint8Array(4);
  const NODE = "SliderBody_MidPlateV2#1";
  const clickFe = async (on) => { document.querySelector(`#va-colour [data-colour="${on ? 'fe' : 'effort'}"]`)?.click(); if (on) for (let k = 0; k < 100 && fe.state[NODE]?.kind !== "fe"; k++) await wait(25); await wait(50); };
  const gpu = (n = 9) => { const a = []; for (let i = 0; i < n + 2; i++) { const t0 = performance.now(); renderer.render(S.looks.scene, V.camera); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); if (i >= 2) a.push(performance.now() - t0); } a.sort((x, y) => x - y); return +a[n >> 1].toFixed(1); };
  V.overlays.holdOff("fe_mesh"); V.setSample(40);
  const keepW = renderer.domElement.clientWidth || 1600, keepH = renderer.domElement.clientHeight || 1000;
  const out = {};
  try {
    for (const rep of [0, 1]) for (const [w, h] of [[80, 50], [320, 200], [960, 600]]) {
      renderer.setSize(w, h, false);
      await clickFe(false); const off = gpu(); await clickFe(true); const on = gpu();
      out[`${w}x${h}_${rep}`] = [off, on, +(on / off).toFixed(3)];
    }
    renderer.setSize(320, 200, false); await clickFe(true);
    const hidden = []; for (const p of S.parts) if (p.mesh.visible && p.mesh.material?.userData?.feStress) { p.mesh.visible = false; hidden.push(p); }
    out.on_fe_hidden = gpu(); hidden.forEach((p) => (p.mesh.visible = true));
    out.pixel_ratio = renderer.getPixelRatio(); out.aa = renderer.getContext().getContextAttributes().antialias;
  } finally { renderer.setSize(keepW, keepH, false); }
  return out;
})().then((r) => { window.__res = JSON.stringify(r); }, (e) => { window.__res = JSON.stringify({ err: String(e && e.stack || e) }); });
0
