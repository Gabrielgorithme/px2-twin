// TOY-SHOT (Play mode, Gabriel 12-14): past the break the shot fires, replayed from the shot sim's own run for the
// loaded bolt; ring-down; everything comes to rest. No DOM, no three.js: mode.js owns the strip, the bolt mesh and
// the HUD element and asks this controller what to show.
//
// - Packs (toy pack part=shot, TOY-SHOT-REF): one per (bolt, EA), fetched when the bolt is loaded (the dry fire's when
//   Play starts and when the EA changes), never at the break, kept for the page's life. A whole-grain bolt the
//   server's background grid has not baked shows `computing` while the server bakes it. Nothing is interpolated
//   between bolt weights: a pack is the run of exactly its bolt.
// - Clock: from the break to the end of the ring-down, toy time t advances by the wall time x the chosen slow motion
//   (default 1/400), as the timeline's shot clock does (shot.js clock()). PLAY-RING-SETTLE (Gabriel 12-21, "play the end
//   of shot wobble for longer until it all settles, like the timeline does"): before, the ring-down was sped up to 1/20
//   (TOY_PLAN D2), so the same 120 ms of wobble lasted 5 s instead of the timeline's 48 s.
//   PLAY-SHOT-START (Gabriel 12-21, "shooting only affects the trigger mechanism and not string"): a slow frame's whole
//   time counts, up to FRAME_MAX_S. Cut to 0.1 s as the lever's clock is, a page drawing one frame a second moved the
//   shot 0.25 ms per frame: the string stood still for tens of seconds.
// - A break without its pack waits (phase `wait`): the string stays on the nut and mode.js holds the nut and sear, so
//   all start together when the pack comes. A failed fetch is asked again (TRIES), at the break too. No pack after
//   that (`failed`) or after WAIT_MAX_S (`late`): the wait ends, nothing was fired.
// - Seams, all display blends of the drawn geometry, marked: release (draw_force's latched state against the shot's
//   start, blended inside the sim's own slack interval, release to `taut`); end of the run -> rest (bolt: the end of
//   the ring-down to the rest state; dry fire the same, DRYFIRE-RING: its run goes on past brace to the settle test).

import { shotTables, replay, bowAt } from "./replay.js";
import { drawnGeo, blendGeo, setShotSample, jawWeight, BASIS } from "./shot_live.js";
import { replayTables, replayAt } from "./trigger.js";

export const SETTLE_WALL_S = 0.8; // wall time of the display blend to rest at the end of a run
export const FRAME_MAX_S = 2; // the most wall time one frame adds to the shot's clock (a long freeze must not skip the launch)
export const FIRST_FRAME_S = 0.1; // and the frame a run starts in: most of it was before the start
export const WAIT_MAX_S = 60; // wall time a break waits for its run
export const TRIES = 3; // fetches of a pack before it counts as failed
export const RETRY_S = [1, 3]; // the pause before the second and the third
export const SETTLE_S = 0.5; // PLAY-EDGES: a changed weight or EA is asked for this long after the last change
export const BLOCKED = "carriage in the string path, no model";

export const smoothstep = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
export const label = (gr) => (gr === null ? "dry" : `${Math.round(gr)}gr`);
export const keyOf = (gr, ea) => `${label(gr)}@${ea}`;

// the drawn geometry of a contract sample (the latched state, the rest state) in drawnGeo's fields
export function sampleGeo(q) {
  const sp = q.shapes.string_primary_left.points_B, cb = q.shapes.cable_secondary_left.points_B;
  const limbKey = Object.keys(q.shapes).find((k) => /^limb_left_/.test(k));
  const x = q.scalars?.string_x_B?.value ?? sp[0][0];
  return {
    nock_x: x, bolt_x: x, cam_phi: q.poses.cam_left.angle_deg, ax: q.poses.cam_left.origin_B[0], ay: q.poses.cam_left.origin_B[1],
    tip: q.poses.limb_tip_left.angle_deg, tx: q.poses.limb_tip_left.origin_B[0], ty: q.poses.limb_tip_left.origin_B[1],
    limb: q.shapes[limbKey].points_B.map((p) => [p[0], p[1]]), ptan: sp[sp.length - 1].slice(0, 2), stan: cb[cb.length - 1].slice(0, 2), spull: cb[cb.length - 1].slice(0, 2), past: false,
  };
}

