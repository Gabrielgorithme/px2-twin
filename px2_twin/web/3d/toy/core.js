// TOY-SHELL (Play mode, step 2): the toy's clock. No DOM, no three.js: this file imports nothing.
//
// The state advances only by step(n), at one fixed substep h (seconds). Inputs are events stamped with the step they
// act at; push() stamps an event with the current step. An event applies at the start of its step, before the
// sub-models advance, in the order it was pushed. The same event list run from the same initial state gives the same
// state bit for bit (same arithmetic in the same order; nothing here reads a wall clock or Math.random).
//
// Sub-models register with { name, init(), advance(core, part, h), events(core, before, after) }:
//   - init() returns the part's state record ({ x, v, ... }); the core keeps it in state.parts[name];
//   - advance() moves that one part through one substep (TOY-SHELL: the lever follows its target, geometry only;
//     TOY-LEVER replaces the lever's advance with the hand model of docs/twin/TOY_PLAN.md section 0);
//   - events() compares the part before and after the substep (catch, hand-over, break) and returns event records.
//   A sub-model with no advance() is moved by another one, inside that one's advance (TOY-LATCH: the latch follows
//   the lever's angle and is stepped by the lever model, so the core's loop calls nothing for it while the lever is
//   still). It still has its part, its presets and its inputs here.
// Extension points left for later tasks (named, not built): sub-models "trigger" (TOY-TRIG) and the baked shot
// replay (TOY-SHOT) register here the same way; the energy ledger is state.ledger.

export const TOY_CORE_VERSION = "1.0.0";

export class ToyCore {
  // h: fixed substep in s. models: sub-model records (see above).
  constructor({ h, models = [] }) {
    if (!(h > 0)) throw new Error("ToyCore: the substep h must be > 0");
    this.h = h;
    this.models = models;
    this.stepping = models.filter((m) => typeof m.advance === "function"); // the ones the substep loop calls
    this.queue = []; // pending events, sorted by step (stable: pushed order inside a step)
    this.log = []; // every event pushed, in order (a recording)
    this.happened = []; // events the sub-models reported (catch, hand-over, break...)
    this.state = this.initialState();
    this.prev = clone(this.state);
  }

  initialState() {
    const parts = {};
    for (const m of this.models) parts[m.name] = m.init();
    return { step: 0, t: 0, parts, ledger: { hand_J: 0, friction_J: 0, stops_J: 0 } };
  }

  // Stamp an input event with the current step (or the step it names, never in the past) and queue it.
  push(ev) {
    const step = ev.step === undefined ? this.state.step : ev.step;
    if (!Number.isInteger(step) || step < this.state.step) throw new Error(`ToyCore: event step ${step} is in the past (now ${this.state.step})`);
    const e = { ...ev, step };
    this.log.push(e);
    // insert after every queued event of the same or an earlier step (stable)
    let i = this.queue.length;
    while (i > 0 && this.queue[i - 1].step > step) i--;
    this.queue.splice(i, 0, e);
    return e;
  }

  model(name) {
    return this.models.find((m) => m.name === name) || null;
  }

  apply(e) {
    const m = this.model(e.part);
    if (e.kind === "reset") {
      this.state.parts = this.initialState().parts; // a teleport, labelled as such in the strip
      for (const mm of this.models) if (e.name && mm.preset) mm.preset(this.state.parts[mm.name], e.name);
      return;
    }
    if (!m) throw new Error(`ToyCore: no sub-model ${e.part}`);
    m.input(this.state.parts[m.name], e, this.state.step);
  }

  // Advance n substeps. Returns the state record (live, not a copy).
  step(n = 1) {
    for (let k = 0; k < n; k++) {
      const s = this.state;
      while (this.queue.length && this.queue[0].step <= s.step) this.apply(this.queue.shift());
      if (k === n - 1) this.prev = clone(s);
      for (const m of this.stepping) {
        const p = s.parts[m.name];
        const before = m.events ? { ...p } : null;
        m.advance(this, p, this.h, s.step);
        if (m.events) for (const ev of m.events(this, before, p) || []) this.happened.push({ ...ev, step: s.step, part: m.name });
      }
      s.step += 1;
      s.t = s.step * this.h; // from the step count, not summed: no drift
    }
    return this.state;
  }

