// TOY-FE (Play mode, Gabriel 12-14): the FE stress colours follow the loads Play holds. No DOM, no three.js.
//
// Three pieces, each tested against the server (px2_twin/web/3d/test_toy_fe.py):
//   1. the load-to-uniform maths, a port of px2_twin/twin/fe_fields.py (evaluate_field_scale and the per-mode branches
//      of compute_fe_scales: linear scale with its ratio check, the latch / carriage / approximate / dry-fire rules,
//      superposition weights, moving-load pins) and px2_twin/twin/plate_loads.py (the lever-pivot load on the outer
//      plates). Fed a timeline sample and its loads, fieldEntry() gives the server's scales entry for that field at that
//      sample (scale, weights, pins, status, reason). Nothing here sets a reference load, an allowable or a factor: they
//      are the catalogue's (/api/fe_fields);
//   2. which field group applies (latched / shot / dry fire, the limb state, the rear-stop state), from the CONTACT
//      STATE (toy/loads.js stateOfSample / playState) and the bow's own scalars, never a phase name: feSample() builds
//      the one-sample payload FEStressView's phase rules (targetGroup, pickSummary, limbFieldAt, atRearStop) read;
//   3. the live peak u of the multi-load fields from the data the page holds: superposed fields exact over the page's
//      vertices (supPeak, the server's gram / peak_u), moving fields over a candidate set of vertices (mvPeak, an
//      estimate below the server's exact peak; the bound measured at the timeline samples is in
//      docs/handoffs/TOY-FE.md).
// Linear fields' u is exact (u_ref x scale, the server's own expression).

export const FE_LIVE_VERSION = "1.0.0";

const num = (x) => (typeof x === "number" && Number.isFinite(x) ? x : null);
// Python round(x, n) and f"{x:.nf}": correctly rounded on the exact binary value, as toFixed is, except on an EXACT
// binary tie (e.g. 212.8125 N to 3 decimals), where Python rounds half to even and toFixed rounds away from zero
// (12-18 merge: three trigger fields' live_load_N read 212.813 vs the server's 212.812). toFixed(100) is the exact
// decimal expansion of the double for every magnitude a tie at n <= 6 decimals can have.
export function pyFixed(x, n) {
  if (!Number.isFinite(x)) return String(x);
  const s = x.toFixed(n);
  const ex = Math.abs(x).toFixed(100), dot = ex.indexOf(".");
  const tail = ex.slice(dot + 1 + n);
  if (!/^50*$/.test(tail)) return s; // not an exact tie
  const kept = ex.slice(0, dot + 1 + n).replace(/\.$/, "");
  if (Number(kept.slice(-1)) % 2 === 1) return s; // odd: away from zero is the even neighbour
  return (x < 0 || Object.is(x, -0) ? "-" : "") + kept; // even: truncate
}
export const pyRound = (x, n) => Number(pyFixed(x, n));
const fmt = (x, n) => pyFixed(x, n); // Python f"{x:.nf}"

// ---------------------------------------------------------------------------------------------- the FE loads
// effort_timeline.NAME_MAP's loads of a sample (loads.js sampleLoads, passed in) plus fe_sample_loads' rule: on the
// rear-stop samples the limb strain is draw_force's over-travel strain
export function feSampleLoads(sample, sampleLoads) {
  const ld = sampleLoads(sample);
  if (!("limb_strain_pct" in ld)) {
    const x = sample?.scalars?.limb_strain_overtravel_pct;
    const v = x && typeof x === "object" ? x.value : x;
    if (typeof v === "number" && Number.isFinite(v) && v > 0) {
      ld.limb_strain_pct = { value: v, source: x && typeof x === "object" ? x.source ?? null : null,
        basis: "limb_strain_overtravel_pct (draw_force over-travel)", provenance: null };
    }
  }
  return ld;
}

// ---------------------------------------------------------------------------------------------- plate_loads.py
export const PIVOT_XZ = [-229.887, 6.0];
const CP0 = [-144.1332, -4.5493];
const G0 = [-13.3514, -4.186];
const A_G = Math.atan2(G0[1] - PIVOT_XZ[1], G0[0] - PIVOT_XZ[0]) - Math.atan2(CP0[1] - PIVOT_XZ[1], CP0[0] - PIVOT_XZ[0]);
export const DERIVED = ["lever_pivot_per_outplate_N", "lever_pivot_angle_deg_B"];
const copysign = (a, b) => (b < 0 || Object.is(b, -0) ? -Math.abs(a) : Math.abs(a));