// The build's constants of the drawn shot, from the timeline's own first shot sample (t = 0: the nock at the latched
// string x; its z, the nock kink, the track z levels and the cable post are what cycle_adapters draws the shot with)
export function shotConstants(payload, limbs) {
  const shot = (payload.samples || []).filter((s) => (s.phase === "launch" || s.phase === "after_shot") && typeof s.scalars?.time_s?.value === "number")
    .sort((a, b) => a.scalars.time_s.value - b.scalars.time_s.value), q = shot[0];
  if (!q) return null;
  // the sim's own line (nock centre, nock kink, cam) is drawn once the nut's jaws let the string go (STRING-JAW): the kink from there
  const line = shot.map((s) => s.shapes.string_primary_left.points_B).find((p) => p.length === 3);
  if (!line) return null;
  const sp = q.shapes.string_primary_left.points_B, cb = q.shapes.cable_secondary_left.points_B;
  return {
    t0_s: q.scalars.time_s.value, xLatched: sp[0][0], zNock: sp[0][2], kinkY: line[1][1], zPrimary: line[2][2],
    zCable: cb[0][2], post: [cb[0][0], cb[0][1]], zAxle: q.poses.cam_left.origin_B[2], limbs,
    src: "the timeline's first shot sample (cycle_adapters: nock_B at t = 0 = shot_dynamics' latched string x; z levels, kink, cable post)",
  };
}

// STRING-JAW: what the nut's jaws do to the drawn string, from the pack's own release (nut and string travel, the horn's table)
export function jawsOf(release) {
  if (!release?.horn_x_mm) return null;
  const R = replayTables(release), H = release.horn_x_mm, n = H.length;
  const horn = (a) => {
    if (a <= H[0][0]) return H[0][1];
    if (a >= H[n - 1][0]) return H[n - 1][1];
    let i = 0;
    while (H[i + 1][0] <= a) i++;
    return H[i][1] + ((H[i + 1][1] - H[i][1]) * (a - H[i][0])) / (H[i + 1][0] - H[i][0]);
  };
  const clear = replayAt(R, release.events.string_clear_ms).string_x - R.sx[0]; // string travel where the nut lets it go
  return (nockX, xLatched, t) => {
    const k = jawWeight(nockX - xLatched, clear);
    return k > 0 ? { k, x: Math.min(nockX, xLatched + horn(replayAt(R, t * 1e3).nut_open)) } : null;
  };
}

// One pack, prepared: the replay tables, the run's events, the build constants with x at brace for this run
export function preparePack(pack, C) {
  const R = shotTables(pack);
  const ev = Object.fromEntries(pack.events.map((e) => [e.name, e]));
  const s0 = pack.series.columns.s_mm.values[0];
  const b0 = bowAt(pack, 0);
  const L = b0.limb_xy_B, tx = L[L.length - 1][0], ty = L[L.length - 1][1];
  const a = (-b0.tip_deg * Math.PI) / 180, dx = b0.axle_x_B - tx, dy = b0.axle_y_B - ty;
  // the tip assembly's offset from the axle in the tip's frame, at brace (where the limb's last point is the tip)
  const tipOffset = [dx * Math.cos(a) - dy * Math.sin(a), dx * Math.sin(a) + dy * Math.cos(a)];
  const cableBrace = { axle: [b0.axle_x_B, b0.axle_y_B], t: b0.secondary_tangent_xy_B }; // STRING-RUB
  const G = { ...C, xBrace: C.xLatched + s0, tipOffset, cableBrace };
  const xFront = G.xBrace - pack.series.columns.s_mm.values.reduce((m, v) => Math.min(m, v), Infinity); // the string's farthest forward x
  const dry = pack.manifest.mode !== "bolt";
  const row = pack.headline.row;
  return {
    pack, R, ev, G, xFront, jaws: jawsOf(pack.release), dry, row, bolt: dry ? null : pack.manifest.bolt_gr, ea: pack.manifest.ea_kN,
    tTaut_s: (ev.taut?.t_ms ?? row.t_first_taut_ms ?? 0) * 1e-3, endBal03_ms: ev.end_bal03?.t_ms ?? row.t_end_ms, tEnd_s: R.t1,
    src: `toy pack part=shot ${dry ? "dry fire" : `${pack.manifest.bolt_gr} gr`}, EA ${pack.manifest.ea_kN} kN (shot_dynamics ${pack.manifest.sim_versions?.shot_dynamics || ""} + ringdown)`,
  };
}

