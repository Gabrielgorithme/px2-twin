// TWIN-UI: the trigger as a live 2D section (frame B, XZ plane, x to the right = toward the limbs, z up).
// Outlines are the latch sim's own (GET /api/twin/latch_geometry: nut, sear with the rings the nut meets, trigger),
// placed with the sample's poses (origin and angle, rotation from +X toward +Z, the cycle contract's convention).
// Contacts, normals and forces are the sample's contacts; a part's fill is its effort u at the sample (the payload's
// effort block, the same colour as the 3D view); a part with no stress model is the plain no-sim grey #6f747c (Gabriel 12-09; was hatched light grey). The layer stack
// (y extents) is read from the CAD mesh. Nothing is computed here but placement and drawing.
// TWIN-UI2: the carriage is drawn behind the latch (its plates sit at |y| 8.1-10, outside the y = 0 cut, so dashed):
// the rear pin with its CAD oblong slider in the as-built rear slot, the closer rod and the hook seat, placed with the
// sample's carriage pose, so the cocking stroke (the carriage closing the nut onto the sear) plays on the timeline. The
// rear slider's fill is the iglidur pressure now (carriage_statics, rear pin), the same colour as the carriage section.
// TWIN-UI4-A: on the closer rod, the trimmed iglidur closer bushing that pushes the nut shut (latch_contact's outline).
import { fmt } from "./series.js";
import { Section2D, K, SANS, SANS_S, MONO, loadFill, placeUV, NO_SIM_STYLE } from "./sec2d.js";

export const ARROW = { nut_sear: "#b8860b", sear_trigger: "#0072bd" }; // the latch plot's series colours
// TWINCODE-2: the timeline's finger force, else Play's (toy/live_sample.js)
const fingerN = (s) => s.scalars?.trigger_finger_force_N?.value ?? s.scalars?.trigger_finger_N?.value;
const FORCE_MM_PER_N = 0.02; // one scale for every arrow in this window, shown in its footer

const place = (pose, rel) => {
  const a = (pose.angle_deg * Math.PI) / 180;
  const c = Math.cos(a);
  const s = Math.sin(a);
  const ox = pose.origin_B[0];
  const oz = pose.origin_B[2];
  return rel.map(([x, z]) => [ox + x * c - z * s, oz + x * s + z * c]);
};

export class TriggerSection extends Section2D {
  static POSES = ["nut", "sear", "trigger", "carriage"]; // TOY-2D: the poses this view places parts with (Section2D.begin records them)
  constructor(host) {
    super(host, { footer: 2 });
    this.geo = null;
    this.layers = null;
    this.sample = null;
    this.eff = null;
    this.bush = null;
  }

  // TWIN-UI4-A: the trimmed iglidur closer bushing (the part that pushes the nut shut), as latch_contact models it:
  // the payload's carriage outlines in frame C (parts.carriage.geometry_ref.bushings_C), the one on the closer rod
  setPayload(P) {
    const parts = P?.parts;
    const car = Array.isArray(parts) ? parts.find((p) => p.id === "carriage") : parts?.carriage;
    const B = car?.geometry_ref?.bushings_C;
    const rod = this.M?.carriage?.closer_rod_C;
    this.bush = null;
    if (Array.isArray(B) && B.length && rod) {
      const ctr = (poly) => poly.reduce((a, p) => [a[0] + p[0] / poly.length, a[1] + p[1] / poly.length], [0, 0]);
      const d = (poly) => { const c = ctr(poly); return Math.hypot(c[0] - rod[0], c[1] - rod[1]); };
      const best = B.slice().sort((a, b) => d(a) - d(b))[0];
      if (d(best) < 3) this.bush = best;
    }
    this.invalidate();
    this.draw();
  }