  // A fresh core with the same models and step, fed the same events: replay(log) and step to the same count.
  static replay({ h, models, events, steps }) {
    const c = new ToyCore({ h, models });
    for (const e of events) c.push(e);
    c.step(steps);
    return c;
  }

  snapshot() {
    return clone(this.state);
  }
}

// Exact copy of a state record (numbers are copied, never re-derived).
export function clone(o) {
  if (Array.isArray(o)) return o.map(clone);
  if (o && typeof o === "object") {
    const r = {};
    for (const k of Object.keys(o)) r[k] = clone(o[k]);
    return r;
  }
  return o;
}

// Bit-identical comparison of two state records: every number compared with Object.is (so -0 and 0 differ, NaN
// equals NaN). Returns the first path that differs, or null.
export function firstDifference(a, b, path = "") {
  if (typeof a === "number" || typeof b === "number") return Object.is(a, b) ? null : `${path || "."}: ${a} != ${b}`;
  if (Array.isArray(a) || Array.isArray(b)) {
    if (!Array.isArray(a) || !Array.isArray(b) || a.length !== b.length) return `${path}: length`;
    for (let i = 0; i < a.length; i++) {
      const d = firstDifference(a[i], b[i], `${path}[${i}]`);
      if (d) return d;
    }
    return null;
  }
  if (a && b && typeof a === "object" && typeof b === "object") {
    const ka = Object.keys(a).sort(), kb = Object.keys(b).sort();
    if (ka.join() !== kb.join()) return `${path}: keys ${ka} != ${kb}`;
    for (const k of ka) {
      const d = firstDifference(a[k], b[k], `${path}.${k}`);
      if (d) return d;
    }
    return null;
  }
  return a === b ? null : `${path}: ${a} != ${b}`;
}

// The lever, TOY-SHELL: geometry only. Its coordinate x is the lever angle theta in degrees (|contract angle|, 7 at
// the stow stop to the rear stop), v in deg/s. While held it follows the hand's target directly, limited to the
// stops; released, it stays where it is (no forces yet). `hand` is the one function TOY-LEVER swaps for the hand
// model (spring-damper with a force limit, TOY_PLAN section 0); `limits` = [stow stop, rear stop] in degrees.
export function followHand(p, target, h) {
  const x = Math.min(p.hi, Math.max(p.lo, target));
  p.v = (x - p.x) / h;
  p.x = x;
}

export function leverModel({ lo, hi, x0 = lo, hand = followHand }) {
  return {
    name: "lever",
    init: () => ({ x: x0, v: 0, lo, hi, held: false, target: x0, ramp: null }),
    preset(p, name) {
      if (name === "rest") p.x = lo;
      else if (name === "rear_stop") p.x = hi;
    },
    // events: grab {value: target}, target {value}, ramp {from, to, n}: target from `from` to `to` linearly over
    // the n substeps from this event's step (the frame loop's hand), release.
    input(p, e, step) {
      if (e.kind === "grab") {
        p.held = true;
        p.target = e.value === undefined ? p.x : e.value;
        p.ramp = null;
      } else if (e.kind === "target") {
        p.target = e.value;
        p.ramp = null;
      } else if (e.kind === "ramp") {
        p.ramp = { s0: step, from: e.from, to: e.to, n: Math.max(1, e.n | 0) };
      } else if (e.kind === "release") {
        p.held = false;
        p.ramp = null;
        p.v = 0; // geometry only: released, the lever stays (TOY-LEVER: released with its speed, K = 0)
      } else throw new Error(`lever: unknown event ${e.kind}`);
    },
    advance(core, p, h, step) {
      if (!p.held) return;
      if (p.ramp) {
        const k = step - p.ramp.s0 + 1;
        p.target = k >= p.ramp.n ? p.ramp.to : p.ramp.from + ((p.ramp.to - p.ramp.from) * k) / p.ramp.n;
        if (k >= p.ramp.n) p.ramp = null;
      }
      hand(p, p.target, h);
    },
    events(core, before, after) {
      const out = [];
      if (before.x > after.lo && after.x === after.lo) out.push({ kind: "stop", where: "stow" });
      if (before.x < after.hi && after.x === after.hi) out.push({ kind: "stop", where: "rear" });
      return out;
    },
  };
}