// The HUD's rows (hud.js HUD_ROWS keys and layout) for the shot at the replay record r, time t (s)
// dryPeak: hud.js's own (mode.js hands it over: this file imports only its neighbours)
export function shotHudData(P, r, b, t, dryPeak) {
  const row = P.row;
  const pv = { provenance: "simulated", basis: BASIS };
  const fmt = (v) => (Math.abs(v) >= 100 ? v.toFixed(1) : Math.abs(v) >= 10 ? v.toFixed(2) : v.toFixed(3));
  const now = (value, unit, what, shown = value, shownUnit = unit) => ({ value, unit, ...pv, source: `${P.src}: ${what}`, from: `replay ${what}`, shown, shownUnit, text: `${fmt(shown)}${shownUnit && shownUnit !== "-" ? ` ${shownUnit}` : ""}` });
  const per = (name, unit, at = null, shown, shownUnit) => {
    const v = name === "E_shot_J" ? P.pack.headline.E_shot_J : row[name];
    if (typeof v !== "number") return { absent: `no ${name} in the pack's headline` };
    const o = now(v, unit, `headline ${name} (the sim's own ShotRow, copied)`, shown ?? v, shownUnit ?? unit);
    o.from = `pack headline.row.${name}`;
    if (at && typeof row[at] === "number") {
      o.at = { value: row[at], unit: "ms", from: `pack headline.row.${at}` };
      o.atText = `${fmt(row[at])} ms`;
    }
    return o;
  };
  // TWIN-HONEST: as hud.js: a dry fire's peaks are the run's first stop, the bolt's best estimate stands beside the upper one
  const top = (name, at, k) => {
    const o = per(name, "N", at);
    if (!P.dry) return { peak: o, peakTag: "peak" };
    const d = dryPeak(o, P.pack.headline.ring_summary, k);
    return { peak: d.o, peakTag: d.tag };
  };
  const best = (name, unit) => {
    const e = P.pack.headline.best_estimate;
    if (!e || typeof e[name] !== "number") return { absent: P.dry ? "no bolt in a dry fire" : "no best estimate for this bolt and cord (solved from 154 to 400 gr, at the cord stiffnesses offered)" };
    const o = now(e[name], unit, `headline best_estimate.${name}`);
    return { ...o, provenance: e.provenance, basis: "derived", source: `${e.method}. Axle: ${e.axle}. ${e.source}`, range: [e[`${name}_low`], e[`${name}_high`]], rangeText: `${fmt(e[`${name}_low`])} to ${fmt(e[`${name}_high`])}` };
  };
  const absent = { absent: "not a quantity of the shot (Play: the string is off the nut)" };
  const rows = {
    draw_force: { label: "Draw force (string on hooks)", now: absent, peak: null, peakTag: null },
    hand_force: { label: "Hand force (lever)", now: absent, peak: null, peakTag: null },
    stored_energy: { label: "Stored energy (bow above brace)", now: now(r.bow_PE_J, "J", "bow_PE_J"), peak: null, peakTag: null },
    shot_energy: { label: "Shot energy E_shot (nut-held)", now: null, peak: per("E_shot_J", "J"), peakTag: null },
    time: { label: "Time since release", now: now(t, "s", "time since release", t * 1e3, "ms"), peak: null, peakTag: null },
    bolt_speed: P.dry
      ? { label: "Nock speed (dry fire, no bolt)", now: now(r.v_nock_mps, "m/s", "v_nock_mps"), peak: per("v_bolt_mps", "m/s", "t_exit_ms"), peakTag: "at the brace crossing" }
      : { label: "Bolt speed", now: now(r.v_bolt_mps, "m/s", "v_bolt_mps"), peak: per("v_bolt_mps", "m/s", "t_exit_ms"), peakTag: "at exit" },
    best_speed: { label: "Bolt speed, best estimate", now: null, peak: best("v_bolt_mps", "m/s"), peakTag: "at exit" },
    kinetic_energy: { label: "Bolt kinetic energy", now: null, peak: per("KE_bolt_J", "J"), peakTag: "at exit" },
    best_energy: { label: "Bolt energy, best estimate", now: null, peak: best("KE_bolt_J", "J"), peakTag: "at exit" },
    efficiency: { label: "Efficiency", now: null, peak: per("efficiency", "-", null, row.efficiency * 100, "%"), peakTag: "per shot" },
    Tp: { label: "Tp, string tension per half", now: now(r.Tp_N, "N", "Tp_N"), ...top("Tp_peak_N", "Tp_peak_t_ms", "Tp") },
    Ts: { label: "Ts, cable tension per half", now: now(r.Ts_N, "N", "Ts_N"), ...top("Ts_peak_N", "Ts_peak_t_ms", "Ts") },
    axle: { label: "Axle load (cam on pin, left)", now: now(r.pin_N, "N", "pin_N"), ...top("axle_peak_N", "axle_peak_t_ms", "pin") },
    tip: { label: "Tip load (on the limbs, left)", now: now(r.clamp_N, "N", "clamp_N"), ...top("clamp_peak_N", "clamp_peak_t_ms", "clamp") },
    strain: { label: "Limb strain", now: now(b.limb_strain_pct, "%", b.past_brace_held ? "limb_strain_pct (brace value, held past brace)" : "limb_strain_pct"), peak: null, peakTag: null },
    axles: { label: "Cam axle to cam axle", now: now(2 * Math.abs(b.axle_y_B), "mm", "2 x |axle_y_B| (the right side is the mirror)"), peak: null, peakTag: null },
  };
  return { dry: P.dry, rows, play: true, t_s: t };
}

