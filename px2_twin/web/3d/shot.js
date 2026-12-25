// Shot mode of the 3D twin (TWIN-9): the picked build loaded and shot in the viewer.
//
// - Controls: Load, Shoot, Load and shoot; slow-motion factor; bolt-mass slider (one API call when the
//   slider is released, "computing" meanwhile); dry-fire switch; string EA 75 / 300 / 1200 kN (assumed).
// - Two clocks on one timeline: the loading phases play at the display pace of playback.js and say
//   "not to time scale"; launch and after-shot play in the payload's physical time (time_s), slowed down
//   by the chosen factor. The u <-> time mapping below only places the cursor and the event marks; every
//   number shown (time since release included) is the nearest sample's payload value.
// - The bolt: drawn from the bolt sim's design data (GET /api/twin/run_info) for the nearest
//   designed bolt, placed at the payload's bolt pose, hidden where the payload has no bolt.
// No number here is computed from other numbers (TWIN-PLAN 3.2-1): see docs/handoffs/TWIN-9.md.

import * as THREE from "three";
import { loadTwinTimeline, fetchTwin, TWIN_RINGDOWN } from "./cycle.js";
import { provChip } from "./overlays.js";
import { shotPoint } from "./hud.js";
import { plainError } from "./polish.js";

export const REF_BOLTS_GR = [154, 190, 250, 400]; // DESIGN_LOCK section 2: 190, 250, about 400 gr side by side (Gabriel 12-17, BOLT-190); 154 kept as the regression row
export const EA_KN = [75, 300, 1200]; // BAL-04's string EA band (assumed); a build's run_info may add its own (STR-MODEL)
export const SLOWMO = [100, 200, 400, 1000, 2000]; // shown as 1/x
export const DEFAULT_SLOWMO = 400;
export const SHOT_PHASES = ["launch", "after_shot"];
const isShot = (ph) => SHOT_PHASES.includes(ph);
const $ = (id) => document.getElementById(id);
const esc = (t) => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

const BOLT_COLOUR = { "7075-T6": 0xc9ced6, "Ti-6Al-4V": 0x9aa0a8, "carbon steel": 0x6c7078 };
const FLETCH_COLOUR = 0xc8642a; // BOLT-VANES: printed PLA vanes and saddle (a correction under DESIGN_LOCK section 1)

export class ShotMode {
  // onPayload(payload): the viewer re-reads the timeline; onWait(text): progress while the build warms.
  constructor({ build, scene, onPayload, onWait = () => {}, draw = () => {} }) {
    this.build = build;
    this.scene = scene;
    this.onPayload = onPayload;
    this.onWait = onWait;
    this.draw = draw;
    this.req = { build, bolt_gr: 250, dry_fire: false, ea_kN: 300 };
    this.slowmo = DEFAULT_SLOWMO;
    this.payload = null;
    this.info = null;
    this.apiCalls = 0; // POST /api/twin/timeline calls made by this page (the self-test counts them)
    this.computing = false;
    this.queued = null;
    this.pending = null;
    this.T = [];
    this.bolt = null; // { group, design }
    this.boltVisible = false;
    this.look = "realistic";
  }

  // TWIN-CLEAN-UI: the realistic look is the only one; the bolt keeps its metal / PLA materials
  setLook() {
    this.look = "realistic";
  }

  // ---------------------------------------------------------------- data
  async loadInfo() {
    this.info = await fetchTwin(`/api/twin/run_info?build=${encodeURIComponent(this.build)}`, undefined, this.onWait);
    // STR-MODEL: a build on the sized strings answers at its own EA (222.5 kN, band 158.9-270.2) besides BAL-04's
    const ea = this.info?.ea_kN;
    if (ea && Array.isArray(ea.allowed) && ea.allowed.includes(ea.default)) {
      this.eaOptions = ea.allowed;
      this.req.ea_kN = ea.default;
    }
    return this.info;
  }

  async builds() {
    const r = await fetch("/api/twin/builds");
    return r.ok ? r.json() : null;
  }

  // One shot setting: one POST. While one is running, the latest change waits and runs next.
  request(change = {}) {
    Object.assign(this.req, change);
    if (this.pending) {
      this.queued = { ...this.req };
      return this.pending;
    }
    this.pending = this._run({ ...this.req });
    return this.pending;
  }

