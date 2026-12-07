// FE-TEX: per-vertex 3D FE stress colour mode (reads pre-baked CalculiX fields from /api/fe_fields and applies
// backend-supplied linear scaling factors from POST /api/fe_fields/scale).
// Rule: the page computes no stress and no allowable; it only multiplies stored u by backend-supplied scale
// and maps u through EFFORT_STOPS / OVER_LIMIT (effort.js).
import * as THREE from "three";
import { EFFORT_STOPS, OVER_LIMIT, effortBands, effortColour, fmtU, setEffortBands } from "./effort.js";

export const NOT_CONVERGED_COLOUR = "#ff00ff"; // distinct mark for singular/not_converged vertices (never a value colour)
export const FE_KMAX = 8;

export const FE_VERT_PARS = `
attribute float feFlag;
varying float vFeU;
varying vec2 vFeMark;
#if FE_MODE == 1
  attribute float feU;
  uniform float uFeScale;
#else
  uniform highp sampler2D uFeBasis;
  uniform int uFeK;
  uniform int uFeTexW;
  uniform float uFeW[FE_KMAX];
  uniform float uFeInvAllow;
#endif`;
export const FE_VERT_MAIN = `
#if FE_MODE == 1
  vFeU = feU * uFeScale;
#else
  vec3 sn = vec3(0.0), ss = vec3(0.0);
  int t0 = gl_VertexID * 2 * uFeK;
  for (int k = 0; k < FE_KMAX; k++) {
    if (k >= uFeK) break;
    int t = t0 + 2 * k;
    sn += uFeW[k] * texelFetch(uFeBasis, ivec2(t % uFeTexW, t / uFeTexW), 0).xyz;
    t += 1;
    ss += uFeW[k] * texelFetch(uFeBasis, ivec2(t % uFeTexW, t / uFeTexW), 0).xyz;
  }
  vec3 d = sn - sn.yzx;
  vFeU = sqrt(0.5 * dot(d, d) + 3.0 * dot(ss, ss)) * uFeInvAllow;
#endif
  vFeMark = vec2(feFlag == 1.0 ? 1.0 : 0.0, feFlag == 2.0 ? 1.0 : 0.0);`;
export const FE_FRAG_PARS = `
uniform sampler2D uFeLut;
uniform float uFeBands;
uniform vec3 uFeOver;
uniform vec3 uFeNc;
uniform float uFeHeldDim;
varying float vFeU;
varying vec2 vFeMark;
vec3 feColour(float u) {
  if (u > 1.0) return uFeOver;
  float x = max(u, 0.0);
  if (uFeBands > 0.5) x = (min(uFeBands - 1.0, floor(x * uFeBands)) + 0.5) / uFeBands;
  return texture2D(uFeLut, vec2((x * 1000.0 + 0.5) / 1001.0, 0.5)).rgb;
}`;
export const FE_FRAG_MAIN = `
  vec3 feCol = feColour(vFeU);
  if (vFeMark.y > 0.0) feCol = mix(feCol, vec3(0.35), uFeHeldDim);
  if (vFeMark.x > 0.0) feCol = uFeNc;
  diffuseColor.rgb = feCol;`;

let _lut = null;
// Shared colour table (one for the whole page, made on first use).
export function makeLut() {
  if (_lut) return _lut;
  const N = 1001, d = new Uint8Array(N * 4), keep = effortBands();
  setEffortBands(0);
  for (let i = 0; i < N; i++) { const h = effortColour(i / 1000); for (let c = 0; c < 3; c++) d[4 * i + c] = parseInt(h.slice(1 + 2 * c, 3 + 2 * c), 16); d[4 * i + 3] = 255; }
  setEffortBands(keep);
  const t = new THREE.DataTexture(d, N, 1, THREE.RGBAFormat, THREE.UnsignedByteType);
  t.colorSpace = THREE.SRGBColorSpace; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false;
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true;
  return (_lut = t);
}

