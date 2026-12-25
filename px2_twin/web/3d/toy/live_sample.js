// TOY-SHELL: Play's one live sample, in the cycle contract's own format (docs/core/cycle_contract.schema.json, sample).
// No DOM, no three.js.
//
// Built once from a base sample of the build's timeline (the rest sample: lever stowed, string at brace) and then
// mutated in place every frame: only the lever, midarm and carriage poses and the lever scalars change. Everything
// else (bow shapes, cams, limb tips, nut, sear, trigger) is the base sample's, marked basis "held": the bow does not
// move yet in this step. Forces and contacts are empty: no force is live yet, so none is drawn.
// The payload around it ({ samples: [sample] }) is what the Animator is pointed at while Play is on (Animator.useLive),
// with frameIndex 0 and no blend: the same animation code path as the timeline.

import { cushionPoses } from "./cushions.js";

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
    this._rest = base; // TOY-ACC: the rest sample, whose bow scalars the brace state shows (setBow(null))
    // TOY-PERF: bowSerial changes whenever setBow writes the bow (limbs, cams, string, cables): the Animator redraws the
    // bow's shapes only then
    this.payload = { samples: [s], live: true, bowSerial: 0 };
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
    this.placeCushions();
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

  // PLAY-CUSHIONS: the served cushion law (mechanism_geometry `cushions`); from then on the three cushions follow the
  // carriage pose as the timeline places them (cycle_smooth.cushion_poses). Without it they stay held at rest.
  useCushions(law) {
    this.cushionLaw = law && Array.isArray(law.closer_path) ? law : null;
    this.placeCushions();
  }

  // the cushions on the sample's carriage pose (called by set() and after any later rewrite of the carriage pose)
  placeCushions() {
    const law = this.cushionLaw, s = this.sample, car = s.poses.carriage;
    if (!law || !car) return;
    const got = cushionPoses(law, car.origin_B[0], car.origin_B[2], car.angle_deg);
    for (const [id, [[x, z], a]] of Object.entries(got)) {
      const p = s.poses[id] || (s.poses[id] = { origin_B: [0, 0, 0], axis_B: [...AXIS], angle_deg: 0 });
      p.origin_B[0] = x;
      p.origin_B[1] = 0;
      p.origin_B[2] = z;
      p.axis_B = [...AXIS];
      p.angle_deg = a;
      p.source = `PLAY-CUSHIONS: on the carriage's ${law.ids?.[id] || id} (${car.source}), cycle_smooth.cushion_poses (the timeline's law)`;
      p.provenance = car.provenance;
      p.basis = car.basis === "sim" ? "derived" : car.basis;
    }
  }
}

// ---------------------------------------------------------------------------------------------------------------
// TOY-LEVER: the bow from the cocking pack, the hand force live. The sample keeps the timeline's ids and formats:
// scalars of draw_force's names, cam_left/right and limb_tip_left/right (axis [0,0,1]), the four limb polylines
// (31 points), string_primary_left/right (centre run, seat arc, leg: 10 points on the hooks) and
// cable_secondary_left/right; right side = the left mirrored (basis "mirrored"). Points are rewritten in place
// (arrays allocated only when a point count changes: at the catch).

const BOW_SCALARS = [["string_force_N", "N"], ["Tp_N", "N"], ["Ts_N", "N"], ["limb_sigma_MPa", "MPa"],
  ["limb_strain_pct", "%"], ["limb_energy_J", "J"], ["limb_tip_deg", "deg"], ["cam_phi_deg", "deg"], ["draw_mm", "mm"]];

function setPts(sh, pts) {
  if (sh.points_B.length !== pts.length / 3) sh.points_B = Array.from({ length: pts.length / 3 }, () => [0, 0, 0]);
  for (let i = 0, k = 0; i < sh.points_B.length; i++, k += 3) {
    const p = sh.points_B[i];
    p[0] = pts[k];
    p[1] = pts[k + 1];
    p[2] = pts[k + 2];
  }
}

LiveSample.prototype.initBow = function initBow(T, packSrc) {
  const s = this.sample;
  const b = this._base || (this._base = JSON.parse(JSON.stringify({ poses: s.poses, shapes: s.shapes, scalars: s.scalars, holder: s.string_holder })));
  const z = (id, k = 0) => b.shapes[id].points_B[k][2];
  const limbs = Object.keys(b.shapes).filter((k) => /^limb_left_/.test(k)).map((k) => [k.slice(10), z(k)]);
  const sp = b.shapes.string_primary_left.points_B;
  this.bowGeo = {
    zAxle: b.poses.cam_left.origin_B[2], limbs, zString: sp[0][2], zPrimary: sp[sp.length - 1][2],
    zCable: z("cable_secondary_left"), postL: b.shapes.cable_secondary_left.points_B[0].slice(0, 2),
  };
  this.bowT = T;
  this.bowSrc = `toy pack part=cocking (${packSrc}), linear between table points within T-grid`;
  this.bowOn = null;
  this._buf = new Float64Array(3 * 64);
};