// The shot controller. fetchPack(gr, ea) -> Promise<pack JSON> (with .cache: the server's hit | baked).
export class ShotPlay {
  // findConstants() -> Promise<shotConstants() | null>, asked while C is null; sleep(ms) -> Promise (the retries' pause)
  constructor({ constants, latched, rest, fetchPack, slow0, findConstants = null, sleep = () => Promise.resolve() }) {
    this.C = constants; // shotConstants() (null: the timeline had no shot when Play opened: findConstants, at the next fetch)
    this.findConstants = findConstants;
    this.sleep = sleep;
    this.failed = new Map(); // key -> why its last fetch failed (asked again at the break or when the bolt is loaded)
    this.latchedGeo = latched ? sampleGeo(latched) : null;
    this.restGeo = rest ? sampleGeo(rest) : null;
    this.fetchPack = fetchPack;
    this.packs = new Map(); // key -> preparePack()
    this.fetching = new Map(); // key -> { promise, computing, dry, grid, sent, due, go(), drop() }: asked, or waiting to be
    this.log = []; // { key, computing, cache, error } per fetch (tests)
    this.grid = null; // { ea, bolts: [labels] }: the server's background grid for its EA
    this.loaded = null; // { gr, ea, key }: the bolt on the rail
    this.run = null; // { key, phase: wait | run | settle | blocked | failed | late, t, w, dry, wait_s }
    this.slow0 = slow0;
    this.rec = {};
    this.lastSeam = null;
  }

  onGrid(gr, ea) {
    return !!this.grid && this.grid.ea === ea && this.grid.bolts.includes(label(gr));
  }

  // PLAY-EDGES: the server computes one bolt at a time (10-50 s each), so weights passed over must not queue there before
  // the last one. One request at a time is out for the bolts and one for the dry fires; behind it only the latest waits,
  // the ones between are dropped unasked. A run of the server's own grid (it bakes it anyway, and mostly has it) goes at
  // once, and so does the one a break needs (start()).
  dropWaiting(dry = null, keep = null) {
    for (const [k, f] of [...this.fetching]) {
      if (f.sent || k === keep || k === this.run?.key || (dry !== null && f.dry !== dry)) continue;
      this.fetching.delete(k);
      f.drop();
    }
  }

