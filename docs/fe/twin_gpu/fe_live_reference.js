// FE-LIVE / FE-DMESH reference code for "15 FE parts shown live". Written and run by the coordinator on
// 2026-12-06 on the live workstation page (RTX 3060 Laptop, 1920 x 1080 target, 4x MSAA, two FE workers busy).
// Copy the functions. The numbers of the run are in the header of scaleTest15 and in run2/specs/TWIN-GPU.md
// section 9.
//
//   expandScales(block)            the "fe_scales" block of the shot answer -> the shape the page reads today
//   pickOnTwinGeometry(mesh, geo)  a part drawn with the fine FE surface is still picked on its coarse CAD mesh
//   scaleTest15(THREE, renderer)   the 15-part scale test: uploads, case switches, frame time, picking

// ---------------------------------------------------------------------------------------------------------------
// 1. The scales that ride in the shot answer (server side: fe_live_reference.py, transpose/compact_scales)
// ---------------------------------------------------------------------------------------------------------------
const MISSING = "\u0000missing";

export function expandRows(t) {
  const rows = new Array(t.n);
  for (let i = 0; i < t.n; i++) {
    const row = {};
    for (const k of t.keys) {
      let v;
      if (Object.prototype.hasOwnProperty.call(t.const, k)) v = t.const[k];
      else {
        v = t.cols[k][i];
        if (t.dict[k]) v = t.dict[k][v];
      }
      if (v !== MISSING) row[k] = v;
    }
    rows[i] = row;
  }
  return rows;
}

// Run on the page against the old form made by the server for the same samples: JSON text identical, key order
// kept, a missing key and a null value both survive. 15 fields x 372 samples: 5 ms or less, once per shot answer.
export function expandScales(block) {
  const fields = {};
  for (const [id, e] of Object.entries(block.fields)) fields[id] = { peak: e.peak, samples: expandRows(e.samples_t) };
  return { mesh_set: block.mesh_set, glb_sha256: block.glb_sha256, n_samples: block.n_samples, fields };
}

// In FEStressView (fe_stress.js). viewer.js:1332 becomes  S.feStress.loadScales(p.twin_request, p.fe_scales);
//   async loadScales(req = {}, block = null) {
//     if (block && block.format === "px2.fe_scales") {       // came with the shot answer: no request at all
//       this.scaleReqKey = null;                             // an older request still in flight must not win
//       this.scales = expandScales(block);
//       this.onReady();
//       return this.scales;
//     }
//     ...the existing request code, unchanged (an old server, or a page that did not ask for the block)...
//   }

// ---------------------------------------------------------------------------------------------------------------
// 2. Picking a part whose drawn geometry is the fine FE surface
// ---------------------------------------------------------------------------------------------------------------
// viewer.js picks on click with ray.intersectObjects(all part meshes). three.js tests every triangle: with 15
// parts on 79,000-triangle surfaces one click costs 39 ms; on the CAD meshes 1 ms. Call this when the display
// geometry is put on the mesh; call restorePick when the twin geometry comes back.
export function pickOnTwinGeometry(THREE, mesh, twinGeometry) {
  mesh.raycast = function (raycaster, hits) {
    const shown = this.geometry;
    this.geometry = twinGeometry;
    try {
      THREE.Mesh.prototype.raycast.call(this, raycaster, hits);
    } finally {
      this.geometry = shown;
    }
  };
}
export function restorePick(mesh) {
  delete mesh.raycast; // back to the prototype's method
}

