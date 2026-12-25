// TWIN-UI4-B: the look toggles of the one-canvas workstation (Gabriel 12-05). Imported by a.js; page-local.
//   - Theme: Light / Dark. Dark is an engineering-software dark grey (no neon, no glow): the chrome, the panels, the
//     3D viewport and (TWIN-EDGE, Gabriel 12-05) every 2D figure go dark; the figures read one paint theme
//     (ws/theme.js), the effort colours stay the legend's.
//   - Colour: Effort / Materials. Materials switches the effort colours off and shows the realistic look, whose
//     materials come from the CAD (looks.js REAL_MATERIALS: 6061 / 7075 aluminium, alloy steel, iglidur W300, black
//     PLA, limbs black). It is the same switch as the Inspect drawer's "Effort colours" overlay, kept in step.
//   - VIEW-BLACK (Gabriel 12-08, OLED): Black is Dark with every background at true black (#000000): page, panels,
//     3D viewport, 2D figure paper (ws/theme.js PAPER_BLACK). The body carries both va-dark and va-black, so every
//     dark rule applies and a.css swaps only the surfaces.
//   - GPU-3, FE picture choices under Colour, off by default (Gabriel 12-09: the look is locked at tag
//     twin-look-2026-12-09, any visual change is an option): "Smooth band edges" (half a pixel of blend each side
//     of a band edge) and "Legend-true colours" (FE colours unlit and not tone mapped, so a pixel is its legend swatch).
//     Remembered ("px2.va.feedge", "px2.va.fetrue"). TWIN-CLEAN-UI (Gabriel 12-13: "Fade support interface I'm not
//     sure I'm interested in that either, the interface should be clean"): the "Fade support artefacts" row is gone
//     (its default was off, so the picture is unchanged; fe_stress.js keeps setFadeHeld for the FE self-check).
//   - TWIN-CLEAN-UI (Gabriel 12-13: "at startup the settings aren't respected ... gets only updated when I click the
//     option again"): applyAll() runs every setter with the current choice, the same code as a click. Before, the
//     page applied the saved choices once, after waiting at most 60 s for the viewer and the workstation; on a slow
//     load (the API warming a build) the setters ran before the viewer existed and did nothing, and the workstation's
//     light background then replaced the theme's. Now applyAll() runs at load and again at each readiness step
//     (viewer ready, workstation ready), and the workstation leaves the background to this page (LookManager.bgOwner).
// Both choices are remembered in localStorage ("px2.va.theme", "px2.va.colour"). ?theme=dark|black|light and
// ?colour=effort|materials override them for one visit (screenshots, links) without being remembered.
import * as THREE from "three";
import { setPaintTheme } from "../../ws/theme.js"; // TWIN-EDGE: the 2D figures read this one setting

const KEY_THEME = "px2.va.theme";
const KEY_COLOUR = "px2.va.colour";
const KEY_MESHEDGE = "px2.va.meshedge"; // TWIN-GAB4
const KEY_OUTLINES = "px2.va.outlines"; // TWIN-EDGE
const KEY_FETRUE = "px2.va.fetrue"; // GPU-3
const KEY_FEEDGE = "px2.va.feedge"; // GPU-3
const params = new URLSearchParams(location.search);
const body = document.body;

const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode: not remembered */ } },
};

export const look = { theme: "light", colour: "effort", fescale: "margin", mesh: "off", meshedge: "auto", outlines: "on", feedge: "off", fetrue: "off", lightBg: null, darkBg: null, blackBg: null };

function gradientTex(top, bottom) {
  const c = document.createElement("canvas");
  c.width = 4; c.height = 256;
  const g = c.getContext("2d");
  const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, top);
  gr.addColorStop(1, bottom);
  g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function seg(label, key, opts, current, onPick) {
  const row = document.createElement("div");
  row.className = "va-pg";
  row.innerHTML = `<div class="va-pk">${label}</div><div class="seg" role="group" aria-label="${label}" id="va-${key}">` +
    opts.map(([v, t, tip]) => `<button type="button" data-${key}="${v}" title="${tip}">${t}</button>`).join("") + "</div>";
  row.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => onPick(b.dataset[key], true)));
  return row;
}
function mark(key, v) {
  document.querySelectorAll(`#va-${key} button`).forEach((b) => b.classList.toggle("on", b.dataset[key] === v));
}