// TOY-LEVER: the frame loop, the trick's other half (TOY_PLAN section 0). No wall clock: frame(dt) is given the
// frame's duration (requestAnimationFrame's in the page, a test clock in the tests).
//   - one clock: toy time advances by frame time x time scale; the scale is 1 while a part is held, drops to the
//     free-flight factor (default 1/20) when the hand lets go, and eases back to 1 over `easeUp_s` of wall time when
//     the hand grabs again (and once the released part has come to rest);
//   - whole substeps only; the hand's target (the pointer, read once per frame) is ramped linearly across the frame's
//     substeps; the drawn state is the interpolation of the last two states by the accumulator's remainder (alpha);
//   - substeps per frame are capped: when the cap bites the clock slows (`capped`, the real factor in `realScale`),
//     no physics step is ever skipped;
//   - a sleeping part (released, at rest, held by friction or pressed into its stop: a step would change nothing)
//     costs nothing: no substep runs and the toy clock waits.
export class FrameLoop {
  constructor(core, { part = "lever", maxSubsteps = 2000, maxFrame_s = 0.1, slow = 1 / 20, easeUp_s = 0.25 } = {}) {
    this.core = core;
    this.part = part;
    this.maxSubsteps = maxSubsteps;
    this.maxFrame_s = maxFrame_s;
    this.slow = slow;
    this.easeUp_s = easeUp_s;
    this.scale = 1;
    this.acc = 0;
    this.pending = null; // the pointer's target for the next frame (deg), or null
    this.lastN = 0;
    this.capped = false;
    this.realScale = 1;
    this.sleeping = false;
  }

  model() {
    return this.core.model(this.part);
  }

  // the hand let go: free flight in slow motion from the next substep
  released() {
    this.scale = this.slow;
  }

  setSlow(f) {
    this.slow = f;
    const p = this.core.state.parts[this.part];
    if (p && !p.held && !this.sleeping) this.scale = f;
  }

  // one frame of dt seconds (wall). Returns { n, alpha }.
  frame(dt) {
    const core = this.core;
    dt = Math.min(this.maxFrame_s, Math.max(0, dt));
    const p = core.state.parts[this.part];
    const m = this.model();
    const queued = core.queue.length > 0;
    this.sleeping = !queued && this.pending === null && !!(m && m.asleep && m.asleep(p));
    // TOY-TRIG: a release still queued (taken at the next substep) is a hand that has let go: the clock does not ease
    // back up in that frame (it cancelled most of the trigger's 1/253 slow motion)
    const held = p.held && !(queued && core.queue.some((e) => e.part === this.part && e.kind === "release"));
    if ((held || this.sleeping) && this.scale < 1) this.scale = Math.min(1, this.scale + (dt * (1 - this.slow)) / this.easeUp_s);
    if (this.sleeping) {
      this.acc = 0;
      this.lastN = 0;
      this.capped = false;
      this.realScale = this.scale;
      return { n: 0, alpha: 1 };
    }
    this.acc += dt * this.scale;
    let n = Math.floor(this.acc / core.h);
    if (n > this.maxSubsteps) {
      n = this.maxSubsteps;
      this.acc = n * core.h;
      this.capped = true;
    } else this.capped = false;
    this.realScale = dt > 0 ? (n * core.h) / dt : this.scale;
    if (this.pending !== null && (p.held || core.queue.some((e) => e.part === this.part && e.kind === "grab"))) {
      const from = p.held ? (p.ramp ? p.ramp.to : p.target / (Math.PI / 180)) : p.x;
      core.push({ kind: "ramp", part: this.part, from, to: this.pending, n: Math.max(1, n) });
    }
    this.pending = null;
    if (n > 0) {
      core.step(n);
      this.acc -= n * core.h;
    }
    this.lastN = n;
    return { n, alpha: Math.min(1, this.acc / core.h) };
  }
}
