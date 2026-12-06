// TWIN-EDGE: what the outlines do on screen, in numbers (no picture). Read by test_va_edge.py (?edgecheck=1).
// An id render (every part a flat colour of its index) finds the pixels where two different parts of one colour meet;
// the normal view is then read with the outlines off and on. A joint is "plain" when the two sides differ by less than
// VISIBLE_DL in CIE L* without outlines, and "told apart" when a pixel within 2 px of it changes by at least that much
// with them. Only drawing is read: no sim number.
import * as THREE from "three";

export const VISIBLE_DL = 5; // L* units, a step plainly visible on a screen (assumed)
const ID_LAYER = 7;

const lin = (v) => { const c = v / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
const Lstar = (r, g, b) => { const y = 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b); return y > 0.008856 ? 116 * Math.cbrt(y) - 16 : 903.3 * y; };

function grab(renderer, scene, camera) {
  renderer.setRenderTarget(null);
  window.PX2V.S.looks.syncOutlines(window.PX2V.S.parts);
  renderer.render(scene, camera);
  const gl = renderer.getContext();
  const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
  const px = new Uint8Array(w * h * 4);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const L = new Float32Array(w * h);
  for (let i = 0; i < w * h; i++) L[i] = Lstar(px[4 * i], px[4 * i + 1], px[4 * i + 2]);
  return { w, h, L };
}

// part index + 1 at every pixel (0: no part)
function idImage(renderer, scene, camera, parts) {
  const gl = renderer.getContext();
  const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
  const target = new THREE.WebGLRenderTarget(w, h);
  const keep = parts.map((p) => p.mesh.material);
  const bg = scene.background, mask = camera.layers.mask, shadows = renderer.shadowMap.autoUpdate;
  parts.forEach((p, i) => {
    const m = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, toneMapped: false });
    m.color.setRGB(((i + 1) & 255) / 255, ((i + 1) >> 8) / 255, 0, THREE.LinearSRGBColorSpace);
    p.mesh.material = m;
    p.mesh.layers.enable(ID_LAYER);
  });
  scene.background = new THREE.Color(0, 0, 0);
  camera.layers.set(ID_LAYER);
  renderer.shadowMap.autoUpdate = false;
  renderer.setRenderTarget(target);
  renderer.render(scene, camera);
  const px = new Uint8Array(w * h * 4);
  renderer.readRenderTargetPixels(target, 0, 0, w, h, px);
  renderer.setRenderTarget(null);
  parts.forEach((p, i) => { p.mesh.material.dispose(); p.mesh.material = keep[i]; p.mesh.layers.disable(ID_LAYER); });
  scene.background = bg;
  camera.layers.mask = mask;
  renderer.shadowMap.autoUpdate = shadows;
  target.dispose();
  const id = new Int32Array(w * h);
  for (let i = 0; i < w * h; i++) id[i] = px[4 * i] + 256 * px[4 * i + 1];
  return id;
}

