// 2D panels / 3D view switch. The 2D panels are left as they are; the 3D viewer
// (px2_twin/web/3d/) is loaded into the same workspace on first use. URL hash #3d opens it.
// The 3D view shows the run the 2D panels show: same preset and same sidebar overrides
// (app.js publishes them as window.PX2_APP.lastRun and the event "px2:run" after every run).
// On the app's default run it shows the twin build p2_sized instead (p2_pick until TWIN-FIX3) (TWIN-11, src3d below).
const grid = document.querySelector(".panels-grid");
const v3 = document.getElementById("view3d");
const frame = document.getElementById("view3d-frame");
const b2 = document.getElementById("btn-view-2d");
const b3 = document.getElementById("btn-view-3d");
const cycleBar = document.querySelector(".cycle-bar"); // the 2D timeline; the 3D view has its own
const presetSel = document.getElementById("preset-select");

// TWIN-11: the 3D button opens the twin of the Prototype 2 pick (build p2_sized since TWIN-FIX3, shot mode). As soon as the 2D
// run differs from the app's default (another preset or a sidebar override), the 3D view shows that run instead,
// as before (preset view, same preset and overrides); its bar names them.
const APP_DEFAULT_PRESET = "frozen_2026_11_29"; // app.js state.currentPreset at start
const TWIN_BUILD = "p2_sized"; // TWIN-FIX3 (Gabriel 12-10, DESIGN_LOCK 1): the twin opens on the sized strings

function src3d() {
  const last = window.PX2_APP && window.PX2_APP.lastRun;
  const preset = last ? last.preset : presetSel && presetSel.value ? presetSel.value : APP_DEFAULT_PRESET;
  const overrides = last ? last.overrides : {};
  if (preset === APP_DEFAULT_PRESET && !Object.keys(overrides).length) return `${frame.dataset.src}&build=${TWIN_BUILD}`;
  let url = `${frame.dataset.src}&preset=${encodeURIComponent(preset)}`;
  if (Object.keys(overrides).length) url += `&overrides=${encodeURIComponent(JSON.stringify(overrides))}`;
  return url;
}

function refresh3d() {
  const want = src3d();
  if (frame.getAttribute("src") !== want) frame.src = want;
}

function show(mode) {
  const is3d = mode === "3d";
  if (is3d) refresh3d();
  grid.hidden = is3d;
  if (cycleBar) cycleBar.hidden = is3d;
  v3.hidden = !is3d;
  b2.classList.toggle("on", !is3d);
  b3.classList.toggle("on", is3d);
  if (location.hash !== (is3d ? "#3d" : "")) history.replaceState(null, "", is3d ? "#3d" : location.pathname + location.search);
}

// "Run Twin", a preset change or a reset while the 3D view is open: reload it on the new run.
window.addEventListener("px2:run", () => {
  if (!v3.hidden) refresh3d();
});
b2.addEventListener("click", () => show("2d"));
b3.addEventListener("click", () => show("3d"));
show(location.hash === "#3d" ? "3d" : "2d");
