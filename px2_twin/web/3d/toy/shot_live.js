// TOY-SHOT (Play mode): the shot in the live sample. No DOM, no three.js.
//
// From the break on, Play's clock indexes the shot sim's own baked run for the loaded bolt (toy pack part=shot,
// replay.js). One frame: r = replay(pack, t) (the series: nock and bolt positions, bow coordinate beta, speeds,
// loads), b = bowAt(pack, r.beta_mm) (cams, tips, limbs, tangent points, load directions on beta), written into the
// contract sample the way the timeline's shot samples carry them (cycle_adapters _shot_state / _bolt_state): cams and
// limb tips at the axle, the four limb polylines, string legs nock centre -> nock kink -> the cam's tangent point,
// cables post -> tangent point, the bolt at the nock end's x; right side = the left mirrored. Past brace the limbs,
// string tangent point and limb stress are the brace values (held, marked), the tip origin from the axle and the tip angle,
// the cable's end the tangent to its disc at the cam's place (STRING-RUB, as cycle_adapters.cable_end_past_brace).
//
// A display blend (the seam at release, the settle to rest at the end) is an offset on the drawn geometry only, never
// on a number: `off` (or null) is added to the drawn positions and angles with its weight; the scalars stay the
// replay's. Every value says where it comes from (provenance simulated, basis "shot_dynamics, replayed").

export const BASIS = "shot_dynamics, replayed";

// STRING-RUB: where the cable leaves its round disc on the cam past brace: the tangent from its post to the circle about
// the axle now, with the brace state's own radius and side (cb = { axle, t }, the brace state)
export function cableEndPastBrace(post, axle, cb) {
  const [cx, cy] = cb.axle, [tx, ty] = cb.t;
  const r = Math.hypot(tx - cx, ty - cy), dx = post[0] - axle[0], dy = post[1] - axle[1], d = Math.hypot(dx, dy);
  if (d <= r) return [tx, ty];
  const side = Math.sign((post[0] - cx) * (ty - cy) - (post[1] - cy) * (tx - cx)) || 1;
  const a = Math.atan2(dy, dx) + side * Math.acos(r / d);
  return [axle[0] + r * Math.cos(a), axle[1] + r * Math.sin(a)];
}

// STRING-JAW: the string drawn round the nut's jaws until they let it go, then eased onto the sim's straight line. The same
// rule and numbers as the timeline's (px2_twin/core/cycle_smooth.py jaw_weight, jaw_half; J.kinkY, J.kinkR: string_seat's nut)
export const JAW = { easeMm: 3.0, arcN: 8, kinkY: 2.8125, kinkR: 1.836 };
export function jawWeight(travel, clear) {
  const q = Math.min(1, Math.max(0, (travel - clear) / JAW.easeMm));
  return 1 - q * q * (3 - 2 * q);
}
export function jawHalf(nock, xJaw, T, k, J = JAW) {
  const [x, , z] = nock, r = J.kinkR * k, cy = J.kinkY * k, cx = x + (xJaw - x) * k + r;
  const dx = T[0] - cx, dy = T[1] - cy, end = Math.atan2(dy, dx) - Math.asin(r / Math.hypot(dx, dy));
  const out = [[x, 0, z]];
  for (let i = 0; i <= J.arcN; i++) {
    const a = Math.PI / 2 + ((end - Math.PI / 2) * i) / J.arcN;
    out.push([cx - r * Math.sin(a), cy + r * Math.cos(a), z]);
  }
  out.push([T[0], T[1], T[2]]);
  return out;
}

// the drawn geometry of one replayed state: the few numbers a blend acts on (positions in mm, angles in deg)
export function drawnGeo(r, b, G) {
  const past = b.past_brace_held;
  const ax = b.axle_x_B, ay = b.axle_y_B, tip = b.tip_deg;
  let tx, ty;
  if (past) {
    const a = (tip * Math.PI) / 180;
    const [ox, oy] = G.tipOffset;
    tx = ax - (ox * Math.cos(a) - oy * Math.sin(a));
    ty = ay - (ox * Math.sin(a) + oy * Math.cos(a));
  } else {
    const L = b.limb_xy_B;
    tx = L[L.length - 1][0];
    ty = L[L.length - 1][1];
  }
  return {
    nock_x: G.xBrace - r.s_mm, bolt_x: G.xBrace - r.bolt_s_mm, cam_phi: b.cam_phi_deg, ax, ay, tip, tx, ty,
    limb: b.limb_xy_B,
    // DRYFIRE-RING: a dry fire's pack says where the string leaves the cam (its nock runs far from the static draw)
    ptan: r.tangent_x_mm === undefined ? b.primary_tangent_xy_B : [r.tangent_x_mm, r.tangent_y_mm], past,
    stan: past && G.cableBrace ? cableEndPastBrace(G.post, [ax, ay], G.cableBrace) : b.secondary_tangent_xy_B,
    spull: b.secondary_tangent_xy_B, // the cable arrow's point: the sim's own, as the timeline's (held past brace)
  };
}

