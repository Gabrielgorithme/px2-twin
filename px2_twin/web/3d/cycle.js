// Cycle contract reader for the 3D viewer.
//
// Two sources, one structure for the viewer:
//   1. contract v1 (CORE-04, docs/core/cycle_contract.md): POST /api/cycle -> readV1(). The default.
//   2. the VIS-01 draft adapter, adaptRunToDraft(), built from /api/run. Kept as the fallback when
//      /api/cycle does not answer (older server) or with ?contract=draft.
// Neither reader computes physics. readV1() copies payload values as they are (no rounding, no
// interpolation, no clamping); a sample with no value for something keeps it absent.
//
// Structure the viewer reads (both sources):
// {
//   contract: "px2.cycle", kind: "v1" | "draft", version, source,
//   phases: [{ key, label, sims: [..], note, frames: [frameIndex, ..], segments: [..] }],   // fixed order, PHASES
//   frames: [{ phase, sim, sample, n_samples, note, basis,
//              scalars:  { name: { v, unit, sim, prov, basis } },
//              points:   { name: [x, y, z] },                                  // frame B, mm
//              polylines:{ name: [[x, y, z], ..] },
//              forces:   [{ key, on, at_B: [x,y,z], dir_B: [x,y,z], N, sim, prov, basis, note }],
//              contacts: [{ key, at_B: [x,y,z], normal_B: [x,y,z], N, sim, prov, basis }],
//              derived:  { polylines: { name: why }, points: { name: why } } }],   // drawn by assumption
//   checks: [...the run's CheckResult list...],
//   audit: { sim: { audited: bool, reason } },   // a sim with no entry is NOT audited
//   assumptions: [ "..." ],
// }
// v1 frames also carry: u, segment, simulated, coord, holder, valueOnly (forces with no point or
// direction), missing, notes, idx (index of the payload sample).
//
// Draft frames: frame.basis "sim" | "reversed" (a sim path replayed in another order: assumed).

// What the v1 reader reads from the payload. px2_twin/web/3d/test_viewer3d.py parses this block
// (between the two marker lines) and checks every listed field on the payload the viewer loads.
// V1_READS-BEGIN
export const V1_READS = {
  "request": { "n": 241, "include_shapes": true },
  "timeline": ["contract_version", "preset_name", "cad_version", "phases", "segments", "seams", "events", "samples", "validation", "parts"],
  "segment": ["phase", "name", "u0", "u1", "simulated", "sources", "description", "coord_name", "coord_unit"],
  "sample": ["u", "phase", "segment", "phase_progress", "coord_name", "coord_value", "coord_unit", "simulated", "string_holder", "poses", "shapes", "scalars", "forces", "contacts", "missing", "notes"],
  "labelled": ["source", "provenance", "basis"],
  "pose": ["origin_B", "axis_B", "angle_deg"],
  "shape": ["points_B"],
  "scalar": ["value", "unit"],
  "force": ["id", "on", "value_N", "point_B", "direction_B", "note"],
  "contact": ["id", "active", "evaluated", "point_B", "normal_B", "normal_on", "normal_force_N"],
  "missing": ["item", "reason", "owner"],
  "seam": ["u", "between", "quantity", "before", "after", "delta", "unit"],
  "event": ["u", "phase", "msg"],
  "validation_sim": ["status", "audit_current", "chain_current"],
  "basis": ["sim", "derived", "held", "mirrored", "adapter"],
  "provenance": ["assumed", "simulated", "measured"],
  "value_only_forces": ["hand_on_lever", "trigger_finger"],
  "point_poses": ["lever", "midarm", "carriage", "nut", "sear", "trigger", "cam_left", "limb_tip_left"],
  "nock_scalars": ["string_x_B", "string_z_B"]
};
// V1_READS-END

// Gabriel 12-20 ("no simulation during stowing needs to be fixed"): the return stroke has no load model, but its motion
// is mechanism geometry: the carriage on its straight slot, lever and midarm by closure, the string held on the nut. It
// is labelled what it is, "unloaded, kinematic only", not "no simulation" (and no force is read into it).
export const KINEMATIC_ONLY = { "stow.return_cocked": "unloaded, kinematic only" };
export const kinematicOnly = (phase, seg) => KINEMATIC_ONLY[`${phase}.${seg}`] || null;

