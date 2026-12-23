// TWIN-UI3-A "One canvas": page wiring only. The 3D view (viewer.js) and every window (ws/workstation.js) are the
// shared modules, loaded unchanged: this file moves nothing but the layout. It computes no number: the leaders and
// the camera's re-centring read the viewer's own camera, meshes and part map.
//
//   - focus: a panel's title opens it large on its own side; the trigger and cam sections also move the 3D camera to
//     the viewer's matching preset (Trigger cut-away, Cam), and the camera goes back to Hero on close
//   - the camera frames the free area between the rails (projection centre shifted, an instance patch of the
//     viewer's camera, page-local), so the assembly is not hidden behind the panels
//   - leaders: a hairline from each section to its part in 3D (all curves on hover)
//   - More, drawers, the energy and validation panels, the timeline tray, the phone tabs
//   - ?vacheck=1 writes a JSON self-check into #va-check (read by test_ws_v_a.py)
import * as THREE from "three";
import { initLookUi, bootLook, lookCheck } from "./va_look.js"; // TWIN-UI4-B: theme and effort / materials toggles

const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
const body = document.body;
const phone = () => window.matchMedia("(max-width: 767px)").matches;
const FOCUS_CAM = { "w-sec": "trigger", "w-cam": "cam" };

// ------------------------------------------------------------------ small UI: More, drawers, tray, panels on demand
function toggleMore(open) {
  const pop = $("va-more");
  const on = open ?? pop.hidden;
  pop.hidden = !on;
  $("va-more-btn").classList.toggle("on", on);
  $("va-more-btn").setAttribute("aria-expanded", String(on));
}
$("va-more-btn").addEventListener("click", (e) => { e.stopPropagation(); toggleMore(); });
document.addEventListener("click", (e) => { if (!$("va-more").hidden && !e.target.closest("#va-more")) toggleMore(false); });

document.querySelectorAll(".drawer-btn").forEach((b) => b.addEventListener("click", () => {
  const side = b.dataset.drawer;
  const on = !body.classList.contains(`open-${side}`);
  body.classList.toggle(`open-${side}`, on);
  b.classList.toggle("on", on);
}));

$("ws-shot-toggle").addEventListener("click", () => {
  const on = body.classList.toggle("shot-open");
  $("ws-shot-toggle").classList.toggle("on", on);
  $("ws-shot-toggle").setAttribute("aria-expanded", String(on));
  $("ws-shot-toggle").textContent = on ? "Shot ▾" : "Shot ▴";
});

function showModal(key, on) {
  const el = key === "energy" ? $("ws-energy") : $("ws-matrix");
  const other = key === "energy" ? $("ws-matrix") : $("ws-energy");
  const show = on ?? el.hidden;
  if (show) other.hidden = true;
  el.hidden = !show;
  if (show) addClose(el, () => showModal(key, false));
}
function addClose(el, fn) {
  if (el.querySelector(":scope > .va-close")) return;
  const b = document.createElement("button");
  b.type = "button"; b.className = "va-close"; b.textContent = "Close"; b.addEventListener("click", fn);
  el.prepend(b);
}
// the windows re-render their innerHTML on every answer: keep the close button
for (const id of ["ws-energy", "ws-matrix"]) {
  new MutationObserver(() => { const el = $(id); if (!el.hidden && !phone()) addClose(el, () => { el.hidden = true; }); }).observe($(id), { childList: true });
}
document.querySelectorAll("[data-open]").forEach((b) => b.addEventListener("click", () => { toggleMore(false); showModal(b.dataset.open, true); }));
$("va-hide-panels").addEventListener("click", () => {
  const on = body.classList.toggle("va-bare");
  $("va-hide-panels").textContent = on ? "Show panels" : "Hide panels (3D only)";
  toggleMore(false);
  relayout();
});

// headline numbers: shot energy and bolt speed open the energy split, checks open the validation status
$("ws-headline").addEventListener("click", (e) => {
  const hl = e.target.closest(".hl");
  if (!hl) return;
  const k = [...hl.parentElement.children].indexOf(hl);
  if (phone()) { setTab(k <= 1 ? "energy" : "matrix"); $("va-tabs").scrollIntoView({ behavior: "smooth" }); return; }
  showModal(k <= 1 ? "energy" : "matrix");
});

