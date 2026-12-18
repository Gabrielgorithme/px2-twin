// TWIN-UI3-B "instrument grid": the tile headers, pages, focus and menus of ws_v/b/index.html.
// The windows themselves are the shared workstation's (ws/workstation.js, viewer.js), read-only. This file only reads
// the payload the workstation already holds (window.PX2WS.P) and shows one value per tile at the cursor: the same
// payload sample the windows draw (sampleValue), never a new number. Static tiles show a payload field as it is.
import { sampleValue, fmt, CHANNELS } from "/web/3d/ws/series.js";

const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
const PHASE_LABEL = { return: "rest", catch: "catch", draw: "draw", latch: "latch", stow: "stow", trigger_pull: "trigger pull", release: "release", launch: "launch", after_shot: "after shot" };
const DIGITS = { strain: 3, pF: 1, pR: 1, v: 1, finger: 1, hand: 1 };

// ------------------------------------------------------------------ tiles: pages and their headline values
const tiles = [...document.querySelectorAll(".tile[data-pages]")].map((el) => {
  const pages = el.dataset.pages.split("|").map((p) => { const [win, tab, key, sub] = p.split(":"); return { win, tab, key, sub }; });
  const th = document.createElement("header");
  th.className = "th";
  const tabs = pages.length > 1 ? `<div class="tabs" role="tablist">${pages.map((p, k) => `<button type="button" role="tab" data-k="${k}">${p.tab}</button>`).join("")}</div>` : "";
  th.innerHTML = `<div class="th-l"><span class="th-k"></span><span class="th-big"><b>—</b><i></i><small></small></span></div>
    <div class="th-r">${tabs}<button type="button" class="th-x" data-focus="${el.id}" title="enlarge (Esc to come back)" aria-label="enlarge">⤢</button></div>`;
  el.prepend(th);
  const t = { el, pages, k: 0, kEl: th.querySelector(".th-k"), big: th.querySelector(".th-big b"), unit: th.querySelector(".th-big i"), sub: th.querySelector(".th-big small") };
  th.querySelectorAll(".tabs button").forEach((b) => b.addEventListener("click", () => setPage(t, +b.dataset.k)));
  setPage(t, 0);
  return t;
});
const tileOf = (id) => tiles.find((t) => t.el.id === id);

function setPage(t, k) {
  t.k = k;
  t.pages.forEach((p, j) => $(p.win)?.classList.toggle("on", j === k));
  t.el.querySelectorAll(".tabs button").forEach((b, j) => { b.classList.toggle("on", j === k); b.setAttribute("aria-selected", j === k); });
  const p = t.pages[k];
  const w = $(p.win);
  const title = w?.querySelector(":scope > .wt");
  // the window's own title becomes the tile label; its source line moves to the tooltip
  t.kEl.textContent = title ? title.childNodes[0].textContent.trim() : (w?.querySelector(".wshead")?.childNodes[0]?.textContent.trim() || p.tab);
  t.kEl.title = title?.querySelector(".ws-src")?.textContent || "";
  t.el.dataset.page = p.win;
  headline(t);
}

// TOY-2D: in Play the tiles show Play's live sample (index 0 of its one-sample payload), never the timeline's
let LIVE = null;
const valueAt = (P, i, key) => (LIVE ? window.PX2WS?.liveValue?.(LIVE.samples[0], key) ?? null : sampleValue(P, i, key));
function cursorIndex() {
  if (LIVE) return 0;
  try { return window.PX2V?.sampleIndex ? window.PX2V.sampleIndex() : null; } catch (e) { return null; }
}

// TOY-2D: text written only when it changes (Play writes every drawn frame; the timeline as before)
function setText(e, v) { if (e.textContent !== v) e.textContent = v; }
function show(t, val, unit, sub, cls) {
  setText(t.big, val);
  setText(t.unit, unit || "");
  setText(t.sub, sub || "");
  t.el.classList.toggle("nv", cls === "nv");
  t.el.classList.toggle("held", cls === "held");
}

