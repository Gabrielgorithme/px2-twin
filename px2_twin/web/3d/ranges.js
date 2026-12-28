// TWIN-RANGES: the likely range of a main output, shown when its number is clicked, and the readings taken on the real bow.
//
// Nothing shows at rest: no mark, no colour, no space taken. A click (or Enter) on a number that has a range opens one small
// note beside it: the likely value, the low and high end, the input that moves it most. Click elsewhere or Escape: gone.
// Every number is copied from /api/twin/ranges (data/twin/output_ranges.json, docs/twin/RANGES/study.py); the only
// arithmetic is the difference between a reading and the page's own value, in %.
import { provChip } from "./overlays.js";
import { readChannels, pairs } from "./ws/series.js";

// a clicked number -> the output it stands for
const HUD = { draw_force: "latch_force", hand_force: "hand_force", stored_energy: "stored_energy", shot_energy: "stored_energy", bolt_speed: "bolt_speed",
  best_speed: "bolt_speed", kinetic_energy: "bolt_energy", best_energy: "bolt_energy", strain: "limb_strain" };
const RO = { F: "latch_force", hand: "hand_force", strain: "limb_strain", E: "stored_energy", v: "bolt_speed" };
const HEAD = ["stored_energy", "bolt_speed"]; // the first two headline numbers
const HOSTS = "#hud-body tr[data-hud], #ws-readouts .ro[data-k], #ws-headline .hl, #ws-bolt-energy, #ws-bolt-best";
const DIGITS = { N: 0, J: 1, "%": 3, "m/s": 1 };

export function outputOf(el) {
  const h = el?.closest?.(HOSTS);
  if (!h) return null;
  const key = h.dataset.hud ? HUD[h.dataset.hud] : h.dataset.k ? RO[h.dataset.k] : h.classList.contains("hl") ? HEAD[[...h.parentElement.children].indexOf(h)] : "bolt_energy";
  return key ? { host: h, key } : null;
}