  async _run(req) {
    this.computing = true;
    this.renderStatus();
    let p;
    try {
      this.apiCalls++;
      // TWIN-RING: the shot's aftermath past BAL-03's end (after_shot.ring_down) is asked for with every setting
      p = await loadTwinTimeline({ build: req.build, bolt_gr: req.dry_fire ? null : req.bolt_gr, dry_fire: req.dry_fire, ea_kN: req.ea_kN, ringdown: TWIN_RINGDOWN }, (t) => this.onWait(t));
      this.payload = p;
      this.error = null;
      this.useTimes(p);
      this.onPayload(p);
    } catch (e) {
      this.error = String(e);
      console.error(e);
    } finally {
      this.computing = false;
      this.pending = null;
      this.renderStatus();
    }
    if (this.queued) {
      const q = this.queued;
      this.queued = null;
      if (JSON.stringify(q) !== JSON.stringify(req)) return this.request(q);
    }
    return p;
  }

  // Samples of the shot that carry a physical time, in timeline order.
  useTimes(p) {
    this.T = [];
    p.samples.forEach((s, i) => {
      const t = s.scalars?.time_s?.value;
      if (isShot(s.phase) && typeof t === "number") this.T.push({ i, u: s.u, t });
    });
    this.buildBolt();
  }

  // ---------------------------------------------------------------- time <-> u (cursor placement only)
  uOfTime(t) {
    const T = this.T;
    if (!T.length) return null;
    if (t <= T[0].t) return T[0].u;
    for (let k = 0; k + 1 < T.length; k++) if (t < T[k + 1].t) return T[k].u + ((t - T[k].t) / (T[k + 1].t - T[k].t)) * (T[k + 1].u - T[k].u);
    return T[T.length - 1].u;
  }

  timeOfU(u) {
    const T = this.T;
    if (!T.length || u < T[0].u || u > T[T.length - 1].u) return null;
    for (let k = 0; k + 1 < T.length; k++) if (u < T[k + 1].u) return T[k].t + ((u - T[k].u) / (T[k + 1].u - T[k].u)) * (T[k + 1].t - T[k].t);
    return T[T.length - 1].t;
  }

  // playback.js clock: inside the timed shot, dt seconds on the wall are dt / slowmo seconds of the shot.
  clock(u, dt) {
    const T = this.T;
    if (!T.length || u < T[0].u || u >= T[T.length - 1].u) return null; // display pace
    const t = this.timeOfU(u);
    const t2 = t + dt / this.slowmo;
    return t2 >= T[T.length - 1].t ? T[T.length - 1].u : this.uOfTime(t2);
  }

  nearestByTime(t, phases = SHOT_PHASES) {
    let best = null;
    for (const x of this.T) if (phases.includes(this.payload.samples[x.i].phase) && (!best || Math.abs(x.t - t) < Math.abs(best.t - t))) best = x;
    return best ? best.i : null;
  }

  // Samples for the screenshots: release (t = 0), mid-stroke (half the time to exit), exit, stop peak.
  shotSamples() {
    const pv = shotPoint(this.payload)?.values || {};
    const tExit = pv.t_exit_ms?.value;
    const tPeak = pv.Tp_peak_t_ms?.value;
    return {
      release: this.T.length ? this.T[0].i : null,
      mid_stroke: typeof tExit === "number" ? this.nearestByTime(tExit / 2e3, ["launch"]) : null,
      exit: typeof tExit === "number" ? this.nearestByTime(tExit / 1e3) : null,
      stop_peak: typeof tPeak === "number" ? this.nearestByTime(tPeak / 1e3) : null,
    };
  }

  ranges() {
    const S = this.payload.samples;
    const lastOf = (ph) => {
      for (let i = S.length - 1; i >= 0; i--) if (S[i].phase === ph) return S[i].u;
      return null;
    };
    const firstOf = (ph) => S.find((s) => s.phase === ph)?.u ?? null;
    return { load: [S[0].u, lastOf("stow")], shoot: [firstOf("trigger_pull"), S[S.length - 1].u], load_shoot: [S[0].u, S[S.length - 1].u] };
  }