export function setTheme(t, remember = false) {
  look.theme = t === "dark" ? "dark" : t === "black" ? "black" : "light";
  const dark = look.theme !== "light";
  body.classList.toggle("va-dark", dark);
  body.classList.toggle("va-black", look.theme === "black");
  document.documentElement.classList.toggle("va-black", look.theme === "black"); // the page behind the body
  document.documentElement.style.colorScheme = dark ? "dark" : "light";
  setPaintTheme(look.theme === "black" ? "black" : dark); // TWIN-EDGE: sections, plots and their legends redraw in the same theme
  mark("theme", look.theme);
  if (remember) store.set(KEY_THEME, look.theme);
  const V = window.PX2V;
  const L = V?.S?.looks;
  if (L) {
    L.bgOwner = "va"; // TWIN-CLEAN-UI: the workstation's lightViewport no longer replaces the theme's background
    if (!look.lightBg) { const l = gradientTex("#fbfcfd", "#dde1e6"); look.lightBg = { realistic: l }; } // the workstation's light ramp, same stops
    if (!look.darkBg) { const d = gradientTex("#2a2f36", "#121519"); look.darkBg = { realistic: d }; }
    if (!look.blackBg) { const k = gradientTex("#000000", "#000000"); look.blackBg = { realistic: k }; } // VIEW-BLACK
    L.bg = look.theme === "black" ? look.blackBg : look.theme === "dark" ? look.darkBg : look.lightBg;
    V.setLook?.(V.S.look);
    V.requestDraw?.();
  }
}

export function setColour(c, remember = false) {
  look.colour = c === "materials" ? "materials" : c === "fe" ? "fe" : "effort";
  body.classList.toggle("va-mat", look.colour === "materials");
  body.classList.toggle("va-fe", look.colour === "fe");
  mark("colour", look.colour);
  if (remember) store.set(KEY_COLOUR, look.colour);
  const V = window.PX2V;
  if (!V?.overlays) return;
  const by = { startup: !remember };
  V.overlays.setEnabled("stress", look.colour === "effort" || look.colour === "fe", by);
  if (V.overlays.state.fe_stress) V.overlays.setEnabled("fe_stress", look.colour === "fe", by);
  // TWIN-GAB4: the FE mesh follows the mode (overlays.js followsMode): show its new state on the Mesh row
  const meshNow = V.overlays.state.fe_mesh?.enabled ? "on" : "off";
  if (meshNow !== look.mesh) { look.mesh = meshNow; markMesh(); }
}

// VIEW-MESH: the solved FE mesh edges (fe_mesh.js), off by default and not remembered: the mesh files are fetched
// only when it is turned on. The Inspect drawer's "FE mesh" overlay checkbox is the same switch.
// TWIN-GAB5 (Gabriel 12-12, "mesh could have Off/auto/black/white instead of separating on/off from the colors"): one
// Mesh row, Off / Auto / Black / White. Auto keeps data-mesh="on" (the switch the tests and the overlay checkbox use);
// Black / White turn the mesh on in that edge colour (remembered, as the old "Mesh edges" row did).
function markMesh() {
  mark("mesh", look.mesh === "on" ? (look.meshedge === "auto" ? "on" : look.meshedge) : "off");
}
export function setMesh(v, remember = false) {
  if (v === "black" || v === "white" || v === "auto") setMeshEdge(v, remember);
  else if (v === "on" && remember) setMeshEdge("auto", true); // a click on Auto: the theme's colour
  look.mesh = v === "off" || v === "0" ? "off" : v === "on" || v === "1" || v === "black" || v === "white" || v === "auto" ? "on" : "off";
  markMesh();
  const V = window.PX2V;
  // TWIN-FE-TIME: only a change is passed on. applyAll() re-applies the same state at each readiness step, and an
  // unchanged setEnabled would end an overlays.holdOff (the perf / FE self-checks' mesh hold) that nobody toggled.
  const st = V?.overlays?.state?.fe_mesh;
  if (st && st.enabled !== (look.mesh === "on")) V.overlays.setEnabled("fe_mesh", look.mesh === "on");
}

// TWIN-GAB4 (Gabriel 12-11): the mesh edge colour. Auto = light edges on Dark / Black, dark edges on Light.
export function setMeshEdge(v, remember = false) {
  look.meshedge = v === "white" || v === "black" ? v : "auto";
  markMesh();
  if (remember) store.set(KEY_MESHEDGE, look.meshedge);
  window.PX2V?.setFeMeshEdge?.(look.meshedge);
}

