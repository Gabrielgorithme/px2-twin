// TOY-TRIG (Play mode, Gabriel 12-14): the trigger, live. No DOM, no three.js, no allocation in a step.
//
// A line-by-line port of px2_twin/toy/trigger_model.py (TOY-TRIG-REF): tables_from_pack, look, step (THE_SCHEME,
// docs/twin/TOY_PLAN.md section 0, the pack's `scheme` constant says which step shipped: "halfstep" on p2_sized) and
// simulate_trigger. Same arithmetic in the same order, so the browser reproduces the Python reference to float64
// round-off (T-port 1e-9). Coordinate: the trigger angle phi (rad, + = pull, 0 = the build's rest), w in rad/s; the
// finger's target in rad; torques in N m (+ = pulling).
//
// I phi'' = tau_finger - Qc(phi) -+ Qf(phi), Qc = (T_pull + T_ret) / 2, Qf = (T_pull - T_ret) / 2 from the pack's seg
// tables at the build's latched string force (latch_contact's pull statics, model statics_flat). Friction is the
// step's limit on the speed change (no separate stick test), so the "stays where you leave it" band is not
// programmed: it is where T_ret <= 0 <= T_pull. The finger is an implicit position spring to the pointer's target,
// 0..45 N at the finger radius, pushes only (assumed). Stops (rest 0, overtravel 20.51 deg, or the
// safety's angle while it is on) are clamps with the arriving energy recorded. Past the break (or with nothing latched) the trigger is its spring alone (the sim's
// constant torque), as the reference's `broken` tables.
//
// Beside the step: the latch poses and contact loads at an angle (pack tables `pose`, `seg*`, and part trigger_loads'
// N_ns), and the release replay after the break (TRIG-STOPS' release model, a separate model: nut and sear only).

export const TRIGGER_VERSION = "1.0.0";
export const DEG = Math.PI / 180; // = trigger_model.D2R

// ---------------------------------------------------------------------------------------------- tables
// trigger_model._node_force
function nodeForce(cols, sense, i, F, springN) {
  const ln = cols[`${sense}_ln_mm`].values[i];
  if (ln >= 0.0) return -Infinity;
  if (cols[`${sense}_nst0_N`].values[i] + cols[`${sense}_nst1`].values[i] * F < 0.0) return springN;
  return cols[`${sense}_a_N`].values[i] + cols[`${sense}_b`].values[i] * F;
}

// trigger_model.tables_from_pack (+ tables_from_curves): the model's tables at the build's latched force (or F, one
// of the pack's break forces), up to the break. Also keeps the raw columns for the read-outs (loads, poses).
export function triggerTables(pack, loadsPack = null, F = null) {
  const m = pack.manifest;
  F = F === null ? m.string_force_N : Number(F);
  const springN = m.spring_finger_N;
  const br = m.breaks.find((b) => b.F_N === F);
  if (!br) throw new Error(`trigger pack: no break at ${F} N`);
  const k = m.finger_radius_mm * 1e-3;
  const segs = [];
  for (const sg of m.segments) {
    const tab = pack.tables[sg.table];
    const xsDeg = tab.x.values;
    if (sg.lo_deg > br.sim_break_deg) break;
    const cols = tab.columns;
    const n = xsDeg.length;
    if (n < 2) continue;
    const Qc = new Float64Array(n), Qf = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      let p = nodeForce(cols, "pull", i, F, springN);
      let q = nodeForce(cols, "return", i, F, springN);
      if (!Number.isFinite(p)) p = -1e3; // past the break, never read (the break flag comes first)
      if (!Number.isFinite(q)) q = -1e3;
      const tp = p * k, tr = q * k;
      Qc[i] = 0.5 * (tp + tr);
      const f = 0.5 * (tp - tr);
      Qf[i] = f > 0.0 ? f : 0.0; // np.maximum(., 0.0)
    }
    const x0 = xsDeg[0] * DEG, x1 = xsDeg[n - 1] * DEG;
    const lt = loadsPack ? loadsPack.tables[sg.table] : null;
    segs.push({ lo: sg.lo_deg * DEG, hi: sg.hi_deg * DEG, x0, inv: (n - 1) / (x1 - x0), n, Qc, Qf,
      deg: { x0: xsDeg[0], inv: (n - 1) / (xsDeg[n - 1] - xsDeg[0]), n, cols, loads: lt ? lt.columns : null }, hiDeg: sg.hi_deg });
  }
  const c = m.constants || {};
  const pose = pack.tables.pose;
  const px = pose.x.values;
  return {
    segs, F, I: m.inertia.I_kg_m2, x_break: br.sim_break_deg * DEG, breakDeg: br.sim_break_deg,
    x_over: m.stops.overtravel_deg * DEG, x_safe: m.safety?.available ? m.safety.stop_deg * DEG : null, tau_spring: m.springs.trigger_Nmm * 1e-3, tau_max: m.finger.max_N * k,
    K: c.K_finger_Nm_per_rad ?? 500.0, scheme: c.scheme || "baseline", h: c.dt_s ?? 10e-6, r_m: k, springN,
    pose: { x0: px[0], inv: (px.length - 1) / (px[px.length - 1] - px[0]), n: px.length, cols: pose.columns, error: pose.error },
    roll: m.roll_limit ? { so: m.roll_limit.sear_open_deg, lim: m.roll_limit.trigger_min_deg, brk: m.roll_limit.sear_break_deg, sg: m.roll_limit.open_sign ?? -1.0, src: m.roll_limit.basis } : null,
    m,
  };
}