export const PHASES = [
  { key: "return", label: "Return" },
  { key: "catch", label: "Catch" },
  { key: "draw", label: "Draw" },
  { key: "latch", label: "Latch" },
  { key: "stow", label: "Stow" },
  { key: "trigger_pull", label: "Trigger pull" },
  { key: "release", label: "Release" },
  { key: "launch", label: "Launch" },
  { key: "after_shot", label: "After-shot" },
];

const PROV_RANK = { assumed: 0, simulated: 1, measured: 2 };

// Provenance of every value a sim outputs = the weakest validation_level among that sim's
// checks. Conservative: draw_force has an `assumed` check (E not measured), so its forces
// are labelled assumed.
export function provenanceBySim(checks) {
  const out = {};
  for (const c of checks || []) {
    const lvl = c.validation_level in PROV_RANK ? c.validation_level : "assumed";
    if (!(c.sim in out) || PROV_RANK[lvl] < PROV_RANK[out[c.sim]]) out[c.sim] = lvl;
  }
  return out;
}

function sc(v, unit, sim, prov) {
  return { v, unit, sim, prov };
}

// y of a 2D (XZ) simulation output. The XZ sims are planar; the viewer places them on the
// mid-plane y = 0. That is a drawing convention (assumed), stated in `assumptions`.
const Y_MID = 0.0;

function xz(p) {
  return p ? [p[0], Y_MID, p[1]] : null;
}

function latchFrame(f, i, n, prov) {
  const sim = "latch_contact";
  const p = prov[sim] || "assumed";
  const fr = {
    sim,
    sample: i,
    n_samples: n,
    note: `latch_contact frame ${i} (${f.phase}, t = ${f.t_mm} mm)`,
    scalars: {
      t_mm: sc(f.t_mm, "mm", sim, p),
      nut_deg: sc(f.nut_deg, "deg", sim, p),
      sear_deg: sc(f.sear_deg, "deg", sim, p),
      trigger_deg: sc(f.trigger_deg, "deg", sim, p),
      carriage_tilt_deg: sc(f.carriage_tilt_deg, "deg", sim, p),
      F_trigger_N: sc(f.F_trigger_N, "N", sim, p),
      N_nut_sear_N: sc(f.N_ns_N, "N", sim, p),
      N_sear_trigger_N: sc(f.N_st_N, "N", sim, p),
    },
    labels: { holder: f.holder, latch_phase: f.phase },
    basis: "sim",
    basis_note: "",
    derived: { polylines: {}, points: { string_B: Y0_NOTE, rear_pin_B: Y0_NOTE }, contacts: Y0_NOTE },
    points: { string_B: xz(f.string_B), rear_pin_B: xz(f.rear_pin_B) },
    polylines: {},
    forces: [],
    contacts: [],
  };
  if (f.contact_ns_B && f.fn_ns_B) {
    const at = xz(f.contact_ns_B);
    const n = [f.fn_ns_B[0], 0, f.fn_ns_B[1]];
    fr.contacts.push({ key: "nut-sear", at_B: at, normal_B: n, N: f.N_ns_N, sim, prov: p });
    fr.forces.push({ key: "N nut-sear (along fn_ns_B)", at_B: at, dir_B: n, N: f.N_ns_N, sim, prov: p });
  }
  if (f.contact_st_B && f.fn_st_B) {
    const at = xz(f.contact_st_B);
    const n = [f.fn_st_B[0], 0, f.fn_st_B[1]];
    fr.contacts.push({ key: "sear-trigger", at_B: at, normal_B: n, N: f.N_st_N, sim, prov: p });
    fr.forces.push({ key: "N sear-trigger (along fn_st_B)", at_B: at, dir_B: n, N: f.N_st_N, sim, prov: p });
  }
  return fr;
}

const Y0_NOTE = "placed at y = 0 (XZ sim, convention)";

