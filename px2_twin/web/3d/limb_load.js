// TWIN-GAB5 section 1 (Gabriel 12-12: "the limb stress colours stay red before and during cocking instead of gradually
// ramping up"): the limbs' colours follow the sample's own limb load.
//
// Rule: at each sample the twin carries the limb strain of its own solved limb shape (scalar limb_strain_pct: draw_force's
// elastica while loading, shot_dynamics' while shooting; the largest fibre strain at the clamp, s = 0, on the rigid root;
// on p2_sized's crown + TPU root, draw_force's peak over the clamp and the root segment, s 0..22: LIMB-TWIN). Each solved limb
// state (FE-LIMB's beam fields, LIMB-ROOT's root and tip fields) has the same quantity from the same solver at its own
// state (its KEY below). The limb shows the solved state whose key is nearest to the sample's strain, scaled by
// strain / key (a uniform: no buffer upload, no new draw, no new shader program). At a solved state the scale is 1 and
// the picture is that state's solved field exactly; between states the shape error is the difference between two
// neighbouring solved fields once scaled to the same clamp strain (docs/handoffs/TWIN-GAB5.md, section 1 table).
// Candidates: loading phases (return .. release): brace, full draw, rear stop; launch / after the shot: the same plus the
// shot's clamp-stop state (the limb past brace). No invented ramp: the strain is the sim's.

// The key is the bending fibre strain at the clamp (s = 0), the same quantity as the twin's scalar limb_strain_pct
// (draw_force strain_pct and shot_dynamics limb_strain_pct are bending only; the membrane part, 0.4-0.9 % of it, is left
// out on both sides so the ratio compares like with like).
// FE-LIMB beam fields: docs/fe/limb/fe_limb_results.json, states.<state>.peak_bending_pct. LIMB-TWIN (12-18): FE-LIMB is
// re-solved on p2_sized's crown + TPU root, where draw_force's strain_pct is the largest bending strain over the free limb
// and the root segment (s 0..22, sim.py eval_state); the key is that same peak (s 15.4 at brace, 22.0 at full draw).
export const FE_LIMB_KEY_PCT = {
  brace_E35: 0.16526919828732475,
  latched_E35: 0.7291185818281171,
  latched_E40: 0.7285054501505422,
  shot_peak_154gr_E35: 0.1484085426638127,
};

// LIMB-ROOT root / tip states (p2_sized): docs/fe/limb_root/loads.json, (|clamp.top_pct| + |clamp.bot_pct|) / 2 of each
// state (the bending part at s 0).
export const LIMB_ROOT_KEY_PCT = {
  brace: 0.19578307998015235,
  full: 0.7458101002358466,
  rear_stop: 0.774755782608111,
  shot: 0.17195465089311224,
  full_E40: 0.7458101002358819,
  rear_stop_E40: 0.774755782608111,
};

const SHOOTING = new Set(["launch", "after_shot"]);

// The sample's own limb strain (%), or null when the payload has none at this sample.
export function limbStrainAt(payload, sampleIdx) {
  // limb_strain_overtravel_pct: draw_force's over-travel strain on the rear-stop samples (cycle_adapters.py), kept out of
  // limb_strain_pct so the effort rows keep their range-gap hold there
  const sc = payload?.samples?.[sampleIdx]?.scalars;
  const x = sc?.limb_strain_pct ?? sc?.limb_strain_overtravel_pct;
  const v = x && typeof x === "object" ? (typeof x.value === "number" ? x.value : x.v) : x;
  return typeof v === "number" && Number.isFinite(v) && v > 0 ? v : null;
}

function nearest(eps, keys, names) {
  let best = null;
  for (const n of names) {
    const k = keys[n];
    if (typeof k !== "number") continue;
    if (!best || Math.abs(k - eps) < Math.abs(best.key - eps)) best = { name: n, key: k };
  }
  return best ? { ...best, eps, scale: eps / best.key } : null;
}

// FE-LIMB case for a limb at this sample: { field, key, eps, scale } or null (keep the old rule). list: the limb's FE fields.
export function limbFieldAt(list, payload, sampleIdx) {
  const eps = limbStrainAt(payload, sampleIdx);
  // a limb: one of its fields is an FE-LIMB case with a key (the served catalogue does not carry beam_field)
  if (eps == null || !Array.isArray(list) || !list.some((f) => f.load_case in FE_LIMB_KEY_PCT)) return null;
  const ph = payload?.samples?.[sampleIdx]?.phase;
  const shooting = SHOOTING.has(ph);
  if (shooting && payload?.shot?.mode === "dry_fire") return null; // dry fire's launch keeps its own rule (TWIN-DRYFIRE)
  const names = shooting ? ["brace_E35", "latched_E35", "shot_peak_154gr_E35"] : ["brace_E35", "latched_E35"];
  const have = names.filter((n) => list.some((f) => f.load_case === n));
  const hit = nearest(eps, FE_LIMB_KEY_PCT, have);
  if (!hit) return null;
  return { field: list.find((f) => f.load_case === hit.name), ...hit };
}

// LIMB-ROOT state for a limb at this sample, beside the FE-LIMB case the limb shows (base: its case_map state, so the
// root, tip and free length always show the same solved state): { name, key, eps, scale } or null. LIMB-ROOT's rear stop
// replaces full draw only on the rear-stop samples themselves (the string past full draw: the sample's strain is
// draw_force's over-travel strain); anywhere else, the launch included (it starts from full draw, not from the stop),
// the state is the case map's, as LIMB-ROOT-TWIN draws it.
export const atRearStop = (payload, sampleIdx) => {
  const sc = payload?.samples?.[sampleIdx]?.scalars;
  return !!sc && sc.limb_strain_pct == null && sc.limb_strain_overtravel_pct != null;
};
export function limbRootStateAt(payload, sampleIdx, base) {
  const eps = limbStrainAt(payload, sampleIdx);
  if (eps == null || !base) return null;
  const stop = atRearStop(payload, sampleIdx);
  const names = stop && base === "full" ? ["rear_stop"] : stop && base === "full_E40" ? ["rear_stop_E40"] : [base];
  return nearest(eps, LIMB_ROOT_KEY_PCT, names);
}
