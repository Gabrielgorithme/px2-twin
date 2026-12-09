// The one colour scale of the twin (Gabriel 12-09, "Yes, same rainbow"): the effort colours (effort.js, parts coloured
// by u = stress / allowable) and the FE stress colours (fe_stress.js, per vertex) both read this table, so the two can
// never drift apart. Was: effort on viridis (starts purple), FE on this rainbow (f8d209be). Nothing in the twin is
// purple any more.
//
// The classic Abaqus 12-band rainbow, blue -> light blue -> cyan -> green -> yellow -> orange -> red. Continuous: linear
// in sRGB between the 12 stops, placed at u = k / 11. Banded: 12 bands of u, each 1/12 wide, band k shows stop k exactly.
// Above 1.0: dark red, set apart from the top band's red (was the effort scale's #e8112d, nearly the top band's red).
// A real 0.0 is blue #0000FF, clearly unlike the no-value grey (effort.js NO_SIM_GREY #6f747c).
export const SCALE_STOPS = ["#0000FF", "#005DFF", "#00B9FF", "#00FFE8", "#00FF8B", "#00FF2E",
  "#2EFF00", "#8BFF00", "#E8FF00", "#FFB900", "#FF5D00", "#FF0000"].map((c, k, a) => [k / (a.length - 1), c]);
export const SCALE_OVER_LIMIT = "#8B0000"; // u > 1.0: stress above the allowable
export const SCALE_BANDS = 12;

// u (0..1) -> where it is read on the stops: banded, band k -> stop k (u = k / (bands - 1)); bands 0 = continuous.
export const scaleBandX = (x, bands) => (bands ? Math.min(bands - 1, Math.floor(x * bands)) / Math.max(1, bands - 1) : x);

const hexRgb = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
export const SCALE_STOPS_255 = SCALE_STOPS.map(([u, h]) => [u, ...hexRgb(h)]);

// The one colour function: "#rrggbb" for u (bands 0 = continuous). Not a number -> null (never a colour for a missing value).
export function scaleColour(u, bands = 0) {
  if (typeof u !== "number" || !Number.isFinite(u)) return null;
  if (u > 1.0) return SCALE_OVER_LIMIT;
  const x = scaleBandX(Math.max(0, u), bands);
  let c = SCALE_STOPS_255[SCALE_STOPS_255.length - 1].slice(1);
  for (let k = 1; k < SCALE_STOPS_255.length; k++) {
    const s1 = SCALE_STOPS_255[k];
    if (x <= s1[0]) {
      const s0 = SCALE_STOPS_255[k - 1], t = (x - s0[0]) / (s1[0] - s0[0]);
      c = [1, 2, 3].map((j) => s0[j] + (s1[j] - s0[j]) * t);
      break;
    }
  }
  return `#${c.map((v) => Math.round(v).toString(16).padStart(2, "0")).join("")}`;
}

// Text on a scale-coloured tag or swatch: black or white, whichever has the higher WCAG contrast. Black / white (not
// #111) so every colour of the scale, banded or continuous, reaches at least 4.5:1 (the worst, where the two cross, is
// 4.58:1): white on the two blue bands and the dark-red over-limit, black on light blue .. red.
const lin = (v) => { const c = v / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
export const relLum = (h) => { const [r, g, b] = hexRgb(h); return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b); };
export function textOn(bg) {
  if (typeof bg !== "string" || !/^#[0-9a-f]{6}$/i.test(bg)) return "#ffffff";
  const L = relLum(bg);
  return (1.05 / (L + 0.05)) >= ((L + 0.05) / 0.05) ? "#ffffff" : "#000000";
}
