// TOY-LOADS (Play mode, Gabriel 12-14): the effort rows evaluated live from the loads Play holds. No DOM, no three.js.
//
// Three pieces, each tested against the server (px2_twin/web/3d/test_toy_loads.py):
//   1. the row formula, a port of px2_twin/effort/model.py row_value and px2_twin/twin/effort_timeline.py
//      (sample_loads, _evaluate, _row_values): stress = offset + k * |load|^n (offset absent = 0), u = stress / allowable, on the rows table the
//      answer already ships (payload.effort.rows: k, n, offset, load, allowable, display_allowable). Nothing here sets a k, an n
//      or an allowable. Fed a timeline sample's loads it gives the server's effort block at that sample (1e-9);
//   2. which rows apply, from the CONTACT STATE (who holds the string, the latch, the trigger, the shot clock), not from
//      a phase name: each row's validity (its `phases` as the server placed it) is one of six contact conditions
//      (ROW_GROUPS), and applies(state) says which hold. stateOfSample() reads the contact state of any contract sample
//      (a timeline sample or Play's live one); Play's own models give it directly (playState). Tested to pick the
//      server's rows at every timeline sample;
//   3. Play's load vector: which load each Play model produces in each regime (PLAY_LOADS, the handoff's table), built
//      by LoadVector from the models' own outputs. A load a model does not produce is left out (grey "no value here",
//      never zero); a quasi-static stand-in is marked (≈) with its reason.
// And a peak since the reset (LivePeaks), kept per effort part, with the rows at the peak.

export const LOADS_VERSION = "1.0.0";

// ---------------------------------------------------------------------------------------------- 1. the row formula
// effort_timeline.NAME_MAP (load name, kind, id, field): the test checks it equals the answer's effort.name_map
export const NAME_MAP = [
  ["Tp_N", "scalar", "Tp_N", "value"],
  ["Ts_N", "scalar", "Ts_N", "value"],
  ["axle_N", "force", "pin_load_left", "value_N"],
  ["clamp_N", "force", "tip_on_limb_left", "value_N"],
  ["limb_strain_pct", "scalar", "limb_strain_pct", "value"],
  ["hook_N", "force", "string_on_hooks", "value_N"],
  ["nut_string_N", "force", "string_on_nut", "value_N"],
  ["N_ns_N", "contact", "nut_sear", "normal_force_N"],
  ["N_st_N", "contact", "sear_trigger", "normal_force_N"],
  ["midarm_N", "force", "midarm_on_carriage", "value_N"],
  ["hand_N", "force", "hand_on_lever", "value_N"],
  ["slot_front_N", "contact", "front_pin_slot", "normal_force_N"],
  ["slot_rear_N", "contact", "rear_pin_slot", "normal_force_N"],
];

// effort_timeline._num: a usable number or null (missing, bool, NaN, inf)
const num = (x) => (typeof x === "number" && Number.isFinite(x) ? x : null);

// effort_timeline.sample_loads: {load: {value, source, basis, provenance}} of one contract sample (absent loads left out)
export function sampleLoads(sample) {
  const out = {};
  const forces = {};
  for (const f of sample.forces || []) forces[f.id] = f;
  const contacts = {};
  for (const c of sample.contacts || []) contacts[c.id] = c;
  for (const [load, kind, id, field] of NAME_MAP) {
    let item = kind === "scalar" ? sample.scalars?.[id] : kind === "force" ? forces[id] : contacts[id];
    if (kind === "contact" && item && item.evaluated === false) item = null;
    if (!item) continue;
    const v = num(item[field]);
    if (v === null) continue;
    out[load] = { value: v, source: item.source ?? null, basis: item.basis ?? null, provenance: item.provenance ?? null };
  }
  return out;
}

// effort/model.py row_value, the numbers only: { load_value, stress, u, u_display, reason }
export function rowValue(row, loads) {
  const out = { load_value: null, stress: null, u: null, u_display: null, reason: null };
  let stress;
  if (row.mode === "cases") {
    const c = loads[row.load];
    const key = c === undefined || c === null ? null : c.value;
    out.load_value = key;
    if (key === null) {
      out.reason = `load '${row.load}' absent: this row holds only the source's cases`;
      return out;
    }
    if (!Object.prototype.hasOwnProperty.call(row.cases, key)) {
      out.reason = `not scalable: valid only at ${Object.keys(row.cases).sort()}`;
      return out;
    }
    stress = Number(row.cases[key]);
  } else {
    const val = loads[row.load] ? num(loads[row.load].value) : null;
    out.load_value = val;
    if (val === null) {
      out.reason = `load '${row.load}' absent here`;
      return out;
    }
    stress = Number(row.offset ?? 0) + Number(row.k) * Math.abs(val) ** Number(row.n);
  }
  out.stress = stress;
  if (row.allowable === null || row.allowable === undefined) {
    out.reason = "no allowable in the source: stress shown, no utilisation";
    return out;
  }
  out.u = stress / Number(row.allowable);
  const da = row.display_allowable;
  out.u_display = da ? stress / Number(da) : out.u;
  return out;
}

