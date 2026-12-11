// TWIN-11: presentation of the 3D twin. Camera presets with eased moves and "follow the bolt",
// the ground with a soft shadow and the light rig, the first-load progress card and errors in plain
// words, the side panels (collapsible on a desktop, drawers on a phone), and the frame-time meter.
// Drawing and layout only: no number shown here comes from anything but the page's own timing.
import * as THREE from "three";

const $ = (id) => document.getElementById(id);
const esc = (t) => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

// ---------------------------------------------------------------- small screens
// A phone (or any window under 768 px wide) gets the drawer layout (viewer.css), no MSAA and a pixel
// ratio of at most 2 (TWIN-PLAN section 6). Decided once at load, like the renderer's MSAA.
export const PHONE_MAX_W = 767;
export const isSmallScreen = () => window.matchMedia(`(max-width: ${PHONE_MAX_W}px)`).matches;
export const PIXEL_RATIO_CAP = 2;

// ---------------------------------------------------------------- camera presets
// dir: from the target toward the camera (frame B: +X forward, +Z up). nodes: CAD nodes framed (their boxes
// where the parts are drawn now, so a close-up follows the moving trigger and cam); none = the whole model.
export const CAM_PRESETS = {
  hero: { label: "Hero", title: "three-quarter view from the front left, slightly above", dir: [0.95, -1.15, 0.62], fill: 0.82 },
  side: { label: "Side", title: "side view (XZ plane), looking along +Y", dir: [0, -1, 0], fill: 0.9 },
  top: { label: "Top", title: "top view (XY plane), looking down", dir: [-0.002, 0, 1], fill: 0.9 },
  // the latch sits between the slider plates and the midarm: a cut-away from the right side (-Y), see `cutaway`
  trigger: { label: "Trigger", title: "cut-away close-up on the latch: nut, sear and trigger (right-side parts in front hidden)", dir: [0.3, -1, 0.12], nodes: ["NutV2#1", "Sear#1", "TriggerLeft#1"], pad: 16, fill: 1, cutaway: "-y" },
  // the left cam between its limb tips, seen from the front left where nothing is in front of it
  cam: { label: "Cam", title: "close-up on the left cam and limb tips, from the front left", dir: [1, 0.75, 0.5], nodes: ["LeftCam#1"], pad: 24, fill: 1 },
};
export const MOVE_MS = 750;
export const CUT_EPS_MM = 0.5;

// Cut-away for a close-up: the parts that lie wholly on the camera's side of the focus (side "-y": max y <= 0.5 mm)
// and overlap the focus box in the other two directions. boxes: [{ node, box }] of the visible parts, as drawn now.
export function cutawayNodes(focus, boxes, side = "-y") {
  const [ax, sgn] = [side[1], side[0] === "-" ? -1 : 1];
  const others = ["x", "y", "z"].filter((k) => k !== ax);
  return boxes.filter(({ box }) => (sgn < 0 ? box.max[ax] <= CUT_EPS_MM : box.min[ax] >= -CUT_EPS_MM) &&
    others.every((k) => box.max[k] >= focus.min[k] && box.min[k] <= focus.max[k])).map((x) => x.node);
}
export const easeInOutCubic = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

export class CameraRig {
  // getBox(): the whole model's box; boxOf(nodes): box of those nodes as drawn now; draw(): request a frame.
  constructor({ camera, controls, draw, getBox, boxOf }) {
    Object.assign(this, { camera, controls, draw, getBox, boxOf });
    this.move = null; // { t0, ms, p0, p1, q0, q1, name }
    this.preset = null;
    this.follow = false;
    this.followOffset = null;
    this.moves = 0; // finished moves (the self-test reads it)
    this._tick = this._tick.bind(this);
    // a user drag cancels a move in flight (the user wins)
    controls.addEventListener("start", () => {
      if (this.move) this.move = null;
    });
  }

  // Camera position and target that frame the preset, at the current aspect.
  poseOf(name) {
    const P = CAM_PRESETS[name] || CAM_PRESETS.hero;
    let box = P.nodes ? this.boxOf(P.nodes) : null;
    if (box && !box.isEmpty()) box = box.clone().expandByScalar(P.pad || 0);
    else box = this.getBox().clone();
    return this.frameBox(box, new THREE.Vector3(...P.dir), P.fill ?? 0.9);
  }

