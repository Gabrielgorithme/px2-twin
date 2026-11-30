// 2D panels / 3D view switch. The 2D panels are left as they are; the 3D viewer
// (px2_twin/web/3d/) is loaded into the same workspace on first use. URL hash #3d opens it.
const grid = document.querySelector(".panels-grid");
const v3 = document.getElementById("view3d");
const frame = document.getElementById("view3d-frame");
const b2 = document.getElementById("btn-view-2d");
const b3 = document.getElementById("btn-view-3d");
const cycleBar = document.querySelector(".cycle-bar"); // the 2D timeline; the 3D view has its own
const presetSel = document.getElementById("preset-select");

function show(mode) {
  const is3d = mode === "3d";
  if (is3d) {
    // The 3D view runs the selected preset. Sidebar overrides are not passed to it (VIS-01).
    const preset = presetSel && presetSel.value ? presetSel.value : "frozen_2026_11_29";
    const want = `${frame.dataset.src}&preset=${encodeURIComponent(preset)}`;
    if (frame.getAttribute("src") !== want) frame.src = want;
  }
  grid.hidden = is3d;
  if (cycleBar) cycleBar.hidden = is3d;
  v3.hidden = !is3d;
  b2.classList.toggle("on", !is3d);
  b3.classList.toggle("on", is3d);
  if (location.hash !== (is3d ? "#3d" : "")) history.replaceState(null, "", is3d ? "#3d" : location.pathname + location.search);
}

b2.addEventListener("click", () => show("2d"));
b3.addEventListener("click", () => show("3d"));
show(location.hash === "#3d" ? "3d" : "2d");