export function leverPivotOnPlates(sample) {
  if (!sample) return null;
  const sc = sample.scalars || {};
  let m = null;
  for (const f of sample.forces || []) if (f.id === "midarm_on_carriage") m = f;
  if (!m || !("carriage_lever_angle_deg" in sc) || !("carriage_hand_N" in sc)) return null;
  const C = Number(m.value_N), Q = [Number(m.point_B?.[0]), Number(m.point_B?.[2])];
  const u = [-Number(m.direction_B?.[0]), -Number(m.direction_B?.[2])];
  const a = (Number(sc.carriage_lever_angle_deg?.value) * Math.PI) / 180;
  const hand = Number(sc.carriage_hand_N?.value);
  if (![C, Q[0], Q[1], u[0], u[1], a, hand].every(Number.isFinite)) return null;
  const P = PIVOT_XZ, qp = [Q[0] - P[0], Q[1] - P[1]];
  let best = null;
  for (const sg of [1.0, -1.0]) {
    const e = [Math.cos(a), sg * Math.sin(a)];
    const den = u[0] * e[1] - u[1] * e[0];
    if (Math.abs(den) < 1e-12) continue;
    const t = (qp[0] * e[1] - qp[1] * e[0]) / den;
    const J = [Q[0] - t * u[0], Q[1] - t * u[1]];
    if (t > 0 && (J[0] - P[0]) * e[0] + (J[1] - P[1]) * e[1] > 0 && (best === null || t < best[0])) best = [t, J];
  }
  if (best === null) return null;
  const J = best[1];
  const Cv = [C * u[0], C * u[1]];
  const jp = [J[0] - P[0], J[1] - P[1]];
  const ag = Math.atan2(jp[1], jp[0]) + A_G;
  const hPerp = [-Math.sin(ag), Math.cos(ag)];
  const mC = jp[0] * Cv[1] - jp[1] * Cv[0];
  const hs = -copysign(hand, mC);
  return [Cv[0] + hs * hPerp[0], Cv[1] + hs * hPerp[1]];
}

const pyMod360 = (x) => { const r = x % 360.0; return r < 0 ? r + 360.0 : r; };
export function derivedScalar(sample, name) {
  if (!DERIVED.includes(name)) return null;
  const F = leverPivotOnPlates(sample);
  if (F === null) return null;
  if (name === "lever_pivot_per_outplate_N") return 0.5 * Math.hypot(F[0], F[1]);
  return pyMod360((Math.atan2(F[1], F[0]) * 180) / Math.PI);
}

// ---------------------------------------------------------------------------------------------- fe_fields.py
const scalarOf = (sc) => (sc && typeof sc === "object" && sc.value !== null && sc.value !== undefined ? Number(sc.value) : null);
const fin = (v) => (v !== null && Number.isFinite(v) ? v : null);

export function sampleCoord(sample, name, loads = null) {
  if (!name) return null;
  if (DERIVED.includes(name)) return derivedScalar(sample, name);
  if (sample) {
    if (sample.coord_name === name && sample.coord_value !== null && sample.coord_value !== undefined) return fin(Number(sample.coord_value));
    const v = scalarOf(sample.scalars?.[name]);
    if (v !== null) return fin(v);
    if (name === "rear_pin_x_B") {
      const o = sample.poses?.carriage?.origin_B;
      if (Array.isArray(o) && o.length >= 1 && o[0] !== null && o[0] !== undefined) return fin(Number(o[0]));
    }
  }
  if (loads && name in loads) {
    const it = loads[name];
    const raw = it && typeof it === "object" ? it.value : it;
    if (raw !== null && raw !== undefined) return fin(Number(raw));
  }
  return null;
}

export function sampleScalar(sample, loads, name) {
  if (!name) return null;
  if (DERIVED.includes(name)) return derivedScalar(sample, name);
  if (sample) {
    const v = scalarOf(sample.scalars?.[name]);
    if (v !== null) return fin(v);
  }
  if (name in loads) {
    const it = loads[name];
    const raw = it && typeof it === "object" ? it.value : it;
    if (raw !== null && raw !== undefined) return fin(Number(raw));
  }
  return null;
}

// off_the_nut: the string puts no load on the nut. While hooks and nut share it (holder "carriage", hand-over and letting
// down) the nut's share is its load (TWINCODE-2)
function offTheNut(sample, loads) {
  const h = sample?.string_holder;
  return h !== null && h !== undefined && h !== "nut" && !(h === "carriage" && Number(loads.nut_string_N?.value ?? 0) > 0);
}

// _moving_pins_for_sample: [[q, force], ...] (unrounded)
export function movingPins(scaling, sample, loads) {
  const pins = [];
  for (const ld of scaling.loads || []) {
    const f = ld.force || {};
    if (f.scalar === "nut_string_N" && offTheNut(sample, loads)) continue;
    const val = sampleScalar(sample, loads, f.scalar);
    if (val === null || val === 0.0) continue;
    const sign = f.sign ?? "positive";
    if (sign === "positive" && val <= 0.0) continue;
    if (sign === "negative" && val >= 0.0) continue;
    const force = Math.abs(val) * Number(f.scale ?? 1.0) + Number(f.offset_N ?? 0.0);
    if (force <= 0.0) continue;
    const path = ld.path || {};
    const s0 = Number(path.station0 ?? 0), n = Math.trunc(Number(path.n ?? 1)), step = Number(path.step_mm ?? 0.0);
    const p = ld.position;
    let q;
    if (n <= 1 || step === 0.0 || !p || typeof p !== "object" || !p.coord) q = s0;
    else {
      const c = sampleCoord(sample, p.coord, loads);
      if (c === null) continue;
      const pos = c + Number(p.offset_mm ?? 0.0);
      const qRaw = s0 + (pos - Number(path.p0_mm)) / step;
      const lo = s0, hi = s0 + (n - 1);
      if (qRaw < lo - 0.5 || qRaw > hi + 0.5) continue;
      q = Math.min(Math.max(qRaw, lo), hi);
    }
    pins.push([q, force]);
  }
  return pins;
}

