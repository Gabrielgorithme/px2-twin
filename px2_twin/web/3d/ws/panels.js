// TWIN-UI: the energy split, the model cross-checks and the validation matrix (HTML panels).
// Every number is a payload field, a check of run_build or an effort peak, shown as it is (formatting only).
import { fmt } from "./series.js";
import { syncMark } from "../fe_accuracy.js";

// TWIN-REVIEW-FIX (Gabriel 12-13: caveats are small markers explained on click): the bolt speed and bolt energy are
// the time-domain shot's, an upper estimate. The note names the audited efficiency band and the one floor check;
// it is text only (no number computed here: the floor check's value comes from the answer).
const rng = (b, k, d) => `${fmt(b[k], d)} (${fmt(b[`${k}_low`], d)} to ${fmt(b[`${k}_high`], d)})`;
export function shotEstimateNote(row, checks, best) {
  const fl = (checks || []).find((x) => x.id === "bolt_energy_floor_target");
  const eff = row && typeof row.efficiency === "number" ? `${fmt(100 * row.efficiency, 1)} % of the shot energy here` : "";
  return {
    level: "upper estimate",
    note: `the shot model has no limb vibration or hysteresis; its friction on the rail is counted${eff ? ` (${eff})` : ""}. ` +
      (best ? `Best estimate for this ${fmt(best.bolt_gr, 0)} gr bolt: ${rng(best, "v_bolt_mps", 1)} m/s, ${rng(best, "KE_bolt_J", 1)} J, ` +
        `${fmt(100 * best.eta, 0)} % efficiency (assumed; needle bearings in the cams; ${best.source})` +
        (fl && best.KE_bolt_J < fl.limit ? `. That is under the ${fmt(fl.limit, 0)} J target at this cord stiffness (EA ${fmt(best.ea_kN, 0)} kN)` : "")
        : "No best estimate for this bolt and cord (solved from 154 to 400 gr, at the cord stiffnesses offered)") +
      (fl ? `; the 11 J floor check on it: ${fmt(fl.value, 2)} J, ${fl.status}` : "") + ". Only a chronograph settles it.",
  };
}
export function markShotEstimate(host, row, checks, best) {
  return syncMark(host, row ? shotEstimateNote(row, checks, best) : null);
}

const esc = (t) => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const chip = (prov) => (prov ? `<span class="wsprov wsprov-${esc(prov)}">${esc(prov)}</span>` : "");

// colour = where the energy is: bolt, string (orange), limbs (blue), lost
const PARTS = [
  ["bolt_J", "bolt, kinetic", "#0072bd"],
  ["string_stretch_J", "string and cables, stretch", "#d95319"],
  ["nock_string_KE_J", "string and nock, motion", "#eeb08f"],
  ["bow_KE_J", "limbs and cams, motion", "#7e2f8e"],
  ["damping_and_limb_loss_J", "damping and limb loss", "#bea5c9"],
  ["released_at_release_J", "string slack at release, not modelled", "#9aa1aa"],
  ["rail_friction_free_J", "rail friction", "#c3c8cf"],
  ["recontact_loss_J", "string re-contact", "#c3c8cf"],
];

// SLIDE-CHK: the iglidur sliders' two models at slider_beam's pose (mechanism_geometry slider_beam.per_slider), shown
// like the shot's: per slider, the twin (drawn pins), the bench page's engine on the same inputs, slider_beam (3.0 rear
// pin), and the differences. Copies only.
export function sliderCrossTable(ps) {
  if (!ps || !ps.cross_check) return "";
  const pc = (v) => (typeof v === "number" ? `${v > 0 ? "+" : ""}${fmt(v, 1)} %` : "—");
  const rows = ps.cross_check.map((c) => `<tr><td title="${esc(c.cad_part)}">${esc(c.id.replace("_slider_", " "))}</td><td class="num">${fmt(c.twin_p_peak_MPa, 2)}</td><td class="num">${fmt(c.bench_p_peak_MPa, 2)}</td><td class="num">${pc(c.bench_diff_peak_pct)}</td><td class="num">${fmt(c.slider_beam_p_peak_MPa, 2)}</td><td class="num">${pc(c.slider_beam_diff_peak_pct)}</td></tr>`).join("");
  const w = ps.worst?.overtravel_points || ps.worst?.hook_points || ps.worst?.points;
  return `<div class="wshead sub0">Two models, one slider <span class="muted">· peak flank MPa, ${esc(ps.cross_check_at.split(",")[0])}</span></div>
    <table class="xtab"><tr><th></th><th>twin</th><th>bench</th><th>diff.</th><th>slider_beam</th><th>diff.</th></tr>${rows}</table>
    <div class="xnote">twin: rear pin D${fmt(ps.rear_pin_d_mm, 1)} as drawn; bench page engine on the same inputs; slider_beam: D${fmt(ps.front_pin_d_mm, 1)} on both pins${w ? `<br>worst over the stroke ${fmt(w.p_peak_MPa, 1)} MPa (${esc(w.id)}), limit ${fmt(ps.static_limit_MPa, 0)}; pv up to ${fmt(w.pv_max_MPa_mps, 2)} MPa m/s at an assumed ${fmt(ps.speed_mps, 2)} m/s vs igus ${fmt(ps.pv_limit_MPa_mps, 2)} (continuous, dry)` : ""}</div>`;
}

