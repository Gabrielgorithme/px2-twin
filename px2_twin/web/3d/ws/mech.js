// TWIN-UI: the mechanism sections around the trigger section, each a 2D view synchronised to the master timeline.
//   CarriageSection: the carriage in its slots (side, XZ), following the carriage; slider fill = the iglidur flank
//                    pressure of carriage_statics at the sample over the iglidur W300 static limit. The sliders are
//                    their CAD section (oblong, off-centre on the rear pin; twin/slider_outlines_<mesh>.json, TWIN-UI2)
//                    and the rear slot is the as-built 6.2 mm one (CAD-C); a pressure held across carriage_statics'
//                    table end (rear-stop over-travel) is marked held.
//   PinSection:      the cross-section through both carriage pins (YZ): plates, iglidur sliders, dowels; fill = the
//                    pressure now (per slider when the payload has it, else the per-pin estimate); grey labels =
//                    slider_beam's peak per slider at full draw (its one evaluated pose; not live).
//   CamSection:      the left cam and limb tip in plan (XY): the cam's CAD outline (rim, groove bottom, holes and
//                    post hole; twin/cam_outline_<mesh>.json, TWIN-UI4-A) and the build's tracks, turned by the sample's
//                    cam angle, string and cable legs to their tangent points, the limb's centreline coloured by its
//                    effort. Where a sample has no cam pose (the rear-stop over-travel, past draw_force's table end) the
//                    nearest sample's pose is drawn and marked held (TWIN-UI4-A): the view is never blank in the cycle.
//   TopSection:      TWIN-UI4-A, the old 2D panels' top view in the workstation: both limbs, both cams (CAD outline)
//                    and the strings in plan (XY), the carriage pins across the rail. It takes the pins view's place;
//                    the pins view (PinSection) stays one click away in the same panel (PlanAndPins).
//   LinkageSection:  the cocking linkage (side, XZ): lever crank, midarm, carriage pins in the slot, rear stop.
// Geometry: GET /api/twin/mechanism_geometry (copies of the build's design and run outputs). Values: the payload
// sample under the cursor. Nothing is computed here but placement (rotation by a pose angle) and drawing.
import { fmt, slidersOf } from "./series.js";
import { Section2D, K, SANS_S, loadFill, placeUV, NO_SIM_STYLE } from "./sec2d.js";

const C = { string: "#d95319", cable: "#7e2f8e", force: "#1d2228", friction: "#7a828c" };
const sc = (s, k) => s?.scalars?.[k]?.value;
// TWINCODE-2: the timeline's name for a value, else Play's (toy/live_sample.js)
const leverDeg = (s) => sc(s, "carriage_lever_angle_deg") ?? sc(s, "lever_angle_deg");
const handN = (s) => sc(s, "carriage_hand_N") ?? sc(s, "hand_force_N");
// a sample without slider pressures: off the hooks there is no load; on them this state has no number (Play)
const onHooks = (s) => s?.string_holder === "carriage";
const force = (s, id) => (s?.forces || []).find((f) => f.id === id);
const u = (eff, part) => eff?.[part]?.u;

// TWIN-UI4-A: the sample a plan view draws the cams from at payload index i: the sample itself when it has the cam
// pose, else the nearest sample that has one (held). Placement only: a pose of the payload, never a new one.
export function camSampleAt(P, i, s) {
  if (s?.poses?.cam_left || !P?.samples || typeof i !== "number") return { s, j: i, held: false };
  const n = P.samples.length;
  for (let d = 1; d < n; d++) {
    for (const j of [i - d, i + d]) if (j >= 0 && j < n && P.samples[j].poses?.cam_left) return { s: P.samples[j], j, held: true };
  }
  return { s, j: i, held: false };
}

// TWIN-UI4-A: one cam in plan from its CAD outline (cam frame, twin/cam_outline_<mesh>.json): the cable layer below,
// the string layer above; rim filled, groove bottom dashed, holes cut; the build's tracks (mechanism geometry, the
// sims' cam) as thin lines on top. mirror: the right cam (the left one mirrored in y, placed with its own pose).
// Without the CAD outline: the tracks only, as before.
// fill: the cam's effort colour (callers pass loadFill(u of "cams")), the no-sim grey when it has none (Gabriel 12-09;
// was a fixed light grey #dfe3e8, read as the old no-value grey)
export function drawCamPlan(sec, CO, M, pose, { mirror = false, fill = K.noModel, tracks = true, lw = 1 } = {}) {
  const g = sec.g;
  const [ax, ay] = pose.origin_B;
  const phi = (pose.angle_deg * Math.PI) / 180;
  const c = Math.cos(phi), s = Math.sin(phi), m = mirror ? -1 : 1;
  const toB = ([p, q]) => [ax + p * c - m * q * s, ay + p * s + m * q * c];
  if (CO?.layers) {
    for (const k of ["cable", "string"]) {
      const L = CO.layers[k];
      if (!L) continue;
      g.beginPath();
      for (const loop of [...L.rim, ...L.holes.map((h) => h.loop)]) {
        loop.forEach((p, n) => { const [x, y] = toB(p); if (n) g.lineTo(sec.X(x), sec.Y(y)); else g.moveTo(sec.X(x), sec.Y(y)); });
        g.closePath();
      }
      g.fillStyle = k === "string" ? fill : "#eef0f3"; g.globalAlpha = k === "string" ? 0.92 : 1; g.fill("evenodd"); g.globalAlpha = 1;
      g.strokeStyle = K.ink; g.lineWidth = lw; g.stroke();
      for (const loop of L.groove_bottom) { sec.path(loop.map(toB)); g.setLineDash([3, 2]); g.strokeStyle = K.ink2; g.lineWidth = 0.8; g.stroke(); g.setLineDash([]); }
    }
  }
  if (tracks && M?.cam) {
    for (const [pts, col] of [[M.cam.primary, C.string], [M.cam.cable, C.cable]]) {
      sec.path(pts.map(toB), false); g.strokeStyle = col; g.lineWidth = CO?.layers ? 1.2 : 1.8; g.stroke();
    }
  }
  return toB;
}

// TWIN-MEAS: the carriage pins in frame B (x, z) at a sample, placed as the 3D view places them: the carriage pose
// (origin = rear pin, angle = tilt, from +X toward +Z) applied to the pins in the carriage frame (preset dx, zF - zR,
// closer_rod_C). Each slider's long axis: the payload's cushion pose (TWIN-COCK: along the slot at its pin) when the
// answer has it, else along +X. Placement only.
export function carriagePins(s, cg) {
  const pose = s?.poses?.carriage;
  if (!pose) return null;
  const xR = pose.origin_B[0], zR = pose.origin_B[2];
  const t = ((pose.angle_deg || 0) * Math.PI) / 180, c = Math.cos(t), sn = Math.sin(t);
  const toB = (p, q) => [xR + p * c - q * sn, zR + p * sn + q * c];
  const axis = (id) => (s.poses?.[id] ? (s.poses[id].angle_deg * Math.PI) / 180 : 0);
  const cr = cg.has_closer_rod && cg.closer_rod_C ? cg.closer_rod_C : null;
  return {
    tilt: t,
    rear: { p: [xR, zR], axis: axis("cushion_rear") },
    front: { p: toB(cg.dx, cg.zF - cg.zR), axis: axis("cushion_front") },
    closer: cr ? { p: toB(cr[0], cr[1]), axis: axis("cushion_closer") } : null,
    toB,
  };
}