  setGeometry(geo, layers, str, M = null, SO = null) {
    this.geo = geo;
    this.layers = layers; // [{part, label, y0, y1}]
    this.str = str; // string spec run of the primary string (animate.js stringRun): d_mm, placeholder
    this.stringDia = str.d_mm;
    this.M = M; // mechanism geometry (carriage frame C points, plates and sliders, limits)
    this.SO = SO; // CAD cut of the sliders and slots (twin/slider_outlines_<mesh>.json)
    const pts = [];
    const add = (k, rel) => { const piv = geo[`${k}_pivot_B`]; for (const [x, z] of rel || []) pts.push([piv[0] + x, piv[1] + z]); };
    add("nut", geo.nut_poly_rel_B);
    add("sear", geo.sear_poly_rel_B);
    for (const r of geo.sear_vs_nut_rings_rel_B || []) add("sear", r);
    const tp = geo.trigger_pivot_B;
    const xs = pts.map((p) => p[0]).concat([tp[0]]);
    const zs = pts.map((p) => p[1]).concat([tp[1]]);
    if (M?.carriage) { // the carriage at the rear stop: rear slider tail, closer rod, slot bottom
      const cg = M.carriage, so = SO?.sliders?.rear_pin, hwR = (SO?.slots?.rear_mid?.width_mm ?? M.plates_sliders.slot_width_mm) / 2;
      xs.push(cg.rear_stop_x_B - (so ? so.behind_mm : 3), cg.rear_stop_x_B + (cg.closer_rod_C ? cg.closer_rod_C[0] + 2 : 4));
      zs.push(cg.zR - hwR);
    }
    this.wbox = { a0: Math.min(...xs) - 5, a1: Math.max(...xs) + 6, b0: Math.min(...zs) - 5, b1: Math.max(...zs) + 9 };
    this.layout();
  }

  invalidate() { super.invalidate(); this._viewReady = false; }

  _sig(s, eff) {
    if (!this.geo || !s) return `wait|${!!this.geo}|${!!s}|${this.baseSig()}`;
    const poses = s.poses || {};
    const poseKey = (k) => {
      const p = poses[k];
      return p ? `${p.origin_B[0]},${p.origin_B[2]},${p.angle_deg}` : "";
    };
    const u = (part) => eff?.[part]?.u ?? "";
    let layerU = "";
    if (this.layers) for (const l of this.layers) layerU += `|${l.part}:${u(l.part)}`;
    let car = "nc";
    const cp = poses.carriage;
    if (this.M?.carriage && cp) {
      const xR = cp.origin_B[0];
      if (this._viewReady && xR - 6 > this.view.a1) car = "out";
      else {
        const sc = s.scalars?.carriage_p2_MPa;
        car = `${xR},${cp.origin_B[2]},${cp.angle_deg},${typeof sc?.value === "number" ? sc.value : ""},${sc?.basis === "held" ? 1 : 0}`;
      }
    }
    const sx = s.scalars?.string_x_B?.value;
    const sz = s.scalars?.string_z_B?.value;
    const str = this._viewReady
      ? (typeof sx === "number" && typeof sz === "number" && sx > this.view.a0 && sx < this.view.a1 ? `${sx},${sz}` : "out")
      : `${typeof sx === "number" ? sx : ""},${typeof sz === "number" ? sz : ""}`;
    let cts = "";
    for (const c of s.contacts || []) {
      if ((c.id === "nut_sear" || c.id === "sear_trigger") && c.active && c.point_B && c.normal_B && typeof c.normal_force_N === "number" && c.normal_force_N > 0) {
        cts += `|${c.id}:${c.normal_force_N}:${c.point_B[0]},${c.point_B[2]}:${c.normal_B[0]},${c.normal_B[2]}`;
      }
    }
    const holder = s.string_holder && typeof s.string_holder === "object" ? s.string_holder.value : s.string_holder;
    const fing = fingerN(s);
    return `${this.baseSig()}|${!!this.bush}|${this.layers?.length ?? 0}|${poseKey("nut")}|${poseKey("sear")}|${poseKey("trigger")}|${u("nut")}|${u("sear")}|${u("trigger")}${layerU}|${car}|${str}${cts}|${holder ?? ""}|${typeof fing === "number" ? fing : ""}`;
  }

