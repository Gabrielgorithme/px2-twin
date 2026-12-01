// 2D panels / 3D view switch. The 2D panels are left as they are; the 3D viewer
// (px2_twin/web/3d/) is loaded into the same workspace on first use. URL hash #3d opens it.
// The 3D view shows the run the 2D panels show: same preset and same sidebar overrides
// (app.js publishes them as window.PX2_APP.lastRun and the event "px2:run" after every run).
const grid = document.querySelector(".panels-grid");
const v3 = document.getElementById("view3d");
const frame = document.getElementById("view3d-frame");
const b2 = document.getElementById("btn-view-2d");
const b3 = document.getElementById("btn-view-3d");
const cycleBar = document.querySelector(".cycle-bar"); // the 2D timeline; the 3D view has its own
const presetSel = document.getElementById("preset-select");

function src3d() {
  const last = window.PX2_APP && window.PX2_APP.lastRun;
  const preset = last ? last.preset : presetSel && presetSel.value ? presetSel.value : "frozen_2026_11_29";
  const overrides = last ? last.overrides : {};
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