// ---------------------------------------------------------------------------------------------- the step
// trigger_model.TriggerTables.look into TL (module scratch, no allocation). spring: the trigger spring alone (the
// reference's `broken` tables; Play also uses them with nothing latched).
export const TL = { Qc: 0, Qf: 0 };
export function trigLook(T, x, spring) {
  if (spring) {
    TL.Qc = T.tau_spring;
    TL.Qf = 0.0;
    return TL;
  }
  const segs = T.segs;
  let k = 0;
  const n = segs.length;
  while (k + 1 < n && x >= segs[k].hi) k++;
  const s = segs[k];
  const u = (x - s.x0) * s.inv;
  const m = s.n - 1;
  if (u <= 0.0) {
    TL.Qc = s.Qc[0];
    TL.Qf = s.Qf[0];
    return TL;
  }
  if (u >= m) {
    TL.Qc = s.Qc[m];
    TL.Qf = s.Qf[m];
    return TL;
  }
  const i = Math.trunc(u);
  const a = u - i;
  TL.Qc = s.Qc[i] + a * (s.Qc[i + 1] - s.Qc[i]);
  TL.Qf = s.Qf[i] + a * (s.Qf[i + 1] - s.Qf[i]);
  return TL;
}

// trigger_model.State
export function newTrigState(phi = 0.0) {
  return { phi, w: 0.0, broken: false, safe: false, t: 0.0, W_hand: 0.0, E_fric: 0.0, E_stop: 0.0, E_stored: 0.0, tau: 0.0, latched: true };
}

export function created(T, s) {
  return 0.5 * T.I * s.w * s.w + s.E_stored + s.E_fric + s.E_stop - s.W_hand - (s.W_sear || 0.0);
}

// Gabriel 12-20 ("the sear roller clips the trigger"): after the break the opening sear's roller rolls over the
// trigger. The pack's roll_limit (latch_contact outlines, pure geometry) gives the smallest trigger angle clear of
// the sear at each sear angle (latch_contact frame, deg); null without the table. Linear between its nodes.
export function rollFloorDeg(T, searDeg) {
  const R = T.roll;
  if (!R) return null;
  const so = (searDeg - R.brk) / R.sg;
  const xs = R.so, n = xs.length;
  if (so <= xs[0]) return so < xs[0] - 1e-9 ? null : R.lim[0];
  if (so >= xs[n - 1]) return R.lim[n - 1];
  let i = 0, j = n - 1;
  while (j - i > 1) {
    const k = (i + j) >> 1;
    if (xs[k] <= so) i = k;
    else j = k;
  }
  const f = (so - xs[i]) / (xs[i + 1] - xs[i]);
  return R.lim[i] * (1.0 - f) + R.lim[i + 1] * f;
}

