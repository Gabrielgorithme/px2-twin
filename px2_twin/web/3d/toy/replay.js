// TOY-SHOT (Play mode, Gabriel 12-14): the shot pack's replay, ported line by line from
// px2_twin/twin/toy_shot_pack.py `replay(pack, t)` and `bow_at(pack, beta)` (TOY-SHOT-REF). No DOM, no three.js.
//
// The pack (GET /api/twin/toy_pack?part=shot&bolt_gr=) is the shot sim's own run for one bolt (BAL-03 shot_dynamics,
// then ringdown.py), thinned by measurement: every column is given back at any time t after the break by the rule the
// Python reference states, with the same arithmetic in the same order (T-port, 1e-9 relative, test_toy_shot.py):
// 1. clamp t to [t_first, t_last]; binary search for i with t[i] <= t < t[i+1];
// 2. per column: a knot of the column strictly inside (t[i], t[i+1]) splits the interval (the sim's peak at its exact
//    time, with its rate);
// 3. 'hermite': cubic Hermite with the rate column's values times rate_scale; 'linear'; 'step': the left value (the
//    right one at the right end).
// shotTables() only re-reads the JSON into the same lists (no number changes); replay() fills a reusable record.

export function shotTables(pack) {
  const s = pack.series;
  const cols = [];
  for (const [name, c] of Object.entries(s.columns)) {
    cols.push({
      name,
      v: c.values,
      mode: c.interp,
      rv: c.interp === "hermite" ? s.columns[c.rate].values : null,
      sc: c.interp === "hermite" ? (c.rate_scale ?? 1.0) : 1.0,
      knots: c.knots || [],
    });
  }
  return { T: s.t, n: s.t.length, cols, t0: s.t[0], t1: s.t[s.t.length - 1] };
}

// Every series column at time t (s) after the break, into out (an object; created when not given).
export function replay(R, t, out = {}) {
  const T = R.T;
  const n = R.n;
  if (t <= T[0]) t = T[0];
  if (t >= T[n - 1]) t = T[n - 1];
  let lo = 0, hi = n - 1;
  while (hi - lo > 1) {
    const mid = Math.floor((lo + hi) / 2);
    if (T[mid] <= t) lo = mid;
    else hi = mid;
  }
  const i = lo;
  for (const c of R.cols) {
    const v = c.v;
    const mode = c.mode;
    let t0 = T[i], t1 = T[i + 1], v0 = v[i], v1 = v[i + 1];
    let d0 = 0.0, d1 = 0.0;
    if (mode === "hermite") {
      const rv = c.rv;
      const sc = c.sc;
      d0 = rv[i] * sc;
      d1 = rv[i + 1] * sc;
    }
    for (const k of c.knots) {
      if (t0 < k[0] && k[0] < t1) {
        if (t < k[0]) {
          t1 = k[0]; v1 = k[1]; d1 = k[2];
        } else {
          t0 = k[0]; v0 = k[1]; d0 = k[2];
        }
      }
    }
    const h = t1 - t0;
    let u = h > 0 ? (t - t0) / h : 0.0;
    if (u < 0.0) u = 0.0;
    if (u > 1.0) u = 1.0;
    if (mode === "step") out[c.name] = u >= 1.0 ? v1 : v0;
    else if (mode === "hermite") {
      const u2 = u * u;
      const u3 = u2 * u;
      out[c.name] = (2 * u3 - 3 * u2 + 1) * v0 + (u3 - 2 * u2 + u) * h * d0 + (-2 * u3 + 3 * u2) * v1 + (u3 - u2) * h * d1;
    } else out[c.name] = v0 + (v1 - v0) * u;
  }
  return out;
}

// _lin_uniform: look-up in a uniform table (index = (x - x0) / h, linear; shapes: per number)
function linUniform(tab, col, b, holdBelow = null) {
  const x = tab.columns[col].x || tab.x;
  if (holdBelow !== null && b < holdBelow) b = holdBelow;
  const u = (b - x.x0) / x.h;
  let i = Math.floor(u);
  i = Math.min(Math.max(i, 0), x.n - 1);
  const w = u - i;
  const v = tab.columns[col].values;
  const a0 = v[i], a1 = v[i + 1];
  if (Array.isArray(a0)) {
    if (Array.isArray(a0[0])) return a0.map((r0, j) => r0.map((p, k) => p + w * (a1[j][k] - p)));
    return a0.map((p, k) => p + w * (a1[k] - p));
  }
  return a0 + w * (a1 - a0);
}

// bow_at: shapes and poses at beta, as the timeline sample carries them (limb_xy_B as [[x, y], ...])
// a dry pack has two tables: bow_launch for times t <= its until_s, bow after it (DRYFIRE-RING)
export function bowAt(pack, beta, t = null) {
  const la = pack.bow_launch;
  const bt = la && t !== null && t <= la.until_s ? la : pack.bow;
  const p = bt.poses, s = bt.shapes;
  const out = {};
  for (const k of Object.keys(p.columns)) out[k] = linUniform(p, k, beta);
  for (const k of Object.keys(s.columns)) out[k] = linUniform(s, k, beta, s.held_below_beta);
  const sh = s.columns.limb_xy_B.shape;
  const flat = out.limb_xy_B;
  const L = [];
  for (let j = 0; j < sh[0]; j++) L.push([flat[2 * j], flat[2 * j + 1]]);
  out.limb_xy_B = L;
  out.past_brace_held = beta < s.held_below_beta;
  return out;
}
