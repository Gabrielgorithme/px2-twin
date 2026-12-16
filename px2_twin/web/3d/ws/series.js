// TWIN-UI: channels of a twin answer, read as they are (no physics, no smoothing, no interpolation).
// A channel is one payload field followed over the samples: u, value, basis and phase of every sample that has it.
// Values are copied from the payload; the only arithmetic anywhere in ws/ is display (unit conversion for the
// shot clock, s -> ms, and formatting), listed in the README.

export const CHANNELS = {
  // key: [where, field, unit, label, over-travel field]
  // TWIN-REVIEW-FIX: past full draw, toward the rear stop (the cocking peak), the main field is absent and the sample
  // carries the same quantity of draw_force's / carriage_statics' solved over-travel states under its own name; the
  // curves read it there, so the stretch is drawn (it never replaces a value the main field has)
  F: ["scalar", "string_force_N", "N", "Draw force (string on the nut or hooks)", "string_force_overtravel_N"],
  draw: ["scalar", "draw_mm", "mm", "Draw", "draw_mm_overtravel"],
  hand: ["scalar", "carriage_hand_N", "N", "Hand force on the lever grip", "carriage_hand_overtravel_N"],
  Tp: ["scalar", "Tp_N", "N", "String tension per half"],
  Ts: ["scalar", "Ts_N", "N", "Cable tension"],
  strain: ["scalar", "limb_strain_pct", "%", "Limb surface strain", "limb_strain_overtravel_pct"],
  E: ["scalar", "limb_energy_J", "J", "Energy stored in the limbs"],
  cam: ["scalar", "cam_phi_deg", "deg", "Cam angle"],
  t: ["scalar", "time_s", "s", "Time since release"],
  v: ["scalar", "v_bolt_mps", "m/s", "Bolt speed"],
  bx: ["scalar", "bolt_x_B", "mm", "Bolt nock x"],
  finger: ["scalar", "trigger_finger_force_N", "N", "Finger force on the trigger"],
  pF: ["scalar", "carriage_p1_MPa", "MPa", "Iglidur flank pressure, front pin (carriage_statics, uniform)"],
  pR: ["scalar", "carriage_p2_MPa", "MPa", "Iglidur flank pressure, rear pin (carriage_statics, uniform)"],
  Nns: ["contact", "nut_sear", "N", "Nut on sear, normal force"],
  Nst: ["contact", "sear_trigger", "N", "Sear on trigger, normal force"],
  axle: ["force", "pin_load_left", "N", "Axle load (left)"],
  clamp: ["force", "tip_on_limb_left", "N", "Limb-tip clamp load (left)"],
};

function pick(s, where, field, alt = null) {
  if (where === "scalar") {
    let v = s.scalars ? s.scalars[field] : null;
    if ((!v || typeof v !== "object" || typeof v.value !== "number") && alt && s.scalars) v = s.scalars[alt];
    if (!v || typeof v !== "object" || typeof v.value !== "number") return null;
    return { value: v.value, basis: v.basis, provenance: v.provenance, source: v.source };
  }
  if (where === "contact") {
    const c = (s.contacts || []).find((x) => x.id === field);
    if (!c || !c.evaluated || typeof c.normal_force_N !== "number") return null;
    return { value: c.normal_force_N, basis: c.basis, provenance: c.provenance, source: c.source };
  }
  const f = (s.forces || []).find((x) => x.id === field);
  if (!f || typeof f.value_N !== "number") return null;
  return { value: f.value_N, basis: f.basis, provenance: f.provenance, source: f.source };
}

// Every channel of CHANNELS over the payload's samples. Arrays are aligned to the samples that carry the field.
export function readChannels(payload) {
  const out = {};
  const S = payload.samples || [];
  for (const [key, [where, field, unit, label, alt]] of Object.entries(CHANNELS)) {
    const ch = { key, field, unit, label, idx: [], u: [], y: [], basis: [], phase: [], prov: [] };
    S.forEach((s, i) => {
      const r = pick(s, where, field, alt);
      if (!r) return;
      ch.idx.push(i);
      ch.u.push(s.u);
      ch.y.push(r.value);
      ch.basis.push(r.basis);
      ch.phase.push(s.phase);
      ch.prov.push(r.provenance);
    });
    out[key] = ch;
  }
  return out;
}

