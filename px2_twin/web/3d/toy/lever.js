// TOY-LEVER (Play mode, step 3): the cocking lever, live. No DOM, no three.js, no allocation in a step.
//
// A line-by-line port of px2_twin/sims/toy_dynamics/lever_model.py (TOY-LEVER-REF): lookup, potential, inertiaAt,
// newState, leverStep (THE_SCHEME, docs/twin/TOY_PLAN.md section 0), ledgerResidual and simulateLever. Same
// arithmetic in the same order, so the browser reproduces the Python reference to float64 round-off (T-port 1e-9;
// in practice bit for bit). Coordinate: the lever angle theta (rad), + towards the rear stop; w in rad/s; the hand's
// target in rad; torques in N m (+ = pulling). The pack's `scheme` constant says which step shipped.
//
// The hand only ever applies a torque (an implicit spring-damper towards its target, limited to +-150 N at the grip):
// it never writes theta or w. Released means K = 0. Stops are clamps (theta at the stop, w = 0, arriving energy
// recorded); the stop itself is not modelled.
//
// Events (stops, catch, pick-up) go to the array `ev` given to leverStep (or nowhere when it is null), as arrays
// [kind, t, ...] in the order and with the fields of the Python reference.

function tab(P, x) {
  return x >= P.th_catch ? P.t.hooks : P.t.stow;
}

// One index computation: writes the cell index and fraction into LK (module scratch, no allocation).
const LK = { i: 0, a: 0 };
function look(T, x) {
  const u = (x - T.x0) * T.inv;
  const n1 = T.n - 1;
  if (u <= 0.0) {
    LK.i = 0;
    LK.a = 0.0;
  } else if (u >= n1) {
    LK.i = n1 - 1;
    LK.a = 1.0;
  } else {
    const i = Math.trunc(u);
    LK.i = i;
    LK.a = u - i;
  }
}

// I, I', Qc, Qf at x into LU (module scratch). I' is the slope of the I table in the cell.
export const LU = { I: 0, dI: 0, Qc: 0, Qf: 0 };
export function lookup(P, x) {
  const T = tab(P, x);
  look(T, x);
  const i = LK.i, a = LK.a;
  const b = 1.0 - a;
  const i0 = T.I[i], i1 = T.I[i + 1];
  LU.I = i0 * b + i1 * a;
  LU.dI = (i1 - i0) * T.inv;
  LU.Qc = T.Qc[i] * b + T.Qc[i + 1] * a;
  LU.Qf = T.Qf[i] * b + T.Qf[i + 1] * a;
  return LU;
}

export function potential(P, x) {
  const T = tab(P, x);
  look(T, x);
  const i = LK.i, a = LK.a;
  const q0 = T.Qc[i], q1 = T.Qc[i + 1];
  return T.U[i] - (q0 * a + 0.5 * (q1 - q0) * a * a) * T.h;
}

export function inertiaAt(P, x, table = null) {
  const T = table ? P.t[table] : tab(P, x);
  look(T, x);
  const i = LK.i, a = LK.a;
  return T.I[i] * (1.0 - a) + T.I[i + 1] * a;
}

export function newState(P, th, w = 0.0) {
  th = Math.min(Math.max(th, P.th_stow), P.th_rear);
  const e = 0.5 * inertiaAt(P, th) * w * w + potential(P, th);
  return { th, w, t: 0.0, n: 0, E: e, E0: e, W_hand: 0.0, E_fric: 0.0, E_stop: 0.0, E_bow: 0.0, E_pick: 0.0,
    E_num: 0.0, E_created: 0.0, tau: 0.0 };
}