  update(sample, eff) {
    this.sample = sample;
    this.eff = eff || null;
    if (!this.needsDraw(this._sig(sample, this.eff))) return;
    this.draw();
  }

  draw() {
    const g = this.begin();
    if (!g) return;
    if (!this.geo || !this.sample) { this._viewReady = false; this.text(this.waiting("trigger section", "the latch geometry"), 10, 20); return; }
    const s = this.sample;
    const stackW = this.layers ? 104 : 0;
    this.fit(this.wbox, { x: 6, y: 6, w: this.w - stackW - 12, h: this.h - 6 - 34 });
    this._viewReady = true;
    this.clip();
    this.grid(5);
    const poses = s.poses || {};
    const G = this.geo;
    const u = (part) => this.eff?.[part]?.u;
    const partStyle = (part) => { const f = loadFill(u(part)); return f ? { fill: f, alpha: 0.85 } : NO_SIM_STYLE; };
    const car = this.drawCarriage(s);
    // back to front by layer: trigger halves (outer plates), sear, nut (mid-plane)
    if (poses.trigger) this.poly(place(poses.trigger, G.trigger_poly_rel_B), { ...partStyle("trigger"), lw: 1.2 });
    if (poses.sear) {
      this.poly(place(poses.sear, G.sear_poly_rel_B), { ...partStyle("sear"), lw: 1.2 });
      for (const ring of G.sear_vs_nut_rings_rel_B || []) this.poly(place(poses.sear, ring), { fill: "#ffffff", alpha: 0.5, lw: 0.9 });
    }
    if (poses.nut) this.poly(place(poses.nut, G.nut_poly_rel_B), { ...partStyle("nut"), lw: 1.5 });
    for (const k of ["nut", "sear", "trigger"]) if (poses[k]) this.pivot(poses[k].origin_B[0], poses[k].origin_B[2]);
    // part names at their pivots
    const nm = { nut: "nut", sear: "sear", trigger: "trigger" };
    for (const k of ["nut", "sear", "trigger"]) {
      const p = poses[k];
      if (!p) continue;
      const uu = u(k);
      // on a label box: the name sits over the part's fill (rainbow or the no-sim grey), where bare ink is not readable
      this.tag(`${nm[k]}${typeof uu === "number" ? ` u ${fmt(uu, 2)}` : k === "sear" ? " (no stress model)" : ""}`, this.X(p.origin_B[0]) + 3, this.Y(p.origin_B[2]) + 10, { col: K.ink, font: SANS_S });
    }
    // the string in section (CAD cord diameter), at the sample's string position
    const sx = s.scalars?.string_x_B?.value;
    const sz = s.scalars?.string_z_B?.value;
    if (typeof sx === "number" && typeof sz === "number" && sx > this.view.a0 && sx < this.view.a1) {
      this.circle(sx, sz, this.stringDia / 2, { fill: "#d95319", stroke: K.ink });
      this.text("string", this.X(sx - this.stringDia / 2) - 4, this.Y(sz) + 4, { font: SANS_S, align: "right" });
    }
    // contacts: the normal force as an arrow ending at the contact point, pushing into the body it acts on
    for (const c of s.contacts || []) {
      if (!["nut_sear", "sear_trigger"].includes(c.id) || !c.active || !c.point_B || !c.normal_B) continue;
      const N = c.normal_force_N;
      if (!(typeof N === "number" && N > 0)) continue;
      const col = ARROW[c.id];
      const tail = this.arrowTo(c.point_B[0], c.point_B[2], c.normal_B[0], c.normal_B[2], N * FORCE_MM_PER_N, { col });
      this.g.fillStyle = col; this.g.beginPath(); this.g.arc(this.X(c.point_B[0]), this.Y(c.point_B[2]), 2.6, 0, Math.PI * 2); this.g.fill();
      this.tag(`${c.id === "nut_sear" ? "nut on sear" : "sear on trigger"} ${fmt(N, 1)} N`, tail.x, tail.y, { align: "right", col });
    }
    this.scaleBar(5);
    this.unclip();
    const ang = (k) => (poses[k] ? `${fmt(poses[k].angle_deg, 2)}°` : "—");
    const holder = s.string_holder && typeof s.string_holder === "object" ? s.string_holder.value : s.string_holder;
    const fing = fingerN(s);
    this.footer([
      `nut ${ang("nut")}  sear ${ang("sear")}  trigger ${ang("trigger")}  string held by ${holder ?? "—"}${car ? `  carriage x ${fmt(car.x, 1)} mm${car.p !== null ? `, rear slider ${fmt(car.p, 1)} MPa${car.held ? " held" : ""}` : ""}` : ""}`,
      `finger ${typeof fing === "number" ? `${fmt(fing, 1)} N (value only)` : "—"}  arrows ${FORCE_MM_PER_N} mm/N  grid 5 mm  string Ø${fmt(this.stringDia, 1)}${this.str?.placeholder ? " placeholder" : ""}${car ? "  carriage dashed: behind the cut (|y| 3.2-10)" : ""}`,
    ]);
    if (this.layers && this.layers.length) this.drawLayers(stackW);
  }

