// TWIN-CLEAN-UI (Gabriel 12-13): ?bootcheck=... reads, by numbers, what the scene shows against what the controls say.
//   read          : no clicks. Each kept setting's control (the "on" button) and the scene's own value: the 3D
//                   background colour (the gradient's middle pixel), the FE mesh line colour actually drawn, the
//                   effort / FE / outline state, the FE picture options. `match` says, per setting, whether they agree.
//   set:k=v,...   : click those controls (as Gabriel does: the choice is remembered), then read. A second visit with
//                   ?bootcheck=read on the same browser profile proves the settings are applied at load.
//   cube          : the view cube: for faces, edges and corners, turn the camera so the cell shows, click the cell's
//                   screen centre (a real click event on the canvas), finish the eased move, and read the camera's
//                   direction (target -> camera) against the cell's; the home button against the hero preset.
//   fp            : colour fingerprint: for Light and Dark, Materials / Effort / FE stress, a fixed sample and the iso
//                   view, the mean drawn RGB of the 3D canvas, a hash of a 48x30 downsample, and every part's material
//                   colour. Run before and after a change: equal numbers = the picture did not change.
// Imported by a.js only when ?bootcheck is in the URL; writes <pre id="va-boot-check">.
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const hex = (c) => (c && c.getHexString ? `#${c.getHexString()}` : null);

function onOf(key) {
  const b = document.querySelector(`#va-${key} button.on`);
  return b ? b.dataset[key] : null;
}

function bgColour(S) {
  const bg = S.looks.scene.background;
  if (!bg) return null;
  if (bg.isColor) return hex(bg);
  const img = bg.image;
  if (img && img.getContext) {
    const d = img.getContext("2d").getImageData(1, Math.floor(img.height / 2), 1, 1).data;
    return `#${[d[0], d[1], d[2]].map((x) => x.toString(16).padStart(2, "0")).join("")}`;
  }
  return "texture";
}

export function readBoot() {
  const V = window.PX2V;
  const S = V.S;
  V.draw?.(); // a render now: the FE mesh picks its line colour before every render
  const m = S.feMesh;
  const out = {
    controls: { theme: onOf("theme"), colour: onOf("colour"), mesh: onOf("mesh"), outlines: onOf("outlines"), feedge: onOf("feedge"),
      fetrue: onOf("fetrue"), fescale: onOf("fescale") },
    scene: {
      bg: bgColour(S),
      body_dark: document.body.classList.contains("va-dark"), body_black: document.body.classList.contains("va-black"),
      effort_on: !!S.effortOn, fe_on: !!S.feStressOn,
      mesh_on: !!m?.on, mesh_edge: m?.edge ?? null, mesh_drawn: m?.drawnAs ?? null, mesh_line: m ? hex(m.mat[m.drawnAs]?.color) : null,
      outlines: !!S.looks.outlines, edge_aa: !!S.feStress?.edgeAA, legend_true: !!S.feStress?.legendTrue,
      look: S.look, ready: !!V.ready, ws_ready: document.body.dataset.wsReady || null,
    },
    viewport: [innerWidth, innerHeight],
    controls_present: Object.fromEntries(["build-3d", "cam-presets", "va-feheld", "btn-fit-sel", "viewcube", "cube-home"].map((id) => [id, !!document.getElementById(id)])),
    look_buttons: document.querySelectorAll("button[data-look]").length,
    cam_buttons: [...document.querySelectorAll("[data-cam]")].map((b) => b.dataset.cam),
  };
  const c = out.controls, s = out.scene;
  const lum = (h) => { if (!h || h[0] !== "#") return -1; const n = parseInt(h.slice(1), 16); return (0.2126 * (n >> 16) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255)) / 255; };
  const L = lum(s.bg);
  const meshWant = c.mesh === "black" ? "#000000" : c.mesh === "white" ? "#ffffff" : c.mesh === "on" ? (c.theme === "light" ? "#1b2129" : "#cfd6de") : null;
  out.match = {
    theme: c.theme === "light" ? L > 0.8 && !s.body_dark : c.theme === "dark" ? L > 0.03 && L < 0.25 && s.body_dark && !s.body_black : c.theme === "black" ? s.bg === "#000000" && s.body_black : false,
    colour: c.colour === "effort" ? s.effort_on && !s.fe_on : c.colour === "fe" ? s.fe_on : c.colour === "materials" ? !s.effort_on && !s.fe_on : false,
    mesh: c.mesh === "off" ? !s.mesh_on : s.mesh_on && s.mesh_line === meshWant,
    outlines: (c.outlines === "on") === s.outlines,
    feedge: (c.feedge === "on") === s.edge_aa,
    fetrue: (c.fetrue === "on") === s.legend_true,
  };
  out.pass = Object.values(out.match).every(Boolean);
  return out;
}

