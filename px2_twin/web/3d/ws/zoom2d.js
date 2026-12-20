// Gabriel 12-20 ("ability to zoom and move in the 2D panels. Same default view as now"): zoom (mouse wheel, pinch)
// and pan (drag) on one 2D panel; double-click or the small reset button gives the default view back.
// The view is one screen-space map on the panel's own drawing: x' = k x + tx, y' = k y + ty (CSS px, panel-local).
// k = 1, tx = ty = 0 is the default view, and the panels then draw exactly as before (their code skips the map).
// Placement only: nothing here touches a value. The wheel never scrolls the page nor reaches the 3D view.
export const ZOOM_MAX = 40;
const WHEEL_STEP = 0.0015; // zoom per wheel delta pixel (exp)

export const zoomed = (z) => !!z && (z.k !== 1 || z.tx !== 0 || z.ty !== 0);

// attach to host (the panel element); target.zv holds the view; onChange() redraws the panel
export function attachZoom(host, target, onChange) {
  target.zv = { k: 1, tx: 0, ty: 0 };
  host.classList.add("ws-zoomable");
  host.style.touchAction = "none";
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "ws-zoom-reset";
  btn.title = "Reset the view (or double-click the panel)";
  btn.setAttribute("aria-label", "Reset the 2D view");
  btn.textContent = "reset view";
  btn.hidden = true;
  host.append(btn);
  const apply = () => { btn.hidden = !zoomed(target.zv); onChange(); };
  const reset = () => { target.zv = { k: 1, tx: 0, ty: 0 }; apply(); };
  const local = (e) => { const r = host.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  // zoom by f about the panel point (x, y); k stays in [1, ZOOM_MAX], back at 1 the view is the default one
  const zoomAt = (f, x, y) => {
    const z = target.zv, k = Math.min(ZOOM_MAX, Math.max(1, z.k * f));
    if (k === 1) { target.zv = { k: 1, tx: 0, ty: 0 }; return; }
    const g = k / z.k;
    target.zv = { k, tx: x - (x - z.tx) * g, ty: y - (y - z.ty) * g };
  };
  host.addEventListener("wheel", (e) => {
    if (e.target === btn) return;
    e.preventDefault();
    e.stopPropagation();
    const d = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaMode === 2 ? e.deltaY * 400 : e.deltaY;
    const [x, y] = local(e);
    zoomAt(Math.exp(-d * WHEEL_STEP), x, y);
    apply();
  }, { passive: false });
  const pts = new Map(); // pointerId -> [x, y]
  let pinch = null; // {d, cx, cy}
  const pinchState = () => {
    const [a, b] = [...pts.values()];
    return { d: Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, cx: (a[0] + b[0]) / 2, cy: (a[1] + b[1]) / 2 };
  };
  host.addEventListener("pointerdown", (e) => {
    if (e.target === btn || (e.pointerType === "mouse" && e.button !== 0)) return;
    if (e.target.closest && e.target.closest("button, a, input, select, label")) return;
    pts.set(e.pointerId, local(e));
    try { host.setPointerCapture(e.pointerId); } catch (_) { /* no capture */ }
    pinch = pts.size === 2 ? pinchState() : null;
    e.stopPropagation();
  });
  host.addEventListener("pointermove", (e) => {
    const prev = pts.get(e.pointerId);
    if (!prev) return;
    const cur = local(e);
    pts.set(e.pointerId, cur);
    if (pts.size >= 2 && pinch) {
      const p = pinchState();
      zoomAt(p.d / pinch.d, pinch.cx, pinch.cy);
      if (target.zv.k > 1) { target.zv.tx += p.cx - pinch.cx; target.zv.ty += p.cy - pinch.cy; }
      pinch = p;
      apply();
    } else if (pts.size === 1) {
      const dx = cur[0] - prev[0], dy = cur[1] - prev[1];
      if (!dx && !dy) return;
      target.zv = { k: target.zv.k, tx: target.zv.tx + dx, ty: target.zv.ty + dy };
      apply();
    }
  });
  const up = (e) => {
    if (!pts.delete(e.pointerId)) return;
    try { host.releasePointerCapture(e.pointerId); } catch (_) { /* released */ }
    pinch = pts.size === 2 ? pinchState() : null;
  };
  host.addEventListener("pointerup", up);
  host.addEventListener("pointercancel", up);
  host.addEventListener("dblclick", (e) => { if (e.target !== btn) { e.preventDefault(); reset(); } });
  btn.addEventListener("click", (e) => { e.stopPropagation(); reset(); });
  btn.addEventListener("pointerdown", (e) => e.stopPropagation());
  return { reset };
}
