// TWIN-UI record mode (?record): a scripted 45 s tour for a muted video. It starts on the whole assembly, plays the
// cocking and the latch, pushes in on the trigger for the pull, slows the shot down, and ends on the validation
// table. Deterministic: at(t) sets the timeline, the camera and the caption for time t (s), so a frame grabber
// (checks/ws_record.py) can step it at any frame rate; play() runs it in real time for a screen recorder.
// Captions show the payload's values at the cursor (sampleValue), never typed-in numbers.
import { sampleValue, fmt, measuredOf } from "./series.js";

const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const lerp = (a, b, t) => a + (b - a) * t;

export class Record {
  constructor(W) {
    this.W = W;
    this.V = window.PX2V;
    this.cap = document.getElementById("ws-caption");
    const P = W.P;
    const seg = (ph) => (P.segments || []).filter((s) => s.phase === ph);
    const span = (ph) => { const s = seg(ph); return s.length ? [Math.min(...s.map((x) => x.u0)), Math.max(...s.map((x) => x.u1))] : null; };
    const draw = span("draw"), latch = span("latch"), stow = span("stow"), pull = span("trigger_pull"), rel = span("release"), launch = span("launch"), after = span("after_shot");
    const start = draw ? draw[0] : 0;
    // shots: [t0, t1, u0, u1, camera, caption key]
    this.shots = [
      [0, 4, start, start, "hero", "intro"],
      [4, 15, draw[0], draw[1], "hero", "draw"],
      [15, 19, latch[0], stow ? stow[1] : latch[1], "hero", "latch"],
      [19, 22, stow ? stow[1] : latch[1], pull[0], "trigger", "push"],
      [22, 27, pull[0], pull[1], "trigger", "pull"],
      [27, 36, rel[0], after[1], "shot", "shot"],
      [36, 45, after[1], after[1], "shot", "matrix"],
    ];
    this.T = 45;
    this.poses = this.cameraPoses();
  }

  // camera poses: the TWIN-11 presets when the viewer has them (hero, trigger cut-away), otherwise fixed framings
  cameraPoses() {
    const V = this.V;
    const rig = V.rig || V.cameraRig || V.S?.rig || null;
    const get = (name, fb) => {
      try {
        if (rig && rig.poseOf) {
          const p = rig.poseOf(name), a = p.pos || p.position;
          return { p: [a.x, a.y, a.z], q: [p.target.x, p.target.y, p.target.z] };
        }
      } catch (e) { /* fall back */ }
      return fb;
    };
    return {
      hero: get("hero", { p: [170, -520, 250], q: [-165, 0, -30] }),
      // without the viewer's cut-away preset the latch is hidden inside the frame: a gentle push towards the grip,
      // and the trigger section window carries the close-up (focus-sec)
      trigger: get("trigger", { p: [40, -360, 90], q: [-175, 0, -15] }),
      shot: get("hero", { p: [120, -430, 200], q: [-130, 0, -10] }),
    };
  }

  setCamera(a, b, t) {
    const V = this.V;
    const k = ease(Math.max(0, Math.min(1, t)));
    const A = this.poses[a], B = this.poses[b];
    V.camera.position.set(lerp(A.p[0], B.p[0], k), lerp(A.p[1], B.p[1], k), lerp(A.p[2], B.p[2], k));
    V.controls.target.set(lerp(A.q[0], B.q[0], k), lerp(A.q[1], B.q[1], k), lerp(A.q[2], B.q[2], k));
    V.controls.update();
  }

  caption(key) {
    const W = this.W, P = W.P;
    const i = this.V.sampleIndex();
    const v = (k, d = null) => { const r = i === null ? null : sampleValue(P, i, k); return r ? fmt(r.value, d) : "—"; };
    const ch = W.extra.checks || [];
    const n = (st) => ch.filter((c) => c.status === st).length;
    const row = P.shot?.row;
    const t = i === null ? null : sampleValue(P, i, "t");
    const C = {
      intro: ["PX2 reverse-draw crossbow: digital twin", `${Object.keys(P.validation?.sims || {}).length} coupled simulations · ${measuredOf(P).phrase}`],
      draw: ["Cocking: the lever pulls the string back", `draw ${v("draw", 1)} mm · string ${v("F", 0)} N · hand ${v("hand", 1)} N`],
      latch: ["Latched and stowed: the nut holds the string", `nut on sear ${v("Nns", 0)} N · sear on trigger ${v("Nst", 0)} N`],
      push: ["Next: the trigger group, under the string", `nut on sear ${v("Nns", 0)} N`],
      pull: ["Trigger pull, in section: the sear lets the nut go", `finger ${v("finger", 1)} N · sear on trigger ${v("Nst", 0)} N`],
      shot: ["The shot, in slow motion", `${t ? fmt(t.value * 1000, 2) : "—"} ms · bolt ${v("v", 1)} m/s · string ${v("Tp", 0)} N`],
      matrix: ["Validation: what is checked, what is open", `${n("PASS")}/${ch.length} checks pass · ${n("WARN")} warnings shown · ${row ? `bolt ${fmt(row.v_bolt_mps, 1)} m/s` : ""} · ${measuredOf(P).phrase}`],
    }[key];
    if (!this.cap || !C) return;
    this.cap.hidden = false;
    this.cap.innerHTML = `<div class="c1">${C[0]}</div><br><div class="c2">${C[1]}</div>`;
  }

  at(t) {
    const V = this.V;
    const k = this.shots.findIndex(([t0, t1]) => t >= t0 && t < t1);
    const sh = this.shots[k < 0 ? this.shots.length - 1 : k];
    const [t0, t1, u0, u1, cam, key] = sh;
    const f = Math.max(0, Math.min(1, (t - t0) / (t1 - t0)));
    // with the viewer's cut-away the pull starts on the 3D close-up and finishes in the section; without it, in the section
    const sec = key === "pull" && (!V.setCameraPreset || f > 0.5);
    if (sec !== !!this.secOn) {
      this.secOn = sec;
      document.body.classList.toggle("focus-sec", sec);
      this.W.sec?.trigger?.layout();
    }
    V.setU(lerp(u0, u1, f));
    const prev = this.shots[Math.max(0, (k < 0 ? this.shots.length - 1 : k) - 1)][4];
    this.cutaway((cam === "trigger" && (prev === "trigger" || f > 0.35)) || (prev === "trigger" && cam !== "trigger" && f < 0.3));
    if (cam !== prev) this.setCamera(prev, cam, f / 0.6); else this.setCamera(cam, cam, 1);
    document.body.classList.toggle("focus-matrix", key === "matrix");
    this.caption(key);
    V.draw();
    return { t, u: V.S.u, key };
  }

  // the trigger close-up hides the right-side parts in front of the latch (the viewer's cut-away preset, when it has
  // one); leaving it shows them again. The camera itself is then placed by setCamera.
  cutaway(on) {
    const V = this.V;
    if (!V.setCameraPreset || on === !!this.cut) return;
    this.cut = on;
    V.setCameraPreset(on ? "trigger" : "hero", 0);
  }

  play() {
    const t0 = performance.now();
    const step = () => {
      const t = (performance.now() - t0) / 1000;
      this.at(Math.min(t, this.T - 1e-3));
      if (t < this.T) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
}