// row: the cocking table's interpolated row at the rear-pin x (string on the hooks), or null (stow range: the string
// at brace, off the hooks: the rest sample's bow, held, string force 0)
// bow: { T, row, src } while teeth and nut share the string (BOW-JUMP: the pack's handover_bow): the poses and shapes come
// from it, the forces and strains stay the hooks row's
LiveSample.prototype.setBow = function setBow(row, bow = null) {
  const s = this.sample, G = this.bowGeo, b = this._base;
  let T = this.bowT;
  if (!row) {
    if (this.bowOn === false) return;
    this.bowOn = false;
    this.payload.bowSerial++;
    for (const id of ["cam_left", "cam_right", "limb_tip_left", "limb_tip_right"]) s.poses[id] = JSON.parse(JSON.stringify(b.poses[id]));
    for (const k of Object.keys(s.shapes)) if (/^(limb|string_primary|cable_secondary)_/.test(k)) delete s.shapes[k];
    for (const k of Object.keys(b.shapes)) if (/^(limb|string_primary|cable_secondary)_/.test(k)) s.shapes[k] = JSON.parse(JSON.stringify(b.shapes[k]));
    // TOY-ACC: the bow's scalars at brace are the rest sample's own (draw_force at brace); one the rest sample does not
    // carry is removed. Before, only those of the copy made at initBow were restored, and that copy carries none, so
    // after a cocking the latched bow's Tp, Ts, limb stress and draw stayed in the sample with the string at brace.
    const rs = this._rest?.scalars || b.scalars;
    for (const [k] of BOW_SCALARS) {
      if (rs[k]) s.scalars[k] = JSON.parse(JSON.stringify(rs[k]));
      else delete s.scalars[k];
    }
    s.scalars.string_force_N = { value: 0, unit: "N", source: "string at brace, off the hooks (stow range)", provenance: "simulated", basis: "derived" };
    s.string_holder = "brace";
    return;
  }
  this.payload.bowSerial++;
  const src = this.bowSrc, mir = `${src} (mirrored: left/right symmetry assumed)`;
  const L = { source: src, provenance: "simulated", basis: "derived" }, R = { source: mir, provenance: "simulated", basis: "mirrored" };
  const c = (k) => row[T.cols[k].off];
  if (this.bowOn !== true) {
    if (this.bowOn === "held") for (const k of Object.keys(s.shapes)) if (/^(limb|string_primary|cable_secondary)_/.test(k)) delete s.shapes[k];
    this.bowOn = true;
    this.bowOwn = null;
    for (const [k, unit] of BOW_SCALARS) s.scalars[k] = { value: 0, unit, ...L };
    for (const id of ["cam_left", "limb_tip_left"]) s.poses[id] = { origin_B: [0, 0, G.zAxle], axis_B: [0, 0, 1], angle_deg: 0, ...L };
    for (const id of ["cam_right", "limb_tip_right"]) s.poses[id] = { origin_B: [0, 0, G.zAxle], axis_B: [0, 0, 1], angle_deg: 0, ...R };
    for (const [nm] of G.limbs) {
      s.shapes[`limb_left_${nm}`] = { points_B: [], ...L };
      s.shapes[`limb_right_${nm}`] = { points_B: [], ...R };
    }
    for (const side of ["left", "right"]) {
      const m = side === "left" ? L : R;
      s.shapes[`string_primary_${side}`] = { points_B: [], ...m, note: "on the hooks: centre run, seat arc, leg to the cam tangent point (toy pack, as the timeline draws it); cam wrap not drawn" };
      s.shapes[`cable_secondary_${side}`] = { points_B: [], ...m };
    }
    s.string_holder = "carriage";
  }
  for (const [k] of BOW_SCALARS) s.scalars[k].value = c(k);
  if (bow || this.bowOwn) this.setPoseSource(bow ? bow.src : null);
  if (bow) {
    T = bow.T;
    row = bow.row;
    s.scalars.cam_phi_deg.value = c("cam_phi_deg");
    s.scalars.limb_tip_deg.value = c("limb_tip_deg");
  }
  const ax = c("axle_x_mm"), ay = c("axle_y_mm"), phi = c("cam_phi_deg"), tip = c("limb_tip_deg");
  const lo = T.cols.limb_left_xy.off, nl = T.cols.limb_left_xy.w / 2;
  const tx = row[lo + 2 * nl - 2], ty = row[lo + 2 * nl - 1];
  const P = s.poses;
  P.cam_left.origin_B[0] = ax; P.cam_left.origin_B[1] = ay; P.cam_left.angle_deg = phi;
  P.cam_right.origin_B[0] = ax; P.cam_right.origin_B[1] = -ay; P.cam_right.angle_deg = -phi;
  P.limb_tip_left.origin_B[0] = tx; P.limb_tip_left.origin_B[1] = ty; P.limb_tip_left.angle_deg = tip;
  P.limb_tip_right.origin_B[0] = tx; P.limb_tip_right.origin_B[1] = -ty; P.limb_tip_right.angle_deg = -tip;
  const buf = this._buf;
  for (const [nm, z] of G.limbs) {
    for (const sg of [1, -1]) {
      for (let i = 0; i < nl; i++) {
        buf[3 * i] = row[lo + 2 * i];
        buf[3 * i + 1] = sg * row[lo + 2 * i + 1];
        buf[3 * i + 2] = z;
      }
      setPts(s.shapes[`limb_${sg > 0 ? "left" : "right"}_${nm}`], buf.subarray(0, 3 * nl));
    }
  }
  // string: (string x, 0) is the pack polyline's first point; the timeline's shape starts with the centre point at z
  // of the string and ends on the cam's primary track
  const so = T.cols.string_primary_left_xy.off, ns = T.cols.string_primary_left_xy.w / 2;
  for (const sg of [1, -1]) {
    buf[0] = row[so]; buf[1] = 0; buf[2] = G.zString;
    for (let i = 0; i < ns; i++) {
      buf[3 + 3 * i] = row[so + 2 * i];
      buf[3 + 3 * i + 1] = sg * row[so + 2 * i + 1];
      buf[3 + 3 * i + 2] = i === ns - 1 ? G.zPrimary : G.zString;
    }
    setPts(s.shapes[`string_primary_${sg > 0 ? "left" : "right"}`], buf.subarray(0, 3 * (ns + 1)));
  }
  const co = T.cols.cable_secondary_left_xy.off;
  for (const sg of [1, -1]) {
    buf[0] = row[co]; buf[1] = sg * row[co + 1]; buf[2] = G.zCable;
    buf[3] = row[co + 2]; buf[4] = sg * row[co + 3]; buf[5] = G.zCable;
    setPts(s.shapes[`cable_secondary_${sg > 0 ? "left" : "right"}`], buf.subarray(0, 6));
  }
};