// TWIN-MEAS: the plate's slot cuts as the CAD has them (mechanism geometry slot_paths: rear slot, front slot, stow
// curve, closer branch), each its centreline swept by a disc of half its width: an ink stroke 2 px wider under a white
// one, round caps. The rear slot is the as-built one of the mesh read (SO.slots.rear_mid, CAD-C 6.2) when given.
// Returns false when the geometry has no slot_paths (the caller draws its old straight bands).
export function slotCuts(M, SO = null) {
  const out = [];
  for (const sl of M?.slot_paths?.slots || []) {
    let pts = sl.centreline_B_xz, w = sl.width_mm;
    const r = SO?.slots?.rear_mid;
    if (sl.id === "rear" && r) { w = r.width_mm; pts = [[r.rear_extremity_x_B + w / 2, r.z_B], [r.front_extremity_x_B - w / 2, r.z_B]]; }
    out.push({ id: sl.id, pts, w });
  }
  return out;
}
export function drawSlots(sec, M, SO = null) {
  const cuts = slotCuts(M, SO);
  if (!cuts.length) return false;
  const g = sec.g;
  g.lineCap = "round"; g.lineJoin = "round";
  for (const [col, extra] of [[K.ink, 2], ["#ffffff", 0]]) {
    for (const c of cuts) { sec.path(c.pts, false); g.strokeStyle = col; g.lineWidth = c.w * sec.sc + extra; g.stroke(); }
  }
  g.lineCap = "butt"; g.lineJoin = "miter";
  return true;
}

// ---------------------------------------------------------------- carriage in its slots (side section, XZ)
export class CarriageSection extends Section2D {
  static POSES = ["carriage", "cushion_rear", "cushion_front", "cushion_closer"]; // TOY-2D: the poses this view places parts with (Section2D.begin records them)
  constructor(host) { super(host, { footer: 2 }); this.M = null; this.s = null; this.checks = []; this.SO = null; this.str = null; }
  setGeometry(M, SO = null, str = null) { this.M = M; this.SO = SO; this.str = str; this.layout(); }
  setChecks(checks) { this.checks = checks || []; this.invalidate(); this.draw(); }

  _sig(s) {
    if (!this.M || !s) return `wait|${!!this.M}|${!!s}|${this.baseSig()}`;
    const pose = s.poses?.carriage;
    if (!pose) return `nopose|${this.baseSig()}`;
    const SL = slidersOf(s);
    const pinMax = (pin) => { const v = SL.sliders.filter((c) => c.on_pin === pin).map((c) => c.p_peak_MPa); return v.length ? Math.max(...v) : undefined; };
    const p1 = SL.mode === "per-slider" ? pinMax("front_pin") : SL.pins.front;
    const p2 = SL.mode === "per-slider" ? pinMax("rear_pin") : SL.pins.rear;
    const heldOf = (k) => (s.scalars?.[k]?.basis === "held" ? s.scalars[k].held_from : null);
    const h1 = SL.mode === "per-pin" ? heldOf("carriage_p1_MPa") : null;
    const h2 = SL.mode === "per-pin" ? heldOf("carriage_p2_MPa") : null;
    const onCar = s.string_holder === "carriage";
    const sx = onCar ? sc(s, "string_x_B") : "", sz = onCar ? sc(s, "string_z_B") : "";
    let fs = "";
    for (const id of ["front_pin_slot_normal", "rear_pin_slot_normal", "front_pin_slot_friction", "rear_pin_slot_friction", "midarm_on_carriage", "string_on_hooks"]) {
      const f = force(s, id);
      if (f && f.point_B && f.direction_B && f.value_N > 0.5) {
        fs += `|${id}:${f.point_B[0]},${f.point_B[2]}:${f.direction_B[0]},${f.direction_B[2]}:${f.value_N}`;
      }
    }
    const ax = ["cushion_rear", "cushion_front", "cushion_closer"].map((k) => s.poses?.[k]?.angle_deg ?? "").join(",");
    return `${this.baseSig()}|${pose.origin_B[0]},${pose.origin_B[2]},${pose.angle_deg}|${ax}|${SL.mode}|${p1 ?? ""},${p2 ?? ""}|${h1 ?? ""},${h2 ?? ""}|${onCar ? 1 : 0}:${sx ?? ""},${sz ?? ""}|${sc(s, "draw_mm") ?? ""}|${u(this.eff, "carriage") ?? ""}${fs}`;
  }

  update(sample, eff) {
    this.s = sample; this.eff = eff;
    if (!this.needsDraw(this._sig(sample))) return;
    this.draw();
  }