// TWIN-GAB5 (Gabriel 12-12): the FE stress colour scale. Margin (stress / allowable, the default) or Weak point (each part
// against its own maximum over the shown cycle: not a margin). Not remembered: the page always opens on Margin.
export function setFeScale(v) {
  look.fescale = v === "weak" ? "weak" : "margin";
  mark("fescale", look.fescale);
  window.PX2V?.setFeColourMode?.(look.fescale);
}

// TWIN-EDGE: thin part outlines (looks.js), on by default
export function setOutlines(v, remember = false) {
  look.outlines = v === "off" || v === "0" ? "off" : "on";
  mark("outlines", look.outlines);
  if (remember) store.set(KEY_OUTLINES, look.outlines);
  const V = window.PX2V;
  if (!V?.S?.looks) return;
  V.S.looks.setOutlines(look.outlines === "on");
  V.requestDraw?.();
}

// GPU-3: smooth band edges / legend-true FE colours (both off by default)
export function setFeEdge(v, remember = false) {
  look.feedge = v === "on" || v === "1" ? "on" : "off";
  mark("feedge", look.feedge);
  if (remember) store.set(KEY_FEEDGE, look.feedge);
  const V = window.PX2V;
  if (!V?.S?.feStress) return;
  V.S.feStress.setEdgeAA(look.feedge === "on");
  V.requestDraw?.();
}
export function setFeTrue(v, remember = false) {
  look.fetrue = v === "on" || v === "1" ? "on" : "off";
  mark("fetrue", look.fetrue);
  if (remember) store.set(KEY_FETRUE, look.fetrue);
  const V = window.PX2V;
  if (!V?.S?.feStress) return;
  V.S.feStress.setLegendTrue(look.fetrue === "on");
  V.requestDraw?.();
}

// the Inspect drawer's overlay checkbox is the same switch: follow it
function follow() {
  const V = window.PX2V;
  const feOn = !!V?.overlays?.state?.fe_stress?.enabled && !!V?.overlays?.state?.fe_stress?.ok;
  const on = !!V?.overlays?.state?.stress?.enabled;
  const want = feOn ? "fe" : on ? "effort" : "materials";
  const meshWant = V?.overlays?.state?.fe_mesh?.enabled ? "on" : "off"; // VIEW-MESH
  if (meshWant !== look.mesh) {
    look.mesh = meshWant;
    markMesh();
  }
  if (want !== look.colour) {
    look.colour = want;
    body.classList.toggle("va-mat", want === "materials");
    body.classList.toggle("va-fe", want === "fe");
    mark("colour", want);
    store.set(KEY_COLOUR, want);
  }
}

// before the viewer is ready: the theme class at once (no light flash), the rows in More
export function initLookUi() {
  const pop = document.getElementById("va-more");
  const first = pop?.querySelector(".va-pg");
  const rows = [
    seg("Theme", "theme", [["light", "Light", "light theme"], ["dark", "Dark", "dark theme (remembered)"],
      ["black", "Black", "true black background, for OLED screens (remembered)"]], look.theme, setTheme),
    seg("Colour", "colour", [["effort", "Effort", "parts coloured by load / allowable (stress / allowable)"],
      ["fe", "FE stress", "per-vertex 3D FE stress / allowable (CalculiX); parts without a field keep effort colour"],
      ["materials", "Materials", "effort colours off: the real CAD materials (limbs black), for a render"]], look.colour, setColour),
    seg("FE scale", "fescale", [["margin", "Margin", "FE stress: stress / allowable (red at the limit, dark red above it)"],
      ["weak", "Weak point", "FE stress: each part against its own maximum over this cycle, so every part shows its weak spot in red at its own peak. Not a margin"]], look.fescale, setFeScale),
    seg("Mesh", "mesh", [["off", "Off", "no FE mesh"],
      ["on", "Auto", "the solved FE mesh's outer element edges on every part with an FE field (CalculiX C3D10 corner edges), like Ansys Show Mesh; light edges on Dark and Black, dark edges on Light. Loaded when turned on; on when you enter FE stress, off when you leave it"],
      ["black", "Black", "the FE mesh in black edges (colour remembered)"], ["white", "White", "the FE mesh in white edges (colour remembered)"]], look.mesh, setMesh),
    seg("Smooth band edges", "feedge", [["off", "Off", "FE stress: hard band edges"],
      ["on", "On", "FE stress: band edges blended over one pixel (remembered)"]], look.feedge, setFeEdge),
    seg("Legend-true colours", "fetrue", [["off", "Off", "FE stress lit like the other parts"],
      ["on", "On", "FE stress unlit and not tone mapped: each pixel is its legend colour (remembered)"]], look.fetrue, setFeTrue),
    seg("Outlines", "outlines", [["on", "On", "thin part outlines, to tell touching parts apart"], ["off", "Off", "no outlines"]], look.outlines, setOutlines),
  ];
  if (pop) for (const r of rows) pop.insertBefore(r, first);
  const t = params.get("theme") || store.get(KEY_THEME) || "light";
  setTheme(t, false); // the theme class at once (no light flash); bootLook applies the rest
  mark("colour", look.colour);
  mark("fescale", look.fescale); // TWIN-GAB5
  markMesh(); // VIEW-MESH, TWIN-GAB4 edge colour, TWIN-GAB5 one row
}