// trigger_model.set_safety: the cross-bolt to Safe or Fire (TOY-SAFE); true when it went
export function setSafety(T, s, on) {
  if (on && (T.x_safe === null || s.phi > T.x_safe)) return false;
  s.safe = on;
  return true;
}

// trigger_model.step: one fixed substep. target: the finger's target (rad) or null (released, K = 0). Events go to
// ev (or nowhere): ["rest", t, v, E_J], ["overtravel", t, v, E_J], ["safe_stop", t, v, E_J] (the safety on), ["break", t, x, v], the reference's fields in order.
// s.latched = false: the spring alone and no break (nothing latched: Play only, the reference has no such case).
// "baseline" (first order) takes two inner steps per substep, "halfstep" (the packs' choice) one: trigger_model.SUBSTEPS.
export const TRIG_SUBSTEPS = { baseline: 2, halfstep: 1 };
export function trigStep(T, s, h, target, scheme = null, ev = null) {
  if (scheme === null) scheme = T.scheme;
  const n = TRIG_SUBSTEPS[scheme];
  for (let i = 0; i < n; i++) trigInnerStep(T, s, h / n, target, scheme, ev);
}
function trigInnerStep(T, s, h, target, scheme, ev) {
  const x = s.phi, v = s.w;
  const xl = scheme === "halfstep" ? x + 0.5 * h * v : x;
  trigLook(T, xl, s.broken || !s.latched);
  const Qc = TL.Qc, Qf = TL.Qf;
  const I = T.I;
  const Q = -Qc;
  let den = 1.0;
  let tau = 0.0;
  let c = 0.0;
  let vFree;
  if (target !== null) {
    const K = T.K;
    c = 2.0 * Math.sqrt(K * I);
    const dd = 1.0 + (h * c) / I + (h * h * K) / I;
    const vTry = (v + (h * (Q + K * (target - x))) / I) / dd;
    tau = K * (target - x - h * vTry) - c * vTry;
    if (tau < 0.0 || tau > T.tau_max) {
      tau = tau < 0.0 ? 0.0 : T.tau_max;
      vFree = v + (h * (Q + tau)) / I;
    } else {
      den = dd;
      vFree = vTry;
    }
  } else vFree = v + (h * Q) / I;
  const j = (h * Qf) / (I * den);
  let vNew;
  if (Math.abs(vFree) <= j) vNew = 0.0;
  else vNew = vFree - (vFree < 0 ? -j : j); // math.copysign(j, v_free), j >= 0
  if (den !== 1.0) tau = T.K * (target - x - h * vNew) - c * vNew;
  let xNew = x + h * (scheme === "halfstep" ? 0.5 * (v + vNew) : vNew);
  const tNew = s.t + h;
  const hi = s.safe ? T.x_safe : T.x_over; // TOY-SAFE: the safety, or the overtravel stop
  if (xNew <= 0.0) {
    if (x > 0.0) {
      const f = x / (x - xNew);
      const dxc = -x;
      const eArr = 0.5 * I * v * v + (Q + tau) * dxc - Qf * Math.abs(dxc);
      if (ev) ev.push(["rest", s.t + h * f, vNew, eArr]);
      s.E_stop += eArr;
    }
    xNew = 0.0;
    vNew = 0.0;
  } else if (xNew >= hi) {
    if (x < hi) {
      const dxc = hi - x;
      const eArr = 0.5 * I * v * v + (Q + tau) * dxc - Qf * Math.abs(dxc);
      if (ev) ev.push([s.safe ? "safe_stop" : "overtravel", tNew, vNew, eArr]);
      s.E_stop += eArr;
    } else if (s.safe && target !== null) tau = Math.min(Math.max(T.K * (target - x), 0.0), T.tau_max); // standing on the safety: the finger spring's static force
    xNew = hi;
    vNew = 0.0;
  }
  const dx = xNew - x;
  s.W_hand += tau * dx;
  s.E_fric += Qf * Math.abs(dx);
  s.E_stored += Qc * dx;
  s.tau = tau;
  if (!s.broken && s.latched && xNew >= T.x_break) {
    s.broken = true;
    if (ev) ev.push(["break", tNew, xNew, vNew]);
  }
  s.phi = xNew;
  s.w = vNew;
  s.t = tNew;
}

