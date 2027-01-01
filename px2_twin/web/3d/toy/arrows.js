// PLAY-LOAD-FORCES (Play mode): the timeline's main force arrows in Play. No DOM, no three.js.
//
// What is drawn: the string and cable tension on each cam, the string on the hooks and on the nut, the nut-sear and
// sear-trigger contact normals; same ids, bodies, application points and senses as the timeline's
// (cycle_adapters.py), in the reader's frame format (cycle.js v1Frame). The viewer adds them to the drawn frame
// (viewer.js applyLive), under the timeline's one arrow switch and its families. They are kept beside the live sample,
// not in its `forces`: that list is the hand and the finger, and the 2D windows and the FE loads read it.
//
// Where a value comes from, per holder of the string:
//   brace      the timeline's rest sample
//   hooks      the live sample's own scalars, i.e. the toy pack's hooks table (TOY_DECISIONS D4: solved with the string on
//              the hooks; the timeline draws its cocking stroke with the nut-seat curve, 1 to 5 % lower: TOY-ACC E1)
//   hooks+nut  the hand-over's shares (STR-HAND) and its bow
//   nut        the timeline's latched sample; the two contacts from the timeline's own samples, on the carriage's x while
//              it leaves the nut and on the trigger angle while the trigger is pulled
//   shot       the replayed run's Tp and Ts, along the directions its loads use
// The direction of a tension is the leg of the drawn shape; its point is the drawn tangent point,
// but the cable's in the shot is the sim's own (live.cablePull): past brace the drawn end follows the cam, the force stays (STRING-RUB).

const CONTACTS = ["nut_sear", "sear_trigger"];
const TENSION = /^(string|cable)_tension_(left|right)$/;
const PV = { prov: "simulated", basis: "derived" };

const frameForce = (f) => ({ key: f.id, on: f.on, N: f.value_N, sim: f.source, prov: f.provenance, basis: f.basis, note: f.note || "", at_B: f.point_B, dir_B: f.direction_B });
const frameContact = (c) => ({ key: c.id, on: c.normal_on, at_B: c.point_B, normal_B: c.normal_B, N: c.normal_force_N, sim: c.source, prov: c.provenance, basis: c.basis, evaluated: c.evaluated });
const own = (s, keep) => (s?.forces || []).filter((f) => keep(f.id) && f.point_B && f.direction_B).map(frameForce);

// the samples' two contacts as a table on x (rows with both contacts evaluated and loaded), x rising
export function contactTable(samples, xOf) {
  const rows = [];
  for (const s of samples) {
    const c = CONTACTS.map((id) => (s.contacts || []).find((q) => q.id === id && q.active && q.evaluated && q.point_B && q.normal_B && q.normal_force_N > 0));
    if (c.every(Boolean)) rows.push({ x: xOf(s), c: c.map(frameContact) });
  }
  return rows.sort((a, b) => a.x - b.x).filter((r, i, a) => i === 0 || r.x > a[i - 1].x);
}

// the table at x, linear between its rows, its end rows held outside
export function contactsAt(rows, x) {
  if (!rows.length) return [];
  let i = 0;
  while (i + 2 < rows.length && x >= rows[i + 1].x) i++;
  const a = rows[i], b = rows[Math.min(i + 1, rows.length - 1)];
  const w = b.x > a.x ? Math.min(1, Math.max(0, (x - a.x) / (b.x - a.x))) : 0;
  const mix = (p, q) => p.map((v, k) => v + w * (q[k] - v));
  return a.c.map((p, k) => ({ ...p, at_B: mix(p.at_B, b.c[k].at_B), normal_B: mix(p.normal_B, b.c[k].normal_B), N: p.N + w * (b.c[k].N - p.N) }));
}

function unit(a, b) {
  const x = b[0] - a[0], y = b[1] - a[1], n = Math.hypot(x, y) || 1;
  return [x / n, y / n, 0];
}

export class LiveArrows {
  // samples: the build's timeline; rest and latched: its rest sample and its last stow sample (the latched state)
  constructor({ samples, rest, latched }) {
    this.rest = own(rest, (id) => TENSION.test(id));
    this.latched = own(latched, (id) => TENSION.test(id) || id === "string_on_nut");
    this.still = contactTable(latched ? [latched] : [], () => 0);
    this.away = contactTable(samples.filter((s) => s.phase === "latch" && s.string_holder === "nut"), (s) => s.poses.carriage.origin_B[0]);
    this.pull = contactTable([...(latched ? [latched] : []), ...samples.filter((s) => s.phase === "trigger_pull")], (s) => -s.poses.trigger.angle_deg);
    this.out = { forces: [], contacts: [] };
  }

