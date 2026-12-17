// TOY-SHELL: grabbing the lever with the mouse or a finger (pointer events: mouse, touch and pen alike).
//
// A capture-phase pointerdown on the view's parent tests the hit (the viewer's pickAt on the lever's nodes). On a hit
// it stops the event before OrbitControls and the click-select see it, sets controls.enabled = false and takes pointer
// capture; pointerup / pointercancel restore both. The cursor gives a target lever angle:
//   - the cursor ray meets the lever's motion plane (the XZ plane through the grab point, normal Y); the angle of that
//     point about the pivot, minus the offset measured at the grab, is the target (so the grab point stays under the
//     cursor);
//   - seen edge-on (|ray . Y| < EDGE_ON), the screen-space tangent of the grab point's circle is used instead.
// The target goes to the core as events (grab, one ramp per frame, release): the hand only ever gives a target, it
// never writes the lever's state. What the lever does with the target is core.js `followHand` (here: follows it
// directly), the one function TOY-LEVER swaps for the hand model (leverModel({ hand })).

import * as THREE from "three";

export const EDGE_ON = 0.2; // |cos| between the view ray and the plane normal below which the plane is edge-on
const DEG = 180 / Math.PI;

export function wireGrab({ host, canvas, camera, controls, pickAt, leverNodes, linkage, onGrab, onTarget, onRelease, onHover }) {
  const ray = new THREE.Raycaster();
  const ndc = new THREE.Vector2();
  let drag = null;

  const toNdc = (e) => {
    const r = canvas.getBoundingClientRect();
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    camera.updateMatrixWorld();
    ray.setFromCamera(ndc, camera);
    return ray;
  };
  const isLever = (node) => !!node && leverNodes().includes(node);
  // contract angle (deg) of a point about the pivot in the XZ plane
  const angleOf = (x, z) => Math.atan2(z - linkage.pivot[1], x - linkage.pivot[0]) * DEG;
  const screenOf = (x, y, z) => {
    const v = new THREE.Vector3(x, y, z).project(camera);
    const r = canvas.getBoundingClientRect();
    return [r.left + ((v.x + 1) / 2) * r.width, r.top + ((1 - v.y) / 2) * r.height];
  };

  function onDown(e) {
    if (e.button !== undefined && e.button !== 0) return;
    if (e.target && e.target.closest && e.target.closest(".toy-gauge")) return; // TOY-LEVER: a press on the gauge is not a grab
    const node = pickAt(e.clientX, e.clientY);
    if (!isLever(node)) return;
    const rc = toNdc(e);
    const hits = rc.intersectObjects(leverNodes.meshes(), false);
    if (!hits.length) return;
    e.stopPropagation(); // OrbitControls and the click-select never see this gesture
    e.preventDefault();
    controls.enabled = false;
    try {
      host.setPointerCapture(e.pointerId); // moves outside the view still reach the drag
    } catch (_) { /* a pointer the browser does not track (synthetic events): the drag works without capture */ }
    const P = hits[0].point;
    const theta0 = onGrab(); // the lever angle now (theta, deg)
    const a0 = angleOf(P.x, P.z);
    const edgeOn = Math.abs(rc.ray.direction.y) < EDGE_ON;
    drag = { id: e.pointerId, y: P.y, offset: a0 - -theta0, theta: theta0, last: a0, edgeOn };
    if (edgeOn) {
      // screen tangent: how the grab point moves on screen per degree of lever angle (theta up = contract angle down)
      const r = Math.hypot(P.x - linkage.pivot[0], P.z - linkage.pivot[1]);
      const a1 = (a0 - 1) / DEG;
      const s0 = screenOf(P.x, P.y, P.z);
      const s1 = screenOf(linkage.pivot[0] + r * Math.cos(a1), P.y, linkage.pivot[1] + r * Math.sin(a1));
      drag.s0 = s0;
      drag.t = [s1[0] - s0[0], s1[1] - s0[1]];
      drag.t2 = drag.t[0] * drag.t[0] + drag.t[1] * drag.t[1] || 1;
      drag.mouse0 = [e.clientX, e.clientY];
    }
  }

  function targetFrom(e) {
    if (drag.edgeOn) {
      const dx = e.clientX - drag.mouse0[0], dy = e.clientY - drag.mouse0[1];
      return drag.theta + (dx * drag.t[0] + dy * drag.t[1]) / drag.t2;
    }
    const rc = toNdc(e);
    const dy = rc.ray.direction.y;
    if (Math.abs(dy) < 1e-9) return null;
    const s = (drag.y - rc.ray.origin.y) / dy;
    const x = rc.ray.origin.x + s * rc.ray.direction.x, z = rc.ray.origin.z + s * rc.ray.direction.z;
    let a = angleOf(x, z);
    while (a - drag.last > 180) a -= 360; // unwrap: the hand turns continuously
    while (a - drag.last < -180) a += 360;
    drag.last = a;
    return -(a - drag.offset);
  }

  function onMove(e) {
    if (drag && e.pointerId === drag.id) {
      const t = targetFrom(e);
      if (t !== null) onTarget(Math.min(linkage.hi, Math.max(linkage.lo, t)));
      return;
    }
    if (!e.buttons && onHover) onHover(isLever(pickAt(e.clientX, e.clientY)));
  }

  function onUp(e) {
    if (!drag || e.pointerId !== drag.id) return;
    drag = null;
    try {
      host.releasePointerCapture(e.pointerId);
    } catch (_) { /* already released */ }
    controls.enabled = true;
    onRelease();
  }

  host.addEventListener("pointerdown", onDown, true);
  host.addEventListener("pointermove", onMove);
  host.addEventListener("pointerup", onUp);
  host.addEventListener("pointercancel", onUp);
  return {
    dragging: () => !!drag,
    unwire() {
      host.removeEventListener("pointerdown", onDown, true);
      host.removeEventListener("pointermove", onMove);
      host.removeEventListener("pointerup", onUp);
      host.removeEventListener("pointercancel", onUp);
      if (drag) controls.enabled = true;
      drag = null;
    },
  };
}