// ------------------------------------------------------------------ phone tabs
function setTab(t) {
  for (const k of ["sec", "curves", "energy", "matrix"]) body.classList.toggle(`tab-${k}`, k === t);
  document.querySelectorAll("#va-tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === t));
  if (phone()) { $("ws-energy").hidden = t !== "energy"; $("ws-matrix").hidden = t !== "matrix"; }
}
document.querySelectorAll("#va-tabs button").forEach((b) => b.addEventListener("click", () => setTab(b.dataset.tab)));
setTab("sec");

// ------------------------------------------------------------------ focus
const panels = [...document.querySelectorAll(".va-rail .va-p")];
for (const p of panels) {
  const wt = p.querySelector(":scope > .wt");
  if (p.dataset.src) wt.title = `source: ${p.dataset.src} · click to ${"open large / close"}`;
  const x = document.createElement("button");
  x.type = "button"; x.className = "va-x"; x.textContent = "⤢"; x.setAttribute("aria-label", "open large");
  wt.append(x);
  wt.addEventListener("click", () => focusPanel(body.classList.contains("va-focus") && p.classList.contains("va-focused") ? null : p));
  p.addEventListener("mouseenter", () => { hot = p.id; drawLeaders(true); });
  p.addEventListener("mouseleave", () => { hot = null; drawLeaders(true); });
}
let focusCam = null;
function camBtn(name) { return document.querySelector(`#cam-presets [data-cam="${name}"]`); }
// TWIN-CLEAN-UI: only Trigger keeps a button; the other presets (hero = the cube's home) are called directly
function camGo(name) { const b = camBtn(name); if (b) b.click(); else window.PX2V?.camPreset?.(name); }
function layoutFigures() {
  const ws = window.PX2WS;
  if (!ws) return;
  for (const p of Object.values(ws.plots || {})) {
    if (Array.isArray(p)) { for (const x of p) x?.plot?.layout?.(); }
    else p?.layout?.();
  }
  for (const s of Object.values(ws.sec || {})) {
    if (!s) continue;
    if (typeof s.layout === "function") s.layout();
    else { s.top?.layout?.(); s.pins?.layout?.(); }
  }
}
function focusPanel(p) {
  for (const q of panels) { q.classList.remove("va-focused"); const x = q.querySelector(".va-x"); if (x) x.textContent = "⤢"; }
  body.classList.remove("va-focus", "va-focus-l", "va-focus-r");
  if (p) {
    p.classList.add("va-focused");
    p.querySelector(".va-x").textContent = "✕";
    body.classList.add("va-focus", p.closest(".va-left") ? "va-focus-l" : "va-focus-r");
    const cam = FOCUS_CAM[p.id];
    if (cam && !phone()) { camGo(cam); focusCam = cam; }
    else if (focusCam) { camGo("hero"); focusCam = null; }
  } else if (focusCam) { camGo("hero"); focusCam = null; }
  relayout();
  layoutFigures();
}
document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  if (body.classList.contains("va-focus")) focusPanel(null);
  else { $("ws-energy").hidden = true; $("ws-matrix").hidden = true; toggleMore(false); }
});