function headline(t) {
  const P = window.PX2WS?.P;
  const p = t.pages[t.k];
  if (!P) return show(t, "—", "", "loading");
  const i = cursorIndex();
  if (p.key === "boltJ") {
    const j = P.shot?.row?.exit_partition_J?.bolt_J;
    return typeof j === "number" ? show(t, fmt(j, 2), "J", `${p.sub} · of ${fmt(P.shot.E_shot_J, 2)} J`) : show(t, "—", "", P.shot?.mode === "dry_fire" ? "dry fire: no bolt" : "no shot in this answer", "nv");
  }
  if (p.key === "audited") {
    const sims = Object.values(P.validation?.sims || {});
    const st = (s) => (typeof s === "string" ? s : s?.status || "");
    const n = sims.filter((s) => /^audited$/i.test(st(s))).length;
    return show(t, `${n}/${sims.length}`, "", `${p.sub} · 0 measured`);
  }
  if (i === null) return show(t, "—", "", "no sample", "nv");
  if (p.key === "pos") { // where the cycle is: draw during cocking, time after release
    const tt = valueAt(P, i, "t");
    if (tt) return show(t, fmt(tt.value * 1000, 2), "ms", "since release");
    const d = valueAt(P, i, "draw");
    return d ? show(t, fmt(d.value, 1), "mm", "draw") : show(t, "—", "", "no draw value now", "nv");
  }
  const r = valueAt(P, i, p.key);
  const unit = CHANNELS[p.key]?.[2] || "";
  if (!r) return show(t, "—", unit, `${p.sub} · no value now`, "nv");
  const held = r.basis !== "sim";
  show(t, fmt(r.value, DIGITS[p.key] ?? null), unit, held ? `${p.sub} · ${r.basis}` : p.sub, held ? "held" : "");
}

function phaseHead() {
  const P = window.PX2WS?.P;
  const i = cursorIndex();
  const s = P && i !== null ? P.samples?.[i] : null;
  if (LIVE) { // TOY-2D: Play has contact states, not timeline phases
    const h = LIVE.samples[0].string_holder;
    setText($("vb-phase"), "Play");
    setText($("vb-phase-sub"), `live · ${h && typeof h === "object" ? h.value : h ?? ""}`);
    $("t-view").classList.remove("nv");
    return;
  }
  $("vb-phase").textContent = s ? PHASE_LABEL[s.phase] || s.phase : "—";
  $("vb-phase-sub").textContent = s ? (s.simulated ? "simulated" : "not simulated") : "";
  $("t-view").classList.toggle("nv", !!s && !s.simulated);
}

let lastI = -1;
function onFrame(force) {
  const i = cursorIndex();
  if (!force && i === lastI) return;
  lastI = i;
  phaseHead();
  tiles.forEach(headline);
}

// ------------------------------------------------------------------ focus: one tile large, the 3D view beside it
const grid = $("vb-grid");
function focus(id) {
  const cur = grid.dataset.focus || "";
  const next = !id || id === cur ? "" : id;
  document.querySelectorAll(".tile.is-focus").forEach((e) => e.classList.remove("is-focus"));
  if (next) { grid.dataset.focus = next; $(next).classList.add("is-focus"); } else delete grid.dataset.focus;
  document.querySelectorAll(".th-x").forEach((b) => { const on = b.dataset.focus === next; b.textContent = on ? "✕" : "⤢"; b.title = on ? "back to the grid (Esc)" : "enlarge (Esc to come back)"; });
}
document.addEventListener("click", (e) => {
  const b = e.target.closest(".th-x");
  if (b) focus(b.dataset.focus);
});
document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  if (grid.dataset.focus) focus("");
  document.querySelectorAll("details.pop[open]").forEach((d) => (d.open = false));
});
// a double click on a tile header enlarges it too
document.querySelectorAll(".tile > .th").forEach((h) => h.addEventListener("dblclick", (e) => { if (!e.target.closest("button,select,summary,a")) focus(h.parentElement.id); }));

