// TOY-ACC (Gabriel 12-14, "preserving physical and scientific accuracy"): Play's accuracy card, its assumption markers
// and the list of every number Play shows (PX2V.toy.readouts()).
//
// - The card (the chip "accuracy" in the strip; closed by Escape or a click outside) lists, for the state you are in,
//   each model in use (table / reduced model / replay / assumption), its source sim and version, its tested bounds
//   (T-grid, T-port, T-step, reduced against full), whether the state is inside its valid range, the integrator step,
//   the physics time per frame measured on this device and the live energy ledger with its residual. Every value is
//   read from the toy packs' manifests or from the live state: nothing here is a number typed into the page. A bound a
//   pack does not record is said to be absent, not filled in.
// - The markers: one quiet "≈" per assumption active in the state (ASSUME below), at its place in the strip or the HUD,
//   its plain explanation on click. activeAssumptions() is the rule; the test enumerates states against it.
// - No DOM here except the card's HTML string: mode.js owns the elements (the page without Play has none of it).

export const ASSUME = {
  hand: {
    label: "virtual hand",
    where: "next to the part your hand holds (lever or trigger chip)",
    note: (c) => `Your hand is a model, not a measurement: a spring of ${c.handK} N/mm at the grip, critically damped,
      never pulling harder than ${c.handLimit} N (the finger: ${c.fingerMax} N, pushes only). Held still, it reads the sims'
      statics; moving, the force also depends on the assumed inertias. The hand never sets the angle, it only pushes.`,
  },
  stop: {
    label: "stop not modelled",
    where: "the stop chip",
    note: () => `The stop itself is not modelled: the lever is clamped at the stop and its speed set to zero; the energy it
      arrives with is shown, where it goes is not computed here.`,
  },
  unloaded: {
    label: "unloaded lever",
    where: "the string chip",
    note: () => `The string is not on the hooks here (at brace, or held by the nut): no sim gives a load on the lever in
      this range, so the lever follows your hand with no force model (gravity and the slot's own friction are not
      modelled). The gauge says "no load".`,
  },
  latch_rule: {
    label: "latch kinematic rule",
    where: "the latch chip",
    note: () => `The nut closing and the sear dropping in follow latch_contact's frames on the carriage's travel: a
      kinematic rule (where the parts are), with no contact forces while closing, as on the timeline.`,
  },
  friction_band: {
    label: "friction-held band",
    where: "next to the trigger chip",
    note: (c) => `Let go inside ${c.bandLo}–${c.bandHi}°, the trigger stays: the string's push-back is smaller than what the
      nut-sear and sear-trigger friction can hold (latch_contact's statics with mu ${c.mu_ns} / ${c.mu_st}, assumed). A
      different friction moves the band; the trigger pack's return_sweep lists it.`,
  },
  release_replay: {
    label: "release replay not coupled",
    where: "the break chip",
    note: () => `The nut and sear opening is TRIG-STOPS' release model, replayed on the shot's clock; the shot sim releases the
      string instantly. The two are not coupled (the release model estimates its own cost at about -0.010 of efficiency,
      assumed, not in the shot's numbers).`,
  },
  dry_settle: {
    label: "dry-fire settle",
    where: "the end marker",
    note: () => `The dry fire's run goes on until the bow and string have settled, on an assumed string damping (its only loss:
      the real bow settles sooner). The string or parts hitting each other are not modelled. What you see after the run's end
      is a display blend to rest, not a result.`,
  },
  lever_chain: {
    label: "lever-chain stress not direction-true",
    where: "the strip, while the stress colours are on and the lever chain carries the string",
    note: (c) => `Lever-chain stress (${c.chain}): ${c.chainNote}.`,
  },
  bal03: {
    label: "BAL-03 upper estimate",
    where: "the HUD's efficiency row",
    note: () => `The shot's numbers are BAL-03's own: a lumped model, an upper estimate (no limb modes, no axle friction, no
      hysteresis; SHOT-FLEX puts the efficiency 0.04-0.08 lower). Nothing here is measured.`,
  },
};
export const ASSUME_KEYS = Object.keys(ASSUME);

