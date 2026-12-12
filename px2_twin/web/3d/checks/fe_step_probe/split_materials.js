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
  V.overlays.holdOff("fe_mesh"); await clickFe(true); await wait(300);
  const keepW = renderer.domElement.clientWidth || 1600, keepH = renderer.domElement.clientHeight || 1000;
  renderer.setSize(320, 200, false);
  const out = { look: S.look, detail: fe.detailLevel(), parts: [] };
  try {
    V.setSample(100);
    const feP = S.parts.filter((p) => fe.state[p.node]?.kind === "fe");
    let vt = 0;
    for (const p of S.parts) if (p.mesh.visible) vt += p.mesh.geometry.attributes.position.count;
    out.visible_verts_on = vt; out.n_parts = S.parts.length; out.n_visible = S.parts.filter((p) => p.mesh.visible).length;
    for (const p of feP) { const st = fe.state[p.node]; out.parts.push([p.node, st.feMode, st.usingDmesh, p.mesh.geometry.attributes.position.count, p.mesh.geometry.index ? p.mesh.geometry.index.count / 3 : 0, fe.twinGeoms.get(p.node)?.attributes.position.count, p.mesh.visible, p.mesh.material.type, !!p.mesh.material.flatShading]); }
    out.E0_on = gpu();
    const mats = feP.map((p) => p.mesh.material);
    const one = mats.find((m) => !m.flatShading);
    feP.forEach((p) => { if (!p.mesh.material.flatShading) p.mesh.material = one; });
    out.E8_on_onefemat = gpu();
    feP.forEach((p, i) => { p.mesh.material = mats[i]; });
    const FS = await import("/web/3d/fe_stress.js"); const T3 = await import("three");
    const mk = (noLut) => { const base = new T3.MeshStandardMaterial({ color: 0xffffff, metalness: 0.15, roughness: 0.55, envMapIntensity: 0.45, side: T3.DoubleSide }); base.userData = { look: "realistic", feStress: true }; const m = FS.patchFe(base, 1); if (noLut) { const ob = m.onBeforeCompile; m.onBeforeCompile = (sh, r) => { ob.call(m, sh, r); sh.fragmentShader = sh.fragmentShader.replace("vec3 feCol = feColour(vFeU);", "vec3 feCol = vec3(vFeU);"); }; const ck = m.customProgramCacheKey; m.customProgramCacheKey = () => (ck ? ck.call(m) : "") + "|nolut"; } m.userData.fe.uFeScale.value = 1; return m; };
    const mA = mk(false), mB = mk(true);
    feP.forEach((p) => { if (!p.mesh.material.flatShading) p.mesh.material = mA; }); gpu(2); out.E8b_on_newonemat = gpu(); 
    feP.forEach((p) => { if (!p.mesh.material.flatShading) p.mesh.material = mB; }); gpu(2); out.E10_on_nolut = gpu();
    feP.forEach((p) => { if (!p.mesh.material.flatShading) p.mesh.material = mA; }); out.E8c_on_newonemat = gpu();
    feP.forEach((p) => { if (!p.mesh.material.flatShading) p.mesh.material = mB; }); out.E10b_on_nolut = gpu();
    feP.forEach((p, i) => { p.mesh.material = mats[i]; });
    const clones = feP.map((p) => (fe.savedMats.get(p.node) || p.mesh.material).clone());
    feP.forEach((p, i) => { p.mesh.material = clones[i]; });
    out.E9_on_distinct_lookmats = gpu();
    feP.forEach((p) => { p.mesh.material = fe.savedMats.get(p.node); });
    out.E1_on_lookmats = gpu();
    feP.forEach((p, i) => { p.mesh.material = mats[i]; });
    out.E0b_on = gpu();
    const keepR = mats.map((m) => m.envMapIntensity);
    out.three_rev = (await import("three")).REVISION; const ev = S.parts.map((p) => p.edges?.visible);
    out.calls_on = renderer.info.render.calls; out.tris_on = renderer.info.render.triangles;
    await clickFe(false); V.setSample(100);
    out.E4_off = gpu();
    out.calls_off = renderer.info.render.calls; out.tris_off = renderer.info.render.triangles;
    feP.forEach((p) => { p.mesh.visible = false; });
    out.E6_off_fehidden = gpu();
    feP.forEach((p) => { p.mesh.visible = true; });
    S.parts.forEach((p) => { if (p.edges) p.edges.visible = false; });
    out.E7_off_noedges = gpu();
    S.parts.forEach((p, i) => { if (p.edges) p.edges.visible = ev[i]; });
    out.E4b_off = gpu();
  } finally { renderer.setSize(keepW, keepH, false); }
  return out;
})().then((r) => { window.__res = JSON.stringify(r); }, (e) => { window.__res = JSON.stringify({ err: String(e && e.stack || e) }); });
0
