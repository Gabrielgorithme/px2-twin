// TOY-LEVER (Play mode, step 3): the toy packs as typed arrays, and their look-ups. No DOM, no three.js.
//
// Two kinds of table, both uniform with linear interpolation exactly as the pack declares it (index = (x - x0) * inv,
// no search), clamped at the table ends (the stops lie inside the tables, so a clamp is never an extrapolation):
//   - the lever pack (GET /api/twin/toy_pack?part=lever, TOY-LEVER-REF): I, Qc, Qf on the lever angle (rad), hooks and
//     stow, read by the step in lever.js. leverTables() builds the same object as lever_model.Tables in Python, with
//     the potential U summed in the same order (exact integral of the linear Qc table);
//   - the cocking pack (part=cocking, TOY-TAB): every bow quantity on the rear-pin x (mm). cockingTable() flattens
//     each column (scalars and shapes) into one Float64Array; sampleRow() interpolates a whole row into a reusable
//     record (no allocation per call).

// One shape for every lever table set and table (TOY-LATCH, 12-17): the free set here and the latched set of
// latch.js latchedLeverTables are built with these two literals (latch.js repeats them: it imports only lever.js),
// so both have the same hidden classes and leverStep's property reads stay monomorphic after a catch has run the
// latched set through it (two shapes made the held frame test_toy_lever times slower for the rest of the page's life).
export function leverSet(c) {
  return {
    th_catch: c.th_catch, th_stow: c.th_stow, th_rear: c.th_rear, grip_m: c.grip_m, K: c.K, tau_max: c.tau_max,
    scheme: c.scheme, h: c.h, mu: c.mu, t: { hooks: null, stow: null },
  };
}

export function leverTable(x0, inv, n, h, I, Qc, Qf, U) {
  return { x0, inv, n, h, I, Qc, Qf, U };
}

export function leverTables(pack, { inertiaScale = 1, handScale = 1 } = {}) {
  const c = pack.manifest.constants;
  const P = leverSet({
    th_catch: c.catch_rad, th_stow: c.stow_stop_rad, th_rear: c.rear_stop_rad,
    grip_m: c.grip_radius_m, K: c.hand_K_Nm_per_rad * handScale, tau_max: c.hand_limit_N * c.grip_radius_m,
    scheme: c.scheme, h: c.h_s, mu: c.mu,
  });
  for (const name of ["hooks", "stow"]) {
    const tab = pack.tables[name];
    const xs = tab.x.values;
    const cols = tab.columns;
    const n = xs.length;
    const qc = Float64Array.from(cols.Qc_Nm.values);
    const qf = Float64Array.from(cols.Qf_Nm.values);
    const hcell = (xs[n - 1] - xs[0]) / (n - 1);
    const u = new Float64Array(n); // potential of the interpolated Qc, same summation order as lever_model.Tables
    for (let i = 1; i < n; i++) u[i] = u[i - 1] - 0.5 * (qc[i - 1] + qc[i]) * hcell;
    const I = Float64Array.from(cols.I_kgm2.values, (v) => v * inertiaScale);
    P.t[name] = leverTable(xs[0], (n - 1) / (xs[n - 1] - xs[0]), n, hcell, I, qc, qf, u);
  }
  return P;
}

// The cocking pack's table: { x0, inv, n, cols: { name: { off, w, unit, kind, source, basis, provenance } }, data }
// data is row-major (n rows of `width` numbers); a column of shape [k, 2] takes 2k numbers of a row.
export function cockingTable(tab) {
  const xs = tab.x.values;
  const n = xs.length;
  const names = Object.keys(tab.columns);
  const cols = {};
  let width = 0;
  for (const k of names) {
    const c = tab.columns[k];
    const v0 = c.values[0];
    const w = Array.isArray(v0) ? v0.length : 1;
    cols[k] = { off: width, w, unit: c.unit, kind: c.kind, source: c.source, basis: c.basis, provenance: c.provenance };
    width += w;
  }
  const data = new Float64Array(n * width);
  for (const k of names) {
    const { off, w } = cols[k];
    const vals = tab.columns[k].values;
    for (let i = 0; i < n; i++) {
      const v = vals[i];
      if (w === 1) data[i * width + off] = v === null ? NaN : v;
      else for (let j = 0; j < w; j++) data[i * width + off + j] = v[j];
    }
  }
  const error = {};
  for (const [k, e] of Object.entries(tab.error || {})) error[k] = { bound: e.bound, measured: e.measured, unit: e.unit };
  return { x0: xs[0], x1: xs[n - 1], inv: (n - 1) / (xs[n - 1] - xs[0]), n, width, cols, data, error };
}

export function newRow(T) {
  return new Float64Array(T.width);
}

// Interpolate the whole row at x into `out` (Float64Array of T.width). Clamped at the ends.
export function sampleRow(T, x, out) {
  let u = (x - T.x0) * T.inv;
  const n1 = T.n - 1;
  let i;
  let a;
  if (!(u > 0)) {
    i = 0;
    a = 0;
  } else if (u >= n1) {
    i = n1 - 1;
    a = 1;
  } else {
    i = Math.trunc(u);
    a = u - i;
  }
  const b = 1 - a;
  const w = T.width, d = T.data, r0 = i * w, r1 = r0 + w;
  for (let k = 0; k < w; k++) out[k] = d[r0 + k] * b + d[r1 + k] * a;
  return out;
}

export function col(T, row, name) {
  return row[T.cols[name].off];
}
