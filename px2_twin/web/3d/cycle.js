// Cycle contract reader for the 3D viewer.
//
// The viewer reads ONE structure, the cycle contract (CORE-04). Until CORE publishes it at
// GET /api/cycle, `adaptRunToDraft()` builds the same structure from the /api/run result.
// The adapter only re-indexes samples the simulations computed: it never interpolates and
// never invents a frame. A phase that no simulation covers is kept, with zero frames, and the
// timeline shows it as "no simulation".
//
// Draft contract, as read here (see README.md in this folder):
// {
//   contract: "px2.cycle", version: "0.1-draft", source: "core" | "vis-draft-adapter",
//   phases: [{ key, label, sims: [..], note, frames: [frameIndex, ..] }],      // fixed order, PHASES
//   frames: [{ phase, sim, sample, n_samples, note,
//              scalars:  { name: { v, unit, sim, prov } },
//              points:   { name: [x, y, z] },                                  // frame B, mm
//              polylines:{ name: [[x, y, z], ..] },
//              forces:   [{ key, at_B: [x,y,z], dir_B: [x,y,z], N, sim, prov }],
//              contacts: [{ key, at_B: [x,y,z], normal_B: [x,y,z], N, sim, prov }] }],
//   checks: [...the run's CheckResult list...],
//   audit: { sim: { audited: bool, reason } },   // CORE-05 later; a sim with no entry is NOT audited
//   frame.basis: "sim" | "reversed" (a sim path replayed in another order: assumed, not simulated)
//   frame.derived: { polylines: { name: why }, points: { name: why } }   // drawn by assumption
//   assumptions: [ "..." ],
// }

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

// Load the contract: CORE's endpoint first, the draft adapter otherwise.
export async function loadCycle(run, cad, fetchFn = fetch) {
  try {
    const r = await fetchFn("/api/cycle");
    if (r.ok) {
      const c = await r.json();
      if (c && c.contract === "px2.cycle") {
        c.source = c.source || "core";
        return c;
      }
    }
  } catch (_) {
    /* fall through to the draft adapter */
  }
  return adaptRunToDraft(run, cad);
}

// Timeline mapping. Each phase gets a band; phases with frames weigh 1, empty phases 0.35.
// Inside a band every frame owns an equal slot, in sample order; uOfFrame() returns the middle of
// the slot, so a value rounded by the slider (15 digits) still lands on the same sample.
// Scrubbing returns the frame whose slot contains u: no interpolation between samples.
export function buildTimeline(contract) {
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
  if (b.n <= 1) return (b.u0 + b.u1) / 2;
  const kk = Math.min(b.n - 1, Math.max(0, k));
  return b.u0 + ((kk + 0.5) / b.n) * (b.u1 - b.u0);
}