function stowFrame(s, i, n, prov, reversed) {
  const sim = "stow_kinematics";
  // Reversed = the Return phase. No simulation computes the return: the stow samples are replayed
  // backwards. Every value shown there is therefore `assumed`, whatever the stow sim's own level.
  const p = reversed ? "assumed" : prov[sim] || "assumed";
  return {
    sim,
    sample: i,
    n_samples: n,
    basis: reversed ? "reversed" : "sim",
    basis_note: reversed ? "no simulation of the return: stow_kinematics path replayed backwards" : "",
    derived: {
      polylines: {},
      points: Object.fromEntries(["rear_pin_B", "front_pin_B", "closer_rod_B", "string_seat_B", "lever_joint_B"].map((k) => [k, Y0_NOTE])),
    },
    note: `stow_kinematics sample ${i}${reversed ? " (stow path run backwards)" : ""}, progress ${s.progress.toFixed(3)}`,
    scalars: {
      progress: sc(s.progress, "-", sim, p),
      rear_pin_x_B: sc(s.rear_pin_x_B, "mm", sim, p),
      rear_pin_z_B: sc(s.rear_pin_z_B, "mm", sim, p),
      tilt_deg: sc(s.tilt_deg, "deg", sim, p),
      plate_to_string_clr_mm: sc(s.plate_to_string_clr_mm, "mm", sim, p),
    },
    labels: {},
    points: {
      rear_pin_B: [s.rear_pin_x_B, Y_MID, s.rear_pin_z_B],
      front_pin_B: [s.front_pin_x_B, Y_MID, s.front_pin_z_B],
      closer_rod_B: [s.closer_rod_x_B, Y_MID, s.closer_rod_z_B],
      string_seat_B: [s.string_seat_x_B, Y_MID, s.string_seat_z_B],
      lever_joint_B: xz(s.lever_joint_B),
    },
    polylines: {},
    forces: [],
    contacts: [],
  };
}

function drawFrame(pt, i, n, prov, ctx) {
  const sim = "draw_force";
  const p = prov[sim] || "assumed";
  const zs = ctx.string_z_B;
  const at = [pt.string_x_B, Y_MID, zs];
  const limbZ = ctx.limb_z_B;
  const limb = (pt.limb_xy || []).map((q) => [q[0], q[1], 0]);
  const polylines = {};
  const derived = { polylines: {}, points: {} };
  const MIRROR = "mirror of +Y (symmetry assumed)";
  // draw_force solves one side (+Y). The -Y side is drawn mirrored: assumed symmetric, and marked
  // as such in `derived` so the overlay draws it dashed with an `assumed` label.
  limbZ.forEach((z, k) => {
    polylines[`limb_pY_${k}`] = limb.map((q) => [q[0], q[1], z]);
    polylines[`limb_mY_${k}`] = limb.map((q) => [q[0], -q[1], z]);
    derived.polylines[`limb_mY_${k}`] = MIRROR;
  });
  if (pt.primary_tangent_xy) {
    const t = pt.primary_tangent_xy;
    const zp = ctx.primary_track_z_B;
    polylines.primary_string_pY = [[t[0], t[1], zp], [pt.string_x_B, 0, zp]];
    polylines.primary_string_mY = [[pt.string_x_B, 0, zp], [t[0], -t[1], zp]];
    derived.polylines.primary_string_mY = MIRROR;
  }
  return {
    sim,
    sample: i,
    n_samples: n,
    basis: "sim",
    basis_note: "",
    derived,
    z_note: "XY results are drawn at CAD heights (limb, string track and axle z read from the mesh)",
    note: `draw_force point ${i}, draw ${pt.draw_mm.toFixed(2)} mm`,
    scalars: {
      draw_mm: sc(pt.draw_mm, "mm", sim, p),
      hook_N: sc(pt.hook_N, "N", sim, p),
      Tp_N: sc(pt.Tp_N, "N", sim, p),
      Ts_N: sc(pt.Ts_N, "N", sim, p),
      strain_pct: sc(pt.strain_pct, "%", sim, p),
      U_J: sc(pt.U_J, "J", sim, p),
      cam_phi_deg: sc(pt.phi_deg, "deg", sim, p),
    },
    labels: {},
    points: { string_B: at, cam_axle_pY_B: [pt.axle_xy[0], pt.axle_xy[1], ctx.axle_z_B] },
    polylines,
    forces: [{ key: "string on hook (+x)", at_B: at, dir_B: [1, 0, 0], N: pt.hook_N, sim, prov: p }],
    contacts: [],
  };
}

