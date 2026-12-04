// TWIN-UI: the mechanism sections around the trigger section, each a 2D view synchronised to the master timeline.
//   CarriageSection: the carriage in its slots (side, XZ), following the carriage; slider fill = the iglidur flank
//                    pressure of carriage_statics at the sample over the iglidur W300 static limit. The sliders are
//                    their CAD section (oblong, off-centre on the rear pin; twin/slider_outlines_<mesh>.json, TWIN-UI2)
//                    and the rear slot is the as-built 6.2 mm one (CAD-C); a pressure held across carriage_statics'
//                    table end (rear-stop over-travel) is marked held.
//   PinSection:      the cross-section through both carriage pins (YZ): plates, iglidur sliders, dowels; fill = the
//                    pressure now (per slider when the payload has it, else the per-pin estimate); grey labels =
//                    slider_beam's peak per slider at full draw (its one evaluated pose; not live).
//   CamSection:      the left cam and limb tip in plan (XY): cam tracks turned by the sample's cam angle, string and
//                    cable legs to their tangent points, the limb's centreline coloured by its effort.
//   LinkageSection:  the cocking linkage (side, XZ): lever crank, midarm, carriage pins in the slot, rear stop.
// Geometry: GET /api/twin/mechanism_geometry (copies of the build's design and run outputs). Values: the payload
// sample under the cursor. Nothing is computed here but placement (rotation by a pose angle) and drawing.
import { fmt, slidersOf } from "./series.js";
import { Section2D, K, SANS_S, loadFill, placeUV } from "./sec2d.js";

const C = { string: "#d95319", cable: "#7e2f8e", force: "#1d2228", friction: "#7a828c" };
const sc = (s, k) => s?.scalars?.[k]?.value;
const force = (s, id) => (s?.forces || []).find((f) => f.id === id);
const u = (eff, part) => eff?.[part]?.u;

// ---------------------------------------------------------------- carriage in its slots (side section, XZ)
export class CarriageSection extends Section2D {
  constructor(host) { super(host, { footer: 2 }); this.M = null; this.s = null; this.checks = []; this.SO = null; this.str = null; }
  setGeometry(M, SO = null, str = null) { this.M = M; this.SO = SO; this.str = str; this.layout(); }
  setChecks(checks) { this.checks = checks || []; this.draw(); }
  update(sample, eff) { this.s = sample; this.eff = eff; this.draw(); }