async function clickSet(spec) {
  for (const kv of spec.split(",").filter(Boolean)) {
    const [k, v] = kv.split("=");
    const b = document.querySelector(`#va-${k} [data-${k}="${v}"]`);
    if (!b) throw new Error(`no control ${k}=${v}`);
    b.click();
    await wait(400);
  }
}

async function fingerprint() {
  const V = window.PX2V;
  const S = V.S;
  const r = S.looks.renderer;
  const cv = document.createElement("canvas");
  cv.width = 48; cv.height = 30;
  const g = cv.getContext("2d", { willReadFrequently: true });
  const out = {};
  for (const theme of ["light", "dark"]) {
    for (const colour of ["materials", "effort", "fe"]) {
      await clickSet(`theme=${theme},colour=${colour}`);
      V.setSample?.(100);
      V.setView("iso");
      await wait(1500);
      V.draw(); // drawNow: render, then read the canvas in the same task
      g.drawImage(r.domElement, 0, 0, 48, 30);
      const d = g.getImageData(0, 0, 48, 30).data;
      let sr = 0, sg = 0, sb = 0, h = 2166136261;
      for (let i = 0; i < d.length; i += 4) {
        sr += d[i]; sg += d[i + 1]; sb += d[i + 2];
        h = Math.imul(h ^ ((d[i] >> 2) << 16 | (d[i + 1] >> 2) << 8 | (d[i + 2] >> 2)), 16777619) >>> 0;
      }
      const n = d.length / 4;
      const mats = {};
      for (const p of S.parts) mats[p.node] = `${p.mesh.material.type}:${hex(p.mesh.material.color)}:${p.mesh.material.userData?.colour ?? ""}`;
      out[`${theme}/${colour}`] = { mean: [sr / n, sg / n, sb / n].map((x) => +x.toFixed(2)), hash: h, bg: bgColour(S), effort_on: !!S.effortOn, fe_on: !!S.feStressOn,
        tone: r.toneMapping, exposure: r.toneMappingExposure, mats };
    }
  }
  return out;
}

