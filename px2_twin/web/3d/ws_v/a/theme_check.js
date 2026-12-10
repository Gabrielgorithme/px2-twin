// TWIN-EDGE: the dark theme in numbers (no picture). Read by test_va_theme.py (?themecheck=1) after Dark is switched on.
//   canvases: the paper colour of every 2D window and the share of near-white pixels left in it
//   paint:    every colour the figures paint in dark, as WCAG contrast against the paper (text 4.5, strokes and series 3)
//   effort:   the effort scale passes through untouched
//   dom:      every visible text of the page, contrast against its effective background, in each pop-out state
import { EFFORT_BANDS, EFFORT_STOPS, OVER_LIMIT, NO_MODEL, effortColour } from "../../effort.js";
import { DARK, PAPER_DARK, paint, paper as curPaper, seen, themedContext } from "../../ws/theme.js";

const lin = (v) => { const c = v / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
const lum = ([r, g, b]) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
export const contrast = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
const hex = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
const css = (s) => { const m = /rgba?\(([^)]+)\)/.exec(s); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return { c: p.slice(0, 3), a: p.length > 3 ? p[3] : 1 }; };
const over = (top, below) => top.c.map((v, i) => v * top.a + below[i] * (1 - top.a));
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const VIEWPORT_LIGHTEST = hex("#2a2f36"); // the dark 3D ramp's lightest stop: the worst backdrop of a text with none of its own
let backdrop = VIEWPORT_LIGHTEST; // VIEW-BLACK: black in the Black theme (its viewport is black throughout)

function scan(ctx, w, h) {
  const d = ctx.getImageData(0, 0, w, h).data;
  const hist = new Map();
  let light = 0, white = 0, n = 0;
  for (let i = 0; i < d.length; i += 4 * 3) {
    if (!d[i + 3]) continue;
    n++;
    const key = (d[i] << 16) | (d[i + 1] << 8) | d[i + 2];
    hist.set(key, (hist.get(key) || 0) + 1);
    const L = lum([d[i], d[i + 1], d[i + 2]]);
    if (L > 0.5) light++;
    if (L > 0.85) white++;
  }
  if (!n) return null;
  const top = [...hist.entries()].sort((a, b) => b[1] - a[1])[0];
  const paperRgb = [top[0] >> 16, (top[0] >> 8) & 255, top[0] & 255];
  return { paper: `#${top[0].toString(16).padStart(6, "0")}`, paper_lum: +lum(paperRgb).toFixed(4), paper_share: +(top[1] / n).toFixed(2),
    light_px_pct: +((100 * light) / n).toFixed(2), white_px_pct: +((100 * white) / n).toFixed(2) };
}

function canvases() {
  const out = {};
  for (const id of ["ws-section", "ws-m-carriage", "ws-m-pins", "ws-m-cam", "ws-m-link", "ws-p-draw", "ws-p-hand", "ws-p-igl", "ws-p-strain", "ws-p-latch", "ws-p-shot", "ws-p-v", "ws-strip"]) {
    const el = document.getElementById(id);
    if (!el || !el.getBoundingClientRect().width) continue;
    const plots = el.classList.contains("wsplot") ? [el] : [...el.querySelectorAll(".wsplot")];
    if (plots.length) {
      for (const [k, pl] of plots.entries()) {
        const [base, top] = pl.querySelectorAll("canvas");
        if (!base || !base.width || !base.height) continue;
        const sc = document.createElement("canvas");
        sc.width = base.width; sc.height = base.height;
        const sg = sc.getContext("2d");
        sg.drawImage(base, 0, 0);
        const hasTop = !!(top && top.width && top.height);
        if (hasTop) sg.drawImage(top, 0, 0, base.width, base.height);
        const m = scan(sg, base.width, base.height);
        if (!m) continue;
        const topScan = hasTop ? scan(top.getContext("2d"), top.width, top.height) : null;
        m.top_white_px_pct = topScan ? topScan.white_px_pct : 0;
        out[`${id}#${k}`] = m;
      }
    } else {
      for (const [k, c] of [...el.querySelectorAll("canvas")].entries()) {
        if (!c.width || !c.height) continue;
        const m = scan(c.getContext("2d"), c.width, c.height);
        if (m) out[`${id}#${k}`] = m;
      }
    }
  }
  return out;
}