export function measureOutlines() {
  const V = window.PX2V, S = V.S, L = S.looks, renderer = L.renderer, scene = L.scene, camera = V.camera, parts = S.parts;
  const was = L.outlines;
  L.setOutlines(false);
  const off = grab(renderer, scene, camera);
  L.setOutlines(true);
  const on = grab(renderer, scene, camera);
  const colour = parts.map((p) => p.mesh.material.color.getHexString());
  const id = idImage(renderer, scene, camera, parts);
  L.setOutlines(was);
  V.requestDraw?.();
  const { w, h } = on;
  const changed = new Uint8Array(w * h);
  const dl = [];
  for (let i = 0; i < w * h; i++) { const d = Math.abs(on.L[i] - off.L[i]); if (d >= VISIBLE_DL) { changed[i] = 1; dl.push(d); } }
  const near = (x, y, r) => {
    for (let j = Math.max(0, y - r); j <= Math.min(h - 1, y + r); j++) for (let i = Math.max(0, x - r); i <= Math.min(w - 1, x + r); i++) if (changed[j * w + i]) return true;
    return false;
  };
  const joint = new Uint8Array(w * h);
  let joints = 0, plain = 0, plainSeen = 0, seen = 0;
  for (let y = 2; y < h - 2; y++) for (let x = 2; x < w - 2; x++) {
    const i = y * w + x, a = id[i];
    if (!a) continue;
    for (const [dx, dy] of [[1, 0], [0, 1]]) {
      const b = id[i + dx + dy * w];
      if (!b || b === a) continue;
      joint[i] = 1;
      if (colour[a - 1] !== colour[b - 1]) continue;
      joints++;
      const s = near(x, y, 2);
      if (s) seen++;
      // the two sides, 2 px away from the joint
      if (Math.abs(off.L[i - 2 * dx - 2 * dy * w] - off.L[i + dx + dy * w + 2 * (dx + dy * w)]) < VISIBLE_DL) { plain++; if (s) plainSeen++; }
    }
  }
  // clutter: part pixels the outlines change, and those more than 3 px from any joint between parts (lines inside a part)
  let partPx = 0, changedPx = 0, inner = 0, innerChanged = 0;
  for (let y = 3; y < h - 3; y++) for (let x = 3; x < w - 3; x++) {
    const i = y * w + x;
    if (!id[i]) continue;
    partPx++;
    if (changed[i]) changedPx++;
    let nj = false;
    for (let j = -3; j <= 3 && !nj; j++) for (let k = -3; k <= 3; k++) if (joint[i + j * w + k] || !id[i + j * w + k]) { nj = true; break; }
    if (!nj) { inner++; if (changed[i]) innerChanged++; }
  }
  dl.sort((a, b) => a - b);
  const pct = (a, b) => (b ? +((100 * a) / b).toFixed(1) : null);
  return { buffer: [w, h], joints_px: joints, told_apart_pct: pct(seen, joints), plain_joints_px: plain, plain_told_apart_pct: pct(plainSeen, plain),
    part_px_changed_pct: pct(changedPx, partPx), inner_px_changed_pct: pct(innerChanged, inner), line_dL_median: dl.length ? +dl[dl.length >> 1].toFixed(1) : null };
}

// diagnostic: the part pairs whose same-colour joints are plain and not outlined (most pixels first)
export function missPairs() {
  const V = window.PX2V, S = V.S, L = S.looks, renderer = L.renderer, scene = L.scene, camera = V.camera, parts = S.parts;
  L.setOutlines(false); const off = grab(renderer, scene, camera); L.setOutlines(true); const on = grab(renderer, scene, camera);
  const colour = parts.map((p) => p.mesh.material.color.getHexString());
  const id = idImage(renderer, scene, camera, parts);
  const { w, h } = on, miss = new Map();
  const near = (x, y) => { for (let j = y - 2; j <= y + 2; j++) for (let i = x - 2; i <= x + 2; i++) if (Math.abs(on.L[j * w + i] - off.L[j * w + i]) >= VISIBLE_DL) return true; return false; };
  for (let y = 2; y < h - 2; y++) for (let x = 2; x < w - 2; x++) {
    const i = y * w + x, a = id[i]; if (!a) continue;
    for (const [dx, dy] of [[1, 0], [0, 1]]) {
      const b = id[i + dx + dy * w]; if (!b || b === a || colour[a - 1] !== colour[b - 1]) continue;
      if (Math.abs(off.L[i - 2 * dx - 2 * dy * w] - off.L[i + dx + dy * w + 2 * (dx + dy * w)]) >= VISIBLE_DL || near(x, y)) continue;
      const k = [parts[a - 1].node, parts[b - 1].node].sort().join(" | "); miss.set(k, (miss.get(k) || 0) + 1);
    }
  }
  return [...miss.entries()].sort((p, q) => q[1] - p[1]).slice(0, 14);
}
