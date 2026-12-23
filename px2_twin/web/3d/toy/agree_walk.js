// TOY-ACC (Gabriel 12-14, "preserving physical and scientific accuracy"): Play walked through the whole cycle, parked at
// the state of every timeline sample it can reach, and every scalar, pose and force the two samples share read side by
// side. Loaded only by the agreement test (test_toy_accuracy.py) through import() in a Play page; nothing in Play or in
// the default page imports it. It compares nothing itself: it returns both values per key, the test judges them.
//
// How each timeline sample is reached (the state, the holder and the model are Play's own; only the hand is scripted):
// - string at brace (rest, unstow): the lever teleported to the sample's angle, held (no load: no hand force exists);
// - draw and latch closing (the lever going back): pulled there by the virtual hand, approaching from below in small
//   ramps until the settled angle is within 1e-4 deg of the sample's: the lever then sits at the pulling edge of its
//   friction band, the sense the timeline's carriage_statics solved;
// - pull-away and stow (the lever coming forward): held back by the hand from above, same rule (returning sense);
// - trigger pull: the cocked bow, the trigger pulled by the virtual finger to the sample's angle (pulling sense);
// - shot and ring-down: the same bolt and EA as the timeline, fired by the trigger, the replay drawn at the sample's
//   shot time (PX2V.toy.shotAt), to the end of the window the caller gives (20 ms).
// Not reached: the release segment (the instant of the break, before the shot's clock runs), and latch.ease_off after its
// first sample (the lever still on the rear stop with the slot friction part-way round: the walk parks at the edges of the
// friction band; the first sample is the pulling edge).

export function flat(s) {
  const o = {};
  for (const [k, v] of Object.entries(s.scalars || {})) if (v && typeof v.value === "number" && Number.isFinite(v.value)) o[`scalar.${k}`] = v.value;
  for (const [k, p] of Object.entries(s.poses || {})) {
    if (!p) continue;
    if (typeof p.angle_deg === "number") o[`pose.${k}.angle_deg`] = p.angle_deg;
    (p.origin_B || []).forEach((x, i) => {
      if (typeof x === "number") o[`pose.${k}.origin_B.${"xyz"[i]}`] = x;
    });
  }
  for (const f of s.forces || []) if (typeof f.value_N === "number") o[`force.${f.id}`] = f.value_N;
  for (const c of s.contacts || []) {
    if (typeof c.normal_force_N === "number") o[`contact.${c.id}.normal_N`] = c.normal_force_N;
    if (typeof c.friction_force_N === "number") o[`contact.${c.id}.friction_N`] = c.friction_force_N;
  }
  return o;
}

const units = (s) => {
  const u = {};
  for (const [k, v] of Object.entries(s.scalars || {})) if (v && typeof v.value === "number") u[`scalar.${k}`] = v.unit || "";
  return u;
};

function row(i, tl, play, extra) {
  const a = flat(tl), b = flat(play);
  const keys = Object.keys(a).filter((k) => k in b);
  const vals = {};
  for (const k of keys) vals[k] = [a[k], b[k]];
  return { i, phase: tl.phase, segment: tl.segment, holder: [tl.string_holder, play.string_holder], vals, units: { ...units(tl) }, ...extra };
}

// the lever pulled (sense +1) or held back (sense -1) by the hand to th (deg): ramps of the hand's target, settled
export function leverTo(t, th, sense, tol = 1e-4) {
  const x0 = () => t.state().parts.lever.x;
  if (!t.state().parts.lever.held) t.grab("lever", x0());
  let aim = t.state().parts.lever.target / (Math.PI / 180);
  if (!Number.isFinite(aim)) aim = x0();
  let it = 0;
  for (; it < 40; it++) {
    const x = x0();
    const err = th - x;
    if (Math.abs(err) <= tol) break;
    if (sense * err < 0) break; // past it: the sense would flip (the caller reports the angle reached)
    const to = aim + 0.98 * err;
    const n = 20;
    for (let k = 1; k <= n; k++) {
      t.target("lever", aim + ((to - aim) * k) / n);
      t.step(20);
    }
    aim = to;
    t.step(4000); // 0.2 s: the lever settles (sticks inside its friction band)
  }
  return { x: x0(), iters: it };
}

export function trigTo(t, phi, tol = 1e-4) {
  const x0 = () => t.trig().x;
  if (!t.trig().held) t.grab("trigger", x0());
  let aim = x0();
  let it = 0;
  for (; it < 40; it++) {
    const err = phi - x0();
    if (Math.abs(err) <= tol || err < 0) break;
    const to = aim + 0.98 * err;
    const n = 100; // 50 ms per ramp: slow enough that the trigger never coasts past a target near the break
    for (let k = 1; k <= n; k++) {
      t.target("trigger", aim + ((to - aim) * k) / n);
      t.tstep(50);
    }
    aim = to;
    t.tstep(20000); // 0.2 s at 10 us
    if (t.fired()) break;
  }
  return { x: x0(), iters: it };
}

