// TOY-SHELL: Play's one live sample, in the cycle contract's own format (docs/core/cycle_contract.schema.json, sample).
// No DOM, no three.js.
//
// Built once from a base sample of the build's timeline (the rest sample: lever stowed, string at brace) and then
// mutated in place every frame: only the lever, midarm and carriage poses and the lever scalars change. Everything
// else (bow shapes, cams, limb tips, nut, sear, trigger) is the base sample's, marked basis "held": the bow does not
// move yet in this step. Forces and contacts are empty: no force is live yet, so none is drawn.
// The payload around it ({ samples: [sample] }) is what the Animator is pointed at while Play is on (Animator.useLive),
// with frameIndex 0 and no blend: the same animation code path as the timeline.

const AXIS = [0, -1, 0];
const SRC_STRAIGHT = "toy linkage: closed-form crank/midarm closure on the straight slots (design.lever, design.carriage)";
const SRC_STOW = "toy linkage: toy pack stow table (stow_kinematics), linear in lever angle";

function held(o, why) {
  return { ...JSON.parse(JSON.stringify(o)), basis: "held", source: `${o.source || "timeline"} (held from the rest sample: ${why})` };
}

export class LiveSample {
  // base: one contract sample (the build's rest sample); pack lever manifest provenance is "assumed" (design inputs)
  constructor(base) {
    const why = "Play step 2, the bow does not move yet";
    const s = {
      contract_version: base.contract_version,
      u: 0,
      phase: base.phase,
      segment: base.segment,
      phase_progress: 0,
      coord_name: "lever_deg",
      coord_value: 0,
      coord_unit: "deg",
      simulated: false,
      string_holder: base.string_holder ?? null,
      poses: {},
      shapes: {},
      scalars: {},
      forces: [],
      contacts: [],
      missing: [{ item: "forces", reason: "Play step 2: geometry only, no force is live yet", owner: "TOY-LEVER" }],
      notes: ["Play: lever, midarm and carriage from the lever angle by the linkage; the rest is the rest sample, held"],
      line_contacts: [],
    };
    for (const [k, p] of Object.entries(base.poses || {})) s.poses[k] = held(p, why);
    for (const [k, sh] of Object.entries(base.shapes || {})) {
      if (/^carriage_bushing_/.test(k)) continue; // latch-segment outlines: not at rest
      s.shapes[k] = held(sh, why);
    }
    for (const id of ["lever", "midarm", "carriage"]) {
      s.poses[id] = { origin_B: [0, 0, 0], axis_B: [...AXIS], angle_deg: 0, source: SRC_STRAIGHT, provenance: "assumed", basis: "derived" };
    }
    s.scalars.lever_angle_deg = { value: 0, unit: "deg", source: "toy hand input (Play)", provenance: "assumed", basis: "derived" };
    s.scalars.lever_joint_x_B = { value: 0, unit: "mm", source: SRC_STRAIGHT, provenance: "assumed", basis: "derived" };
    s.scalars.lever_joint_z_B = { value: 0, unit: "mm", source: SRC_STRAIGHT, provenance: "assumed", basis: "derived" };
    s.scalars.rear_pin_x_B = { value: 0, unit: "mm", source: SRC_STRAIGHT, provenance: "assumed", basis: "derived" };
    this.sample = s;
    this.payload = { samples: [s], live: true };
  }

  // Mutate the sample in place from a linkage placement (linkage.place(theta)).
  set(pl) {
    const s = this.sample;
    const stow = pl.range === "stow";
    const src = stow ? SRC_STOW : SRC_STRAIGHT;
    // stow range poses come from stow_kinematics' table (simulated); straight range from the design closure (assumed inputs)
    const prov = stow ? "simulated" : "assumed";
    for (const id of ["lever", "midarm", "carriage"]) {
      const p = s.poses[id];
      const q = pl[id];
      p.origin_B[0] = q.origin_B[0];
      p.origin_B[1] = q.origin_B[1];
      p.origin_B[2] = q.origin_B[2];
      p.angle_deg = q.angle_deg;
      p.source = src;
      p.provenance = prov;
    }
    s.coord_value = pl.theta;
    s.scalars.lever_angle_deg.value = pl.theta;
    s.scalars.lever_joint_x_B.value = pl.J[0];
    s.scalars.lever_joint_z_B.value = pl.J[1];
    s.scalars.rear_pin_x_B.value = pl.xR;
    for (const k of ["lever_joint_x_B", "lever_joint_z_B", "rear_pin_x_B"]) {
      s.scalars[k].source = src;
      s.scalars[k].provenance = prov;
    }
    return s;
  }
}
