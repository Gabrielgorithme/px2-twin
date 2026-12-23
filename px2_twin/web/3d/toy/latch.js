// TOY-LATCH (Play mode, Gabriel 12-14): the end of the cocking stroke. No DOM, no three.js.
//
// The latch is a contact-state machine driven by the carriage's travel t (mm, rear-pin x minus the rear stop, + away
// from the stop) and its direction, both read from the lever's angle every substep (closed-form closure on the
// straight slots, no allocation). Its state: the string's holder (brace, hooks, hooks+nut, nut), the latch (open,
// closing, latched), the smallest travel of the stroke (tMin), whether the sear got in front of the nut (searIn), a
// trigger held by the user (trig, deg, or null) and `cocked` (latched with the lever at the stow stop).
//
// Everything it shows comes from the toy pack's part=latch (TOY-LATCH-TAB, latch_contact's own states and STR-HAND's
// hand-over split): latchPose() is a port of px2_twin/toy/toy_latch.py latch_state (the function the test computes).
// Rules it applies, each from that pack's manifest:
//   - the catch: the sear is in once the closing stroke reaches the point of no return (reversal.no_return
//     .last_catch_turn_mm): a turn-back from there still catches (latch_contact runs, simulated);
//   - turning back earlier: the reversal rule (kept pose, then the reopening curve; sear and trigger declared
//     `no model` inside the reopening sweep, manifest reversal.no_model);
//   - cocking with the trigger held beyond trigger_held.catches_up_to_deg: the sear is kept out (geometric rule of
//     latch_contact's kinematic engagement, not a force result): no catch.
// The hand-over reaches the lever through its tables: latchedLeverTables() scales the lever pack's string torque and
// slot friction by the share of the string's force the carriage carries (hand-over table / hooks force: the statics
// are linear in the load) and, past the teeth release, gives the unloaded lever chain (no string, no load: the
// lever pack's stow-range rule). The lever's own step (lever.js, a port of lever_model.py) runs unchanged on them.
// Trigger dynamics are not here (TOY-TRIG adds toy/trigger.js and the `released` state).
//
// PLAY-DECOCK: the string on the hooks and the trigger held past its break: nothing holds the sear, so as the carriage
// goes forward the string on the hooks pushes the nut open and the bow is let down without a shot (`dec`). Poses and
// the string's force on the nut by the toy pack's part=decock (latch_contact with the trigger held, moment balances),
// read at the furthest travel since then (`tOut`); the lever runs on decockLeverTables(). Going back towards the stop
// the parts stay where they are until the closer has the nut again (no run covers it, as `reappr`). Pulled while the
// nut still shares the string, the string falls onto the hooks: that energy is booked in E_drop, not returned (assumed).

import { inertiaAt, potential, DEG } from "./lever.js";

export const LATCH_VERSION = "1.0.0";
const FAR = 1e9; // travel stand-in on the stow range (the carriage is ~140 mm from the stop: every latch rule reads "far")
// direction deadband (mm): a lever held still jitters by float rounding of the rear-pin x (<= 2e-13 mm measured 12-17
// on the merged build), which must not turn the stroke round. 1e-9 mm: 1e4 x that noise, 1e7 x below T-grid (0.02 mm)
const T_DIR_EPS = 1e-9;

// ---------------------------------------------------------------------------------------------- the pack's tables
function uni(tab) {
  const xs = tab.x.values;
  const n = xs.length;
  const cols = {};
  for (const [k, c] of Object.entries(tab.columns)) cols[k] = Float64Array.from(c.values, (v) => (v === null ? NaN : v));
  return { x0: xs[0], x1: xs[n - 1], inv: (n - 1) / (xs[n - 1] - xs[0]), n, cols, error: tab.error || {} };
}