export function movingEntryFromPins(pins, uPeak, validUMax, refVal, uRef) {
  if (!pins.length) {
    return { scale: 1.0, pins: [], live_load_N: null, ref_load_N: refVal, u_peak_live: pyRound(uRef, 4), status: "no_load",
      reason: "no live pin load in this phase: showing the reference position" };
  }
  const past = uPeak !== null && uPeak > validUMax;
  return { scale: 1.0, pins: pins.map(([q, f]) => [pyRound(q, 6), pyRound(f, 6)]), live_load_N: null, ref_load_N: refVal,
    u_peak_live: uPeak === null ? null : pyRound(uPeak, 4), status: past ? "past_yield" : "scaled",
    reason: past ? "linear extrapolation past yield" : "moving load: pins at the live positions" };
}

// PLAY-CONTACT-FREEZE: the entry of a moving field whose pins are live but whose peak cannot be given yet: no number (the
// page shows "being prepared", fe_stress.js), never the reference field's. drawn: the page holds the field's moving lines,
// so the colours are already the live ones.
export const peakPending = (e, drawn) => ({ ...e, peak_pending: true,
  reason: drawn ? `${e.reason}; the peak is being prepared` : "moving load: the field's moving data has not loaded yet, the colours are its reference picture until then; the peak is being prepared" });

const FREE_HOLDERS = ["brace", "free"];
export function movingNoPin(entry, sample) {
  if ((entry.pins && entry.pins.length) || !sample) return entry;
  const h = sample.string_holder;
  if (FREE_HOLDERS.includes(h)) return { ...entry, scale: 0.0, u_peak_live: 0.0, live_load_N: 0.0, reason: `no pin load: the string is ${h}, off the carriage and the nut - rest colour` };
  if (h === "nut") return { ...entry, reason: "approximate: no pin load modelled while the nut holds the string; the field's reference picture (its cocking load), not this sample's load" };
  if (h === "carriage") return { ...entry, reason: "approximate: the sims give no carriage load at this sample (rear-stop range gap); the field's reference picture (its cocking load), not this sample's load" };
  return entry;
}

export const REVERSED_REASON = "load direction reversed: field not valid for this sample";
export const NO_TENSOR_REASON = "multi-load field without basis tensors: shown at its baked load";

export function superpositionWeights(scaling, loads) {
  const w = [];
  let present = false;
  const rev = [];
  for (const b of scaling.basis || []) {
    const mix = b.mix;
    if (mix && typeof mix === "object" && Object.keys(mix).length) {
      if (Object.keys(mix).every((c) => c in loads)) {
        present = true;
        let s = 0;
        for (const [c, k] of Object.entries(mix)) s += Number(k) * Math.abs(Number(loads[c].value)); // Python sum(): left to right, from 0
        w.push(pyRound(s, 6));
      } else w.push(0.0);
      continue;
    }
    const ch = b.channel, ref = Number(b.ref_load_N);
    if (ch in loads && ref > 0) {
      present = true;
      const val = Number(loads[ch].value);
      if (b.signed) w.push(pyRound(val / ref, 6));
      else {
        if (val < 0.0 && Math.abs(val) > 1e-9 * ref) rev.push(ch);
        w.push(pyRound(Math.abs(val) / ref, 6));
      }
    } else w.push(0.0);
  }
  return [w, present, rev];
}

export function superpositionEntry(scaling, weights, present, rev, uPeak, uRef, hasTensors) {
  const valid = Number(scaling.valid_u_max ?? 1.0);
  if (!present) {
    return { scale: 1.0, weights: (scaling.basis || []).map((b) => Number(b.ref_weight ?? 1.0)), live_load_N: null, ref_load_N: null,
      u_peak_live: pyRound(uRef, 4), status: "no_load", reason: "no live superposition loads in this phase — showing baked reference" };
  }
  const maxW = weights.length ? Math.max(...weights.map(Math.abs)) : 1.0;
  if (!hasTensors) return { scale: pyRound(maxW, 6), weights, live_load_N: null, ref_load_N: null, u_peak_live: pyRound(uRef, 4), status: "not_scalable", reason: NO_TENSOR_REASON };
  if (rev.length) return { scale: pyRound(maxW, 6), weights, live_load_N: null, ref_load_N: null, u_peak_live: null, status: "ratio_drift", reason: REVERSED_REASON };
  const up = uPeak === null ? null : uPeak;
  const past = up !== null && up > valid;
  return { scale: pyRound(maxW, 6), weights, live_load_N: null, ref_load_N: null, u_peak_live: up === null ? null : pyRound(up, 4),
    status: past ? "past_yield" : "scaled", reason: past ? "linear extrapolation past yield" : "linear superposition weights" };
}

