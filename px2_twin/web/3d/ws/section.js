// TWIN-UI: the trigger as a live 2D section (frame B, XZ plane, x to the right = toward the limbs, z up).
// Outlines are the latch sim's own (GET /api/twin/latch_geometry: nut, sear with the rings the nut meets, trigger),
// placed with the sample's poses (origin and angle, rotation from +X toward +Z, the cycle contract's convention).
// Contacts, normals and forces are the sample's contacts; a part's fill is its effort u at the sample (the payload's
// effort block, the same colour as the 3D view); a part with no stress model is hatched grey. The layer stack
// (y extents) is read from the CAD mesh. Nothing is computed here but placement and drawing.
import { fmt } from "./series.js";
import { Section2D, K, SANS, SANS_S, MONO, loadFill } from "./sec2d.js";

export const ARROW = { nut_sear: "#b8860b", sear_trigger: "#0072bd" }; // the latch plot's series colours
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
  constructor(host) {
    super(host, { footer: 2 });
    this.geo = null;
    this.layers = null;
    this.sample = null;
    this.eff = null;
  }

  setGeometry(geo, layers, stringDia) {
    this.geo = geo;
    this.layers = layers; // [{part, label, y0, y1}]
    this.stringDia = stringDia;
    const pts = [];
    const add = (k, rel) => { const piv = geo[`${k}_pivot_B`]; for (const [x, z] of rel || []) pts.push([piv[0] + x, piv[1] + z]); };
    add("nut", geo.nut_poly_rel_B);
    add("sear", geo.sear_poly_rel_B);
    for (const r of geo.sear_vs_nut_rings_rel_B || []) add("sear", r);
    const tp = geo.trigger_pivot_B;
    const xs = pts.map((p) => p[0]).concat([tp[0]]);
    const zs = pts.map((p) => p[1]).concat([tp[1]]);
    this.wbox = { a0: Math.min(...xs) - 5, a1: Math.max(...xs) + 6, b0: Math.min(...zs) - 5, b1: Math.max(...zs) + 9 };
    this.layout();
  }

  update(sample, eff) {
    this.sample = sample;
    this.eff = eff || null;
    this.draw();
  }

  draw() {
    const g = this.begin();
    if (!g) return;
    if (!this.geo || !this.sample) { this.text("trigger section: waiting for the latch geometry", 10, 20); return; }
    const s = this.sample;
    const stackW = this.layers ? 104 : 0;
    this.fit(this.wbox, { x: 6, y: 6, w: this.w - stackW - 12, h: this.h - 6 - 34 });
    this.clip();
    this.grid(5);
    const poses = s.poses || {};
    const G = this.geo;
    const u = (part) => this.eff?.[part]?.u;
    const partStyle = (part) => { const f = loadFill(u(part)); return f ? { fill: f, alpha: 0.85 } : { hatch: true, fill: "#f1f3f5" }; };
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
      this.text(`${nm[k]}${typeof uu === "number" ? ` u ${fmt(uu, 2)}` : k === "sear" ? " (no stress model)" : ""}`, this.X(p.origin_B[0]) + 7, this.Y(p.origin_B[2]) + 13, { col: K.ink, font: SANS_S });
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
    const fing = s.scalars?.trigger_finger_force_N?.value;
    this.footer([
      `nut ${ang("nut")}  sear ${ang("sear")}  trigger ${ang("trigger")}  string held by ${holder ?? "—"}`,
      `finger ${typeof fing === "number" ? `${fmt(fing, 1)} N (value only)` : "—"}  arrows ${FORCE_MM_PER_N} mm/N  grid 5 mm`,
    ]);
    if (this.layers && this.layers.length) this.drawLayers(stackW);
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
      g.fillStyle = f || "#d9dde2";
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