// linear look-up on a uniform axis, clamped to the table (toy_pack.interp_column with the clamp of toy_latch._look)
export function look(T, c, x) {
  if (x < T.x0) x = T.x0;
  else if (x > T.x1) x = T.x1;
  const u = (x - T.x0) * T.inv;
  let i = Math.floor(u);
  if (i < 0) i = 0;
  else if (i > T.n - 2) i = T.n - 2;
  const f = u - i;
  const v = T.cols[c];
  return v[i] * (1.0 - f) + v[i + 1] * f;
}

// decPack: the toy pack's part=decock (null: the build has none, no letting down); breakDeg: the trigger's break angle
export function latchTables(pack, decPack = null, breakDeg = Infinity) {
  const m = pack.manifest;
  const T = {};
  for (const [k, tab] of Object.entries(pack.tables)) T[k] = uni(tab);
  const rs = m.rear_stop_x_B;
  const tr = m.handover.transitions_rear_pin_x_B;
  const ev = (re) => m.events.find((e) => re.test(e.event));
  const dec = decPack ? uni(decPack.tables.decock) : null;
  // where the string's push has turned the sear to the pose the trigger holds it at (from here on it matters whether it does)
  let tGo = Infinity;
  if (dec) {
    const s = dec.cols.sear_deg, hold = m.latched_pose.pose.sear_deg;
    let i = 1;
    while (i < dec.n - 1 && s[i] > hold) i++;
    tGo = dec.x0 + (i - 1 + (s[i - 1] - hold) / (s[i - 1] - s[i])) / dec.inv;
  }
  return {
    dec, decM: decPack ? decPack.manifest : null, breakDeg, tGo, decEnd: decPack ? decPack.manifest.string_leaves_nut_mm + 1 / dec.inv : 0,
    m, T, rs, near: m.near_mm,
    noReturn: m.reversal.no_return.last_catch_turn_mm,
    tCloser: ev(/closer bushing meets the nut/).travel_mm,
    tNutTouch: tr.nut_touch_x_B - rs, tNutOnSear: tr.nut_on_sear_x_B - rs, tTeeth: tr.teeth_release_x_B - rs,
    catchesUpTo: m.trigger_held.catches_up_to_deg, noCatchFrom: m.trigger_held.no_catch_from_deg,
    searMoved: 0.05, // toy_latch.SEAR_MOVED_DEG
    openPose: m.open_pose.pose, latchedFar: m.latched_far.pose, latchedPose: m.latched_pose.pose, latchedFnut: m.handover.latched_F_nut_N,
  };
}

// ---------------------------------------------------------------------------------------------- latch_state, ported
const POSE = ["nut_deg", "sear_deg", "trigger_deg"];

function rowAt(T, x) {
  return { nut_deg: look(T, "nut_deg", x), sear_deg: look(T, "sear_deg", x), trigger_deg: look(T, "trigger_deg", x) };
}

// toy_latch.latch_rule_state(...)(t), sweep = true (the branch latch_state uses)
function ruleState(LP, tTurn, t) {
  const { T, rs } = LP;
  const x = rs + t;
  const held = rowAt(T.close, rs + tTurn);
  const moved = held.sear_deg > T.close.cols.sear_deg[T.close.n - 1] + LP.searMoved;
  const out = { ...held, no_model: [] };
  if (x < T.reopen.x0 || look(T.reopen, "nut_deg", x) <= held.nut_deg) return out;
  out.nut_deg = look(T.reopen, "nut_deg", x);
  out.sear_deg = look(T.reopen, "sear_deg", x);
  out.no_model = ["sear_deg"];
  if (moved) {
    out.trigger_deg = look(T.reopen, "trigger_deg", x);
    out.no_model.push("trigger_deg");
  }
  return out;
}