// walk(): every reachable timeline sample of the page's own timeline (S.payload), in order. shotEnd_s: last shot time.
export async function walk({ shotEnd_s = 0.02, only = null } = {}) {
  const t = window.PX2V.toy;
  const S = window.PX2V.S;
  const tl = S.payload.samples;
  const out = { rows: [], skipped: [], bolt_gr: S.payload.shot?.bolt_gr ?? null, ea_kN: S.payload.shot?.ea_kN ?? null, dry: S.payload.shot?.mode === "dry_fire", peaks: {}, units: {} };
  // each shared quantity's scale over the whole timeline: largest |value|, smallest and largest value (the test's
  // T-state bound: 0.1 % of the peak for loads, of the excursion for poses)
  for (const s of tl) {
    const f = flat(s);
    Object.assign(out.units, units(s));
    for (const [k, v] of Object.entries(f)) {
      const q = out.peaks[k] || (out.peaks[k] = [0, Infinity, -Infinity]);
      q[0] = Math.max(q[0], Math.abs(v));
      q[1] = Math.min(q[1], v);
      q[2] = Math.max(q[2], v);
    }
  }
  t.pause(true);
  t.reset("rest");
  t.frame(0);
  const want = (s) => !only || only.includes(s.phase);
  // ------------------------------------------------ the lever: rest, unstow, draw, latch, stow (timeline order)
  const lever = tl.map((s, i) => [s, i]).filter(([s]) => ["return", "catch", "draw", "latch", "stow"].includes(s.phase));
  let prevTh = null;
  for (const [s, i] of lever) {
    if (s.segment === "ease_off" && s.coord_value > 0) {
      prevTh = -s.poses.lever.angle_deg;
      out.skipped.push({ i, why: "ease_off: friction part-way round, between the two edges the walk parks at" });
      continue;
    }
    const th = -s.poses.lever.angle_deg;
    const brace = s.string_holder === "brace";
    let reach;
    if (brace) {
      if (s.phase === "return") {
        t.reset("rest");
        t.frame(0);
      }
      t.pose(th);
      t.step(1);
      reach = { x: t.state().parts.lever.x, iters: 0, how: "teleport (unloaded)" };
    } else {
      // the sense the lever moves in between the samples: pulled back (draw, closing, onto the rear stop) or let forward
      const sense = prevTh === null || th > prevTh + 1e-9 ? 1 : th < prevTh - 1e-9 ? -1 : s.phase === "stow" || s.segment === "pull_away" ? -1 : 1;
      reach = { ...leverTo(t, th, sense), how: sense > 0 ? "pulled" : "held back" };
    }
    prevTh = th;
    if (!want(s)) continue;
    out.rows.push(row(i, s, t.sample(), { reach: { ...reach, th, latch: t.latch().latch, lholder: t.latch().holder, F: t.state().parts.lever.tau / t.P.grip_m } }));
  }
  // ------------------------------------------------ the trigger, on the cocked bow
  t.release("lever");
  t.reset("cocked");
  t.frame(0);
  const trig = tl.map((s, i) => [s, i]).filter(([s]) => s.phase === "trigger_pull");
  for (const [s, i] of trig) {
    const phi = -s.poses.trigger.angle_deg;
    const reach = trigTo(t, phi);
    if (t.fired()) {
      out.skipped.push({ i, why: "broke before the sample's angle", phi, reached: reach.x });
      break;
    }
    if (want(s)) out.rows.push(row(i, s, t.sample(), { reach: { ...reach, phi, F: t.trig().tau / t.TT.r_m } }));
  }
  for (const [s, i] of tl.map((s, i) => [s, i]).filter(([s]) => s.phase === "release")) out.skipped.push({ i, why: "release: the instant of the break, no time in it" });
  // ------------------------------------------------ the shot, same bolt and EA, to shotEnd_s
  t.release("trigger");
  t.reset("cocked");
  t.frame(0);
  const gr = out.bolt_gr;
  if (out.ea_kN !== null) t.setEa(out.ea_kN);
  if (gr !== null) {
    t.selectBolt(gr);
    t.loadBolt();
    const w = t.shotWait(t.shot().loaded.key);
    if (w) await w;
  }
  t.frame(1 / 60);
  t.grab("trigger");
  for (let k = 1; k <= 40 && !t.fired(); k++) t.frame(1 / 60, null, (4.2 * k) / 40);
  t.release("trigger");
  if (!t.fired()) throw new Error("agreement walk: the trigger did not break");
  for (let k = 0; k < 200 && t.shot().run?.phase === "wait"; k++) await new Promise((r) => setTimeout(r, 100));
  const shot = tl.map((s, i) => [s, i]).filter(([s]) => ["launch", "after_shot"].includes(s.phase) && typeof s.scalars?.time_s?.value === "number");
  for (const [s, i] of shot) {
    const ts = s.scalars.time_s.value;
    if (ts > shotEnd_s + 1e-12) {
      out.skipped.push({ i, why: `shot time ${ts} s past the ${shotEnd_s} s window`, ts });
      continue;
    }
    const p = t.shotAt(ts);
    if (!p) {
      out.skipped.push({ i, why: "no shot to draw", ts });
      continue;
    }
    if (want(s)) out.rows.push(row(i, s, p, { reach: { t_s: ts, blend: t.shot().last?.blend ?? null, bolt: t.shot().run?.bolt ?? null } }));
  }
  t.reset("rest");
  t.frame(0);
  return out;
}