  // Position and target that show `box` whole from direction `dir`.
  frameBox(box, dir, fill = 0.9) {
    const c = box.getCenter(new THREE.Vector3());
    const r = box.getSize(new THREE.Vector3()).length() / 2;
    const vfov = THREE.MathUtils.degToRad(this.camera.fov / 2);
    const hfov = Math.atan(Math.tan(vfov) * this.camera.aspect);
    // the sphere fits both ways: on a tall phone screen the horizontal angle is the small one
    const dist = (r / Math.sin(Math.min(vfov, hfov))) * fill;
    return { pos: c.clone().addScaledVector(dir.clone().normalize(), dist), target: c, dist };
  }

  // Eased move onto a box, keeping the direction the camera looks from.
  flyToBox(box, ms = MOVE_MS) {
    const dir = this.camera.position.clone().sub(this.controls.target);
    return this.flyTo(this.frameBox(box, dir, 1), "box", ms);
  }

  // Eased move to a preset (ms 0: jump). Resolves when the camera is there.
  fly(name, ms = MOVE_MS) {
    this.preset = name;
    return this.flyTo(this.poseOf(name), name, ms);
  }

  flyTo(to, name, ms = MOVE_MS) {
    this._near(to.dist);
    if (!ms || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      this.camera.position.copy(to.pos);
      this.controls.target.copy(to.target);
      this.controls.update();
      this.camera.updateMatrixWorld();
      this.move = null;
      this.moves++;
      this.draw();
      return Promise.resolve(name);
    }
    return new Promise((resolve) => {
      this.move = { t0: performance.now(), ms, p0: this.camera.position.clone(), p1: to.pos, q0: this.controls.target.clone(), q1: to.target, name, resolve };
      requestAnimationFrame(this._tick);
    });
  }

  // Advance a move to time `now` (the animation loop; the self-test may call it with a chosen time).
  step(now) {
    const m = this.move;
    if (!m) return true;
    const t = Math.min(1, (now - m.t0) / m.ms);
    const e = easeInOutCubic(t);
    this.camera.position.lerpVectors(m.p0, m.p1, e);
    this.controls.target.lerpVectors(m.q0, m.q1, e);
    this.controls.update();
    this.camera.updateMatrixWorld();
    this.draw();
    if (t >= 1) {
      this.move = null;
      this.moves++;
      m.resolve(m.name);
      if (this.follow && m.name !== "follow") this.followOffset = null; // re-anchor on the bolt after a preset move
      return true;
    }
    return false;
  }

  _tick(now) {
    if (!this.step(now)) requestAnimationFrame(this._tick);
  }

  _near(dist) {
    this.camera.near = Math.max(0.1, dist / 200);
    this.camera.far = dist * 20;
    this.camera.updateProjectionMatrix();
  }

  // Follow the bolt: the orbit target rides on the bolt; the camera keeps its offset from it, so the user can
  // still orbit and zoom around the moving bolt. pos = the bolt's drawn position (null: no bolt here, hold).
  setFollow(on) {
    this.follow = !!on;
    this.followOffset = null;
  }

  onBolt(pos) {
    if (!this.follow || !pos) return false;
    const p = new THREE.Vector3(...pos);
    if (this.move) {
      // the centring move in flight ends on the bolt where it is now; a preset move is left to finish
      if (this.move.name === "follow") {
        this.move.q1.copy(p);
        this.move.p1.copy(p).add(this.followOffset);
      }
      return false;
    }
    if (!this.followOffset) {
      // first sample with a bolt: an eased move that centres it, then ride along
      this.followOffset = this.camera.position.clone().sub(this.controls.target);
      const d = Math.min(this.followOffset.length(), 260);
      this.followOffset.setLength(d);
      this.move = { t0: performance.now(), ms: 450, p0: this.camera.position.clone(), p1: p.clone().add(this.followOffset), q0: this.controls.target.clone(), q1: p, name: "follow", resolve: () => {} };
      this._near(d);
      requestAnimationFrame(this._tick);
      return true;
    }
    this.controls.target.copy(p);
    this.camera.position.copy(p).add(this.followOffset);
    this.controls.update();
    this.camera.updateMatrixWorld();
    return true;
  }
}

