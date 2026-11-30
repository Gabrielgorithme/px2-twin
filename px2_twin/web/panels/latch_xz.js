import { drawArrow, drawGrid, drawPoly, getTheme, makeViewport, prepCanvas, rotPt } from "/web/panels/canvas_util.js";

export function renderLatchXZ(canvas, result, cyc) {
  const th = getTheme();
  const { ctx, w, h } = prepCanvas(canvas);
  const lc = result.sims.latch_contact;
  const sk = result.sims.stow_kinematics;
  const lf = cyc.latchFrame || lc.frames[0];

  const vp = makeViewport(w, h, -225, -155, -30, 35, 14);
  drawGrid(ctx, vp, w, h, -225, -155, -30, 35, 10, th.line);

  // Transform relative poly (in B) rotated by angle_deg (in N frame CCW +deg is CW -deg in B)
  const placeBody = (pivot, polyRel, degN) =>
    polyRel.map((p) => {
      const r = rotPt(p, -degN);
      return [pivot[0] + r[0], pivot[1] + r[1]];
    });

  // Trigger, sear, nut
  if (lf.trigger_deg !== null) {
    drawPoly(ctx, vp, placeBody(lc.trigger_pivot_B, lc.trigger_poly_rel_B, lf.trigger_deg), {
      stroke: th.muted,
      fill: "rgba(120,130,126,0.18)",
      width: 1.3,
    });
  }
  if (lf.sear_deg !== null) {
    drawPoly(ctx, vp, placeBody(lc.sear_pivot_B, lc.sear_poly_rel_B, lf.sear_deg), {
      stroke: th.warn,
      fill: "rgba(169,106,8,0.18)",
      width: 1.4,
    });
  }
  drawPoly(ctx, vp, placeBody(lc.nut_pivot_B, lc.nut_poly_rel_B, lf.nut_deg), {
    stroke: th.bad,
    fill: "rgba(192,42,42,0.16)",
    width: 1.7,
  });

  // Carriage rendered at true cycle pose (only appears when inside/near latch view)
  const cg = result.design.carriage;
  const rp = cyc.rearPinB;
  const polySrc = lc.slider_poly_C && lc.slider_poly_C.length ? lc.slider_poly_C : sk.plate_local_with_bridge_C;
  if (rp[0] < -120) {
    const cPoly = polySrc.map((p) => {
      const r = rotPt(p, cyc.tiltDeg);
      return [rp[0] + r[0], rp[1] + r[1]];
    });
    drawPoly(ctx, vp, cPoly, { stroke: th.accent, fill: "rgba(31,95,191,0.12)", width: 1.3 });

    const dTilt = cyc.tiltDeg - (lf.carriage_tilt_deg || 0);
    const samePose = Math.abs(rp[0] - lf.rear_pin_B[0]) < 1.2 && Math.abs(dTilt) < 0.5;
    for (const bp of lf.bushings_B) {
      const bPoly = samePose
        ? bp
        : bp.map((pt) => {
            const rel = [pt[0] - lf.rear_pin_B[0], pt[1] - lf.rear_pin_B[1]];
            const r = rotPt(rel, dTilt);
            return [rp[0] + r[0], rp[1] + r[1]];
          });
      drawPoly(ctx, vp, bPoly, { stroke: th.ink, fill: "rgba(31,95,191,0.32)", width: 1.3 });
    }

    const drawPinCircle = (pLocal, fill) => {
      const r = rotPt(pLocal, cyc.tiltDeg);
      ctx.fillStyle = fill;
      ctx.beginPath();
      ctx.arc(vp.toX(rp[0] + r[0]), vp.toY(rp[1] + r[1]), Math.max(2.5, 1.5 * vp.scale), 0, Math.PI * 2);
      ctx.fill();
    };
    drawPinCircle([0, 0], th.ink);
    if (cg.has_closer_rod) {
      drawPinCircle(cg.closer_rod_C, th.accent);
    }
  }

  // String at true cycle pose
  const sb = cyc.stringB;
  ctx.fillStyle = th.good;
  ctx.beginPath();
  ctx.arc(vp.toX(sb[0]), vp.toY(sb[1]), Math.max(3, 1.5 * vp.scale), 0, Math.PI * 2);
  ctx.fill();

  // Live contact force vectors
  const hookF = cyc.drawPt ? cyc.drawPt.hook_N || 0 : 0;
  if (hookF > 5 && sb[0] < -145) {
    const fLen = Math.min(22, hookF * 0.03);
    drawArrow(ctx, vp.toX(sb[0]), vp.toY(sb[1]), vp.toX(sb[0] + fLen), vp.toY(sb[1]), th.bad, 1.8);
  }
  if (lf.N_ns_N > 1 && lf.contact_ns_B && lf.fn_ns_B) {
    const lenNs = Math.min(18, lf.N_ns_N * 0.015);
    drawArrow(
      ctx,
      vp.toX(lf.contact_ns_B[0]),
      vp.toY(lf.contact_ns_B[1]),
      vp.toX(lf.contact_ns_B[0] + lf.fn_ns_B[0] * lenNs),
      vp.toY(lf.contact_ns_B[1] + lf.fn_ns_B[1] * lenNs),
      th.warn,
      1.8
    );
  }
  if (lf.N_st_N > 1 && lf.contact_st_B && lf.fn_st_B) {
    const lenSt = Math.min(18, lf.N_st_N * 0.02);
    drawArrow(
      ctx,
      vp.toX(lf.contact_st_B[0]),
      vp.toY(lf.contact_st_B[1]),
      vp.toX(lf.contact_st_B[0] + lf.fn_st_B[0] * lenSt),
      vp.toY(lf.contact_st_B[1] + lf.fn_st_B[1] * lenSt),
      th.accent,
      1.8
    );
  }

  // Pivot dots (nut, sear, trigger)
  for (const [piv, col] of [
    [lc.nut_pivot_B, th.bad],
    [lc.sear_pivot_B, th.warn],
    [lc.trigger_pivot_B, th.muted],
  ]) {
    ctx.fillStyle = col;
    ctx.beginPath();
    ctx.arc(vp.toX(piv[0]), vp.toY(piv[1]), 3, 0, Math.PI * 2);
    ctx.fill();
  }

  // On-canvas contact force readout so card header stays fixed height
  const forceParts = [];
  if (lf.N_ns_N > 0) forceParts.push(`Nns=${lf.N_ns_N.toFixed(0)}N`);
  if (lf.N_st_N > 0) forceParts.push(`Nst=${lf.N_st_N.toFixed(0)}N`);
  if (lf.F_trigger_N > 0) forceParts.push(`Ftrig=${lf.F_trigger_N.toFixed(1)}N`);
  if (forceParts.length) {
    ctx.save();
    ctx.font = "11px ui-monospace, monospace";
    ctx.fillStyle = th.muted;
    ctx.textBaseline = "top";
    ctx.fillText(forceParts.join("  "), 8, 6);
    ctx.restore();
  }

  document.getElementById("latch-info").textContent =
    `nut=${lf.nut_deg.toFixed(1)}° sear=${(lf.sear_deg ?? 0).toFixed(1)}° trig=${(lf.trigger_deg ?? 0).toFixed(1)}° | ${lf.holder}`;
}
