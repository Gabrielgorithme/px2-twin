// TWIN-CLEAN-UI (Gabriel 12-13: "orthographic views menu should be a little cube instead like in fusion"): a view cube
// in a corner of the 3D view. One small 2D canvas (no second WebGL context, light on a phone), redrawn only when the
// camera turns or the theme changes.
//   - Faces in the bow's own sense, frame B: Front +X (the shooting direction), Back -X, Left +Y, Right -Y (the
//     shooter's left and right; the Trigger cut-away hides the right, -Y, side), Top +Z, Bottom -Z.
//   - Each visible face is split 3 x 3 like Fusion's: the middle cell is the face (its orthographic view), the side
//     cells the edges (the view between two faces), the corner cells the corners (the view between three). A click
//     or tap calls onPick(dir): dir is the unit vector from the target toward the camera, in frame B.
//   - The cube turns with the camera (orthographic projection of the camera's rotation), and a home button calls
//     onHome() (the hero view).
//   - Gabriel 12-21 ("clicking and dragging on the orientation cube it should rotate the view"): a press that moves
//     more than DRAG_PX orbits the main camera through the view's own OrbitControls (same target, same speed as a drag
//     in the view, mouse, pen or touch); a press that stays within DRAG_PX is still a click on a cell.
//   - Style: the page's own panel, hairline, ink and accent colours, read from CSS (light, dark and black themes).
import * as THREE from "three";

export const CUBE_FACES = [
  // n: outward normal; u: right and v: up on screen when the face is seen head on (camera up +Z; Top and Bottom: +X up)
  { key: "front", label: "Front", n: [1, 0, 0], u: [0, 1, 0], v: [0, 0, 1] },
  { key: "back", label: "Back", n: [-1, 0, 0], u: [0, -1, 0], v: [0, 0, 1] },
  { key: "left", label: "Left", n: [0, 1, 0], u: [-1, 0, 0], v: [0, 0, 1] },
  { key: "right", label: "Right", n: [0, -1, 0], u: [1, 0, 0], v: [0, 0, 1] },
  { key: "top", label: "Top", n: [0, 0, 1], u: [0, -1, 0], v: [1, 0, 0] },
  { key: "bottom", label: "Bottom", n: [0, 0, -1], u: [0, 1, 0], v: [1, 0, 0] },
];
export const CUBE_BAND = 0.28; // the edge and corner cells: 28 % of the face width each (touch-friendly)
const EDGES = [-1, -1 + 2 * CUBE_BAND, 1 - 2 * CUBE_BAND, 1];
export const DRAG_PX = 4; // css px: a press that moves less is a click, more is an orbit drag
const AXIS_NAMES = { "1,0,0": "front", "-1,0,0": "back", "0,1,0": "left", "0,-1,0": "right", "0,0,1": "top", "0,0,-1": "bottom" };

// "front", "front-top", "front-left-top", ... from an integer direction (each component -1, 0 or 1)
export function cubeKey(d) {
  const parts = [];
  for (let i = 0; i < 3; i++) if (d[i]) parts.push(AXIS_NAMES[[0, 1, 2].map((k) => (k === i ? d[i] : 0)).join(",")]);
  return parts.join("-");
}

// The camera direction for a cube cell: pure +Z / -Z get the same tiny tilt as the old Top view (+X up on screen).
export function cubeDirection(d) {
  const v = new THREE.Vector3(...d);
  if (!d[0] && !d[1]) v.x = d[2] > 0 ? -0.002 : 0.002;
  return v.normalize();
}

