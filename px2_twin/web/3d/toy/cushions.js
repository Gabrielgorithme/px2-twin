// PLAY-CUSHIONS: the three iglidur cushions (rear pin, front pin, closer rod) placed on Play's carriage pose by the
// timeline's own law, px2_twin/core/cycle_smooth.py cushion_poses (called by cycle_adapters._sm_cushions), ported
// line for line. No DOM, no three.js. Inputs: the served law (GET /api/twin/mechanism_geometry `cushions`, copies of
// the build's carriage pins, stow_kinematics' front arc and closer-rod path) and the carriage pose (rear pin x, z, tilt).
//
// Each oblong slider turns freely on its pin and lies along its slot there: pin centre = the carriage pin (frames
// c_to_b), long axis = the tangent of the path the pin runs on, in the direction of forward travel:
//   rear pin: the straight rear slot (angle 0);
//   front pin: 0, or on stow_kinematics' front arc (within on_arc_mm of its radius, ahead of its centre) the clockwise
//   tangent;
//   closer rod: 0 while the carriage is upright, else the tangent of the closer-rod path at its nearest point
//   (zero-length segments skipped): at a vertex the bisector of its two segments, in between the blend of the
//   segment's two vertex tangents, so a tie between two segments gives one angle.

// cycle_smooth._path_tangent: the direction of path P at fraction t of its segment j (segs: the segments of non-zero
// length, ascending)
function pathTangent(P, segs, j, t) {
  const unit = (i) => {
    const ux = P[i + 1][0] - P[i][0], uz = P[i + 1][1] - P[i][1];
    const n = Math.sqrt(ux * ux + uz * uz);
    return [ux / n, uz / n];
  };
  const bisector = (a, b) => {
    const x = a[0] + b[0], z = a[1] + b[1], n = Math.hypot(x, z);
    return n > 0 ? [x / n, z / n] : b;
  };
  const m = segs.indexOf(j), e = unit(j);
  const a = m > 0 ? bisector(unit(segs[m - 1]), e) : e;
  const b = m + 1 < segs.length ? bisector(e, unit(segs[m + 1])) : e;
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
}

export function cushionPoses(law, rearX, rearZ, tiltDeg) {
  const th = (tiltDeg * Math.PI) / 180;
  const c = Math.cos(th), s = Math.sin(th);
  const toB = (p) => [rearX + p[0] * c - p[1] * s, rearZ + p[0] * s + p[1] * c];
  const front = toB(law.front_c), closer = toB(law.closer_c);
  const dx = front[0] - law.arc_c[0], dz = front[1] - law.arc_c[1];
  const aFront = dx > 0 && Math.abs(Math.hypot(dx, dz) - law.arc_r) <= law.on_arc_mm ? (-Math.atan2(dx, dz) * 180) / Math.PI : 0;
  let aCloser = 0;
  const P = law.closer_path;
  if (Math.abs(tiltDeg) > 1e-9 && P.length >= 2) {
    let best = Infinity, j = -1, tj = 0;
    const segs = [];
    for (let i = 0; i + 1 < P.length; i++) {
      const x0 = P[i][0], z0 = P[i][1], ux = P[i + 1][0] - x0, uz = P[i + 1][1] - z0;
      const L2 = ux * ux + uz * uz;
      if (!(L2 > 0)) continue;
      segs.push(i);
      const t = Math.min(1, Math.max(0, ((closer[0] - x0) * ux + (closer[1] - z0) * uz) / L2));
      const d = Math.hypot(x0 + t * ux - closer[0], z0 + t * uz - closer[1]);
      if (d < best) {
        best = d;
        j = i;
        tj = t;
      }
    }
    if (j >= 0) {
      const [ux, uz] = pathTangent(P, segs, j, tj);
      aCloser = (Math.atan2(uz, ux) * 180) / Math.PI;
    }
  }
  return {
    cushion_rear: [[rearX, rearZ], 0],
    cushion_front: [front, aFront],
    cushion_closer: [closer, aCloser],
  };
}