// The latch at travel t (mm): px2_twin/toy/toy_latch.py latch_state(pack, t, direction, sear_in, t_turn), same
// branches in the same order. Returns nut, sear, trigger (deg), F_carriage_N (null: the cocking pack's hooks force),
// F_nut_N and no_model (the columns the rule does not model here).
export function latchState(LP, t, direction, searIn, tTurn = null) {
  const { T, rs, near, m } = LP;
  const x = rs + t;
  const out = { t_mm: t, no_model: [] };
  if (direction === "close") {
    Object.assign(out, t > near ? m.open_pose.pose : rowAt(T.close, x));
    out.F_carriage_N = null;
    out.F_nut_N = 0.0;
    return out;
  }
  if (direction !== "pull_away") throw new Error("direction is 'close' or 'pull_away'");
  if (searIn) {
    Object.assign(out, t > near ? m.latched_far.pose : rowAt(T.pull_away, x));
    if (tTurn !== null && tTurn > 0.0 && t <= near) {
      const kept = rowAt(T.close, rs + tTurn);
      if (out.nut_deg <= kept.nut_deg) Object.assign(out, kept);
      else out.sear_deg = Math.min(out.sear_deg, kept.sear_deg);
    }
    const tr = m.handover.transitions_rear_pin_x_B;
    let fc, fn;
    if (x <= tr.nut_touch_x_B) {
      fc = look(T.handover_carriage, "F_carriage_N", x);
      fn = 0.0;
    } else if (x < tr.nut_on_sear_x_B) {
      fc = look(T.handover_carriage, "F_carriage_N", tr.nut_touch_x_B);
      fn = 0.0;
    } else if (x <= tr.teeth_release_x_B) {
      fc = look(T.handover_shared, "F_carriage_N", x);
      fn = look(T.handover_shared, "F_nut_N", x);
    } else {
      fc = 0.0;
      fn = m.handover.latched_F_nut_N;
    }
    out.F_carriage_N = fc;
    out.F_nut_N = fn;
    return out;
  }
  if (tTurn === null) throw new Error("a pull-away without the sear in needs t_turn");
  let st;
  if (tTurn <= near) st = ruleState(LP, tTurn, t);
  else {
    st = { ...m.open_pose.pose, no_model: [] };
    if (x >= T.reopen.x0 && look(T.reopen, "nut_deg", x) > st.nut_deg) st.nut_deg = look(T.reopen, "nut_deg", x);
  }
  Object.assign(out, st);
  out.F_carriage_N = null;
  out.F_nut_N = 0.0;
  return out;
}

// The hand-over's string tension and force split at travel t with the sear in (the hand-over columns of latch_state's
// force branch; Tp from the same tables).
export function handover(LP, t) {
  const { T, rs, m } = LP;
  const x = rs + t;
  const tr = m.handover.transitions_rear_pin_x_B;
  if (x <= tr.nut_touch_x_B) return { phase: "carriage", Tp: look(T.handover_carriage, "Tp_N", x) };
  if (x < tr.nut_on_sear_x_B) return { phase: "carriage+nut", Tp: look(T.handover_carriage, "Tp_N", tr.nut_touch_x_B) };
  if (x <= tr.teeth_release_x_B) return { phase: "carriage+nut", Tp: look(T.handover_shared, "Tp_N", x) };
  return { phase: "nut", Tp: null };
}

// ---------------------------------------------------------------------------------------------- the lever, latched
// The force of the string on the carriage with the sear in (both halves, along x): latch_state's F_carriage_N.
function fCarriage(LP, t) {
  const { T, rs, m } = LP;
  const x = rs + t;
  const tr = m.handover.transitions_rear_pin_x_B;
  if (x <= tr.nut_touch_x_B) return look(T.handover_carriage, "F_carriage_N", x);
  if (x < tr.nut_on_sear_x_B) return look(T.handover_carriage, "F_carriage_N", tr.nut_touch_x_B);
  if (x <= tr.teeth_release_x_B) return look(T.handover_shared, "F_carriage_N", x);
  return 0.0;
}

