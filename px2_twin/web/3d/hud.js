// HUD read-outs of the twin's shot mode (TWIN-9).
//
// Rule (TWIN-PLAN 3.2-1 and 3.2-2): every value here is ONE payload field, copied, with its unit and
// provenance. Three places it comes from, each named in the row:
//   sample  - a scalar or force of the timeline sample under the cursor (the nearest; never interpolated);
//   point   - the labelled per-shot values of the payload's shot_dynamics point result (peaks, exit speed,
//             E_shot), each with source / provenance / basis;
//   row     - payload.shot.row (the ShotRow) for the per-shot values the point result does not carry
//             (kinetic energy, efficiency, first-taut time), labelled with the shot's own provenance.
//   best    - payload.shot.best_estimate (TWIN-HONEST, px2_twin/core/bolt_estimate.py): the likely bolt speed and energy
//             with their range, beside the shot model's upper estimate; labelled assumed.
// Nothing is computed from other numbers, but for one distance: `axles`, cam axle to cam axle, between the two cam
// poses of the sample (TWIN-HONEST, Gabriel's bench dimension). The only other arithmetic is a display unit conversion (DISPLAY
// below: time s -> ms, efficiency fraction -> %), listed in docs/handoffs/TWIN-9.md; the raw payload
// value is kept next to the shown one in readouts(). The checks summary counts the run's checks by status.

import { provChip } from "./overlays.js";

// Display-only unit conversions. The test reads this table.
export const DISPLAY = {
  s_to_ms: { from: "s", to: "ms", factor: 1000 },
  fraction_to_pct: { from: "-", to: "%", factor: 100 },
};

// What the HUD shows, in order. `now`: a sample field; `peak`: a per-shot field with its time.
//   { from: "scalar", name }        sample scalar
//   { from: "force", name }          sample force value_N (left side: the sim's own; right is its mirror)
//   { from: "point", name, t }       shot_dynamics point result value (t: the point value holding its time)
//   { from: "row", name, unit }      payload.shot.row field
//   { from: "best", name, unit }     payload.shot.best_estimate field, its range (name_low, name_high) in the tag
//   { from: "axles" }                distance between the sample's cam_left and cam_right pose origins
// `ring`: in a dry fire the highest load comes after the brace crossing, at the string's first stop: the key of the
// run's true peak in payload.shot.ringdown.first_stop_peaks_N (TWIN-HONEST; the point result stops at the crossing).
// `dry`: label / field used in a dry-fire answer, where the sim names the nock's speed, not a bolt's.
export const HUD_ROWS = [
  { key: "draw_force", label: "Draw force (string on hooks)", now: { from: "scalar", name: "string_force_N" } },
  { key: "hand_force", label: "Hand force (lever)", now: { from: "scalar", name: "carriage_hand_N" } },
  { key: "stored_energy", label: "Stored energy (limbs)", now: { from: "scalar", name: "limb_energy_J" } },
  { key: "shot_energy", label: "Shot energy E_shot (nut-held)", peak: { from: "point", name: "E_shot_J" } },
  { key: "time", label: "Time since release", now: { from: "scalar", name: "time_s", display: "s_to_ms" } },
  {
    key: "bolt_speed",
    label: "Bolt speed",
    now: { from: "scalar", name: "v_bolt_mps" },
    peak: { from: "point", name: "v_bolt_mps", t: "t_exit_ms", tag: "at exit" },
    // Dry fire, "now": not shown. The payload's v_nock_mps is the dry-fire timeline's v_bolt_mps, 0.0 at every
    // sample with no bolt on the string, while the nock moves (string_x_B -183 -> -90 mm in 5.8 ms); shot_dynamics'
    // model keeps the nock's speed (v_nock_mps) but its timeline does not export it. Per shot: the point result.
    dry: {
      label: "Nock speed (dry fire, no bolt)",
      now: null,
      nowAbsent: "not shown: the payload's v_nock_mps is 0.0 at every dry-fire sample (it is the timeline's v_bolt_mps, no bolt) while the nock moves; shot_dynamics' timeline does not export the nock's own speed (docs/handoffs/TWIN-9.md)",
      peakTag: "at the brace crossing",
    },
  },
  { key: "best_speed", label: "Bolt speed, best estimate", peak: { from: "best", name: "v_bolt_mps", unit: "m/s", tag: "at exit" } },
  { key: "kinetic_energy", label: "Bolt kinetic energy", peak: { from: "row", name: "KE_bolt_J", unit: "J", tag: "at exit" } },
  { key: "best_energy", label: "Bolt energy, best estimate", peak: { from: "best", name: "KE_bolt_J", unit: "J", tag: "at exit" } },
  { key: "efficiency", label: "Efficiency", peak: { from: "row", name: "efficiency", unit: "-", display: "fraction_to_pct", tag: "per shot" } },
  { key: "Tp", label: "Tp, string tension per half", now: { from: "scalar", name: "Tp_N" }, peak: { from: "point", name: "Tp_peak_N", t: "Tp_peak_t_ms", tag: "peak", ring: "Tp" } },
  { key: "Ts", label: "Ts, cable tension per half", now: { from: "scalar", name: "Ts_N" }, peak: { from: "point", name: "Ts_peak_N", t: "Ts_peak_t_ms", tag: "peak", ring: "Ts" } },
  { key: "axle", label: "Axle load (cam on pin, left)", now: { from: "force", name: "pin_load_left" }, peak: { from: "point", name: "axle_peak_N", t: "axle_peak_t_ms", tag: "peak", ring: "pin" } },
  { key: "tip", label: "Tip load (on the limbs, left)", now: { from: "force", name: "tip_on_limb_left" }, peak: { from: "point", name: "clamp_peak_N", t: "clamp_peak_t_ms", tag: "peak", ring: "clamp" } },
  { key: "strain", label: "Limb strain", now: { from: "scalar", name: "limb_strain_pct", alt: "limb_strain_overtravel_pct" } }, // alt: past full draw, to the rear stop (TIMELINE-GAPS)
  { key: "axles", label: "Cam axle to cam axle", now: { from: "axles" } },
];