// st: { leverHeld, trigHeld, holder ('brace'|'hooks'|'hooks+nut'|'nut'), latch ('open'|'closing'|'latched'), latchMarks,
//       stopShown, trigState, fired, blocked, shotOn, dryEnd, feOn, hudEff }
export function activeAssumptions(st) {
  const on = new Set();
  if (st.leverHeld || st.trigHeld) on.add("hand");
  if (st.stopShown) on.add("stop");
  if (!st.fired && (st.holder === "brace" || st.holder === "nut")) on.add("unloaded");
  if (!st.fired && (st.latch === "closing" || (st.latchMarks && st.latchMarks.length))) on.add("latch_rule");
  if (!st.fired && st.trigState === "held by friction") on.add("friction_band");
  if (st.fired && !st.blocked) on.add("release_replay");
  if (st.dryEnd) on.add("dry_settle");
  if (st.feOn && !st.fired && (st.holder === "hooks" || st.holder === "hooks+nut")) on.add("lever_chain");
  if (st.hudEff) on.add("bal03");
  return on;
}

// ------------------------------------------------------------------------------------------------- the card's models
const pct = (x, d = 2) => `${(100 * x).toFixed(d)} %`;
const fmtN = (x, d = 3) => (typeof x === "number" && Number.isFinite(x) ? x.toFixed(d) : "–");
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

// the worst column of a pack table against its T-grid bound (manifest error: {bound, measured, unit, against})
export function worstGrid(table) {
  let w = null;
  for (const [k, e] of Object.entries(table?.error || {})) {
    if (!e || typeof e.bound !== "number" || typeof e.measured !== "number" || !(e.bound > 0)) continue;
    const r = e.measured / e.bound;
    if (!w || r > w.ratio) w = { col: k, ratio: r, measured: e.measured, bound: e.bound, unit: e.unit || "", against: e.against || "" };
  }
  return w;
}

const simsOf = (sv, names) => names.filter((n) => sv && sv[n]).map((n) => `${n} ${sv[n]}`).join(", ");

// the lever's invariance line, read from the lever pack (TOY-LEVER-REF: inertia and hand scaled, held numbers)
export function leverInvariance(lm) {
  const inv = lm?.invariance;
  if (!inv) return null;
  const variants = Object.keys(inv.variants || {}).filter((k) => k !== "nominal");
  return {
    variants,
    dF_N: inv.largest_held_force_change_N,
    dAngle_deg: inv.largest_event_angle_change_deg,
    vsStatics_N: inv.largest_held_err_vs_statics_N,
    text: `Held values come from the sims' statics: with the assumed inertias and the hand scaled (${variants.join(", ") || "variants"}), the held hand force moved by at most ${fmtN(inv.largest_held_force_change_N, 4)} N and the catch and stop angles by ${fmtN(inv.largest_event_angle_change_deg, 4)}°. The assumed inertias only change how fast the lever moves.`,
  };
}

// the trigger's: the pack's return_times_ms at inertia x0.8 / x1 / x1.2 (TOY-TRIG-REF): the outcome (returns or stays)
// does not change with the inertia, only the return time does; the break and the band are latch_contact's statics
export function triggerInvariance(tm) {
  const rt = tm?.return_times_ms;
  if (!rt || !rt.rows) return null;
  const keys = Object.keys(rt.rows[0] || {}).filter((k) => /^I(_x[\d.]+)?$/.test(k));
  const same = rt.rows.every((r) => {
    const v = keys.map((k) => r[k]);
    return v.every((x) => x === null) || v.every((x) => typeof x === "number");
  });
  const times = rt.rows.filter((r) => typeof r.I === "number").map((r) => `${fmtN(r[keys[0]], 2)}–${fmtN(r[keys[keys.length - 1]], 2)} ms from ${r.x0_deg}°`);
  return {
    same,
    band: rt.band,
    text: `Held values come from the sims' statics: the break (${fmtN(tm.constants?.break_deg, 3)}°) and where a released trigger stays are latch_contact's torque balance. ${same ? "With the assumed inertia scaled" : "<b>Not shown by the pack</b>: with the inertia scaled"} (${esc(rt.band || "")}), a released trigger ${same ? "comes back or stays exactly as at the nominal inertia" : "changed outcome"}; only the return time changes (${times.join("; ")}). The assumed inertia only changes how fast the trigger moves.`,
  };
}