export class ViewCube {
  constructor({ host, camera, controls = null, onPick = () => {}, onHome = () => {}, size = 96 }) {
    this.camera = camera;
    this.controls = controls;
    this.drag = null; // { id, x0, y0, x, y, on } while a press is held on the cube
    this.noClick = false; // the click that ends an orbit drag is not a pick
    this.drags = 0;
    this.onPick = onPick;
    this.onHome = onHome;
    this.size = size;
    this.el = document.createElement("div");
    this.el.id = "viewcube";
    this.el.className = "viewcube";
    this.el.innerHTML = `<canvas aria-label="view cube: click a face, an edge or a corner" role="img"></canvas>` +
      `<button type="button" id="cube-home" class="cube-home" title="home view (hero)" aria-label="home view">` +
      `<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="M2 8.2 8 2.8l6 5.4M4 7v6.2h3v-3.6h2v3.6h3V7" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg></button>`;
    host.append(this.el);
    this.cv = this.el.querySelector("canvas");
    // MAINRED-WS2D: a CPU-backed canvas from the first draw (willReadFrequently): Chromium otherwise draws it on the GPU
    // until a pixel readback moves it to the CPU, and the same cube then rasterises its edges differently
    this.g = this.cv.getContext("2d", { willReadFrequently: true });
    this.hot = null; // the hovered cell's key
    this.cells = []; // [{ key, d, poly: [[x, y] x4] }] of the visible faces, css px
    this.sig = "";
    this.draws = 0;
    this.picks = 0;
    this._q = new THREE.Quaternion();
    this.el.querySelector("button").addEventListener("click", (e) => { e.stopPropagation(); this.onHome(); });
    const xy = (e) => { const r = this.cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
    this.cv.addEventListener("pointerdown", (e) => this._down(e));
    this.cv.addEventListener("pointermove", (e) => {
      if (this.drag) this._move(e);
      else if (e.pointerType === "mouse") this.setHot(this.cellAt(...xy(e))?.key ?? null);
    });
    this.cv.addEventListener("pointerup", (e) => this._up(e));
    this.cv.addEventListener("pointercancel", (e) => this._up(e));
    this.cv.addEventListener("pointerleave", () => { if (!this.drag?.on) this.setHot(null); });
    this.cv.addEventListener("click", (e) => {
      if (this.noClick) { this.noClick = false; return; }
      const c = this.cellAt(...xy(e));
      if (c) this.pick(c.d);
    });
    this.resize(size);
  }

  resize(size) {
    this.size = size;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    this.dpr = dpr;
    this.cv.width = Math.round(size * dpr);
    this.cv.height = Math.round(size * dpr);
    this.cv.style.width = `${size}px`;
    this.cv.style.height = `${size}px`;
    this.sig = "";
    this.update();
  }

  // orbit drag: the press is captured on the cube; past DRAG_PX the moves turn the camera like OrbitControls' own
  // rotate (2 pi x rotateSpeed per view height, about the controls' target), with its start / change / end events
  _down(e) {
    this.noClick = false;
    if (!this.controls || this.drag || (e.pointerType === "mouse" && e.button !== 0)) return;
    this.drag = { id: e.pointerId, x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY, on: false };
    try { this.cv.setPointerCapture(e.pointerId); } catch { /* synthetic event */ }
  }

  _move(e) {
    const d = this.drag, c = this.controls;
    if (!d || e.pointerId !== d.id) return;
    if (!d.on) {
      if (Math.hypot(e.clientX - d.x0, e.clientY - d.y0) < DRAG_PX) return;
      d.on = true;
      this.drags++;
      this.setHot(null);
      c.dispatchEvent({ type: "start" });
    }
    const dx = e.clientX - d.x, dy = e.clientY - d.y;
    d.x = e.clientX;
    d.y = e.clientY;
    if (c.enabled === false || c.enableRotate === false) return;
    const k = 2 * Math.PI * (c.rotateSpeed ?? 1) / (c.domElement?.clientHeight || 500);
    c._rotateLeft(dx * k);
    c._rotateUp(dy * k);
    c.update();
  }

  _up(e) {
    const d = this.drag;
    if (!d || e.pointerId !== d.id) return;
    this.drag = null;
    try { this.cv.releasePointerCapture(e.pointerId); } catch { /* not captured */ }
    if (d.on) {
      this.noClick = true;
      this.controls.dispatchEvent({ type: "end" });
    }
  }

  setHot(k) {
    if (k === this.hot) return;
    this.hot = k;
    this.sig = "";
    this.update();
  }

  pick(d) {
    this.picks++;
    this.onPick(cubeDirection(d), cubeKey(d), d);
  }

  // the cell under a css-px point of the canvas, or null
  cellAt(x, y) {
    for (const c of this.cells) {
      const p = c.poly;
      let pos = 0, neg = 0;
      for (let i = 0; i < 4; i++) {
        const [ax, ay] = p[i], [bx, by] = p[(i + 1) % 4];
        const cr = (bx - ax) * (y - ay) - (by - ay) * (x - ax);
        if (cr > 0) pos++; else if (cr < 0) neg++;
      }
      if (!pos || !neg) return c;
    }
    return null;
  }

  // screen point (css px) of the centre of a cell, for a key like "front-top" (the self-check clicks there)
  centreOf(key) {
    const c = this.cells.find((x) => x.key === key);
    if (!c) return null;
    return [c.poly.reduce((s, p) => s + p[0], 0) / 4, c.poly.reduce((s, p) => s + p[1], 0) / 4];
  }

  update() {
    const q = this.camera.quaternion;
    const theme = document.body.className;
    const sig = `${q.x.toFixed(5)},${q.y.toFixed(5)},${q.z.toFixed(5)},${q.w.toFixed(5)}|${theme}|${this.hot}`;
    if (sig === this.sig) return false;
    this.sig = sig;
    this.draw();
    return true;
  }

  draw() {
    this.draws++;
    const S = this.size, g = this.g;
    const cs = getComputedStyle(this.el);
    const col = {
      face: cs.getPropertyValue("--cube-face").trim() || "#f4f6f8",
      edge: cs.getPropertyValue("--cube-line").trim() || "#9aa3ae",
      ink: cs.getPropertyValue("--cube-ink").trim() || "#1b1f24",
      hot: cs.getPropertyValue("--cube-hot").trim() || "rgba(0,103,184,.30)",
    };
    this._q.copy(this.camera.quaternion).invert();
    const h = 1;
    const scale = (S / 2 - 3) / Math.sqrt(3);
    const proj = (w) => {
      const v = new THREE.Vector3(...w).applyQuaternion(this._q);
      return [S / 2 + v.x * scale, S / 2 - v.y * scale, v.z];
    };
    const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
    g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    g.clearRect(0, 0, S, S);
    this.cells = [];
    const faces = CUBE_FACES.map((f) => ({ f, z: new THREE.Vector3(...f.n).applyQuaternion(this._q).z })).filter((x) => x.z > 1e-3).sort((a, b) => a.z - b.z);
    for (const { f } of faces) {
      const centre = f.n.map((x) => x * h);
      for (let i = 0; i < 3; i++) {
        for (let j = 0; j < 3; j++) {
          const a0 = EDGES[i], a1 = EDGES[i + 1], b0 = EDGES[j], b1 = EDGES[j + 1];
          const poly = [[a0, b0], [a1, b0], [a1, b1], [a0, b1]].map(([a, b]) => proj(add(add(centre, f.u, a * h), f.v, b * h)));
          const d = [0, 1, 2].map((k) => f.n[k] + (i === 0 ? -f.u[k] : i === 2 ? f.u[k] : 0) + (j === 0 ? -f.v[k] : j === 2 ? f.v[k] : 0));
          const key = cubeKey(d);
          const p2 = poly.map((p) => [p[0], p[1]]);
          this.cells.push({ key, d, poly: p2 });
          g.beginPath();
          p2.forEach(([x, y], k) => (k ? g.lineTo(x, y) : g.moveTo(x, y)));
          g.closePath();
          g.fillStyle = col.face;
          g.fill();
          if (key === this.hot) { g.fillStyle = col.hot; g.fill(); }
        }
      }
      // the face outline
      const quad = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => proj(add(add(centre, f.u, a * h), f.v, b * h)));
      g.beginPath();
      quad.forEach(([x, y], k) => (k ? g.lineTo(x, y) : g.moveTo(x, y)));
      g.closePath();
      g.strokeStyle = col.edge;
      g.lineWidth = 1;
      g.stroke();
      // the label, drawn in the face's plane (affine: the projection is orthographic)
      const o = proj(centre), pu = proj(add(centre, f.u, h)), pv = proj(add(centre, f.v, h));
      const k = 1 / 50; // the label is laid out on a 100-unit face
      g.save();
      g.setTransform(this.dpr * (pu[0] - o[0]) * k, this.dpr * (pu[1] - o[1]) * k, this.dpr * (o[0] - pv[0]) * k, this.dpr * (o[1] - pv[1]) * k, this.dpr * o[0], this.dpr * o[1]);
      g.fillStyle = col.ink;
      g.font = `600 ${f.label.length > 5 ? 19 : 22}px "Segoe UI", system-ui, sans-serif`;
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillText(f.label, 0, 1);
      g.restore();
    }
    // the near-face cells win a click (they are tested first)
    this.cells.reverse();
  }

  state() {
    return { size: this.size, draws: this.draws, picks: this.picks, drags: this.drags, visible: [...new Set(this.cells.map((c) => c.key).filter((k) => !k.includes("-")))] };
  }
}