function paintContrast() {
  const paper = hex(curPaper()); // PAPER_DARK in Dark (as before), PAPER_BLACK in Black
  const role = { ink: ["#1d2228", "#5a636e", "#8a929c", "#7a828c"], series: ["#0072bd", "#d95319", "#b8860b", "#7e2f8e", "#4f8a1e", "#2c9fd6", "#a2142f", "#6b7480"],
    signal: ["#c62828", "#a86500", "#2e7d32", "#7a5d12"] };
  const res = {};
  for (const [r, list] of Object.entries(role)) res[r] = Object.fromEntries(list.map((k) => [k, +contrast(hex(DARK[k]), paper).toFixed(2)]));
  res.hatch_on_plate = +contrast(hex(DARK["#a9b0b9"]), hex(DARK["#e6e9ed"])).toFixed(2);
  res.hatch_on_plate_light = +contrast(hex("#a9b0b9"), hex("#e6e9ed")).toFixed(2);
  res.plate_on_paper = +contrast(hex(DARK["#e6e9ed"]), paper).toFixed(2);
  res.frame_on_paper = +contrast(hex(DARK["#9aa1aa"]), paper).toFixed(2);
  res.axes_box_on_paper = +contrast(hex(DARK["#4a515a"]), paper).toFixed(2);
  res.min_text = Math.min(...Object.values(res.ink), ...Object.values(res.signal));
  res.min_series = Math.min(...Object.values(res.series));
  return res;
}

function effortPass() {
  const cols = [...EFFORT_STOPS.map((s) => s[1]), OVER_LIMIT, NO_MODEL, ...[0.05, 0.25, 0.55, 0.95].map(effortColour)];
  const collide = cols.filter((c) => c.toLowerCase() in DARK);
  return { n: cols.length, unchanged: cols.every((c) => paint(c) === c), collide };
}

function walk(state) {
  const off = [], light = [];
  let n = 0, minC = 99;
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const effBg = (el) => {
    const chain = [];
    for (let a = el; a; a = a.parentElement) { const s = getComputedStyle(a); const b = css(s.backgroundColor); if (b && b.a > 0) chain.push(b); if (b && b.a >= 1) break; }
    let base = backdrop;
    for (const b of chain.reverse()) base = over(b, base);
    return base;
  };
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1 || r.bottom < 0 || r.right < 0 || r.top > innerHeight || r.left > innerWidth) return false;
    for (let a = el; a && a !== document.documentElement; a = a.parentElement) { const s = getComputedStyle(a); if (s.display === "none" || s.visibility === "hidden" || s.opacity === "0" || a.hidden) return false; }
    return true;
  };
  for (let t = w.nextNode(); t; t = w.nextNode()) {
    if (!t.textContent.trim()) continue;
    const el = t.parentElement;
    if (!el || el.closest("script,style,#va-check,#selftest,#va-look-check,#va-theme-check")) continue;
    if (!visible(el)) continue;
    const s = getComputedStyle(el);
    const fg = css(s.color);
    if (!fg) continue;
    const bg = effBg(el);
    const text = fg.a < 1 ? over(fg, bg) : fg.c;
    const c = contrast(text, bg);
    n++;
    minC = Math.min(minC, c);
    const big = parseFloat(s.fontSize) >= 24 || (parseFloat(s.fontSize) >= 18.66 && +s.fontWeight >= 700);
    if (c < (big ? 3 : 4.5)) off.push(`${state}: ${el.tagName.toLowerCase()}${el.id ? "#" + el.id : ""}.${String(el.className).split(" ")[0]} "${t.textContent.trim().slice(0, 24)}" ${c.toFixed(2)}`);
  }
  // light surfaces: a visible box with a light, mostly opaque background that is not a data swatch
  for (const el of document.body.querySelectorAll("*")) {
    const s = getComputedStyle(el);
    const b = css(s.backgroundColor);
    if (!b || b.a < 0.5 || lum(b.c) < 0.3) continue;
    const r = el.getBoundingClientRect();
    if (r.width * r.height < 300 || r.bottom < 0 || r.top > innerHeight || !visible(el)) continue;
    if (el.matches(".efmark")) continue;
    if (el.closest("#ws-contour,.ebar,.etab,.cbands,.sw,#effort-legend,.ef-tag,.badge,.mst,#va-leaders,#view,canvas") && r.width * r.height < 6000) continue;
    if (el.matches("canvas,#view,#view *,.ebar .seg,.cbands i")) continue;
    light.push(`${state}: ${el.tagName.toLowerCase()}${el.id ? "#" + el.id : ""}.${String(el.className).split(" ")[0]} ${s.backgroundColor} ${Math.round(r.width)}x${Math.round(r.height)}`);
  }
  return { off, light, n, minC };
}