// ------------------------------------------------------------------ camera: frame the free area between the rails
function freeRect() {
  const W = window.innerWidth, H = window.innerHeight;
  if (phone()) return { x: 0, y: 0, w: W, h: H, W, H, full: true };
  const cs = getComputedStyle(body);
  const px = (v) => parseFloat(cs.getPropertyValue(v)) || 0;
  const edge = px("--edge");
  const lr = $("va-left").getBoundingClientRect(), rr = $("va-right").getBoundingClientRect();
  const visL = getComputedStyle($("va-left")).display !== "none" && lr.width > 0;
  const visR = getComputedStyle($("va-right")).display !== "none" && rr.width > 0;
  const x0 = visL ? lr.right + edge : 0;
  const x1 = visR ? rr.left - edge : W;
  const top = $("va-left").getBoundingClientRect().top || px("--topH");
  const ro = $("ws-readouts").getBoundingClientRect();
  const y1 = ro.height > 0 && ro.top > top ? ro.top - 8 : H - px("--tlH");
  // SQUARE (Gabriel 12-20): with the panels folded, the model is framed right of the FE / effort legend
  let xs = x0;
  if (body.classList.contains("va-square") && !visL) {
    const c = $("ws-contour")?.getBoundingClientRect();
    if (c && c.width > 0 && c.height > 0) xs = Math.max(x0, c.right + 8);
  }
  return { x: xs, y: top, w: Math.max(120, x1 - xs), h: Math.max(120, y1 - top), W, H };
}
let FR = null;
function patchCamera() {
  const V = window.PX2V;
  const cam = V?.camera;
  if (!cam || cam.__va) return !!cam;
  const orig = cam.updateProjectionMatrix.bind(cam);
  cam.updateProjectionMatrix = function () {
    const host = $("view");
    const W = host.clientWidth || window.innerWidth, H = host.clientHeight || window.innerHeight;
    const f = FR;
    if (f && !f.full && W > 0 && H > 0) {
      // the free area is the camera's "full image"; the canvas is a window onto it (three.js view offset)
      this.aspect = f.w / f.h;
      this.view = { enabled: true, fullWidth: f.w, fullHeight: f.h, offsetX: -f.x, offsetY: -f.y, width: W, height: H };
    } else {
      this.aspect = W / H;
      this.view = null;
    }
    orig();
  };
  cam.__va = true;
  return true;
}
function relayoutNow() {
  FR = freeRect();
  if (patchCamera()) { window.PX2V.camera.updateProjectionMatrix(); window.PX2V.requestDraw?.(); }
  drawLeaders(true);
}
function relayout() {
  relayoutNow();
  requestAnimationFrame(relayoutNow); // once more after the browser has laid out a class change
}
// SQUARE (Gabriel 12-20 ~21:20, "Yes, start the square layout"; recording at 1080x1080): a near-square window (aspect
// 0.85-1.2, not a phone) folds the side panels away (a "Panels" button opens them over the view), the model takes the
// square, the legend and the read-outs sit at its edges. Other sizes are unchanged.
const isSquare = () => { const r = window.innerWidth / Math.max(1, window.innerHeight); return !phone() && r >= 0.85 && r <= 1.2; };
function applySquare() {
  const on = isSquare();
  body.classList.toggle("va-square", on);
  if (!on) body.classList.remove("va-sq-open");
  let b = $("va-sq-panels");
  if (!b && on) {
    b = document.createElement("button");
    b.type = "button"; b.id = "va-sq-panels"; b.title = "show / hide the section and curve panels";
    b.addEventListener("click", () => { body.classList.toggle("va-sq-open"); b.textContent = body.classList.contains("va-sq-open") ? "Hide panels" : "Panels"; relayout(); });
    $("cam-presets")?.append(b);
  }
  if (b) { b.hidden = !on; b.textContent = body.classList.contains("va-sq-open") ? "Hide panels" : "Panels"; }
}
applySquare();
window.addEventListener("resize", () => { applySquare(); relayout(); });
new MutationObserver(() => { if (body.classList.contains("va-square")) relayout(); }).observe($("ws-contour"), { childList: true, subtree: true, attributes: false });

// ------------------------------------------------------------------ leaders: panel to part
let hot = null;
let lastSig = "";
const box = new THREE.Box3();
const v3 = new THREE.Vector3();
function anchorPoint(keys) {
  const S = window.PX2V?.S;
  const pm = S?.partmap?.parts;
  if (!pm) return null;
  box.makeEmpty();
  for (const k of keys) for (const n of pm[k]?.nodes || []) { const p = S.byNode[n]; if (p?.mesh?.visible) box.expandByObject(p.mesh); }
  if (box.isEmpty()) return null;
  box.getCenter(v3).project(window.PX2V.camera);
  if (v3.z > 1 || v3.z < -1) return null;
  const host = $("view").getBoundingClientRect();
  return { x: host.left + (v3.x + 1) / 2 * host.width, y: host.top + (1 - v3.y) / 2 * host.height };
}
function drawLeaders(force) {
  const svg = $("va-leaders");
  const V = window.PX2V;
  if (!svg || !V?.ready || phone() || body.classList.contains("va-bare") || body.classList.contains("present")) { if (svg) svg.innerHTML = ""; return; }
  const c = V.camera;
  const sig = [...c.matrixWorld.elements, ...c.projectionMatrix.elements.slice(0, 9), V.S.u, hot, body.className, innerWidth, innerHeight].join(",");
  if (!force && sig === lastSig) return;
  lastSig = sig;
  const out = [];
  for (const p of panels) {
    const keys = (p.dataset.anchor || "").split(",").filter(Boolean);
    if (!keys.length) continue;
    const r = p.getBoundingClientRect();
    if (!r.width || getComputedStyle(p).display === "none") continue;
    const left = !!p.closest(".va-left");
    const always = left || p.classList.contains("va-focused");
    if (!always && hot !== p.id) continue;
    const a = anchorPoint(keys);
    if (!a) continue;
    const x0 = left ? r.right : r.left;
    const y0 = r.top + Math.min(16, r.height / 2);
    const cls = hot === p.id || p.classList.contains("va-focused") ? "hot" : "";
    out.push(`<g class="${cls}" data-p="${p.id}"><line x1="${x0.toFixed(1)}" y1="${y0.toFixed(1)}" x2="${a.x.toFixed(1)}" y2="${a.y.toFixed(1)}"/><circle cx="${a.x.toFixed(1)}" cy="${a.y.toFixed(1)}" r="3.5"/></g>`);
  }
  svg.innerHTML = out.join("");
}
function tick() {
  drawLeaders(false);
  requestAnimationFrame(tick);
}