  // TWIN-UI2: the carriage behind the latch, at the sample's carriage pose (frame C points of the build, the rear
  // slider's CAD oblong along the rear slot). Returns {x, p, held} of the rear pin and its slider when drawn, else null.
  drawCarriage(s) {
    const M = this.M, pose = s.poses?.carriage;
    if (!M?.carriage || !pose) return null;
    const cg = M.carriage, ps = M.plates_sliders, SO = this.SO, g = this.g, V = this.view;
    const xR = pose.origin_B[0], zR = pose.origin_B[2];
    const rsl = SO?.slots?.rear_mid, hwR = (rsl ? rsl.width_mm : ps.slot_width_mm) / 2;
    // rear slot of the mid plates (as built), dashed: the plates are outside the y = 0 cut
    const x0 = rsl ? rsl.rear_extremity_x_B : null;
    if (x0 !== null && x0 < V.a1) {
      g.beginPath();
      g.moveTo(this.X(V.a1 + 1), this.Y(cg.zR + hwR));
      g.lineTo(this.X(x0 + hwR), this.Y(cg.zR + hwR));
      g.arc(this.X(x0 + hwR), this.Y(cg.zR), hwR * this.sc, -Math.PI / 2, -3 * Math.PI / 2, true);
      g.lineTo(this.X(V.a1 + 1), this.Y(cg.zR - hwR));
      g.setLineDash([4, 3]); g.strokeStyle = K.ink2; g.lineWidth = 1; g.stroke(); g.setLineDash([]);
      this.text("rear slot (plates)", this.X(x0) + 2, this.Y(cg.zR - hwR) + 11, { font: SANS_S });
    }
    if (xR - 6 > V.a1) return null; // the carriage is forward of this window (draw, stow, shot)
    const pl = (rel) => placeUV(rel, xR, zR, (pose.angle_deg * Math.PI) / 180);
    // carriage body (schematic: rear pin, front pin, hook seat, closer rod; frame C of the build)
    const body = [[0, 0], [cg.dx, cg.zF - cg.zR], [cg.hx, cg.zs - cg.zR]];
    this.path(pl(body)); g.globalAlpha = 0.35; g.fillStyle = loadFill(this.eff?.carriage?.u) || K.noModel; g.fill(); g.globalAlpha = 1; // faded: behind the cut
    g.setLineDash([4, 3]); g.strokeStyle = K.ink2; g.lineWidth = 1; g.stroke(); g.setLineDash([]);
    // rear slider: CAD oblong in the slot (u along the slot, +x), fill = rear-pin flank pressure now / W300 limit
    const sc = s.scalars?.carriage_p2_MPa;
    const p2 = typeof sc?.value === "number" ? sc.value : null;
    const f = loadFill(p2 !== null ? p2 / M.limits.w300_static_limit_MPa : null);
    const so = SO?.sliders?.rear_pin;
    const st = f ? { fill: f, alpha: 0.9, lw: 1 } : { ...NO_SIM_STYLE, lw: 1 };
    if (so) this.poly(placeUV(so.outline_uv, xR, zR, 0), st);
    else this.rect(xR - ps.slider_flat_mm / 2, zR - ps.slider_across_flats_mm / 2, xR + ps.slider_flat_mm / 2, zR + ps.slider_across_flats_mm / 2, st);
    this.circle(xR, zR, (so ? so.bore_d_mm : ps.dowel_d_mm) / 2, { fill: K.steel, stroke: K.ink });
    if (cg.has_closer_rod && cg.closer_rod_C) {
      const [cx, cz] = pl([cg.closer_rod_C])[0];
      // TWIN-UI4-A: the trimmed iglidur bushing on the split closer rod (two, one each side of the nut, CAD-GAB2 item 3);
      // its round collar meets the nut (CLOSER-CLEAR-CAD). No stress model: the no-sim grey (Gabriel 12-09; was cream, hatched), with an iglidur outline
      if (this.bush) {
        this.poly(pl(this.bush), { ...NO_SIM_STYLE, stroke: "#7a5d12", lw: 1.4 });
        const bp = pl(this.bush);
        const xl = Math.min(...bp.map((p) => p[0])), zb = Math.min(...bp.map((p) => p[1]));
        this.text("closer bushing, iglidur", this.X(xl), this.Y(zb) + 12, { font: SANS_S, col: "#7a5d12" });
        this.text("x2, either side of the nut", this.X(xl), this.Y(zb) + 24, { font: SANS_S, col: "#7a5d12" });
      }
      this.circle(cx, cz, ps.dowel_d_mm / 2, { fill: K.steel, stroke: K.ink });
      if (!this.bush) this.text("closer rod", this.X(cx) + 6, this.Y(cz) - 5, { font: SANS_S });
    }
    return { x: xR, p: p2, held: sc?.basis === "held" };
  }

