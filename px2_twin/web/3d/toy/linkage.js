// TOY-SHELL: the cocking linkage's poses from the lever angle. No DOM, no three.js.
//
// Input: theta, the lever angle in degrees as the toy pack names it (|contract angle|: 7 at the stow stop, 32 at the
// catch, 139.69 at the rear stop on p2_sized). Output: the contract poses of lever, midarm and carriage (frame B,
// axis [0, -1, 0], contract angle = -theta for the lever).
//
// - Straight slots (catch .. rear stop, carriage upright): closed form. Crank tip J = pivot + crank (cos a, sin a),
//   a = -theta; the carriage point q = (xR + qx, zR + qz) is on the slot line at midarm length from J, forward of J:
//   q_x = J_x + sqrt(midarm^2 - (q_z - J_z)^2). It is the inverse of the sims' closure (toy_pack.lever_joint, branch
//   below the slot line), checked against it in test_toy_shell.py.
// - Stow range (stowed .. catch, carriage tilting on the stow arc): the toy pack's `stow` table (stow_kinematics'
//   pose at each rear-pin x), read in reverse by its lever_deg column (monotone, checked when the table is loaded),
//   linear between table points: within the table's T-grid bound, not exact.
//
// The lever manifest (`pack.manifest.lever`) gives pivot, crank, midarm, qx, qz, zR and the four named angles.

const DEG = Math.PI / 180;

export function makeLinkage(lever, stowTable) {
  const [px, pz] = lever.pivot_B;
  const R = lever.crank_mm, L = lever.midarm_mm;
  const qx = lever.qx_mm, qz = lever.qz_mm, zR = lever.zR_mm;
  const lo = lever.stowed_deg, hi = lever.rear_stop_deg, catchDeg = lever.catch_deg;
  // the stow table, ordered by lever angle ascending
  let stow = null;
  if (stowTable) {
    const xs = stowTable.x.values, th = stowTable.columns.lever_deg.values, tilt = stowTable.columns.carriage_tilt_deg.values;
    const idx = xs.map((_, i) => i).sort((a, b) => th[a] - th[b]);
    stow = { x: idx.map((i) => xs[i]), th: idx.map((i) => th[i]), tilt: idx.map((i) => tilt[i]), source: stowTable.columns.lever_deg.source };
    for (let i = 1; i < stow.th.length; i++) {
      if (!(stow.th[i] > stow.th[i - 1])) throw new Error(`linkage: stow table lever_deg not strictly monotone at row ${i}`);
    }
  }

  function stowAt(theta) {
    const T = stow.th;
    let i = 0;
    let j = T.length - 1;
    if (theta <= T[0]) j = 1;
    else if (theta >= T[j]) i = j - 1;
    else {
      while (j - i > 1) {
        const m = (i + j) >> 1;
        if (T[m] <= theta) i = m;
        else j = m;
      }
    }
    const f = (theta - T[i]) / (T[j] - T[i]);
    return { xR: stow.x[i] + f * (stow.x[j] - stow.x[i]), tilt: stow.tilt[i] + f * (stow.tilt[j] - stow.tilt[i]) };
  }

  // theta (deg) -> { theta, J, q, xR, tilt_deg, range, poses: {lever, midarm, carriage} geometry only }
  function place(thetaIn) {
    const theta = Math.min(hi, Math.max(lo, thetaIn));
    const a = -theta * DEG;
    const J = [px + R * Math.cos(a), pz + R * Math.sin(a)];
    let xR, tilt, q, range;
    if (theta >= catchDeg || !stow) {
      const zq = zR + qz;
      const dz = zq - J[1];
      q = [J[0] + Math.sqrt(Math.max(L * L - dz * dz, 0)), zq];
      xR = q[0] - qx;
      tilt = 0;
      range = "straight";
    } else {
      ({ xR, tilt } = stowAt(theta));
      const t = tilt * DEG, c = Math.cos(t), s = Math.sin(t);
      q = [xR + qx * c - qz * s, zR + qx * s + qz * c]; // frames.c_to_b
      range = "stow";
    }
    return {
      theta, J, q, xR, tilt_deg: tilt, range,
      lever: { origin_B: [px, 0, pz], angle_deg: -theta },
      midarm: { origin_B: [J[0], 0, J[1]], angle_deg: Math.atan2(q[1] - J[1], q[0] - J[0]) / DEG },
      carriage: { origin_B: [xR, 0, zR], angle_deg: tilt },
    };
  }

  return { place, lo, hi, catchDeg, pivot: [px, pz], crank: R, midarm: L, grip: lever.grip_radius_mm, stowSource: stow?.source || null };
}