// ------------------------------------------------------------------ boot
initLookUi();
bootLook(); // TWIN-CLEAN-UI: the saved settings, applied now and again as the viewer and the workstation become ready
if (params.get("perf") === "1") {
  const pop = $("va-more");
  if (pop) {
    const row = document.createElement("div");
    row.className = "va-pg";
    row.id = "va-perf-row";
    row.innerHTML = `<div class="va-pk">Measure</div><div class="va-links"><button type="button" class="va-lk" id="va-perf-measure">Measure (10 s × 4)</button></div>`;
    pop.append(row);
    $("va-perf-measure").addEventListener("click", async () => {
      toggleMore(false);
      const { openPerfMeasureModal } = await import("./perf_real.js");
      await openPerfMeasureModal();
    });
  }
  window.PX2PerfReal = {
    openModal: async (opts) => {
      const { openPerfMeasureModal } = await import("./perf_real.js");
      return openPerfMeasureModal(opts);
    },
    run: async (opts) => {
      const { runRealPerf } = await import("./perf_real.js");
      return runRealPerf(opts);
    },
    lastResult: async () => {
      const { getLastRealPerf } = await import("./perf_real.js");
      return getLastRealPerf();
    },
  };
}
// Gabriel 12-20 ~17:25: no cut-away / hidden-parts notice; the Trigger button is the toggle. Once the cut-away or any
// other means hides a part, it reads "Show all"; a click then shows every part again and gives back "Trigger".
let baseHidden = null;
function hiddenNow() {
  const S = window.PX2V?.S;
  if (!S?.parts) return false;
  baseHidden ||= new Set(S.parts.filter((p) => !p.mesh.visible).map((p) => p.node)); // hidden by the page itself at load
  return S.parts.some((p) => !p.mesh.visible && !baseHidden.has(p.node));
}
function showAll() {
  const V = window.PX2V, S = V.S;
  for (const p of S.parts) if (!p.mesh.visible && !baseHidden.has(p.node)) V.setPartVisible(p, true);
  S.cutaway = null;
  document.querySelectorAll("[data-cam]").forEach((x) => x.classList.remove("on"));
  document.querySelectorAll("#tree li[data-node]").forEach((li) => { const cb = li.querySelector("input"), p = S.byNode[li.dataset.node]; if (cb && p) cb.checked = p.mesh.visible; });
  V.requestDraw?.();
}
function setupShowAll() {
  const b = camBtn("trigger");
  if (!b) return;
  const label = b.textContent, title = b.title;
  const sync = () => {
    const h = hiddenNow();
    b.textContent = h ? "Show all" : label;
    b.title = h ? "show every part again" : title;
    b.dataset.showAll = h ? "1" : "";
  };
  b.addEventListener("click", (e) => {
    if (b.dataset.showAll !== "1" || !e.isTrusted) return; // a scripted click (camGo) still means the close-up
    e.stopImmediatePropagation();
    showAll();
    sync();
  }, true);
  setInterval(sync, 300);
  sync();
}