const LATCH_CHANNELS = ["N_ns_N", "N_st_N", "nut_string_N"];
export function latchUnloaded(ch, loads, sample) {
  if (!LATCH_CHANNELS.includes(ch)) return null;
  if (!(ch in loads)) return `latch unloaded: no ${ch} in this phase (sear not holding the nut) - rest colour`;
  if (ch === "nut_string_N" && offTheNut(sample, loads)) {
    return `latch unloaded: the string is off the nut (string holder '${sample.string_holder}') - rest colour`;
  }
  return null;
}
const refRound3 = (ref) => (typeof ref === "number" ? pyRound(ref, 3) : null);
export const unloadedEntry = (ref, why) => ({ scale: 0.0, live_load_N: 0.0, ref_load_N: refRound3(ref), u_peak_live: 0.0, status: "unloaded", reason: why });
export const noDataEntry = (ref, why) => ({ scale: null, live_load_N: null, ref_load_N: refRound3(ref), u_peak_live: null, status: "no_load", reason: why, no_data: true });

const CARRIAGE_CHANNELS = ["hook_N", "midarm_N", "hand_N", "slot_front_N", "slot_rear_N"];
const OFF_CARRIAGE_HOLDERS = ["brace", "free", "nut"];
function absentChannelEntry(ch, ref, sample) {
  const h = sample?.string_holder;
  if (h === null || h === undefined) return null;
  if (CARRIAGE_CHANNELS.includes(ch) && OFF_CARRIAGE_HOLDERS.includes(h)) {
    return unloadedEntry(ref, `carriage chain unloaded: the string is ${h === "nut" ? "on the nut" : h}, off the hooks (no ${ch}) - rest colour`);
  }
  return noDataEntry(ref, `no data: the sims give no ${ch} at this sample (string holder '${h}', a range gap) - part shown without FE colour`);
}

const uRefOf = (sum) => Number(sum.governing_peak?.twin_u || 0.0);
// fe_fields._approx_follow skips the limbs' beam fields (meta field_kind "beam"); the catalogue summary does not carry
// field_kind, its fe_case does: "beam:<results file>:<state>" on exactly those fields (211 meta files checked 12-19)
export const isBeamField = (sum) => sum.field_kind === "beam" || String(sum.fe_case || "").startsWith("beam:");

function approxFollow(sum, loads, sample) {
  const sc = sum.scaling || {};
  if (sc.mode !== "none" || isBeamField(sum) || sum.case_group === "dry_fire" || !sample || sample.string_holder === null || sample.string_holder === undefined) return null;
  const ch = sc.channel, ref = sc.ref_load_N;
  if (!ch) {
    if ((sc.unloaded_holders || []).includes(sample.string_holder)) return unloadedEntry(ref, `unloaded: ${sc.unloaded_note || "no load at this string holder"} - rest colour`);
    return noDataEntry(ref, `no data: ${sc.note || "the load has no twin channel"}`);
  }
  if (typeof ref !== "number" || ref <= 0) return null;
  const uRef = uRefOf(sum), valid = Number(sc.valid_u_max ?? 1.0);
  if (uRef > valid) return null;
  if (!(ch in loads)) return absentChannelEntry(ch, ref, sample);
  const live = Math.abs(Number(loads[ch].value)), f = live / ref;
  return { scale: pyRound(f, 6), live_load_N: pyRound(live, 3), ref_load_N: pyRound(ref, 3), u_peak_live: pyRound(uRef * f, 4),
    status: uRef * f > valid ? "past_yield" : "approximate", reason: `approximate: nonlinear contact baked at ${fmt(ref, 1)} N, scaled ${fmt(f, 2)}x with live ${ch}` };
}

export function dryFireFollow(sum, entry, loads) {
  if (entry.status !== "not_scalable") return entry;
  const sc = sum.scaling || {};
  const ch = sc.channel, ref = sc.ref_load_N;
  if (!ch || typeof ref !== "number" || ref <= 0) return entry;
  if (!(ch in loads)) return unloadedEntry(ref, `dry fire: no live ${ch} at this sample - rest colour`);
  const uRef = uRefOf(sum), valid = Number(sc.valid_u_max ?? 1.0);
  const live = Math.abs(Number(loads[ch].value)), f = live / ref;
  if (uRef > valid) return { ...entry, live_load_N: pyRound(live, 3), reason: `elastic-plastic, baked at ${fmt(ref, 1)} N (not scaled); shown where the linear shot field passes yield` };
  const uLive = uRef * f;
  return { scale: pyRound(f, 6), live_load_N: pyRound(live, 3), ref_load_N: pyRound(ref, 3), u_peak_live: pyRound(uLive, 4),
    status: uLive > valid ? "past_yield" : "approximate", reason: `approximate: baked at ${fmt(ref, 1)} N, scaled ${fmt(f, 2)}x with live ${ch} (dry fire, follows the load)` };
}