  draw() {
    const g = this.begin();
    if (!g) return;
    const M = this.M, s = this.s;
    if (!M || !s) { this.text(this.waiting("carriage section"), 10, 20); return; }
    const cg = M.carriage, ps = M.plates_sliders, lim = M.limits;
    const pose = s.poses?.carriage;
    if (!pose) { this.text("no carriage pose in this sample", 10, 20); return; }
    // TWIN-MEAS: the pins where the 3D view puts them (carriage pose with its tilt), in the CAD's slots (curves included)
    const PN = carriagePins(s, cg);
    const [xR, zR] = PN.rear.p, [xF, zF] = PN.front.p;
    const hw = ps.slot_width_mm / 2;
    const SO = this.SO, rsl = SO?.slots?.rear_mid;
    const hwR = rsl ? rsl.width_mm / 2 : hw; // as built (CAD-C, 6.2) when the CAD cut is there; else the preset's
    const zLo = Math.min(zR - hwR, zF - hw, PN.closer ? PN.closer.p[1] - hw : Infinity) - 5;
    const zHi = Math.max(cg.zF + hw + 9, zF + hw + 9);
    this.fit({ a0: (xR + xF) / 2 - 30, a1: (xR + xF) / 2 + 30, b0: zLo, b1: zHi }, { x: 6, y: 26, w: this.w - 12, h: this.h - 26 - 34 });
    this.clip();
    const V = this.view;
    // plates (hatched, world-anchored), the slots cut out as the CAD cuts them (slot_paths); without them the old
    // straight bands (carriage_statics' slot width, rear slot end from CAD)
    this.rect(V.a0 - 1, V.b0 - 1, V.a1 + 1, V.b1 + 1, { fill: K.plate, hatch: true, stroke: null });
    if (!drawSlots(this, M, SO)) {
      const rs = M.slots?.plates?.["SliderBody_MidPlateV2-1"]?.rear_slot;
      const rEnd = rsl ? rsl.rear_extremity_x_B + hwR : rs ? rs.end_arc_centres_x[0] : null;
      const slot = (z, a0, h) => {
        g.fillStyle = "#ffffff";
        g.beginPath();
        if (a0 !== null) { g.arc(this.X(a0), this.Y(z), h * this.sc, Math.PI / 2, -Math.PI / 2); g.lineTo(this.X(V.a1 + 1), this.Y(z + h)); g.lineTo(this.X(V.a1 + 1), this.Y(z - h)); g.closePath(); }
        else g.rect(this.X(V.a0 - 1), this.Y(z + h), (V.a1 - V.a0 + 2) * this.sc, 2 * h * this.sc);
        g.fill(); g.strokeStyle = K.ink; g.lineWidth = 1; g.stroke();
      };
      slot(cg.zR, rEnd, hwR);
      slot(cg.zF, null, hw);
    }
    // rear stop: the rear pin's centre at the stop
    this.line(cg.rear_stop_x_B, zR - hwR - 4, cg.rear_stop_x_B, zR + hwR + 2, { col: "#c62828", dash: [4, 3] });
    if (cg.rear_stop_x_B > V.a0 && cg.rear_stop_x_B < V.a1) this.text("rear stop", this.X(cg.rear_stop_x_B) - 3, this.Y(zR + hwR + 2) + 10, { col: "#c62828", font: SANS_S, align: "right" });
    // carriage (schematic: pin and string-seat centres)
    const seat = PN.toB(cg.hx, cg.zs - cg.zR);
    this.poly([[xR, zR], [xF, zF], seat], { fill: loadFill(u(this.eff, "carriage")) || K.noModel, alpha: 0.75, stroke: K.ink2, lw: 1 }); // its effort colour, or the no-sim grey (was a fixed #dfe3e8)
    // sliders: the model's flat (slider_flat x across flats), fill = p / iglidur W300 static limit
    const SL = slidersOf(s);
    const pinMax = (pin) => { const v = SL.sliders.filter((c) => c.on_pin === pin).map((c) => c.p_peak_MPa); return v.length ? Math.max(...v) : undefined; };
    const p1 = SL.mode === "per-slider" ? pinMax("front_pin") : SL.pins.front;
    const p2 = SL.mode === "per-slider" ? pinMax("rear_pin") : SL.pins.rear;
    const heldOf = (k) => (s.scalars?.[k]?.basis === "held" ? s.scalars[k].held_from : null);
    const h1 = SL.mode === "per-pin" ? heldOf("carriage_p1_MPa") : null, h2 = SL.mode === "per-pin" ? heldOf("carriage_p2_MPa") : null;
    const half = (pin) => (SO?.sliders?.[pin] ? SO.sliders[pin].across_flats_mm / 2 : ps.slider_across_flats_mm / 2);
    const slider = (x, z, p, pin, held, ang) => {
      const f = loadFill(typeof p === "number" ? p / lim.w300_static_limit_MPa : null);
      const st = f ? { fill: f, lw: 1.2 } : { ...NO_SIM_STYLE, lw: 1.2 };
      const so = SO?.sliders?.[pin];
      // the CAD oblong in its slot (u along the slot at its pin, TWIN-COCK); a rectangle only when the CAD cut is missing
      if (so) this.poly(placeUV(so.outline_uv, x, z, ang), st);
      else this.rect(x - ps.slider_flat_mm / 2, z - ps.slider_across_flats_mm / 2, x + ps.slider_flat_mm / 2, z + ps.slider_across_flats_mm / 2, st);
      if (held !== null && so) { this.path(placeUV(so.outline_uv, x, z, ang)); g.setLineDash([3, 2]); g.strokeStyle = "#a86500"; g.lineWidth = 1.6; g.stroke(); g.setLineDash([]); }
      this.circle(x, z, (so ? so.bore_d_mm : ps.dowel_d_mm) / 2, { fill: K.steel, stroke: K.ink });
    };
    slider(xF, zF, p1, "front_pin", h1, PN.front.axis);
    slider(xR, zR, p2, "rear_pin", h2, PN.rear.axis);
    // the closer rod in its branch (TWIN-COCK: it rides the front slot upright, the closer branch in the stow)
    if (PN.closer) this.circle(PN.closer.p[0], PN.closer.p[1], ps.dowel_d_mm / 2, { fill: K.steel, stroke: K.ink });
    // the string at the hooks, cut by the section: a disc of the string's diameter on the payload's string point
    const sx = sc(s, "string_x_B"), sz = sc(s, "string_z_B");
    if (this.str?.primary && typeof sx === "number" && typeof sz === "number" && s.string_holder === "carriage") this.circle(sx, sz, this.str.primary.d_mm / 2, { fill: C.string, stroke: K.ink, minPx: 1.5 });
    // forces of the sample (carriage_statics): slot normals and friction on the pins, midarm, string on the hooks
    const S = 0.03; // mm per N, one scale for this window
    const draws = [
      ["front_pin_slot_normal", "N front", C.force], ["rear_pin_slot_normal", "N rear", C.force],
      ["front_pin_slot_friction", null, C.friction], ["rear_pin_slot_friction", null, C.friction],
      ["midarm_on_carriage", "midarm", C.force], ["string_on_hooks", "string", C.string],
    ];
    for (const [id, lab, col] of draws) {
      const f = force(s, id);
      if (!f || !f.point_B || !f.direction_B || !(f.value_N > 0.5)) continue;
      const t = this.arrowTo(f.point_B[0], f.point_B[2], f.direction_B[0], f.direction_B[2], f.value_N * S, { col, lw: lab ? 1.6 : 1 });
      if (lab) this.tag(`${lab} ${fmt(f.value_N, 0)} N`, t.x, t.y, { align: f.direction_B[0] > 0.3 ? "right" : "left" });
    }
    if (typeof p1 === "number") this.tag(`p ${fmt(p1, 2)} MPa${h1 !== null ? " held" : ""}`, this.X(xF), this.Y(zF + half("front_pin")) - 10, { align: "center" });
    if (typeof p2 === "number") this.tag(`p ${fmt(p2, 2)} MPa${h2 !== null ? " held" : ""}`, this.X(xR), this.Y(zR - half("rear_pin")) + 10, { align: "right" });
    // verdict now: the worst flank at this sample against the W300 target and static limit (a comparison, no model)
    const worst = [[p1, "front pin"], [p2, "rear pin"]].filter(([v]) => typeof v === "number").sort((a, b) => b[0] - a[0])[0];
    let vt, vc;
    if (!worst) { vt = onHooks(s) ? "String on the hooks: no slider pressure is calculated in this state" : "No carriage load in this phase: the string is not on the hooks"; vc = K.ink2; }
    else if (worst[0] > lim.w300_static_limit_MPa) { vt = `NO-GO now: ${worst[1]} flank ${fmt(worst[0], 1)} MPa, over the ${fmt(lim.w300_static_limit_MPa, 0)} MPa static limit`; vc = "#c62828"; }
    else if (worst[0] > lim.flank_pressure_target_MPa) { vt = `Over target now: ${worst[1]} flank ${fmt(worst[0], 1)} MPa (target ${fmt(lim.flank_pressure_target_MPa, 0)})`; vc = "#a86500"; }
    else { vt = `GO now: worst flank ${fmt(worst[0], 2)} MPa (${worst[1]}), target ${fmt(lim.flank_pressure_target_MPa, 0)}, limit ${fmt(lim.w300_static_limit_MPa, 0)}`; vc = "#2e7d32"; }
    const hh = [h1, h2].filter((x) => x !== null);
    if (worst && hh.length) vt += ` · held (s. ${Math.max(...hh) + 1})`;
    this.axisTicks(10, "x mm");
    this.unclip();
    g.font = SANS_S; const vw = g.measureText(vt).width;
    g.fillStyle = "rgba(255,255,255,0.95)"; g.fillRect(6, 4, vw + 14, 18);
    g.fillStyle = vc; g.fillRect(6, 4, 4, 18);
    this.text(vt, 14, 17, { col: vc, font: SANS_S });
    const ck = (id) => this.checks.find((c) => c.id === id);
    const run = ck("carriage_flank_pressure"), stop = ck("carriage_flank_pressure_rear_stop");
    const cs = (c, lab) => (c ? `${lab} ${c.status} ${fmt(c.value, 1)}/${fmt(c.limit, 0)}` : "");
    this.footer([
      `${SL.mode === "per-slider" ? "per slider (payload)" : "per pin, uniform x1.1 (carriage_statics)"} · draw ${typeof sc(s, "draw_mm") === "number" ? fmt(sc(s, "draw_mm"), 1) : "—"} mm · arrows ${S} mm/N`,
      `whole stroke: ${[cs(run, "draw"), cs(stop, "to rear stop")].filter(Boolean).join(" · ") || "no check"} MPa · W300 · ${SO ? `sliders: CAD cut, rear Ø${fmt(SO.sliders?.rear_pin?.bore_d_mm, 0)} as built (p: Ø3 model)` : "sliders: preset sizes (no CAD cut)"}`,
    ]);
  }
}