  // The four tensions on the drawn shapes. dirs: { p: [x, y], s: [x, y] } of the left side, or null: along the leg;
  // cableAt: the cable's point on the left side, or null: the leg's end
  tensions(shapes, Tp, Ts, src, dirs = null, cableAt = null) {
    const F = this.out.forces;
    for (const [what, N, id, d] of [["string_tension", Tp, "string_primary", dirs?.p], ["cable_tension", Ts, "cable_secondary", dirs?.s]]) {
      for (const side of ["left", "right"]) {
        const pts = shapes[`${id}_${side}`]?.points_B;
        if (!pts || !(N > 0)) continue;
        const left = side === "left";
        const at = cableAt && id === "cable_secondary" ? [cableAt[0], left ? cableAt[1] : -cableAt[1], cableAt[2]] : pts[pts.length - 1];
        F.push({ key: `${what}_${side}`, on: `cam_${side}`, N, sim: left ? src : `${src} (mirrored: left/right symmetry assumed)`,
          prov: left ? "simulated" : "assumed", basis: left ? "derived" : "mirrored",
          note: `${what === "string_tension" ? "primary half" : "secondary cable"} on the cam at its tangent point, per side, plan view`,
          at_B: at, dir_B: d ? [d[0], left ? d[1] : -d[1], 0] : unit(at, pts[pts.length - 2]) });
      }
    }
  }

  // st: { holder, phi, latched (the sear holds the nut), carriage_x, shot: { r, b, dry, src, settle } | null }
  set(live, st) {
    const o = this.out, s = live.sample, sc = s.scalars;
    o.forces = [];
    o.contacts = [];
    live.payload.arrows = o;
    if (st.shot) {
      const { r, b, dry, src, settle } = st.shot;
      // u_primary points from the nock to the cam: the string pulls the cam the other way; u_secondary from the cam to the
      // post. A dry fire's settle is a drawing between two states, with no force of its own
      if (!(dry && settle)) this.tensions(s.shapes, r.Tp_N, r.Ts_N, src, { p: dry ? null : [-b.u_primary_x, -b.u_primary_y], s: [b.u_secondary_x, b.u_secondary_y] }, live.cablePull);
      return o;
    }
    if (st.holder === "brace") o.forces = this.rest;
    else if (st.holder === "nut") {
      o.forces = this.latched;
      if (st.latched) {
        const T = st.phi > 0 ? this.pull : this.away;
        const near = st.phi > 0 || (T.length && st.carriage_x <= T[T.length - 1].x);
        o.contacts = near ? contactsAt(T, st.phi > 0 ? st.phi : st.carriage_x) : contactsAt(this.still, 0);
        if (st.phi > 0) for (const c of o.contacts) c.sim = `${c.sim} (the timeline's trigger pull at this trigger angle; Play's finger model, statics_flat, gives a lower one)`;
      }
    } else {
      const both = st.holder === "hooks+nut", at = s.shapes.string_primary_left?.points_B[0];
      const src = both ? "toy pack part=latch (STR-HAND hand-over split)" : sc.string_on_nut_N?.value > 0 ? sc.string_on_nut_N.source : live.bowSrc;
      this.tensions(s.shapes, sc.Tp_N?.value, sc.Ts_N?.value, live.bowSrc);
      // TWINCODE-2: letting the bow down, holder "hooks", the nut takes a share too (toy pack part=decock)
      const Fn = sc.string_on_nut_N?.value ?? 0, shared = both || Fn > 0;
      const Fc = shared ? sc.string_on_carriage_N?.value : sc.string_force_N?.value;
      const put = (key, on, N) => N > 0 && at && o.forces.push({ key, on, N, sim: src, ...PV, note: "at the centre of the drawn string", at_B: at, dir_B: [1, 0, 0] });
      put("string_on_hooks", "carriage", Fc);
      if (shared) put("string_on_nut", "nut", Fn);
    }
    return o;
  }
}
