import { getTheme, prepCanvas } from "/web/panels/canvas_util.js";

function buildBaseCharts(canvas, result, w, h, dpr, th) {
  const off = canvas._baseCanvas || document.createElement("canvas");
  const pw = Math.floor(w * dpr);
  const ph = Math.floor(h * dpr);
  if (off.width !== pw || off.height !== ph) {
    off.width = pw;
    off.height = ph;
  }
  const ctx = off.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);

  const df = result.sims.draw_force;
  const cs = result.sims.carriage_statics;

  const padL = 42, padR = 42, padT = 18, padB = 24;
  const uw = Math.max(40, w - padL - padR);
  const uh = Math.max(40, h - padT - padB);
  const maxDraw = Math.max(10, df.stroke_mm);
  const toX = (d) => padL + (d / maxDraw) * uw;

  ctx.strokeStyle = th.line;
  ctx.strokeRect(padL, padT, uw, uh);

  const maxF = Math.max(600, df.peak_hook_N * 1.1);
  ctx.strokeStyle = th.accent;
  ctx.lineWidth = 2;
  ctx.beginPath();
  df.points.forEach((p, i) => {
    const x = toX(p.draw_mm);
    const y = padT + uh - (p.hook_N / maxF) * uh;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();

  const maxP = Math.max(70, cs.worst_flank_MPa * 1.15);
  ctx.strokeStyle = th.bad;
  ctx.lineWidth = 1.6;
  ctx.beginPath();
  cs.points.forEach((p, i) => {
    const x = toX(p.draw_mm);
    const y = padT + uh - (Math.max(p.p1_MPa, p.p2_MPa) / maxP) * uh;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();

  ctx.strokeStyle = th.good;
  ctx.lineWidth = 1.6;
  ctx.beginPath();
  cs.points.forEach((p, i) => {
    const x = toX(p.draw_mm);
    const y = padT + uh - ((p.hand_N * 4) / maxF) * uh;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();

  ctx.font = "10.5px sans-serif";
  ctx.fillStyle = th.accent;
  ctx.fillText(`Hook N (max ${df.peak_hook_N.toFixed(0)})`, padL + 6, padT + 12);
  ctx.fillStyle = th.bad;
  ctx.fillText(`Flank MPa (max ${cs.worst_flank_MPa.toFixed(1)})`, padL + 128, padT + 12);
  ctx.fillStyle = th.good;
  ctx.fillText(`Hand N×4 (max ${cs.worst_hand_N.toFixed(0)})`, padL + 260, padT + 12);

  ctx.fillStyle = th.muted;
  ctx.font = "10px monospace";
  ctx.fillText("0 mm", padL, h - 7);
  ctx.fillText(`${maxDraw.toFixed(0)} mm`, w - padR - 36, h - 7);

  canvas._baseCanvas = off;
  canvas._baseResult = result;
  canvas._baseW = w;
  canvas._baseH = h;
  canvas._baseDpr = dpr;
  canvas._baseTheme = th;
}

export function invalidateChartsCache(canvas) {
  if (canvas) canvas._baseResult = null;
}

export function renderCharts(canvas, result, cyc) {
  const th = getTheme();
  const { ctx, w, h } = prepCanvas(canvas);
  const dpr = canvas._dpr || window.devicePixelRatio || 1;
  const df = result.sims.draw_force;

  if (
    !canvas._baseCanvas ||
    canvas._baseResult !== result ||
    canvas._baseW !== w ||
    canvas._baseH !== h ||
    canvas._baseDpr !== dpr ||
    canvas._baseTheme !== th
  ) {
    buildBaseCharts(canvas, result, w, h, dpr, th);
  }

  ctx.drawImage(canvas._baseCanvas, 0, 0, w, h);

  const padL = 42, padR = 42, padT = 18, padB = 24;
  const uw = Math.max(40, w - padL - padR);
  const uh = Math.max(40, h - padT - padB);
  const maxDraw = Math.max(10, df.stroke_mm);
  const toX = (d) => padL + (d / maxDraw) * uw;

  const cx = toX(Math.min(maxDraw, Math.max(0, cyc.drawMm)));
  ctx.save();
  ctx.strokeStyle = th.ink;
  ctx.setLineDash([3, 3]);
  ctx.beginPath();
  ctx.moveTo(cx, padT);
  ctx.lineTo(cx, padT + uh);
  ctx.stroke();
  ctx.restore();
}