  draw() {
    const g = this.begin();
    if (!g) return;
    const M = this.M, s = this.s;
    if (!M || !s) { this.text("carriage section: waiting for the geometry", 10, 20); return; }
    const cg = M.carriage, ps = M.plates_sliders, lim = M.limits;
    const pose = s.poses?.carriage;
    if (!pose) { this.text("no carriage pose in this sample", 10, 20); return; }
    const xR = pose.origin_B[0], zR = pose.origin_B[2];
    const xF = xR + cg.dx, zF = cg.zF;
    const hw = ps.slot_width_mm / 2;
    const SO = this.SO, rsl = SO?.slots?.rear_mid;
    const hwR = rsl ? rsl.width_mm / 2 : hw; // as built (CAD-C, 6.2) when the CAD cut is there; else the preset's
    this.fit({ a0: xR + cg.dx / 2 - 30, a1: xR + cg.dx / 2 + 30, b0: zR - hwR - 5, b1: zF + hw + 9 }, { x: 6, y: 26, w: this.w - 12, h: this.h - 26 - 34 });
    this.clip();
    const V = this.view;
    // plates (hatched, world-anchored), the two slots cut out (carriage_statics' slot width), rear slot end from CAD
    this.rect(V.a0 - 1, zR - hwR - 4, V.a1 + 1, zF + hw + 4, { fill: K.plate, hatch: true, stroke: null });
    const rs = M.slots?.plates?.["SliderBody_MidPlateV2-1"]?.rear_slot;
    const rEnd = rsl ? rsl.rear_extremity_x_B + hwR : rs ? rs.end_arc_centres_x[0] : null;
    const slot = (z, a0, h) => {
      g.fillStyle = "#ffffff";
      g.beginPath();
      if (a0 !== null) { g.arc(this.X(a0), this.Y(z), h * this.sc, Math.PI / 2, -Math.PI / 2); g.lineTo(this.X(V.a1 + 1), this.Y(z + h)); g.lineTo(this.X(V.a1 + 1), this.Y(z - h)); g.closePath(); }
      else g.rect(this.X(V.a0 - 1), this.Y(z + h), (V.a1 - V.a0 + 2) * this.sc, 2 * h * this.sc);
      g.fill(); g.strokeStyle = K.ink; g.lineWidth = 1; g.stroke();
    };
    slot(zR, rEnd, hwR);
    slot(zF, null, hw);
    // rear stop: the rear pin's centre at the stop
    this.line(cg.rear_stop_x_B, zR - hwR - 4, cg.rear_stop_x_B, zR + hwR + 2, { col: "#c62828", dash: [4, 3] });
    if (cg.rear_stop_x_B > V.a0 && cg.rear_stop_x_B < V.a1) this.text("rear stop", this.X(cg.rear_stop_x_B) - 3, this.Y(zR + hwR + 2) + 10, { col: "#c62828", font: SANS_S, align: "right" });
    // carriage (schematic: pin and string-seat centres)
    const seat = [xR + cg.hx, cg.zs];
    this.poly([[xR, zR], [xF, zF], seat], { fill: "#dfe3e8", alpha: 0.75, stroke: K.ink2, lw: 1 });
    // sliders: the model's flat (slider_flat x across flats), fill = p / iglidur W300 static limit
    const SL = slidersOf(s);
    const pinMax = (pin) => { const v = SL.sliders.filter((c) => c.on_pin === pin).map((c) => c.p_peak_MPa); return v.length ? Math.max(...v) : undefined; };
    const p1 = SL.mode === "per-slider" ? pinMax("front_pin") : SL.pins.front;
    const p2 = SL.mode === "per-slider" ? pinMax("rear_pin") : SL.pins.rear;
    const heldOf = (k) => (s.scalars?.[k]?.basis === "held" ? s.scalars[k].held_from : null);
    const h1 = SL.mode === "per-pin" ? heldOf("carriage_p1_MPa") : null, h2 = SL.mode === "per-pin" ? heldOf("carriage_p2_MPa") : null;
    const half = (pin) => (SO?.sliders?.[pin] ? SO.sliders[pin].across_flats_mm / 2 : ps.slider_across_flats_mm / 2);
    const slider = (x, z, p, pin, held) => {
      const f = loadFill(typeof p === "number" ? p / lim.w300_static_limit_MPa : null);
      const st = f ? { fill: f, lw: 1.2 } : { fill: "#f1f3f5", hatch: true, lw: 1.2 };
      const so = SO?.sliders?.[pin];
      // the CAD oblong in its slot (u along the slot: +x here); a rectangle only when the CAD cut is missing
      if (so) this.poly(placeUV(so.outline_uv, x, z, 0), st);
      else this.rect(x - ps.slider_flat_mm / 2, z - ps.slider_across_flats_mm / 2, x + ps.slider_flat_mm / 2, z + ps.slider_across_flats_mm / 2, st);
      if (held !== null && so) { this.path(placeUV(so.outline_uv, x, z, 0)); g.setLineDash([3, 2]); g.strokeStyle = "#a86500"; g.lineWidth = 1.6; g.stroke(); g.setLineDash([]); }
      this.circle(x, z, (so ? so.bore_d_mm : ps.dowel_d_mm) / 2, { fill: K.steel, stroke: K.ink });
    };
    slider(xF, zF, p1, "front_pin", h1);
    slider(xR, zR, p2, "rear_pin", h2);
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
    if (!worst) { vt = "No carriage load in this phase: the string is not on the hooks"; vc = K.ink2; }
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
      `whole stroke: ${[cs(run, "draw"), cs(stop, "to rear stop")].filter(Boolean).join(" · ") || "no check"} MPa · iglidur W300 · ${SO ? `sliders: CAD cut (${SO.mesh}), rear Ø${fmt(SO.sliders?.rear_pin?.bore_d_mm, 1)} as built; p: carriage_statics (Ø3 rear model)` : "sliders: preset flat x across flats (no CAD cut)"}`,
    ]);
  }
}

