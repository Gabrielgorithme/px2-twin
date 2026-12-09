// TWIN-EDGE (Gabriel 12-05: the dark theme makes EVERYTHING dark): the one paint theme of the 2D windows. The sections
// (sec2d.js, section.js, mech.js) and the plots (plot.js) draw with their light colours as they always did; every
// colour they hand to a canvas context goes through paint() here, so one setting (setPaintTheme, called by the page's
// Theme switch in ws_v/a/va_look.js) turns the whole figure dark and nothing else decides it. Light: paint() returns
// the colour it was given, so the light figures are byte-identical to before.
//   - Chrome of the figure (paper, grid, plates, ink, frames, tag boxes): dark paper, light ink.
//   - Series and signal colours (blue, orange, ... the limit red, the amber and green of the verdicts): the same hue,
//     lighter, so they keep their contrast on the dark paper.
//   - The effort scale (effort.js) and the no-model purple are DATA: they pass through untouched (and are drawn
//     opaque in dark, so a part is the legend's colour, not a blend with the paper).
// Contrast against the dark paper is checked by numbers in ws_v/a/test_va_theme.py (?themecheck=1).
export const PAPER_DARK = "#1f2329";
// VIEW-BLACK (Gabriel 12-08, OLED): the Black theme is Dark with the figure paper at true black. Only the paper (white
// and white-alpha) changes; ink, series, grid, plates keep the dark map (their contrast on black is checked by numbers).
export const PAPER_BLACK = "#000000";

// light colour -> dark colour. Keys are lower case.
export const DARK = {
  "#ffffff": PAPER_DARK, "#fff": PAPER_DARK, "#fbfcfd": PAPER_DARK,
  "#1d2228": "#e3e7ec", "#5a636e": "#a3adb9",
  "#edf0f3": "#2c3238", "#e3e6ea": "#313840", "#dde1e6": "#313840",
  "#9aa1aa": "#5b6672", "#4a515a": "#8b96a3",
  "#e6e9ed": "#2a3037", "#a9b0b9": "#5d6874", "#8d949d": "#7f8a96",
  "#f4f5f7": "#262b31", "#f1f3f5": "#262b31", "#eef0f3": "#2a3037", "#dfe3e8": "#323a43", "#d9dde2": "#39424c", "#c9ced5": "#46505b",
  "#c3c8cf": "#4b5560", "#b9bfc7": "#4b5560", "#8a929c": "#8c97a4", "#7a828c": "#9aa5b1",
  "#c62828": "#ff6b6b", "#a86500": "#e0a030", "#2e7d32": "#6cc070",
  "#f4ecd2": "#3d3520", "#c9b37a": "#8a7740", "#7a5d12": "#e0c27e",
  // series, one hue each (plot.js C, section.js ARROW, workstation.js COL)
  "#0072bd": "#4aa8f0", "#d95319": "#ff8a4c", "#b8860b": "#e3b341", "#7e2f8e": "#c58bd6", "#4f8a1e": "#86c446",
  "#2c9fd6": "#5cc8f2", "#a2142f": "#ff7b8a", "#6b7480": "#98a3b0",
  "rgba(90,99,110,0.18)": "rgba(160,172,186,0.22)", "rgba(29,34,40,0.45)": "rgba(227,231,236,0.5)",
  "rgba(0,114,189,0.10)": "rgba(74,168,240,0.16)",
};
const WHITE_A = /^rgba\(\s*255\s*,\s*255\s*,\s*255\s*,\s*([\d.]+)\s*\)$/i;

const state = { dark: false, black: false };
const cache = new Map();
export const seen = new Set(); // dark mode: colours that no entry maps (for the self-check)
const listeners = [];

export const isDark = () => state.dark;
export const isBlack = () => state.black;
export const paper = () => (state.black ? PAPER_BLACK : state.dark ? PAPER_DARK : "#ffffff");

// the colour to hand to the canvas for `c` (a CSS colour string; gradients and patterns pass through)
export function paint(c) {
  if (!state.dark || typeof c !== "string") return c;
  let r = cache.get(c);
  if (r !== undefined) return r;
  const k = c.trim().toLowerCase();
  const m = WHITE_A.exec(k);
  r = DARK[k] ?? (m ? `rgba(31,35,41,${m[1]})` : c);
  if (r === c) seen.add(k);
  else if (state.black) r = r === PAPER_DARK ? PAPER_BLACK : m ? `rgba(0,0,0,${m[1]})` : r;
  cache.set(c, r);
  return r;
}
// a chrome / series colour (themed), as against a data colour (the effort scale)
export const isThemed = (c) => typeof c === "string" && (c.trim().toLowerCase() in DARK || WHITE_A.test(c.trim()));

// every fillStyle / strokeStyle written on this context is painted. Idempotent.
const PATCHED = Symbol("px2.paint");
export function themedContext(g) {
  if (g[PATCHED]) return g;
  const proto = Object.getPrototypeOf(g);
  for (const k of ["fillStyle", "strokeStyle"]) {
    const d = Object.getOwnPropertyDescriptor(proto, k);
    Object.defineProperty(g, k, { configurable: true, get() { return d.get.call(g); }, set(v) { d.set.call(g, paint(v)); } });
  }
  g[PATCHED] = true;
  return g;
}

// the figures redraw when the theme changes
export const onTheme = (fn) => { listeners.push(fn); };
// dark: false / true, or "black" (VIEW-BLACK: dark with black paper)
export function setPaintTheme(dark) {
  const d = !!dark;
  const b = dark === "black";
  if (d === state.dark && b === state.black) return;
  state.dark = d;
  state.black = b;
  cache.clear();
  for (const fn of listeners) { try { fn(d); } catch (e) { console.error("TWIN-EDGE theme redraw:", e); } }
}
