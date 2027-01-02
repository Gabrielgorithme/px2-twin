// TOY-HANDLE (Play mode, Gabriel 2027-01-02): the folding handle grabbed by its grip and folded with the mouse or a finger.
//
// The motion is the page's own display rule (twin/fold_rule_<mesh>.json, checks/handle_fold.py): five parts on one
// table, here read by the fold f (deg of that table: 0 = down, FOLDED = folded, the key slides in the first and last 4).
// Untouched, the cocking arm's swing drives the table exactly as before. Once grabbed, f is the hand's, held off the arm:
//   - stopAt(w): the fold a dragged handle cannot be opened past with the arm out, so that it keeps 2 mm or more to the
//     arm (handle_fold.py MARGIN; measured on the drawn meshes, test_toy_handle.py);
//   - pushAt(w): where a handle left down is folded out of the way by the arm: the rule's own pace, started later. It is
//     never under stopAt and starts from 0, so nothing jumps.
// w is the arm's swing past the angle where the untouched handle starts to fold (deg; below 0: the arm is home).
// Display only: no force, no friction, no hand feel, no number. State lives here and goes with Play.

import * as THREE from "three";
import { padSearch } from "./input.js";

export const FOLDED = 50; // deg, the table's length (handle_fold.py END - START)
export const PUSH_FROM = 60; // the arm is still 4 mm off a handle that is down
const STOP = [[PUSH_FROM, 0], [69, 7], [121, 24.2]]; // [w, f], linear between
const KEY = 4; // the grip stands still while the key slides (KEY_SHARE x FOLDED)
const DRAG_RATE = 400, SETTLE_RATE = 100; // deg/s the drawn fold follows the hand, and goes to its end when let go
const CLICK_PX = 3; // less travel than this is a click: nothing changes
const STAY_PX = 10; // the cost (px, for the whole path) that keeps the drag on its own branch where the path passes near itself
const AT_END = 0.004; // share of the grip's path that counts as its end
const MAX_FRAME_S = 0.1;

const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const along = (f) => { // how far along its path the grip is at fold f (0 to 1: the rule's own pace)
  const s = clamp((f - KEY) / (FOLDED - 2 * KEY), 0, 1);
  return s * s * (3 - 2 * s);
};
export const ruleAt = (w) => clamp(w, 0, FOLDED);
export const pushAt = (w) => clamp(w - PUSH_FROM, 0, FOLDED);
export function stopAt(w) {
  if (w <= STOP[0][0]) return 0;
  for (let k = 1; k < STOP.length; k++) {
    const [a, fa] = STOP[k - 1], [b, fb] = STOP[k];
    if (w <= b || k === STOP.length - 1) return Math.min(FOLDED, fa + ((fb - fa) * (w - a)) / (b - a));
  }
  return FOLDED;
}