export function adaptRunToDraft(run, cad) {
  const prov = provenanceBySim(run.checks);
  const sims = run.sims || {};
  const design = run.design || {};
  const frames = [];
  const phases = PHASES.map((ph) => ({ ...ph, sims: [], note: "", frames: [] }));
  const byKey = Object.fromEntries(phases.map((p) => [p.key, p]));
  const push = (key, fr) => {
    fr.phase = key;
    byKey[key].frames.push(frames.length);
    frames.push(fr);
    if (!byKey[key].sims.includes(fr.sim)) byKey[key].sims.push(fr.sim);
  };

  const sk = sims.stow_kinematics;
  const df = sims.draw_force;
  const lc = sims.latch_contact;

  // return: carriage from stowed back to the catch. Quasi-static kinematics, same path as stow
  // run backwards (the stow sim has no time or inertia).
  if (sk && sk.samples) {
    const n = sk.samples.length;
    for (let i = n - 1; i >= 0; i--) push("return", stowFrame(sk.samples[i], i, n, prov, true));
    byKey.return.note = "ASSUMED, not simulated: stow_kinematics samples replayed in reverse order";
  }
  byKey.catch.note = "no simulation of the catch yet";

  if (df && df.points) {
    const ctx = {
      string_z_B: design.carriage?.zs ?? null,
      limb_z_B: cad?.limb?.z_centres_B ?? [],
      primary_track_z_B: cad?.cam?.primary_track_z_B ?? design.carriage?.zs ?? 0,
      axle_z_B: cad?.cam?.axle_z_B ?? 0,
    };
    const n = df.points.length;
    df.points.forEach((pt, i) => push("draw", drawFrame(pt, i, n, prov, ctx)));
  }

  if (lc && lc.frames) {
    const n = lc.frames.length;
    const map = { approach: "latch", rear_stop: "latch", pull_away: "latch", trigger_pull: "trigger_pull", fire: "release" };
    lc.frames.forEach((f, i) => {
      const key = map[f.phase];
      if (key) push(key, latchFrame(f, i, n, prov));
    });
    byKey.latch.note = "latch_contact approach, rear_stop and pull_away frames";
  }

  if (sk && sk.samples) {
    const n = sk.samples.length;
    sk.samples.forEach((s, i) => push("stow", stowFrame(s, i, n, prov, false)));
  }
  byKey.launch.note = "no simulation yet (BAL)";
  byKey.after_shot.note = "no simulation yet (BAL)";

  const simNames = Object.keys(sims);
  const audit = Object.fromEntries(
    simNames.map((s) => [s, { audited: false, reason: "no audit registry yet (CORE-05)" }])
  );

  return {
    contract: "px2.cycle",
    kind: "draft",
    version: "0.1-draft",
    source: "vis-draft-adapter",
    preset: run.preset_name,
    cad_version: run.cad_version,
    phases,
    frames,
    checks: run.checks || [],
    audit,
    provenance_by_sim: prov,
    assumptions: [
      "XZ simulations (latch_contact, stow_kinematics, draw string point) are drawn on the mid-plane y = 0.",
      "draw_force solves the +Y limb; the -Y limb and string half are drawn mirrored (symmetry assumed).",
      "Return is not simulated: it replays the stow_kinematics path backwards, and every value shown in Return is labelled assumed.",
      "XY results (limb shape, string, cam axle) are drawn at CAD heights z read from the mesh.",
      "Value provenance = weakest validation_level among the checks of the sim that produced it.",
      "Frame order inside a phase is sample order; the timeline has no physical time yet.",
    ],
  };
}

// Audit state of a sim. Fails closed: no registry, no entry, or anything but `audited === true`
// means NOT audited. An audit is not a physical validation: the viewer never shows a sim as
// "validated" (that word is for physical tests).
export function auditState(contract, sim) {
  const e = contract?.audit?.[sim];
  if (e && e.audited === true) return { audited: true, reason: e.reason || "audit passed" };
  return { audited: false, reason: (e && e.reason) || "no audit record for this simulation" };
}