// ------------------------------------------------------------------ menus, drawers, shot panel
document.querySelectorAll("details.pop").forEach((d) => d.addEventListener("toggle", () => {
  if (d.open) document.querySelectorAll("details.pop[open]").forEach((o) => { if (o !== d) o.open = false; });
}));
document.addEventListener("pointerdown", (e) => {
  if (!e.target.closest("details.pop")) document.querySelectorAll("details.pop[open]").forEach((d) => (d.open = false));
  if (document.body.classList.contains("shot-open") && !e.target.closest(".vb-foot")) setShot(false);
});
function setShot(on) {
  document.body.classList.toggle("shot-open", on);
  $("ws-shot-toggle").classList.toggle("on", on);
  $("ws-shot-toggle").textContent = on ? "Shot ▾" : "Shot ▴";
}
$("ws-shot-toggle").addEventListener("click", () => setShot(!document.body.classList.contains("shot-open")));
document.querySelectorAll(".drawer-btn").forEach((b) => b.addEventListener("click", () => {
  const side = b.dataset.drawer;
  const on = !document.body.classList.contains(`open-${side}`);
  document.body.classList.toggle(`open-${side}`, on);
  b.classList.toggle("on", on);
}));
// present / record links keep the build
const build = params.get("build") || "p2_pick";
document.querySelectorAll("#present-links a").forEach((a) => { a.href = `?build=${encodeURIComponent(build)}${a.dataset.q ? `&${a.dataset.q}` : ""}`; });
$("lnk-classic").href = `/web/3d/ws.html?build=${encodeURIComponent(build)}`;
// phone: the camera presets move from the 3D tile header into its View menu (no room for five buttons there)
const phone = matchMedia("(max-width: 767px)");
const camHome = $("cam-presets").parentElement, camNext = $("cam-presets").nextSibling;
function placeCams() {
  if (phone.matches) $("pop-view").querySelector(".pop-body").prepend($("cam-presets"));
  else camHome.insertBefore($("cam-presets"), camNext);
}
phone.addEventListener("change", placeCams);
placeCams();

// ------------------------------------------------------------------ presentation and record: the windows as in ws.html
// (workstation.js sets body.present-*; b.css lays the windows out; the read-outs go back over the 3D view)
async function boot() {
  for (let k = 0; k < 600 && !(window.PX2V?.S?.hooks && window.PX2WS); k++) await new Promise((r) => setTimeout(r, 25));
  const S = window.PX2V.S;
  if (document.body.classList.contains("present")) {
    document.querySelector("#w-view .ws-view").append($("ws-readouts"));
    document.body.classList.add("vb-present");
  }
  S.hooks.frame.push(() => { if (!LIVE) onFrame(false); });
  if (S.hooks.live) S.hooks.live.push((p) => { // TOY-2D: Play's live sample; null when Play ends
    LIVE = p;
    if (p) { lastI = -1; phaseHead(); tiles.forEach(headline); } else lastI = -1;
  });
  S.hooks.payload.push(() => setTimeout(() => onFrame(true), 0));
  for (let k = 0; k < 1200 && !window.PX2WS.P; k++) await new Promise((r) => setTimeout(r, 50));
  tiles.forEach((t) => setPage(t, t.k)); // energy / matrix titles exist once the panels are rendered
  onFrame(true);
  const f = params.get("focus");
  if (f && $(`t-${f}`)) focus(`t-${f}`);
  document.body.dataset.vbReady = "1";
}
window.PX2B = { focus: (id) => focus(id ? (id.startsWith("t-") ? id : `t-${id}`) : ""), page: (id, k) => setPage(tileOf(id.startsWith("t-") ? id : `t-${id}`), k), tiles };
boot().catch((err) => { console.error(`TWIN-UI3-B boot: ${err && err.stack ? err.stack : err}`); document.body.dataset.vbReady = "error"; });