// TWIN-CLEAN-UI: every kept setting through its own setter, as a click does (not remembered again: it already is).
// Safe to run any number of times: each setter is idempotent and reads the current choice from `look`.
export function applyAll() {
  setTheme(look.theme, false);
  setColour(look.colour, false);
  setMeshEdge(look.meshedge, false);
  setMesh(look.mesh, false);
  setFeScale(look.fescale);
  setOutlines(look.outlines, false);
  setFeEdge(look.feedge, false);
  setFeTrue(look.fetrue, false);
  applied.n++;
}
export const applied = { n: 0, steps: [] };

// the saved (or URL) choices into `look`, then applyAll() now and at each readiness step of the page: the viewer
// (PX2V.ready), the workstation (wsReady). Called by a.js at once, without waiting for either.
let booted = false;
export function bootLook() {
  if (booted) return;
  booted = true;
  look.colour = params.get("fe") === "1" ? "fe" : params.get("colour") || store.get(KEY_COLOUR) || "effort";
  look.meshedge = params.get("meshedge") || store.get(KEY_MESHEDGE) || "auto";
  if (params.get("fescale") === "weak") look.fescale = "weak"; // TWIN-GAB5
  look.outlines = params.get("outlines") || store.get(KEY_OUTLINES) || "on";
  look.feedge = store.get(KEY_FEEDGE) || "off";
  look.fetrue = store.get(KEY_FETRUE) || "off";
  const meshParam = params.get("femesh"); // VIEW-MESH / TWIN-GAB4: ?femesh=1 | 0, once the viewer can show it
  let sig = "";
  const step = () => {
    const V = window.PX2V;
    const s = `${!!V?.ready}|${body.dataset.wsReady || ""}`;
    if (s !== sig) {
      sig = s;
      if (V?.ready) {
        // the FE mesh follows the colour mode (overlays.js followsMode): read its state from the viewer
        look.mesh = V.overlays?.state?.fe_mesh?.enabled ? "on" : "off";
        if (meshParam === "1" || meshParam === "0") look.mesh = meshParam === "1" ? "on" : "off";
        // LIMB-DRAW-OFF: FE stress switched on or off since the page opened (PX2V.setFeStress) stays so: the saved colour
        // put back at the workstation's step turned it off again, up to a minute later
        const fe = V.overlays?.asked?.fe_stress;
        if (fe !== undefined && fe !== (look.colour === "fe")) look.colour = fe ? "fe" : "effort";
      }
      applyAll();
      applied.steps.push(s);
    }
    if (!(V?.ready && body.dataset.wsReady) && !V?.error) setTimeout(step, 100);
  };
  step();
  document.getElementById("overlay-toggles")?.addEventListener("change", () => setTimeout(follow, 0));
}

