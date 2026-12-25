// Effort colours (TWIN-10): every CAD part coloured by its utilisation = stress / allowable, read from the twin
// answer's `effort` block (px2_twin/twin/effort_timeline.py, TWIN-8; asked with "effort": true).
//
// Rules (TWIN-PLAN 3.2): the page computes no stress and no utilisation. A part's number is the payload's
//   now:  effort.samples[i][part].u          (the governing row at the sample under the cursor)
//   peak: effort.peaks[part].u               (the largest u over this answer: its samples and the shot's run maxima)
// and each row in the part panel is effort.sample_rows[i][row] (now) or the row at the part's peak (the shot's
// point result rows, or sample_rows at the peak sample). No model, no colour: a CAD part that no active row covers
// is neutral grey with a "no model" tag, and a modelled part whose rows have no value at this sample (no row valid in
// this phase, or its driving load absent) is light grey, "no value here". Never a guessed colour, never zero.
//
// A CAD part maps to effort parts through the rows' `cad_products` (regular expressions on the CAD product name,
// as px2_twin.effort matches them); a part covered by several effort parts (a dowel in two assemblies) takes the
// largest u of them and its panel lists all their rows. The grey groups are the answer's `effort.no_model`.
import * as THREE from "three";
import { SCALE_BANDS, SCALE_OVER_LIMIT, SCALE_STOPS, scaleColour, textOn } from "./colour_scale.js";

// Colour scale (Gabriel 12-09, "Yes, same rainbow"): the same Abaqus 12-band rainbow as the FE stress scale, from the
// one shared table in colour_scale.js (was viridis, which starts purple; no purple in the twin now). 12 stops over
// u 0 .. 1 (u = k / 11), linear in sRGB between them; banded: 12 bands, band k shows stop k, as FE. Above 1.0: dark
// red #8B0000, as FE, which the scale never reaches. The legend is drawn from the same table (selftest: legend stops =
// colour function).
export const EFFORT_STOPS = SCALE_STOPS;
export const OVER_LIMIT = SCALE_OVER_LIMIT; // u > 1.0: stress above the allowable
export const EFFORT_BANDS = SCALE_BANDS; // the workstation's contour bands (setEffortBands), the FE scale's 12
// Text on a value tag / swatch: black or white per colour, at least 4.5:1 on every colour of the scale (colour_scale.js).
export const tagText = textOn;
// Gabriel 12-09: a part with no sim value is plain neutral grey (was the pre-TWIN-UI4-B #8a8f98; a shade darker since
// Gabriel's second 12-09 note, so it sits apart from the light aluminium and steel of the Materials look), no hatch,
// in 3D, on the tree tags and in the legends. A real 0.0 is the scale's first colour (blue #0000FF), so grey is never
// read as a value. The words still tell the two kinds apart ("no model" / "no value here"); the colour is the same.
// (TWIN-UI4-B, 12-05, had made them the 0.0 purple with a hatch; the hatch machinery below is kept, switched off.)
export const NO_SIM_GREY = "#6f747c"; // tag text on it is white (contrast 4.7:1; #111 would be 4.0:1)
export const NO_MODEL = NO_SIM_GREY; // no effort row for this part
export const NO_VALUE = NO_SIM_GREY; // a modelled part with no value at this sample (phase or load absent)
export const NO_SIM_HATCH_ON = false; // Gabriel 12-09: hatch off (true brings the TWIN-UI4-B hatch back, tune its colours)
// TWIN-HATCH (Gabriel 12-05): the stripes were 60 % of #d9cfe6 over the purple, loud on most of the assembly. Now 20 %:
// still visible up close, a no-value part still told from a real 0.0. The legend swatch shows the same blend.
export const NO_SIM_HATCH_MIX = 0.2; // share of the stripe colour on a hatched part (3D); was 0.6
export const NO_SIM_HATCH_RGB = "#776384"; // the stripe as it landed on the old purple: NO_SIM_HATCH_MIX of #d9cfe6, mixed in linear RGB (unused while the hatch is off)
const NO_SIM_HATCH_LIN = "0.6939, 0.6240, 0.7913"; // the stripe colour #d9cfe6 in linear RGB (the shader's colour space)
// CSS of a no-value swatch (legends, tags): the same colour as the 3D parts (hatched only when NO_SIM_HATCH_ON)
export const NO_SIM_CSS = NO_SIM_HATCH_ON
  ? `${NO_VALUE} repeating-linear-gradient(135deg, ${NO_SIM_HATCH_RGB} 0 1px, transparent 1px 6px)`
  : NO_VALUE;