// ---------------------------------------------------------------- cross-section through the carriage pins (YZ)
export class PinSection extends Section2D {
  static POSES = ["carriage", "cushion_rear", "cushion_front", "cushion_closer"]; // TOY-2D: the poses this view places parts with (Section2D.begin records them)
  constructor(host) { super(host, { footer: 2 }); this.M = null; this.pr = null; }
  setGeometry(M) { this.M = M; this.layout(); }
  setPoint(pr) { this.pr = pr; this.invalidate(); this.draw(); }

  _sig(s) {
    if (!this.M || !this.pr) return `wait|${!!this.M}|${!!this.pr}|${this.baseSig()}`;
    const SL = slidersOf(s);
    const slKey = SL.mode === "per-slider"
      ? SL.sliders.map((x) => `${x.id}:${x.on_pin}:${x.y_range_B?.[0]}:${x.p_peak_MPa}`).join(";")
      : `${SL.pins.front ?? ""},${SL.pins.rear ?? ""}`;
    let fs = "";
    for (const id of ["front_pin_slot_normal", "rear_pin_slot_normal"]) {
      const fN = (s?.forces || []).find((x) => x.id === id);
      if (fN && fN.direction_B && fN.value_N > 0.5) fs += `|${id}:${fN.direction_B[2] > 0 ? 1 : 0}:${fN.value_N}`;
    }
    return `${this.baseSig()}|${SL.mode}|${onHooks(s)}|${slKey}${fs}`;
  }

  update(sample) {
    this.s = sample;
    if (!this.needsDraw(this._sig(sample))) return;
    this.draw();
  }

  draw() {
    const g = this.begin();
    if (!g) return;
    const M = this.M, pr = this.pr;
    if (!M || !pr) { this.text(this.waiting("pin section", "slider_beam's result"), 10, 20); return; }
    const cg = M.carriage, ps = M.plates_sliders, lim = M.limits;
    const zR = cg.zR, zF = cg.zF, hw = ps.slot_width_mm / 2, af = ps.slider_across_flats_mm;
    const yOut = Math.max(ps.out_bore_outer_y_mm, ps.out_inner_y_mm + ps.t_out_mm);
    this.fit({ a0: -yOut - 1.5, a1: yOut + 1.5, b0: zR - hw - 4.5, b1: zF + hw + 6 }, { x: 6, y: 6, w: this.w - 12, h: this.h - 6 - 34 });
    this.clip();
    this.grid(5);
    // plates (y bands from the preset), slots cut at both pins
    const mid = [ps.mid_outer_y_mm - ps.t_mid_mm, ps.mid_outer_y_mm];
    const out = [ps.out_inner_y_mm, ps.out_inner_y_mm + ps.t_out_mm];
    for (const [a, b] of [mid, out]) {
      for (const sgn of [1, -1]) {
        const y0 = Math.min(sgn * a, sgn * b), y1 = Math.max(sgn * a, sgn * b);
        this.rect(y0, zR - hw - 3.5, y1, zF + hw + 3.5, { fill: K.plate, hatch: true, stroke: null });
        for (const z of [zR, zF]) { g.fillStyle = "#ffffff"; g.fillRect(this.X(y0), this.Y(z + hw), (y1 - y0) * this.sc, 2 * hw * this.sc); }
        this.line(y0, zR - hw - 3.5, y0, zF + hw + 3.5, { col: K.ink2 });
        this.line(y1, zR - hw - 3.5, y1, zF + hw + 3.5, { col: K.ink2 });
      }
    }
    // carriage plate band and midarm band (dashed: their z extent is not in the data)
    const [pb0, pb1] = ps.plate_y_band;
    for (const sgn of [1, -1]) {
      this.rect(sgn * pb0, zR - 3, sgn * pb1, zF + 3, { fill: "#dfe3e8", alpha: 0.8, stroke: K.ink2, lw: 0.8 });
      const m0 = ps.midarm_gap_half_mm, m1 = ps.midarm_gap_half_mm + ps.t_midarm_mm;
      this.rect(sgn * m0, zR - 3, sgn * m1, zR + 3, { fill: "#dfe3e8", alpha: 0.8, stroke: K.ink2, lw: 0.8 });
    }
    // sliders. Live fill: per slider when the payload carries the sample's line contacts, otherwise carriage_statics'
    // uniform pressure of the slider's pin. Grey labels: slider_beam's peak per slider at full draw (not live).
    const lc = pr.line_contacts || [];
    const vals = pr.values || {};
    const SL = slidersOf(this.s);
    const live = (c) => {
      if (SL.mode === "per-slider") { const m = SL.sliders.find((x) => x.id === c.id) || SL.sliders.find((x) => x.on_pin === c.on_pin && x.y_range_B?.[0] === c.y_range_B[0]); return m ? m.p_peak_MPa : null; }
      if (SL.mode === "per-pin") return c.on_pin === "front_pin" ? SL.pins.front : SL.pins.rear;
      return null;
    };
    for (const c of lc) {
      const z = c.on_pin === "front_pin" ? zF : zR;
      const [y0, y1] = c.y_range_B;
      const p = live(c);
      const f = typeof p === "number" ? loadFill(p / lim.w300_static_limit_MPa) : null;
      this.rect(y0, z - af / 2, y1, z + af / 2, f ? { fill: f, lw: 1.1 } : { ...NO_SIM_STYLE, lw: 1.1 });
    }
    // dowels across
    for (const z of [zR, zF]) this.rect(-yOut, z - ps.dowel_d_mm / 2, yOut, z + ps.dowel_d_mm / 2, { fill: K.steel, alpha: 0.55, stroke: K.ink, lw: 1 });
    // labels: full-draw peak per slider (grey), live value per slider or per pin (ink)
    for (const c of lc) {
      const front = c.on_pin === "front_pin";
      const z = front ? zF : zR;
      const ym = (c.y_range_B[0] + c.y_range_B[1]) / 2;
      if (ym > 0) this.text(fmt(c.p_peak_MPa, 1), this.X(ym), this.Y(front ? z + af / 2 : z - af / 2) + (front ? -4 : 12), { col: "#8a929c", font: SANS_S, align: "center" });
      if (SL.mode === "per-slider" && ym > 0) { const p = live(c); if (typeof p === "number") this.tag(fmt(p, 1), this.X(ym), this.Y(front ? z + af / 2 : z - af / 2) + (front ? -18 : 26), { align: "center" }); }
    }
    // live load: the slot normal on each pin at the sample (carriage_statics), at the pin's middle
    for (const [id, z, lab] of [["front_pin_slot_normal", zF, "front"], ["rear_pin_slot_normal", zR, "rear"]]) {
      const fN = (this.s?.forces || []).find((x) => x.id === id);
      if (!fN || !fN.direction_B || !(fN.value_N > 0.5)) continue;
      const up = fN.direction_B[2] > 0;
      const t = this.arrowTo(0, up ? z - ps.dowel_d_mm / 2 : z + ps.dowel_d_mm / 2, 0, up ? 1 : -1, fN.value_N * 0.012, { col: C.force, lw: 1.5, minPx: 8 });
      const pv = lab === "front" ? SL.pins.front : SL.pins.rear;
      this.tag(`N ${lab} ${fmt(fN.value_N, 0)} N${SL.mode === "per-pin" && typeof pv === "number" ? ` · p ${fmt(pv, 2)} MPa` : ""}`, t.x + 6, t.y, { align: "left" });
    }
    this.text("front pin", this.X(-yOut) + 2, this.Y(zF + hw + 4.2), { col: K.ink, font: SANS_S });
    this.text("rear pin", this.X(-yOut) + 2, this.Y(zR - hw - 3.4), { col: K.ink, font: SANS_S });
    this.text("carriage plate", this.X(pb0), this.Y(zR - 3) + 11, { col: K.ink2, font: SANS_S });
    this.scaleBar(5, { at: 0.42 });
    this.unclip();
    const d = vals.evaluated_draw_mm?.value;
    this.footer([
      SL.mode === "per-slider" ? "fill: each slider's pressure now (payload); grey: slider_beam peak at full draw"
        : SL.mode === "per-pin" ? "fill: per-pin estimate now (uniform x1.1); grey: slider_beam peak per slider at full draw"
          : onHooks(this.s) ? "no slider pressure calculated in this state; grey: slider_beam peak per slider at full draw"
          : "no carriage load now; grey: slider_beam peak per slider at full draw",
      `full draw = ${fmt(d, 1)} mm · fill / iglidur W300 ${fmt(lim.w300_static_limit_MPa, 0)} MPa (assumed) · seen from the front`,
    ]);
  }
}