// rear-pin x (mm) at lever angle theta (rad) on the straight slots: the closed form of linkage.js place()
export function makeXR(lever) {
  const [px, pz] = lever.pivot_B;
  const R = lever.crank_mm, L = lever.midarm_mm, qx = lever.qx_mm, zq = lever.zR_mm + lever.qz_mm;
  return (th) => {
    const a = -th;
    const Jx = px + R * Math.cos(a), Jz = pz + R * Math.sin(a);
    const dz = zq - Jz;
    return Jx + Math.sqrt(Math.max(L * L - dz * dz, 0)) - qx;
  };
}

// The lever's tables with the sear in (same object shape as tables.js leverTables):
//   hooks: catch .. rear stop, `refine` times finer than the lever pack's (its I, Qc, Qf linear between its nodes,
//     so the refined nodes carry the same functions), Qc and Qf scaled by r = F_carriage(t) / Fs(theta) from the
//     nut's touch on: the share of the string's force the carriage carries in the hand-over (Fs, the hooks force the
//     lever table was solved with); r = 1 before it (the string on the hooks alone).
//     The bow stays lumped on the carriage while the teeth carry any of the string (its inertia in I, assumed);
//   th_catch = the teeth release: below it the `stow` table, the lever chain alone with no string and no load
//     (Qc = Qf = 0, the lever pack's stow-range rule): the lever pack's stow table up to the catch angle, the hooks
//     table's I - I_bow beyond it, on the stow table's own spacing.
// The step's catch event then fires at the teeth release (the bow keeps its kinetic energy: it rings at the nut,
// not modelled) and its pick-up event when the hooks take the string back from the nut.
// The same two literal shapes as tables.js leverSet() and leverTable() (same keys in the same order, so V8 gives them
// the same maps; latch.js imports only lever.js). Keep them in step with tables.js: a second shape through leverStep
// slowed test_toy_lever's held frame for the rest of the page's life (TOY-LATCH Decision 17).
function leverSet(c) {
  return {
    th_catch: c.th_catch, th_stow: c.th_stow, th_rear: c.th_rear, grip_m: c.grip_m, K: c.K, tau_max: c.tau_max,
    scheme: c.scheme, h: c.h, mu: c.mu, t: { hooks: null, stow: null },
  };
}

function leverTable(x0, inv, n, h, I, Qc, Qf, U) {
  return { x0, inv, n, h, I, Qc, Qf, U };
}

export function latchedLeverTables(P, lpack, LP, xRof, refine = 4) {
  const th0 = P.th_catch, th1 = P.th_rear;
  const H = P.t.hooks, S = P.t.stow;
  const lh = lpack.tables.hooks.columns;
  const Fs = Float64Array.from(lh.Fs_N.values), Ib = Float64Array.from(lh.I_bow_kgm2.values);
  const lin = (T, arr, x) => {
    let u = (x - T.x0) * T.inv;
    if (u < 0) u = 0;
    const n1 = T.n - 1;
    let i = Math.floor(u);
    if (i > n1 - 1) i = n1 - 1;
    const a = u - i;
    return arr[i] * (1 - a) + arr[i + 1] * a;
  };
  const n = refine * (H.n - 1) + 1;
  const hcell = (th1 - th0) / (n - 1);
  const I = new Float64Array(n), Qc = new Float64Array(n), Qf = new Float64Array(n), U = new Float64Array(n), r = new Float64Array(n);
  for (let k = 0; k < n; k++) {
    const th = k === n - 1 ? th1 : th0 + k * hcell;
    const t = xRof(th) - LP.rs;
    const fs = lin(H, Fs, th);
    // the hooks alone (t < nut touch): the cocking pack's own force, the model that brought the lever here (the
    // hand-over table's carriage force differs from it by its seam, TOY-LATCH-TAB: shown as its own scalar)
    r[k] = t < LP.tNutTouch ? 1 : fs > 0 ? fCarriage(LP, t) / fs : 0;
    I[k] = lin(H, H.I, th);
    Qc[k] = lin(H, H.Qc, th) * r[k];
    Qf[k] = lin(H, H.Qf, th) * r[k];
  }
  for (let i = 1; i < n; i++) U[i] = U[i - 1] - 0.5 * (Qc[i - 1] + Qc[i]) * hcell;
  // teeth release angle: the lever angle at t = tTeeth (bisection on the closure; the angle falls as t rises)
  let lo = th0, hi = th1;
  for (let k = 0; k < 200; k++) {
    const mid = 0.5 * (lo + hi);
    if (xRof(mid) - LP.rs > LP.tTeeth) lo = mid;
    else hi = mid;
  }
  const thTeeth = 0.5 * (lo + hi);
  // unloaded chain: stow spacing from the stow stop past the teeth release
  const hs = S.h;
  const ns = Math.ceil((thTeeth - S.x0) / hs) + 2;
  const Is = new Float64Array(ns);
  for (let k = 0; k < ns; k++) {
    const th = S.x0 + k * hs;
    Is[k] = th <= th0 ? lin(S, S.I, th) : lin(H, H.I, th) - lin(H, Ib, th);
  }
  const x1s = S.x0 + (ns - 1) * hs;
  // built like tables.js's leverSet / leverTable: the same hidden classes as the free set (one shape through leverStep)
  const PL = leverSet({ ...P, th_catch: thTeeth });
  PL.t.hooks = leverTable(th0, (n - 1) / (th1 - th0), n, hcell, I, Qc, Qf, U);
  PL.t.stow = leverTable(S.x0, (ns - 1) / (x1s - S.x0), ns, (x1s - S.x0) / (ns - 1), Is, new Float64Array(ns), new Float64Array(ns), new Float64Array(ns));
  return PL;
}