  // ---------------------------------------------------------------- bolt
  // Nearest designed bolt (by target grains) to the bolt the shot ran; its outline from the design data.
  boltDesign(gr = this.payload?.shot?.bolt_gr) {
    const rows = this.info?.bolt?.rows || [];
    if (!rows.length || typeof gr !== "number") return null;
    let best = rows[0];
    for (const r of rows) if (Math.abs(r.target_gr - gr) < Math.abs(best.target_gr - gr)) best = r;
    return best;
  }

  buildBolt(gr) {
    const d = this.boltDesign(gr);
    if (this.bolt && this.bolt.design?.id === d?.id) return;
    if (this.bolt) {
      this.scene.remove(this.bolt.group);
      this.bolt.group.traverse((o) => o.geometry?.dispose());
      this.bolt = null;
      this.boltVisible = false;
    }
    if (!d) return;
    const B = this.info.bolt;
    const r = B.shaft.od_mm / 2;
    const tg = B.tang;
    const Lp = B.point.length_mm;
    const mat = new THREE.MeshStandardMaterial({ color: BOLT_COLOUR[d.material] ?? 0xaaaaaa, metalness: 0.6, roughness: 0.35 });
    const g = new THREE.Group();
    g.name = "bolt";
    // local frame: +X along the bolt from the nock's rear face (the payload's bolt origin), axis at y = z = 0
    let end;
    const TE = B.tang_end;
    if (TE?.positions?.length && TE?.indices?.length) {
      // BOLT-NOCK: the round rear end with the cross groove, the bolt sim's own mesh in this local frame, drawn as is
      const eg = new THREE.BufferGeometry();
      eg.setAttribute("position", new THREE.Float32BufferAttribute(TE.positions, 3));
      eg.setIndex(TE.indices);
      eg.computeVertexNormals();
      end = new THREE.Mesh(eg, new THREE.MeshStandardMaterial({ color: mat.color, metalness: 0.6, roughness: 0.35, side: THREE.DoubleSide }));
      end.name = "bolt_tang_end";
    } else {
      end = new THREE.Mesh(new THREE.CylinderGeometry(tg.plan_end_radius_mm, tg.plan_end_radius_mm, tg.height_mm, 20), mat);
      end.rotation.x = Math.PI / 2; // cylinder axis along z: the tang's round rear end in plan
      end.position.set(tg.plan_end_radius_mm, 0, 0);
    }
    const tang = new THREE.Mesh(new THREE.BoxGeometry(tg.length_mm - tg.plan_end_radius_mm, tg.thickness_mm, tg.height_mm), mat);
    tang.position.set((tg.length_mm + tg.plan_end_radius_mm) / 2, 0, 0);
    const shaftL = d.length_mm - tg.length_mm - Lp;
    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(r, r, shaftL, 24), mat);
    shaft.rotation.z = -Math.PI / 2; // cylinder axis along x
    shaft.position.set(tg.length_mm + shaftL / 2, 0, 0);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(r, Lp, 24), mat);
    tip.rotation.z = -Math.PI / 2;
    tip.position.set(d.length_mm - Lp / 2, 0, 0);
    const parts = [end, tang, shaft, tip];
    // BOLT-VANES: the printed fletch (saddle + three vanes), the bolt sim's own mesh in this local frame, drawn as is
    const F = B.fletch;
    if (F?.positions?.length && F?.indices?.length) {
      const fg = new THREE.BufferGeometry();
      fg.setAttribute("position", new THREE.Float32BufferAttribute(F.positions, 3));
      fg.setIndex(F.indices);
      fg.computeVertexNormals();
      const fm = new THREE.Mesh(fg, new THREE.MeshStandardMaterial({ color: FLETCH_COLOUR, metalness: 0.0, roughness: 0.7, side: THREE.DoubleSide }));
      fm.name = "bolt_fletch";
      parts.push(fm);
    }
    // FIX-TWIN11: the group carries the payload's bolt pose (the string centre, as the shot and smooth self-tests read
    // it); BOLT-NOCK's display offset (display_pose) is the inner group's matrix, so the meshes are drawn where 6ce335e9
    // drew them while the group stays on the payload pose (the cycle contract, BOLT-NOCK D3)
    const drawn = new THREE.Group();
    drawn.name = "bolt_drawn";
    drawn.matrixAutoUpdate = false;
    for (const m of parts) {
      m.userData.bolt = true;
      drawn.add(m);
    }
    g.add(drawn);
    g.matrixAutoUpdate = false;
    g.visible = false;
    this.scene.add(g);
    this.bolt = { group: g, drawn, design: d };
  }

  // Place the bolt at the sample's pose (drawing: blended between two samples of one segment).
  updateBolt(cur) {
    if (!this.bolt || !this.payload) {
      this.boltVisible = false; // no designed bolt for this answer (dry fire): nothing drawn
      return;
    }
    const P = this.payload.samples;
    const near = cur?.frame ? P[cur.frameIndex] : null;
    const pose = near?.poses?.bolt;
    const missing = (near?.missing || []).some((m) => m.item === "bolt");
    this.boltVisible = !!pose && !missing;
    this.bolt.group.visible = this.boltVisible;
    if (!this.boltVisible) return;
    let o = pose.origin_B;
    const bl = cur.blend;
    if (bl) {
      const pa = P[bl.a.idx].poses?.bolt;
      const pb = P[bl.b.idx].poses?.bolt;
      if (pb && !pa) { // BOLT-CARRIAGE: it goes on at the first sample that has it, not half a step before
        this.boltVisible = this.bolt.group.visible = false;
        return;
      }
      if (pa && pb) o = [0, 1, 2].map((k) => pa.origin_B[k] + (pb.origin_B[k] - pa.origin_B[k]) * bl.t);
    }
    this.placeBolt(o, pose);
  }

  // The bolt group at origin o (the string centre, the payload's bolt origin) with the pose's axis and angle; the drawn
  // meshes at BOLT-NOCK's display pose. TOY-SHOT: Play places the bolt through this too.
  placeBolt(o, pose) {
    const rot = new THREE.Matrix4().makeRotationAxis(new THREE.Vector3(...pose.axis_B).normalize(), THREE.MathUtils.degToRad(pose.angle_deg));
    const m = rot.clone().setPosition(o[0], o[1], o[2]); // the payload's bolt pose (group)
    // BOLT-NOCK: the payload's bolt origin is the string centre; the drawn bolt's origin is the tang's rear face on the
    // axis, STRING_R ahead, on the CAD rest line (BOLT-G floor + r + 0.053), pitched with it (bolt sim display_pose)
    const dp = this.info.bolt?.display_pose;
    const local = new THREE.Matrix4(); // identity: no display pose, drawn at the payload pose
    if (dp) {
      const xr = o[0] + dp.rear_face_dx_mm;
      const w = rot.clone().multiply(new THREE.Matrix4().makeRotationY(-THREE.MathUtils.degToRad(dp.pitch_deg))); // nose up
      w.setPosition(xr, o[1], dp.axis_z0_mm + dp.axis_slope * xr); // the drawn pose in the scene, as 6ce335e9
      local.copy(m).invert().multiply(w); // FIX-TWIN11: group (payload pose) x local = drawn pose
    }
    this.bolt.group.matrix.copy(m);
    this.bolt.drawn.matrix.copy(local);
    this.bolt.group.matrixWorldNeedsUpdate = true;
    this.bolt.drawn.matrixWorldNeedsUpdate = true;
  }

  // SMALL-MOVERS: x of the drawn bolt's rear face (mm, frame B), null with no bolt drawn
  drawnBoltX() {
    if (!this.bolt?.group.visible) return null;
    return new THREE.Matrix4().multiplyMatrices(this.bolt.group.matrix, this.bolt.drawn.matrix).elements[12];
  }

  // ---------------------------------------------------------------- UI
  wire(playback, setU) {
    this.playback = playback;
    this.setU = setU;
    const sm = $("slowmo");
    sm.innerHTML = SLOWMO.map((x) => `<option value="${x}" ${x === this.slowmo ? "selected" : ""}>1/${x}</option>`).join("");
    sm.addEventListener("change", () => {
      this.slowmo = Number(sm.value);
      this.renderClock(this.lastSample);
    });
    const sl = $("bolt-gr");
    sl.value = String(this.req.bolt_gr);
    $("bolt-gr-out").textContent = `${this.req.bolt_gr} gr`;
    // `input` only moves the label; the API is called once, when the slider is released (`change`).
    sl.addEventListener("input", () => {
      $("bolt-gr-out").textContent = `${sl.value} gr`;
      $("bolt-gr-out").classList.toggle("unsent", Number(sl.value) !== this.req.bolt_gr || this.req.dry_fire);
    });
    sl.addEventListener("change", () => this.setBolt(Number(sl.value)));
    $("bolt-marks").innerHTML = REF_BOLTS_GR.map((g) => `<option value="${g}" label="${g}"></option>`).join("");
    $("bolt-refs").innerHTML = REF_BOLTS_GR.map((g) => `<button type="button" data-gr="${g}" title="${g === 154 ? `regression bolt 154 gr (the lightest bolt until 12-17)` : `reference bolt ${g} gr (DESIGN_LOCK: 190 / 250 / 400 gr side by side)`}">${g}</button>`).join("");
    $("bolt-refs").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
      sl.value = b.dataset.gr;
      sl.dispatchEvent(new Event("input", { bubbles: true }));
      this.setBolt(Number(b.dataset.gr));
    }));
    const dry = $("dry-fire");
    dry.checked = this.req.dry_fire;
    dry.addEventListener("change", () => this.request({ dry_fire: dry.checked }));
    const ea = $("ea-kn");
    ea.innerHTML = (this.eaOptions || EA_KN).map((x) => `<option value="${x}" ${x === this.req.ea_kN ? "selected" : ""}>${x} kN</option>`).join("");
    ea.addEventListener("change", () => this.request({ ea_kN: Number(ea.value) }));
    $("ea-prov").innerHTML = `${provChip("assumed")}`;
    const go = (k) => {
      const [u0, u1] = this.ranges()[k];
      playback.playRange(u0, u1);
    };
    $("btn-load").addEventListener("click", () => go("load"));
    $("btn-shoot").addEventListener("click", () => go("shoot"));
    $("btn-load-shoot").addEventListener("click", () => go("load_shoot"));
    playback.clock = (u, dt) => this.clock(u, dt);
    this.renderStatus();
  }

  setBolt(gr) {
    $("dry-fire").checked = false;
    $("bolt-gr-out").classList.remove("unsent");
    return this.request({ bolt_gr: gr, dry_fire: false });
  }

  renderStatus() {
    const el = $("shot-status");
    if (!el) return;
    const p = this.payload;
    const parts = [];
    if (this.computing) parts.push(`<span class="badge warn computing" id="chip-computing">computing… ${this.req.dry_fire ? "dry fire" : `${this.req.bolt_gr} gr`}, EA ${this.req.ea_kN} kN</span>`);
    if (p?.shot?.mode === "dry_fire") parts.push(`<span class="badge fail" id="chip-dry" title="${esc(p.shot.source)}">DRY FIRE: no bolt on the string</span>`);
    if (p?.shot) {
      const d = this.boltDesign();
      const s = p.shot;
      const shot = s.mode === "dry_fire" ? "dry fire" : `${s.bolt_gr} gr bolt`;
      parts.push(`<span class="muted" id="shot-what">shot: ${esc(shot)}, string EA ${s.ea_kN} kN ${provChip("assumed")} · ${esc(p.cache?.status || "")}${typeof p.cache?.seconds === "number" ? ` ${p.cache.seconds} s` : ""}</span>`);
      if (d && s.mode !== "dry_fire") {
        parts.push(`<span class="muted" id="bolt-drawn" title="${esc(`${this.info.bolt.source}; ${this.info.bolt.design_file}; ${this.info.bolt.provenance || ""}`)}">bolt drawn: ${esc(d.id)} design (${esc(d.material)}, ${d.length_mm} mm, Ø${this.info.bolt.shaft.od_mm}), the nearest designed bolt to ${s.bolt_gr} gr ${provChip("assumed")}</span>`);
      }
    }
    if (this.error) {
      // TWIN-11: in plain words, the raw error on hover
      const pe = plainError(this.error, "computing this shot");
      parts.push(`<span class="badge fail" id="chip-api-error" title="${esc(this.error)}">${esc(pe.title)}: ${esc(pe.fix)}</span>`);
    }
    el.innerHTML = parts.join(" ");
  }

  // The clock line: which clock the cursor is on, the slow-motion factor and the sample's time.
  renderClock(sample) {
    this.lastSample = sample;
    const el = $("shot-clock");
    if (!el || !sample) return;
    const t = sample.scalars?.time_s;
    if (isShot(sample.phase) && t && typeof t.value === "number") {
      el.className = "clock shot";
      // TWIN-RING: samples of the run past BAL-03's end carry the payload's own marker (scalar past_audited_end)
      const past = sample.scalars?.past_audited_end?.value === true ? ` · <span class="past-end" title="${esc(sample.scalars.past_audited_end.source)}">ring-down, past BAL-03's audited end: simulated, not audited</span>` : "";
      // Gabriel 12-05: samples on extrapolated past-brace geometry (dry fire) are flagged; finding open until DRY-PAST
      const extra = sample.scalars?.extrapolated_geometry?.value === true ? ` · <span class="past-end" title="${esc(sample.scalars.extrapolated_geometry.source)}">extrapolated geometry, open finding (DRY-PAST)</span>` : "";
      el.innerHTML = `SHOT · <b>slow motion 1/${this.slowmo}</b> · t = <b class="t-ms">${(t.value * 1e3).toFixed(3)} ms</b> since release ${provChip(t.provenance)}${past}${extra}`;
    } else if (isShot(sample.phase)) {
      el.className = "clock nosim";
      el.innerHTML = `${sample.phase}: no simulated time here (${esc(sample.segment)}) · display pace`;
    } else {
      el.className = "clock load";
      el.innerHTML = `${esc(sample.phase.replace("_", " "))}: <b>not to time scale</b> (quasi-static sims, display pace)`;
    }
  }

  // Event marks on the timeline: catch, latched, sear break, string taut, bolt exit, stop peak, and the hand's own step before cocking.
  renderEvents(bar) {
    bar.querySelectorAll(".ev-mark").forEach((e) => e.remove());
    const p = this.payload;
    if (!p) return;
    const ev = p.events || [];
    const pv = shotPoint(p)?.values || {};
    const row = p.shot?.row || {};
    const marks = [];
    const byMsg = (re, ph) => ev.find((e) => re.test(e.msg) && (!ph || e.phase === ph));
    const add = (key, label, u, title) => {
      if (typeof u === "number") marks.push({ key, label, u, title });
    };
    const c = ev.find((e) => e.phase === "catch");
    add("catch", "catch", c?.u, c?.msg);
    const l = byMsg(/held by nut/);
    add("latched", "latched", l?.u, l?.msg);
    const r = byMsg(/held by free/);
    add("sear_break", "sear break", r?.u, r?.msg);
    if (typeof row.t_first_taut_ms === "number") add("string_taut", "string taut", this.uOfTime(row.t_first_taut_ms / 1e3), `string first taut at t ${row.t_first_taut_ms.toFixed(4)} ms (shot row t_first_taut_ms)`);
    const x = ev.find((e) => e.phase === "launch" && e.source === "shot_dynamics");
    if (x && typeof pv.t_exit_ms?.value === "number") add("exit", p.shot.mode === "dry_fire" ? "brace crossing" : "bolt exit", this.uOfTime(pv.t_exit_ms.value / 1e3), x.msg);
    if (typeof pv.Tp_peak_t_ms?.value === "number") add("stop_peak", "stop peak", this.uOfTime(pv.Tp_peak_t_ms.value / 1e3), `Tp peak ${pv.Tp_peak_N.value.toFixed(1)} N at t ${pv.Tp_peak_t_ms.value.toFixed(4)} ms (shot_dynamics point result)`);
    const nut = byMsg(/roll the nut fully open/); // TWIN-TRUTH-FIX: a step of the hand, before the next cocking
    add("open_nut", "open the nut", nut?.u, nut?.msg);
    marks.forEach((m, k) => {
      const d = document.createElement("div");
      d.className = `ev-mark ev-${m.key} l${k % 3}`;
      d.dataset.ev = m.key;
      d.style.left = `${m.u * 100}%`;
      d.title = m.title || m.label;
      d.innerHTML = `<span>${esc(m.label)}</span>`;
      bar.appendChild(d);
    });
    this.marks = marks;
  }
}