export function auditBadge(contract, sim) {
  const a = auditState(contract, sim);
  const esc = String(a.reason).replace(/"/g, "&quot;");
  return a.audited
    ? `<span class="badge aud" title="${esc}">audited · not validated</span>`
    : `<span class="badge nv" title="${esc}">not audited · not validated</span>`;
}

export function notAuditedSims(contract) {
  const sims = new Set([...(contract?.frames || []).map((f) => f.sim), ...(contract?.checks || []).map((c) => c.sim)]);
  return [...sims].filter((s) => s && !auditState(contract, s).audited);
}

// ---------------------------------------------------------------- contract v1 reader
const BASIS_WHY = {
  mirrored: "mirror of +Y (symmetry assumed)",
  held: "held: a sim output shown where that sim did not solve",
  adapter: "adapter: written by the cycle adapter, no sim computes it",
};
const BASIS_SHORT = { mirrored: "mirrored", held: "held", adapter: "adapter" };

// `sim` and `derived` are drawn solid; every other basis is drawn dashed / amber with its reason.
export function isSimBasis(b) {
  return b === "sim" || b === "derived";
}

const isVec3 = (v) => Array.isArray(v) && v.length === 3 && v.every((x) => typeof x === "number" && Number.isFinite(x));

// Structural check of a v1 payload against V1_READS: the same checks as the pytest on the
// payload the viewer loads. Problems are listed in the Notes; nothing is repaired.
export function checkV1Payload(p) {
  const R = V1_READS;
  const bad = [];
  const need = (obj, keys, where) => {
    for (const k of keys) if (!obj || !(k in obj)) bad.push(`${where}: no "${k}"`);
  };
  need(p, R.timeline, "timeline");
  if (bad.length) return bad;
  (p.segments || []).forEach((s, i) => need(s, R.segment, `segment ${i}`));
  (p.seams || []).forEach((s, i) => need(s, R.seam, `seam ${i}`));
  (p.events || []).forEach((s, i) => need(s, R.event, `event ${i}`));
  for (const [k, v] of Object.entries(p.validation?.sims || {})) need(v, R.validation_sim, `validation.sims.${k}`);
  const lab = (o, where) => {
    need(o, R.labelled, where);
    if (o && !R.basis.includes(o.basis)) bad.push(`${where}: unknown basis ${o.basis}`);
    if (o && !R.provenance.includes(o.provenance)) bad.push(`${where}: unknown provenance ${o.provenance}`);
  };
  let lastU = -Infinity;
  p.samples.forEach((s, i) => {
    const w = `sample ${i}`;
    need(s, R.sample, w);
    if (!(s.u >= lastU)) bad.push(`${w}: u not increasing`);
    lastU = s.u;
    if (!p.segments.some((g) => g.phase === s.phase && g.name === s.segment)) bad.push(`${w}: segment ${s.phase}.${s.segment} not in segments`);
    for (const [k, v] of Object.entries(s.poses || {})) {
      need(v, R.pose, `${w} pose ${k}`);
      lab(v, `${w} pose ${k}`);
    }
    for (const [k, v] of Object.entries(s.shapes || {})) {
      need(v, R.shape, `${w} shape ${k}`);
      lab(v, `${w} shape ${k}`);
      if (!(v.points_B || []).every(isVec3)) bad.push(`${w} shape ${k}: point not [x, y, z]`);
    }
    for (const [k, v] of Object.entries(s.scalars || {})) {
      need(v, R.scalar, `${w} scalar ${k}`);
      lab(v, `${w} scalar ${k}`);
    }
    for (const f of s.forces || []) {
      need(f, R.force, `${w} force`);
      lab(f, `${w} force ${f.id}`);
      const drawable = isVec3(f.point_B) && isVec3(f.direction_B);
      if (!drawable && !R.value_only_forces.includes(f.id)) bad.push(`${w} force ${f.id}: no point/direction and not a known value-only force`);
    }
    for (const c of s.contacts || []) {
      need(c, R.contact, `${w} contact`);
      lab(c, `${w} contact ${c.id}`);
    }
    for (const m of s.missing || []) need(m, R.missing, `${w} missing`);
  });
  return bad;
}

export function v1Frame(s, i, n, seg) { // TOY-SHELL: exported for Play's live sample
  const sim = seg?.sources?.[0] || "none";
  const scalars = {};
  for (const [k, v] of Object.entries(s.scalars || {})) {
    if (v && typeof v === "object" && "value" in v) scalars[k] = { v: v.value, unit: v.unit, sim: v.source, prov: v.provenance, basis: v.basis };
  }
  const derived = { polylines: {}, points: {} };
  const pointShort = {};
  const points = {};
  const pointBasis = {};
  for (const id of V1_READS.point_poses) {
    const pose = s.poses?.[id];
    if (!pose || !isVec3(pose.origin_B)) continue;
    points[id] = pose.origin_B;
    pointBasis[id] = pose.basis;
    if (!isSimBasis(pose.basis)) {
      derived.points[id] = BASIS_WHY[pose.basis] || pose.basis;
      pointShort[id] = BASIS_SHORT[pose.basis] || pose.basis;
    }
  }
  const [kx, kz] = V1_READS.nock_scalars;
  const sx = s.scalars?.[kx];
  const sz = s.scalars?.[kz];
  if (sx && sz && typeof sx.value === "number" && typeof sz.value === "number") {
    points.nock = [sx.value, 0, sz.value];
    pointBasis.nock = sx.basis;
    if (!isSimBasis(sx.basis)) {
      derived.points.nock = BASIS_WHY[sx.basis] || sx.basis;
      pointShort.nock = BASIS_SHORT[sx.basis] || sx.basis;
    }
  }
  const polylines = {};
  const polyBasis = {};
  for (const [k, sh] of Object.entries(s.shapes || {})) {
    if (!sh.points_B || sh.points_B.length < 2) continue;
    polylines[k] = sh.points_B;
    polyBasis[k] = sh.basis;
    if (!isSimBasis(sh.basis)) derived.polylines[k] = BASIS_WHY[sh.basis] || sh.basis;
  }
  const forces = [];
  const valueOnly = [];
  for (const f of s.forces || []) {
    const base = { key: f.id, on: f.on, N: f.value_N, sim: f.source, prov: f.provenance, basis: f.basis, note: f.note || "" };
    if (isVec3(f.point_B) && isVec3(f.direction_B)) forces.push({ ...base, at_B: f.point_B, dir_B: f.direction_B });
    else valueOnly.push({ ...base, reason: "the sim exports no point and direction: value only, no arrow" });
  }
  const contacts = [];
  for (const c of s.contacts || []) {
    if (!c.active || !isVec3(c.point_B)) continue;
    contacts.push({ key: c.id, on: c.normal_on, at_B: c.point_B, normal_B: c.normal_B, N: c.normal_force_N, sim: c.source, prov: c.provenance, basis: c.basis, evaluated: c.evaluated });
  }
  return {
    idx: i,
    u: s.u,
    phase: s.phase,
    segment: s.segment,
    simulated: s.simulated === true,
    sim,
    sources: seg?.sources || [],
    sample: i,
    n_samples: n,
    basis: s.simulated === true ? "sim" : "not_simulated",
    basis_note: s.simulated === true ? "" : seg?.description || "",
    coord: { name: s.coord_name, value: s.coord_value, unit: s.coord_unit },
    holder: s.string_holder,
    note: `${s.phase}.${s.segment}`,
    scalars,
    labels: { holder: s.string_holder },
    points,
    pointBasis,
    pointShort,
    polylines,
    polyBasis,
    forces,
    valueOnly,
    contacts,
    derived,
    missing: s.missing || [],
    notes: s.notes || [],
  };
}

// Audit badge per sim from the contract's validation block (1.1.0): audited only when the
// registry says audited AND the audit and the chain are current. Anything else: not audited.
function auditFromValidation(val) {
  const out = {};
  for (const [sim, v] of Object.entries(val?.sims || {})) {
    const ok = v.status === "audited" && v.audit_current === true && v.chain_current === true;
    const why = (v.reasons || []).join("; ");
    out[sim] = { audited: ok, reason: ok ? "audit current (CORE-05 registry)" : `status ${v.status}${v.chain_current === false ? ", chain not current" : ""}${why ? `: ${why}` : ""}` };
  }
  return out;
}

export function readV1(p, run) {
  const segs = p.segments || [];
  const phases = PHASES.map((ph) => {
    const sg = segs.filter((s) => s.phase === ph.key);
    const nos = sg.filter((s) => !s.simulated);
    return {
      ...ph,
      sims: [...new Set(sg.flatMap((s) => s.sources || []))],
      note: nos.map((s) => `${s.name}: no simulation. ${s.description}`).join(" "),
      frames: [],
      segments: sg,
    };
  });
  const byKey = Object.fromEntries(phases.map((x) => [x.key, x]));
  const n = p.samples.length;
  const frames = p.samples.map((s, i) => {
    const seg = segs.find((g) => g.phase === s.phase && g.name === s.segment);
    const fr = v1Frame(s, i, n, seg);
    byKey[s.phase]?.frames.push(i);
    return fr;
  });
  return {
    contract: "px2.cycle",
    kind: "v1",
    version: p.contract_version,
    source: "core v1, POST /api/cycle",
    preset: p.preset_name,
    cad_version: p.cad_version,
    phases,
    frames,
    segments: segs,
    seams: p.seams || [],
    events: p.events || [],
    point_results: p.point_results || [],
    checks: run?.checks || [],
    audit: auditFromValidation(p.validation),
    problems: checkV1Payload(p),
    assumptions: [
      "Right side (cam_right, limb_tip_right, right limbs, string half and cable, right axle load) = the left result mirrored y → −y: basis mirrored, assumed (contract §5).",
      "XZ parts (lever, midarm, carriage, nut, sear, trigger) and their forces are placed at y = 0: no sim models y (contract §5).",
      "stow.return_cocked: carriage path written by the adapter, latched state held: no simulation.",
      p.samples.some((s) => (s.phase === "launch" || s.phase === "after_shot") && s.simulated === true)
        ? "launch and after_shot: shot_dynamics timeline samples in physical time (contract 1.2.0), re-indexed, never recomputed; held parts (carriage, lever, nut …) are marked held."
        : "launch and after_shot: no simulation in this payload (no shot asked for); the values shown there are held.",
      ...((p.segments || []).some((g) => g.name === "ring_down")
        ? ["after_shot.ring_down (TWIN-RING): the shot run on past BAL-03's audited end until the bow and string settle or the model's valid end; simulated, not audited; each such sample carries scalars.past_audited_end."]
        : []),
      "u is a presentation scale, not time: all modelled phases are quasi-static.",
      "Between two samples of one segment the drawing is blended for smooth motion; every number shown is one payload sample (the nearest).",
      "The CAD meshes are static in the exported Load pose (TWIN-7 moves them).",
    ],
  };
}

// Load the contract. v1 from POST /api/cycle (same preset and overrides as /api/run); the draft
// adapter only when that fails or when `prefer` is "draft". Returns { contract, payload }.
export async function loadCycle(run, cad, req, prefer = "v1", fetchFn = fetch) {
  let why = prefer === "draft" ? "draft requested (?contract=draft)" : "";
  if (prefer !== "draft") {
    try {
      const r = await fetchFn("/api/cycle", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...req, ...V1_READS.request }),
      });
      if (r.ok) {
        const p = await r.json();
        if (p && /^1\./.test(String(p.contract_version)) && Array.isArray(p.samples) && p.samples.length) {
          return { contract: readV1(p, run), payload: p };
        }
        why = `POST /api/cycle answered without a v1 timeline (contract_version ${p?.contract_version})`;
      } else why = `POST /api/cycle failed: ${r.status}`;
    } catch (e) {
      why = `POST /api/cycle failed: ${e}`;
    }
  }
  const c = adaptRunToDraft(run, cad);
  c.fallback_reason = why;
  return { contract: c, payload: null };
}