// armDeg(): the arm's contract angle now (deg, as the rule's table). onChange(): the handle is the hand's, or the rule's again
export function makeHandle({ anim, rule, host, canvas, camera, controls, pickAt, armDeg, onGrab = () => {}, onHover = () => {}, onChange = () => {} }) {
  const bodies = rule ? Object.values(anim.rules) : [];
  const grip = rule ? anim.rules["Handle grip"] : null;
  if (!grip) return null;
  const from = rule.down_from_lever_deg;
  const wOf = (a) => from - a;
  const isGrip = (node) => !!node && grip.nodes.some((p) => p.node === node);

  let hand = null; // the fold the hand gave it (deg), null: untouched, the arm's swing places it
  let goal = null; // the end it settles at after it was let go
  let drag = null; // { id, target, moved, was, off, path, x0, y0 }

  const drawn = (w) => (hand === null ? ruleAt(w) : Math.max(hand, drag || goal === FOLDED ? stopAt(w) : pushAt(w)));
  const over = (a) => (hand === null || typeof a !== "number" ? a : from - drawn(wOf(a)));
  for (const d of bodies) {
    d.over = over;
    d.overNote = "In Play you can fold it by its grip: no force and no hand feel is simulated.";
  }
  const set = (h) => {
    const was = hand === null;
    hand = h;
    if (was !== (h === null)) onChange();
  };

  function take(id) {
    const f = drawn(wOf(armDeg()));
    drag = { id, target: null, moved: false, was: { hand, goal } };
    goal = null;
    set(f);
    return f;
  }
  function letGo() {
    const d = drag;
    if (!d) return;
    const w = wOf(armDeg());
    if (!d.moved) {
      drag = null;
      goal = d.was.goal;
      set(d.was.hand);
      return;
    }
    const f = Math.max(d.target, stopAt(w)); // where the hand last was, also when no frame ran since
    drag = null;
    goal = f < FOLDED / 2 && pushAt(w) === 0 ? 0 : FOLDED;
  }

  // one frame of dt seconds
  function step(dt) {
    if (hand === null) return;
    const w = wOf(armDeg()), h = clamp(dt, 0, MAX_FRAME_S);
    const to = drag ? drag.target : goal;
    if (to !== null) {
      const most = (drag ? DRAG_RATE : SETTLE_RATE) * h;
      hand += clamp(to - hand, -most, most);
    }
    if (drag || goal === FOLDED) hand = Math.max(hand, stopAt(w));
    if (!drag && goal !== null && hand === goal) goal = null;
    if (!drag && goal === null && hand === 0 && w <= 0) set(null); // down with the arm home: as if never touched
  }

  // ---------------------------------------------------------------- the pointer
  const v = new THREE.Vector3();
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  const screen = (p, r) => {
    v.copy(p).project(camera);
    return [r.left + ((v.x + 1) / 2) * r.width, r.top + ((1 - v.y) / 2) * r.height];
  };
  function cast(x, y) {
    const r = canvas.getBoundingClientRect();
    ndc.set(((x - r.left) / r.width) * 2 - 1, -((y - r.top) / r.height) * 2 + 1);
    camera.updateMatrixWorld();
    ray.setFromCamera(ndc, camera);
    return ray;
  }
  // the grip's point a press at (x, y) takes: on its pixels, or within the 44 px touch target around them (input.js)
  function hit(x, y) {
    const meshes = grip.nodes.map((p) => p.mesh).filter((m) => m.visible);
    if (!meshes.length) return null;
    if (isGrip(pickAt(x, y))) return cast(x, y).intersectObjects(meshes, false)[0]?.point ?? null;
    return padSearch(x, y, (px, py) => {
      const q = cast(px, py).intersectObjects(meshes, false)[0];
      return q && isGrip(pickAt(px, py)) ? q.point : null; // not a grip hidden behind another part
    });
  }
  // the fold whose grabbed point is nearest the pointer on screen
  function foldAt(x, y) {
    camera.updateMatrixWorld();
    const r = canvas.getBoundingClientRect(), P = drag.path, n = P.length - 1;
    const px = x - drag.off[0], py = y - drag.off[1];
    const at = along(drag.target ?? hand);
    let best = Infinity, f = null, a = screen(P[0], r);
    for (let k = 0; k < n; k++) {
      const b = screen(P[k + 1], r), dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy;
      const t = L > 1e-9 ? clamp(((px - a[0]) * dx + (py - a[1]) * dy) / L, 0, 1) : 0;
      const ex = a[0] + t * dx - px, ey = a[1] + t * dy - py, s = (along(((k + t) / n) * FOLDED) - at) * STAY_PX;
      const c = ex * ex + ey * ey + s * s;
      if (c < best) {
        best = c;
        f = ((k + t) / n) * FOLDED;
      }
      a = b;
    }
    if (f === null) return null;
    return along(f) < AT_END ? 0 : along(f) > 1 - AT_END ? FOLDED : f; // the grip is at its end: so is the key
  }

  function onDown(e) {
    if (e.button !== undefined && e.button !== 0) return;
    if (e.defaultPrevented || drag) return; // the lever or the trigger took this press
    if (e.target && e.target.closest && e.target.closest(".toy-gauge, .toy-strip")) return;
    const p = hit(e.clientX, e.clientY);
    if (!p) return;
    e.stopPropagation(); // OrbitControls and the click-select never see this gesture
    e.preventDefault();
    controls.enabled = false;
    try {
      host.setPointerCapture(e.pointerId);
    } catch (_) { /* synthetic pointer: the drag works without capture */ }
    onGrab();
    const f0 = take(e.pointerId);
    const back = anim.ruleMatrix(grip, from - f0).invert(), P0 = p.clone().applyMatrix4(back);
    const s0 = screen(p, canvas.getBoundingClientRect());
    drag.path = Array.from({ length: 2 * FOLDED + 1 }, (_, k) => P0.clone().applyMatrix4(anim.ruleMatrix(grip, from - k / 2)));
    Object.assign(drag, { off: [e.clientX - s0[0], e.clientY - s0[1]], x0: e.clientX, y0: e.clientY });
    onHover("grabbing");
  }
  function onMove(e) {
    if (!drag || e.pointerId !== drag.id) return;
    if (!drag.moved && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) < CLICK_PX) return;
    const f = foldAt(e.clientX, e.clientY);
    if (!Number.isFinite(f)) return;
    drag.moved = true;
    drag.target = f;
  }
  function onUp(e) {
    if (!drag || e.pointerId !== drag.id) return;
    const id = drag.id;
    letGo();
    try {
      host.releasePointerCapture(id);
    } catch (_) { /* already released */ }
    controls.enabled = true;
    onHover(false);
  }
  host.addEventListener("pointerdown", onDown, true);
  host.addEventListener("pointermove", onMove);
  host.addEventListener("pointerup", onUp);
  host.addEventListener("pointercancel", onUp);

  const cancel = () => {
    if (drag) onUp({ pointerId: drag.id });
  };
  return {
    step,
    isGrip,
    cancel,
    hit, // the point of the grip a press at (x, y) takes, or null
    dragging: () => !!drag,
    touched: () => hand !== null,
    fold: () => drawn(wOf(armDeg())),
    sig: () => (hand === null ? "-" : `${hand}|${goal}|${!!drag}`),
    state: () => ({ hand, goal, dragging: !!drag, fold: drawn(wOf(armDeg())) }),
    reset() {
      cancel();
      goal = null;
      set(null);
    },
    // a saved session: null (untouched), or the end it is at or going to
    save: () => (hand === null ? null : (goal ?? drawn(wOf(armDeg()))) < FOLDED / 2 ? "down" : "folded"),
    load(s) {
      cancel();
      goal = null;
      set(s === "folded" ? FOLDED : s === "down" ? 0 : null);
    },
    // the hand at fold f without a pointer (tests); null lets go
    hold(f) {
      if (f === null) return letGo();
      if (!drag) take("api");
      drag.moved = true;
      drag.target = hand = clamp(f, 0, FOLDED);
    },
    unwire() {
      cancel();
      host.removeEventListener("pointerdown", onDown, true);
      host.removeEventListener("pointermove", onMove);
      host.removeEventListener("pointerup", onUp);
      host.removeEventListener("pointercancel", onUp);
      for (const d of bodies) delete d.over, delete d.overNote; // the timeline has the rule as it was
    },
  };
}