// One fixed substep of THE_SCHEME. target: the hand's target angle (rad), or null (released). Updates s in place and
// returns the hand torque (N m, + = pulling).
export function leverStep(P, s, h, target, scheme = null, ev = null) {
  scheme = scheme || P.scheme;
  const th = s.th;
  let w = s.w;
  let xl = th;
  if (scheme === "half") {
    xl = th + 0.5 * h * w;
    if (xl < P.th_stow) xl = P.th_stow;
    else if (xl > P.th_rear) xl = P.th_rear;
  }
  // 1. look-ups
  lookup(P, xl);
  const I = LU.I, dI = LU.dI, Qc = LU.Qc, Qf = LU.Qf;
  const q = Qc - 0.5 * dI * w * w;
  // 2. hand
  let den = 1.0;
  let tau = 0.0;
  const K = P.K;
  let c = 0.0;
  let w_free;
  if (target !== null) {
    c = 2.0 * Math.sqrt(K * I);
    const dd = 1.0 + h * c / I + h * h * K / I;
    const w_try = (w + h * (q + K * (target - th)) / I) / dd;
    tau = K * (target - th - h * w_try) - c * w_try;
    if (tau > P.tau_max || tau < -P.tau_max) {
      tau = tau > 0.0 ? P.tau_max : -P.tau_max;
      w_free = w + h * (q + tau) / I;
    } else {
      den = dd;
      w_free = w_try;
    }
  } else {
    w_free = w + h * q / I;
  }
  // 3. friction: a limit on the speed change
  const j = h * Qf / (I * den);
  let w_new;
  if (Math.abs(w_free) <= j) w_new = 0.0;
  else w_new = w_free > 0.0 ? w_free - j : w_free + j;
  if (den !== 1.0) tau = K * (target - th - h * w_new) - c * w_new;
  // 4. position, stops (clamps)
  let th_new;
  if (scheme === "half") th_new = th + 0.5 * h * (w + w_new);
  else th_new = th + h * w_new;
  if (th_new === th) w_new = 0.0; // a speed that moves the lever by less than float64 resolution in a step is zero
  let d_stop = 0.0;
  let stop = null;
  if (th_new <= P.th_stow) {
    th_new = P.th_stow;
    stop = "stow_stop";
  } else if (th_new >= P.th_rear) {
    th_new = P.th_rear;
    stop = "rear_stop";
  }
  if (stop !== null) {
    d_stop = 0.5 * inertiaAt(P, th_new) * w_new * w_new;
    const avail = s.E + tau * (th_new - th) - Qf * Math.abs(th_new - th) - potential(P, th_new);
    if (d_stop > avail) d_stop = avail > 0.0 ? avail : 0.0;
    if (ev) ev.push([stop, s.t + h, d_stop, w_new]);
    w_new = 0.0;
  }
  // 5. events: the catch (string reaches brace / the hooks pick the string up)
  let d_bow = 0.0;
  let d_pick = 0.0;
  const tc = P.th_catch;
  if (th >= tc && tc > th_new) {
    const ih = inertiaAt(P, tc, "hooks"), is_ = inertiaAt(P, tc, "stow");
    d_bow = 0.5 * (ih - is_) * w_new * w_new;
    const f = (th - tc) / (th - th_new);
    if (ev) ev.push(["catch", s.t + f * h, w_new, 0.5 * is_ * w_new * w_new, d_bow]);
  } else if (th < tc && tc <= th_new) {
    const ih = inertiaAt(P, tc, "hooks"), is_ = inertiaAt(P, tc, "stow");
    const w_after = w_new * is_ / ih;
    d_pick = 0.5 * is_ * w_new * w_new - 0.5 * ih * w_after * w_after;
    w_new = w_after;
    if (ev) ev.push(["pickup", s.t + h, w_new, d_pick]);
  }
  // 6. ledger: hand work in, friction / stops / bow / pick-up out; the scheme may lose energy, never create it
  const dx = th_new - th;
  const d_w = tau * dx;
  const d_f = Qf * (dx > 0.0 ? dx : -dx);
  const budget = s.E + d_w - d_f - d_stop - d_bow - d_pick;
  // potential(P, th_new) and inertiaAt(P, th_new) with one index computation (the same formulas, so the same bits)
  const T2 = tab(P, th_new);
  look(T2, th_new);
  const i2 = LK.i, a2 = LK.a;
  const q20 = T2.Qc[i2], q21 = T2.Qc[i2 + 1];
  const u_new = T2.U[i2] - (q20 * a2 + 0.5 * (q21 - q20) * a2 * a2) * T2.h;
  const i_new = T2.I[i2] * (1.0 - a2) + T2.I[i2 + 1] * a2;
  let e_new = 0.5 * i_new * w_new * w_new + u_new;
  if (e_new > budget) {
    const ke = budget - u_new;
    if (ke > 0.0) {
      w_new = Math.sqrt(2.0 * ke / i_new) * (w_new > 0.0 ? 1.0 : -1.0);
      e_new = budget;
    } else {
      w_new = 0.0;
      e_new = u_new;
      s.E_created += e_new - budget;
    }
  }
  s.E_num += budget - e_new;
  s.W_hand += d_w;
  s.E_fric += d_f;
  s.E_stop += d_stop;
  s.E_bow += d_bow;
  s.E_pick += d_pick;
  s.E = e_new;
  s.th = th_new;
  s.w = w_new;
  s.t += h;
  s.n += 1;
  s.tau = tau;
  return tau;
}