// ---------------------------------------------------------------- lights and ground
// Key light with a soft shadow on a ground plane under the model; hemisphere and fill as before, plus a rim
// light from behind that separates the dark parts from the dark background. Intensities are display choices.
export function stageLights(scene, renderer, { shadows = true, small = false } = {}) {
  const hemi = new THREE.HemisphereLight(0xf2f5ff, 0x3a3328, 1.05);
  const key = new THREE.DirectionalLight(0xfff4e6, 1.9);
  const fill = new THREE.DirectionalLight(0xdfe8ff, 0.55);
  const rim = new THREE.DirectionalLight(0xffffff, 0.9);
  for (const l of [hemi, key, fill, rim]) scene.add(l);
  for (const l of [key, fill, rim]) scene.add(l.target);
  renderer.shadowMap.autoUpdate = false;
  if (shadows) {
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.needsUpdate = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    key.castShadow = true;
    key.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048);
    key.shadow.radius = 4;
    key.shadow.bias = -0.0004;
    key.shadow.normalBias = 0.6;
  }
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShadowMaterial({ color: 0x000000, opacity: 0.28, depthWrite: false }));
  ground.name = "ground-shadow";
  ground.receiveShadow = true;
  ground.renderOrder = -1;
  ground.visible = shadows;
  scene.add(ground);
  return {
    hemi, key, fill, rim, ground, shadows,
    // place the lights and the ground around the model's box (frame B, +Z up)
    fit(box, groundZ) {
      const c = box.getCenter(new THREE.Vector3());
      const s = box.getSize(new THREE.Vector3());
      const R = s.length();
      key.position.copy(c).add(new THREE.Vector3(0.35, -0.55, 1).normalize().multiplyScalar(R * 1.5));
      key.target.position.copy(c);
      fill.position.copy(c).add(new THREE.Vector3(-0.8, 0.6, 0.25).normalize().multiplyScalar(R * 1.5));
      fill.target.position.copy(c);
      rim.position.copy(c).add(new THREE.Vector3(-1, 0.25, 0.6).normalize().multiplyScalar(R * 1.5));
      rim.target.position.copy(c);
      const sc = key.shadow.camera;
      const h = R * 0.62;
      Object.assign(sc, { left: -h, right: h, top: h, bottom: -h, near: R * 0.3, far: R * 3.2 });
      sc.updateProjectionMatrix();
      ground.scale.set(s.x * 2.6, s.y * 4.5 + 200, 1);
      ground.position.set(c.x, c.y, groundZ - 0.5);
      renderer.shadowMap.needsUpdate = true;
    },
    // the look sets the shadow strength (light background: lighter shadow)
    setLook(look) {
      ground.material.opacity = look === "engineering" ? 0.16 : 0.3;
    },
  };
}

// ---------------------------------------------------------------- first load and errors
// The card over the view while the page loads: one line per step, a bar for the mesh download, the build's
// warm-up text from the server. Errors replace it with a plain-words card (the raw error under "details").
export class LoadCard {
  constructor(el) {
    this.el = el;
    this.steps = [];
    this.t0 = performance.now();
  }

  step(key, text) {
    const s = this.steps.find((x) => x.key === key);
    if (s) s.text = text;
    else {
      for (const x of this.steps) x.done = true;
      this.steps.push({ key, text, done: false });
    }
    this.render();
  }

  bar(frac) {
    this.frac = frac;
    this.render();
  }

  done() {
    for (const x of this.steps) x.done = true;
    this.ms = performance.now() - this.t0;
    this.el.hidden = true;
    this.el.dataset.state = "done";
  }