// ---------------------------------------------------------------- left cam and limb tip in plan (XY)
export class CamSection extends Section2D {
  static POSES = ["cam_left", "limb_tip_left"]; // TOY-2D: the poses this view places parts with (Section2D.begin records them)
  constructor(host) { super(host, { footer: 2 }); this.M = null; this.s = null; this.str = null; this.CO = null; this.P = null; this.effAt = null; }
  setGeometry(M, SO = null, str = null, CO = null) { this.M = M; this.str = str; this.CO = CO; this.layout(); }
  setPayload(P, effAt) { this.P = P; this.effAt = effAt; this.invalidate(); }

  _sig(s, eff, held) {
    if (!this.M || !s || !this.M.cam) return `wait|${!!this.M}|${!!s}|${!!this.M?.cam}|${this.baseSig()}`;
    const pose = s.poses?.cam_left;
    if (!pose) return `nopose|${this.baseSig()}`;
    const pts2 = (pts) => (pts ? pts.map((p) => `${p[0]},${p[1]}`).join(";") : "");
    const tail2 = (pts) => (pts && pts.length >= 2 ? `${pts[pts.length - 2][0]},${pts[pts.length - 2][1]};${pts[pts.length - 1][0]},${pts[pts.length - 1][1]}` : "");
    const tip = s.poses?.limb_tip_left?.origin_B;
    const fa = force(s, "pin_load_left");
    const faKey = fa && fa.direction_B && fa.value_N > 0.5 ? `${fa.direction_B[0]},${fa.direction_B[1]}:${fa.value_N}` : "";
    return `${this.baseSig()}|${pose.origin_B[0]},${pose.origin_B[1]},${pose.angle_deg}|${held ?? ""}|${u(eff, "limbs") ?? ""},${u(eff, "cams") ?? ""}|${pts2(s.shapes?.limb_left_upper?.points_B)}|${tail2(s.shapes?.string_primary_left?.points_B)}|${tail2(s.shapes?.cable_secondary_left?.points_B)}|${tip ? `${tip[0]},${tip[1]}` : ""}|${faKey}|${sc(s, "Tp_N") ?? ""},${sc(s, "Ts_N") ?? ""},${sc(s, "limb_tip_deg") ?? ""}`;
  }

  update(sample, eff, i) {
    // TWIN-UI4-A: no cam pose at this sample -> the nearest sample's (held), with its own shapes, values and effort
    const h = camSampleAt(this.P, i, sample);
    this.s = h.s; this.held = h.held ? h.j : null;
    this.eff = h.held && this.effAt ? this.effAt(h.j) : eff;
    if (!this.needsDraw(this._sig(this.s, this.eff, this.held))) return;
    this.draw();
  }

  draw() {
    const g = this.begin();
    if (!g) return;
    const M = this.M, s = this.s;
    if (!M || !s || !M.cam) { this.text(this.waiting("cam section", "the cam tracks"), 10, 20); return; }
    const pose = s.poses?.cam_left;
    if (!pose) { this.text("no cam pose in this answer", 10, 20); return; }
    const [ax, ay] = pose.origin_B;
    this.fit({ a0: ax - 46, a1: ax + 30, b0: ay - 40, b1: ay + 30 }, { x: 6, y: 6, w: this.w - 12, h: this.h - 6 - 34 });
    this.clip();
    this.grid(10);
    // limb centreline (upper limb), stroke = limb thickness, colour = the limbs' effort at the sample
    const limb = s.shapes?.limb_left_upper?.points_B;
    if (limb && limb.length > 1) {
      const f = loadFill(u(this.eff, "limbs")) || K.noModel;
      this.path(limb.map((p) => [p[0], p[1]]), false);
      g.lineCap = "butt"; g.strokeStyle = K.ink; g.lineWidth = Math.max(3, 5 * this.sc + 2); g.stroke();
      this.path(limb.map((p) => [p[0], p[1]]), false);
      g.strokeStyle = f; g.lineWidth = Math.max(2, 5 * this.sc); g.stroke();
    }
    // the cam: CAD outline and the build's tracks, turned by the cam angle (cam frame -> B)
    const toB = drawCamPlan(this, this.CO, M, pose, { fill: loadFill(u(this.eff, "cams")) || K.noModel });
    const post = this.CO?.layers?.string?.holes?.find((h) => Math.hypot(h.centre[0], h.centre[1]) > 10 && h.r_equiv_mm < 4.5);
    if (post) { const [px, py] = toB(post.centre); this.text("post hole", this.X(px) + 7, this.Y(py) - 7, { col: K.ink2, font: SANS_S }); }
    // legs to the tangent points (draw_force's shapes)
    // TWIN-UI2: each leg drawn at the string's diameter (string spec) on the payload path, the sims' centreline
    const leg = (pts, col, run) => {
      if (!pts || pts.length < 2) return null;
      const a = pts[pts.length - 1], b = pts[pts.length - 2];
      this.line(a[0], a[1], b[0], b[1], { col, lw: run ? Math.max(1.5, run.d_mm * this.sc) : 2 });
      g.fillStyle = col; g.beginPath(); g.arc(this.X(a[0]), this.Y(a[1]), 3, 0, Math.PI * 2); g.fill();
      return a;
    };
    const ts = leg(s.shapes?.string_primary_left?.points_B, C.string, this.str?.primary);
    const tc = leg(s.shapes?.cable_secondary_left?.points_B, C.cable, this.str?.cable);
    this.pivot(ax, ay);
    const tip = s.poses?.limb_tip_left;
    if (tip) this.circle(tip.origin_B[0], tip.origin_B[1], 1.5, { fill: "#ffffff" });
    // the strings' resultant on the axle (draw_force), one scale
    const S = 0.03;
    const fa = force(s, "pin_load_left");
    if (fa && fa.direction_B && fa.value_N > 0.5) {
      const t = this.arrowTo(ax, ay, fa.direction_B[0], fa.direction_B[1], fa.value_N * S);
      this.tag(`axle ${fmt(fa.value_N, 0)} N`, t.x, t.y, { align: fa.direction_B[0] > 0 ? "right" : "left" });
    }
    const Tp = sc(s, "Tp_N"), Ts = sc(s, "Ts_N");
    if (ts && typeof Tp === "number") this.tag(`string Tp ${fmt(Tp, 0)} N`, this.X(ts[0]) - 8, this.Y(ts[1]) + 12, { align: "right", col: C.string });
    if (tc && typeof Ts === "number") this.tag(`cable Ts ${fmt(Ts, 0)} N`, this.X(tc[0]) - 8, this.Y(tc[1]) - 12, { align: "right", col: C.cable });
    this.text(`limbs u ${typeof u(this.eff, "limbs") === "number" ? fmt(u(this.eff, "limbs"), 2) : "—"}`, this.X(ax - 44), this.Y(ay - 36), { col: K.ink, font: SANS_S });
    this.scaleBar(10, { top: true });
    this.unclip();
    if (this.held !== null) heldBadge(this, this.held);
    const tipd = sc(s, "limb_tip_deg");
    const CO = this.CO;
    this.footer([
      `cam ${fmt(pose.angle_deg, 1)}°${this.held !== null ? ` held (s. ${this.held + 1})` : ""}  limb tip ${typeof tipd === "number" ? `${fmt(tipd, 2)}°` : "—"}  arrows ${S} mm/N  grid 10 mm`,
      `plan, left (right mirrored); ${CO ? `outline: CAD ${CO.node} (mesh cut), dashed = groove bottom; ` : ""}lines: cam ${M.cam.name} tracks as the run solved them; ${this.str?.primary ? `string Ø${fmt(this.str.primary.d_mm, 1)}, cable Ø${fmt(this.str.cable.d_mm, 1)}${this.str.primary.placeholder ? " (placeholder)" : ""}` : ""}`,
    ]);
  }
}