export const feUniforms = () => ({ uFeScale: { value: 1 }, uFeLut: { value: makeLut() }, uFeBands: { value: 0 }, uFeOver: { value: new THREE.Color(OVER_LIMIT) }, uFeNc: { value: new THREE.Color(NOT_CONVERGED_COLOUR) },
  uFeHeldDim: { value: 0 }, uFeBasis: { value: null }, uFeK: { value: 0 }, uFeTexW: { value: 1 }, uFeW: { value: new Float32Array(FE_KMAX) }, uFeInvAllow: { value: 0 } });

export function patchFe(m, mode) {
  const U = feUniforms();
  m.userData.fe = U;
  m.defines = { ...(m.defines || {}), FE_MODE: mode, FE_KMAX };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + FE_VERT_PARS).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + FE_VERT_MAIN);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + FE_FRAG_PARS).replace('#include <color_fragment>', '#include <color_fragment>\n' + FE_FRAG_MAIN);
  };
  m.customProgramCacheKey = () => 'px2-fe-1';
  return m;
}

export function basisTexture(bases, n) {
  const K = bases.length, W = 2048, H = Math.ceil((n * 2 * K) / W), d = new Uint16Array(W * H * 4);
  for (let v = 0; v < n; v++) for (let k = 0; k < K; k++) { const o = 4 * (v * 2 * K + 2 * k), b = bases[k];
    for (let c = 0; c < 3; c++) { d[o + c] = THREE.DataUtils.toHalfFloat(b[6 * v + c]); d[o + 4 + c] = THREE.DataUtils.toHalfFloat(b[6 * v + 3 + c]); } }
  const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat, THREE.HalfFloatType);
  t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true;
  return { tex: t, W, K, bits: d };
}

let _lum = null;
let _lumNc = 0;
function ensureLum() {
  if (_lum) return _lum;
  _lum = new Float32Array(1002);
  const keep = effortBands();
  setEffortBands(0);
  const c = new THREE.Color();
  for (let i = 0; i < 1001; i++) {
    c.set(effortColour(i / 1000));
    _lum[i] = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
  }
  setEffortBands(keep);
  c.set(OVER_LIMIT);
  _lum[1001] = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
  c.set(NOT_CONVERGED_COLOUR);
  _lumNc = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
  return _lum;
}

export function buildHist(u, flags) {
  let uMax = 0;
  let nFlag = 0;
  for (let v = 0; v < u.length; v++) {
    if (flags[v] === 1) nFlag++;
    else if (u[v] > uMax) uMax = u[v];
  }
  const H = new Uint32Array(64);
  for (let v = 0; v < u.length; v++) {
    if (flags[v] !== 1) H[Math.min(63, Math.floor((Math.max(0, u[v]) / (uMax || 1)) * 64))]++;
  }
  return { H, uMax, nFlag, n: u.length };
}

export function lumFromHist(h, scale, bands = 0) {
  if (!h || h.n <= 0) return 0.2;
  const lum = ensureLum();
  let s = h.nFlag * _lumNc;
  for (let b = 0; b < 64; b++) {
    const cnt = h.H[b];
    if (!cnt) continue;
    let x = ((b + 0.5) / 64) * h.uMax * scale;
    if (x > 1.0) {
      s += cnt * lum[1001];
    } else {
      x = Math.max(0, x);
      if (bands > 0.5) x = (Math.min(bands - 1, Math.floor(x * bands)) + 0.5) / bands;
      s += cnt * lum[Math.round(x * 1000)];
    }
  }
  return s / h.n;
}

const hexRgb255 = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
const _tmpCol = new THREE.Color();
const SRGB_TO_LIN = Float32Array.from({ length: 256 }, (_, i) => _tmpCol.setRGB(i / 255, 0, 0, THREE.SRGBColorSpace).r);
const STOPS_255 = EFFORT_STOPS.map(([u, h]) => [u, ...hexRgb255(h)]);
const OVER_LIN = hexRgb255(OVER_LIMIT).map((v) => SRGB_TO_LIN[v]);