// True when a released trigger at rest would not move in the next step (friction holds it, or the conservative torque
// presses it into a stop): the step would change no state but t, so the frame loop may skip it.
export function trigAsleep(T, s) {
  if (s.w !== 0.0) return false;
  trigLook(T, s.phi, s.broken || !s.latched);
  const q = TL.Qc;
  if (Math.abs(q) <= TL.Qf) return true;
  return (s.phi === 0.0 && q > 0.0) || (s.phi === T.x_over && q < 0.0);
}

// trigger_model.simulate_trigger: events [[t_s, target_deg | null], ...] sorted by time; between two targets the
// target ramps linearly; null releases. Returns the final state, the events and the record every `recordEvery` steps
// as [t, phi_deg, w, finger_N] (or none).
export function simulateTrigger(T, events, dt, tEnd = null, x0Deg = 0.0, scheme = null, recordEvery = 0, safe = false) {
  if (scheme === null) scheme = T.scheme;
  const evs = [...events].sort((a, b) => a[0] - b[0]);
  if (tEnd === null) tEnd = evs.length ? evs[evs.length - 1][0] : 0.0;
  const s = newTrigState(x0Deg * DEG);
  if (safe && !setSafety(T, s, true)) throw new Error("the safety cannot go in here");
  const n = Math.round(tEnd / dt);
  const rM = T.tau_max ? T.tau_max / 45.0 : 1.0;
  const out = [];
  const rec = [];
  let k = 0;
  for (let i = 0; i < n; i++) {
    const t = (i + 1) * dt;
    while (k + 1 < evs.length && evs[k + 1][0] <= t) k++;
    let tgt = null;
    if (evs.length && t >= evs[0][0] && evs[k][1] !== null) {
      if (k + 1 < evs.length && evs[k + 1][1] !== null) {
        const [t0, a0] = evs[k], [t1, a1] = evs[k + 1];
        tgt = (a0 + ((a1 - a0) * (t - t0)) / (t1 - t0)) * DEG;
      } else tgt = evs[k][1] * DEG;
    }
    trigStep(T, s, dt, tgt, scheme, out);
    if (recordEvery && (i + 1) % recordEvery === 0) rec.push([s.t, s.phi / DEG, s.w, s.tau / rM]);
  }
  return { state: s, events: out, rec };
}

// ---------------------------------------------------------------------------------------------- read-outs
// linear look-up on a uniform axis, clamped (toy_pack.interp_column)
function lin(x0, inv, n, vals, x) {
  const t = (x - x0) * inv;
  let i = Math.floor(t);
  if (i < 0) i = 0;
  else if (i > n - 2) i = n - 2;
  const f = t - i;
  return vals[i] * (1.0 - f) + vals[i + 1] * f;
}

// The latch at trigger angle phiDeg (pose table: latch_contact _pull_pose, pure geometry): nut, sear, trigger body
// angles (latch_contact's N frame, as the latch pack's poses).
export function trigPose(T, phiDeg) {
  const P = T.pose, c = P.cols;
  return { nut_deg: lin(P.x0, P.inv, P.n, c.nut_deg.values, phiDeg), sear_deg: lin(P.x0, P.inv, P.n, c.sear_deg.values, phiDeg),
    trigger_deg: lin(P.x0, P.inv, P.n, c.trigger_body_deg.values, phiDeg) };
}

// Loads at phiDeg for string force F, friction sense `sense` (pull | return): the finger force that holds the trigger
// there (toy_trigger.table_force: N_st < 0 -> the spring alone, ln >= 0 -> the sear cannot hold: break), N_st, N_ns.
export function trigLoads(T, phiDeg, F, sense = "pull") {
  const segs = T.segs;
  let k = 0;
  while (k + 1 < segs.length && phiDeg >= segs[k].hiDeg) k++;
  const d = segs[k].deg, c = d.cols;
  const lk = (name) => lin(d.x0, d.inv, d.n, c[name].values, phiDeg);
  const ln = lk(`${sense}_ln_mm`);
  const nst = lk(`${sense}_nst0_N`) + lk(`${sense}_nst1`) * F;
  const nns = d.loads ? lin(d.x0, d.inv, d.n, d.loads[`${sense}_nns`].values, phiDeg) * F : null;
  let finger;
  if (ln >= 0.0) finger = -Infinity;
  else if (nst < 0.0) finger = T.springN;
  else finger = lk(`${sense}_a_N`) + lk(`${sense}_b`) * F;
  return { finger_N: finger, N_st: Math.max(nst, 0.0), N_st_raw: nst, N_ns: nns, ln_mm: ln, spring_only: nst < 0.0 };
}