export const NO_SIM_LEGEND = "grey = no sim value (not a 0.0)";

// The 3D cue: a screen-space 45 degree hatch, switched per material by userData.hatch.value (0 / 1). One shader for
// every effort material (same cache key), so switching the cue never recompiles. Works on the standard (realistic)
// materials (the color_fragment chunk).
let HATCH_PX = 1; // the renderer's pixel ratio: gl_FragCoord counts device pixels
export function setHatchPixelRatio(r) { HATCH_PX = r > 0 ? r : 1; }
export function addHatch(m) {
  const u = { value: 0 };
  const px = { value: 1 };
  m.userData.hatch = u;
  m.userData.hatchPx = px;
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uHatch = u;
    sh.uniforms.uHatchPx = px;
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", "#include <common>\nuniform float uHatch;\nuniform float uHatchPx;")
      .replace("#include <color_fragment>", `#include <color_fragment>
  if (uHatch > 0.5) {
    float hk = mod(gl_FragCoord.x - gl_FragCoord.y, 7.0 * uHatchPx);
    if (hk < 0.9 * uHatchPx) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(${NO_SIM_HATCH_LIN}), ${NO_SIM_HATCH_MIX});
  }`);
  };
  m.customProgramCacheKey = () => "px2-hatch";
  return m;
}
export const LEGEND_TICKS = [0, 0.5, 1.0];
export const MODES = { now: "now (this sample)", peak: "peak of this shot" };
// TOY-LOADS: Play's modes (the block is evaluated live from the loads Play holds, toy/loads.js)
export const LIVE_MODES = { now: "now (live)", peak: "peak since reset" };

// FE rows' limits, TWIN-PLAN section 5: shown in every modelled part's panel.
export const SCALING_NOTE =
  "Scaling: stress = k · load^n of one row (k and n from the row's source; n = 1 for linear FE and hand formulas), plus a steady part where a screw's clamp adds one. " +
  "FE rows were solved for one load direction (the source's case); during the shot the row uses the load's " +
  "magnitude with that direction (assumed). Dry-fire values depend on the string EA (assumed, 75 to 1200 kN, AS-SIZE). " +
  "Limits are the sources' own (yield for metals, 338 MPa for 7075 over the 25 000 shots, 0.77 % strain for limbs, break load for cords).";

// Banded scale (TWIN-UI workstation, contour-plot style): with n bands (the workstation sets EFFORT_BANDS = 12), band k
// shows stop k exactly, the FE scale's banding (colour_scale.js scaleBandX), so a part's colour is exactly one swatch
// of the banded legend. 0 (default) = continuous, as before.
let BANDS = 0;
export function setEffortBands(n) { BANDS = Math.max(0, Math.round(n || 0)); }
export function effortBands() { return BANDS; }

// The one colour function. null / undefined -> null (the caller shows grey; never a colour for a missing value).
export function effortColour(u) {
  return scaleColour(u, BANDS);
}