// Energy now minus (energy at start + hand work - friction - stops - bow - pick-up): <= 0 (J).
export function ledgerResidual(s) {
  return s.E - (s.E0 + s.W_hand - s.E_fric - s.E_stop - s.E_bow - s.E_pick);
}

// True when a released lever at rest would not move in the next step (static friction holds it, or the conservative
// torque presses it into the stop it rests on): the step would change no state, so the frame loop may skip it.
export function asleep(P, s) {
  if (s.w !== 0.0) return false;
  lookup(P, s.th);
  const q = LU.Qc;
  if (Math.abs(q) <= LU.Qf) return true;
  return (s.th === P.th_stow && q < 0.0) || (s.th === P.th_rear && q > 0.0);
}

// The Python driver: step-stamped events [step, 'grab' | 'target' | 'release', value]. 'grab' with value null grabs
// where the lever is. Returns the final state, the events and, every `recordEvery` steps, [t, th, w, tau, ledger].
export function simulateLever(P, events, dt, nSteps, th0, scheme = null, recordEvery = 0) {
  const s = newState(P, th0);
  const evs = [...events].sort((a, b) => a[0] - b[0]);
  const out = [];
  const rec = [];
  let k = 0;
  let target = null;
  let holding = false;
  for (let n = 0; n < nSteps; n++) {
    while (k < evs.length && evs[k][0] <= n) {
      const kind = evs[k][1], val = evs[k][2];
      if (kind === "grab") {
        holding = true;
        target = val === null || val === undefined ? s.th : val;
      } else if (kind === "target") target = val;
      else if (kind === "release") holding = false;
      k++;
    }
    leverStep(P, s, dt, holding ? target : null, scheme, out);
    if (recordEvery && (n + 1) % recordEvery === 0) rec.push([s.t, s.th, s.w, s.tau, ledgerResidual(s)]);
  }
  return { state: s, events: out, rec };
}

// ---------------------------------------------------------------------------------------------------------------
// The lever as a ToyCore sub-model (core.js). Its part state carries the scheme's state record (th, w, the ledger)
// plus x = theta in degrees (what the linkage and the strip read) and the hand: held, target (rad, null when
// released), ramp (the frame loop's hand: target from `from` to `to` deg linearly over n substeps). Inputs in
// degrees (the pointer gives degrees), converted with DEG once per substep. Events from the step go to `model.ev`
// with the core's step number appended (kept out of the state record so that a state copy stays small).

export const DEG = Math.PI / 180;