// d = a + w (b - a), field by field (limbs point by point when both have the same count, else a's)
export function blendGeo(a, b, w) {
  const o = { ...a };
  for (const k of ["nock_x", "bolt_x", "cam_phi", "ax", "ay", "tip", "tx", "ty"]) o[k] = a[k] + w * (b[k] - a[k]);
  const lerp2 = (p, q) => [p[0] + w * (q[0] - p[0]), p[1] + w * (q[1] - p[1])];
  if (a.limb && b.limb && a.limb.length === b.limb.length) o.limb = a.limb.map((p, i) => lerp2(p, b.limb[i]));
  if (a.ptan && b.ptan) o.ptan = lerp2(a.ptan, b.ptan);
  if (a.stan && b.stan) o.stan = lerp2(a.stan, b.stan);
  if (a.spull && b.spull) o.spull = lerp2(a.spull, b.spull);
  return o;
}

function setPts(sh, pts) {
  if (!sh.points_B || sh.points_B.length !== pts.length) sh.points_B = pts.map(() => [0, 0, 0]);
  for (let i = 0; i < pts.length; i++) {
    const p = sh.points_B[i];
    p[0] = pts[i][0];
    p[1] = pts[i][1];
    p[2] = pts[i][2];
  }
}

const SC = [
  ["time_s", "s", (r, t) => t, "time since release (the replay's clock)"],
  ["s_mm", "mm", (r) => r.s_mm, "nock draw from brace"],
  ["beta_mm", "mm", (r) => r.beta_mm, "bow coordinate"],
  ["v_nock_mps", "m/s", (r) => r.v_nock_mps, "nock speed, forward positive"],
  ["Tp_N", "N", (r) => r.Tp_N, "primary string tension per half"],
  ["Ts_N", "N", (r) => r.Ts_N, "cable tension per cable"],
  ["cam_load_N", "N", (r) => r.cam_N, "strings on the left cam"],
  ["pin_load_N", "N", (r) => r.pin_N, "left cam on its axle pin"],
  ["clamp_load_N", "N", (r) => r.clamp_N, "tip assembly on the limb at the clamp"],
  ["string_stretch_mm", "mm", (r) => r.delta_mm, "string stretch"],
  ["bow_PE_J", "J", (r) => r.bow_PE_J, "bow potential energy above brace"],
];