// evaluate_field_scale, the linear / baked / v1.0 branches (the moving and superposition fields go through fieldEntry)
export function evaluateLinear(sum, loads, sample) {
  const sc = sum.scaling;
  const lin = !!sum.scales_linearly;
  const uRef = uRefOf(sum);
  const isObj = sc && typeof sc === "object";
  if (!lin || (isObj && sc.mode === "none")) {
    const ref = isObj ? sc.ref_load_N : null;
    const why = isObj && sc.channel ? latchUnloaded(sc.channel, loads, sample) : null;
    if (why) return unloadedEntry(ref, why);
    const follow = isObj ? approxFollow(sum, loads, sample) : null;
    if (follow !== null) return follow;
    const refTxt = typeof ref === "number" ? fmt(ref, 1) : "reference";
    return { scale: 1.0, live_load_N: null, ref_load_N: typeof ref === "number" ? ref : null, u_peak_live: pyRound(uRef, 4), status: "not_scalable", reason: `baked at ${refTxt} N (nonlinear — not scaled)` };
  }
  if (!isObj) return { scale: 1.0, live_load_N: null, ref_load_N: null, u_peak_live: pyRound(uRef, 4), status: "exact", reason: "v1.0 baked field (no scaling block)" };
  const valid = Number(sc.valid_u_max ?? 1.0);
  if (sc.mode !== "linear") return { scale: 1.0, live_load_N: null, ref_load_N: null, u_peak_live: pyRound(uRef, 4), status: "not_scalable", reason: `unknown scaling mode '${sc.mode}' (nonlinear — not scaled)` };
  const ch = sc.channel, ref = Number(sc.ref_load_N);
  const why = latchUnloaded(ch, loads, sample);
  if (why) return unloadedEntry(ref, why);
  if (!(ch in loads)) {
    const a = absentChannelEntry(ch, ref, sample);
    if (a !== null) return a;
    return { scale: 1.0, live_load_N: null, ref_load_N: pyRound(ref, 3), u_peak_live: pyRound(uRef, 4), status: "no_load", reason: `no live ${ch} in this phase — showing baked reference` };
  }
  const live = Math.abs(Number(loads[ch].value));
  const scale = ref > 0 ? live / ref : 1.0;
  const uLive = uRef * scale;
  let drifted = false;
  const rc = sc.ratio_check;
  if (rc && typeof rc === "object" && rc.other_channel in loads && live > 1e-9) {
    const other = Math.abs(Number(loads[rc.other_channel].value));
    const actual = other / live, rr = Number(rc.ref_ratio), tol = Number(rc.tol ?? 0.15);
    drifted = Math.abs(rr) > 1e-12 ? Math.abs(actual - rr) / Math.abs(rr) > tol : Math.abs(actual - rr) > tol;
  }
  let status, reason;
  if (uLive > valid) [status, reason] = ["past_yield", "linear extrapolation past yield"];
  else if (drifted) [status, reason] = ["ratio_drift", "approximate (load ratio shifted)"];
  else if (Math.abs(scale - 1.0) <= 0.01) [status, reason] = ["exact", "at reference load"];
  else [status, reason] = ["scaled", `linearly scaled (${fmt(scale, 2)}x from ${fmt(ref, 1)} N)`];
  return { scale: pyRound(scale, 6), live_load_N: pyRound(live, 3), ref_load_N: pyRound(ref, 3), u_peak_live: pyRound(uLive, 4), status, reason };
}

// The tensors the server's live peak needs exist (superposition_gram is not None): the catalogue lists the basis files
export const hasTensors = (sum) => !!((sum.urls?.basis?.length || sum.display_mesh?.urls?.basis?.length) && typeof sum.allowable_MPa === "number" && sum.allowable_MPa > 0);

// One field's entry at one sample, as compute_fe_scales' samples[i]. opts: { dry (the run is a dry fire),
// peakSup(sum, weights) -> u | null, peakMv(sum, pins) -> u | null (the live peaks; null: not available here) }.
export function fieldEntry(sum, sample, loads, opts = {}) {
  const sc = sum.scaling && typeof sum.scaling === "object" ? sum.scaling : {};
  const lin = !!sum.scales_linearly;
  if (lin && sc.mode === "moving") {
    const pins = movingPins(sc, sample, loads);
    const ref = sc.ref_load_N;
    const refVal = typeof ref === "number" ? pyRound(ref, 3) : null;
    const up = pins.length ? (opts.peakMv ? opts.peakMv(sum, pins) : null) : 0.0;
    return movingNoPin(movingEntryFromPins(pins, up, Number(sc.valid_u_max ?? 1.0), refVal, uRefOf(sum)), sample);
  }
  if (lin && sc.mode === "superposition") {
    const [w, present, rev] = superpositionWeights(sc, loads);
    const tens = hasTensors(sum);
    const up = tens && present && !rev.length ? (opts.peakSup ? opts.peakSup(sum, w) : null) : null;
    const e = superpositionEntry(sc, w, present, rev, up, uRefOf(sum), tens);
    if (e.status === "no_load" && !e.no_data && sample && sample.string_holder !== null && sample.string_holder !== undefined) {
      return noDataEntry(null, `no data: the sims give none of this field's loads at this sample (string holder '${sample.string_holder}', a range gap)`);
    }
    return e;
  }
  const e = evaluateLinear(sum, loads, sample);
  return opts.dry && sum.case_group === "dry_fire" ? dryFireFollow(sum, e, loads) : e;
}

