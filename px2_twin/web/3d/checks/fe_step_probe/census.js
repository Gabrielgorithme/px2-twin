window.__res = null; window.__p = "exp";
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const V = window.PX2V, S = V.S, fe = S.feStress, renderer = S.looks.renderer;
  const gl = renderer.getContext(); const px = new Uint8Array(4);
  const NODE = "SliderBody_MidPlateV2#1";
  const clickFe = async (on) => {
    document.querySelector(`#va-colour [data-colour="${on ? 'fe' : 'effort'}"]`)?.click();
    if (on) for (let k = 0; k < 100 && fe.state[NODE]?.kind !== "fe"; k++) await wait(25);
    await wait(50);
  };
  const gpu = (n = 9) => { const a = []; for (let i = 0; i < n + 2; i++) { const t0 = performance.now(); renderer.render(S.looks.scene, V.camera); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); if (i >= 2) a.push(performance.now() - t0); } a.sort((x, y) => x - y); return +a[n >> 1].toFixed(1); };
  await clickFe(true); await wait(300);
  const keepW = renderer.domElement.clientWidth || 1600, keepH = renderer.domElement.clientHeight || 1000;
  renderer.setSize(320, 200, false);
  const out = { look: S.look, detail: fe.detailLevel(), parts: [] };
  try {
    V.setSample(40); await wait(30);
    const census = () => { const m = {}; S.looks.scene.traverseVisible((o) => { if (!o.material) return; const mt = Array.isArray(o.material) ? o.material[0] : o.material; const k = [o.type, mt.type, mt.userData?.feStress ? "fe" : "", mt.transparent ? "T" : "", mt.side, o.parent?.name || o.parent?.type].join("/"); m[k] = (m[k] || 0) + 1; }); return m; };
    const feP = S.parts.filter((p) => fe.state[p.node]?.kind === "fe");
    out.on = gpu(7); out.c_on = census(); out.calls_on = renderer.info.render.calls;
    feP.forEach((p) => { p.mesh.visible = false; }); out.on_fehidden = gpu(7); feP.forEach((p) => { p.mesh.visible = true; });
    const ev = S.parts.map((p) => p.edges?.visible); S.parts.forEach((p) => { if (p.edges) p.edges.visible = false; }); out.on_noedges = gpu(7); S.parts.forEach((p, i) => { if (p.edges) p.edges.visible = ev[i]; });
    out.bg = String(S.looks.scene.background?.type || S.looks.scene.background); out.env = !!S.looks.scene.environment; out.toneMapping = renderer.toneMapping; out.pr = renderer.getPixelRatio(); out.size = [renderer.domElement.width, renderer.domElement.height];
    out.fe_detail = fe.detailLevel(); out.limbsDeformed = Object.keys(S.anim?.limbs || {}).length;
    await clickFe(false); V.setSample(40); await wait(30);
    out.off = gpu(7); out.c_off = census(); out.calls_off = renderer.info.render.calls;
    out.bg_off = String(S.looks.scene.background?.type || S.looks.scene.background); out.env_off = !!S.looks.scene.environment; out.toneMapping_off = renderer.toneMapping; out.size_off = [renderer.domElement.width, renderer.domElement.height];
  } finally { renderer.setSize(keepW, keepH, false); }
  return out;
})().then((r) => { window.__res = JSON.stringify(r); }, (e) => { window.__res = JSON.stringify({ err: String(e && e.stack || e) }); });
0