  // layer stack (y), from the CAD mesh: which part sits in which plane
  drawLayers(stackW) {
    const g = this.g;
    const L = this.w - stackW + 4;
    const R = this.w - 8;
    const T = 22;
    const ys = this.layers.flatMap((l) => [l.y0, l.y1]);
    const y0 = Math.min(...ys);
    const y1 = Math.max(...ys);
    const Y = (y) => L + ((y - y0) / (y1 - y0 || 1)) * (R - L);
    this.text("layers across (y)", L, 14, { col: K.ink, font: SANS_S });
    const rowH = Math.min(24, (this.h - 80) / this.layers.length);
    this.layers.forEach((l, k) => {
      const zt = T + k * rowH;
      const f = loadFill(this.eff?.[l.part]?.u);
      g.fillStyle = f || K.noModel;
      g.fillRect(Y(l.y0), zt + 11, Math.max(1.5, Y(l.y1) - Y(l.y0)), rowH - 14);
      g.strokeStyle = K.ink; g.lineWidth = 0.8; g.strokeRect(Y(l.y0) + 0.5, zt + 11.5, Math.max(1.5, Y(l.y1) - Y(l.y0)) - 1, rowH - 15);
      this.text(l.label, L, zt + 9, { font: SANS_S });
    });
    const yb = T + rowH * this.layers.length;
    g.strokeStyle = K.ink2; g.setLineDash([2, 2]); g.beginPath(); g.moveTo(Y(0) + 0.5, T); g.lineTo(Y(0) + 0.5, yb); g.stroke(); g.setLineDash([]);
    this.text(`${fmt(y0, 1)}`, L, yb + 11, { font: SANS_S });
    this.text(`${fmt(y1, 1)} mm`, R, yb + 11, { font: SANS_S, align: "right" });
    this.text(this.layersNote || "", L, yb + 24, { font: SANS_S });
    void MONO; void SANS;
  }
}
