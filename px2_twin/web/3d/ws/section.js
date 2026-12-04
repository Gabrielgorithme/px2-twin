// TWIN-UI: the trigger as a live 2D section (frame B, XZ plane, x to the right = toward the limbs, z up).
// Outlines are the latch sim's own (GET /api/twin/latch_geometry: nut, sear with the rings the nut meets, trigger),
// placed with the sample's poses (origin and angle, rotation from +X toward +Z, the cycle contract's convention).
// Contacts, normals and forces are the sample's contacts. The layer stack (y extents) is read from the CAD mesh.
// Nothing is computed here but placement and drawing.
import { fmt } from "./series.js";

export const PART_COLOURS = { nut: "#d28e05", sear: "#00a888", trigger: "#9887ef", string: "#e76624", carriage: "#6b7380" };
const INK = "#e6e9ee";
const INK2 = "#8b929c";
const SANS = '11px "Segoe UI", system-ui, sans-serif';
const MONO = '11px "Cascadia Mono", Consolas, ui-monospace, monospace';
const FORCE_MM_PER_N = 0.02; // one scale for every arrow in this window, shown in its legend

const place = (pose, rel) => {
  const a = (pose.angle_deg * Math.PI) / 180;
  const c = Math.cos(a);
  const s = Math.sin(a);
  const ox = pose.origin_B[0];
  const oz = pose.origin_B[2];
  return rel.map(([x, z]) => [ox + x * c - z * s, oz + x * s + z * c]);
};

export class TriggerSection {
  constructor(host) {
    this.host = host;
    host.classList.add("wssec");
    this.cv = document.createElement("canvas");
    host.append(this.cv);
    this.geo = null;
    this.layers = null;
    this.sample = null;
    new ResizeObserver(() => this.layout()).observe(host);
  }

  setGeometry(geo, layers, stringDia) {
    this.geo = geo;
    this.layers = layers; // [{part, label, y0, y1, source}]
    this.stringDia = stringDia;
    // fixed window on the latch: nut, sear (and the rings the nut meets) at their pivots, the trigger's upper part
    // down to the trigger pivot, and the string seat above the nut
    const pts = [];
    const add = (k, rel) => { const piv = geo[`${k}_pivot_B`]; for (const [x, z] of rel || []) pts.push([piv[0] + x, piv[1] + z]); };
    add("nut", geo.nut_poly_rel_B);
    add("sear", geo.sear_poly_rel_B);
    for (const r of geo.sear_vs_nut_rings_rel_B || []) add("sear", r);
    const tp = geo.trigger_pivot_B;
    const xs = pts.map((p) => p[0]).concat([tp[0]]);
    const zs = pts.map((p) => p[1]).concat([tp[1]]);
    this.box = { x0: Math.min(...xs) - 6, x1: Math.max(...xs) + 8, z0: Math.min(...zs) - 6, z1: Math.max(...zs) + 11 };
    this.layout();
  }

  layout() {
    const w = this.host.clientWidth;
    const h = this.host.clientHeight;
    if (!w || !h) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    this.cv.width = Math.round(w * dpr);
    this.cv.height = Math.round(h * dpr);
    this.cv.style.width = `${w}px`;
    this.cv.style.height = `${h}px`;
    this.dpr = dpr;
    this.w = w;
    this.h = h;
    this.draw();
  }

  update(sample, info) {
    this.sample = sample;
    this.info = info || {};
    this.draw();
  }