// The contact loads with the trigger still: static friction is anywhere between the two senses, so each contact's bound is
// its larger one. Which sense that is differs per contact and swaps along the travel (TOY-LOADS-MAX).
export function trigLoadsStill(T, phiDeg, F) {
  const p = trigLoads(T, phiDeg, F, "pull"), r = trigLoads(T, phiDeg, F, "return");
  const ns = r.N_ns > p.N_ns ? "return" : "pull", st = r.N_st > p.N_st ? "return" : "pull";
  return { N_ns: ns === "return" ? r.N_ns : p.N_ns, N_st: st === "return" ? r.N_st : p.N_st, sense_ns: ns, sense_st: st };
}

// The release replay (TRIG-STOPS release model driven by the running shot's string: the shot pack's `release`, the
// timeline's own table) at replay time tMs: nut and sear opening angles (deg, + = opening) and the string's x from its
// latched seat (mm). Linear between the recorded rows.
export function replayTables(rr) {
  const rows = rr.rows;
  const n = rows.length;
  const t = new Float64Array(n), nut = new Float64Array(n), sear = new Float64Array(n), sx = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    t[i] = rows[i][0];
    sx[i] = rows[i][1];
    nut[i] = rows[i][2];
    sear[i] = rows[i][3];
  }
  return { t, nut, sear, sx, n, end: t[n - 1], dtMs: rows[1][0] - rows[0][0], label: rr.label, events: rr.events, rr };
}
export function replayAt(R, tMs) {
  if (tMs <= 0) return { nut_open: R.nut[0], sear_open: R.sear[0], string_x: R.sx[0], done: false };
  if (tMs >= R.end) return { nut_open: R.nut[R.n - 1], sear_open: R.sear[R.n - 1], string_x: R.sx[R.n - 1], done: true };
  let i = Math.min(R.n - 2, Math.floor(tMs / R.dtMs));
  while (i > 0 && R.t[i] > tMs) i--;
  while (i < R.n - 2 && R.t[i + 1] <= tMs) i++;
  const f = (tMs - R.t[i]) / (R.t[i + 1] - R.t[i]);
  const L = (a) => a[i] * (1.0 - f) + a[i + 1] * f;
  return { nut_open: L(R.nut), sear_open: L(R.sear), string_x: L(R.sx), done: false };
}