// The scales block for one live sample, in /api/fe_fields/scale's shape: { live: true, fields: { id: { samples: [entry],
// peak: entry } } } (FEStressView.scaleFor reads samples[0])
export function liveScales(catalog, sample, loads, opts = {}) {
  const fields = {};
  for (const f of catalog?.fields || []) {
    const e = fieldEntry(f, sample, loads, opts);
    fields[f.id] = { samples: [e], peak: e };
  }
  return { live: true, fields };
}

// ---------------------------------------------------------------------------------------------- 3. live peaks
// von Mises of a 6-vector (xx yy zz xy yz zx), as fe_fields.vm_of
const vm6 = (t) => {
  const d0 = t[0] - t[1], d1 = t[1] - t[2], d2 = t[2] - t[0];
  return Math.sqrt(0.5 * (d0 * d0 + d1 * d1 + d2 * d2) + 3 * (t[3] * t[3] + t[4] * t[4] + t[5] * t[5]));
};
const halfOf = (h) => {
  const s = h & 0x8000 ? -1 : 1, e = (h & 0x7c00) >> 10, f = h & 0x03ff;
  if (e === 0) return s * 6.103515625e-5 * (f / 1024);
  if (e === 31) return f ? NaN : s * Infinity;
  return s * 2 ** (e - 15) * (1 + f / 1024);
};
// every half-float value once: supGram decodes 6 K per vertex when a superposed field lands (PLAY-FIRST-PULL-SMOOTH)
const half = Float64Array.from({ length: 65536 }, (_, h) => halfOf(h));
// <a, b>_M with vM^2(s) = s^T M s (fe_fields._M: 1 / -0.5 on the normal block, 3 on the shears)
const dotM = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2] - 0.5 * (a[0] * b[1] + a[1] * b[0] + a[1] * b[2] + a[2] * b[1] + a[0] * b[2] + a[2] * b[0])
  + 3 * (a[3] * b[3] + a[4] * b[4] + a[5] * b[5]);

// Superposed field, EXACT over the vertices the page holds (fe_fields.gram / peak_u): the K x K products <s_i, s_j>_M of
// every kept vertex (finite and not flagged not-converged: the server's kept-vertex mask; held faces, flag 2, are kept as
// the server keeps them unless the field lists held_vertices, which no superposed field does) built once
// per basis record from its half-float bits (fe_stress.js basisTextureFromBits layout), then per call one small sum
// per vertex. Cached on the record.
export function supGram(basis, flags) {
  if (basis._gram) return basis._gram;
  const K = basis.K, n = basis.n, d = basis.bits, P = (K * (K + 1)) / 2;
  const G = new Float32Array(n * P), s = Array.from({ length: K }, () => new Float64Array(6));
  let m = 0;
  for (let v = 0; v < n; v++) {
    if (flags && flags[v] === 1) continue; // not converged (flag 2, a held face, stays: the server masks only the listed ones)
    let ok = true;
    for (let k = 0; k < K && ok; k++) {
      const o = 4 * (v * 2 * K + 2 * k);
      for (let c = 0; c < 3; c++) { s[k][c] = half[d[o + c]]; s[k][3 + c] = half[d[o + 4 + c]]; }
      for (let c = 0; c < 6; c++) if (!Number.isFinite(s[k][c])) ok = false;
    }
    if (!ok) continue;
    let p = 0;
    for (let i = 0; i < K; i++) for (let j = i; j < K; j++) G[m * P + p++] = (i === j ? 1 : 2) * dotM(s[i], s[j]);
    m++;
  }
  basis._gram = { G, n: m, P, K };
  return basis._gram;
}
export function supPeak(basis, flags, weights) {
  if (!basis?.bits) return null;
  const g = supGram(basis, flags), { G, P, K } = g, phi = new Float64Array(P);
  let p = 0;
  for (let i = 0; i < K; i++) for (let j = i; j < K; j++) phi[p++] = weights[i] * weights[j];
  let best = 0;
  for (let v = 0; v < g.n; v++) {
    let u2 = 0;
    for (let q = 0; q < P; q++) u2 += phi[q] * G[v * P + q];
    if (u2 > best) best = u2;
  }
  return Math.sqrt(best) * basis.invAllow;
}