// TOY-LATCH: `sets` names the table sets the lever can run on ({ free: P } by default; latch.js adds `latched`, the
// hand-over's tables); the part's `set` says which one the step reads. A preset may name its set. `follower`: a
// sub-model moved by the lever's angle (the latch), stepped right after the lever in the same substep, only when the
// angle differs from the one it last ran at (it has no advance() of its own in the core).
// BOLT-CARRIAGE: a `bolt` input { value: rad | null } sets p.bolt, the angle where the carriage meets the bolt on the rail:
// the step's rear limit while it is there (its arrival is the event `bolt_stop`), and the hand pulls no further than it.
export function leverDynModel(P, { lo, hi, presets = {}, sets = null, follower = null }) {
  const cut = { P: null, th: null, Q: null }; // the table set with its rear limit at the bolt, made once per set and angle
  const setOf = (p) => {
    const S = model.sets[p.set], th = p.bolt ?? null;
    if (th === null) return S;
    if (cut.P !== S || cut.th !== th) Object.assign(cut, { P: S, th, Q: { ...S, th_rear: Math.min(th, S.th_rear) } });
    return cut.Q;
  };
  const model = {
    name: "lever",
    P,
    sets: { ...(sets || {}), free: P },
    ev: [],
    init() {
      const s = newState(P, P.th_stow);
      return { ...s, x: s.th / DEG, v: 0, lo, hi, held: false, target: null, ramp: null, set: "free", E_rebase: 0 };
    },
    // presets: { name: { th (rad), held (bool) } }: a teleport (the ledger starts again at that state). A held
    // preset puts the hand's target where its spring balances the conservative torque (the centre of the friction
    // band, target = th - Qc / K): the lever is still from the first step instead of first sinking into the hand.
    preset(p, name) {
      const ps = presets[name];
      if (!ps) throw new Error(`lever: unknown preset ${name}`);
      const set = ps.set || "free";
      Object.assign(p, newState(model.sets[set], ps.th), { held: !!ps.held, target: ps.held ? model.holdTarget(ps.th, set) : null, ramp: null, set, E_rebase: 0 });
      p.x = p.th / DEG;
      p.v = 0;
    },
    input(p, e, step) {
      if (e.kind === "grab") {
        p.held = true;
        p.target = e.value === undefined || e.value === null ? p.th : e.value * DEG;
        p.ramp = null;
      } else if (e.kind === "target") {
        p.target = e.value * DEG;
        p.ramp = null;
      } else if (e.kind === "ramp") {
        p.ramp = { s0: step, from: e.from, to: e.to, n: Math.max(1, e.n | 0) };
      } else if (e.kind === "bolt") {
        p.bolt = e.value ?? null;
      } else if (e.kind === "release") {
        p.held = false;
        p.ramp = null;
        p.target = null; // K = 0: the mechanism runs on its own equations, with its speed
      } else throw new Error(`lever: unknown event ${e.kind}`);
    },
    advance(core, p, h, step) {
      if (p.held && p.ramp) {
        const k = step - p.ramp.s0 + 1;
        const r = p.ramp;
        p.target = (k >= r.n ? r.to : r.from + ((r.to - r.from) * k) / r.n) * DEG;
        if (k >= r.n) p.ramp = null;
      }
      const n0 = model.ev.length;
      const bolt = p.bolt ?? null;
      leverStep(setOf(p), p, h, p.held ? (bolt === null ? p.target : Math.min(p.target, bolt)) : null, null, model.ev);
      // a lever resting against a stop logs a 0 J "arrival" every step in the reference: kept out of the model's list
      if (model.ev.length > n0 && (model.ev[n0][0] === "stow_stop" || model.ev[n0][0] === "rear_stop") && model.ev[n0][2] === 0) model.ev.splice(n0, 1);
      for (let i = n0; i < model.ev.length; i++) {
        if (bolt !== null && model.ev[i][0] === "rear_stop") model.ev[i][0] = "bolt_stop";
        model.ev[i].push(step);
      }
      p.x = p.th / DEG;
      p.v = p.w / DEG;
      if (follower) {
        const fp = core.state.parts[follower.name];
        if (fp.th !== p.th) follower.follow(core, fp, h, step);
      }
    },
    asleep: (p) => !p.held && asleep(setOf(p), p),
    holdTarget: (th, set = "free") => th - lookup(model.sets[set], th).Qc / P.K,
  };
  return model;
}