// GH-TESTS-GREEN: boot() opens the page after at most 60 s, loaded or not. On a machine without a graphics card the load
// takes longer, and a self-check started then read a page with no run in it. A self-check waits for the load itself; how
// long it may take stays the test's own limit. Only with a self-check in the URL: the page a person opens is unchanged.
const SELF_CHECKS = ["vacheck", "lookcheck", "themecheck", "edgecheck", "fecheck", "acccheck", "w2dcheck", "perfcheck"];
async function pageLoaded() {
  while (!(window.PX2V?.ready && body.dataset.wsReady === "1") && !window.PX2V?.error) await new Promise((r) => setTimeout(r, 50));
}

async function boot() {
  for (let k = 0; k < 1200 && !(window.PX2V?.ready && body.dataset.wsReady === "1"); k++) await new Promise((r) => setTimeout(r, 50));
  relayout();
  requestAnimationFrame(tick);
  setupShowAll();
  if (params.has("focus")) {
    const p = $(params.get("focus"));
    if (p && p.classList.contains("va-p")) focusPanel(p);
  }
  if (params.has("tab")) setTab(params.get("tab"));
  body.dataset.vaReady = "1";
  if (SELF_CHECKS.some((k) => params.has(k))) await pageLoaded(); // GH-TESTS-GREEN
  if (params.has("vacheck")) await selfCheck();
  if (params.has("lookcheck")) await lookCheck(params.get("lookcheck")); // TWIN-UI4-B
  if (params.has("themecheck")) await themeCheck(); // TWIN-EDGE
  if (params.has("edgecheck")) await edgeCheck(); // TWIN-EDGE
  if (params.has("fecheck")) await feCheck(); // FE-TEX
  if (params.has("acccheck")) await accCheck(); // VIEW-BLACK
  if (params.has("w2dcheck")) await w2dCheck(); // PERF-W2D
  if (params.has("perfcheck")) await perfCheck(params.get("perfcheck")); // PERF-0
  if (params.has("bootcheck")) await (await import("./boot_check.js")).bootCheck(params.get("bootcheck") || "read"); // TWIN-CLEAN-UI
}

// ------------------------------------------------------------------ TWIN-EDGE: ?themecheck=1 and ?edgecheck=1 (test_va_theme.py, test_va_edge.py)
function putCheck(id, res) {
  let pre = document.getElementById(id);
  if (!pre) { pre = document.createElement("pre"); pre.id = id; pre.hidden = true; body.append(pre); }
  pre.textContent = JSON.stringify(res);
}
async function themeCheck() {
  const black = params.get("themecheck") === "black"; // VIEW-BLACK: ?themecheck=black (test_va_black.py)
  document.querySelector(`#va-theme [data-theme="${black ? "black" : "dark"}"]`).click();
  document.querySelector('#va-colour [data-colour="effort"]').click();
  await new Promise((r) => setTimeout(r, 600));
  const { measureTheme } = await import("./theme_check.js");
  putCheck("va-theme-check", await measureTheme({ body, phone: phone(), black }));
}
async function edgeCheck() {
  const { measureOutlines } = await import("./edge_check.js");
  const out = {};
  for (const theme of ["light", "dark"]) for (const colour of ["effort", "materials"]) {
    document.querySelector(`#va-theme [data-theme="${theme}"]`).click();
    document.querySelector(`#va-colour [data-colour="${colour}"]`).click();
    window.PX2V.setSample(100);
    await window.PX2V.setCameraPreset("hero", 0);
    await new Promise((r) => setTimeout(r, 400));
    out[`${theme}/${colour}`] = measureOutlines();
  }
  putCheck("va-edge-check", out);
}

// ------------------------------------------------------------------ FE-TEX: ?fecheck=1 (test_fe_tex.py)
async function feCheck() {
  const { runFeCheck } = await import("./fe_check.js");
  putCheck("va-fe-check", await runFeCheck());
}

// ------------------------------------------------------------------ VIEW-BLACK: ?acccheck=1 (test_va_black.py)
async function accCheck() {
  const { runAccCheck } = await import("./acc_check.js");
  putCheck("va-acc-check", await runAccCheck());
}

// ------------------------------------------------------------------ PERF-W2D: ?w2dcheck=1 (test_ws2d.py)
async function w2dCheck() {
  const { runW2dCheck } = await import("./w2d_check.js");
  putCheck("va-w2d-check", await runW2dCheck());
}

// ------------------------------------------------------------------ PERF-0: ?perfcheck=1|phone (test_perf.py)
async function perfCheck(mode = "1") {
  const { runPerfCheck } = await import("./perf_check.js");
  putCheck("va-perf-check", await runPerfCheck(mode));
}

