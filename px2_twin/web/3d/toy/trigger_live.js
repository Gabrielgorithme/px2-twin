// TOY-TRIG (Play mode): the trigger in the live sample (toy/live_sample.js's contract format). No three.js.
//
// - setTriggerPoses: nut, sear and trigger poses (contract angle = - latch_contact angle, as setLatch writes them) from
//   the trigger pack's pose table at the live trigger angle (latch_contact _pull_pose: the sear and the nut follow the
//   trigger while the nut holds the string), or after the break from TRIG-STOPS' release replay (a separate model);
// - setFinger: the finger force now as the contract's value-only force trigger_finger (the viewer places its arrow on
//   the blade at the finger radius, scaled by the value), plus the trigger's scalars.

export const POSE_SRC = "toy pack part=trigger (TOY-TRIG-REF: latch_contact _pull_pose on the trigger angle, pure geometry)";
export const REPLAY_SRC = "toy pack part=shot release (docs/trig_stops/release_model.py, TRIG-STOPS, driven by this shot's string): a SEPARATE model replayed after the break, the shot does not feel it; frictionless";
export const ROLL_SRC = "toy pack part=trigger roll_limit: latch_contact outlines, smallest trigger angle clear of the sear; kinematic, the release replay does not see the trigger";
export const LIVE_SRC = "toy trigger model (THE_SCHEME, TOY-TRIG-REF reduced model, live)";

function put(p, deg, source, provenance = "simulated", note = null) {
  if (!p) return;
  p.angle_deg = -deg;
  p.source = source;
  p.provenance = provenance;
  p.basis = "derived";
  if (note) p.note = note;
  else delete p.note;
}

// v: { nut_deg, sear_deg, trigger_deg } (latch_contact angles); mode: "creep" | "spring" | "replay"
export function setTriggerPoses(live, v, mode) {
  const P = live.sample.poses;
  if (mode === "creep") {
    put(P.nut, v.nut_deg, POSE_SRC);
    put(P.sear, v.sear_deg, POSE_SRC);
    put(P.trigger, v.trigger_deg, `${LIVE_SRC}; ${POSE_SRC}`);
  } else if (mode === "replay") {
    put(P.nut, v.nut_deg, REPLAY_SRC, "simulated", "release replay after the break: a separate model (see the strip's marker)");
    put(P.sear, v.sear_deg, REPLAY_SRC, "simulated", "release replay after the break: a separate model (see the strip's marker)");
    put(P.trigger, v.trigger_deg, v.pushed ? `${LIVE_SRC}: after the break, pushed by the sear roller (${ROLL_SRC})` : `${LIVE_SRC}: after the break, the trigger spring alone`);
  } else {
    put(P.trigger, v.trigger_deg, v.pushed ? `${LIVE_SRC}: nothing latched, held back by the sear roller (${ROLL_SRC})` : `${LIVE_SRC}: nothing latched, the trigger spring alone`);
  }
}

// F: finger force now (N); rMm: finger radius; qs: the sim's value at this angle (N) or null
export function setFinger(live, { F, rMm, qs, latched, phiDeg }) {
  const s = live.sample;
  s.forces = s.forces.filter((f) => f.id !== "trigger_finger");
  if (F > 0) {
    s.forces.push({ id: "trigger_finger", on: "trigger", value_N: F, source: `${LIVE_SRC}: finger torque / finger radius`,
      provenance: "simulated", basis: "derived", note: `at finger radius ${rMm} mm on the blade, pulling rearward; the finger is a spring to the cursor (assumed)` });
  }
  const sc = s.scalars;
  sc.trigger_finger_N = { value: F, unit: "N", source: `${LIVE_SRC}: finger torque / finger radius`, provenance: "simulated", basis: "derived" };
  sc.trigger_deg = { value: phiDeg, unit: "deg", source: LIVE_SRC, provenance: "simulated", basis: "derived" };
  if (qs !== null && latched) sc.trigger_finger_qs_N = { value: qs, unit: "N", source: "toy pack part=trigger (latch_contact statics_flat, pulling)", provenance: "simulated", basis: "derived" };
  else delete sc.trigger_finger_qs_N;
}

export function clearFinger(live) {
  const s = live.sample;
  s.forces = s.forces.filter((f) => f.id !== "trigger_finger");
  delete s.scalars.trigger_finger_N;
  delete s.scalars.trigger_deg;
  delete s.scalars.trigger_finger_qs_N;
}