// Moving field: the peak over a candidate set of vertices. Built once per moving record: every kept vertex is decoded
// (fe_moving.js mvLines, in chunks) and evaluated for a unit pin at every `stride`-th station of every load path; the
// `top` highest vertices of each such pin, and the record's outline lines, are the candidates. Per call: mvU over the
// candidates with the live pins. An estimate (a pin set mixing several paths may peak elsewhere): its gap to the
// server's exact peak is measured at the timeline samples (docs/handoffs/TOY-FE.md). mvLines and mvU are passed in.
//
// Play's first-contact freeze (Gabriel 12-21, "the very first time the carriage hits the string, the whole twin freezes
// for 10 sec"): this build takes about 5 s per record on the main thread. mvCandidateVerts is the same work on the
// record's plain data (mvSource), so toy/fe_cand_worker.js runs it off the main thread while Play is up and
// mvCandidatesSetSteps stores its answer: the same vertices, decoded by the same mvLines, as the synchronous path below.
// PLAY-CONTACT-FREEZE: Play never takes the synchronous path (toy/fe_cand.js: the worker, else mvCandidateSteps in slices
// of a few ms); it stays for the checks. The vertices do not depend on `chunk`: each probe sees them in rising order.
export const mvSource = (mv) => ({
  meta: mv.meta, cBuf: mv.tex.coarse.tex.image.data.buffer, fBuf: mv.tex.fine.tex.image.data.buffer, row: mv.attrRow.array,
  outline: mv.lines.map((L) => L.v),
});
// decoded `chunk` vertices at a time (a generator: about 80 ms in one go on a busy PC); stored when all are there
export function* mvCandidatesSetSteps(mv, verts, nProbes, mvLines, chunk = 64) {
  const src = mvSource(mv), lines = [];
  for (let a = 0; a < verts.length; a += chunk) {
    for (const L of mvLines(src.meta, src.cBuf, src.fBuf, src.row, verts.slice(a, a + chunk))) lines.push(L);
    yield;
  }
  mv._cand = { lines, n: verts.length, probes: nProbes };
  return mv._cand;
}
const runSteps = (steps) => {
  let r;
  do r = steps.next(); while (!r.done);
  return r.value;
};
export function mvCandidates(mv, flags, scaling, mvLines, mvU, opts) {
  if (mv._cand) return mv._cand;
  const { verts, probes } = mvCandidateVerts(mvSource(mv), flags, scaling, mvLines, mvU, opts);
  return runSteps(mvCandidatesSetSteps(mv, verts, probes, mvLines));
}
export function mvCandidateVerts(src, flags, scaling, mvLines, mvU, opts) {
  return runSteps(mvCandidateSteps(src, flags, scaling, mvLines, mvU, opts));
}
// the same work as a generator: it stops after each chunk's decode and after each probe on a chunk
export function* mvCandidateSteps({ meta, cBuf, fBuf, row, outline }, flags, scaling, mvLines, mvU, { stride = 2, top = 24, chunk = 2048 } = {}) {
  const n = meta.n_vertices, last = meta.n_fine - 1;
  const probes = [];
  for (const ld of scaling.loads || []) {
    const p = ld.path || {}, s0 = Number(p.station0 ?? 0), np = Math.max(1, Math.trunc(Number(p.n ?? 1)));
    for (let i = 0; i < np; i += stride) probes.push([[Math.min(s0 + i, last), 1.0]]);
    if ((np - 1) % stride) probes.push([[Math.min(s0 + np - 1, last), 1.0]]);
  }
  const best = probes.map(() => []); // per probe: [u, v] sorted descending, at most `top`
  for (let a = 0; a < n; a += chunk) {
    const verts = [];
    for (let v = a; v < Math.min(n, a + chunk); v++) if (!flags || flags[v] !== 1) verts.push(v);
    if (!verts.length) continue;
    const lines = mvLines(meta, cBuf, fBuf, row, verts);
    yield;
    for (let k = 0; k < probes.length; k++) {
      const u = mvU(meta, lines, probes[k], 1.0), b = best[k];
      for (let i = 0; i < u.length; i++) {
        if (b.length === top && u[i] <= b[top - 1][0]) continue;
        let j = b.length < top ? b.length : top - 1;
        if (b.length < top) b.push(null);
        while (j > 0 && b[j - 1][0] < u[i]) { b[j] = b[j - 1]; j--; }
        b[j] = [u[i], verts[i]];
      }
      yield;
    }
  }
  const set = new Set(outline.filter((v) => !flags || flags[v] !== 1));
  for (const b of best) for (const [, v] of b) set.add(v);
  return { verts: [...set].sort((x, y) => x - y), probes: probes.length };
}
export function mvPeak(mv, flags, scaling, pins, mvLines, mvU) {
  if (!mv?.tex) return null;
  const c = mvCandidates(mv, flags, scaling, mvLines, mvU);
  const u = mvU(mv.meta, c.lines, pins, mv.invAllow);
  let best = 0;
  for (let i = 0; i < u.length; i++) if (u[i] > best) best = u[i];
  return best;
}