// TOY-TRIG: grabbing the trigger. The trigger is small and its whole creep is 3.5 deg (a few pixels at normal zoom), so:
//   - the hit area is enlarged: the trigger's nodes as picked, or anywhere within HIT_PAD_PX of the screen rectangle
//     of their bounding box (computed at the press only);
//   - a precision drag: pointer travel along the screen direction in which the finger pulls the blade (frame B -X at
//     the trigger, projected on screen at the press) maps to the finger's target at `degPerPx` (so that rest to the
//     break spans PRECISION_PX whatever the zoom); seen end-on, the pointer's travel down-right is used instead.
// The pointer gives a target, never the angle. A press the lever took (defaultPrevented) is left alone; the gauge and
// the strip are not grab areas. Orbit is suspended while the trigger is held (controls.enabled = false).
export const HIT_PAD_PX = 24;
export const PRECISION_PX = 150;

export function wireTriggerGrab({ host, canvas, camera, controls, pickAt, triggerNodes, degPerPx, onGrab, onTarget, onRelease, onHover, enabled = () => true }) {
  let drag = null;
  const box = new THREE.Box3();
  const tmp = new THREE.Box3();
  const isTrigger = (node) => !!node && triggerNodes().includes(node);
  const project = (x, y, z) => {
    const v = new THREE.Vector3(x, y, z).project(camera);
    const r = canvas.getBoundingClientRect();
    return [r.left + ((v.x + 1) / 2) * r.width, r.top + ((1 - v.y) / 2) * r.height];
  };
  // the screen rectangle of the trigger's meshes (bounding box corners projected), or null
  function rect() {
    const meshes = triggerNodes.meshes();
    if (!meshes.length) return null;
    box.makeEmpty();
    for (const m of meshes) {
      m.updateWorldMatrix(true, false);
      if (!m.geometry) continue;
      if (!m.geometry.boundingBox) m.geometry.computeBoundingBox();
      tmp.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld);
      box.union(tmp);
    }
    if (box.isEmpty()) return null;
    camera.updateMatrixWorld();
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (let i = 0; i < 8; i++) {
      const p = project(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z);
      x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]);
    }
    const c = box.getCenter(new THREE.Vector3());
    // the pull direction on screen: frame B -X (rearward) at the trigger's centre, unit, px
    const a = project(c.x, c.y, c.z), b = project(c.x - 10, c.y, c.z);
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy);
    const u = L > 2 ? [dx / L, dy / L] : [Math.SQRT1_2, Math.SQRT1_2]; // end-on: down-right
    return { x0, y0, x1, y1, c, u };
  }
  const inRect = (r, x, y) => !!r && x >= r.x0 - HIT_PAD_PX && x <= r.x1 + HIT_PAD_PX && y >= r.y0 - HIT_PAD_PX && y <= r.y1 + HIT_PAD_PX;
  function hit(e) {
    if (!enabled()) return null;
    if (isTrigger(pickAt(e.clientX, e.clientY))) return rect() || { c: null };
    const r = rect();
    return inRect(r, e.clientX, e.clientY) ? r : null;
  }

  function onDown(e) {
    if (e.button !== undefined && e.button !== 0) return;
    if (e.defaultPrevented) return; // the lever took this press
    if (e.target && e.target.closest && e.target.closest(".toy-gauge, .toy-strip")) return;
    const r = hit(e);
    if (!r) return;
    e.stopPropagation();
    e.preventDefault();
    controls.enabled = false;
    try {
      host.setPointerCapture(e.pointerId);
    } catch (_) { /* synthetic pointer: the drag works without capture */ }
    const u = r.u || [Math.SQRT1_2, Math.SQRT1_2];
    const phi0 = onGrab(); // the finger's target at the grab (deg)
    drag = { id: e.pointerId, x0: e.clientX, y0: e.clientY, u, phi0 };
  }
  function onMove(e) {
    if (drag && e.pointerId === drag.id) {
      const d = (e.clientX - drag.x0) * drag.u[0] + (e.clientY - drag.y0) * drag.u[1];
      onTarget(drag.phi0 + d * degPerPx());
      return;
    }
    if (!e.buttons && onHover && enabled() && !e.defaultPrevented) {
      const r = rect();
      if (inRect(r, e.clientX, e.clientY)) onHover(true);
    }
  }
  function onUp(e) {
    if (!drag || e.pointerId !== drag.id) return;
    drag = null;
    try {
      host.releasePointerCapture(e.pointerId);
    } catch (_) { /* already released */ }
    controls.enabled = true;
    onRelease();
  }
  host.addEventListener("pointerdown", onDown, true);
  host.addEventListener("pointermove", onMove);
  host.addEventListener("pointerup", onUp);
  host.addEventListener("pointercancel", onUp);
  return {
    dragging: () => !!drag,
    rect,
    unwire() {
      host.removeEventListener("pointerdown", onDown, true);
      host.removeEventListener("pointermove", onMove);
      host.removeEventListener("pointerup", onUp);
      host.removeEventListener("pointercancel", onUp);
      if (drag) controls.enabled = true;
      drag = null;
    },
  };
}