// effort_timeline._entry
function entry(row, v, loads) {
  const ld = loads[row.load] || {};
  const e = {
    u: v.u, row: row.id, stress: v.stress, allowable: row.allowable, tag: row.tag, unit: row.stress_unit, load: row.load,
    load_value: v.load_value, load_basis: ld.basis ?? null, load_provenance: ld.provenance ?? null,
  };
  if (row.display_allowable) Object.assign(e, { u_display: v.u_display, display_allowable: row.display_allowable, display_basis: row.display_basis ?? null });
  if (ld.mark) Object.assign(e, { marked: true, mark: ld.mark });
  return e;
}
const NONE = (why) => ({ u: null, row: null, stress: null, allowable: null, tag: null, why });

// The effort of one state: the rows that apply (a Set of row ids, or a function row -> bool) on these loads.
// Returns { eff: {part: entry | no-value entry with why "phase" | "load"}, rows: {row id: {u, stress, load_value,
// u_display?}} } exactly as effort_block's samples[i] and sample_rows[i] (the same rows, the same order, the same
// first-largest governing row).
export function evaluate(E, loads, isOn) {
  const on = typeof isOn === "function" ? isOn : (r) => isOn.has(r.id);
  const best = {}; // part -> { u, row, v }
  const valid = new Set();
  const rows = {};
  for (const r of E.rows) {
    if (!on(r)) continue;
    const v = rowValue(r, loads);
    if (v.stress !== null) {
      const o = { u: v.u, stress: v.stress, load_value: v.load_value };
      if (r.display_allowable) o.u_display = v.u_display;
      const ld = loads[r.load];
      if (ld?.mark) Object.assign(o, { marked: true, mark: ld.mark });
      rows[r.id] = o;
    }
    if (r.active === false) continue;
    valid.add(r.part);
    const b = best[r.part];
    if (v.u !== null && (!b || v.u > b.v.u)) best[r.part] = { r, v };
  }
  const eff = {};
  for (const part of E.parts) {
    const b = best[part];
    eff[part] = b ? entry(b.r, b.v, loads) : NONE(valid.has(part) ? "load" : "phase");
  }
  return { eff, rows };
}

// ---------------------------------------------------------------------------------------------- 2. which rows apply
// Each row's validity, as the server placed it (rows[i].phases), is one of these contact conditions. A phase set not
// listed throws: a new placement must be given its contact condition here on purpose (as PHASE_MAP does on the server).
export const ROW_GROUPS = [
  { group: "always", phases: ["return", "catch", "draw", "latch", "stow", "trigger_pull", "release", "launch", "after_shot"],
    when: "every state (the bow's loads: Tp, Ts, axle, clamp, limb strain)" },
  { group: "shot", phases: ["launch", "after_shot"],
    when: "the shot clock runs; a fatigue row (bolt_only) only when a bolt is shot, a dry fire is one event judged on yield" },
  { group: "cocking", phases: ["draw", "latch"],
    when: "the cocking stroke: the string on the carriage hooks (alone or shared with the nut), or the carriage inside the latch's travel window (closing, hand-over, pull-away); not after the string is released" },
  { group: "latched", phases: ["latch", "stow", "trigger_pull", "release"],
    when: "the latch engaged: the carriage inside the latch's travel window, or the nut holding (or having just let go) the string; not once the shot clock runs" },
  { group: "trigger", phases: ["trigger_pull", "release"],
    when: "the trigger pulled (off its rest, by the finger or past the break) while the nut holds or has just let go the string; not once the shot clock runs" },
  { group: "never", phases: [], when: "no state: cases rows and point-result rows (a named design case or a sim's own point, never a sample)" },
];
const GROUP_BY_PHASES = new Map(ROW_GROUPS.map((g) => [g.phases.slice().sort().join(","), g.group]));
export function rowGroup(row) {
  const g = GROUP_BY_PHASES.get((row.phases || []).slice().sort().join(","));
  if (!g) throw new Error(`effort row ${row.id}: phases ${JSON.stringify(row.phases)} have no contact condition (toy/loads.js ROW_GROUPS)`);
  return g;
}