export const fmtU = (u) => (typeof u === "number" ? u.toFixed(2) : "—");
const fmtS = (v, unit) => (typeof v !== "number" ? "—" : `${v.toFixed(unit === "%" ? 3 : Math.abs(v) < 10 ? 2 : 1)} ${unit}`);
// Unit of a load name, for display only (the effort module's names: *_N, *_pct, *_MPa).
const loadUnit = (name) => (/_N$/.test(name) ? "N" : /_pct$/.test(name) ? "%" : /_MPa$/.test(name) ? "MPa" : "");
const esc = (t) => String(t ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const tagClass = (t) => (/^simulated/.test(t || "") ? "prov-simulated" : "prov-assumed");

function rx(p) {
  try {
    return new RegExp(p);
  } catch (_) {
    return null;
  }
}

// TWIN-UI2: colours across a sim's table end. Where a pose lies just outside the range a sim tabulated (the rear-stop
// over-travel: string x past draw_force's range, rear pin past carriage_statics' range; the sample's `missing` says
// "outside <sim> range"), the payload has no load, so every coloured part went blank between the latch close and the
// pull-away. There the colour HOLDS the part's last value before the gap (same row, same u) and is marked held, with
// the sample it comes from; it is never interpolated and never extrapolated. Anywhere else a missing value stays
// "no value here". Returns per sample: effort entries (held ones carry held_from), the held scalars, and the gap flag.
export const RANGE_GAP = /outside \S+ range/;
export const HOLD_SCALARS = ["carriage_p1_MPa", "carriage_p2_MPa"];
export const isRangeGap = (s) => (s?.missing || []).some((m) => RANGE_GAP.test(m?.reason || ""));
export function holdRangeGaps(payload) {
  const S = payload?.samples || [];
  const E = payload?.effort?.samples || [];
  const out = { eff: [], scalars: [], gap: [], nHeld: 0 };
  let lastE = {};
  let lastS = {};
  S.forEach((s, i) => {
    const e = E[i] || {};
    const gap = isRangeGap(s);
    out.gap.push(gap);
    if (!gap) {
      lastE = {};
      lastS = {};
    }
    const eo = {};
    for (const [part, v] of Object.entries(e)) {
      if (v && typeof v.u === "number") {
        eo[part] = v;
        lastE[part] = { v, i };
      } else if (gap && lastE[part]) {
        eo[part] = { ...lastE[part].v, held_from: lastE[part].i, why_held: "held: this pose is outside the sim's table (rear-stop over-travel)" };
        out.nHeld++;
      } else eo[part] = v;
    }
    out.eff.push(eo);
    const so = {};
    for (const k of HOLD_SCALARS) {
      const v = s.scalars?.[k];
      if (v && typeof v.value === "number") {
        so[k] = v;
        lastS[k] = { v, i };
      } else if (gap && lastS[k]) so[k] = { ...lastS[k].v, basis: "held", held_from: lastS[k].i };
    }
    out.scalars.push(so);
  });
  return out;
}

export class EffortView {
  constructor() {
    this.E = null; // payload.effort
    this.mode = "now";
    this.byNode = {}; // node -> { parts: [effort part], group: no_model group | null, refParts: [part] }
    this.mats = new Map(); // node -> owned material of this look
    this.shownIdx = null;
    this.state = {}; // node -> what is shown (selftest)
    this._parts = null;
    this._look = null;
    this._selected = null;
    this.live = null; // TOY-LOADS: Play's live block (toy/loads.js liveBlock), or null: the answer's own block
    this.liveSerial = 0;
    this.openMarks = new Set(); // TOY-LOADS: ≈ markers whose explanation is open (click)
  }

  // TOY-LOADS (Play): a live block in the server block's own shape ({ samples: [entries], sample_rows: [rows], peaks,
  // peak_rows, governing }), evaluated in toy/loads.js from the loads Play holds; null goes back to the answer's block.
  // The drawing below is the same code for both.
  setLive(block) {
    this.live = block || null;
    this.liveSerial++;
  }

  toggleMark(key) {
    if (this.openMarks.has(key)) this.openMarks.delete(key);
    else this.openMarks.add(key);
    this.liveSerial++;
  }

  // a small quiet ≈ on a value fed by a quasi-static stand-in; its reason shows on click (Gabriel 12-13)
  markHtml(key, text) {
    if (!text) return "";
    const open = this.openMarks.has(key);
    return ` <span class="ef-mk toy-mark" role="button" tabindex="0" data-key="${esc(key)}" title="click: why ≈">≈</span>${open ? ` <span class="ef-mk-note muted">${esc(text)}</span>` : ""}`;
  }

  // TWIN-HONEST: the design case, where parts are judged, beside the loads this answer has: a quiet ≈ explained on click.
  // Every number is the answer's effort.design_case (px2_twin/twin/effort_timeline.py). parts: only these (part panel).
  designText(parts) {
    const D = this.E?.design_case;
    if (!D) return null;
    const one = (c) => {
      const all = Object.entries(c.parts).filter(([p]) => !parts || parts.includes(p)).sort((a, b) => b[1].u - a[1].u);
      if (!all.length) return null;
      return `${c.label}, cable ${c.loads.Ts_N.toFixed(0)} N: ${all.slice(0, parts ? 1 : 3).map(([p, v]) => `${p} u ${fmtU(v.u)} (${v.row})`).join(", ")}`;
    };
    const t = [one(D.shot), one(D.dry_fire)].filter(Boolean);
    return t.length ? `Parts are judged in the design case, at higher loads than this bow's own shown here. ${t.join(". ")}. Simulated on assumed inputs.` : null;
  }

  // A new answer: rows and the grey list of this answer, mapped onto the CAD parts.
  setPayload(payload, parts) {
    this.E = payload?.effort || null;
    this.byNode = {};
    this.held = this.E ? holdRangeGaps(payload) : null; // TWIN-UI2: colours held across a sim's table end
    if (!this.E) return;
    const rows = this.E.rows.map((r) => ({ ...r, rx: r.cad_products.map(rx).filter(Boolean) }));
    const groups = this.E.no_model.map((g) => ({ ...g, rx: g.cad_products.map(rx).filter(Boolean) }));
    for (const p of parts) {
      const hit = (r) => r.rx.some((x) => x.test(p.product));
      const act = [...new Set(rows.filter((r) => r.active !== false && hit(r)).map((r) => r.part))];
      const ref = [...new Set(rows.filter((r) => r.active === false && hit(r)).map((r) => r.part))].filter((x) => !act.includes(x));
      const group = act.length ? null : groups.find(hit) || null;
      this.byNode[p.node] = { parts: act, refParts: ref, group };
    }
  }

  // The entry of one effort part in this mode at sample i: { u, row, stress, ... } or a no-value entry.
  partEntry(part, i) {
    if (!this.E) return null;
    if (this.live) {
      if (this.mode === "peak") return this.live.peaks[part] || { u: null, why: "no value since the reset" };
      return this.live.samples[0][part] || null;
    }
    if (this.mode === "peak") return this.E.peaks[part] || { u: null, why: "no value anywhere in this answer" };
    return this.held?.eff?.[i]?.[part] || this.E.samples[i]?.[part] || null;
  }

  // What a CAD part shows: kind "value" (u, colour), "none" (modelled, no value here) or "no_model".
  nodeState(node, i) {
    const m = this.byNode[node];
    if (!m || !m.parts.length) {
      return { kind: "no_model", colour: NO_MODEL, group: m?.group?.part || null, tag: "no model" };
    }
    let best = null;
    for (const part of m.parts) {
      const e = this.partEntry(part, i);
      if (e && typeof e.u === "number" && (!best || e.u > best.u)) best = { part, ...e };
    }
    if (!best) {
      const whys = m.parts.map((p) => this.partEntry(p, i)?.why).filter(Boolean);
      return { kind: "none", colour: NO_VALUE, parts: m.parts, why: whys[0] || "no value", tag: "no value here" };
    }
    const held = typeof best.held_from === "number";
    // TWIN-GAB4: a display-only allowable (limbs 0.78 %, Gabriel 12-10) sets the colour; u, the tag and "over" stay judged
    const uc = typeof best.u_display === "number" ? best.u_display : best.u;
    return { kind: "value", colour: effortColour(uc), u: best.u, uColour: uc, part: best.part, row: best.row, over: best.u > 1, held, heldFrom: held ? best.held_from : null, tag: `u ${fmtU(best.u)}${held ? " held" : ""}${best.marked ? " ≈" : ""}`, mark: best.marked ? best.mark : null };
  }

  _ensureMat(node, look, selected) {
    const key = `${node}|${look}`;
    let m = this.mats.get(key);
    if (!m) {
      m = new THREE.MeshStandardMaterial({ metalness: 0.15, roughness: 0.55, envMapIntensity: 0.45, side: THREE.DoubleSide });
      m.userData = { look, effort: true };
      addHatch(m);
      this.mats.set(key, m);
      if (m.emissive) {
        m.emissive.set(node === selected ? 0xff6a00 : 0x000000);
        m.emissiveIntensity = node === selected ? 0.45 : 0;
      }
    }
    return m;
  }

  _writeMat(m, st) {
    m.color.set(st.colour);
    const hatched = NO_SIM_HATCH_ON && st.kind !== "value"; // TWIN-UI4-B no-value cue, off since 12-09
    m.userData.hatch.value = hatched ? 1 : 0;
    m.userData.hatchPx.value = HATCH_PX;
    m.userData.hatched = hatched;
    m.userData.colour = st.colour;
  }

  // Paint the CAD parts. Called after the look manager set the look's own materials (looks.apply), so switching
  // the overlay off is just looks.apply again. The realistic PBR material, tinted.
  paint(parts, look, selected, i) {
    this._parts = parts;
    this._look = look;
    this._selected = selected;
    this.state = {};
    for (const p of parts) {
      const st = this.nodeState(p.node, i);
      this.state[p.node] = st;
      const m = this._ensureMat(p.node, look, selected);
      this._writeMat(m, st);
      if (m.emissive) {
        m.emissive.set(p.node === selected ? 0xff6a00 : 0x000000);
        m.emissiveIntensity = p.node === selected ? 0.45 : 0;
      }
      p.mesh.material = m;
    }
    this.shownIdx = i;
  }

  // Update only parts whose shown colour, kind or tag differs from the stored state; return changed node names.
  updateSample(i) {
    if (!this._parts || !this._look) return [];
    const changed = [];
    for (const p of this._parts) {
      const st = this.nodeState(p.node, i);
      const prev = this.state[p.node];
      const diff = !prev || prev.colour !== st.colour || prev.kind !== st.kind || prev.tag !== st.tag;
      this.state[p.node] = st;
      if (!diff) continue;
      const m = this._ensureMat(p.node, this._look, this._selected);
      this._writeMat(m, st);
      changed.push(p.node);
    }
    this.shownIdx = i;
    return changed;
  }

  // Legend: colour bar from EFFORT_STOPS (the hard bands when the scale is banded, as the FE legend), ticks 0 / 0.5 /
  // 1.0, the over-limit and grey swatches, the mode switch and the effort parts now, largest first (the displayed
  // utilisations the self-test compares with the payload).
  legendHtml(i) {
    const grad = BANDS
      ? Array.from({ length: BANDS }, (_, k) => `${effortColour((k + 0.5) / BANDS)} ${((k * 100) / BANDS).toFixed(3)}% ${(((k + 1) * 100) / BANDS).toFixed(3)}%`).join(", ")
      : EFFORT_STOPS.map(([u, c]) => `${c} ${(u * 100).toFixed(3)}%`).join(", ");
    const ticks = LEGEND_TICKS.map((u) => `<span class="ef-tick" data-u="${u}" data-colour="${effortColour(u)}" style="left:${u * 100}%">${u.toFixed(1)}</span>`).join("");
    const L = this.live;
    const modes = Object.entries(L ? LIVE_MODES : MODES).map(([k, t]) => `<label><input type="radio" name="ef-mode" value="${k}" ${this.mode === k ? "checked" : ""}> ${t}</label>`).join(" ");
    const parts = this.E ? this.E.parts.map((part) => ({ part, e: this.partEntry(part, i) })) : [];
    parts.sort((a, b) => (b.e?.u ?? -1) - (a.e?.u ?? -1));
    const list = parts.map(({ part, e }) => {
      const u = e?.u;
      const col = typeof u === "number" ? effortColour(typeof e.u_display === "number" ? e.u_display : u) : NO_SIM_CSS; // TWIN-GAB4
      const at = this.mode === "peak" && e?.at ? ` · at ${e.at.kind === "sample" ? `sample ${e.at.index + 1} (${e.at.phase})` : e.at.kind === "play" ? esc(e.at.what) : `${e.at.sim} run maxima (${e.at.phase})`}` : "";
      return `<li data-part="${part}" data-u="${typeof u === "number" ? u : ""}"><i class="sw" style="background:${col}"></i><b>${part}</b> <span class="v">${fmtU(u)}</span>` +
        ` <span class="muted">${typeof u === "number" ? esc(e.row) : `no value here (${esc(e?.why || "")})`}${typeof e?.display_allowable === "number" ? ` · colour ${fmtU(e.u_display)} on ${e.display_allowable} % (display only; the check judges u ${fmtU(u)})` : ""}${typeof e?.held_from === "number" ? ` · held from sample ${e.held_from + 1} (outside the sim's table)` : ""}${at}</span>${e?.marked ? this.markHtml(`legend|${part}`, e.mark) : ""}</li>`;
    }).join("");
    const gov = L ? L.governing : this.E?.governing;
    return `<div class="ef-modes">${modes}</div>` +
      `<div class="ef-bar" style="background:linear-gradient(to right, ${grad})" title="${BANDS ? `${BANDS} bands` : `linear between ${EFFORT_STOPS.length} stops`} (the FE stress scale's rainbow)"></div>` +
      `<div class="ef-ticks">${ticks}</div>` +
      `<div class="ef-cap">stress / allowable</div>` +
      `<div class="ef-sw"><span><i class="sw" data-colour="${OVER_LIMIT}" style="background:${OVER_LIMIT}"></i> above 1.0 (over the allowable)</span>` +
      ` <span><i class="sw" data-colour="${NO_MODEL}" style="background:${NO_SIM_CSS}"></i> no model</span>` +
      ` <span><i class="sw" data-colour="${NO_VALUE}" style="background:${NO_SIM_CSS}"></i> no value at this sample</span></div>` +
      `<div class="ef-nosim">${NO_SIM_LEGEND}</div>` +
      (L
        ? `<div class="muted">Play: colour of a part = its largest row's u ${this.mode === "now" ? "in the state you hold now" : "since the last reset (the shot's run maxima included once the replay passes them)"}. ` +
          `Evaluated live from the loads Play holds: the answer's own rows (k, n, allowable), u = k·|load|^n / allowable (toy/loads.js); a missing load is grey, never zero.` +
          (gov ? ` Governing since the reset: <b>${esc(gov.part)}</b> u ${fmtU(gov.u)} (${esc(gov.row)}).` : "") + `</div>`
        : `<div class="muted">Colour of a part = its largest row's u ${this.mode === "now" ? "at the sample under the cursor" : "over this answer (loading and this shot; the shot at its run maxima)"}. ` +
          `Payload field <span class="mono">effort.${this.mode === "now" ? "samples[i]" : "peaks"}</span>; nothing computed in the page.` +
          (gov ? ` Governing over the answer: <b>${esc(gov.part)}</b> u ${fmtU(gov.u)} (${esc(gov.row)}).` : "") + `</div>`) +
      `<div class="muted">where parts are judged${this.markHtml("design", this.designText(null))}</div>` +
      `<ul class="ef-list">${list}</ul>`;
  }

  // The rows of one effort part at this sample (now) or at the part's peak (peak): [{row, v: {u, stress, load_value}}].
  rowsOf(part, i) {
    const rows = this.E.rows.filter((r) => r.part === part);
    if (this.live) {
      // TOY-LOADS: Play's rows now, or the rows of the state that gave the part's peak since the reset
      const pk = this.live.peaks[part];
      if (this.mode === "peak") return { where: pk ? `peak since reset (${pk.at?.what || pk.at?.sim || ""})` : "no value since the reset", rows: rows.map((r) => ({ row: r, v: (pk && this.live.peak_rows[part]?.[r.id]) || null })) };
      return { where: "Play, now", rows: rows.map((r) => ({ row: r, v: this.live.sample_rows[0][r.id] || null })) };
    }
    let vals = this.E.sample_rows?.[i] || {};
    let where = `sample ${i + 1}`;
    if (this.mode === "peak") {
      const pk = this.E.peaks[part];
      if (pk?.at?.kind === "point_result") {
        const pt = this.E.points.find((x) => x.sim === pk.at.sim && x.u === pk.at.u);
        vals = Object.fromEntries((pt?.rows || []).filter((r) => r.stress !== null).map((r) => [r.id, r]));
        where = `${pk.at.sim} run maxima (${pk.at.phase})`;
      } else if (pk?.at?.kind === "sample") {
        vals = this.E.sample_rows?.[pk.at.index] || {};
        where = `sample ${pk.at.index + 1} (${pk.at.phase})`;
      } else {
        vals = {};
        where = "no value in this answer";
      }
    }
    return { where, rows: rows.map((r) => ({ row: r, v: vals[r.id] || null })) };
  }

  // The selection panel's effort section for one CAD part.
  panelHtml(node, i) {
    if (!this.E) return "";
    const m = this.byNode[node];
    if (!m || !m.parts.length) {
      const g = m?.group;
      const ref = m?.refParts?.length ? this.partsTable(m.refParts, i, true) : "";
      return `<div class="ef-panel nomodel" data-state="no_model"><div class="ef-head"><span class="ef-tag nm">no model</span> ` +
        `${g ? `<b>${esc(g.part)}</b>` : "not in any effort row or grey group"}</div>` +
        `<p><b>Why grey:</b> ${esc(g ? g.reason : "no row of px2_twin/effort (rows.json, rows_hand.json) names this CAD product, and the grey list does not either.")}</p>` +
        `<p><b>What it would take:</b> ${esc(g?.follow_up ? `${g.follow_up}: ` : "")}a stress model per unit of a load the twin answer carries ` +
        `(a hand formula or an FE result from a handoff, as a row with its source, limit and tag in px2_twin/effort), then this part is coloured.</p>${ref}</div>`;
    }
    const st = this.nodeState(node, i);
    const head = st.kind === "value"
      ? `<span class="ef-tag" style="background:${st.colour};color:${tagText(st.colour)}" data-u="${st.u}">u ${fmtU(st.u)}</span> governing <b>${esc(st.part)}</b> · ${esc(st.row)}${st.over ? ' <span class="badge fail">over the allowable</span>' : ""}`
      : `<span class="ef-tag nv">no value here</span> ${esc(st.why)}`;
    return `<div class="ef-panel" data-state="${st.kind}"><div class="ef-head">${head}${st.mark ? this.markHtml(`head|${node}`, st.mark) : ""} <span class="muted">(${(this.live ? LIVE_MODES : MODES)[this.mode]})</span>${this.markHtml(`design|${node}`, this.designText(m.parts))}</div>` +
      this.partsTable(m.parts, i, false) + (m.refParts.length ? this.partsTable(m.refParts, i, true) : "") +
      `<p class="muted">${esc(SCALING_NOTE)}</p></div>`;
  }

  // One block per row (the side panel is narrow): check; load, stress / allowable, u; source and tag.
  partsTable(parts, i, refOnly) {
    return parts.map((part) => {
      const { where, rows } = this.rowsOf(part, i);
      const items = rows.map(({ row: r, v }) => {
        const unit = r.stress_unit;
        const ref = r.active === false;
        const u = v?.u;
        const uTxt = typeof u === "number" ? fmtU(u) : v ? "—" : "no value";
        return `<div class="ef-row ${ref ? "ref" : ""}" data-row="${r.id}" data-u="${typeof u === "number" ? u : ""}">` +
          `<div class="chk" title="${esc(`${r.valid_for} · placed: ${r.placement}${r.note ? ` · ${r.note}` : ""}`)}">${esc(r.check)}${ref ? ' <span class="muted">(reference row, does not colour)</span>' : ""}</div>` +
          `<div class="nums"><span class="load">${esc(r.load)} ${fmtS(v?.load_value, loadUnit(r.load))}</span> · ` +
          `<span class="stress">${fmtS(v?.stress, unit)}</span> / <span class="allow">${typeof r.allowable === "number" ? fmtS(r.allowable, unit) : "—"}</span> = ` +
          `<b class="u" ${typeof u === "number" && u > 1 ? `style="color:${OVER_LIMIT}"` : ""}>${uTxt}</b>` +
          // TWIN-GAB4: a display-only allowable (limbs 0.78 %, Gabriel 12-10): the colour's u, the check keeps u above
          (typeof r.display_allowable === "number" && typeof v?.u_display === "number"
            ? ` <span class="muted disp" title="${esc(r.display_basis || "")}">· colour ${fmtU(v.u_display)} (/ ${fmtS(r.display_allowable, unit)}, display only)</span>` : "") +
          (v?.marked ? this.markHtml(`row|${part}|${r.id}`, v.mark) : "") +
          `</div>` +
          `<div class="meta"><span class="src" title="${esc(`${r.source_key} · ${r.allowable_basis}`)}">${esc(r.source_file)}</span> ` +
          `<span class="prov ${tagClass(r.tag)} tag">${esc(r.tag)}</span></div></div>`;
      }).join("");
      return `<div class="ef-part"><div class="ef-ph"><b>${esc(part)}</b>${refOnly ? ' <span class="muted">(reference rows only)</span>' : ""} <span class="muted">· ${esc(where)} · ` +
        `check: load ${this.mode === "now" ? "now" : "at peak"} · stress / allowable = u</span></div>${items}</div>`;
    }).join("");
  }
}