// The value of one payload sample (the one under the cursor), with its labels; null when the sample has none.
export function sampleValue(payload, i, key) {
  const [where, field, , , alt] = CHANNELS[key];
  const s = payload.samples[i];
  return s ? pick(s, where, field, alt) : null;
}

// Pairs (x channel, y channel) over the samples that carry both, for the plots in physical axes.
export function pairs(chs, xKey, yKey, phases = null) {
  const X = chs[xKey];
  const Y = chs[yKey];
  const xi = new Map(X.idx.map((k, j) => [k, j]));
  const out = { idx: [], x: [], y: [], basis: [], phase: [] };
  Y.idx.forEach((k, j) => {
    const a = xi.get(k);
    if (a === undefined) return;
    if (phases && !phases.includes(Y.phase[j])) return;
    out.idx.push(k);
    out.x.push(X.y[a]);
    out.y.push(Y.y[j]);
    out.basis.push(Y.basis[j] === "sim" && X.basis[a] === "sim" ? "sim" : Y.basis[j] !== "sim" ? Y.basis[j] : X.basis[a]);
    out.phase.push(Y.phase[j]);
  });
  return out;
}

// Nice ticks for an axis (1-2-5 steps).
export function niceTicks(lo, hi, n = 4) {
  if (!(hi > lo)) return [lo];
  const raw = (hi - lo) / n;
  const p = 10 ** Math.floor(Math.log10(raw));
  const m = raw / p;
  const step = (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p;
  const t = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-9; v += step) t.push(Math.abs(v) < step * 1e-9 ? 0 : v);
  return t;
}

// TWIN-MEAS: the measured inputs in force, from the answer's build.measured_inputs (px2_twin/twin/measured.py; DESIGN_LOCK 2):
// count, names, a short phrase and a tooltip with each item's measurement and source. No answer block: none measured.
export function measuredOf(P) {
  const items = P?.build?.measured_inputs?.items || [];
  const names = items.map((x) => x.name);
  const esc = (t) => String(t ?? "").replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");
  return {
    n: items.length,
    names,
    phrase: items.length ? `measured ${items.length}: ${names.join(", ")}` : "nothing measured yet",
    tip: esc(items.length ? items.map((x) => `${x.label}: ${x.measured}. ${x.kept}. Source: ${x.source}`).join("\n")
      : "no measured input in force in this answer"),
  };
}

export function fmt(v, d = null) {
  if (typeof v !== "number" || !Number.isFinite(v)) return "—";
  const a = Math.abs(v);
  const dd = d !== null ? d : a >= 1000 ? 0 : a >= 100 ? 1 : a >= 10 ? 1 : a >= 1 ? 2 : 3;
  return v.toFixed(dd);
}

// Iglidur slider pressures at a sample, best source first (TWIN-UI carriage windows):
//  1. per slider: the sample's own line contacts (slider_beam's line_contact schema: id, on_pin, y_range_B,
//     p_peak_MPa, p_mean_MPa, optional pv_MPa_mps), when the payload carries them at every draw sample;
//  2. per pin: carriage_statics' uniform flank pressure (carriage_p1_MPa front, carriage_p2_MPa rear, x1.1 uneven).
// Returns {mode: "per-slider" | "per-pin" | null, sliders: [...], pins: {front, rear}, source}.
export function slidersAt(P, i) {
  return slidersOf(i === null || i === undefined ? null : P?.samples?.[i]);
}
export function slidersOf(s) {
  if (!s) return { mode: null, sliders: [], pins: {}, source: null };
  const lc = (s.line_contacts || []).filter((c) => /slider/i.test(c.id || "") && typeof c.p_peak_MPa === "number");
  if (lc.length) return { mode: "per-slider", sliders: lc, pins: {}, source: lc[0].source || "payload line_contacts" };
  const p1 = s.scalars?.carriage_p1_MPa?.value;
  const p2 = s.scalars?.carriage_p2_MPa?.value;
  if (typeof p1 === "number" || typeof p2 === "number") return { mode: "per-pin", sliders: [], pins: { front: p1, rear: p2 }, source: "carriage_statics (uniform per pin, x1.1 uneven)" };
  return { mode: null, sliders: [], pins: {}, source: null };
}
