// Shared Canvas2D helpers for PX2 Digital Twin panels.

let cachedTheme = null;
if (typeof window !== "undefined" && window.matchMedia) {
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    cachedTheme = null;
  });
}

export function getTheme() {
  if (cachedTheme) return cachedTheme;
  const cs = getComputedStyle(document.documentElement);
  cachedTheme = {
    bg: cs.getPropertyValue("--panel").trim() || "#fff",
    ink: cs.getPropertyValue("--ink").trim() || "#1b2422",
    muted: cs.getPropertyValue("--muted").trim() || "#66706c",
    line: cs.getPropertyValue("--line").trim() || "#d3d8d2",
    accent: cs.getPropertyValue("--accent").trim() || "#1f5fbf",
    good: cs.getPropertyValue("--good").trim() || "#1c8a4a",
    warn: cs.getPropertyValue("--warn").trim() || "#a96a08",
    bad: cs.getPropertyValue("--bad").trim() || "#c02a2a",
  };
  return cachedTheme;
}

export function observeCanvas(canvas, onResize) {
  const applySize = (wCss, hCss) => {
    const dpr = window.devicePixelRatio || 1;
    const w = Math.max(100, Math.floor(wCss));
    const h = Math.max(100, Math.floor(hCss));
    const pw = Math.floor(w * dpr);
    const ph = Math.floor(h * dpr);
    const changed = canvas._cssW !== w || canvas._cssH !== h || canvas._dpr !== dpr || canvas.width !== pw || canvas.height !== ph;
    canvas._cssW = w;
    canvas._cssH = h;
    canvas._dpr = dpr;
    if (canvas.width !== pw || canvas.height !== ph) {
      canvas.width = pw;
      canvas.height = ph;
    }
    return changed;
  };
  const rect = canvas.getBoundingClientRect();
  applySize(rect.width, rect.height);
  if (typeof ResizeObserver !== "undefined") {
    const ro = new ResizeObserver((entries) => {
      for (const entry of entries) {
        if (applySize(entry.contentRect.width, entry.contentRect.height) && onResize) {
          onResize();
        }
      }
    });
    ro.observe(canvas);
  }
}

export function prepCanvas(canvas) {
  let w = canvas._cssW;
  let h = canvas._cssH;
  let dpr = canvas._dpr;
  if (!w || !h || !dpr) {
    dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    w = Math.max(100, Math.floor(rect.width));
    h = Math.max(100, Math.floor(rect.height));
    const pw = Math.floor(w * dpr);
    const ph = Math.floor(h * dpr);
    if (canvas.width !== pw || canvas.height !== ph) {
      canvas.width = pw;
      canvas.height = ph;
    }
  }
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  return { ctx, w, h };
}

export function makeViewport(w, h, xmin, xmax, ymin, ymax, pad = 22) {
  const uw = Math.max(10, w - 2 * pad);
  const uh = Math.max(10, h - 2 * pad);
  const scale = Math.min(uw / (xmax - xmin), uh / (ymax - ymin));
  const cx = (xmin + xmax) * 0.5;
  const cy = (ymin + ymax) * 0.5;
  return {
    scale,
    toX: (x) => w * 0.5 + (x - cx) * scale,
    toY: (y) => h * 0.5 - (y - cy) * scale,
  };
}

export function drawGrid(ctx, vp, w, h, xmin, xmax, ymin, ymax, step, color) {
  ctx.save();
  ctx.strokeStyle = color;
  ctx.lineWidth = 0.6;
  ctx.globalAlpha = 0.45;
  ctx.beginPath();
  for (let x = Math.ceil(xmin / step) * step; x <= xmax; x += step) {
    const sx = vp.toX(x);
    ctx.moveTo(sx, 0);
    ctx.lineTo(sx, h);
  }
  for (let y = Math.ceil(ymin / step) * step; y <= ymax; y += step) {
    const sy = vp.toY(y);
    ctx.moveTo(0, sy);
    ctx.lineTo(w, sy);
  }
  ctx.stroke();
  ctx.restore();
}

export function drawPoly(ctx, vp, pts, { stroke = "#000", fill = null, width = 1.5, close = true } = {}) {
  if (!pts || pts.length === 0) return;
  ctx.beginPath();
  ctx.moveTo(vp.toX(pts[0][0]), vp.toY(pts[0][1]));
  for (let i = 1; i < pts.length; i++) {
    ctx.lineTo(vp.toX(pts[i][0]), vp.toY(pts[i][1]));
  }
  if (close) ctx.closePath();
  if (fill) {
    ctx.fillStyle = fill;
    ctx.fill();
  }
  if (stroke) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = width;
    ctx.stroke();
  }
}

export function drawArrow(ctx, x0, y0, x1, y1, color, width = 2) {
  const dx = x1 - x0;
  const dy = y1 - y0;
  const len = Math.hypot(dx, dy);
  if (len < 3) return;
  const ux = dx / len;
  const uy = dy / len;
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = width;
  ctx.beginPath();
  ctx.moveTo(x0, y0);
  ctx.lineTo(x1, y1);
  ctx.stroke();
  const ah = Math.min(8, len * 0.35);
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x1 - ux * ah - uy * ah * 0.45, y1 - uy * ah + ux * ah * 0.45);
  ctx.lineTo(x1 - ux * ah + uy * ah * 0.45, y1 - uy * ah - ux * ah * 0.45);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

export function rotPt(p, deg) {
  const r = (deg * Math.PI) / 180;
  const c = Math.cos(r);
  const s = Math.sin(r);
  return [p[0] * c - p[1] * s, p[0] * s + p[1] * c];
}