// ---------------------------------------------------------------- cocking linkage (side, XZ)
export class LinkageSection extends Section2D {
  static POSES = ["midarm", "carriage"]; // TOY-2D: the poses this view places parts with (Section2D.begin records them)
  constructor(host) { super(host, { footer: 2 }); this.M = null; this.s = null; this.wbox = null; }
  setGeometry(M, P) {
    this.M = M;
    // a fixed window over the whole stroke: the lever pivot, every crank joint and carriage position of the answer
    const pts = [[M.lever.pivot_B[0], M.lever.pivot_B[1]]];
    for (const s of P?.samples || []) {
      const j = s.poses?.midarm?.origin_B, q = s.poses?.carriage?.origin_B;
      if (j) pts.push([j[0], j[2]]);
      const pn = carriagePins(s, M.carriage); // TWIN-MEAS: the front pin and closer rod turned with the tilt
      if (q && pn) pts.push(pn.rear.p, pn.front.p, ...(pn.closer ? [pn.closer.p] : []));
    }
    const xs = pts.map((p) => p[0]), zs = pts.map((p) => p[1]);
    this.wbox = { a0: Math.min(...xs) - 10, a1: Math.max(...xs) + 10, b0: Math.min(...zs) - 10, b1: Math.max(...zs) + 14 };
    this.layout();
  }

  _sig(s, eff) {
    if (!this.M || !s || !this.wbox) return `wait|${!!this.M}|${!!s}|${!!this.wbox}|${this.baseSig()}`;
    const J = s.poses?.midarm?.origin_B;
    const Q = s.poses?.carriage?.origin_B;
    const fC = force(s, "midarm_on_carriage");
    const fKey = fC && fC.point_B && fC.direction_B && fC.value_N > 0.5 && Q
      ? `${fC.point_B[0]},${fC.point_B[2]}:${fC.direction_B[0]},${fC.direction_B[2]}:${fC.value_N}` : "";
    return `${this.baseSig()}|${J ? `${J[0]},${J[2]}` : ""}|${Q ? `${Q[0]},${Q[2]},${s.poses.carriage.angle_deg}` : ""}|${u(eff, "carriage") ?? ""},${u(eff, "lever") ?? ""},${u(eff, "midarm") ?? ""}|${fKey}|${leverDeg(s) ?? ""},${handN(s) ?? ""},${onHooks(s)}`;
  }

  update(sample, eff) {
    this.s = sample; this.eff = eff;
    if (!this.needsDraw(this._sig(sample, eff))) return;
    this.draw();
  }

  draw() {
    const g = this.begin();
    if (!g) return;
    const M = this.M, s = this.s;
    if (!M || !s || !this.wbox) { this.text(this.waiting("linkage"), 10, 20); return; }
    const cg = M.carriage, ps = M.plates_sliders, lv = M.lever;
    this.fit(this.wbox, { x: 6, y: 6, w: this.w - 12, h: this.h - 6 - 34 });
    this.clip();
    this.grid(20);
    const hw = ps.slot_width_mm / 2;
    const V = this.view;
    // TWIN-MEAS: the plates' slots as the CAD cuts them (stow curve, closer branch); old straight bands without them
    if (M.slot_paths) {
      this.rect(V.a0 - 1, Math.max(V.b0 - 1, -9), V.a1 + 1, cg.zF + hw + 3, { fill: K.plate, hatch: true, stroke: null });
      drawSlots(this, M, null);
    } else {
      this.rect(V.a0 - 1, cg.zR - hw - 3, V.a1 + 1, cg.zF + hw + 3, { fill: K.plate, hatch: true, stroke: null });
      for (const z of [cg.zR, cg.zF]) { g.fillStyle = "#ffffff"; g.fillRect(this.X(V.a0 - 1), this.Y(z + hw), (V.a1 - V.a0 + 2) * this.sc, 2 * hw * this.sc); }
    }
    this.line(cg.rear_stop_x_B, cg.zR - hw - 3, cg.rear_stop_x_B, cg.zF + hw + 3, { col: "#c62828", dash: [4, 3] });
    this.text("rear stop", this.X(cg.rear_stop_x_B) - 3, this.Y(cg.zF + hw + 3) - 3, { col: "#c62828", font: SANS_S, align: "right" });
    const P = lv.pivot_B;
    const J = s.poses?.midarm?.origin_B;
    const Q = s.poses?.carriage?.origin_B;
    const bar = (a, b, part, w = 5) => {
      const f = loadFill(u(this.eff, part)) || K.noModel;
      this.line(a[0], a[1], b[0], b[1], { col: K.ink, lw: w + 2 });
      this.line(a[0], a[1], b[0], b[1], { col: f, lw: w });
    };
    const PN = carriagePins(s, cg); // TWIN-MEAS: pins and seat turned with the carriage's tilt, as in 3D
    if (PN) this.poly([PN.rear.p, PN.front.p, PN.toB(cg.hx, cg.zs - cg.zR)], { fill: loadFill(u(this.eff, "carriage")) || K.noModel, alpha: 0.85, stroke: K.ink, lw: 1 });
    if (J) bar([P[0], P[1]], [J[0], J[2]], "lever");
    if (J && Q) bar([J[0], J[2]], [Q[0], Q[2]], "midarm", 4);
    this.pivot(P[0], P[1]);
    if (J) this.pivot(J[0], J[2]);
    if (PN) for (const k of ["rear", "front", "closer"]) if (PN[k]) this.circle(PN[k].p[0], PN[k].p[1], ps.dowel_d_mm / 2, { fill: K.steel });
    const fC = force(s, "midarm_on_carriage");
    if (fC && fC.point_B && fC.direction_B && fC.value_N > 0.5 && Q) {
      const t = this.arrowTo(fC.point_B[0], fC.point_B[2], fC.direction_B[0], fC.direction_B[2], fC.value_N * 0.06);
      this.tag(`midarm ${fmt(fC.value_N, 0)} N`, t.x, t.y, { align: "left" });
    }
    const ang = leverDeg(s), hand = handN(s);
    this.tag(`lever pivot`, this.X(P[0]), this.Y(P[1]) + 14, { align: "center" });
    if (J) this.text("crank", (this.X(P[0]) + this.X(J[0])) / 2 + 6, (this.Y(P[1]) + this.Y(J[2])) / 2, { col: K.ink, font: SANS_S });
    if (J && Q) this.text("midarm", (this.X(J[0]) + this.X(Q[0])) / 2 + 6, (this.Y(J[2]) + this.Y(Q[2])) / 2 + 10, { col: K.ink, font: SANS_S });
    this.scaleBar(20);
    this.unclip();
    this.footer([
      `lever ${typeof ang === "number" ? `${fmt(ang, 1)}°` : "—"}  hand ${typeof hand === "number" ? `${fmt(hand, 1)} N at the grip (value only)` : onHooks(s) ? "—" : "— (hand off the lever)"}`,
      `crank R ${fmt(lv.crank_radius_mm, 1)}, midarm ${fmt(lv.midarm_length_mm, 1)}, grip R ${fmt(lv.grip_radius_mm, 1)} mm; fill = effort u`,
    ]);
  }
}