// ---------------------------------------------------------------- cross-section through the carriage pins (YZ)
export class PinSection extends Section2D {
  constructor(host) { super(host, { footer: 2 }); this.M = null; this.pr = null; }
  setGeometry(M) { this.M = M; this.layout(); }
  setPoint(pr) { this.pr = pr; this.draw(); }
  update(sample) { this.s = sample; this.draw(); }

  draw() {
    const g = this.begin();
    if (!g) return;
    const M = this.M, pr = this.pr;
    if (!M || !pr) { this.text("pin section: waiting for slider_beam's result", 10, 20); return; }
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
      this.rect(y0, z - af / 2, y1, z + af / 2, f ? { fill: f, lw: 1.1 } : { fill: "#f1f3f5", hatch: true, lw: 1.1 });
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
          : "no carriage load now; grey: slider_beam peak per slider at full draw",
      `full draw = ${fmt(d, 1)} mm · fill / iglidur W300 ${fmt(lim.w300_static_limit_MPa, 0)} MPa (assumed) · seen from the front`,
    ]);
  }
}

// ---------------------------------------------------------------- left cam and limb tip in plan (XY)
export class CamSection extends Section2D {
  constructor(host) { super(host, { footer: 2 }); this.M = null; this.s = null; this.str = null; }
  setGeometry(M, SO = null, str = null) { this.M = M; this.str = str; this.layout(); }
  update(sample, eff) { this.s = sample; this.eff = eff; this.draw(); }

  draw() {
    const g = this.begin();
    if (!g) return;
    const M = this.M, s = this.s;
    if (!M || !s || !M.cam) { this.text("cam section: waiting for the cam tracks", 10, 20); return; }
    const pose = s.poses?.cam_left;
    if (!pose) { this.text("not simulated here: no cam pose at this sample", 10, 20); return; }
    const [ax, ay] = pose.origin_B;
    const phi = (pose.angle_deg * Math.PI) / 180;
    const cph = Math.cos(phi), sph = Math.sin(phi);
    const toB = ([p, q]) => [ax + p * cph - q * sph, ay + p * sph + q * cph];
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
    // cam tracks turned by the cam angle (cam frame -> B)
    const track = (pts, col) => { this.path(pts.map(toB), false); g.strokeStyle = col; g.lineWidth = 1.8; g.stroke(); };
    track(M.cam.primary, C.string);
    track(M.cam.cable, C.cable);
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
    const tipd = sc(s, "limb_tip_deg");
    this.footer([
      `cam ${fmt(pose.angle_deg, 1)}°  limb tip ${typeof tipd === "number" ? `${fmt(tipd, 2)}°` : "—"}  arrows ${S} mm/N  grid 10 mm`,
      `plan view, left side (right mirrored); tracks: cam ${M.cam.name} as the run solved it; ${this.str?.primary ? `string Ø${fmt(this.str.primary.d_mm, 1)}, cable Ø${fmt(this.str.cable.d_mm, 1)}${this.str.primary.placeholder ? " (placeholder)" : ""}` : ""}`,
    ]);
  }
}

// ---------------------------------------------------------------- cocking linkage (side, XZ)
export class LinkageSection extends Section2D {
  constructor(host) { super(host, { footer: 2 }); this.M = null; this.s = null; this.wbox = null; }
  setGeometry(M, P) {
    this.M = M;
    // a fixed window over the whole stroke: the lever pivot, every crank joint and carriage position of the answer
    const pts = [[M.lever.pivot_B[0], M.lever.pivot_B[1]]];
    for (const s of P?.samples || []) {
      const j = s.poses?.midarm?.origin_B, q = s.poses?.carriage?.origin_B;
      if (j) pts.push([j[0], j[2]]);
      if (q) pts.push([q[0], q[2]], [q[0] + M.carriage.dx, M.carriage.zF]);
    }
    const xs = pts.map((p) => p[0]), zs = pts.map((p) => p[1]);
    this.wbox = { a0: Math.min(...xs) - 10, a1: Math.max(...xs) + 10, b0: Math.min(...zs) - 10, b1: Math.max(...zs) + 14 };
    this.layout();
  }
  update(sample, eff) { this.s = sample; this.eff = eff; this.draw(); }