// ------------------------------------------------------------------ ?vacheck=1: what the test reads
async function selfCheck() {
  const res = { ws_ready: body.dataset.wsReady, viewer_ready: !!window.PX2V?.ready };
  // timers, not animation frames: a --dump-dom browser runs on virtual time and may never paint a frame
  const frame = () => new Promise((r) => setTimeout(() => { relayoutNow(); r(); }, 120));
  await frame();
  // every function of the workstation: its control is in the page (ids of ws.html)
  // TWIN-CLEAN-UI (Gabriel 12-13): build-3d and btn-fit-sel are gone (the view cube replaces the camera buttons)
  // TWIN-REVIEW-FIX (Gabriel 12-13: the build picker goes): preset-3d left More; presets stay reachable by ?preset= and /api/presets
  const IDS = ["view", "cam-presets", "viewcube", "cube-home", "follow-bolt", "tree", "tree-filter", "part-info", "effort-legend",
    "overlay-toggles", "force-scale", "force-families", "notes", "geom-badge", "mesh-badge", "run-badge", "nv-badge", "ws-headline",
    "ws-section", "ws-m-carriage", "ws-m-pins", "ws-m-cam", "ws-m-link", "ws-p-draw", "ws-p-hand", "ws-p-igl", "ws-p-strain", "ws-p-latch",
    "ws-p-shot", "ws-p-v", "ws-energy", "ws-matrix", "ws-contour", "ws-readouts", "ws-strip", "tl-prev", "tl-play", "tl-next", "tl-speed",
    "tl-loop", "tl-slider", "tl-bands", "tl-chips", "tl-readout", "btn-load", "btn-shoot", "btn-load-shoot", "slowmo", "bolt-gr", "dry-fire",
    "ea-kn", "ws-caption", "cutaway", "selftest"];
  res.missing_ids = IDS.filter((id) => !$(id));
  res.has_looks = document.querySelectorAll("button[data-look]").length === 0 && document.querySelectorAll("button[data-view]").length === 0; // TWIN-CLEAN-UI: no look toggle, no orthographic buttons
  // 2D and 3D together by default: the canvas and the sections are on screen, side by side
  const vis = (el) => { const r = el.getBoundingClientRect(); return r.width > 40 && r.height > 40 && getComputedStyle(el).display !== "none"; };
  const canv = $("view").querySelector("canvas");
  res.view_css = canv ? [canv.clientWidth, canv.clientHeight] : null;
  res.inner = [document.documentElement.clientWidth, document.documentElement.clientHeight]; // without a scrollbar
  res.phone = phone();
  res.sections_visible = ["w-sec", "w-carr", "w-pins", "w-cam", "w-link"].filter((id) => vis($(id))).length;
  res.curves_visible = ["w-draw", "w-hand", "w-igl", "w-strain", "w-latch", "w-shot", "w-v"].filter((id) => vis($(id))).length;
  // the windows drew something: count non-blank pixels of each panel's canvases
  const inked = (id) => {
    let n = 0;
    for (const c of $(id).querySelectorAll("canvas")) {
      try {
        const g = c.getContext("2d");
        if (!g || !c.width || !c.height) continue;
        const d = g.getImageData(0, 0, c.width, c.height).data;
        for (let i = 3; i < d.length; i += 4 * 7) if (d[i] > 0) n++;
      } catch { /* a WebGL canvas */ }
    }
    return n;
  };
  res.inked = Object.fromEntries(["ws-section", "ws-m-carriage", "ws-m-pins", "ws-m-cam", "ws-m-link", "ws-p-draw", "ws-p-hand", "ws-p-igl", "ws-p-strain", "ws-p-latch", "ws-p-shot", "ws-p-v"]
    .filter((id) => vis($(id))).map((id) => [id, inked(id)])); // the phone shows one group at a time
  res.readouts = $("ws-readouts").querySelectorAll(".ro").length;
  res.headline = $("ws-headline").querySelectorAll(".hl").length;
  // smallest HTML text on the main screen (canvas figure text is the shared plot code's, not counted)
  let minPx = 99, minWhere = "";
  const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT);
  for (let t = walker.nextNode(); t; t = walker.nextNode()) {
    if (!t.textContent.trim()) continue;
    const el = t.parentElement;
    if (!el || el.closest("[hidden], .va-pop, .va-drawer, .va-tray, #va-check, #selftest, script, style, #labels, #load-card, #ws-caption")) continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height || r.bottom < 0 || r.top > innerHeight) continue;
    const s = getComputedStyle(el);
    if (s.display === "none" || s.visibility === "hidden" || s.opacity === "0") continue;
    let hiddenAnc = false;
    for (let a = el; a && a !== body; a = a.parentElement) { const sa = getComputedStyle(a); if (sa.display === "none" || sa.visibility === "hidden" || sa.opacity === "0") { hiddenAnc = true; break; } }
    if (hiddenAnc) continue;
    const fs = parseFloat(s.fontSize);
    if (fs === 0) continue; // text hidden on purpose (the phone's band names)
    if (fs < minPx) { minPx = fs; minWhere = `${el.tagName.toLowerCase()}${el.id ? "#" + el.id : ""}.${el.className}: ${t.textContent.trim().slice(0, 30)}`; }
  }
  res.min_text_px = minPx;
  res.min_text_where = minWhere;
  // nothing floats on top of another floating thing on the main screen
  const rects = ["va-left", "va-right", "ws-readouts"].map((id) => [id, $(id).getBoundingClientRect()]).filter(([, r]) => r.width > 0);
  const ov = [];
  for (let i = 0; i < rects.length; i++) for (let j = i + 1; j < rects.length; j++) {
    const [a, ra] = rects[i], [b, rb] = rects[j];
    if (ra.left < rb.right - 1 && rb.left < ra.right - 1 && ra.top < rb.bottom - 1 && rb.top < ra.bottom - 1) ov.push(`${a}/${b}`);
  }
  res.overlaps = ov;
  res.free = FR ? [Math.round(FR.x), Math.round(FR.y), Math.round(FR.w), Math.round(FR.h)] : null;
  res.view_offset = !!window.PX2V.camera.view?.enabled;
  res.leaders = $("va-leaders").querySelectorAll("line").length;
  // the cursor still drives the windows: move it and see the trigger section redraw
  const before = inked("ws-section");
  const u0 = window.PX2V.S.u;
  window.PX2V.setU(0.62);
  await frame();
  res.scrub_moved = Math.abs(window.PX2V.S.u - u0) > 1e-6;
  res.scrub_section_inked = inked("ws-section") > 0 && before > 0;
  // focus the trigger section: it opens large, the camera goes to the Trigger preset, Escape closes it
  if (!phone()) {
    const w0 = $("w-sec").getBoundingClientRect().width;
    $("w-sec").querySelector(".wt").click();
    await new Promise((r) => setTimeout(r, 400));
    await frame();
    res.focus_width = [Math.round(w0), Math.round($("w-sec").getBoundingClientRect().width)];
    res.focus_cam_on = camBtn("trigger")?.classList.contains("on") ?? null;
    res.focus_others_hidden = ["w-carr", "w-pins", "w-cam", "w-link"].every((id) => !vis($(id)));
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    await frame();
    res.unfocus_ok = !body.classList.contains("va-focus") && vis($("w-carr"));
  }
  // the headline's checks open the validation status
  if (!phone()) {
    const hls = $("ws-headline").querySelectorAll(".hl");
    if (hls[2]) hls[2].click();
    res.matrix_opens = !$("ws-matrix").hidden && $("ws-matrix").querySelectorAll("tr").length > 2;
    $("ws-matrix").hidden = true;
  }
  res.pass = !res.missing_ids.length && res.has_looks && res.viewer_ready && res.ws_ready === "1" && res.min_text_px >= 13
    && res.sections_visible === 5 && Object.keys(res.inked).length >= 5 && Object.values(res.inked).every((n) => n > 0) && res.readouts >= 12 && res.headline === 5
    && res.scrub_moved && (phone() || (res.curves_visible === 7 && !res.overlaps.length && res.view_offset && res.leaders >= 3
      && res.focus_width[1] > res.focus_width[0] * 1.5 && res.focus_cam_on && res.focus_others_hidden && res.unfocus_ok && res.matrix_opens));
  $("va-check").textContent = JSON.stringify(res);
}

boot().catch((err) => { console.error(`TWIN-UI3-A: ${err && err.stack ? err.stack : err}`); body.dataset.vaReady = "error"; });
