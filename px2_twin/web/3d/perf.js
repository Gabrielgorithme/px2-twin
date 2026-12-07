// PERF-0: lightweight instrumentation for the 3D viewer and workstation.
// When perf.on is false (default, unless ?perfcheck=1 or ?perf=1), every call returns
// at once after one boolean check with zero performance.now() calls.

const _params = typeof location !== "undefined" ? new URLSearchParams(location.search) : null;
const _initialOn = !!_params && (_params.get("perfcheck") === "1" || _params.get("perf") === "1");

const GL_METHODS = ["bufferData", "bufferSubData", "texImage2D", "texSubImage2D", "texStorage2D", "compileShader"];

let stages = Object.create(null);
let counts = Object.create(null);
let glTarget = null;
let glOrig = null;
let glCounts = null;
const domObs = new Map();

const recWeight = (r) => (r.type === "childList" ? Math.max(1, r.addedNodes ? r.addedNodes.length : 1) : 1);

export const perf = {
  on: _initialOn,

  time(stage, fn) {
    if (!perf.on) return fn();
    const t0 = performance.now();
    try {
      return fn();
    } finally {
      const dt = performance.now() - t0;
      let s = stages[stage];
      if (!s) s = stages[stage] = { total_ms: 0, calls: 0 };
      s.total_ms += dt;
      s.calls += 1;
    }
  },

  count(name, n = 1) {
    if (!perf.on) return;
    counts[name] = (counts[name] || 0) + n;
  },

  reset() {
    if (!perf.on) return;
    stages = Object.create(null);
    counts = Object.create(null);
    for (const entry of domObs.values()) {
      if (entry.obs) entry.obs.takeRecords();
      entry.count = 0;
    }
    if (glCounts) {
      for (const k of GL_METHODS) glCounts[k] = 0;
    }
  },

  report() {
    if (!perf.on) return { stages: {}, counts: {} };
    const st = {};
    for (const [k, v] of Object.entries(stages)) {
      st[k] = { total_ms: v.total_ms, calls: v.calls };
    }
    return { stages: st, counts: { ...counts } };
  },

  spyGl(gl) {
    if (!perf.on || !gl) return null;
    if (glTarget) perf.unspyGl();
    glTarget = gl;
    glOrig = {};
    glCounts = {};
    for (const k of GL_METHODS) {
      glOrig[k] = gl[k];
      glCounts[k] = 0;
      gl[k] = function (...args) {
        glCounts[k] += 1;
        if (perf.on) counts[`gl:${k}`] = (counts[`gl:${k}`] || 0) + 1;
        return glOrig[k].apply(this, args);
      };
    }
    return glCounts;
  },

  unspyGl() {
    if (!glTarget || !glOrig) return null;
    for (const k of GL_METHODS) {
      glTarget[k] = glOrig[k];
    }
    const out = { ...glCounts };
    glTarget = null;
    glOrig = null;
    glCounts = null;
    return out;
  },

  watchDom(ids) {
    if (!perf.on) return;
    for (const entry of domObs.values()) {
      if (entry.obs) entry.obs.disconnect();
    }
    domObs.clear();
    if (typeof document === "undefined") return;
    for (const rawId of ids || []) {
      const id = String(rawId).replace(/^#/, "");
      const el = document.getElementById(id);
      const entry = { obs: null, count: 0 };
      if (el && typeof MutationObserver !== "undefined") {
        const obs = new MutationObserver((records) => {
          for (const r of records) entry.count += recWeight(r);
        });
        obs.observe(el, { childList: true, subtree: true, characterData: true, attributes: true });
        entry.obs = obs;
      }
      domObs.set(id, entry);
    }
  },

  domCounts() {
    if (!perf.on) return {};
    const out = {};
    for (const [id, entry] of domObs.entries()) {
      if (entry.obs) {
        const recs = entry.obs.takeRecords();
        for (const r of recs) entry.count += recWeight(r);
      }
      out[id] = entry.count;
    }
    return out;
  },
};