// the source text on the bow's poses and shapes: the hand-over's own solve (src), or the hooks table's again (null)
LiveSample.prototype.setPoseSource = function setPoseSource(src) {
  if (this.bowOwn === src) return;
  this.bowOwn = src;
  const s = this.sample, L = src || this.bowSrc;
  const put = (o, right) => { o.source = right ? `${L} (mirrored: left/right symmetry assumed)` : L; };
  for (const id of ["cam_left", "cam_right", "limb_tip_left", "limb_tip_right"]) put(s.poses[id], /right/.test(id));
  for (const k of Object.keys(s.shapes)) if (/^(limb|string_primary|cable_secondary)_/.test(k)) put(s.shapes[k], /_right/.test(k));
  for (const k of ["cam_phi_deg", "limb_tip_deg"]) s.scalars[k].source = L;
};

// The hand: the live force at the grip (the lever model's hand torque / grip radius, + = pulling) as the contract's
// value-only force hand_on_lever (the viewer places its arrow at the grip, cocking sense: drawn only while the hand
// pulls), and the quasi-static values of the sims at this angle as scalars.
LiveSample.prototype.setHand = function setHand({ F, gripMm, qsPull, qsReturn, qsSrc, onHooks }) {
  const s = this.sample;
  s.forces.length = 0;
  if (F > 0 && onHooks) {
    s.forces.push({ id: "hand_on_lever", on: "lever", value_N: F, source: "toy lever model (THE_SCHEME, TOY-LEVER-REF reduced model): hand torque / grip radius",
      provenance: "simulated", basis: "derived", note: `at grip radius ${gripMm} mm, normal to the lever; the hand is a spring-damper (assumed)` });
  }
  s.missing = s.missing.filter((m) => m.item !== "forces");
  const sc = s.scalars;
  sc.hand_force_N = { value: onHooks ? F : 0, unit: "N", source: "toy lever model: hand torque / grip radius (+ = pulling)", provenance: "simulated", basis: "derived" };
  if (onHooks) {
    sc.hand_force_qs_pull_N = { value: qsPull, unit: "N", source: qsSrc, provenance: "simulated", basis: "derived" };
    sc.hand_force_qs_return_N = { value: qsReturn, unit: "N", source: qsSrc, provenance: "simulated", basis: "derived" };
  } else {
    delete sc.hand_force_qs_pull_N;
    delete sc.hand_force_qs_return_N;
  }
};