async function cubeCheck() {
  const V = window.PX2V;
  const cube = V.cube();
  if (!cube) return { error: "no cube" };
  const { cubeDirection, cubeKey } = await import("/web/3d/viewcube.js");
  const finish = () => { for (let k = 0; k < 5 && V.rig.move; k++) V.rig.step(performance.now() + 5000); V.draw(); };
  const camDir = () => V.camera.position.clone().sub(V.controls.target).normalize();
  const targets = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1], [1, 0, 1], [0, -1, 1], [-1, 1, 0], [1, -1, 1], [-1, 1, -1], [1, 1, -1]];
  const rows = [];
  for (const d of targets) {
    const key = cubeKey(d);
    const start = cubeDirection(d).multiplyScalar(2).add(new V.camera.position.constructor(0.31, 0.23, 0.27)).normalize();
    await V.cubeView(start, "start", 0);
    V.draw();
    cube.update();
    const c = cube.centreOf(key);
    if (!c) { rows.push({ key, error: "cell not visible" }); continue; }
    const r = cube.cv.getBoundingClientRect();
    const x = r.left + c[0], y = r.top + c[1];
    const top = document.elementFromPoint(x, y);
    cube.cv.dispatchEvent(new MouseEvent("click", { clientX: x, clientY: y, bubbles: true }));
    finish();
    cube.update();
    const want = cubeDirection(d);
    const got = camDir();
    const ang = THREE_DEG * Math.acos(Math.min(1, got.dot(want)));
    // the cube follows: the face(s) of the cell now face the camera
    rows.push({ key, got: got.toArray().map((v) => +v.toFixed(4)), want: want.toArray().map((v) => +v.toFixed(4)), deg: +ang.toFixed(4),
      reachable: top === cube.cv, visible_faces: cube.state().visible, view: window.PX2V.S.view });
  }
  // home: the hero preset's direction
  await V.cubeView(cubeDirection([0, 0, -1]), "start", 0);
  document.getElementById("cube-home").click();
  finish();
  const P = V.CAM_PRESETS.hero.dir;
  const hw = new V.camera.position.constructor(...P).normalize();
  const home = { deg: +(THREE_DEG * Math.acos(Math.min(1, camDir().dot(hw)))).toFixed(4), view: V.S.view };
  // Gabriel 12-21: a drag on the cube orbits the camera (same target and distance, the direction turns, no pick, the
  // cube follows); a press that moves less than DRAG_PX is still a click that picks a cell
  const drag = await (async () => {
    cube.update();
    const r = cube.cv.getBoundingClientRect(), x0 = r.left + r.width / 2, y0 = r.top + r.height / 2;
    const ev = (type, x, y) => cube.cv.dispatchEvent(new PointerEvent(type, { pointerId: 7, pointerType: "mouse", button: 0, buttons: type === "pointerup" ? 0 : 1, isPrimary: true, clientX: x, clientY: y, bubbles: true }));
    const t0 = V.controls.target.clone(), d0 = camDir(), r0 = V.camera.position.distanceTo(t0), picks0 = cube.picks, sig0 = cube.sig;
    ev("pointerdown", x0, y0);
    for (let k = 1; k <= 6; k++) ev("pointermove", x0 + 8 * k, y0 + 3 * k);
    ev("pointerup", x0 + 48, y0 + 18);
    cube.cv.dispatchEvent(new MouseEvent("click", { clientX: x0 + 48, clientY: y0 + 18, bubbles: true }));
    V.draw();
    const turned = THREE_DEG * Math.acos(Math.min(1, camDir().dot(d0)));
    const res = { turned_deg: +turned.toFixed(2), target_moved: +V.controls.target.distanceTo(t0).toFixed(4),
      radius_change: +Math.abs(V.camera.position.distanceTo(t0) - r0).toFixed(4), picked: cube.picks - picks0, cube_redrawn: cube.sig !== sig0, drags: cube.drags };
    // a jitter below DRAG_PX, then the click: picks
    const p1 = cube.picks;
    ev("pointerdown", x0, y0); ev("pointermove", x0 + 2, y0 + 1); ev("pointerup", x0 + 2, y0 + 1);
    cube.cv.dispatchEvent(new MouseEvent("click", { clientX: x0 + 2, clientY: y0 + 1, bubbles: true }));
    finish();
    res.click_picked = cube.picks - p1;
    res.pass = res.turned_deg > 5 && res.target_moved < 1e-6 && res.radius_change < 1e-3 && res.picked === 0 && res.cube_redrawn && res.click_picked === 1;
    return res;
  })();
  // touch: the smallest cell (edge / corner) on screen in the hero view, as the bounding box of its polygon
  document.getElementById("cube-home").click();
  finish();
  cube.update();
  const minCell = Math.min(...cube.cells.map((c) => Math.min(Math.max(...c.poly.map((p) => p[0])) - Math.min(...c.poly.map((p) => p[0])),
    Math.max(...c.poly.map((p) => p[1])) - Math.min(...c.poly.map((p) => p[1])))));
  const hr = document.getElementById("cube-home").getBoundingClientRect();
  const cr = cube.cv.getBoundingClientRect();
  return { rows, home, cube_px: [cr.width, cr.height], cube_rect: [cr.left, cr.top, cr.right, cr.bottom].map(Math.round), home_px: [hr.width, hr.height],
    min_cell_px: +minCell.toFixed(1), hero_faces: cube.state().visible, draws: cube.draws, drag,
    pass: rows.every((r) => r.deg < 0.5 && r.reachable) && home.deg < 0.5 && drag.pass };
}
const THREE_DEG = 180 / Math.PI;

export async function bootCheck(mode) {
  let res;
  try {
    for (let k = 0; k < 600 && !(window.PX2V?.ready && document.body.dataset.wsReady); k++) await wait(100);
    await wait(1500);
    if (mode === "fp") res = { mode, fp: await fingerprint() };
    else if (mode === "cube") res = { mode, ...(await cubeCheck()), ...{ controls_present: readBoot().controls_present, cam_buttons: readBoot().cam_buttons, look_buttons: readBoot().look_buttons } };
    else {
      if (mode.startsWith("set:")) await clickSet(mode.slice(4));
      await wait(1500);
      res = { mode, ...readBoot() };
    }
  } catch (e) {
    res = { mode, error: String(e && e.stack ? e.stack : e), pass: false };
  }
  let pre = document.getElementById("va-boot-check");
  if (!pre) { pre = document.createElement("pre"); pre.id = "va-boot-check"; pre.hidden = true; document.body.append(pre); }
  pre.textContent = JSON.stringify(res);
}