// ---------------------------------------------------------------------------------------------- 2. the field group
// The one-sample payload FEStressView's phase rules read, from the contact state (toy/loads.js: stateOfSample on a
// timeline sample, playState in Play) and the bow's limb strain:
//   - the field group: dry fire when the run is a dry fire (payload.shot.mode); shot when the shot clock runs
//     (st.shot: launch, after the shot, ring-down); latched otherwise (targetGroup's three answers);
//   - the limb state: the limb strain itself (limbFieldAt picks the nearest solved state; the shot's clamp-stop state
//     is a candidate only while the shot clock runs);
//   - the rear-stop state (LIMB-ROOT's rear-stop root and tip, and the over-travel limb strain): rearStop, the carriage
//     on the hooks past the range the draw sims solve to full draw (the timeline's over-travel samples; in Play the
//     carriage past the build's full-draw rear-pin x).
// The phase written is a stand-in name carrying exactly these: "launch" while the shot clock runs, "latch" otherwise.
export const FE_GROUPS = [
  ["dry fire (dry_fire)", "the run has no bolt (dry fire), any state", "payload.shot.mode = dry_fire"],
  ["shot (shot_peak)", "the shot clock runs: launch, after the shot, ring-down", "contact state shot"],
  ["latched (latched)", "every other state: rest, cocking, latch, cocked, trigger pull, release up to the shot clock", "not shot"],
  ["limb state", "the solved limb state nearest to the limb strain (brace, latched; + the shot's while the shot clock runs)", "limb_strain_pct"],
  ["rear-stop state", "the carriage on the hooks past full draw (over-travel): limb strain = draw_force's over-travel strain, LIMB-ROOT's rear-stop root / tip", "rearStop"],
];
export function feSample(st, { limbStrain = null, rearStop = false, dry = false, holder = null } = {}) {
  const scalars = {};
  if (typeof limbStrain === "number") scalars[rearStop ? "limb_strain_overtravel_pct" : "limb_strain_pct"] = { value: limbStrain };
  return {
    shot: { mode: dry ? "dry_fire" : "shot" },
    samples: [{ phase: st.shot ? "launch" : "latch", string_holder: holder, scalars, fe_live: true }],
  };
}

// Weak point in Play (Gabriel 12-22): the instants of a shot's run at which a part's stress can be highest over the run.
// Every field's u grows with its loads (a scale on one load, or a superposition of limb strain and clamp_N, convex in
// both), so its maximum is on the outline of the run's (|strain|, |clamp_N|) points or at another load's own peak: those
// instants, and `even` evenly spaced ones for the limbs' nearest-state rule. rows: { load: value } per instant.
export function peakInstants(rows, even = 48) {
  const keep = new Set(), n = rows.length;
  const top = (f) => {
    let b = -1, v = -Infinity;
    for (let i = 0; i < n; i++) { const x = f(rows[i]); if (x > v) [b, v] = [i, x]; }
    if (b >= 0) keep.add(b);
    return v;
  };
  const mag = (k) => (r) => (typeof r[k] === "number" ? Math.abs(r[k]) : -Infinity);
  for (const k of Object.keys(rows[0] || {})) top(mag(k));
  const E = top(mag("limb_strain_pct")), C = top(mag("clamp_N"));
  if (E > 0 && C > 0) {
    for (let a = 0; a < 360; a += 5) {
      const x = Math.cos((a * Math.PI) / 180) / E, y = Math.sin((a * Math.PI) / 180) / C;
      top((r) => x * Math.abs(r.limb_strain_pct) + y * Math.abs(r.clamp_N));
    }
  }
  for (let k = 0; k < even && n; k++) keep.add(Math.round(((n - 1) * k) / Math.max(1, even - 1)));
  return [...keep].sort((a, b) => a - b);
}
// the rear-stop reading of a timeline sample: the string on the hooks, drawn past full draw (the over-travel strain
// present; since TIMELINE-GAPS the string force on the hooks is there too)
export function rearStopOfSample(s) {
  const onHooks = s.string_holder === "carriage";
  return onHooks && s.scalars?.limb_strain_overtravel_pct != null;
}
// the string holder in the timeline's words, from Play's holder (loads.js playState's)
export const timelineHolder = (h) => (h === "hooks" || h === "hooks+nut" ? "carriage" : h);

// ---------------------------------------------------------------------------------------------- the lever chain
// The lever-chain plates' fields are one solve each at the rear-stop pose, scaled by the load's magnitude: the force's
// direction turns with the lever, so away from that pose the pattern is not direction-true (the timeline has the same
// limitation; Play lets the user hold any angle). In Play they carry the quiet approximate marker (fe_accuracy.js).
export const LEVER_CHAIN = ["PlateArm", "PlateArm__M", "PlateMidarmV2", "PlateMidarmV2_M", "PlateSliderV3", "PlateSliderV3_M", "ArmSpacer"];
export const LEVER_CHAIN_NOTE = "one FE solve at the rear-stop pose, scaled by the load's size; the load's direction turns with the lever, so away from the rear stop the stress pattern is not the true one (the size is)";