const esc = (t) => String(t ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

// Decode IEEE-754 little-endian float16 buffer into Float32Array.
export function decodeFloat16(buffer) {
  const u16 = new Uint16Array(buffer);
  const out = new Float32Array(u16.length);
  for (let i = 0; i < u16.length; i++) {
    const h = u16[i];
    const s = h & 0x8000 ? -1 : 1;
    const e = (h & 0x7c00) >> 10;
    const f = h & 0x03ff;
    if (e === 0) out[i] = f ? s * 6.103515625e-5 * (f / 1024) : s * 0;
    else if (e === 31) out[i] = f ? NaN : s * Infinity;
    else out[i] = s * 2 ** (e - 15) * (1 + f / 1024);
  }
  return out;
}

// Fast sRGB-interpolated EFFORT_STOPS lookup -> Three.js linear RGB written to out[idx..idx+2].
// Matches new THREE.Color(effortColour(u)) to < 1e-6 while running in < 0.2 ms per mesh.
export function uToLinearRGB(u, out, idx, bands = 0) {
  if (!(typeof u === "number" && Number.isFinite(u))) {
    out[idx] = 0.5; out[idx + 1] = 0.5; out[idx + 2] = 0.5;
    return;
  }
  if (u > 1.0) {
    out[idx] = OVER_LIN[0]; out[idx + 1] = OVER_LIN[1]; out[idx + 2] = OVER_LIN[2];
    return;
  }
  let x = u < 0 ? 0 : u;
  if (bands) x = (Math.min(bands - 1, Math.floor(x * bands)) + 0.5) / bands;
  let r = STOPS_255[STOPS_255.length - 1][1];
  let g = STOPS_255[STOPS_255.length - 1][2];
  let b = STOPS_255[STOPS_255.length - 1][3];
  for (let k = 1; k < STOPS_255.length; k++) {
    const s1 = STOPS_255[k];
    if (x <= s1[0]) {
      const s0 = STOPS_255[k - 1];
      const t = (x - s0[0]) / (s1[0] - s0[0]);
      r = Math.round(s0[1] + (s1[1] - s0[1]) * t);
      g = Math.round(s0[2] + (s1[2] - s0[2]) * t);
      b = Math.round(s0[3] + (s1[3] - s0[3]) * t);
      break;
    }
  }
  out[idx] = SRGB_TO_LIN[r];
  out[idx + 1] = SRGB_TO_LIN[g];
  out[idx + 2] = SRGB_TO_LIN[b];
}

const MISSING = "\u0000missing";

export function expandRows(t) {
  const rows = new Array(t.n);
  for (let i = 0; i < t.n; i++) {
    const row = {};
    for (const k of t.keys) {
      let v;
      if (Object.prototype.hasOwnProperty.call(t.const, k)) v = t.const[k];
      else {
        v = t.cols[k][i];
        if (t.dict[k]) v = t.dict[k][v];
      }
      if (v !== MISSING) row[k] = v;
    }
    rows[i] = row;
  }
  return rows;
}

export function expandScales(block) {
  const fields = {};
  for (const [id, e] of Object.entries(block.fields)) fields[id] = { peak: e.peak, samples: expandRows(e.samples_t) };
  return { mesh_set: block.mesh_set, glb_sha256: block.glb_sha256, n_samples: block.n_samples, fields };
}

export class FEStressView {
  constructor({ onReady = () => {} } = {}) {
    this.onReady = onReady;
    this.catalog = null; // GET /api/fe_fields response
    this.byPart = {}; // part node -> [summary, ...]
    this.byId = {}; // field id -> summary
    this.data = new Map(); // field id -> { meta, u: Float32Array, flags: Uint8Array, attrU, attrFlag, hist, bases }
    this.loading = new Set();
    this.scales = null; // POST /api/fe_fields/scale response
    this.scaleReqKey = null;
    this.mats = new Map(); // `${node}|${look}|${mode}` -> Material
    this.bound = new Map(); // node -> { fieldId, geometry }
    this.feParts = null;
    this._fePartsSrc = null;
    this.caseOverride = "auto"; // "auto" | case_id | case_group
    this.scaleMode = "live"; // "live" | "baked"
    this.state = {}; // node -> state shown now
    this.lastPaintMs = 0;
  }

  hasFields() {
    return !!(this.catalog && this.catalog.fields && this.catalog.fields.length > 0);
  }

  async loadCatalog(meshSet = null, build = null) {
    const q = new URLSearchParams();
    if (meshSet) q.set("mesh_set", meshSet);
    if (build) q.set("build", build);
    try {
      const r = await fetch(`/api/fe_fields${q.toString() ? `?${q}` : ""}`);
      if (!r.ok) return null;
      this.setCatalog(await r.json());
      return this.catalog;
    } catch (_) {
      return null;
    }
  }

  setCatalog(cat) {
    this.catalog = cat || null;
    this.byPart = {};
    this.byId = {};
    this.feParts = null;
    this._fePartsSrc = null;
    this.bound.clear();
    for (const f of cat?.fields || []) {
      (this.byPart[f.part] ||= []).push(f);
      this.byId[f.id] = f;
    }
  }

  _buildRecord(meta, uArr, flagArr, bases = null) {
    const u = uArr instanceof Float32Array ? uArr : new Float32Array(uArr);
    const flags = flagArr instanceof Uint8Array ? flagArr : new Uint8Array(u.length);
    for (const nc of meta?.not_converged || []) {
      for (const vi of nc.vertices || []) {
        if (vi >= 0 && vi < flags.length) flags[vi] = 1;
      }
    }
    for (let v = 0; v < u.length; v++) {
      if (!Number.isFinite(u[v])) {
        flags[v] = 1;
        u[v] = 0;
      }
    }
    return {
      meta,
      u,
      flags,
      attrU: new THREE.BufferAttribute(u, 1),
      attrFlag: new THREE.BufferAttribute(flags, 1),
      hist: buildHist(u, flags),
      bases,
    };
  }

  addField(summary, meta, u, flags, bases = null) {
    if (!summary) return null;
    if (!this.catalog) this.catalog = { fields: [] };
    if (!Array.isArray(this.catalog.fields)) this.catalog.fields = [];
    if (!this.byId[summary.id]) {
      this.catalog.fields.push(summary);
    }
    this.byId[summary.id] = summary;
    const list = (this.byPart[summary.part] ||= []);
    const idx = list.findIndex((f) => f.id === summary.id);
    if (idx >= 0) list[idx] = summary;
    else list.push(summary);
    this.feParts = null;
    this._fePartsSrc = null;
    this.bound.delete(summary.part);
    const rec = this._buildRecord(meta, u, flags, bases);
    this.data.set(summary.id, rec);
    return rec;
  }

  async loadScales(req = {}, block = null) {
    if (block && block.format === "px2.fe_scales") {
      this.scaleReqKey = null;
      this.scales = expandScales(block);
      this.onReady();
      return this.scales;
    }
    if (!req?.build) return null;
    const body = {
      build: req.build,
      bolt_gr: req.dry_fire ? null : req.bolt_gr,
      dry_fire: !!req.dry_fire,
      ea_kN: req.ea_kN,
      n: req.n ?? 241,
      ringdown: !!req.ringdown,
      smooth: !!req.smooth,
      include_samples: true,
    };
    const key = JSON.stringify(body);
    this.scaleReqKey = key;
    try {
      const r = await fetch("/api/fe_fields/scale", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!r.ok) return null;
      const sc = await r.json();
      if (this.scaleReqKey === key) {
        this.scales = sc;
        this.onReady();
      }
      return sc;
    } catch (_) {
      return null;
    }
  }

  targetGroup(payload, sampleIdx) {
    if (payload?.shot?.mode === "dry_fire") return "dry_fire";
    const ph = payload?.samples?.[sampleIdx]?.phase;
    if (ph === "launch" || ph === "after_shot") return "shot_peak";
    return "latched";
  }

  pickSummary(node, payload, sampleIdx) {
    const list = this.byPart[node];
    if (!list || !list.length) return null;
    if (this.caseOverride && this.caseOverride !== "auto") {
      const exact = list.find((f) => f.case_id === this.caseOverride || f.load_case === this.caseOverride || f.id === this.caseOverride);
      if (exact) return exact;
      const grp = list.find((f) => f.case_group === this.caseOverride);
      if (grp) return grp;
    }
    const want = this.targetGroup(payload, sampleIdx);
    const order = want === "dry_fire" ? ["dry_fire", "shot_peak", "latched"] : want === "shot_peak" ? ["shot_peak", "latched"] : ["latched", "shot_peak"];
    for (const g of order) {
      const hit = list.find((f) => f.case_group === g);
      if (hit) return hit;
    }
    return list[0];
  }

  ensureFieldData(summary) {
    if (!summary || this.data.has(summary.id) || this.loading.has(summary.id)) return;
    this.loading.add(summary.id);
    Promise.all([
      fetch(summary.urls.meta).then((r) => (r.ok ? r.json() : null)),
      fetch(summary.urls.u).then((r) => (r.ok ? r.arrayBuffer() : null)),
    ])
      .then(([meta, buf]) => {
        if (!meta || !buf) return;
        const u = decodeFloat16(buf);
        const flags = new Uint8Array(u.length);
        this.data.set(summary.id, this._buildRecord(meta, u, flags, null));
        this.onReady();
      })
      .catch(() => {})
      .finally(() => this.loading.delete(summary.id));
  }

  scaleFor(summary, sampleIdx) {
    if (summary?.scaling?.mode === "superposition") {
      return {
        scale: 1.0,
        live_load_N: null,
        ref_load_N: summary?.scaling?.ref_load_N ?? null,
        u_peak_live: summary?.governing_peak?.twin_u ?? null,
        status: "not_scalable",
        reason: "multi-load field: shown at its baked load (live view not built yet)",
      };
    }
    if (this.scaleMode === "baked") {
      const ref = summary?.scaling?.ref_load_N ?? null;
      return {
        scale: 1.0,
        live_load_N: ref,
        ref_load_N: ref,
        u_peak_live: summary?.governing_peak?.twin_u ?? null,
        status: "exact",
        reason: "baked reference (1.0x, scaling off)",
      };
    }
    const entry = this.scales?.fields?.[summary.id];
    const s = typeof sampleIdx === "number" ? entry?.samples?.[sampleIdx] : null;
    if (s) return s;
    if (entry?.peak) return entry.peak;
    return {
      scale: 1.0,
      live_load_N: null,
      ref_load_N: summary?.scaling?.ref_load_N ?? null,
      u_peak_live: summary?.governing_peak?.twin_u ?? null,
      status: summary?.scales_linearly === false || summary?.scaling?.mode === "none" ? "not_scalable" : "exact",
      reason: summary?.scales_linearly === false || summary?.scaling?.mode === "none"
        ? `baked at ${summary?.scaling?.ref_load_N ?? "reference"} N (nonlinear — not scaled)`
        : "at reference load",
    };
  }

  // Paint every CAD part that has a field for the shown case; parts without one keep their existing colour.
  paint(parts, look, selected, sampleIdx, payload) {
    const t0 = performance.now();
    this.state = {};
    if (!this.feParts || this._fePartsSrc !== parts) {
      this.feParts = parts.filter((p) => this.byPart[p.node]?.length);
      this._fePartsSrc = parts;
    }
    const bands = effortBands();
    for (const p of this.feParts) {
      const sum = this.pickSummary(p.node, payload, sampleIdx);
      if (!sum) continue;
      if (sum.stale) {
        this.state[p.node] = { kind: "stale", summary: sum, reason: `stale: glb_sha256 mismatch (${sum.mesh_set})` };
        continue;
      }
      const fd = this.data.get(sum.id);
      if (!fd) {
        this.ensureFieldData(sum);
        this.state[p.node] = { kind: "loading", summary: sum };
        continue;
      }
      const geom = p.mesh.geometry;
      const nVerts = geom.attributes.position.count;
      if (nVerts !== fd.u.length) {
        this.state[p.node] = {
          kind: "stale",
          summary: sum,
          reason: `stale: vertex count ${fd.u.length} != mesh ${nVerts}`,
        };
        continue;
      }
      const sc = this.scaleFor(sum, sampleIdx);
      const scale = typeof sc.scale === "number" && Number.isFinite(sc.scale) ? sc.scale : 1.0;

      const mode = 1;
      const key = `${p.node}|${look}|${mode}`;
      let m = this.mats.get(key);
      if (!m) {
        const base = look === "engineering"
          ? new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide })
          : new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 0.15, roughness: 0.55, envMapIntensity: 0.45, side: THREE.DoubleSide });
        base.userData = { look, feStress: true };
        m = patchFe(base, mode);
        this.mats.set(key, m);
      }
      const b = this.bound.get(p.node);
      if (!b || b.fieldId !== sum.id || b.geometry !== geom) {
        geom.setAttribute("feU", fd.attrU);
        geom.setAttribute("feFlag", fd.attrFlag);
        this.bound.set(p.node, { fieldId: sum.id, geometry: geom });
      }
      if (p.mesh.material !== m) p.mesh.material = m;
      const U = m.userData.fe;
      U.uFeBands.value = bands;
      U.uFeScale.value = scale;
      m.userData.outlineLum = lumFromHist(fd.hist, scale, bands);
      m.userData.fieldId = sum.id;
      if (m.emissive) {
        const isSel = p.node === selected;
        if (m.userData._sel !== isSel) {
          m.userData._sel = isSel;
          m.emissive.setHex(isSel ? 0xff6a00 : 0x000000);
          m.emissiveIntensity = isSel ? 0.45 : 0;
        }
      }

      const uBaked = fd.meta.governing_peak?.twin_u ?? null;
      const uLive = typeof uBaked === "number" ? Number((uBaked * scale).toFixed(4)) : null;
      this.state[p.node] = {
        kind: "fe",
        id: sum.id,
        summary: sum,
        meta: fd.meta,
        scaleInfo: sc,
        scale,
        uBaked,
        uLive,
        notConverged: fd.meta.not_converged || [],
      };
    }
    this.lastPaintMs = performance.now() - t0;
  }

  // All distinct cases discovered for the case selector dropdown.
  caseOptions() {
    const seen = new Map();
    for (const f of this.catalog?.fields || []) {
      if (!seen.has(f.case_id)) seen.set(f.case_id, f);
    }
    return [...seen.values()];
  }

  activeEntry(sampleIdx, payload) {
    const vals = Object.values(this.state);
    const fe = vals.find((x) => x.kind === "fe") || vals.find((x) => x.kind === "stale") || null;
    if (fe) return fe;
    const first = this.catalog?.fields?.[0] || null;
    if (!first) return null;
    return {
      kind: first.stale ? "stale" : "pending",
      summary: first,
      scaleInfo: this.scaleFor(first, sampleIdx),
      uBaked: first.governing_peak?.twin_u ?? null,
      uLive: first.governing_peak?.twin_u ?? null,
    };
  }

  _controlsHtml() {
    const opts = this.caseOptions();
    const caseOpts = `<option value="auto" ${this.caseOverride === "auto" ? "selected" : ""}>Auto (phase)</option>` +
      opts.map((f) => `<option value="${esc(f.case_id)}" ${this.caseOverride === f.case_id ? "selected" : ""}>${esc(f.load_case)}</option>`).join("");
    return `<div class="fe-ctrl">` +
      `<label>Case <select class="fe-case-select" aria-label="FE case">${caseOpts}</select></label>` +
      ` <label>Scaling <select class="fe-scale-mode" aria-label="FE scaling">` +
      `<option value="live" ${this.scaleMode === "live" ? "selected" : ""}>Live</option>` +
      `<option value="baked" ${this.scaleMode === "baked" ? "selected" : ""}>Baked (1.0x)</option></select></label></div>`;
  }

  _metaLines(entry) {
    const sum = entry?.summary;
    if (!sum) return `<div class="muted">No FE fields exported under data/fe_fields/.</div>`;
    const sc = entry.scaleInfo || {};
    const allowTxt = `${Number(sum.allowable_MPa).toFixed(0)} MPa${sum.allowable_name ? ` (${esc(sum.allowable_name)})` : ""}`;
    const refN = sc.ref_load_N ?? sum.scaling?.ref_load_N;
    const liveN = sc.live_load_N;
    const loadTxt = refN != null
      ? `baked ${Number(refN).toFixed(1)} N · live ${liveN != null ? `${Number(liveN).toFixed(1)} N` : "—"}`
      : esc(sum.load_applied || "reference load");
    const peakU = typeof entry.uLive === "number" ? entry.uLive : sum.governing_peak?.twin_u;
    const statusCls = sc.status === "past_yield" ? "fail" : sc.status === "ratio_drift" || sc.status === "not_scalable" || sum.stale ? "warn" : "ok";
    const statusTxt = sum.stale ? `STALE (${entry.reason || "glb_sha256 mismatch"})` : (sc.reason || sc.status || "exact");
    const ncCount = (sum.not_converged || []).length;
    return `<div class="fe-meta">` +
      `<div><b>Case:</b> <span class="mono">${esc(sum.load_case)}</span> <span class="prov prov-simulated">${esc(sum.label || "simulated")}</span></div>` +
      `<div><b>Allowable:</b> ${allowTxt}</div>` +
      `<div><b>Load:</b> ${loadTxt}</div>` +
      `<div><b>Scaling:</b> <span class="badge ${statusCls} fe-status">${esc(statusTxt)}</span></div>` +
      `<div><b>Governing peak u:</b> <b class="fe-peak-u" data-u="${typeof peakU === "number" ? peakU : ""}">${fmtU(peakU)}</b>${ncCount ? ` · <span class="fe-nc-note">${ncCount} singular spot(s) marked</span>` : ""}</div>` +
      `</div>`;
  }

  // Contour widget for #ws-contour on the workstation page (matches the 10-band effort scale).
  contourHtml(sampleIdx, payload) {
    const bands = effortBands() || 10;
    const bandSwatches = Array.from({ length: bands }, (_, k) => `<i style="background:${effortColour((k + 0.5) / bands)}"></i>`).join("");
    const ticks = Array.from({ length: bands + 1 }, (_, k) => `<span>${(k / bands).toFixed(1)}</span>`).join("");
    const entry = this.activeEntry(sampleIdx, payload);
    const sum = entry?.summary;
    const sc = entry?.scaleInfo || {};
    const peakU = typeof entry?.uLive === "number" ? entry.uLive : sum?.governing_peak?.twin_u;
    const statusCls = sum?.stale || sc.status === "ratio_drift" || sc.status === "not_scalable" ? "warn" : sc.status === "past_yield" ? "fail" : "ok";
    const statusTxt = sum?.stale ? "STALE (glb_sha256 mismatch)" : (sc.reason || "at reference load");
    const allow = sum ? `${Number(sum.allowable_MPa).toFixed(0)} MPa${sum.allowable_name ? ` (${esc(sum.allowable_name)})` : ""}` : "—";
    const refN = sc.ref_load_N ?? sum?.scaling?.ref_load_N;
    const liveN = sc.live_load_N;
    const loads = refN != null
      ? `baked ${Number(refN).toFixed(1)} N · live ${liveN != null ? `${Number(liveN).toFixed(1)} N` : "—"}`
      : "baked reference";
    return `<div class="ct">FE stress / allowable (u) <span class="prov prov-simulated">${esc(sum?.label || "simulated")}</span></div>` +
      `<div class="cbar"><div class="cbands">${bandSwatches}</div><div class="cticks">${ticks}</div></div>` +
      `<div class="cx"><span><i class="sw" style="background:${OVER_LIMIT}"></i>above 1.0</span>` +
      `<span class="fe-nc"><i class="sw" style="background:${NOT_CONVERGED_COLOUR}"></i>not converged</span>` +
      `<span class="muted">others: effort colour</span></div>` +
      (sum ? `<div class="cmax fe-cmax">peak u <b class="fe-peak-u" data-u="${typeof peakU === "number" ? peakU : ""}">${fmtU(peakU)}</b> · ${esc(sum.load_case)} · allow ${allow}<br>${loads} · <span class="badge ${statusCls} fe-status">${esc(statusTxt)}</span></div>` : `<div class="cmax">no FE field</div>`) +
      this._controlsHtml();
  }

  // Legend section for the right drawer (#effort-legend).
  legendHtml(sampleIdx, payload) {
    const grad = EFFORT_STOPS.map(([u, c]) => `${c} ${u * 100}%`).join(", ");
    const entry = this.activeEntry(sampleIdx, payload);
    const list = (this.catalog?.fields || []).map((f) => {
      const st = this.state[f.part];
      const uVal = st?.kind === "fe" ? st.uLive : f.governing_peak?.twin_u;
      return `<li data-fe-id="${esc(f.id)}" data-stale="${f.stale ? "1" : "0"}">` +
        `<b>${esc(f.part)}</b> · <span class="mono">${esc(f.load_case)}</span> · peak u <span class="v">${fmtU(uVal)}</span>` +
        `${f.stale ? ' <span class="badge warn">stale</span>' : ""}</li>`;
    }).join("");
    return `<div class="fe-leg">` +
      `<div class="ef-bar" style="background:linear-gradient(to right, ${grad})"></div>` +
      `<div class="ef-cap">FE stress / allowable (3D per-vertex)</div>` +
      `<div class="ef-sw"><span><i class="sw" style="background:${OVER_LIMIT}"></i> above 1.0</span>` +
      ` <span><i class="sw" style="background:${NOT_CONVERGED_COLOUR}"></i> not converged (excluded)</span></div>` +
      `<div class="muted">Parts without an FE field keep their effort colour.</div>` +
      this._controlsHtml() +
      this._metaLines(entry) +
      `<ul class="ef-list">${list}</ul></div>`;
  }

  // Selection panel section for one CAD part.
  panelHtml(node, sampleIdx, payload) {
    const st = this.state[node];
    if (!st) {
      return `<div class="fe-panel muted">No FE field exported for ${esc(node)} (keeping effort colour).</div>`;
    }
    const sum = st.summary;
    const sc = st.scaleInfo || {};
    const ncRows = (sum.not_converged || []).map((nc) =>
      `<li><b>${esc(nc.where)}</b> (r=${nc.radius_mm} mm, ${(nc.vertices || []).length} verts): ${esc(nc.note || "not converged — excluded from value colour")}</li>`
    ).join("");
    const vmLive = typeof sum.governing_peak?.twin_vm_MPa === "number" && typeof st.scale === "number"
      ? `${(sum.governing_peak.twin_vm_MPa * st.scale).toFixed(1)} MPa` : "—";
    return `<div class="fe-panel">` +
      `<div><b>Case:</b> <span class="mono">${esc(sum.load_case)}</span> <span class="prov prov-simulated">${esc(sum.label || "simulated")}</span></div>` +
      `<div><b>Allowable:</b> ${Number(sum.allowable_MPa).toFixed(0)} MPa (${esc(sum.allowable_name || "")})</div>` +
      `<div><b>Baked peak:</b> ${sum.governing_peak?.twin_vm_MPa ?? "—"} MPa (u ${fmtU(sum.governing_peak?.twin_u)}) · <b>Live:</b> ${vmLive} (u ${fmtU(st.uLive)})</div>` +
      `<div><b>Scaling:</b> ${esc(sc.reason || st.reason || "—")}</div>` +
      `<div><b>Source:</b> ${esc(sum.source_study)}</div>` +
      (ncRows ? `<div class="fe-nc-box"><b>Not converged (excluded, marked magenta):</b><ul>${ncRows}</ul></div>` : "") +
      `</div>`;
  }
}