// The contact state: holder brace | hooks | hooks+nut | nut | free; window (the carriage inside latch_contact's travel
// window of the rear stop); nutHolds (the nut holds the string, or has let it go: the sear caught it); pulled (the
// trigger off its rest); shot (the shot sim's clock runs); dry (the shot has no bolt). latch: a name for the strip.
export function applies(st) {
  const onCarriage = st.holder === "hooks" || st.holder === "hooks+nut";
  return {
    always: true,
    shot: !!st.shot,
    cocking: st.holder !== "free" && (onCarriage || st.inWindow),
    latched: !st.shot && (st.inWindow || st.nutHolds),
    trigger: !st.shot && st.nutHolds && st.pulled,
    never: false,
  };
}
export function latchName(st) {
  if (st.shot) return "released";
  if (st.holder === "free") return "releasing";
  if (st.nutHolds) return "latched";
  return st.inWindow ? "closing" : "open";
}

// The contact state of a contract sample (a timeline sample, or Play's live one). W: the latch's travel window (mm),
// the latch pack's manifest near_mm (latch_contact's window). Read from: the string's holder (string_holder, and
// string_handover_phase for the shared hand-over), the latch's travel latch_t_mm, the trigger (its pose: contract
// angle = - latch_contact angle, + = pulled, and the finger force), the shot clock (time_s) and the bolt (bolt_gr).
export function stateOfSample(s, W) {
  const sc = s.scalars || {};
  const h = s.string_holder ?? sc.string_holder?.value ?? null;
  const ho = sc.string_handover_phase?.value;
  const holder = h === "carriage" ? (ho === "carriage+nut" ? "hooks+nut" : "hooks") : h;
  const t = num(sc.latch_t_mm?.value);
  const trig = s.poses?.trigger ? -s.poses.trigger.angle_deg : 0;
  const finger = (s.forces || []).some((f) => f.id === "trigger_finger");
  const shot = num(sc.time_s?.value) !== null;
  const st = {
    holder, inWindow: t !== null && t < W, nutHolds: holder === "nut" || holder === "free",
    pulled: trig > 0 || finger, shot, dry: shot && sc.bolt_gr === undefined,
  };
  st.latch = latchName(st);
  return st;
}

// latch_contact's travel window W (mm): the sim evaluates the latch from the carriage at W from the rear stop (its
// approach starts there, its pull-away ends there; latch_t_mm = W in the latched state it hands on). The server's latch
// rows are placed on latch_contact's frames, so W is that window, read from the latched sample Play holds (the build's
// last stow sample, mode.js latchedTs). The latch's parts themselves move only in its last 8 mm (toy_latch NEAR_MM):
// between 8 mm and W the rows it selects have no load (grey "no value here", why "load").
export function latchWindow(latchedSample) {
  return num(latchedSample?.scalars?.latch_t_mm?.value);
}

// The rows that apply in a state: a predicate on a row.
export function rowsOn(st) {
  const a = applies(st);
  return (r) => a[rowGroup(r)] && !(st.dry && r.bolt_only);
}