const fmt = (v) => (typeof v === "number" ? (Math.abs(v) >= 100 ? v.toFixed(1) : Math.abs(v) >= 10 ? v.toFixed(2) : v.toFixed(3)) : String(v));
export const fmtHud = fmt;
const esc = (t) => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

export function shotPoint(payload) {
  return (payload?.point_results || []).find((x) => x.sim === "shot_dynamics") || null;
}

// The shot's provenance word, from payload.shot.provenance ("simulated: two degrees of freedom ...").
function rowProv(payload) {
  const w = String(payload?.shot?.provenance || "").split(/[:\s]/)[0];
  return ["assumed", "simulated", "measured"].includes(w) ? w : "assumed";
}

// One field -> { value, unit, provenance, basis, source, from, shown, shownUnit, text } or { absent: reason }.
function pick(spec, sample, payload) {
  if (!spec) return null;
  let o = null;
  if (spec.from === "scalar") {
    const name = spec.alt && sample?.scalars?.[spec.name] == null && sample?.scalars?.[spec.alt] ? spec.alt : spec.name;
    const x = sample?.scalars?.[name];
    if (x && typeof x.value === "number") o = { value: x.value, unit: x.unit, provenance: x.provenance, basis: x.basis, source: x.source, from: `sample scalar ${name}` };
    else return { absent: x ? `${spec.name} has no value at this sample` : `no ${spec.name} at this sample (${sample?.phase}.${sample?.segment})` };
  } else if (spec.from === "force") {
    const f = (sample?.forces || []).find((y) => y.id === spec.name);
    if (f && typeof f.value_N === "number") o = { value: f.value_N, unit: "N", provenance: f.provenance, basis: f.basis, source: f.source, from: `sample force ${spec.name}` };
    else return { absent: `no force ${spec.name} at this sample (${sample?.phase}.${sample?.segment})` };
  } else if (spec.from === "point") {
    const pr = shotPoint(payload);
    const x = pr?.values?.[spec.name];
    if (!x || typeof x.value !== "number") return { absent: pr ? `no ${spec.name} in the shot's point result` : "no shot in this payload" };
    o = { value: x.value, unit: x.unit, provenance: x.provenance, basis: x.basis, source: x.source, from: `point result shot_dynamics.${spec.name}` };
    const t = spec.t ? pr.values[spec.t] : null;
    if (t && typeof t.value === "number") o.at = { value: t.value, unit: t.unit, from: `point result shot_dynamics.${spec.t}` };
  } else if (spec.from === "row") {
    const v = payload?.shot?.row?.[spec.name];
    if (typeof v !== "number") return { absent: payload?.shot ? `no ${spec.name} in the shot row` : "no shot in this payload" };
    o = { value: v, unit: spec.unit, provenance: rowProv(payload), basis: "sim", source: "shot_dynamics (shot row, per shot)", from: `shot.row.${spec.name}` };
  } else if (spec.from === "best") {
    const b = payload?.shot?.best_estimate;
    if (!b || typeof b[spec.name] !== "number") return { absent: payload?.shot?.mode === "dry_fire" ? "no bolt in a dry fire" : "no best estimate for this bolt and cord (solved from 154 to 400 gr, at the cord stiffnesses offered)" };
    o = { value: b[spec.name], unit: spec.unit, provenance: b.provenance, basis: "derived", source: `${b.method}. Axle: ${b.axle}. ${b.source}`, from: `shot.best_estimate.${spec.name}`, range: [b[`${spec.name}_low`], b[`${spec.name}_high`]] };
  } else if (spec.from === "axles") {
    const l = sample?.poses?.cam_left, r = sample?.poses?.cam_right;
    if (!l?.origin_B || !r?.origin_B) return { absent: `no cam pose at this sample (${sample?.phase}.${sample?.segment})` };
    o = { value: Math.hypot(l.origin_B[0] - r.origin_B[0], l.origin_B[1] - r.origin_B[1], l.origin_B[2] - r.origin_B[2]), unit: "mm", provenance: l.provenance, basis: l.basis, source: l.source, from: "sample poses cam_left and cam_right, distance between their origins" };
  }
  const d = spec.display ? DISPLAY[spec.display] : null;
  o.shown = d ? o.value * d.factor : o.value; // display unit conversion only (DISPLAY)
  o.shownUnit = d ? d.to : o.unit;
  o.display = spec.display || null;
  o.text = `${fmt(o.shown)}${o.shownUnit && o.shownUnit !== "-" ? ` ${o.shownUnit}` : ""}`;
  if (o.at) o.atText = `${fmt(o.at.value)} ${o.at.unit}`;
  if (o.range) o.rangeText = `${fmt(o.range[0])} to ${fmt(o.range[1])}`;
  return o;
}