  draw() {
    const g = this.cv.getContext("2d");
    if (!this.dpr) return;
    g.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    g.clearRect(0, 0, this.w, this.h);
    if (!this.geo || !this.sample) {
      g.fillStyle = INK2; g.font = SANS; g.fillText("trigger section: waiting for the latch geometry", 10, 20);
      return;
    }
    const s = this.sample;
    const B = this.box;
    const stackW = this.layers ? 92 : 0;
    const pad = 12;
    const head = 18;
    const W = this.w - stackW - 2 * pad;
    const H = this.h - head - 34;
    const sc = Math.min(W / (B.x1 - B.x0), H / (B.z1 - B.z0));
    const ox = pad + (W - sc * (B.x1 - B.x0)) / 2;
    const oy = head + (H - sc * (B.z1 - B.z0)) / 2;
    const X = (x) => ox + (x - B.x0) * sc;
    const Z = (z) => oy + (B.z1 - z) * sc;
    this.scale = sc;

    g.save();
    g.beginPath(); g.rect(pad, head, W, H); g.clip();
    // 10 mm grid, frame B
    g.strokeStyle = "#1c2027"; g.lineWidth = 1;
    for (let x = Math.ceil(B.x0 / 10) * 10; x <= B.x1; x += 10) { g.beginPath(); g.moveTo(Math.round(X(x)) + 0.5, Z(B.z1)); g.lineTo(Math.round(X(x)) + 0.5, Z(B.z0)); g.stroke(); }
    for (let z = Math.ceil(B.z0 / 10) * 10; z <= B.z1; z += 10) { g.beginPath(); g.moveTo(X(B.x0), Math.round(Z(z)) + 0.5); g.lineTo(X(B.x1), Math.round(Z(z)) + 0.5); g.stroke(); }

    const poses = s.poses || {};
    const poly = (pts, fill, stroke, hatch, lw = 1.3) => {
      if (!pts || pts.length < 3) return;
      g.beginPath();
      pts.forEach(([x, z], i) => (i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z))));
      g.closePath();
      if (fill) { g.fillStyle = fill; g.fill(); }
      if (hatch) {
        g.save(); g.clip();
        g.strokeStyle = hatch; g.lineWidth = 1;
        for (let k = -this.h; k < this.w + this.h; k += 7) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k - this.h, this.h); g.stroke(); }
        g.restore();
        g.beginPath();
        pts.forEach(([x, z], i) => (i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z))));
        g.closePath();
      }
      g.strokeStyle = stroke; g.lineWidth = lw; g.stroke();
    };
    const hexA = (hex, a) => `${hex}${Math.round(a * 255).toString(16).padStart(2, "0")}`;

    // back to front by layer: trigger halves (outer plates), sear, nut (mid-plane)
    const G = this.geo;
    if (poses.trigger) poly(place(poses.trigger, G.trigger_poly_rel_B), hexA(PART_COLOURS.trigger, 0.16), PART_COLOURS.trigger, hexA(PART_COLOURS.trigger, 0.22));
    if (poses.sear) {
      poly(place(poses.sear, G.sear_poly_rel_B), hexA(PART_COLOURS.sear, 0.18), PART_COLOURS.sear, null);
      for (const ring of G.sear_vs_nut_rings_rel_B || []) poly(place(poses.sear, ring), hexA(PART_COLOURS.sear, 0.30), PART_COLOURS.sear, null, 1);
    }
    if (poses.nut) poly(place(poses.nut, G.nut_poly_rel_B), hexA(PART_COLOURS.nut, 0.22), PART_COLOURS.nut, null, 1.5);

    // pivots
    for (const k of ["nut", "sear", "trigger"]) {
      const p = poses[k];
      if (!p) continue;
      const x = X(p.origin_B[0]);
      const z = Z(p.origin_B[2]);
      g.fillStyle = "#0d0f12"; g.strokeStyle = INK; g.lineWidth = 1;
      g.beginPath(); g.arc(x, z, Math.max(3, 1.5 * sc), 0, Math.PI * 2); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(x - 3, z); g.lineTo(x + 3, z); g.moveTo(x, z - 3); g.lineTo(x, z + 3); g.stroke();
    }

    // the string in section (CAD cord diameter), at the sample's string position
    const sx = s.scalars?.string_x_B?.value;
    const sz = s.scalars?.string_z_B?.value;
    if (typeof sx === "number" && typeof sz === "number" && sx > B.x0 && sx < B.x1) {
      g.fillStyle = PART_COLOURS.string; g.strokeStyle = "#0d0f12";
      g.beginPath(); g.arc(X(sx), Z(sz), Math.max(2.5, (this.stringDia / 2) * sc), 0, Math.PI * 2); g.fill(); g.stroke();
    }

    // contacts: point, normal force as an arrow on the body it acts on, value label
    const arrow = (x0, z0, dx, dz, len, col) => {
      const x1 = x0 + dx * len;
      const z1 = z0 + dz * len;
      g.strokeStyle = col; g.fillStyle = col; g.lineWidth = 2;
      g.beginPath(); g.moveTo(X(x0), Z(z0)); g.lineTo(X(x1), Z(z1)); g.stroke();
      const ang = Math.atan2(-(Z(z1) - Z(z0)), X(x1) - X(x0));
      const hx = X(x1);
      const hz = Z(z1);
      g.beginPath();
      g.moveTo(hx, hz);
      g.lineTo(hx - 8 * Math.cos(ang - 0.4), hz + 8 * Math.sin(ang - 0.4));
      g.lineTo(hx - 8 * Math.cos(ang + 0.4), hz + 8 * Math.sin(ang + 0.4));
      g.closePath(); g.fill();
    };
    const labels = [];
    for (const c of s.contacts || []) {
      if (!["nut_sear", "sear_trigger"].includes(c.id) || !c.active || !c.point_B || !c.normal_B) continue;
      const N = c.normal_force_N;
      if (!(typeof N === "number" && N > 0)) continue;
      const px = c.point_B[0];
      const pz = c.point_B[2];
      const len = N * FORCE_MM_PER_N;
      // the normal acts on normal_on; the arrow ends at the contact point, pushing into that body
      arrow(px - c.normal_B[0] * len, pz - c.normal_B[2] * len, c.normal_B[0], c.normal_B[2], len, INK);
      g.fillStyle = "#ffb000"; g.beginPath(); g.arc(X(px), Z(pz), 3, 0, Math.PI * 2); g.fill();
      labels.push({ x: X(px - c.normal_B[0] * len), z: Z(pz - c.normal_B[2] * len), text: `${c.id === "nut_sear" ? "nut → sear" : "sear → trigger"} ${fmt(N, 1)} N` });
    }
    g.font = MONO; g.textBaseline = "middle";
    for (const l of labels) {
      const tw = g.measureText(l.text).width;
      const tx = Math.min(this.w - stackW - tw - 6, Math.max(4, l.x - tw - 6));
      g.fillStyle = "rgba(13,15,18,0.85)"; g.fillRect(tx - 3, l.z - 8, tw + 6, 16);
      g.fillStyle = INK; g.textAlign = "left"; g.fillText(l.text, tx, l.z);
    }

    g.restore();
    g.strokeStyle = "#232830"; g.strokeRect(pad + 0.5, head + 0.5, W - 1, H - 1);
    // header: what is shown
    g.font = SANS; g.textAlign = "left"; g.textBaseline = "top"; g.fillStyle = INK;
    g.fillText("Trigger section  ·  XZ at y = 0  ·  latch sim outlines", 8, 3);
    // footer: angles, holder, finger, scale
    const ang = (k) => (poses[k] ? `${fmt(poses[k].angle_deg, 2)}°` : "—");
    const holder = s.string_holder && typeof s.string_holder === "object" ? s.string_holder.value : s.string_holder;
    const fing = s.scalars?.trigger_finger_force_N?.value;
    g.font = MONO; g.fillStyle = INK2; g.textBaseline = "bottom";
    g.fillText(`nut ${ang("nut")}  sear ${ang("sear")}  trigger ${ang("trigger")}   string held by: ${holder ?? "—"}`, 8, this.h - 17);
    g.fillText(`finger ${typeof fing === "number" ? `${fmt(fing, 1)} N (value only)` : "—"}   arrows ${FORCE_MM_PER_N} mm/N   10 mm grid`, 8, this.h - 3);

    // layer stack (y), from the CAD mesh
    if (this.layers && this.layers.length) {
      const L = this.w - stackW + 6;
      const R = this.w - 8;
      const T = head + 8;
      const Bt = this.h - 44;
      const ys = this.layers.flatMap((l) => [l.y0, l.y1]);
      const y0 = Math.min(...ys);
      const y1 = Math.max(...ys);
      const Y = (y) => L + ((y - y0) / (y1 - y0 || 1)) * (R - L);
      g.font = SANS; g.fillStyle = INK2; g.textBaseline = "top"; g.textAlign = "left";
      g.fillText("layers (y)", L, head - 6);
      const rowH = Math.min(26, (Bt - T) / this.layers.length);
      this.layers.forEach((l, k) => {
        const zt = T + k * rowH;
        g.fillStyle = hexA(PART_COLOURS[l.part] || "#6b7380", 0.55);
        g.fillRect(Y(l.y0), zt + 12, Math.max(1.5, Y(l.y1) - Y(l.y0)), rowH - 15);
        g.fillStyle = INK2; g.font = '10px "Segoe UI", system-ui, sans-serif';
        g.fillText(l.label, L, zt);
      });
      g.strokeStyle = "#3a414c"; g.beginPath(); g.moveTo(Y(0) + 0.5, T); g.lineTo(Y(0) + 0.5, T + rowH * this.layers.length); g.stroke();
      g.font = MONO; g.fillStyle = INK2; g.textAlign = "center";
      g.fillText(`${fmt(y0, 1)}`, L + 8, T + rowH * this.layers.length + 2);
      g.fillText(`${fmt(y1, 1)} mm`, R - 18, T + rowH * this.layers.length + 2);
      g.textAlign = "left"; g.font = '10px "Segoe UI", system-ui, sans-serif';
      g.fillText(this.layersNote || "", L, T + rowH * this.layers.length + 16);
    }
  }
}
