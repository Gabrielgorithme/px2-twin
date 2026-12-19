// TWIN-UI3-C, focus and context: one window takes the stage, chosen by the timeline phase (draw, latch and trigger, shot,
// after-shot); the others stay live as miniatures in the rail and a click swaps one into focus (the focus is then pinned
// until "follows phase" is pressed again). Arrangement only: viewer.js and ws/workstation.js draw every window, by id,
// exactly as on ws.html; this file moves the tiles and reads the cursor's phase, never a value.

const params = new URLSearchParams(location.search);
const $ = (id) => document.getElementById(id);
const body = document.body;

// fixed rail order: mechanism sections, the curves on the draw axis, the shot, the status tables (spatial memory: the
// miniatures never reshuffle, only the focused one leaves its place)
const ORDER = ["view", "sec", "carr", "pins", "cam", "link", "draw", "hand", "igl", "strain", "latch", "shot", "v", "energy", "matrix"];
const tile = (k) => $(`c-${k}`);
// phase -> group -> the window on stage, and the windows that matter in that group (the phase dot on their title)
const GROUP = { return: "cock", catch: "cock", draw: "cock", latch: "latch", stow: "latch", trigger_pull: "latch", release: "latch", launch: "shot", after_shot: "after" };
const FOCUS = { cock: "view", latch: "sec", shot: "shot", after: "energy" };
const REL = {
  cock: ["view", "carr", "pins", "cam", "link", "draw", "hand", "igl", "strain"],
  latch: ["view", "sec", "latch", "carr", "pins"],
  shot: ["view", "cam", "shot", "v", "energy"],
  after: ["energy", "matrix", "shot", "v"],
};
const COLOURED = new Set(["view", "sec", "carr", "pins", "cam"]); // windows filled by load / allowable: the legend shows

// presentation modes (body classes set by workstation.js from ?present / ?record): which windows, and a fixed focus
const MODE = (() => {
  const c = body.classList;
  if (c.contains("present-shot")) return { tiles: ["view", "shot", "v", "energy", "matrix"], pin: "view", cols1: true };
  if (c.contains("present-trigger")) return { tiles: ["sec", "view", "latch"], pin: "sec", cols1: true };
  if (c.contains("present-45")) return { tiles: ["view", "sec", "carr", "pins", "cam"] };
  return { tiles: ORDER };
})();

const st = { focus: "view", auto: true, group: null, phase: null };

function placeInRail(el) {
  const rail = $("c-rail");
  const k = el.dataset.k;
  const after = ORDER.slice(ORDER.indexOf(k) + 1).map(tile).find((t) => t && t.parentElement === rail);
  rail.insertBefore(el, after || null);
}

function layoutRail() {
  const rail = $("c-rail");
  const shown = [...rail.children].filter((t) => !t.hidden);
  const in3d = shown.some((t) => t.dataset.k === "view");
  rail.classList.toggle("cols-1", !!MODE.cols1);
  if (MODE.cols1) rail.style.setProperty("--rows", String(Math.max(1, shown.length)));
  else rail.style.setProperty("--rows", String(Math.max(1, Math.ceil((shown.length + (in3d ? 3 : 0)) / 3))));
}

function setFocus(k, { pin = false } = {}) {
  if (!tile(k) || (MODE.tiles && !MODE.tiles.includes(k))) return;
  if (pin) setAuto(false);
  if (k !== st.focus) {
    const slot = $("c-slot");
    const old = tile(st.focus);
    if (old) placeInRail(old);
    slot.append(tile(k));
    st.focus = k;
    layoutRail();
  }
  const t = tile(k);
  $("c-st").textContent = t.dataset.f;
  $("c-ss").textContent = t.dataset.s;
  body.classList.toggle("c-coloured", COLOURED.has(k));
  body.dataset.cFocus = k;
  if (window.PX2V?.requestDraw) window.PX2V.requestDraw();
}

function setAuto(on) {
  st.auto = on;
  const b = $("c-auto");
  b.setAttribute("aria-pressed", String(on));
  b.textContent = on ? "follows phase" : "pinned · follow phase";
  if (on) followPhase(true);
}