  sendDue() {
    for (const f of [...this.fetching.values()]) {
      if (f.sent || !f.due) continue;
      if (f.grid || ![...this.fetching.values()].some((o) => o.sent && !o.grid && o.dry === f.dry)) f.go();
    }
  }

  // fetch a pack once (kept); returns the promise or null when already here. settle: wait SETTLE_S for a later change
  want(gr, ea, settle = false) {
    const key = keyOf(gr, ea);
    this.dropWaiting(gr === null, key);
    if (this.packs.has(key)) return null;
    if (this.fetching.has(key)) return this.fetching.get(key).promise;
    // computing: the server bakes it (not on its background grid); null while the grid is not known yet (no pack here)
    const rec = { key, computing: this.grid ? !this.onGrid(gr, ea) : null, cache: null, error: null };
    this.failed.delete(key);
    const once = async () => {
      const pack = await this.fetchPack(gr, ea);
      rec.cache = pack.cache || null;
      if (rec.computing === null) rec.computing = rec.cache === "baked";
      if (pack.manifest?.grid?.bolts && pack.manifest.grid.ea_kN !== undefined) this.grid = { ea: pack.manifest.grid.ea_kN, bolts: pack.manifest.grid.bolts };
      if (Math.abs(pack.manifest.ea_kN - ea) > 1e-9 || (gr === null ? pack.manifest.mode === "bolt" : pack.manifest.bolt_gr !== gr)) throw new Error(`pack ${pack.manifest.bolt_gr} gr / EA ${pack.manifest.ea_kN} is not the one asked for (${label(gr)}, ${ea})`);
      if (!this.C && this.findConstants) this.C = await this.findConstants();
      if (!this.C) throw new Error("the build's timeline has no shot to place the string with");
      this.packs.set(key, preparePack(pack, this.C));
    };
    const all = async () => {
      for (let k = 0; ; k++) {
        rec.tries = k + 1;
        try {
          await once();
          rec.error = null;
          return;
        } catch (e) {
          rec.error = String(e.message || e);
          if (e.final || k + 1 >= TRIES) break; // final: the server refuses this request, asking again changes nothing
        }
        await this.sleep(RETRY_S[k] * 1e3);
      }
      this.failed.set(key, rec.error);
    };
    const f = { computing: rec.computing, dry: gr === null, sent: false, due: !settle };
    Object.defineProperty(f, "grid", { get: () => this.onGrid(gr, ea) }); // known once the first pack is here
    f.promise = new Promise((done) => {
      f.drop = done;
      f.go = () => {
        f.sent = true;
        this.log.push(rec);
        all().finally(() => {
          if (this.fetching.get(key) === f) this.fetching.delete(key);
          if (this.onArrive) this.onArrive(key);
          this.sendDue();
          done();
        });
      };
    });
    this.fetching.set(key, f);
    if (settle) this.sleep(SETTLE_S * 1e3).then(() => {
      f.due = true;
      this.sendDue();
    });
    else this.sendDue();
    return f.promise;
  }

  computing(key) {
    const f = this.fetching.get(key);
    return !!f && f.computing;
  }

  load(gr, ea, settle = false) {
    this.loaded = { gr, ea, key: keyOf(gr, ea) };
    return this.want(gr, ea, settle);
  }

  unload() {
    this.loaded = null;
  }

  // the break: the shot of the loaded bolt (or the dry fire), or blocked (carriage in the string's path: no model). A
  // pack that is not here is asked for (again, after a failed fetch) and waited for
  start(blocked, ea) {
    if (blocked) {
      this.run = { key: null, phase: "blocked", t: 0, w: 0, dry: !this.loaded };
      return this.run;
    }
    const key = this.loaded ? this.loaded.key : keyOf(null, ea);
    this.want(this.loaded ? this.loaded.gr : null, this.loaded ? this.loaded.ea : ea);
    const f = this.fetching.get(key);
    if (f && !f.sent) f.go(); // the string waits for this one
    this.run = { key, phase: this.packs.has(key) ? "run" : "wait", t: 0, w: 0, dry: !this.loaded, bolt: this.loaded ? this.loaded.gr : null, wait_s: 0, begun: false };
    return this.run;
  }

  pack() {
    return this.run && this.run.key ? this.packs.get(this.run.key) || null : null;
  }