// ---------------------------------------------------------------------------------------------- 3. Play's loads
// Which model feeds which load, per regime (the handoff's row-by-row table). own: the model's own output; mark: a
// quasi-static stand-in, shown with ≈ and this reason; none: the model gives no such load: left out (no value here).
export const MARK_FLIGHT = "≈ quasi-static: during the lever's free flight the reduced lever model keeps the bow slaved to the draw (its inertia lumped at the hooks); this is the sims' static value at this draw, the dynamic one is not computed";
export const MARK_HELD = "≈ statics: carriage_statics at this draw in the friction sense of the motion (the lever model gives the hand force live, not the midarm or slot forces)";
export const MARK_STATIC_FRICTION = "≈ statics, upper bound: the trigger is still, so its friction is anywhere between the pull and return senses; each contact shows the larger of its two loads";
export const PLAY_LOADS = [
  // regime, load, how, source
  ["string at brace (stow range, lever held or free)", "Tp_N, Ts_N, axle_N, clamp_N, limb_strain_pct", "own", "the rest sample: draw_force at brace (the bow does not move)"],
  ["string at brace", "hook_N, nut_string_N, N_ns_N, N_st_N, midarm_N, hand_N, slot_front_N, slot_rear_N", "none", "no string load on the carriage or the latch (as the timeline's catch and return samples)"],
  ["lever held, string on the hooks", "Tp_N, Ts_N, axle_N = clamp_N, limb_strain_pct, hook_N", "own", "cocking pack (draw_force, carriage_statics) at the rear-pin x: the reduced model's quasi-static bow"],
  ["lever held, string on the hooks", "hand_N", "own", "the lever model's hand torque / grip radius (the hand spring), live"],
  ["lever held, string on the hooks", "midarm_N, slot_front_N, slot_rear_N", "mark", "cocking pack carriage_statics C, N1, N2 in the motion's friction sense (pull when drawing or still with the hand above mid-band, return otherwise)"],
  ["lever free (snap-back), string on the hooks", "Tp_N, Ts_N, axle_N = clamp_N, limb_strain_pct, hook_N", "mark", "cocking pack at the rear-pin x (the reduced model's bow is slaved to the draw; limb strain is that shape's)"],
  ["lever free (snap-back), string on the hooks", "midarm_N, slot_front_N, slot_rear_N, hand_N", "none", "the 1-DOF lever model gives no internal midarm or slot force, and the hand is off (the lever's bending is no longer the hand's)"],
  ["hand-over (hooks + nut)", "hook_N, nut_string_N", "own", "latch pack: STR-HAND's split (F_carriage_N, F_nut_N)"],
  ["hand-over (hooks + nut)", "Tp_N, Ts_N, axle_N = clamp_N, limb_strain_pct", "own (mark in free flight)", "cocking pack at the draw where draw_force's Tp equals the hand-over's"],
  ["hand-over (hooks + nut)", "midarm_N, slot_front_N, slot_rear_N", "mark (none in free flight)", "carriage_statics x the carriage's share (statics linear in the load)"],
  ["hand-over (hooks + nut)", "hand_N", "own (none in free flight)", "the lever model's hand torque"],
  ["hand-over (hooks + nut)", "N_ns_N, N_st_N", "none", "latch_contact's nut-sear equilibrium is not in the latch pack during the hand-over"],
  ["nut holds the string (cocked, lever anywhere)", "Tp_N, Ts_N, axle_N, clamp_N, limb_strain_pct, nut_string_N", "own", "the build's latched state (the timeline's last stow sample, held: the bow does not move)"],
  ["nut holds the string, trigger moving", "N_ns_N, N_st_N", "own", "trigger pack at the trigger angle in the friction sense of its motion (the trigger model's nut and sear are massless: these are its own contact loads)"],
  ["nut holds the string, trigger still (held, or stopped by friction)", "N_ns_N, N_st_N", "mark", "trigger pack at the trigger angle, for each contact the larger of the pull and return senses (static friction: anywhere between them); untouched at rest: latch_contact's own values, unmarked"],
  ["nut holds the string", "hook_N, midarm_N, hand_N, slot_front_N, slot_rear_N", "none", "no string on the hooks: carriage_statics does not apply (as the timeline's stow samples)"],
  ["shot running (replay of the shot sim)", "Tp_N, Ts_N, axle_N (pin_N), clamp_N, limb_strain_pct", "own", "the shot pack: shot_dynamics' own series (limb strain from the bow table on beta, held at brace past brace)"],
  ["shot running", "hook_N, nut_string_N, N_ns_N, N_st_N, midarm_N, hand_N, slot_front_N, slot_rear_N", "none", "the shot sim has no carriage or latch loads; the release replay (TRIG-STOPS) gives no contact loads"],
  ["shot run maxima (peak since reset)", "Tp_N, Ts_N, axle_N, clamp_N", "own", "the shot pack's headline ShotRow peaks, folded in once the replay passes their time (the server's point result)"],
  ["after a shot's run (display blend to rest)", "Tp_N, Ts_N, axle_N, clamp_N, limb_strain_pct", "own", "the run's last record (the ring-down's end), as the replayed scalars stay; the blend moves the drawing only"],
  ["after a dry fire's run (display settle)", "all", "none", "the dry fire's model ends there: nothing is fed until the bow is at rest"],
  ["a break that shot nothing (carriage in the shot's way, or its pack not loaded) or still waits for its pack", "Tp_N, Ts_N, axle_N, clamp_N, nut_string_N, limb_strain_pct", "own", "nothing was fired: the nut still holds the string, as before the break; no nut-sear or sear-trigger load until the trigger is back at rest"],
];