  render() {
    if (!this.el || this.el.dataset.state === "error") return;
    this.el.hidden = false;
    this.el.dataset.state = "loading";
    const secs = ((performance.now() - this.t0) / 1000).toFixed(0);
    const f = typeof this.frac === "number" ? `<div class="lc-bar"><i style="width:${(100 * Math.max(0, Math.min(1, this.frac))).toFixed(1)}%"></i></div>` : "";
    this.el.innerHTML = `<div class="lc-card"><div class="lc-title">Loading the PX2 twin <span class="muted">${secs} s</span></div>` +
      `<ol>${this.steps.map((s) => `<li class="${s.done ? "done" : "now"}" data-step="${s.key}">${esc(s.text)}</li>`).join("")}</ol>${f}</div>`;
  }

  error(err, where = "") {
    const p = plainError(err, where);
    this.el.hidden = false;
    this.el.dataset.state = "error";
    this.el.innerHTML = `<div class="lc-card err" role="alert"><div class="lc-title">${esc(p.title)}</div><p>${esc(p.what)}</p>` +
      (p.fix ? `<p class="fix">${esc(p.fix)}</p>` : "") +
      `<details><summary>details</summary><pre>${esc(String(err && err.stack ? err.stack : err))}</pre></details>` +
      `<button type="button" class="lc-reload">Reload</button></div>`;
    this.el.querySelector(".lc-reload").addEventListener("click", () => location.reload());
    return p;
  }
}

// What went wrong, in plain words, and what to do about it. `where` = the step that failed.
export function plainError(err, where = "") {
  const m = String(err && err.message ? err.message : err);
  const at = where ? ` (while ${where})` : "";
  if (/WebGL|webgl|creating.*context|CONTEXT_LOST/i.test(m)) {
    return { kind: "webgl", title: "This browser cannot draw 3D", what: `WebGL is switched off or not available here${at}.`, fix: "Use a recent Edge, Chrome or Firefox with hardware acceleration on, or open the 2D panels." };
  }
  if (/Failed to fetch|NetworkError|Load failed|ERR_CONNECTION|fetch failed/i.test(m)) {
    return { kind: "server", title: "The PX2 app is not answering", what: `The page could not reach the local server${at}.`, fix: "Start it with  python -m px2_twin.cli serve  (or px2-twin serve) and reload this page." };
  }
  if (/No mesh set served|px2\.glb|parts\.json/i.test(m)) {
    return { kind: "mesh", title: "The 3D parts are missing", what: `No CAD mesh set is served${at}.`, fix: "Rebuild it with  python -m tools.mesh_pipeline  (docs/twin/HOWTO.md, 'After a CAD change')." };
  }
  if (/still warming/i.test(m)) {
    return { kind: "warm", title: "The build is taking too long", what: `The server is still computing the build after 5 minutes${at}.`, fix: "Wait a moment and reload; the second start reads the disk cache and takes seconds." };
  }
  if (/unknown build/i.test(m) || (/\b404\b/.test(m) && /build|twin/i.test(m))) {
    return { kind: "build", title: "No such build", what: `The server does not know this build${at}.`, fix: "Pick a build from the list (data/twin/builds/), for example p2_pick." };
  }
  if (/\b(400|422)\b/.test(m)) {
    return { kind: "request", title: "The server refused this setting", what: `A value in the request is outside what the simulation accepts${at}.`, fix: "Go back to the defaults (reload without parameters) and change one thing at a time." };
  }
  if (/\b5\d\d\b/.test(m)) {
    return { kind: "sim", title: "A simulation stopped with an error", what: `The server failed while computing${at}.`, fix: "The details below say which step; the server's console has the full trace." };
  }
  return { kind: "other", title: "Something went wrong", what: `The page stopped${at}.`, fix: "Reload the page; if it happens again, the details below say where." };
}