// ------------------------------------------------------------------ ?lookcheck=1|2: what test_va_look.py reads
// 1: switch to Dark, check the no-value cue on the effort colours, then switch to Materials and check the real
//    materials (limbs black, every part a CAD appearance). 2 (a second visit, same browser profile, no parameter):
//    both choices were remembered.
export async function lookCheck(mode) {
  const V = window.PX2V;
  const S = V.S;
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const lum = (c) => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b; // linear
  const res = { mode };
  if (mode === "2") {
    // PLAY-CSS-WAIT: a.js starts this check from its own 50 ms poll of the two ready flags, bootLook applies the saved
    // choices from a 100 ms one: on a loaded PC the check read the page first (choices stored and read, not yet applied).
    // At most 10 s: choices that are never applied still fail below
    for (let k = 0; k < 200 && applied.steps.at(-1) !== "true|1"; k++) await wait(50);
    res.dark = body.classList.contains("va-dark");
    res.materials = look.colour === "materials" && !S.effortOn;
    // what the page read, what it shows and which readiness steps had run: says which of them a failure is about
    Object.assign(res, { stored: { theme: store.get(KEY_THEME), colour: store.get(KEY_COLOUR) }, colour: look.colour, effort_on: S.effortOn, steps: applied.steps.slice() });
    res.pass = res.dark && res.materials;
  } else {
    document.querySelector('#va-theme [data-theme="dark"]').click();
    document.querySelector('#va-colour [data-colour="effort"]').click();
    await wait(300);
    V.setSample?.(100);
    await wait(300);
    res.dark = body.classList.contains("va-dark") && store.get(KEY_THEME) === "dark";
    const bg = S.looks.bg?.realistic;
    res.dark_bg = !!bg && bg === look.darkBg.realistic;
    // no-value cue (Gabriel 12-09): every part without a value is plain grey #6f747c, not hatched; no part with a value is hatched
    const st = S.effort.state;
    const rows = S.parts.map((p) => ({ node: p.node, kind: st[p.node]?.kind, colour: p.mesh.material.userData.colour, hatched: p.mesh.material.userData.hatched, h: p.mesh.material.userData.hatch?.value }));
    const nv = rows.filter((r) => r.kind && r.kind !== "value");
    const val = rows.filter((r) => r.kind === "value");
    res.effort_on = S.effortOn;
    res.n_novalue = nv.length;
    res.n_value = val.length;
    res.novalue_grey_plain = nv.length > 0 && nv.every((r) => r.colour === "#6f747c" && r.hatched === false && r.h === 0);
    res.value_not_hatched = val.length > 0 && val.every((r) => r.hatched === false && r.h === 0);
    const leg = document.querySelector("#ws-contour .nosim");
    res.legend_line = leg ? leg.textContent.trim() : null;
    const legBg = leg?.querySelector("i")?.style.background || "";
    res.legend_swatch_grey = !!leg && !/repeating-linear-gradient/.test(legBg) && /rgb\(111, 116, 124\)|#6f747c/i.test(legBg);
    // materials: the effort colours off, the realistic look, each CAD part in its CAD material's appearance
    document.querySelector('#va-colour [data-colour="materials"]').click();
    await wait(300);
    res.materials_on = !S.effortOn && S.look === "realistic" && store.get(KEY_COLOUR) === "materials";
    const real = S.parts.map((p) => ({ product: p.product, key: p.mesh.material.userData.real, l: lum(p.mesh.material.color) }));
    res.unassigned = real.filter((r) => !r.key || r.key === "unassigned").map((r) => r.product);
    const limbs = real.filter((r) => /Limb$/.test(r.product));
    res.limbs = limbs.map((r) => [r.key, Number(r.l.toFixed(4))]);
    res.limbs_black = limbs.length >= 2 && limbs.every((r) => r.key === "limb" && r.l < 0.01);
    const keyOf = (rx) => [...new Set(real.filter((r) => rx.test(r.product)).map((r) => r.key))];
    res.keys = { cam: keyOf(/^(Mirror)?LeftCam$/), midarm: keyOf(/^PlateMidarmV2/), handle: keyOf(/^HandleLeft$/), nut: keyOf(/^NutV2$/),
      spacer: keyOf(/LimbClampSpacer/), slider: keyOf(/Oblong Slider/), dowel: keyOf(/Dowel/), screw: keyOf(/^M\dx/) };
    res.legend_hidden = getComputedStyle(document.getElementById("ws-contour")).display === "none";
    res.pass = res.dark && res.dark_bg && res.effort_on && res.novalue_grey_plain && res.value_not_hatched && !!res.legend_line &&
      res.legend_swatch_grey &&res.materials_on && !res.unassigned.length && res.limbs_black && res.legend_hidden &&
      res.keys.cam.join() === "al7075" && res.keys.midarm.join() === "al7075" && res.keys.handle.join() === "al6061" &&
      res.keys.nut.join() === "toolsteel" && res.keys.spacer.join() === "pla" && res.keys.slider.join() === "iglidur" &&
      res.keys.dowel.join() === "dowel" && res.keys.screw.join() === "screw";
  }
  let pre = document.getElementById("va-look-check");
  if (!pre) { pre = document.createElement("pre"); pre.id = "va-look-check"; pre.hidden = true; body.append(pre); }
  pre.textContent = JSON.stringify(res);
}