// ctx: { packs: {cocking, lever, latch, trigger, shot}, audit(sim) -> {audited, reason}, st (state, see mode.js),
//        perf: {meanMs, substeps}, ledger: {lever, trigger} }
export function cardModels(ctx) {
  const { packs, st } = ctx;
  const cm = packs.cocking.manifest, lm = packs.lever.manifest, am = packs.latch.manifest, tm = packs.trigger.manifest;
  const sv = cm.sim_versions || {};
  const out = [];
  const audit = (sims) => sims.map((s) => ({ sim: s, ...ctx.audit(s) }));
  const tab = (name) => packs.cocking.tables[name];
  if (!st.fired) {
    if (st.holder === "hooks" || st.holder === "hooks+nut") {
      const T = tab("hooks"), w = worstGrid(T);
      out.push({ key: "bow_hooks", kind: "table", name: "Bow on the hooks: string, limbs, cams, hand and slot loads against the rear-pin x",
        source: `toy pack part=cocking, table hooks (${simsOf(sv, ["draw_force", "carriage_statics"])})`, audit: audit(["draw_force", "carriage_statics"]),
        bounds: [["T-grid", w ? `worst ${w.col}: ${fmtN(w.measured, 4)} ${w.unit} of its bound ${fmtN(w.bound, 4)} ${w.unit} (${pct(w.ratio, 0)} of it), against ${w.against.split(" at ")[0]}` : "not recorded in the pack"]],
        valid: { lo: T.valid[0], hi: T.valid[1], x: st.xR, unit: "mm rear-pin x" } });
    } else {
      const T = tab("stow"), w = worstGrid(T);
      out.push({ key: "bow_stow", kind: "table", name: "Lever, midarm and carriage in the stow range (the string not on the hooks)",
        source: `toy pack part=cocking, table stow (${simsOf(sv, ["stow_kinematics"])})`, audit: audit(["stow_kinematics"]),
        bounds: [["T-grid", w ? `worst ${w.col}: ${fmtN(w.measured, 4)} ${w.unit} of its bound ${fmtN(w.bound, 4)} ${w.unit}` : "not recorded in the pack"]],
        valid: { lo: T.valid[0], hi: T.valid[1], x: st.xR, unit: "mm rear-pin x" } });
    }
    const c = lm.constants, sc = lm.scheme_choice, ts = sc?.t_step_at_50us?.[c.scheme];
    const ec = lm.elastic_check?.rows || [];
    const dt = ec.length ? Math.max(...ec.map((r) => Math.abs(r.dt_rel))) : null, dE = ec.length ? Math.max(...ec.map((r) => Math.abs(r.dE_rel))) : null;
    const inv = leverInvariance(lm);
    out.push({ key: "lever_model", kind: "reduced model", name: "Lever dynamics: one coordinate, the virtual hand, slot friction, stops as clamps",
      source: `toy lever model ${lm.lever_model_version || ""} on the lever pack (tables from ${simsOf(sv, ["draw_force", "carriage_statics"])})`, audit: [{ sim: "toy lever model", audited: false, reason: "the toy's reduced models have no audit of their own yet" }],
      bounds: [
        ["T-port", "not recorded in the pack (browser against lever_model.py, same step: tested by test_toy_lever.py)"],
        ["T-step", ts ? `${pct(ts.time, 3)} on the flight time, ${pct(ts.speed, 3)} on the arrival speed at ${c.h_s * 1e6} µs (scheme ${c.scheme})` : "not recorded in the pack"],
        ["reduced against full", dt !== null ? `rigid string against shot_dynamics' elastic string: ${pct(dt, 2)} on arrival time, ${pct(dE, 2)} on energy (${ec.length} cases)` : "not recorded in the pack"],
      ],
      invariance: inv ? inv.text : "not recorded in the pack",
      scheme: c.scheme, step: `${c.scheme} step, ${c.h_s * 1e6} µs`,
      valid: { lo: c.stow_stop_deg, hi: c.rear_stop_deg, x: st.theta, unit: "deg lever" } });
    if (st.latch === "closing" || st.latch === "latched" || st.holder === "hooks+nut" || st.holder === "nut") {
      const lsv = am.sim_versions || {};
      out.push({ key: "latch", kind: "table", name: "Latch: nut closing, sear dropping in, hand-over of the string from the hooks to the nut",
        source: `toy pack part=latch (${simsOf(lsv, ["latch_contact", "string_handover"])})`, audit: audit(["latch_contact"]),
        bounds: [["T-grid", am.t_grid ? `the sim's own frames on carriage travel (step ${fmtN(am.travel_step_mm, 3)} mm)` : "not recorded in the pack"]],
        valid: { lo: 0, hi: am.near_mm ?? null, x: st.latchT, unit: "mm from the rear stop" } });
    }
    if (st.holder === "nut") {
      out.push({ key: "latched_bow", kind: "table", name: "Bow held by the nut: the build's latched state (the timeline's stow sample)",
        source: `the build's timeline (${simsOf(sv, ["draw_force"])})`, audit: audit(["draw_force"]), bounds: [["T-grid", "none: one state, the sim's own value"]], valid: null });
    }
    if (st.trigLatched || st.phi > 0) {
      const tc = tm.constants, ss = tm.scheme_study?.sweep || [];
      const tsw = ss.filter((r) => r.scheme === tc.scheme && Math.abs(r.h_s - tc.dt_s) < 1e-12);
      const worstT = tsw.length ? Math.max(...tsw.map((r) => Math.abs(r.err_pct))) : null;
      const aff = Object.values(tm.t_grid_affine_vs_finger_torque || {});
      const affW = aff.length ? aff.reduce((a, b) => (b.measured_N / b.bound_N > a.measured_N / a.bound_N ? b : a)) : null;
      const tsv = tm.sim_versions || {};
      out.push({ key: "trigger_table", kind: "table", name: `Trigger creep: finger force, sear and nut on the trigger angle (model ${tm.play_model})`,
        source: `toy pack part=trigger (${simsOf(tsv, ["latch_contact"])}), at ${fmtN(tm.string_force_N, 1)} N latched`, audit: audit(["latch_contact"]),
        bounds: [["T-grid", affW ? `finger force affine in the string force: worst ${fmtN(affW.measured_N, 6)} N of ${fmtN(affW.bound_N, 2)} N` : "not recorded in the pack"]],
        valid: { lo: 0, hi: tc.break_deg, x: st.phi, unit: "deg trigger" } });
      const ti = triggerInvariance(tm);
      out.push({ key: "trigger_model", kind: "reduced model", name: "Trigger dynamics: one coordinate, the virtual finger, stick and slip",
        source: `toy trigger model (pack part=trigger, ${tm.trigger_part_version ? `version ${tm.trigger_part_version}` : ""})`, audit: [{ sim: "toy trigger model", audited: false, reason: "the toy's reduced models have no audit of their own yet" }],
        bounds: [
          ["T-port", "not recorded in the pack (browser against trigger_model.py: tested by test_toy_trigger.py)"],
          ["T-step", worstT !== null ? `${fmtN(worstT, 3)} % on the return time at ${tc.dt_s * 1e6} µs (scheme ${tc.scheme})` : "not recorded in the pack"],
          ["reduced against full", `sear and nut reflected inertia ${pct(tm.sear_nut_reflected_inertia?.ratio_to_trigger ?? NaN, 3)} of the trigger's, neglected`],
        ],
        invariance: ti ? ti.text : "not recorded in the pack",
        scheme: tc.scheme, step: `${tc.scheme} step, ${tc.dt_s * 1e6} µs`,
        valid: { lo: 0, hi: tc.overtravel_deg, x: st.phi, unit: "deg trigger" } });
    }
  } else {
    const rr = tm.release_replay || {};
    out.push({ key: "release_replay", kind: "replay", name: "Nut and sear opening after the break",
      source: `toy pack part=trigger release_replay (TRIG-STOPS release model, ${rr.model || ""}, bolt ${rr.bolt_gr} gr, step ${fmtN((rr.dt_s ?? NaN) * 1e6, 2)} µs)`, audit: audit(["latch_contact"]).map((a) => ({ ...a, sim: "TRIG-STOPS release model", audited: false, reason: "a separate model, no audit record in the build" })),
      bounds: [["T-port", "the stored frames, linear between them"]], valid: { lo: 0, hi: st.replayEnd_ms, x: st.replay_ms, unit: "ms after the break" } });
    if (packs.shot) {
      const m = packs.shot.manifest || {};
      const ssv = m.sim_versions || {};
      out.push({ key: "shot", kind: "replay", name: st.dry ? "Dry fire: the shot sim's own run, replayed" : "Shot and ring-down: the shot sim's own run, replayed",
        source: `toy pack part=shot (${simsOf(ssv, ["shot_dynamics", "ringdown"]) || "shot_dynamics"}; ${st.dry ? "no bolt" : `${m.bolt_gr ?? ""} gr`}, EA ${m.ea_kN ?? ""} kN)`, audit: audit(["shot_dynamics"]),
        bounds: [["T-port", "the run's stored records, cubic between them using the stored speeds (tested by test_toy_shot.py)"]],
        valid: { lo: 0, hi: st.shotEnd_ms, x: st.shot_ms, unit: "ms after the break" } });
    }
  }
  for (const k of ctx.active || []) out.push({ key: `assume_${k}`, kind: "assumption", name: ASSUME[k].label, source: ASSUME[k].where, audit: [], bounds: [], valid: null });
  return out;
}