// ---------------------------------------------------------------------------------------------------------------
// 3. The 15-part scale test
// ---------------------------------------------------------------------------------------------------------------
// Run of 2026-12-06 (np 15, seg 199: 40,000 vertices and 79,202 triangles per part, 3 load cases per part):
//   first frames                 60 buffer uploads, 17.3 MB, 2 shader compiles   (positions, index, case 0, flags)
//   first visit of cases 1, 2    30 buffer uploads, 4.8 MB                       (one value array per part and case)
//   300 further case switches    0 uploads, 0 compiles                           <- the gate
//   picture                      red channel at the screen centre 76 / 153 / 229 for cases 0 / 1 / 2 (u = 0.3,
//                                0.6, 0.9), 153 for case 0 at scale 2: the picture follows the case and the scale
//   frame, scale changed on all 15 parts every frame   median 1.7 to 2.4 ms (15 parts), 1.3 to 2.0 ms (lite,
//                                10,000 vertices each), 2.1 to 2.6 ms (30 parts) over two runs; with the real FE
//                                shader (12 single-load + 3 multi-load parts) 2.5 ms median, 3.3 ms 95th
//                                percentile; all 15 multi-load with 8 bases 3.2 ms
//   shadow-style depth pass      0.9 ms for the 15 fine parts
//   click pick                   26 to 39 ms on the fine surfaces, 1 to 2 ms with pickOnTwinGeometry, same hit point
//   graphics memory, 15 parts    positions 7.2 MB, 16-bit index 7.1 MB, values 3 cases 7.2 MB, flags 0.6 MB
// Today's method on the same 15 parts (colour of every vertex computed on the CPU and re-sent): 53.6 ms and
// 7.2 MB per sample, single-load only.
//
// The materials here are a minimal stand-in (u * scale to the red channel) so the test has no dependency; pass
// opts.makeMaterial(caseCount) => { material, setScale(s) } to run it with patchFe of fe_stress.js instead.
export async function scaleTest15(THREE, renderer, opts = {}) {
  const NP = opts.np ?? 15, SEG = opts.seg ?? 199, NCASE = opts.cases ?? 3, W = opts.width ?? 1920, H = opts.height ?? 1080;
  const gl = renderer.getContext(), out = {}, trash = [];
  const med = (a) => { const s = [...a].sort((x, y) => x - y); return +s[Math.floor(s.length / 2)].toFixed(2); };
  const p95 = (a) => { const s = [...a].sort((x, y) => x - y); return +s[Math.floor(s.length * 0.95)].toFixed(2); };
  const spy = { bufferData: 0, bufferSubData: 0, texImage2D: 0, texSubImage2D: 0, texStorage2D: 0, compileShader: 0, bytes: 0 }, orig = {};
  for (const k of Object.keys(spy)) if (typeof gl[k] === "function") {
    orig[k] = gl[k];
    gl[k] = function (...a) { spy[k]++; if (k === "bufferData" && a[1] && a[1].byteLength) spy.bytes += a[1].byteLength; return orig[k].apply(this, a); };
  }
  const reset = () => { for (const k of Object.keys(spy)) spy[k] = 0; };
  const keepTM = renderer.toneMapping;
  try {
    const scene = new THREE.Scene();
    scene.add(new THREE.HemisphereLight(0xffffff, 0x444444, 2));
    const parts = [];
    for (let p = 0; p < NP; p++) {
      const g0 = new THREE.PlaneGeometry(60, 60, SEG, SEG), n = g0.attributes.position.count;
      // the display geometry as FE-DMESH builds it: positions and a 16-bit index, no normals, no uv
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", g0.attributes.position);
      g.setIndex(new THREE.BufferAttribute(new Uint16Array(g0.index.array), 1));
      g0.dispose();
      const cases = [];
      for (let c = 0; c < NCASE; c++) cases.push(new THREE.BufferAttribute(new Float32Array(n).fill((c + 1) * 0.3), 1));
      g.setAttribute("feU", cases[0]);
      g.setAttribute("feFlag", new THREE.BufferAttribute(new Uint8Array(n), 1));
      let material, setScale;
      if (opts.makeMaterial) ({ material, setScale } = opts.makeMaterial(NCASE));
      else {
        const U = { uFeScale: { value: 1 } };
        material = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, flatShading: true });
        material.onBeforeCompile = (sh) => {
          sh.uniforms.uFeScale = U.uFeScale;
          sh.vertexShader = sh.vertexShader
            .replace("#include <common>", "#include <common>\nattribute float feU; attribute float feFlag; uniform float uFeScale; varying float vFeU;")
            .replace("#include <begin_vertex>", "#include <begin_vertex>\nvFeU = feU * uFeScale + feFlag;");
          sh.fragmentShader = sh.fragmentShader
            .replace("#include <common>", "#include <common>\nvarying float vFeU;")
            .replace("#include <opaque_fragment>", "gl_FragColor = vec4(vFeU, 0.0, 0.0, 1.0);");
        };
        material.customProgramCacheKey = () => "px2-scale-test-15";
        setScale = (s) => { U.uFeScale.value = s; };
      }
      const mesh = new THREE.Mesh(g, material);
      mesh.frustumCulled = false;
      mesh.position.set((p % 5) * 64 - 128, (Math.floor(p / 5) % 3) * 64 - 64, -Math.floor(p / 15) * 5);
      mesh.updateMatrixWorld();
      scene.add(mesh);
      parts.push({ mesh, g, cases, n, setScale });
      trash.push(g, material);
    }
    const cam = new THREE.PerspectiveCamera(35, W / H, 1, 5000);
    cam.position.set(0, -200, 330); cam.up.set(0, 0, 1); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
    const rt = new THREE.WebGLRenderTarget(W, H, { samples: 4 });
    trash.push(rt);
    const px = new Uint8Array(4);
    renderer.toneMapping = THREE.NoToneMapping;
    // readRenderTargetPixels waits for the graphics card: the time of frame() is the whole frame
    const frame = () => { renderer.setRenderTarget(rt); renderer.render(scene, cam); renderer.readRenderTargetPixels(rt, W / 2, H / 2, 1, 1, px); return px[0]; };
    const useCase = (c) => { for (const p of parts) p.g.setAttribute("feU", p.cases[c]); };

    reset(); for (let i = 0; i < 5; i++) frame();
    out.first_frames = { ...spy };
    reset(); for (let c = 1; c < NCASE; c++) { useCase(c); frame(); }
    out.first_visit_other_cases = { ...spy };
    const seen = [];
    for (let c = 0; c < NCASE; c++) { useCase(c); seen.push(frame()); }
    useCase(0); for (const p of parts) p.setScale(2); seen.push(frame());
    out.red_at_centre_cases_then_scale2 = seen;
    reset(); const t = [];
    for (let i = 0; i < 300; i++) {
      const s = 0.5 + (i % 40) / 40, t0 = performance.now();
      if (i % 10 === 0) useCase((i / 10) % NCASE);
      for (const p of parts) p.setScale(s);
      frame(); t.push(performance.now() - t0);
    }
    out.steady_300_frames = { ...spy, triangles: renderer.info.render.triangles, draw_calls: renderer.info.render.calls, frame_ms_median: med(t), frame_ms_p95: p95(t) };
    renderer.setRenderTarget(null);

    // picking: fine surfaces against the override (coarse stand-in of 2,520 triangles, like the demo plate)
    const coarseGeo = new THREE.PlaneGeometry(60, 60, 36, 35); trash.push(coarseGeo);
    const rc = new THREE.Raycaster(), meshes = parts.map((p) => p.mesh), tf = [], to = [];
    const rays = Array.from({ length: 12 }, (_, i) => new THREE.Vector2((i % 4) / 4 - 0.4, Math.floor(i / 4) / 4 - 0.3));
    const hitsFine = rays.map((v) => { rc.setFromCamera(v, cam); const t0 = performance.now(); const h = rc.intersectObjects(meshes, false); tf.push(performance.now() - t0); return h[0]?.point; });
    for (const p of parts) pickOnTwinGeometry(THREE, p.mesh, coarseGeo);
    const hitsOver = rays.map((v) => { rc.setFromCamera(v, cam); const t0 = performance.now(); const h = rc.intersectObjects(meshes, false); to.push(performance.now() - t0); return h[0]?.point; });
    let worst = 0, both = 0;
    hitsFine.forEach((a, i) => { const b = hitsOver[i]; if (a && b) { both++; worst = Math.max(worst, a.distanceTo(b)); } else if (a || b) worst = Infinity; });
    for (const p of parts) restorePick(p.mesh);
    out.pick = { fine_ms: med(tf), override_ms: med(to), rays_hitting: both, largest_hit_point_difference_mm: +worst.toFixed(6),
      geometry_untouched: parts.every((p) => p.mesh.geometry === p.g), restored: parts.every((p) => !Object.prototype.hasOwnProperty.call(p.mesh, "raycast")) };
    out.gpu_bytes = { positions: NP * parts[0].n * 12, index_u16: NP * SEG * SEG * 6 * 2, values: NP * NCASE * parts[0].n * 4, flags: NP * parts[0].n };
    out.pass = out.steady_300_frames.bufferData === 0 && out.steady_300_frames.bufferSubData === 0 && out.steady_300_frames.texImage2D === 0
      && out.steady_300_frames.compileShader === 0 && seen[0] !== seen[1] && seen[1] !== seen[2] && seen[3] === seen[1]
      && out.pick.largest_hit_point_difference_mm < 1e-3 && out.pick.geometry_untouched && out.pick.restored;
  } finally {
    renderer.setRenderTarget(null);
    renderer.toneMapping = keepTM;
    for (const k of Object.keys(orig)) gl[k] = orig[k];
    for (const d of trash) d.dispose?.();
  }
  return out;
}