// A load vector built in place (one object per Play session, cleared every frame).
export class LoadVector {
  constructor() {
    this.L = {};
  }
  clear() {
    for (const k of Object.keys(this.L)) delete this.L[k];
    return this;
  }
  put(name, value, source, { basis = "derived", provenance = "simulated", mark = null } = {}) {
    const v = num(value);
    if (v === null) return this; // a missing value stays missing (grey), never zero
    this.L[name] = { value: v, source, basis, provenance, ...(mark ? { mark } : {}) };
    return this;
  }
  // the loads of a contract sample (NAME_MAP), some of them only, marked if asked
  fromSample(s, names = null, opts = {}) {
    const all = sampleLoads(s);
    for (const [k, v] of Object.entries(all)) {
      if (names && !names.includes(k)) continue;
      this.L[k] = { ...v, ...(opts.mark ? { mark: opts.mark } : {}) };
    }
    return this;
  }
}

// The four loads of the bow from a cocking-table row (draw_force's names: Tp_N, Ts_N, axle_load_x/y_N; the loading
// axle load is also the clamp load, as the timeline's _pin_tip_forces: hypot(Fx, Fy) on both)
export const BOW_LOADS = ["Tp_N", "Ts_N", "axle_N", "clamp_N", "limb_strain_pct"];
export function putBowRow(V, T, row, src, mark = null) {
  const c = (k) => (T.cols[k] ? row[T.cols[k].off] : null);
  const ax = Math.hypot(c("axle_load_x_N"), c("axle_load_y_N"));
  V.put("Tp_N", c("Tp_N"), src, { mark });
  V.put("Ts_N", c("Ts_N"), src, { mark });
  V.put("axle_N", ax, `${src} (hypot of axle_load_x/y_N, quasi-static)`, { mark });
  V.put("clamp_N", ax, `${src} (= the axle load in loading, no inertia)`, { mark });
  V.put("limb_strain_pct", c("limb_strain_pct"), src, { mark });
  return V;
}

// Play's contact state, from its own models (mode.js): the same record as stateOfSample.
export function playState({ holder, t, W, searIn, fired, blocked, shotRunning, dry, trigHeld, trigDeg }) {
  const h = fired && !blocked ? "free" : holder;
  const st = {
    holder: h, inWindow: !fired && t !== null && t < W, nutHolds: h === "free" || (holder === "nut" && !!searIn),
    pulled: !!trigHeld || trigDeg > 0, shot: !!shotRunning, dry: !!shotRunning && !!dry,
  };
  st.latch = latchName(st);
  return st;
}

// ---------------------------------------------------------------------------------------------- peak since reset
export class LivePeaks {
  constructor() {
    this.reset();
  }
  reset() {
    this.peaks = {}; // part -> entry + at
    this.rows = {}; // part -> the rows of the evaluation that gave the peak
    this.serial = (this.serial || 0) + 1;
  }
  // one evaluated state (evaluate's result) at `at` ({ kind: "play", t_s, state } or { kind: "point_result", ... })
  keep(res, at) {
    let changed = false;
    for (const [part, e] of Object.entries(res.eff)) {
      if (typeof e.u !== "number") continue;
      const cur = this.peaks[part];
      if (!cur || e.u > cur.u) {
        this.peaks[part] = { ...e, at };
        this.rows[part] = res.rows;
        changed = true;
      }
    }
    if (changed) this.serial++;
    return changed;
  }
  governing() {
    let g = null;
    for (const [part, e] of Object.entries(this.peaks)) if (!g || e.u > g.u) g = { part, ...e };
    return g;
  }
}

// The shot's run maxima (the pack's headline ShotRow, as the server's POINT_MAP) passed by time t_ms: the loads of the
// rows placed on the shot_dynamics point result
export const SHOT_POINTS = [["Tp_peak_N", "Tp_peak_t_ms", "Tp_N"], ["Ts_peak_N", "Ts_peak_t_ms", "Ts_N"],
  ["axle_peak_N", "axle_peak_t_ms", "axle_N"], ["clamp_peak_N", "clamp_peak_t_ms", "clamp_N"]];
export function shotPointLoads(headlineRow, tMs, src) {
  const V = new LoadVector();
  for (const [k, kt, load] of SHOT_POINTS) {
    const v = num(headlineRow?.[k]), at = num(headlineRow?.[kt]);
    if (v === null || at === null || tMs < at) continue;
    V.put(load, v, `${src}: run maximum ${k} at ${at} ms (the sim's own ShotRow)`);
  }
  return V.L;
}

// The block EffortView.setLive takes: the server block's own shape for one live sample, plus the peaks since reset.
export function liveBlock(res, peaks, state) {
  return { live: true, state, samples: [res.eff], sample_rows: [res.rows], peaks: peaks.peaks, peak_rows: peaks.rows, governing: peaks.governing() };
}