// the card's HTML (the panel style of the strip's notes)
export function cardHtml(models, live) {
  const inside = (v) => {
    if (!v || typeof v.x !== "number" || v.hi === null || v.hi === undefined) return v ? `<span class="muted">range ${fmtN(v.lo, 2)}…${v.hi === null || v.hi === undefined ? "–" : fmtN(v.hi, 2)} ${esc(v.unit)}</span>` : "";
    const ok = v.x >= Math.min(v.lo, v.hi) - 1e-9 && v.x <= Math.max(v.lo, v.hi) + 1e-9;
    return `<span class="badge ${ok ? "ok" : "fail"}" data-valid="${ok ? "inside" : "outside"}">${ok ? "inside" : "outside"} its valid range</span> <span class="muted">${fmtN(v.x, 3)} in ${fmtN(Math.min(v.lo, v.hi), 2)}…${fmtN(Math.max(v.lo, v.hi), 2)} ${esc(v.unit)}</span>`;
  };
  const badge = (a) => `<span class="badge ${a.audited ? "aud" : "nv"}" title="${esc(a.reason)}">${esc(a.sim)}: ${a.audited ? "audited" : "not audited"}</span>`; // the word for a physical test is never used in Play
  const rows = models.map((m) => `<div class="toy-acc-m" data-model="${esc(m.key)}" data-kind="${esc(m.kind)}">
    <b>${esc(m.name)}</b> <span class="badge">${esc(m.kind)}</span><br>
    <span class="muted">source:</span> ${esc(m.source)} ${(m.audit || []).map(badge).join(" ")}
    ${(m.bounds || []).map(([k, v]) => `<br><span class="muted">${esc(k)}:</span> ${v}`).join("")}
    ${m.step ? `<br><span class="muted">integrator:</span> <span data-scheme="${esc(m.scheme)}">${esc(m.step)}</span>` : ""}
    ${m.invariance ? `<br><span class="muted">what the assumed inputs change:</span> <span class="toy-acc-inv">${m.invariance}</span>` : ""}
    ${m.valid ? `<br>${inside(m.valid)}` : ""}</div>`).join("");
  const L = live.ledger, T = live.tledger;
  const led = L ? `<div class="toy-acc-m" data-model="ledger"><b>Energy ledger, lever</b> (J, this session since the last reset): hand work ${fmtN(L.W_hand, 4)} ·
    friction ${fmtN(L.E_fric, 4)} · stops ${fmtN(L.E_stop, 4)} · bow and pick-up ${fmtN(L.E_bow + L.E_pick, 4)} · kinetic and stored ${fmtN(L.E - L.E0, 4)} ·
    <b>residual ${fmtN(L.residual_J, 6)}</b> (the scheme may lose energy, never create it: created ${fmtN(L.created_J, 6)})</div>` : "";
  const tled = T ? `<div class="toy-acc-m" data-model="tledger"><b>Energy ledger, trigger</b> (J): finger work ${fmtN(T.W_hand, 6)} · friction ${fmtN(T.E_fric, 6)} ·
    stops ${fmtN(T.E_stop, 6)} · stored ${fmtN(T.E_stored, 6)} · <b>created ${fmtN(T.created, 9)}</b></div>` : "";
  const ph = `<div class="toy-acc-m" data-model="perf"><b>Physics time per frame on this device</b>: ${live.perf.meanMs === null ? "measuring…" : `${fmtN(live.perf.meanMs, 3)} ms`} (mean over the last second, ${live.perf.substeps === null ? "–" : fmtN(live.perf.substeps, 0)} steps per frame)</div>`;
  return `<div class="toy-acc"><b>Accuracy of what Play shows now</b> <span class="muted">(${esc(live.state)})</span>${rows}${led}${tled}${ph}
    <div class="muted">Every value above is read from the toy packs' manifests or the live state. Labels: simulated, measured or assumed; nothing in Play is measured.</div></div>`;
}