// TWIN-UI4-A: the mark of a held drawing (a pose of another sample), amber like the other held values
function heldBadge(sec, j, what = "cams") {
  const g = sec.g;
  // Gabriel 12-20 (overlaps at 1920x1080): short, top-right, clear of the panel's own button (top-left); the full words
  // stay in the footer / tooltip of the view
  const t = `held: ${what === "cams" ? "pose" : "poses"} of s. ${j + 1}`;
  g.font = SANS_S;
  const w = g.measureText(t).width;
  const x = Math.max(8, (sec.w || 0) - w - 22);
  g.fillStyle = "rgba(255,255,255,0.95)"; g.fillRect(x, 8, w + 14, 17);
  g.fillStyle = "#a86500"; g.fillRect(x, 8, 3, 17);
  sec.text(t, x + 7, 20, { col: "#a86500", font: SANS_S });
}

// ---------------------------------------------------------------- TWIN-UI4-A: the whole bow from above (XY)
// The old 2D panels' top view (web/panels/top_xy.js) brought into the workstation on the payload: both limbs (upper
// limb, effort fill), both cams (CAD outline and the build's tracks, the right one mirrored and placed with its own
// pose), the string and the cable of each side (the payload's paths at the string spec's diameter), the carriage pins
// across the rail. Fixed window over the whole cycle. Placement and drawing only.
export class TopSection extends Section2D {
  static POSES = ["cam_left", "cam_right", "limb_tip_left", "limb_tip_right", "carriage"]; // TOY-2D: the poses this view places parts with (Section2D.begin records them)
  constructor(host) { super(host, { footer: 2 }); this.M = null; this.CO = null; this.P = null; this.s = null; this.cur = null; this.held = null; this.wbox = null; }
  setGeometry(M, SO = null, str = null, CO = null) { this.M = M; this.str = str; this.CO = CO; this.layout(); }
  setPayload(P, effAt) {
    this.P = P; this.effAt = effAt;
    const xs = [], ys = [];
    let r = 0;
    for (const L of Object.values(this.CO?.layers || {})) for (const loop of L.rim) for (const [p, q] of loop) r = Math.max(r, Math.hypot(p, q));
    r = r || 35;
    for (const s of P?.samples || []) {
      for (const [k, sh] of Object.entries(s.shapes || {})) {
        if (!/^(limb_|string_primary_|cable_secondary_)/.test(k)) continue;
        for (const p of sh.points_B) { xs.push(p[0]); ys.push(p[1]); }
      }
      for (const k of ["cam_left", "cam_right"]) { const o = s.poses?.[k]?.origin_B; if (o) { xs.push(o[0] - r, o[0] + r); ys.push(o[1] - r, o[1] + r); } }
    }
    this.wbox = xs.length ? { a0: Math.min(...xs) - 6, a1: Math.max(...xs) + 6, b0: Math.min(...ys) - 6, b1: Math.max(...ys) + 6 } : null;
    this.layout();
  }
  _sig(cur, s, eff, held) {
    if (!this.M || !s || !this.wbox) return `wait|${!!this.M}|${!!s}|${!!this.wbox}|${this.baseSig()}`;
    const pts2 = (pts) => (pts ? pts.map((p) => `${p[0]},${p[1]}`).join(";") : "");
    let sides = "";
    for (const side of ["left", "right"]) {
      const cp = s.poses?.[`cam_${side}`];
      const tip = s.poses?.[`limb_tip_${side}`]?.origin_B;
      sides += `|${pts2(s.shapes?.[`limb_${side}_upper`]?.points_B)}|${cp ? `${cp.origin_B[0]},${cp.origin_B[1]},${cp.angle_deg}` : ""}|${pts2(s.shapes?.[`cable_secondary_${side}`]?.points_B)}|${pts2(s.shapes?.[`string_primary_${side}`]?.points_B)}|${tip ? `${tip[0]},${tip[1]}` : ""}`;
    }
    const car = cur?.poses?.carriage;
    const carKey = car && this.M.plates_sliders ? `${car.origin_B[0]}` : "";
    const SL = slidersOf(cur);
    let pinKey = `${SL.mode}${onHooks(cur)}`;
    if (SL.mode === "per-slider") {
      const mx = (pin) => Math.max(...SL.sliders.filter((c) => c.on_pin === pin).map((c) => c.p_peak_MPa));
      pinKey += `:${mx("front_pin")},${mx("rear_pin")}`;
    } else if (SL.mode === "per-pin") {
      pinKey += `:${SL.pins.front ?? ""},${SL.pins.rear ?? ""}`;
    }
    const fa = force(s, "pin_load_left");
    return `${this.baseSig()}|${held ?? ""}|${u(eff, "limbs") ?? ""},${u(eff, "cams") ?? ""}${sides}|${carKey}|${pinKey}|${sc(s, "limb_tip_deg") ?? ""},${sc(s, "Tp_N") ?? ""},${sc(s, "Ts_N") ?? ""},${fa?.value_N ?? ""}`;
  }

  update(sample, eff, i) {
    const h = camSampleAt(this.P, i, sample);
    this.cur = sample; this.s = h.s; this.held = h.held ? h.j : null;
    this.eff = h.held && this.effAt ? this.effAt(h.j) : eff;
    this.effNow = eff;
    if (!this.needsDraw(this._sig(this.cur, this.s, this.eff, this.held))) return;
    this.draw();
  }