export function renderEnergy(el, P, checks, mech) {
  const row = P.shot?.row;
  if (!row || !row.exit_partition_J) {
    el.innerHTML = `<div class="wshead">Where the shot energy goes</div><div class="muted">no shot in this answer${P.shot?.mode === "dry_fire" ? " (dry fire: no bolt, the split is given for bolt shots only)" : ""}</div>${sliderCrossTable(mech?.slider_beam?.per_slider)}`;
    return;
  }
  const part = row.exit_partition_J;
  const E = P.shot.E_shot_J;
  const pos = PARTS.filter(([k]) => typeof part[k] === "number" && part[k] > 0);
  const neg = Object.entries(part).filter(([, v]) => typeof v === "number" && v < 0);
  const sum = Object.values(part).filter((v) => typeof v === "number").reduce((a, b) => a + b, 0); // display check only
  const bar = pos.map(([k, lab, col]) => `<span class="seg" style="flex:${part[k]};background:${col}" title="${esc(lab)}: ${fmt(part[k], 3)} J"></span>`).join("");
  const rows = pos.map(([k, lab, col]) => `<tr><td><span class="sw" style="background:${col}"></span>${esc(lab)}</td><td class="num">${fmt(part[k], part[k] < 0.1 ? 3 : 2)} J</td><td class="num muted">${fmt((100 * part[k]) / E, 1)} %</td></tr>`).join("");
  const negRows = neg.map(([k, v]) => `<tr><td class="muted">${k === "bow_PE_above_brace_J" ? "limbs past brace at exit" : esc(k)}</td><td class="num">${fmt(v, 3)} J</td><td></td></tr>`).join("");
  const c = (id) => (checks || []).find((x) => x.id === id);
  const cxb = c("shot_dynamics_vs_energy_balance");
  const cen = c("shot_dynamics_energy_conserved");
  const floor = c("bolt_energy_floor_target"); // TWIN-REVIEW-FIX: the one floor check (best-estimate efficiency)
  const best = P.shot.best_estimate; // TWIN-HONEST: beside the upper estimate
  const st = (k) => (k ? `<span class="wsst wsst-${k.status.toLowerCase()}">${k.status}</span>` : "");
  el.innerHTML = `
  <div class="wshead">Where the shot energy goes <span class="muted">· ${fmt(P.shot.bolt_gr, 0)} gr bolt, string EA ${fmt(P.shot.ea_kN, 0)} kN · split at bolt exit, t ${fmt(row.t_exit_ms, 2)} ms</span></div>
  <div class="ebar">${bar}</div>
  <div class="escale"><span>0 J</span><span class="mono">E shot ${fmt(E, 3)} J ${chip("simulated")}</span></div>
  <div class="egrid">
   <table class="etab">${rows}${negRows}<tr class="tot"><td>sum = E shot</td><td class="num">${fmt(sum, 3)} J</td><td></td></tr></table>
   <div>
    <div class="wshead sub0">Two models, one shot</div>
    <table class="xtab">
     <tr><th></th><th>time-domain</th><th>energy bal.</th><th>diff.</th></tr>
     <tr><td>bolt speed</td><td class="num">${fmt(row.v_bolt_mps, 2)}</td><td class="num">${fmt(row.bal02_v_mps, 2)}</td><td class="num">${fmt(row.bal02_diff_pct, 2)} %</td></tr>
    </table>
    <div class="xnote">${cxb ? `check: speeds agree within ${fmt(cxb.limit, 0)} % ${st(cxb)}` : ""}<br>
    energy kept to ${row.energy_residual_max_J.toExponential(1)} J over the run ${cen ? `(limit ${fmt(cen.limit, 3)} J) ${st(cen)}` : ""}<br>
    <span id="ws-bolt-energy">bolt gets ${fmt(row.KE_bolt_J, 2)} J = ${fmt(100 * row.efficiency, 1)} % of E shot</span>${best ? `<br><span id="ws-bolt-best">best estimate ${rng(best, "KE_bolt_J", 1)} J, ${rng(best, "v_bolt_mps", 1)} m/s ${chip(best.provenance)}</span>` : ""}${floor ? `; 11 J floor at the best-estimate efficiency: ${fmt(floor.value, 2)} J ${st(floor)}` : ""}</div>
    ${sliderCrossTable(mech?.slider_beam?.per_slider)}
   </div>
  </div>`;
  markShotEstimate(el.querySelector("#ws-bolt-energy"), row, checks, P.shot.best_estimate);
}