// The string's force on the nut and the work it has done there (part=decock) at travel t: none outside its table
export function decNut(LP, t) {
  const D = LP.dec;
  return !D || t < D.x0 || t > D.x1 ? 0 : look(D, "F_nut_N", t);
}

// The lever's tables while the bow is let down: the free tables with the string's torque and the slot friction scaled by
// the hooks' share (hooks force less the nut's, over the hooks force), on a grid fine enough for the nut's 0.1 mm peak.
export function decockLeverTables(P, lpack, LP, xRof, refine = 16) {
  if (!LP.dec) return null;
  const th0 = P.th_catch, H = P.t.hooks;
  const Fs = lpack.tables.hooks.columns.Fs_N.values;
  const n = refine * (H.n - 1) + 1, hcell = (P.th_rear - th0) / (n - 1);
  const I = new Float64Array(n), Qc = new Float64Array(n), Qf = new Float64Array(n), U = new Float64Array(n);
  for (let k = 0; k < n; k++) {
    const i = Math.min(H.n - 2, Math.floor(k / refine)), a = (k - i * refine) / refine;
    const at = (v) => v[i] * (1 - a) + v[i + 1] * a;
    const fs = at(Fs);
    const r = fs > 0 ? Math.max(0, 1 - decNut(LP, xRof(th0 + k * hcell) - LP.rs) / fs) : 1;
    I[k] = at(H.I);
    Qc[k] = at(H.Qc) * r;
    Qf[k] = at(H.Qf) * r;
    if (k) U[k] = U[k - 1] - 0.5 * (Qc[k - 1] + Qc[k]) * hcell;
  }
  const D = leverSet({ ...P });
  D.t.hooks = leverTable(th0, (n - 1) / (P.th_rear - th0), n, hcell, I, Qc, Qf, U);
  D.t.stow = P.t.stow;
  return D;
}

// The bow's energy while the nut holds the string, from the lever's own tables: the hooks' potential at the nut's touch
// less what the hand-over gives back to the lever from there (J, 0 = string at brace).
export function heldBowEnergy(P, PL, LP, xRof) {
  let lo = P.th_catch, hi = P.th_rear;
  for (let k = 0; k < 200; k++) {
    const mid = 0.5 * (lo + hi);
    if (xRof(mid) - LP.rs > LP.tNutTouch) lo = mid;
    else hi = mid;
  }
  return potential(P, hi) - potential(PL, hi);
}

