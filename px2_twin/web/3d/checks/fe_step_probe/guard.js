// PERF-FE3 guard (Gabriel 12-12): (1) closure of every FE-coloured mesh as drawn; (2) shipped cull vs all double-sided,
// pixel diff at 800 x 500 over 2 looks x 3 samples x 3 camera azimuths, each changed pixel classed against an ID render
// of the FE parts: "rim" = its 3 x 3 neighbourhood holds another ID or an antialiased (impure) pixel, else "interior".
window.__res = null; window.__p = "guard";
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const T3 = await import("three"), FS = await import("/web/3d/fe_stress.js");
  for (let k = 0; k < 600 && !window.PX2V.ready && !window.PX2V.error; k++) await wait(100);
  if (!window.PX2V.ready) throw new Error("viewer not ready: " + window.PX2V.error);
  const V = window.PX2V, S = V.S, fe = S.feStress, renderer = S.looks.renderer;
  const gl = renderer.getContext();
  const NODE = "SliderBody_MidPlateV2#1";
  const clickFe = async (on) => { document.querySelector(`#va-colour [data-colour="${on ? 'fe' : 'effort'}"]`)?.click(); if (on) for (let k = 0; k < 100 && fe.state[NODE]?.kind !== "fe"; k++) await wait(25); await wait(50); };
  V.overlays.holdOff("fe_mesh"); V.setSample(40); await clickFe(true); await wait(300);
  const feParts = () => S.parts.filter((p) => p.mesh.material?.userData?.feStress);
  const out = { closure: {}, views: [], parts: {}, crops: [] };
  for (const p of feParts()) {
    const i = FS.feClosedInfo(p.mesh.geometry); const det = p.mesh.matrixWorld.determinant();
    out.closure[p.node] = { ...i, volume: +i.volume.toExponential(3), mirrored: det < 0, flat: !!p.mesh.material.flatShading, side: p.mesh.material.userData.feCull ? "front" : "double", dmesh: !!fe.state[p.node]?.usingDmesh };
    // vertex normals against the winding (lighting only): faces whose mean vertex normal points inward
    const g = p.mesh.geometry, n = g.attributes.normal, pos = g.attributes.position, idx = g.index;
    if (n) { let inward = 0; const nT = idx ? idx.count / 3 : pos.count / 3; const A = new T3.Vector3(), B = new T3.Vector3(), C = new T3.Vector3(), N = new T3.Vector3();
      for (let t = 0; t < nT; t++) { const ii = [0, 1, 2].map((k) => idx ? idx.getX(3 * t + k) : 3 * t + k); A.fromBufferAttribute(pos, ii[0]); B.fromBufferAttribute(pos, ii[1]); C.fromBufferAttribute(pos, ii[2]);
        const fn = B.sub(A).cross(C.sub(A)); N.set(0, 0, 0); for (const k of ii) N.add(new T3.Vector3().fromBufferAttribute(n, k)); if (fn.dot(N) < 0) inward++; }
      out.closure[p.node].normalsInwardTris = inward; }
  }
  const W = 800, H = 500, base = new Uint8Array(W * H * 4), cul = new Uint8Array(W * H * 4), idb = new Uint8Array(W * H * 4), dpb = new Uint8Array(W * H * 4);
  const rt = new T3.WebGLRenderTarget(W, H, { samples: 0, depthBuffer: true }); rt.texture.colorSpace = T3.NoColorSpace;
  const depth = (i) => (dpb[4 * i] * 65536 + dpb[4 * i + 1] * 256 + dpb[4 * i + 2]) / 16; // 0 = background
  const pxAt = (z) => 2 * z * Math.tan((cam.fov || 40) * Math.PI / 360) / H; // one pixel's footprint at depth z
  const keepW = renderer.domElement.clientWidth || 1600, keepH = renderer.domElement.clientHeight || 1000;
  const cam = V.camera, keepPos = cam.position.clone(), keepQ = cam.quaternion.clone();
  const box = new T3.Box3(); for (const p of feParts()) box.expandByObject(p.mesh); const ctr = box.getCenter(new T3.Vector3());
  const render = (buf) => { renderer.render(S.looks.scene, cam); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, buf); };
  try {
    renderer.setSize(W, H, false);
    for (const look of ["realistic", "engineering"]) { V.setLook(look); await wait(300); await clickFe(true); V.overlays.holdOff("fe_mesh");
      for (const idx of [0, 40, 100]) for (const az of [0, 120, 240]) { window.__p = `${look} ${idx} ${az}`;
        V.setSample(idx); S.looks.syncOutlines(S.parts);
        const off = keepPos.clone().sub(ctr).applyAxisAngle(cam.up, az * Math.PI / 180); cam.position.copy(ctr).add(off); cam.lookAt(ctr); if (az === 0) { cam.position.copy(keepPos); cam.quaternion.copy(keepQ); } cam.updateMatrixWorld();
        const parts = feParts(), shipped = parts.map((p) => p.mesh.material.userData.feCull);
        render(cul);
        for (const p of parts) { p.mesh.material.userData.feCull = 0; }
        render(base);
        parts.forEach((p, k) => { p.mesh.material.userData.feCull = shipped[k]; });
        // ID render: FE part k -> (k+1)*5 in red, everything else black, lines hidden, no colour management
        const saved = [], hid = [], bg = S.looks.scene.background, cs = renderer.outputColorSpace, cm = T3.ColorManagement.enabled, tm = renderer.toneMapping;
        T3.ColorManagement.enabled = false; renderer.outputColorSpace = T3.LinearSRGBColorSpace; renderer.toneMapping = T3.NoToneMapping; S.looks.scene.background = new T3.Color(0, 0, 0);
        const black = new T3.MeshBasicMaterial({ color: 0x000000, side: T3.DoubleSide });
        S.looks.scene.traverse((o) => { if (o.isLine || o.isPoints || o.isSprite) { if (o.visible) { hid.push(o); o.visible = false; } } else if (o.isMesh) { saved.push([o, o.material]); const k = parts.findIndex((p) => p.mesh === o); o.material = k >= 0 ? new T3.MeshBasicMaterial({ color: new T3.Color(((k + 1) * 5) / 255, 0, 0), side: o.material.side }) : black; } });
        render(idb);
        // depth pass (no antialiasing): view depth in 1/16 units, 24 bit, into a plain render target
        const dmat = new Map();
        for (const [o, m] of saved) { const side = m.side; if (!dmat.has(side)) dmat.set(side, new T3.ShaderMaterial({ side, vertexShader: "varying float vz; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); vz = -mv.z; gl_Position = projectionMatrix * mv; }",
          fragmentShader: "varying float vz; void main(){ float v = floor(clamp(vz, 0.0, 1.0e6) * 16.0); gl_FragColor = vec4(floor(v / 65536.0), mod(floor(v / 256.0), 256.0), mod(v, 256.0), 255.0) / 255.0; }" }));
          if (o.material !== black) o.material.dispose(); o.material = dmat.get(side); }
        const cc = renderer.getClearColor(new T3.Color()), ca = renderer.getClearAlpha(); renderer.setRenderTarget(rt); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(S.looks.scene, cam); renderer.readRenderTargetPixels(rt, 0, 0, W, H, dpb); renderer.setRenderTarget(null); renderer.setClearColor(cc, ca);
        for (const m of dmat.values()) m.dispose();
        for (const [o, m] of saved) { o.material = m; } for (const o of hid) o.visible = true;
        S.looks.scene.background = bg; renderer.outputColorSpace = cs; T3.ColorManagement.enabled = cm; renderer.toneMapping = tm;
        const pure = (i) => idb[4 * i + 1] === 0 && idb[4 * i + 2] === 0 && idb[4 * i] % 5 === 0 && idb[4 * i] / 5 <= parts.length;
        let nChg = 0, nRim = 0, nInt = 0, mx = 0; const intIds = {}, intAt = [];
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x; let d = 0; for (let c = 0; c < 3; c++) d = Math.max(d, Math.abs(base[4 * i + c] - cul[4 * i + c])); if (!d) continue;
          nChg++; if (d > mx) mx = d;
          const me = idb[4 * i]; let rim = !pure(i); const nb = new Set();
          for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue; const j = yy * W + xx; if (!pure(j) || idb[4 * j] !== me) rim = true; else { const z0 = depth(i), z1 = depth(j); if (!z0 || !z1 || Math.abs(z0 - z1) > 4 * pxAt(Math.min(z0, z1))) rim = true; } if (pure(j) && idb[4 * j]) nb.add(idb[4 * j] / 5 - 1); }
          if (pure(i) && me) nb.add(me / 5 - 1);
          if (rim) nRim++; else { nInt++; if (intAt.length < 60) intAt.push([x, H - 1 - y, d, me ? parts[me / 5 - 1].node : "-", +depth(i).toFixed(1)]); const nm = me ? parts[me / 5 - 1].node : "(non-FE)"; intIds[nm] = (intIds[nm] || 0) + 1; }
          for (const k of nb) { const nm = parts[k].node; const r = out.parts[nm] || (out.parts[nm] = { px: 0, max: 0, interior: 0 }); r.px++; if (d > r.max) r.max = d; if (!rim) r.interior++; }
          if (out.crops.length < 400) out.crops.push({ d, x, y, look, idx, az }); else { let lo = 0; for (let q = 1; q < out.crops.length; q++) if (out.crops[q].d < out.crops[lo].d) lo = q; if (d > out.crops[lo].d) out.crops[lo] = { d, x, y, look, idx, az }; }
        }
        out.views.push({ look, idx, az, changed: nChg, rim: nRim, interior: nInt, max: mx, interiorBy: intIds, interiorAt: intAt, culled: parts.filter((p) => p.mesh.material.userData.feCull).length, sidesAfter: parts.filter((p) => p.mesh.material.side !== T3.DoubleSide).length, progs: renderer.info.programs.length, fe: parts.length });
      } }
    // crops: the 5 largest diffs in distinct places, 32 x 32 before/after/diff
    out.crops.sort((a, b) => b.d - a.d); const pick = [];
    for (const c of out.crops) if (pick.length < 5 && !pick.some((q) => q.look === c.look && q.idx === c.idx && q.az === c.az && Math.abs(q.x - c.x) < 32 && Math.abs(q.y - c.y) < 32)) pick.push(c);
    out.crops = [];
    for (const c of pick) { V.setLook(c.look); await wait(300); await clickFe(true); V.overlays.holdOff("fe_mesh"); V.setSample(c.idx); S.looks.syncOutlines(S.parts);
      const off = keepPos.clone().sub(ctr).applyAxisAngle(cam.up, c.az * Math.PI / 180); cam.position.copy(ctr).add(off); cam.lookAt(ctr); if (c.az === 0) { cam.position.copy(keepPos); cam.quaternion.copy(keepQ); } cam.updateMatrixWorld();
      const parts = feParts(), shipped = parts.map((p) => p.mesh.material.userData.feCull); render(cul); for (const p of parts) p.mesh.material.userData.feCull = 0; render(base); parts.forEach((p, k) => { p.mesh.material.userData.feCull = shipped[k]; });
      const x0 = Math.min(Math.max(c.x - 16, 0), W - 32), y0 = Math.min(Math.max(c.y - 16, 0), H - 32), A = [], B = [];
      for (let y = y0 + 31; y >= y0; y--) for (let x = x0; x < x0 + 32; x++) { const i = 4 * (y * W + x); A.push(base[i], base[i + 1], base[i + 2]); B.push(cul[i], cul[i + 1], cul[i + 2]); }
      out.crops.push({ ...c, x0, y0: H - 32 - y0, before: A, after: B }); }
    V.setLook("realistic");
  } finally { rt.dispose(); renderer.setSize(keepW, keepH, false); cam.position.copy(keepPos); cam.quaternion.copy(keepQ); cam.updateMatrixWorld(); }
  return out;
})().then((r) => { window.__res = JSON.stringify(r); }, (e) => { window.__res = JSON.stringify({ err: String(e && e.stack || e) }); });
0
