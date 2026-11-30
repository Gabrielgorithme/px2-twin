import { drawGrid, drawPoly, getTheme, makeViewport, prepCanvas, rotPt } from "/web/panels/canvas_util.js";

function closestIdx(pts, target) {
  let best = 0;
  let bestD = Infinity;
  for (let i = 0; i < pts.length; i++) {
    const d = Math.hypot(pts[i][0] - target[0], pts[i][1] - target[1]);
    if (d < bestD) {
      bestD = d;
      best = i;
    }
  }
  return best;
}

export function renderTopXY(canvas, result, cyc) {
  const th = getTheme();
  const { ctx, w, h } = prepCanvas(canvas);
  const df = result.sims.draw_force;
  const pt = cyc.drawPt || df.brace;
  const post = result.design.limbs_strings.secondary_post_B;

  const vp = makeViewport(w, h, -320, 20, -155, 155, 16);
  drawGrid(ctx, vp, w, h, -320, 20, -155, 155, 50, th.line);

  // Centerline
  ctx.strokeStyle = th.line;
  ctx.setLineDash([4, 4]);
  ctx.beginPath();
  ctx.moveTo(vp.toX(-320), vp.toY(0));
  ctx.lineTo(vp.toX(20), vp.toY(0));
  ctx.stroke();
  ctx.setLineDash([]);

  const ax = pt.axle_xy;
  const phi = pt.phi_deg;
  const toWorld = (p) => {
    const r = rotPt(p, phi);
    return [ax[0] + r[0], ax[1] + r[1]];
  };

  const ptg = pt.primary_tangent_xy;
  const stg = pt.secondary_tangent_xy;

  // Both sides (+Y and -Y mirror)
  for (const sgn of [1, -1]) {
    const limbPts = pt.limb_xy.map(([x, y]) => [x, sgn * y]);
    drawPoly(ctx, vp, limbPts, { stroke: th.accent, width: 3.2, close: false });

    const p1w = df.cam_primary_local_xy.map((p) => {
      const q = toWorld(p);
      return [q[0], sgn * q[1]];
    });
    const p2w = df.cam_secondary_local_xy.map((p) => {
      const q = toWorld(p);
      return [q[0], sgn * q[1]];
    });
    drawPoly(ctx, vp, p1w, { stroke: th.ink, width: 1.4, close: false });
    drawPoly(ctx, vp, p2w, { stroke: th.muted, width: 1.2, close: false });

    // Wrapped primary string along cam groove (from fixed point to tangent)
    const idx1 = closestIdx(p1w, [ptg[0], sgn * ptg[1]]);
    const wrap1 = p1w.slice(0, idx1 + 1).concat([[ptg[0], sgn * ptg[1]]]);
    drawPoly(ctx, vp, wrap1, { stroke: th.good, width: 2.2, close: false });

    // Wrapped secondary cable along cam groove + free span to post
    const idx2 = closestIdx(p2w, [stg[0], sgn * stg[1]]);
    const wrap2 = p2w.slice(0, idx2 + 1).concat([[stg[0], sgn * stg[1]]]);
    drawPoly(ctx, vp, wrap2, { stroke: th.warn, width: 1.8, close: false });

    ctx.strokeStyle = th.warn;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(vp.toX(stg[0]), vp.toY(sgn * stg[1]));
    ctx.lineTo(vp.toX(post[0]), vp.toY(sgn * post[1]));
    ctx.stroke();

    // Axle dot & post circle
    ctx.fillStyle = th.ink;
    ctx.beginPath();
    ctx.arc(vp.toX(ax[0]), vp.toY(sgn * ax[1]), 3, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = th.warn;
    ctx.beginPath();
    ctx.arc(vp.toX(post[0]), vp.toY(sgn * post[1]), 3, 0, Math.PI * 2);
    ctx.fill();
  }

  // Primary string free spans across hook pin / brace
  const sx = cyc.stringB[0];
  ctx.strokeStyle = th.good;
  ctx.lineWidth = 2.0;
  ctx.beginPath();
  if (cyc.drawMm < 0.25) {
    ctx.moveTo(vp.toX(ptg[0]), vp.toY(ptg[1]));
    ctx.lineTo(vp.toX(ptg[0]), vp.toY(-ptg[1]));
  } else {
    ctx.moveTo(vp.toX(ptg[0]), vp.toY(ptg[1]));
    ctx.lineTo(vp.toX(sx + 1.5), vp.toY(5.352));
    ctx.lineTo(vp.toX(sx + 1.5), vp.toY(-5.352));
    ctx.lineTo(vp.toX(ptg[0]), vp.toY(-ptg[1]));
  }
  ctx.stroke();

  document.getElementById("xy-info").textContent =
    `F=${(pt.hook_N ?? 0).toFixed(0)}N Tp=${pt.Tp_N.toFixed(0)}N Ts=${pt.Ts_N.toFixed(0)}N ε=${pt.strain_pct.toFixed(2)}%`;
}