// Bow and lever energy now (J): lv, lt the lever's and the latch's parts; sets: the lever's table sets.
export function energyNow(sets, EC, lv, lt) {
  const ke = 0.5 * inertiaAt(sets[lv.set], lv.th) * lv.w * lv.w;
  return ke + (lt.searIn ? EC + potential(sets.latched, lv.th) : potential(sets.free, lv.th));
}

// Change the lever's table set in place (the sear dropped in, or a reset): angle and speed kept (the same inertia
// at the switch: the bow is lumped on the carriage in both), the stored energy re-based to the new tables' potential
// and the ledger's start moved by the same amount (E_rebase), so the residual is unchanged.
export function switchLever(Pnew, p) {
  const e = 0.5 * inertiaAt(Pnew, p.th) * p.w * p.w + potential(Pnew, p.th);
  const d = e - p.E;
  p.E = e;
  p.E0 += d;
  p.E_rebase = (p.E_rebase || 0) + d;
}

// ---------------------------------------------------------------------------------------------- the sub-model
// Registered after the lever in the core (its part, presets and inputs) and stepped by the lever model right after
// the lever, in the same substep, whenever the lever's angle changed (no advance() of its own). Inputs (part "latch"):
// { kind: "trigger", value: deg | null, broken } (the trigger held by the user at that angle, or let go: no trigger
// dynamics here; broken: its break came with the string on the nut and nothing fired). Events go to core.happened with their step number: latch_closing, latch_catch, no_catch_trigger,
// handover_start, handover_end, cocked, decock_start, decock_rest.
export function latchModel(LP, { lever, latchedP, decockP = null, freeP = null, heldE = 0, catchRad, stowRad, rearRad }) {
  const xRof = makeXR(lever);
  const initial = () => ({
    th: -1, t: FAR, tExt: FAR, tMin: FAR, dir: "pull_away", searIn: false, latch: "open", holder: "brace", trig: null,
    blocked: false, cocked: false, reappr: false, kNut: null, saidBlocked: false,
    // PLAY-DECOCK: letting down; its furthest travel; may the trigger open it here; the nut's work and the drop since the reset (J)
    dec: false, tOut: null, opens: false, W_nut: 0, W0: 0, E_drop: 0, decRest: false,
  });
  const setLever = (lv, name, P) => {
    switchLever(P, lv);
    lv.set = name;
  };
  const wNut = (t) => look(LP.dec, "W_nut_J", t);
  const say = (core, step, kind, p, extra = null) => core.happened.push({ kind, step, part: "latch", t_mm: p.t, ...(extra || {}) });
  const model = {
    name: "latch",
    LP,
    xRof,
    init: initial,
    preset(p, name) {
      Object.assign(p, initial());
      if (name === "cocked") {
        // tMin: the travel at the rear stop by the same closure the hand's stroke reads (~1e-14 mm, not a literal 0)
        Object.assign(p, { tMin: xRof(rearRad) - LP.rs, searIn: true, latch: "latched", holder: "nut", cocked: true });
      }
    },
    input(p, e) {
      p.th = -1; // the next substep runs in full (see advance)
      if (e.kind === "trigger") {
        p.trig = e.value === null || e.value === undefined ? null : e.value;
        p.blocked = p.trig !== null && p.trig > LP.catchesUpTo;
        p.opens = p.searIn && p.holder !== "nut" && !e.broken;
      } else throw new Error(`latch: unknown event ${e.kind}`);
    },
    travel(th) {
      return th >= catchRad ? xRof(th) - LP.rs : FAR;
    },
    // stepped by the lever model (lever.js `follower`), right after the lever's own step
    follow(core, p, h, step) {
      const lv = core.state.parts.lever;
      // A still lever: nothing to do. The rest of this function depends only on the lever's angle, the latch's own
      // record and its inputs, and run twice at the same angle the second run changes nothing (no field, no event).
      // So it is skipped while the angle equals the one it last ran at; preset() and input() set th = -1 (no lever
      // angle) so the next substep runs in full. (TOY-LATCH: keeps the held frame inside test_toy_lever's 0.2 ms.)
      if (lv.th === p.th) return;
      const t = model.travel(lv.th);
      p.th = lv.th;
      const prev = p.t;
      p.t = t;
      // the stroke turns round only once the travel has moved T_DIR_EPS past its extreme in the present direction
      if (p.dir === "close") {
        if (t > p.tExt + T_DIR_EPS) p.dir = "pull_away";
      } else if (t < p.tExt - T_DIR_EPS) p.dir = "close";
      if (p.dir === "close" ? t <= p.tExt || t > p.tExt + T_DIR_EPS : t >= p.tExt || t < p.tExt - T_DIR_EPS) p.tExt = t;
      if (p.dec) {
        // letting down: forward past the furthest travel the string opens the nut further; back from it nothing turns
        // (the string leaves the nut) until the closing table's nut is where this one is: a closing stroke from there
        if (t > p.tOut) {
          if (lv.set === "free" && t <= LP.decEnd) setLever(lv, "decock", decockP);
          p.W_nut += wNut(t) - p.W0;
          p.W0 = wNut(t);
          p.tOut = t;
        }
        if (lv.set === "decock" && (t < p.tOut - T_DIR_EPS || t > LP.decEnd)) setLever(lv, "free", freeP);
        p.holder = lv.th >= catchRad ? "hooks" : "brace";
        if (lv.th <= stowRad && !p.decRest) {
          p.decRest = true;
          say(core, step, "decock_rest", p);
        } else if (lv.th > stowRad) p.decRest = false;
        if (p.dir === "close" && t <= LP.near && look(LP.T.close, "nut_deg", LP.rs + t) <= look(LP.dec, "nut_deg", p.tOut)) {
          Object.assign(p, { dec: false, tOut: null, W0: 0, decRest: false, tMin: t, reappr: false, kNut: null });
        }
      }
      if (p.dec) return;
      if (!p.searIn) {
        if (p.dir === "close") {
          if (t <= p.tMin + T_DIR_EPS) {
            p.tMin = Math.min(p.tMin, t); // a fresh closing stroke (rounding jitter at its end is not a turn-back)
            p.reappr = false;
            p.kNut = null;
          } else if (!p.reappr) {
            // coming back towards the stop after a turn-back: the parts keep what the reversal rule left them at
            // until the closing table's nut reaches that angle again (then it is a closing stroke again)
            p.reappr = true;
            p.kNut = latchState(LP, prev, "pull_away", false, p.tMin).nut_deg;
          }
          if (p.reappr && t <= LP.near && look(LP.T.close, "nut_deg", LP.rs + t) <= p.kNut) {
            p.tMin = t;
            p.reappr = false;
            p.kNut = null;
          }
        } else if (p.dir === "pull_away") {
          p.reappr = false;
          p.kNut = null;
        }
        const wasClosing = p.latch === "closing";
        // closing while the carriage is inside the closer's reach on a stroke that got there (a hand's small back-and-
        // forth does not flip it; a turn-back keeps it until the carriage is out of reach again)
        p.latch = t <= LP.tCloser && p.tMin <= LP.tCloser ? "closing" : "open";
        if (p.latch === "closing" && !wasClosing) say(core, step, "latch_closing", p);
        if (t <= LP.noReturn && p.dir === "close") {
          if (p.blocked) {
            if (!p.saidBlocked) {
              p.saidBlocked = true;
              say(core, step, "no_catch_trigger", p, { trigger_deg: p.trig });
            }
          } else {
            p.searIn = true;
            p.latch = "latched";
            setLever(lv, "latched", latchedP);
            say(core, step, "latch_catch", p, { lever_deg: lv.th / DEG });
          }
        }
        if (t > LP.near) p.saidBlocked = false;
        p.holder = lv.th >= catchRad ? "hooks" : "brace";
      } else {
        if (p.dir === "close" && t < p.tMin) p.tMin = t; // the closing stroke goes on to the stop after the sear is in
        if (t < LP.tGo) p.opens = true; // the hooks have the whole string: a trigger past its break lets the nut open
        else if (decockP && p.opens && t < LP.tTeeth && p.trig !== null && p.trig >= LP.breakDeg) {
          // the bow falls from the draw the nut and the hooks shared it at to the hooks' own (nothing before the nut's touch)
          const drop = t > LP.tNutTouch ? Math.max(0, heldE + potential(latchedP, lv.th) - potential(freeP, lv.th)) : 0;
          Object.assign(p, { searIn: false, latch: "open", holder: "hooks", dec: true, tOut: t, W0: wNut(t), opens: false, cocked: false });
          p.E_drop += drop;
          setLever(lv, "decock", decockP);
          say(core, step, "decock_start", p, { trigger_deg: p.trig, drop_J: drop });
          return;
        }
        const hd = t < LP.tNutTouch ? "hooks" : t < LP.tTeeth ? "hooks+nut" : "nut";
        if (hd !== p.holder) {
          if (p.holder === "hooks" && hd !== "hooks") say(core, step, "handover_start", p);
          if (hd === "nut") say(core, step, "handover_end", p);
          if (p.holder === "nut" && hd !== "nut") say(core, step, "handover_reverse", p);
          p.holder = hd;
          if (hd === "nut") p.opens = false;
        }
        const ck = lv.th <= stowRad;
        if (ck && !p.cocked) say(core, step, "cocked", p);
        p.cocked = ck;
      }
    },
    asleep: () => true, // the latch moves only with the lever
  };
  return model;
}