// ---------------------------------------------------------------------------------------------------------------
// TOY-LATCH: the latch in the live sample. Nut, sear and trigger poses as the timeline writes them (origin at the
// pivot, axis [0, -1, 0], contract angle = - latch_contact angle), from latch.js latchView (the toy pack part=latch,
// latch_contact's states); the hand-over forces as the timeline's scalars (string_on_carriage_N, string_on_nut_N,
// string_handover_phase); the holder. The bushing outlines are not in the latch pack: listed as missing while the
// latch is live (no invented geometry). The two contacts are drawn by toy/arrows.js.
const LATCH_SRC = "toy pack part=latch (TOY-LATCH-TAB: latch_contact states on carriage travel; reversal rule)";
const HO_SRC = "toy pack part=latch (STR-HAND hand-over split, px2_twin.core.string_handover)";

LiveSample.prototype.setLatch = function setLatch(v, { holder, hoPhase, tmm, src = LATCH_SRC, hoSrc = HO_SRC }) {
  const s = this.sample;
  for (const [part, key] of [["nut", "nut_deg"], ["sear", "sear_deg"], ["trigger", "trigger_deg"]]) {
    const p = s.poses[part];
    if (!p) continue;
    p.angle_deg = -v[key];
    const nm = v.no_model.includes(key);
    const held = key === "trigger_deg" && v.marks.includes("trigger_held") || v.marks.includes("trigger_blocks") && key === "trigger_deg";
    p.source = held ? "the user's hand (trigger held at this angle in Play)" : nm ? `${src}: no model here (reversal rule's reopening sweep or trigger held), the value shown is the table's` : src;
    p.provenance = held ? "assumed" : "simulated";
    p.basis = "derived";
    if (nm) p.note = "no model: see the latch marker in the strip";
    else delete p.note;
  }
  s.string_holder = holder;
  const sc = s.scalars;
  if (tmm !== null && tmm < 1e6) sc.latch_t_mm = { value: tmm, unit: "mm", source: src, provenance: "simulated", basis: "derived" };
  else delete sc.latch_t_mm;
  if (v.F_nut_N !== undefined && hoPhase) {
    sc.string_handover_phase = { value: hoPhase, source: hoSrc, provenance: "simulated", basis: "derived" };
    // TOY-ACC: F_carriage_N null is latch_state's "the cocking pack's hooks force" (the closing direction, at the rear
    // stop with the sear just in): the whole string is on the hooks, the string force setBow wrote (was 0 N here)
    const fc = v.F_carriage_N ?? (hoPhase === "carriage" ? sc.string_force_N?.value ?? 0 : 0);
    sc.string_on_carriage_N = { value: fc, unit: "N", source: v.F_carriage_N === null ? `${HO_SRC}; the hooks force (cocking pack) while closing` : hoSrc, provenance: "simulated", basis: "derived" };
    sc.string_on_nut_N = { value: v.F_nut_N, unit: "N", source: hoSrc, provenance: "simulated", basis: "derived" };
  } else {
    delete sc.string_handover_phase;
    delete sc.string_on_carriage_N;
    delete sc.string_on_nut_N;
  }
  if (!s.missing.some((m) => m.item === "carriage bushing outlines")) {
    s.missing.push({ item: "carriage bushing outlines", reason: "not in the toy pack part=latch (poses and the closer bushing's nearest point only); not drawn in Play. The nut-sear and sear-trigger contacts are drawn from the timeline's samples (toy/arrows.js)", owner: "TOY-LATCH" });
  }
};

// The bow held at a timeline sample's state (the build's latched state: the nut holds the string, the bow does not
// move; the timeline holds the same state through its stow segment). Copies the bow's poses, shapes and scalars.
LiveSample.prototype.setBowHeld = function setBowHeld(ts, why) {
  const s = this.sample;
  if (this.bowOn === "held") return;
  this.bowOn = "held";
  this.payload.bowSerial++; // PLAY-LOAD-FORCES: the drawn string moves too (it stayed at brace after "Cocked")
  const tag = (o) => ({ ...JSON.parse(JSON.stringify(o)), basis: "held", source: `${o.source || "timeline"} (held: ${why})` });
  for (const id of ["cam_left", "cam_right", "limb_tip_left", "limb_tip_right"]) if (ts.poses[id]) s.poses[id] = tag(ts.poses[id]);
  for (const k of Object.keys(s.shapes)) if (/^(limb|string_primary|cable_secondary)_/.test(k)) delete s.shapes[k];
  for (const k of Object.keys(ts.shapes)) if (/^(limb|string_primary|cable_secondary)_/.test(k)) s.shapes[k] = tag(ts.shapes[k]);
  for (const [k] of BOW_SCALARS) if (ts.scalars[k]) s.scalars[k] = tag(ts.scalars[k]);
};