// TWIN-9: the twin payload of one shot setting, POST /api/twin/timeline (TWIN-6). Same contract v1
// body as /api/cycle plus `shot`, `build`, `twin_request`, `cache`. While the build warms the server
// answers 202 with a progress text: polled every 2 s, `onWait(text)` shows it. Returns the payload.
export async function fetchTwin(url, init, onWait = () => {}, fetchFn = fetch, maxWaitS = 300) {
  const t0 = Date.now();
  for (;;) {
    const r = await fetchFn(url, init);
    if (r.status === 202) {
      const j = await r.json();
      onWait(`build ${j.build} warming: ${j.progress}`);
      if ((Date.now() - t0) / 1000 > maxWaitS) throw new Error(`${url}: still warming after ${maxWaitS} s (${j.progress})`);
      await new Promise((res) => setTimeout(res, 2000));
      continue;
    }
    if (!r.ok) throw new Error(`${url} failed: ${r.status} ${(await r.text()).slice(0, 200)}`);
    return r.json();
  }
}

// TWIN-SMOOTH: the twin answer's display layer (no jumps between stages, the bolt on the rail before the shot and in
// flight after it; px2_twin/core/cycle_smooth.py). Opt-in on the API: every twin answer the 3D view plays asks for it.
export const TWIN_SMOOTH = true;
export const TWIN_REQUEST = { n: V1_READS.request.n, include_shapes: V1_READS.request.include_shapes };
// TWIN-RING: the viewer asks for the after-shot ring-down (segment after_shot.ring_down, past BAL-03's audited end)
export const TWIN_RINGDOWN = true;