  factor() {
    return this.slow0; // one factor from the break to the end of the ring-down
  }

  // the string is off the nut: the run plays (not while it waits for its pack)
  released() {
    return !!this.run && (this.run.phase === "run" || this.run.phase === "settle");
  }

  // advance the clock by a frame of wall time dt (s, whole: cut here); returns "done" when the settle to rest has
  // finished, "failed" or "late" when the wait for the pack is over without it
  frame(dt) {
    const r = this.run;
    if (!r) return null;
    if (r.phase === "wait") {
      if (this.packs.has(r.key)) r.phase = "run";
      else {
        r.wait_s += dt;
        if (!this.fetching.has(r.key)) {
          r.phase = "failed";
          r.why = this.failed.get(r.key) || "no answer";
        } else if (r.wait_s >= WAIT_MAX_S) r.phase = "late";
        return r.phase;
      }
    }
    dt = Math.min(r.begun ? FRAME_MAX_S : FIRST_FRAME_S, Math.max(0, dt));
    r.begun = true;
    const P = this.pack();
    if (r.phase === "run") {
      r.t += dt * this.factor();
      if (r.t >= P.tEnd_s) {
        r.t = P.tEnd_s;
        r.phase = "settle";
        r.w = 0;
      }
    } else if (r.phase === "settle") {
      r.w = Math.min(1, r.w + dt / SETTLE_WALL_S);
      if (r.w >= 1) return "done";
    }
    return r.phase;
  }

  // the drawn state at the run's time into the live sample; returns { r, b, g, blend } or null
  write(live) {
    const run = this.run;
    const P = this.pack();
    if (!run || !P || (run.phase !== "run" && run.phase !== "settle")) return null;
    const t = run.t;
    const r = replay(P.R, t, this.rec);
    const b = bowAt(P.pack, r.beta_mm, t);
    const g0 = drawnGeo(r, b, P.G);
    let g = g0, blend = null;
    if (run.phase === "run" && t < P.tTaut_s && this.latchedGeo) {
      const w = smoothstep(P.tTaut_s > 0 ? t / P.tTaut_s : 1);
      g = blendGeo(this.latchedGeo, g0, w);
      blend = { kind: "seam", w, text: `display blend ${w.toFixed(3)} (release seam: draw_force's latched state -> the shot's start, inside the sim's slack interval 0-${(P.tTaut_s * 1e3).toFixed(3)} ms; the numbers are the replay's)` };
    } else if (run.phase === "settle" && this.restGeo) {
      const w = smoothstep(run.w);
      g = blendGeo(g0, this.restGeo, w);
      blend = { kind: P.dry ? "dry_settle" : "settle", w, text: P.dry ? `display blend to rest ${w.toFixed(3)}: the dry fire's run ends (${(P.tEnd_s * 1e3).toFixed(1)} ms) -> the rest state (not a sim; hits on parts not modelled)` : `display blend to rest ${w.toFixed(3)}: the ring-down's end (${(P.tEnd_s * 1e3).toFixed(1)} ms) -> the rest state (not a sim)` };
    }
    g.jaw = run.phase === "run" && P.jaws ? P.jaws(g.nock_x, P.G.xLatched, t) : null;
    setShotSample(live, t, r, b, g, P.G, { src: P.src, bolt: P.dry ? null : P.bolt, blend: blend?.text, launchEnd_s: P.pack.bow_launch?.until_s });
    this.last = { t, r, b, g, g0, blend };
    return this.last;
  }

  // the release seam of a pack: the latched state's drawn geometry against the shot's start (t = 0)
  seam(P = this.pack()) {
    if (!P || !this.latchedGeo) return null;
    const r = replay(P.R, P.R.t0, {});
    const g = drawnGeo(r, bowAt(P.pack, r.beta_mm, P.R.t0), P.G);
    const L = this.latchedGeo;
    return { nock_mm: L.nock_x - g.nock_x, cam_deg: L.cam_phi - g.cam_phi, tip_deg: L.tip - g.tip, axle_mm: Math.hypot(L.ax - g.ax, L.ay - g.ay), slack_ms: P.tTaut_s * 1e3 };
  }

  end() {
    this.run = null;
    this.last = null;
  }
}