// Validation matrix: one row per subsystem. Columns: checks (run_build), peak effort (effort.peaks), analysis audits
// (docs/established), code register (validation block: is the sim's code unchanged since its audit), bench test.
export function renderMatrix(el, map, P, checks, audits) {
  const val = P.validation?.sims || {};
  const peaks = P.effort?.peaks || {};
  const noModel = P.effort?.no_model || [];
  const A = audits?.audits || {};
  const rows = map.subsystems.map((s) => {
    const ch = (checks || []).filter((c) => s.check_sims.includes(c.sim) || s.check_ids.includes(c.id));
    const n = (st) => ch.filter((c) => c.status === st).length;
    const pk = s.effort.map((k) => [k, peaks[k]]).filter(([, v]) => v && typeof v.u === "number").sort((a, b) => b[1].u - a[1].u)[0];
    const au = s.audits.filter((t) => A[t]);
    const last = au.map((t) => A[t].date).sort().slice(-1)[0];
    const reg = s.sims.map((k) => val[k]).filter(Boolean);
    const regCur = reg.filter((r) => r.status === "audited" && r.audit_current).length;
    const regNever = reg.filter((r) => r.status === "unaudited").length;
    const nm = noModel.filter((g) => s.no_model.some((w) => g.part.startsWith(w)));
    const warns = ch.filter((c) => c.status !== "PASS");
    const open = [
      ...warns.map((c) => `${c.name}: ${c.value} / ${c.limit} ${c.unit || ""}`),
      ...nm.map((g) => `no stress model: ${g.part.split(" (")[0]}`),
      ...(s.sims.length === 0 ? ["no simulation"] : []),
    ];
    let state = "open";
    if (s.sims.length === 0) state = "none";
    else if (n("FAIL")) state = "fail";
    else if (!warns.length && !nm.length && au.length) state = "audited";
    const stateTxt = { audited: "audited", open: "audited, open items", fail: "failing", none: "not modelled" }[state];
    const u = pk ? pk[1].u : null;
    const uCls = u === null ? "" : u > 1 ? "over" : u > 0.77 ? "near" : "";
    const tip = esc([`${s.label}: ${s.detail}`, `sims: ${s.sims.join(", ") || "none"}`, `passed audits: ${au.map((t) => `${t} round ${A[t].round} ${A[t].date}`).join("; ") || "none"}`,
      `code register: ${reg.map((r) => `${r.sim} ${r.status}${r.audit_current ? "" : " (code changed since its audit)"}`).join("; ") || "-"}`, ...open].join("\n"));
    return `<tr class="m-${state}" title="${tip}">
      <td><b>${esc(s.label)}</b></td>
      <td class="num">${ch.length ? `<span class="pc">${n("PASS")}/${ch.length}</span>${n("WARN") ? ` <span class="wc">${n("WARN")} warn</span>` : ""}${n("FAIL") ? ` <span class="fc">${n("FAIL")} fail</span>` : ""}` : '<span class="muted">—</span>'}</td>
      <td class="num ${uCls}">${u === null ? '<span class="muted">—</span>' : fmt(u, 2)}</td>
      <td class="num">${au.length ? `${au.length} <span class="muted">${last.slice(5)}</span>` : '<span class="muted">—</span>'}</td>
      <td class="num ${reg.length && regCur < reg.length ? "stale" : ""}">${reg.length ? `${regCur}/${reg.length}` : '<span class="muted">—</span>'}</td>
      <td class="st"><span class="mst mst-${state}">${stateTxt}</span> <span class="open">${open.length ? esc(open[0]) + (open.length > 1 ? ` +${open.length - 1}` : "") : ""}</span></td>
    </tr>`;
  }).join("");
  el.innerHTML = `<div class="wshead">Validation status <span class="muted">· audited = an independent reviewer passed the analysis · validated = bench-tested: nothing yet</span></div>
  <table class="mtab"><tr><th>subsystem</th><th class="r">checks</th><th class="r">peak u</th><th class="r">audits</th><th class="r" title="the twin register: sims whose code is unchanged since the audit that covered it">code</th><th>status · first open item</th></tr>${rows}</table>`;
}