export function loadTwinTimeline(req, onWait, fetchFn = fetch) {
  return fetchTwin("/api/twin/timeline", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(Object.assign({ ...req, ...TWIN_REQUEST, effort: true }, { smooth: TWIN_SMOOTH, fe: true })), // TWIN-10: the effort block (TWIN-8, opt-in); TWIN-SMOOTH; FE-LIVE
  }, onWait, fetchFn);
}

// Timeline mapping. Each phase gets a band; phases with frames weigh 1, empty phases 0.35.
// Inside a band every frame owns an equal slot, in sample order; uOfFrame() returns the middle of
// the slot, so a value rounded by the slider (15 digits) still lands on the same sample.
// Scrubbing returns the frame whose slot contains u: no interpolation between samples.
export function buildTimeline(contract) {
  if (contract.kind === "v1") return buildTimelineV1(contract);
  const w = contract.phases.map((p) => (p.frames.length ? 1 : 0.35));
  const total = w.reduce((a, b) => a + b, 0);
  let acc = 0;
  const bands = contract.phases.map((p, k) => {
    const u0 = acc / total;
    acc += w[k];
    // assumed: the phase has frames but none is a sim's own computation (Return in the draft)
    const assumed = p.frames.length > 0 && p.frames.every((i) => contract.frames[i].basis && contract.frames[i].basis !== "sim");
    return { key: p.key, label: p.label, u0, u1: acc / total, n: p.frames.length, frames: p.frames, note: p.note, sims: p.sims, assumed };
  });
  return bands;
}