// TWIN-HONEST: the peak of a dry fire. The shot's point result ends at the brace crossing; the string then stops short
// and the loads about double. `ring`: the run's summary (shot_dynamics ringdown), `k` its load. Returns { o, tag }: the
// true peak copied from first_stop_peaks_N, or the point's value labelled "at the brace crossing" with no ring-down.
export function dryPeak(o, ring, k) {
  if (!o || o.absent) return { o, tag: null };
  const v = ring?.first_stop_peaks_N?.[k];
  if (typeof v !== "number") return { o, tag: "at the brace crossing" };
  if (v < o.value) return { o, tag: "peak" };
  const t = ring.peaks_after_audited_end?.[`${k}_N`]?.t_ms;
  const out = { ...o, value: v, shown: v, text: `${fmt(v)} N`, from: `shot.ringdown.first_stop_peaks_N.${k}`, source: "shot_dynamics ring-down: the string's first stop after the brace crossing" };
  delete out.at;
  delete out.atText;
  if (typeof t === "number") {
    out.at = { value: t, unit: "ms", from: `shot.ringdown.peaks_after_audited_end.${k}_N.t_ms` };
    out.atText = `${fmt(t)} ms`;
  }
  return { o: out, tag: "peak" };
}

export function checksSummary(checks) {
  const n = { PASS: 0, WARN: 0, FAIL: 0, other: 0 };
  for (const c of checks || []) n[c.status in n ? c.status : "other"]++;
  return n;
}

// Build the HUD data for one sample. `dry`: the answer is a dry fire.
export function hudData(sample, idx, payload, checks) {
  const dry = payload?.shot?.mode === "dry_fire";
  const rows = {};
  for (const r of HUD_ROWS) {
    const alt = dry && r.dry ? r.dry : null;
    const now = alt && "now" in alt ? (alt.now ? pick(alt.now, sample, payload) : { absent: alt.nowAbsent }) : pick(r.now, sample, payload);
    let peak = pick(r.peak, sample, payload);
    let peakTag = alt?.peakTag || r.peak?.tag || null;
    if (dry && r.peak?.ring) ({ o: peak, tag: peakTag } = dryPeak(peak, payload.shot.ringdown, r.peak.ring));
    rows[r.key] = { label: alt?.label || r.label, now, peak, peakTag };
  }
  return { sampleIndex: idx, dry, rows, checks: checksSummary(checks), n_checks: (checks || []).length };
}

function cell(o) {
  if (!o) return `<td class="na"></td>`;
  if (o.absent) return `<td class="na" title="${esc(o.absent)}">—</td>`;
  const notSim = o.basis && o.basis !== "sim" && o.basis !== "derived" ? ` <span class="muted">${esc(o.basis)}</span>` : "";
  return `<td class="v" title="${esc(`${o.from} · ${o.source} · basis ${o.basis}`)}"><b>${esc(o.text)}</b> ${provChip(o.provenance)}${notSim}</td>`;
}

export function renderHud(el, data) {
  const rows = HUD_ROWS.map((r) => {
    const d = data.rows[r.key];
    const pk = d.peak && !d.peak.absent && d.peakTag ? `<span class="muted">${esc(d.peakTag)}${d.peak.atText ? ` t ${esc(d.peak.atText)}` : ""}${d.peak.rangeText ? `, range ${esc(d.peak.rangeText)}` : ""}</span>` : "";
    return `<tr data-hud="${r.key}"><th>${esc(d.label)}</th>${cell(d.now)}${cell(d.peak)}<td class="tag">${pk}</td></tr>`;
  }).join("");
  const c = data.checks;
  el.innerHTML =
    `<table><thead><tr><th></th><th>now (this sample)</th><th>per shot</th><th></th></tr></thead><tbody>${rows}` +
    `<tr data-hud="checks"><th>Checks of the build's run</th><td colspan="3"><span class="badge ok">${c.PASS} pass</span> <span class="badge warn">${c.WARN} warn</span> ` +
    `<span class="badge fail">${c.FAIL} fail</span>${c.other ? ` <span class="badge">${c.other} other</span>` : ""} <a href="#" id="hud-checks-link">list</a></td></tr></tbody></table>`;
}