// What Play shows for the latch at its state: the pose rule for the stroke the state is on, the forces, the no-model
// columns and markers. trigger held: the trigger at the hand's angle (assumed), the sear not modelled.
export function latchView(LP, p) {
  const t = p.t;
  let st;
  const marks = [];
  if (p.dec) {
    const D = LP.dec;
    return { t_mm: t, no_model: [], nut_deg: look(D, "nut_deg", p.tOut), sear_deg: look(D, "sear_deg", p.tOut), trigger_deg: p.trig ?? 0,
      F_carriage_N: null, F_nut_N: t < p.tOut ? 0 : decNut(LP, t), marks: ["decock"] };
  }
  if (p.searIn && t >= FAR) {
    // the lever on the stow range (cocked, or on its way): the build's latched pose, the state the timeline holds
    // through its stow segment (latch_contact's last pull_away frame; 0.048 deg from the pull-away table's end,
    // TOY-LATCH-TAB's seam)
    st = latchState(LP, LP.near + 1, "pull_away", true);
    Object.assign(st, { t_mm: t, nut_deg: LP.latchedPose.nut_deg, sear_deg: LP.latchedPose.sear_deg, trigger_deg: LP.latchedPose.trigger_deg });
  } else if (p.searIn) {
    if (p.dir === "close" && t <= p.tMin) st = latchState(LP, t, "close", true);
    else {
      st = latchState(LP, t, "pull_away", true, p.tMin > 0 && p.tMin <= LP.near ? p.tMin : null);
      if (p.dir === "close" && t < LP.near && t > p.tMin) marks.push("reapproach");
    }
  } else if (p.dir === "close" && !p.reappr) st = latchState(LP, t, "close", false);
  else {
    st = latchState(LP, t, "pull_away", false, p.tMin);
    if (p.reappr) {
      st.nut_deg = p.kNut;
      marks.push("reapproach");
    }
  }
  if (p.trig !== null && !p.searIn) {
    st.trigger_deg = p.trig;
    if (!st.no_model.includes("sear_deg")) st.no_model.push("sear_deg");
    marks.push(p.blocked ? "trigger_blocks" : "trigger_held");
  }
  if (st.no_model.length) marks.push("sweep");
  st.marks = marks;
  return st;
}