// ---------------------------------------------------------------------------------------------- the core sub-model
// Part state: the reference's state record (phi, w, broken, t, ledger, tau) plus x = phi in degrees and v in deg/s
// (what the frame loop and the strip read), the finger (held, target rad | null, ramp: from/to deg over n substeps)
// and latched (the string on the nut: the pack's tables; otherwise the spring alone). Events from the step go to
// model.ev with the core's step appended.
export function triggerModel(T, { presets = {} } = {}) {
  const model = {
    name: "trigger",
    T,
    ev: [],
    init() {
      const s = newTrigState(0.0);
      return { ...s, latched: false, x: 0, v: 0, held: false, target: null, ramp: null, W_sear: 0.0, pushed: false, floor: null };
    },
    preset(p, name) {
      const ps = presets[name] || {};
      Object.assign(p, newTrigState(0.0), { latched: !!ps.latched, x: 0, v: 0, held: false, target: null, ramp: null, W_sear: 0.0, pushed: false, floor: null });
    },
    input(p, e, step) {
      if (e.kind === "grab") {
        p.held = true;
        p.target = e.value === undefined || e.value === null ? p.phi : e.value * DEG;
        p.ramp = null;
      } else if (e.kind === "target") {
        p.target = e.value * DEG;
        p.ramp = null;
      } else if (e.kind === "ramp") {
        p.ramp = { s0: step, from: e.from, to: e.to, n: Math.max(1, e.n | 0) };
      } else if (e.kind === "release") {
        p.held = false;
        p.ramp = null;
        p.target = null;
      } else if (e.kind === "safe") {
        setSafety(T, p, !!e.on);
      } else if (e.kind === "floor") {
        p.floor = e.value === null || e.value === undefined ? null : e.value; // rad: the sear roller's floor (page, after the break)
      } else if (e.kind === "load") {
        p.latched = !!e.latched; // the string on the nut (pack tables) or not (spring alone); no state is moved
        if (e.rearm) {
          p.broken = false; // TOY-SHOT: the latch caught the string again after a shot (a new latched state)
          // Gabriel 12-20: a released trigger the sear's roller still held back is at rest once the sear is in (the latch is
          // quasi-static: the timeline's after-latch pose has the trigger at 0, it followed the closing sear on its spring)
          if (!p.held && p.phi > 0.0) {
            trigLook(T, p.phi, true);
            p.E_stored -= TL.Qc * p.phi; // the spring's return, booked as W_sear (the closing sear let it go): created() unchanged
            p.W_sear = (p.W_sear || 0.0) - TL.Qc * p.phi;
            p.phi = 0.0;
            p.w = 0.0;
            p.tau = 0.0;
            p.x = 0;
            p.v = 0;
          }
        }
      } else throw new Error(`trigger: unknown event ${e.kind}`);
    },
    advance(core, p, h, step) {
      if (p.held && p.ramp) {
        const k = step - p.ramp.s0 + 1;
        const r = p.ramp;
        p.target = (k >= r.n ? r.to : r.from + ((r.to - r.from) * k) / r.n) * DEG;
        if (k >= r.n) p.ramp = null;
      }
      const n0 = model.ev.length;
      trigStep(T, p, h, p.held ? p.target : null, null, model.ev);
      // the sear's roller (after the break): the trigger is pushed to the floor, past the finger (the finger only
      // pulls, so it goes slack); the push's work is the sear's (W_sear), the trigger spring's share stored
      const fl = (p.broken || !p.latched) && p.floor !== null && p.floor !== undefined ? p.floor : null; // not on the latched tables before the break
      if (fl !== null && p.phi < fl) {
        const dx = fl - p.phi;
        trigLook(T, p.phi, p.broken || !p.latched);
        p.E_stored += TL.Qc * dx;
        p.W_sear = (p.W_sear || 0.0) + TL.Qc * dx;
        p.phi = fl;
        if (p.w < 0.0) p.w = 0.0;
        p.tau = p.held && p.target !== null && p.target > fl ? p.tau : 0.0;
        p.pushed = true;
      } else p.pushed = false;
      for (let i = n0; i < model.ev.length; i++) model.ev[i].push(step);
      if (model.rec) {
        const r = model.rec;
        if (r.n < r.cap) {
          r.tgt[r.n] = p.held && p.target !== null ? p.target : NaN;
          r.phi[r.n] = p.phi;
          r.w[r.n] = p.w;
          r.lat[r.n] = p.latched ? 1 : 0;
          if (r.fl) r.fl[r.n] = fl !== null ? fl : NaN; // the roll floor applied in this substep (NaN: none)
          r.n++;
        }
      }
      p.x = p.phi / DEG;
      p.v = p.w / DEG;
    },
    // no events(): the core would copy the part every substep for it; the break is read from model.ev by the page
    asleep: (p) => {
      if (p.held) return false;
      const fl = (p.broken || !p.latched) && p.floor !== null && p.floor !== undefined ? p.floor : null;
      if (fl === null) return trigAsleep(T, p);
      if (p.phi < fl) return false;
      if (p.phi === fl && p.w === 0.0) {
        trigLook(T, p.phi, true); // at rest on the sear's roller: asleep while its spring presses it there (no hand)
        return TL.Qc >= -TL.Qf;
      }
      return trigAsleep(T, p);
    },
    rec: null, // a recorder for the tests: { cap, n, tgt, phi, w, lat } (Float64Arrays), every substep
  };
  return model;
}
