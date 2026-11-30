import { getTheme, prepCanvas } from "/web/panels/canvas_util.js";

export function renderBeamY(canvas, result) {
  const th = getTheme();
  const { ctx, w, h } = prepCanvas(canvas);
  const sb = result.sims.slider_beam;
  const lim = result.design.limits.w300_static_limit_MPa;

  const padL = 42, padR = 14, padT = 20, padB = 26;
  const uw = Math.max(40, w - padL - padR);
  const uh = Math.max(40, h - padT - padB);
  const yMin = -15, yMax = 15;
  const toX = (y) => padL + ((y - yMin) / (yMax - yMin)) * uw;

  // Baseline y=0 vertical line
  ctx.strokeStyle = th.line;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(toX(0), padT);
  ctx.lineTo(toX(0), h - padB);
  ctx.stroke();

  // Plot flank peak pressure bars for D1 (upper half) and D2 (lower half)
  const maxP = Math.max(lim * 1.15, sb.worst_flank_peak_MPa * 1.1, 70);
  const drawHalf = (dowelRes, topY, bandH, color, label) => {
    const base = topY + bandH;
    // 60 MPa limit line
    const limY = base - (lim / maxP) * bandH;
    ctx.save();
    ctx.strokeStyle = th.bad;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.moveTo(padL, limY);
    ctx.lineTo(w - padR, limY);
    ctx.stroke();
    ctx.restore();

    for (const fl of dowelRes.flanks) {
      const x0 = toX(fl.flank_y_range[0]);
      const x1 = toX(fl.flank_y_range[1]);
      const barH = (fl.p_peak_MPa / maxP) * bandH;
      ctx.fillStyle = fl.p_peak_MPa > lim ? th.bad : color;
      ctx.globalAlpha = 0.72;
      ctx.fillRect(x0, base - barH, Math.max(2, x1 - x0), barH);
      ctx.globalAlpha = 1.0;
      ctx.strokeStyle = th.ink;
      ctx.lineWidth = 0.8;
      ctx.strokeRect(x0, base - barH, Math.max(2, x1 - x0), barH);
    }

    ctx.fillStyle = th.ink;
    ctx.font = "11px sans-serif";
    ctx.fillText(`${label}: peak ${Math.max(...dowelRes.flanks.map((f) => f.p_peak_MPa)).toFixed(1)} MPa, bend ${dowelRes.sigma_bend_MPa.toFixed(0)} MPa`, padL + 4, topY + 11);
  };

  const halfH = (uh - 18) / 2;
  drawHalf(sb.D1, padT, halfH, th.accent, "D1 (Front)");
  drawHalf(sb.D2, padT + halfH + 18, halfH, th.good, "D2 (Rear)");

  // X ticks
  ctx.fillStyle = th.muted;
  ctx.font = "10px monospace";
  for (const yv of [-12, -7.5, -3.5, 0, 3.5, 7.5, 12]) {
    ctx.fillText(String(yv), toX(yv) - 8, h - 8);
  }

  document.getElementById("beam-info").textContent =
    `peak=${sb.worst_flank_peak_MPa.toFixed(1)} MPa | bend=${sb.worst_bend_MPa.toFixed(0)} MPa | overlap=${sb.midarm_slider_overlap_mm.toFixed(2)}mm`;
}