export function frameAt(contract, bands, u) {
  if (contract.kind === "v1") return frameAtV1(contract, bands, u);
  const uu = Math.max(0, Math.min(1, u));
  let band = bands.find((b) => uu >= b.u0 && uu < b.u1) || bands[bands.length - 1];
  if (!band.n) return { band, frameIndex: null, frame: null };
  const f = (uu - band.u0) / Math.max(1e-12, band.u1 - band.u0);
  const k = Math.min(band.n - 1, Math.max(0, Math.floor(f * band.n)));
  const frameIndex = band.frames[k];
  return { band, frameIndex, frame: contract.frames[frameIndex], k };
}

export function uOfFrame(bands, phaseKey, k) {
  const b = bands.find((x) => x.key === phaseKey);
  if (!b) return 0;
  if (b.us) return b.n ? b.us[Math.min(b.n - 1, Math.max(0, k))] : (b.u0 + b.u1) / 2;
  if (b.n <= 1) return (b.u0 + b.u1) / 2;
  const kk = Math.min(b.n - 1, Math.max(0, k));
  return b.u0 + ((kk + 0.5) / b.n) * (b.u1 - b.u0);
}

// v1: bands follow the contract's own segment spans in u; every sample sits at its payload u.
function buildTimelineV1(contract) {
  return contract.phases.map((p) => {
    const sg = p.segments;
    const u0 = sg.length ? Math.min(...sg.map((s) => s.u0)) : 0;
    const u1 = sg.length ? Math.max(...sg.map((s) => s.u1)) : 0;
    return {
      key: p.key,
      label: p.label,
      u0,
      u1,
      n: p.frames.length,
      frames: p.frames,
      us: p.frames.map((i) => contract.frames[i].u),
      note: p.note,
      sims: p.sims,
      assumed: false, // v1 marks values, not whole phases; unsimulated segments are in `nosim`
      nosim: sg.filter((s) => !s.simulated).map((s) => ({ name: s.name, u0: s.u0, u1: s.u1, description: s.description })),
      segments: sg,
    };
  });
}

// v1 lookup. The numbers come from ONE sample: the nearest to u. `blend` gives the two samples
// around u and the fraction, for drawing; it is never used for a number. TWIN-SMOOTH: across a segment boundary too
// (before, only inside one segment: every stage change was drawn as a snap); the loop back (u 1 -> 0) is the dwell's
// marked blend window in the answer, not a blend here.
function frameAtV1(contract, bands, u) {
  const fr = contract.frames;
  const uu = Math.max(0, Math.min(1, u));
  let lo = 0;
  let hi = fr.length - 1;
  if (uu <= fr[0].u) hi = 0;
  else {
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (fr[mid].u <= uu) lo = mid;
      else hi = mid - 1;
    }
  }
  const i0 = hi;
  const i1 = Math.min(fr.length - 1, i0 + 1);
  const t = i1 > i0 && uu > fr[i0].u ? Math.min(1, (uu - fr[i0].u) / (fr[i1].u - fr[i0].u)) : 0;
  const near = t < 0.5 ? i0 : i1;
  const frame = fr[near];
  const band = bands.find((b) => b.key === frame.phase) || bands[0];
  return { band, frameIndex: near, frame, k: band.frames.indexOf(near), blend: i1 > i0 && t > 0 ? { a: fr[i0], b: fr[i1], t } : null };
}