const esc = (t) => String(t ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const num = (v, unit) => v.toFixed(DIGITS[unit] ?? 2);
const signed = (v, unit) => { const t = num(Math.abs(v), unit); return Number(t) === 0 ? "0" : `${v > 0 ? "+" : "−"}${t}`; };

// The stored range that belongs to this answer, or why there is none. shot: { bolt_gr, ea_kN, mode, E_shot_J } of the answer.
export function rangeFor(key, R, shot) {
  if (!R) return { why: "No range has been worked out for this build." };
  const e = shot?.E_shot_J, e0 = R.outputs.stored_energy.value;
  if (typeof e === "number" && Math.abs(e / e0 - 1) > 0.005) return { why: `The bow has changed since the ranges were worked out (shot energy ${e0.toFixed(2)} J then, ${e.toFixed(2)} J now). Run ${R.command} again.` };
  if (key !== "bolt_speed" && key !== "bolt_energy") return { o: R.outputs[key] };
  if (shot?.mode === "dry_fire") return { why: "A dry fire has no bolt." };
  if (shot && shot.ea_kN !== R.ea_kN) return { why: `The range is worked out for the build's own cord, ${R.ea_kN} kN; this shot uses ${shot.ea_kN} kN.` };
  const o = R.outputs[`${key}_${shot?.bolt_gr}`];
  return o ? { o } : { why: "The range is worked out for the 154, 190, 250 and 400 gr bolts only." };
}

// The page's own draw force at a draw length: the first time the string gets there on the way out, string on the carriage
// hooks (the nut's own curve differs a little at full draw), straight line between the timeline's samples, or null. The
// 'draw' phase ends where the hand-over zone starts (103 mm); the rest of the pull to full draw is in the 'latch' phase.
export function curveAt(P, mm) {
  const c = pairs(readChannels(P), "draw", "F", ["draw", "latch"]);
  for (let i = 1; i < c.x.length; i++) {
    const a = c.x[i - 1], b = c.x[i];
    if (b !== a && (mm - a) * (mm - b) <= 0) return c.y[i - 1] + ((mm - a) / (b - a)) * (c.y[i] - c.y[i - 1]);
  }
  return null;
}

// The readings that belong to an output: { text, value, page, diff_pct }; diff_pct against the page's own value
export function readingsFor(key, M, o, P) {
  const out = [];
  for (const p of M?.points || []) {
    let value, page = null, unit, at = "", than = "the page";
    if (key === "latch_force" && p.kind === "draw_force") {
      value = p.force_N; unit = "N"; page = curveAt(P, p.draw_mm); at = ` at ${p.draw_mm} mm${p.way === "let_down" ? ", letting down" : ""}`; than = "the page's pull curve, string on the hooks";
    } else if (key === "hand_force" && p.kind === "hand_force") {
      value = p.force_N; unit = "N"; page = o?.value ?? null;
    } else if (key === "bolt_speed" && p.kind === "bolt_speed" && p.bolt_gr === o?.bolt_gr) {
      value = p.speed_mps; unit = "m/s"; page = o.value;
    } else continue;
    const diff = page ? 100 * (value / page - 1) : null;
    out.push({ value, page, diff_pct: diff, text: `${num(value, unit)} ${unit}${at}${diff === null ? "" : `, ${signed(diff, "m/s")} % from ${than}`} (${p.tool}, ${p.date})` });
  }
  return out;
}

// TWIN-LABELS-2: the rows that show all the energy in the limbs, not the shot's share above rest (Play's own row does)
const showsTotal = (host) => host.dataset.k === "E" || (host.dataset.hud === "stored_energy" && /\(limbs\)/.test(host.querySelector("th")?.textContent || ""));
function totalLine(P) {
  const rest = P?.samples?.find((s) => s.segment === "rest")?.scalars?.limb_energy_J?.value, shot = P?.shot?.E_shot_J;
  const some = typeof rest === "number" ? `, ${rest.toFixed(2)} J of it` : ", some of it";
  return `<div>This row counts all the energy in the limbs${some} already there at rest. The shot gets only what is above rest, in the limbs and the string${typeof shot === "number" ? `: ${shot.toFixed(2)} J` : ""}.</div>`;
}

export function noteHtml(key, data, P, total = false) {
  const { o, why } = rangeFor(key, data.ranges, P?.shot);
  const read = readingsFor(key, data.measured, o, P).map((r) => `<div class="rg-m">${esc(r.text)} ${provChip("measured")}</div>`).join("");
  const bad = (data.measured?.problems || []).map((t) => `<div class="rg-s">Measured points: ${esc(t)}</div>`).join("");
  const all = total ? totalLine(P) : "";
  if (!o) return `${all}<div class="rg-s">${esc(why)}</div>${read}${bad}`;
  const n = (v) => num(v, o.unit);
  const span = (a, b) => `${signed(Math.min(a, b), o.unit)} to ${signed(Math.max(a, b), o.unit)} ${o.unit}`;
  const rows = o.contributors.map((c) => {
    const s = [c.low, c.best, c.high];
    return `<tr><td>${esc(c.name)}</td><td>${span(Math.min(...s), Math.max(...s))}</td></tr>`;
  }).join("");
  const upper = key === "bolt_speed" || key === "bolt_energy" ? ", the shot model's upper estimate" : "";
  return `<div class="rg-t">${esc(o.title)}</div>${all}
    <div>likely <b>${n(o.low)} to ${n(o.high)} ${esc(o.unit)}</b>, middle ${n(o.likely)} ${provChip(o.label)}</div>
    <div>the page's value${total ? " for the shot" : ""}: ${n(o.value)} ${esc(o.unit)}${upper} ${provChip("simulated")}</div>
    <div>moved most by: ${esc(o.largest_name)}, ${span(o.largest_low, o.largest_high)}</div>${read}
    <details><summary>every cause</summary><table>${rows}</table></details>
    <div class="rg-s">About 2 chances in 3, not a worst case and not a pass or fail.</div>${bad}`;
}

const CSS = `.rg-note { position: fixed; z-index: 60; width: max-content; max-width: min(380px, calc(100vw - 16px)); max-height: 60vh; overflow: auto; box-sizing: border-box; padding: 8px 10px;
  background: var(--pan2, var(--panel, #fff)); color: var(--ink, var(--fg, #1d2228)); border: 1px solid var(--hair, var(--line, #ccc)); border-radius: 3px;
  font: 13px/1.45 "Segoe UI", system-ui, sans-serif; }
.rg-note .rg-t { font-weight: 600; } .rg-note .rg-s { color: var(--mut, var(--muted, #5a636e)); } .rg-note summary { cursor: pointer; }
.rg-note td { padding: 1px 10px 1px 0; vertical-align: top; } .rg-note td + td { white-space: nowrap; }`;

let data = null; // the endpoint's answer, once fetched
let note = null;
export const rangesData = () => data;

let asked = null;
// one request per page, shared by the viewer (the notes) and the workstation (the readings on the draw curve)
export function loadRanges(build) {
  asked ||= fetch(`/api/twin/ranges?build=${encodeURIComponent(build)}`).then(async (r) => {
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return (data = await r.json());
  }).catch((err) => { console.warn(`TWIN-RANGES: ${err}`); return null; });
  return asked;
}
// the readings to draw over the draw curve (Plot points): empty while there are none
export const drawPoints = () => (data?.measured?.points || []).filter((p) => p.kind === "draw_force").map((p) => ({ x: p.draw_mm, y: p.force_N, hollow: p.way === "let_down" }));

export function closeNote() {
  note?.remove();
  note = null;
}

function openNote(host, key, P) {
  if (data) toggleNoteAt(host, key, () => noteHtml(key, data, P, showsTotal(host)));
  else closeNote();
}
// the note beside `host`, or none if it is the one showing
export function toggleNoteAt(host, key, html) {
  const same = note?.dataset.key === key && note.dataset.at === hostId(host);
  closeNote();
  if (same) return;
  if (!document.getElementById("rg-css")) document.head.append(Object.assign(document.createElement("style"), { id: "rg-css", textContent: CSS }));
  note = Object.assign(document.createElement("div"), { className: "rg-note", innerHTML: html() });
  note.setAttribute("role", "note");
  note.dataset.key = key;
  note.dataset.at = hostId(host);
  document.body.append(note);
  const a = host.getBoundingClientRect(), b = note.getBoundingClientRect();
  const below = a.bottom + 6 + b.height <= innerHeight - 8;
  note.style.left = `${Math.max(8, Math.min(a.left, innerWidth - b.width - 8))}px`;
  note.style.top = `${Math.max(8, below ? a.bottom + 6 : a.top - 6 - b.height)}px`;
}
const hostId = (h) => h.id || h.dataset.hud || h.dataset.k || `hl${[...h.parentElement.children].indexOf(h)}`;

// getPayload: the answer the page shows now (Play's own while Play is on)
export function wireRanges(getPayload) {
  document.addEventListener("click", (e) => {
    if (e.target.closest(".rg-note, .acc-mark[data-rg]")) return; // a mark with data-rg opens and closes this note itself
    const t = e.target.closest("a, button, .acc-mark") ? null : outputOf(e.target); // links and the ≈ marks keep their own click
    if (t) openNote(t.host, t.key, getPayload());
    else closeNote();
  }, true); // capture: a number whose own click stops the event still explains itself
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeNote(); });
}