// ---------------------------------------------------------------- panels and drawers
// Desktop: the parts tree (left) and the panels (right) collapse; on a phone they are drawers over the view,
// one at a time, closed by the scrim, the same button or Escape. The HUD and the checks panel fold.
export function wirePanels({ onResize = () => {} } = {}) {
  const body = document.body;
  const small = () => isSmallScreen();
  const scrim = $("scrim");
  const set = (side, open) => {
    if (small()) {
      body.classList.toggle(`open-${side}`, open);
      if (open) body.classList.remove(`open-${side === "left" ? "right" : "left"}`);
    } else body.classList.toggle(`hide-${side}`, !open);
    const btn = $(`btn-${side}`);
    if (btn) btn.setAttribute("aria-expanded", String(isOpen(side)));
    scrim.hidden = !(small() && (body.classList.contains("open-left") || body.classList.contains("open-right")));
    onResize();
  };
  const isOpen = (side) => (small() ? body.classList.contains(`open-${side}`) : !body.classList.contains(`hide-${side}`));
  for (const side of ["left", "right"]) $(`btn-${side}`)?.addEventListener("click", () => set(side, !isOpen(side)));
  scrim?.addEventListener("click", () => {
    set("left", false);
    set("right", false);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && small()) {
      set("left", false);
      set("right", false);
    }
  });
  // foldable cards: a click on the head folds the body (on a phone they start folded)
  for (const id of ["hud", "checks-panel"]) {
    const el = $(id);
    if (!el) continue;
    if (small()) el.classList.add("folded");
    el.addEventListener("click", (e) => {
      if (e.target.closest(".fold")) el.classList.toggle("folded");
    });
  }
  return { set, isOpen };
}

// ---------------------------------------------------------------- frame time
// Frame time measured in the page: each frame is rendered, then one pixel is read back, which waits for the
// GPU to finish that frame (so the time is the real cost of a frame, not only the CPU's part). `frame(i)` is
// what changes between frames (the cursor moves through the cycle, the parts move). Returns ms statistics.
export async function measureFrameTime({ renderer, renderFrame, frame = () => {}, n = 120, warm = 10 }) {
  const gl = renderer.getContext();
  const px = new Uint8Array(4);
  const times = [];
  const upd = [];
  const raf = () => new Promise((r) => requestAnimationFrame(r));
  const intervals = [];
  let last = null;
  for (let i = 0; i < n + warm; i++) {
    const ts = await raf();
    if (last !== null && i >= warm) intervals.push(ts - last);
    last = ts;
    const t0 = performance.now();
    frame(i);
    const t1 = performance.now();
    renderFrame();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    if (i >= warm) {
      times.push(performance.now() - t0);
      upd.push(t1 - t0);
    }
  }
  const st = (a) => {
    const s = [...a].sort((x, y) => x - y);
    const q = (f) => s[Math.min(s.length - 1, Math.floor(f * s.length))];
    return { n: s.length, mean_ms: +(s.reduce((x, y) => x + y, 0) / s.length).toFixed(2), median_ms: +q(0.5).toFixed(2), p95_ms: +q(0.95).toFixed(2), max_ms: +s[s.length - 1].toFixed(2) };
  };
  const dbg = gl.getExtension("WEBGL_debug_renderer_info");
  const size = renderer.getDrawingBufferSize(new THREE.Vector2());
  return {
    frame: st(times), // per frame: the sample update (frame(i)), render, GPU finish
    update: st(upd), // of which the sample update (parts re-placed, read-outs, overlays)
    raf_interval: intervals.length ? st(intervals) : null, // time between animation frames (display pace)
    gpu: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER),
    drawing_buffer: [size.x, size.y],
    pixel_ratio: renderer.getPixelRatio(),
    css_size: [renderer.domElement.clientWidth, renderer.domElement.clientHeight],
    msaa: gl.getContextAttributes().antialias,
    shadows: renderer.shadowMap.enabled,
    triangles: renderer.info.render.triangles,
    draw_calls: renderer.info.render.calls,
  };
}

// TWIN-GAB4: the answer is cached per GL context (a context's renderer name never changes). Each uncached call was a
// synchronous getParameter round trip to the GPU process, and FE paint asks it every frame: 236 s of the FE self-check
// under SwiftShader (profile in TWIN-GAB4.md).
const SOFTWARE_GL = new WeakMap();
export function isSoftwareRenderer(renderer) {
  const gl = renderer.getContext();
  if (SOFTWARE_GL.has(gl)) return SOFTWARE_GL.get(gl);
  const dbg = gl.getExtension("WEBGL_debug_renderer_info");
  const name = String(dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
  const sw = /swiftshader|llvmpipe|software|basic render/i.test(name);
  SOFTWARE_GL.set(gl, sw);
  return sw;
}