  draw() {
    const g = this.begin();
    if (!g) return;
    const M = this.M, s = this.s;
    if (!M || !s || !this.wbox) { this.text("linkage: waiting for the geometry", 10, 20); return; }
    const cg = M.carriage, ps = M.plates_sliders, lv = M.lever;
    this.fit(this.wbox, { x: 6, y: 6, w: this.w - 12, h: this.h - 6 - 34 });
    this.clip();
    this.grid(20);
    const hw = ps.slot_width_mm / 2;
    const V = this.view;
    this.rect(V.a0 - 1, cg.zR - hw - 3, V.a1 + 1, cg.zF + hw + 3, { fill: K.plate, hatch: true, stroke: null });
    for (const z of [cg.zR, cg.zF]) { g.fillStyle = "#ffffff"; g.fillRect(this.X(V.a0 - 1), this.Y(z + hw), (V.a1 - V.a0 + 2) * this.sc, 2 * hw * this.sc); }
    this.line(cg.rear_stop_x_B, cg.zR - hw - 3, cg.rear_stop_x_B, cg.zF + hw + 3, { col: "#c62828", dash: [4, 3] });
    this.text("rear stop", this.X(cg.rear_stop_x_B) - 3, this.Y(cg.zF + hw + 3) - 3, { col: "#c62828", font: SANS_S, align: "right" });
    const P = lv.pivot_B;
    const J = s.poses?.midarm?.origin_B;
    const Q = s.poses?.carriage?.origin_B;
    const bar = (a, b, part, w = 5) => {
      const f = loadFill(u(this.eff, part)) || "#c9ced5";
      this.line(a[0], a[1], b[0], b[1], { col: K.ink, lw: w + 2 });
      this.line(a[0], a[1], b[0], b[1], { col: f, lw: w });
    };
    if (Q) this.poly([[Q[0], Q[2]], [Q[0] + cg.dx, cg.zF], [Q[0] + cg.hx, cg.zs]], { fill: loadFill(u(this.eff, "carriage")) || "#dfe3e8", alpha: 0.85, stroke: K.ink, lw: 1 });
    if (J) bar([P[0], P[1]], [J[0], J[2]], "lever");
    if (J && Q) bar([J[0], J[2]], [Q[0], Q[2]], "midarm", 4);
    this.pivot(P[0], P[1]);
    if (J) this.pivot(J[0], J[2]);
    if (Q) { this.circle(Q[0], Q[2], ps.dowel_d_mm / 2, { fill: K.steel }); this.circle(Q[0] + cg.dx, cg.zF, ps.dowel_d_mm / 2, { fill: K.steel }); }
    const fC = force(s, "midarm_on_carriage");
    if (fC && fC.point_B && fC.direction_B && fC.value_N > 0.5 && Q) {
      const t = this.arrowTo(fC.point_B[0], fC.point_B[2], fC.direction_B[0], fC.direction_B[2], fC.value_N * 0.06);
      this.tag(`midarm ${fmt(fC.value_N, 0)} N`, t.x, t.y, { align: "left" });
    }
    const ang = sc(s, "carriage_lever_angle_deg"), hand = sc(s, "carriage_hand_N");
    this.tag(`lever pivot`, this.X(P[0]), this.Y(P[1]) + 14, { align: "center" });
    if (J) this.text("crank", (this.X(P[0]) + this.X(J[0])) / 2 + 6, (this.Y(P[1]) + this.Y(J[2])) / 2, { col: K.ink, font: SANS_S });
    if (J && Q) this.text("midarm", (this.X(J[0]) + this.X(Q[0])) / 2 + 6, (this.Y(J[2]) + this.Y(Q[2])) / 2 + 10, { col: K.ink, font: SANS_S });
    this.scaleBar(20);
    this.unclip();
    this.footer([
      `lever ${typeof ang === "number" ? `${fmt(ang, 1)}°` : "—"}  hand ${typeof hand === "number" ? `${fmt(hand, 1)} N at the grip (value only)` : "— (hand off the lever)"}`,
      `crank R ${fmt(lv.crank_radius_mm, 1)}, midarm ${fmt(lv.midarm_length_mm, 1)}, grip R ${fmt(lv.grip_radius_mm, 1)} mm; fill = effort u`,
    ]);
  }
}