// Write the shot state into the live sample. g: drawn geometry (drawnGeo, maybe blended); r: the replay record at
// time t (s); b: bowAt at r.beta_mm; G: the build's constants (z levels, post, x at brace); meta: { src, bolt, blend }
export function setShotSample(live, t, r, b, g, G, meta) {
  const s = live.sample;
  const src = meta.src;
  const mir = `${src} (mirrored: left/right symmetry assumed)`;
  const L = { source: src, provenance: "simulated", basis: BASIS };
  const R = { source: mir, provenance: "simulated", basis: "mirrored" };
  const H = { source: `${src} (brace value, held past brace)`, provenance: "simulated", basis: "held" };
  if (live.bowOn !== "shot") {
    for (const k of Object.keys(s.shapes)) if (/^(limb|string_primary|cable_secondary)_/.test(k)) delete s.shapes[k];
    live.bowOn = "shot";
  }
  live.payload.bowSerial++;
  live.cablePull = [g.spull[0], g.spull[1], G.zCable]; // left side; toy/arrows.js
  s.string_holder = "free";
  const P = s.poses;
  const pose = (o, ang, m) => ({ origin_B: o, axis_B: [0, 0, 1], angle_deg: ang, ...m });
  P.cam_left = pose([g.ax, g.ay, G.zAxle], g.cam_phi, L);
  P.cam_right = pose([g.ax, -g.ay, G.zAxle], -g.cam_phi, R);
  const tipM = g.past ? { ...L, basis: "derived", source: `${src} (origin from the axle and the tip angle, past brace)` } : L;
  P.limb_tip_left = pose([g.tx, g.ty, G.zAxle], g.tip, tipM);
  P.limb_tip_right = pose([g.tx, -g.ty, G.zAxle], -g.tip, R);
  const lm = g.past ? H : L;
  for (const [nm, z] of G.limbs) {
    s.shapes[`limb_left_${nm}`] ||= { points_B: [] };
    s.shapes[`limb_right_${nm}`] ||= { points_B: [] };
    Object.assign(s.shapes[`limb_left_${nm}`], lm);
    Object.assign(s.shapes[`limb_right_${nm}`], R);
    setPts(s.shapes[`limb_left_${nm}`], g.limb.map((p) => [p[0], p[1], z]));
    setPts(s.shapes[`limb_right_${nm}`], g.limb.map((p) => [p[0], -p[1], z]));
  }
  for (const [side, sg] of [["left", 1], ["right", -1]]) {
    const m = side === "left" ? (g.past ? H : L) : R;
    const sp = (s.shapes[`string_primary_${side}`] ||= { points_B: [] });
    Object.assign(sp, m, { note: `${g.jaw ? "nock centre -> round the nut's jaws until they let the string go" : "nock centre -> nock kink"} -> the cam's tangent point (as the timeline draws the shot); cam wrap not drawn` });
    const half = g.jaw ? jawHalf([g.nock_x, 0, G.zNock], g.jaw.x, [g.ptan[0], g.ptan[1], G.zPrimary], g.jaw.k)
      : [[g.nock_x, 0, G.zNock], [g.nock_x, G.kinkY, G.zNock], [g.ptan[0], g.ptan[1], G.zPrimary]];
    setPts(sp, half.map((p) => [p[0], sg * p[1], p[2]]));
    const cb = (s.shapes[`cable_secondary_${side}`] ||= { points_B: [] });
    Object.assign(cb, m);
    setPts(cb, [[G.post[0], sg * G.post[1], G.zCable], [g.stan[0], sg * g.stan[1], G.zCable]]);
  }
  const sc = s.scalars;
  for (const [k, unit, f, what] of SC) sc[k] = { value: f(r, t), unit, source: `${src}: ${what}`, ...{ provenance: "simulated", basis: BASIS } };
  sc.cam_phi_deg = { value: b.cam_phi_deg, unit: "deg", source: `${src} (bow table on beta)`, provenance: "simulated", basis: BASIS };
  sc.limb_tip_deg = { value: b.tip_deg, unit: "deg", source: `${src} (bow table on beta)`, provenance: "simulated", basis: BASIS };
  sc.limb_sigma_MPa = { value: b.limb_sigma_MPa, unit: "MPa", ...(g.past ? H : L) };
  sc.limb_strain_pct = { value: b.limb_strain_pct, unit: "%", ...(g.past ? H : L) };
  if (meta.bolt) {
    sc.v_bolt_mps = { value: r.v_bolt_mps, unit: "m/s", source: `${src}: bolt speed, forward positive`, provenance: "simulated", basis: BASIS };
    sc.bolt_x_B = { value: G.xBrace - r.bolt_s_mm, unit: "mm", source: `${src}: bolt nock end (x at brace - bolt_s)`, provenance: "simulated", basis: BASIS };
    sc.bolt_on_string = { value: r.contact, source: `${src} (contact)`, provenance: "simulated", basis: BASIS };
    sc.bolt_gr = { value: meta.bolt, unit: "gr", source: `${src} (the bolt the run was made for)`, provenance: "assumed", basis: "input" };
  } else for (const k of ["v_bolt_mps", "bolt_x_B", "bolt_on_string", "bolt_gr"]) delete sc[k];
  delete sc.string_force_N; // the nut-held value of the latched state: not a quantity of the free string
  // the loads are scalars here (pin_load_N, clamp_load_N, the HUD's rows); the string's and the cables' arrows are
  // toy/arrows.js's (PLAY-LOAD-FORCES)
  s.forces.length = 0;
  s.notes = [`Play: the shot, replayed from the shot sim's own run (${src}) at t = ${(t * 1e3).toFixed(4)} ms after the break`];
  const dry = r.tangent_x_mm !== undefined;
  if (g.past) s.notes.push(`bow past brace (beta < 0): cam and tip angles from the ${dry && !(t <= meta.launchEnd_s) ? "solved past-brace poses" : "sim's extrapolation in beta"}; limb shape${dry ? "" : ", string tangent point"} and limb stress held at brace; the cable's end is the tangent to its disc at the cam's place`);
  if (dry && r.Tp_N <= 0) s.notes.push("the string is slack here (no tension): drawn straight, a drawing and not a result");
  if (meta.blend) s.notes.push(meta.blend);
  return s;
}