  draw() {
    const g = this.begin();
    if (!g) return;
    const M = this.M, s = this.s;
    if (!M || !s || !this.wbox) { this.text(this.geoFailed ? this.waiting("top view") : "top view: waiting for the payload", 10, 20); return; }
    this.fit(this.wbox, { x: 6, y: 6, w: this.w - 12, h: this.h - 6 - 34 });
    this.clip();
    this.grid(20);
    const V = this.view;
    this.line(V.a0, 0, V.a1, 0, { col: K.frame, dash: [6, 4] });
    const fLimb = loadFill(u(this.eff, "limbs")) || K.noModel;
    const strW = (run) => Math.max(1.2, (run?.d_mm || 1.5) * this.sc);
    for (const side of ["left", "right"]) {
      const limb = s.shapes?.[`limb_${side}_upper`]?.points_B;
      if (limb && limb.length > 1) {
        this.path(limb.map((p) => [p[0], p[1]]), false);
        g.lineCap = "butt"; g.strokeStyle = K.ink; g.lineWidth = Math.max(3, 5 * this.sc + 2); g.stroke();
        this.path(limb.map((p) => [p[0], p[1]]), false);
        g.strokeStyle = fLimb; g.lineWidth = Math.max(2, 5 * this.sc); g.stroke();
      }
      const pose = s.poses?.[`cam_${side}`];
      if (pose) { drawCamPlan(this, this.CO, M, pose, { mirror: side === "right", lw: 0.8, fill: loadFill(u(this.eff, "cams")) || K.noModel }); this.pivot(pose.origin_B[0], pose.origin_B[1]); }
      for (const [k, col, run] of [[`cable_secondary_${side}`, C.cable, this.str?.cable], [`string_primary_${side}`, C.string, this.str?.primary]]) {
        const pts = s.shapes?.[k]?.points_B;
        if (!pts || pts.length < 2) continue;
        this.path(pts.map((p) => [p[0], p[1]]), false);
        g.lineCap = "round"; g.lineJoin = "round"; g.strokeStyle = col; g.lineWidth = strW(run); g.stroke();
      }
      const tip = s.poses?.[`limb_tip_${side}`];
      if (tip) this.circle(tip.origin_B[0], tip.origin_B[1], 1.5, { fill: "#ffffff" });
    }
    // the carriage pins across the rail, at this sample's carriage (not held): steel bars over the plates' width
    const cp = this.cur?.poses?.carriage, ps = M.plates_sliders;
    if (cp && ps) {
      const yOut = Math.max(ps.out_bore_outer_y_mm, ps.out_inner_y_mm + ps.t_out_mm);
      for (const x of [cp.origin_B[0], cp.origin_B[0] + M.carriage.dx]) this.rect(x - ps.dowel_d_mm / 2, -yOut, x + ps.dowel_d_mm / 2, yOut, { fill: K.steel, stroke: K.ink, lw: 0.8 });
    }
    this.scaleBar(50);
    this.unclip();
    if (this.held !== null) heldBadge(this, this.held, "limbs, cams and strings");
    const SL = slidersOf(this.cur);
    const pins = SL.mode === "per-slider"
      ? (() => { const mx = (pin) => Math.max(...SL.sliders.filter((c) => c.on_pin === pin).map((c) => c.p_peak_MPa)); return `pins front ${fmt(mx("front_pin"), 1)} · rear ${fmt(mx("rear_pin"), 1)} MPa`; })()
      : SL.mode === "per-pin" ? `pins front ${fmt(SL.pins.front, 1)} · rear ${fmt(SL.pins.rear, 1)} MPa` : onHooks(this.cur) ? "pin pressure not calculated here" : "pins unloaded";
    const tipd = sc(s, "limb_tip_deg"), Tp = sc(s, "Tp_N"), Ts = sc(s, "Ts_N"), fa = force(s, "pin_load_left");
    const v = (x, d, unit) => (typeof x === "number" ? `${fmt(x, d)} ${unit}` : "—");
    this.footer([
      `string Tp ${v(Tp, 0, "N")}  cable Ts ${v(Ts, 0, "N")}  axle ${v(fa?.value_N, 0, "N")}  limb tip ${v(tipd, 2, "°")}  limbs u ${typeof u(this.eff, "limbs") === "number" ? fmt(u(this.eff, "limbs"), 2) : "—"}${this.held !== null ? `  held (s. ${this.held + 1})` : ""}`,
      `${pins} (Pin loads ▸) · cam ${fmt(s.poses?.cam_left?.angle_deg, 1)}° · from above, x forward →, right side mirrored · ${this.CO ? "cams: CAD outline + run tracks" : "cams: run tracks"} · grid 20 mm`,
    ]);
  }
}

// TWIN-UI4-A: the top view in the pins view's panel, the pins view one click away (button "Pin loads" / "Top view").
// Both are the same classes as everywhere; the panel only shows one at a time.
export class PlanAndPins {
  constructor(host) {
    this.host = host;
    if (getComputedStyle(host).position === "static") host.style.position = "relative";
    const mk = () => { const d = document.createElement("div"); d.style.cssText = "position:absolute;left:0;top:0;right:0;bottom:0"; host.append(d); return d; };
    this.topHost = mk();
    this.pinHost = mk();
    this.top = new TopSection(this.topHost);
    this.pins = new PinSection(this.pinHost);
    const b = document.createElement("button");
    b.type = "button";
    b.className = "va-swap";
    b.style.cssText = "position:absolute;left:12px;top:12px;z-index:2;font:13px 'Segoe UI',system-ui,sans-serif;color:#1d2228;background:rgba(251,252,253,.92);border:1px solid rgba(29,34,40,.22);border-radius:3px;padding:1px 8px;cursor:pointer";
    b.addEventListener("click", (e) => { e.stopPropagation(); this.show(this.mode === "top" ? "pins" : "top"); });
    host.append(b);
    this.btn = b;
    this.show("top");
  }
  show(mode) {
    this.mode = mode;
    this.topHost.style.display = mode === "top" ? "" : "none";
    this.pinHost.style.display = mode === "pins" ? "" : "none";
    (mode === "top" ? this.top : this.pins).layout();
    this.btn.textContent = mode === "top" ? "Pin loads" : "Top view";
    this.btn.title = mode === "top" ? "the pins view: iglidur slider pressures per slider, slot normals (slider_beam + carriage_statics)" : "back to the top view";
    this.host.dataset.plan = mode;
    const t = this.host.closest?.(".win")?.querySelector?.(".wt");
    if (t && t.firstChild && t.firstChild.nodeType === 3) {
      const src = t.querySelector(".ws-src");
      if (src && this.srcTop === undefined) this.srcTop = src.textContent;
      t.firstChild.nodeValue = mode === "top" ? "Top view" : "Pin loads";
      if (src) src.textContent = mode === "top" ? this.srcTop : "W300 sliders, section through the pins";
    }
  }
  setGeometry(M, SO, str, CO) { this.top.setGeometry(M, SO, str, CO); this.pins.setGeometry(M); }
  setPoint(pr) { this.pins.setPoint(pr); }
  setPayload(P, effAt) { this.top.setPayload(P, effAt); }
  set geoFailed(v) { this.top.geoFailed = this.pins.geoFailed = v; }
  get geoFailed() { return !!this.top.geoFailed; }
  draw() { this.top.draw(); this.pins.draw(); }
  update(s, eff, i) { this.top.update(s, eff, i); this.pins.update(s); }
}
