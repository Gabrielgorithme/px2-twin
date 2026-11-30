import { drawArrow, drawGrid, drawPoly, getTheme, makeViewport, prepCanvas, rotPt } from "/web/panels/canvas_util.js";

export function renderSideXZ(canvas, result, cyc) {
  const th = getTheme();
  const { ctx, w, h } = prepCanvas(canvas);
  const cg = result.design.carriage;
  const lv = result.design.lever;
  const sk = result.sims.stow_kinematics;
  const ps = result.design.plates_sliders;

  const vp = makeViewport(w, h, -250, 30, -95, 45, 16);
  drawGrid(ctx, vp, w, h, -250, 30, -95, 45, 25, th.line);

  // Stow ceiling z = zmax (23 mm) & string line z = zs (25.5 mm)
  ctx.save();
  ctx.strokeStyle = th.bad;
  ctx.setLineDash([5, 4]);
  ctx.beginPath();
  ctx.moveTo(vp.toX(-245), vp.toY(result.design.stow.zmax_mm));
  ctx.lineTo(vp.toX(25), vp.toY(result.design.stow.zmax_mm));
  ctx.stroke();
  ctx.strokeStyle = th.good;
  ctx.setLineDash([3, 3]);
  ctx.beginPath();
  ctx.moveTo(vp.toX(-200), vp.toY(cg.zs));
  ctx.lineTo(vp.toX(-20), vp.toY(cg.zs));
  ctx.stroke();
  ctx.restore();

  // Rear & front slots
  const hw = ps.slot_width_mm / 2;
  ctx.strokeStyle = th.muted;
  ctx.lineWidth = 1.2;
  // Rear slot straight
  ctx.strokeRect(
    vp.toX(cg.rear_stop_x_B - 1.5),
    vp.toY(cg.zR + hw),
    (sk.stowed_rear_pin_x_B - cg.rear_stop_x_B + 3.0) * vp.scale,
    ps.slot_width_mm * vp.scale
  );
  // Front slot straight + arc centerline
  const xc = sk.catch_rear_pin_x_B + cg.dx;
  ctx.beginPath();
  ctx.moveTo(vp.toX(cg.rear_stop_x_B + cg.dx), vp.toY(cg.zF));
  ctx.lineTo(vp.toX(xc), vp.toY(cg.zF));
  for (const s of sk.samples) ctx.lineTo(vp.toX(s.front_pin_x_B), vp.toY(s.front_pin_z_B));
  ctx.stroke();

  // Closer rod stow branch
  if (cg.has_closer_rod) {
    ctx.strokeStyle = th.warn;
    ctx.setLineDash([3, 2]);
    ctx.beginPath();
    ctx.moveTo(vp.toX(cg.rear_stop_x_B + cg.closer_rod_C[0]), vp.toY(cg.zR + cg.closer_rod_C[1]));
    for (const s of sk.samples) ctx.lineTo(vp.toX(s.closer_rod_x_B), vp.toY(s.closer_rod_z_B));
    ctx.stroke();
    ctx.setLineDash([]);
  }

  // Carriage plate polygon placed at (rearPinB, tiltDeg)
  const rp = cyc.rearPinB;
  const tilt = cyc.tiltDeg;
  const placedPlate = sk.plate_local_with_bridge_C.map((p) => {
    const r = rotPt(p, tilt);
    return [rp[0] + r[0], rp[1] + r[1]];
  });
  drawPoly(ctx, vp, placedPlate, {
    stroke: th.accent,
    fill: "rgba(31, 95, 191, 0.16)",
    width: 1.6,
  });

  // Pins: rear, front, closer
  const drawPin = (pLocal, color, rad = 1.5) => {
    const r = rotPt(pLocal, tilt);
    const wx = rp[0] + r[0];
    const wy = rp[1] + r[1];
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(vp.toX(wx), vp.toY(wy), Math.max(2.5, rad * vp.scale), 0, Math.PI * 2);
    ctx.fill();
    return [wx, wy];
  };
  drawPin([0, 0], th.ink);
  drawPin([cg.dx, cg.zF - cg.zR], th.accent);
  if (cg.has_closer_rod) drawPin(cg.closer_rod_C, th.warn);

  // Lever & midarm
  const P = lv.pivot_B;
  const J = cyc.leverJointB;
  const dxJ = J[0] - P[0];
  const dzJ = J[1] - P[1];
  const jLen = Math.hypot(dxJ, dzJ) || 1;
  const grip = [P[0] + (dxJ / jLen) * lv.grip_radius_mm, P[1] + (dzJ / jLen) * lv.grip_radius_mm];

  ctx.strokeStyle = th.ink;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(vp.toX(P[0]), vp.toY(P[1]));
  ctx.lineTo(vp.toX(grip[0]), vp.toY(grip[1]));
  ctx.stroke();

  ctx.strokeStyle = th.good;
  ctx.lineWidth = 2.2;
  ctx.beginPath();
  ctx.moveTo(vp.toX(J[0]), vp.toY(J[1]));
  ctx.lineTo(vp.toX(rp[0]), vp.toY(rp[1]));
  ctx.stroke();

  // String circle
  ctx.fillStyle = th.good;
  ctx.beginPath();
  ctx.arc(vp.toX(cyc.stringB[0]), vp.toY(cyc.stringB[1]), Math.max(2.5, 1.5 * vp.scale), 0, Math.PI * 2);
  ctx.fill();

  // Force arrow on hook if drawing
  if (cyc.drawMm > 1 && cyc.carriagePt) {
    const fScale = 0.04;
    drawArrow(
      ctx,
      vp.toX(cyc.stringB[0]),
      vp.toY(cyc.stringB[1]),
      vp.toX(cyc.stringB[0] + cyc.carriagePt.F_N * fScale),
      vp.toY(cyc.stringB[1]),
      th.bad,
      1.8
    );
  }

  document.getElementById("xz-info").textContent =
    `xR=${rp[0].toFixed(1)} tilt=${tilt.toFixed(1)}° w_arc=+${sk.exact_front_arc_widening_mm.toFixed(3)}mm`;
}