// VIEW-BLACK: the Black theme's surfaces in numbers. Every visible box of the page chrome with a background of its own
// (alpha > 0) that is not black, the page and the 3D viewport's pixels (the drawing buffer is kept for checks).
// Not surfaces, so kept as in Dark: verdict badges (green / amber / red signal), data swatches (energy split, effort
// bands) and the timeline slider's native track (a control's ink: black would hide it on black).
const NOT_SURFACE = ".badge.ok,.badge.warn,.badge.fail,.badge.nv,.badge.assumed,.wsst-pass,.wsst-warn,.wsst-fail,.wsprov-assumed,.ebar .seg,.etab .sw,.cbands i,.sw,input[type=range]";
const isBlackBg = (b) => !b || b.a === 0 || (b.c[0] === 0 && b.c[1] === 0 && b.c[2] === 0);
function nonBlack(state) {
  const out = [];
  for (const el of document.body.querySelectorAll("*")) {
    const s = getComputedStyle(el);
    const b = css(s.backgroundColor);
    if (isBlackBg(b) || b.a < 0.5) continue;
    const r = el.getBoundingClientRect();
    if (r.width * r.height < 6000 || r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue;
    let vis = true;
    for (let a = el; a && a !== document.documentElement; a = a.parentElement) { const q = getComputedStyle(a); if (q.display === "none" || q.visibility === "hidden" || q.opacity === "0" || a.hidden) { vis = false; break; } }
    if (!vis || el.matches("canvas,#view,#view *") || el.matches(NOT_SURFACE)) continue;
    out.push(`${state}: ${el.tagName.toLowerCase()}${el.id ? "#" + el.id : ""}.${String(el.className).split(" ")[0]} ${s.backgroundColor} ${Math.round(r.width)}x${Math.round(r.height)}`);
  }
  return out;
}
function viewportPixels() {
  const V = window.PX2V;
  const R = V.S?.looks?.renderer;
  if (R) R.render(V.S.looks.scene, V.camera); else V.draw?.();
  const gl = R?.domElement || document.querySelector("#view canvas");
  if (!gl || !gl.width) return null;
  const c = document.createElement("canvas");
  c.width = gl.width; c.height = gl.height;
  const g = c.getContext("2d");
  g.drawImage(gl, 0, 0);
  const d = g.getImageData(0, 0, c.width, c.height).data;
  const hist = new Map();
  for (let i = 0; i < d.length; i += 4 * 7) { const k = (d[i] << 16) | (d[i + 1] << 8) | d[i + 2]; hist.set(k, (hist.get(k) || 0) + 1); }
  const n = [...hist.values()].reduce((a, b) => a + b, 0);
  const top = [...hist.entries()].sort((a, b) => b[1] - a[1])[0];
  const corner = (x0, y0) => { let m = 0; const p = g.getImageData(x0, y0, 12, 12).data; for (let i = 0; i < p.length; i += 4) m = Math.max(m, p[i], p[i + 1], p[i + 2]); return m; };
  const w = c.width - 12, h = c.height - 12;
  return { w: c.width, h: c.height, mode_rgb: [top[0] >> 16, (top[0] >> 8) & 255, top[0] & 255], mode_share: +(top[1] / n).toFixed(3),
    corners_max: [corner(0, 0), corner(w, 0), corner(0, h), corner(w, h)] };
}

export async function measureTheme({ body, phone, black = false }) {
  const V = window.PX2V;
  backdrop = black ? [0, 0, 0] : VIEWPORT_LIGHTEST;
  const click = (sel) => document.querySelector(sel)?.click();
  const res = { dom: { offenders: [], light: [], texts: 0, min_contrast: 99, states: [] } };
  if (black) res.black = { nonblack: [] };
  const audit = async (state, setup, teardown) => {
    if (setup) await setup();
    await wait(350);
    const r = walk(state);
    const key = (x) => x.slice(x.indexOf(":") + 2);
    for (const x of r.off) if (!res.dom.offenders.some((y) => key(y) === key(x))) res.dom.offenders.push(x);
    for (const x of r.light) if (!res.dom.light.some((y) => key(y) === key(x))) res.dom.light.push(x);
    if (black) for (const x of nonBlack(state)) if (!res.black.nonblack.some((y) => key(y) === key(x))) res.black.nonblack.push(x);
    res.dom.texts += r.n; res.dom.min_contrast = Math.min(res.dom.min_contrast, r.minC); res.dom.states.push([state, r.n, +r.minC.toFixed(2)]);
    if (teardown) await teardown();
  };
  for (let k = 0; k < 200 && !(window.PX2WS?.P && window.PX2WS.plots?.['ws-p-draw']?.series?.length); k++) await wait(100); // the answer has been drawn
  V.setSample(100);
  await wait(500);
  res.canvases = canvases();
  if (black) {
    res.black.page_bg = getComputedStyle(body).backgroundColor;
    res.black.html_bg = getComputedStyle(document.documentElement).backgroundColor;
    res.black.viewport = viewportPixels();
  }
  await audit("base");
  const more = document.getElementById("va-more");
  await audit("more", () => click("#va-more-btn"), () => click("#va-more-btn"));
  await audit("parts+inspect", () => { click('[data-drawer="left"]'); click('[data-drawer="right"]'); V.select("NutV2#1"); }, () => { click('[data-drawer="left"]'); click('[data-drawer="right"]'); V.select(null); });
  await audit("energy", () => document.querySelector('[data-open="energy"]').click(), () => { document.getElementById("ws-energy").hidden = true; });
  await audit("matrix", () => document.querySelector('[data-open="matrix"]').click(), () => { document.getElementById("ws-matrix").hidden = true; });
  await audit("shot tray", () => document.getElementById("ws-shot-toggle").click(), () => document.getElementById("ws-shot-toggle").click());
  await audit("raw sample", () => { document.querySelector(".ws-raw").open = true; }, () => { document.querySelector(".ws-raw").open = false; });
  if (!phone) {
    for (const id of ["w-sec", "w-draw"]) {
      await audit(`pop-out ${id}`, () => document.querySelector(`#${id} > .wt`).click(), () => document.querySelector(`#${id} > .wt`).click());
      await wait(300);
    }
    await audit("pins view", () => document.querySelector(".va-swap")?.click(), () => document.querySelector(".va-swap")?.click());
  }
  await V.setCameraPreset("trigger", 0);
  await audit("cut-away chip", null, () => V.setCameraPreset("hero", 0));
  res.canvases_after = canvases();
  res.paint = paintContrast();
  res.effort = effortPass();
  // colours no entry maps must all be effort colours (data): the 12 contour bands, the scale stops, over-limit, no-model
  const data = new Set([...Array.from({ length: EFFORT_BANDS }, (_, k) => effortColour((k + 0.5) / EFFORT_BANDS)), ...EFFORT_STOPS.map((s) => s[1]), OVER_LIMIT, NO_MODEL].map((c) => c.toLowerCase()));
  res.unmapped = [...seen].filter((c) => !data.has(c));
  const bad = Object.entries(res.canvases_after).filter(([, v]) => v.paper_lum > 0.05 || v.light_px_pct > 25 || (v.top_white_px_pct || 0) > 0);
  res.canvas_offenders = bad.map(([k, v]) => `${k} paper ${v.paper} lum ${v.paper_lum} light ${v.light_px_pct}% top_white ${v.top_white_px_pct || 0}%`);
  if (black) {
    res.black.paper = curPaper();
    res.black.canvas_not_black = Object.entries(res.canvases_after).concat(Object.entries(res.canvases)).filter(([, v]) => v.paper !== "#000000").map(([k, v]) => `${k} ${v.paper} ${v.paper_share}`);
    const vp = res.black.viewport;
    res.black.viewport_black = !!vp && vp.mode_rgb.every((x) => x === 0) && vp.corners_max.every((x) => x === 0);
    res.black.page_black = res.black.page_bg === "rgb(0, 0, 0)" && res.black.html_bg === "rgb(0, 0, 0)";
    res.black.pass = res.black.page_black && res.black.viewport_black && !res.black.canvas_not_black.length && !res.black.nonblack.length;
  }
  res.pass = (!black || res.black.pass) && !res.unmapped.length && !res.dom.offenders.length && !res.dom.light.length && !res.canvas_offenders.length && res.effort.unchanged && !res.effort.collide.length
    && res.paint.min_text >= 4.5 && res.paint.min_series >= 3 && res.paint.hatch_on_plate >= res.paint.hatch_on_plate_light;
  return res;
}