function followPhase(force = false) {
  const W = window.PX2WS, V = window.PX2V;
  if (!W?.P || !V?.sampleIndex) return;
  if (W.live) return; // TOY-2D: in Play there is no timeline phase to follow (the focus stays where it is)
  const i = V.sampleIndex();
  if (i === null || i === undefined) return;
  const ph = W.P.samples[i]?.phase;
  const g = GROUP[ph] || "cock";
  if (ph !== st.phase) {
    st.phase = ph;
    $("c-auto").dataset.phase = ph || "";
    $("c-stagehead").dataset.phase = ph || "";
  }
  if (g !== st.group || force) {
    st.group = g;
    for (const k of ORDER) tile(k)?.classList.toggle("rel", REL[g].includes(k));
    for (const k of ORDER) if (tile(k)) tile(k).dataset.phase = ph || "";
    if (st.auto && !body.classList.contains("record")) {
      const f = FOCUS[g];
      setFocus(MODE.tiles.includes(f) ? f : MODE.tiles[0]);
    }
  } else if (ph) for (const k of REL[g]) if (tile(k)) tile(k).dataset.phase = ph;
}

// record tour (record.js): it lifts the trigger section and the validation table with body classes; here they take the stage
function watchRecord() {
  if (!body.classList.contains("record")) return;
  setAuto(false);
  const apply = () => setFocus(body.classList.contains("focus-matrix") ? "matrix" : body.classList.contains("focus-sec") ? "sec" : "view");
  new MutationObserver(apply).observe(body, { attributes: true, attributeFilter: ["class"] });
  apply();
}

function wireSheets() {
  const btns = [...document.querySelectorAll("[data-sheet]")];
  const close = () => {
    for (const b of btns) b.setAttribute("aria-expanded", "false");
    document.querySelectorAll(".c-sheet").forEach((s) => { s.hidden = true; });
  };
  for (const b of btns) {
    b.addEventListener("click", () => {
      const sh = $(`sheet-${b.dataset.sheet}`);
      const open = sh.hidden;
      close();
      sh.hidden = !open;
      b.setAttribute("aria-expanded", String(open));
    });
  }
  document.querySelectorAll("[data-close]").forEach((x) => x.addEventListener("click", close));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });
}

function wireLinks() {
  const build = params.get("build") || "p2_pick";
  const here = location.pathname;
  const modes = [["present", "16:9 presentation"], ["present=shot", "16:9 shot"], ["present=trigger", "16:9 trigger"], ["present=45", "4:5 crop"], ["record", "45 s tour"], ["record=45", "tour, 4:5"]];
  $("c-modes").innerHTML = modes.map(([q, lab]) => `<a href="${here}?build=${encodeURIComponent(build)}&${q}">${lab}</a>`).join("") +
    (body.classList.contains("present") || body.classList.contains("record") ? `<a href="${here}?build=${encodeURIComponent(build)}">back to the workstation</a>` : "");
  $("c-ws-link").href = `/web/3d/ws.html?build=${encodeURIComponent(build)}`;
  // headline numbers lead to their window
  const map = ["energy", "v", "matrix", "matrix", "matrix"];
  $("ws-headline").addEventListener("click", (e) => {
    const hl = e.target.closest(".hl");
    if (!hl) return;
    const k = map[[...hl.parentElement.children].indexOf(hl)];
    if (k) setFocus(k, { pin: true });
  });
}

function wireTiles() {
  for (const k of ORDER) {
    const t = tile(k);
    if (!t) continue;
    t.title = `${t.dataset.f} · ${t.dataset.s}`;
    if (!MODE.tiles.includes(k)) { t.hidden = true; continue; }
    const hit = document.createElement("button");
    hit.type = "button";
    hit.className = "c-hit";
    hit.setAttribute("aria-label", `focus: ${t.dataset.t}`);
    hit.addEventListener("click", () => setFocus(k, { pin: true }));
    t.append(hit);
  }
  $("c-auto").addEventListener("click", () => setAuto(!st.auto));
}

async function boot() {
  wireTiles();
  wireSheets();
  wireLinks();
  layoutRail();
  setFocus("view");
  // a pinned start (?focus=sec): links and screenshots of one window in focus
  const want = params.get("focus") || MODE.pin;
  for (let k = 0; k < 2400 && !(window.PX2V?.ready && window.PX2WS?.P && window.PX2V.S?.hooks); k++) await new Promise((r) => setTimeout(r, 50));
  if (!window.PX2V?.ready) return;
  window.PX2V.S.hooks.frame.push(() => followPhase());
  if (want && tile(want)) setFocus(want, { pin: true });
  else followPhase(true);
  watchRecord();
  window.PX2C = { setFocus, setAuto, state: () => ({ ...st }) };
  body.dataset.cReady = "1";
}
boot().catch((err) => { console.error(`TWIN-UI3-C: ${err && err.stack ? err.stack : err}`); body.dataset.cReady = "error"; });
