# TWIN-UI4-B: workstation look: dark mode, no-value parts purple with a cue, effort colours off with real materials (Gabriel 12-05)

**Page:** `/web/3d/ws_v/a/index.html` (variation A, "one canvas"). Everything is a display change. No number, sim,
API or server changed.

## What changed, and where it is
- **More → Theme: Light / Dark.** Remembered in `localStorage` (`px2.va.theme`).
  - Dark is an engineering-software dark grey: ink #e3e7ec, panels rgba(27,31,36,.86), a calmer accent #4d9de0, and
    a dark viewport ramp #2a2f36 → #121519. No neon, glow or shadow.
  - Same layout, same 13 px floor (self-check: 13 px in both themes).
- **More → Colour: Effort / Materials.** Remembered in `localStorage` (`px2.va.colour`).
  - Materials switches the effort colours off and shows the realistic look with the CAD materials. The load legend
    hides.
  - It is the same switch as Inspect → Overlays → "Effort colours", and the two stay in step.
  - `?theme=dark|light` and `?colour=effort|materials` set either for one visit without remembering it (links,
    screenshots).
- **No sim value = the scale's 0.0 purple (#440154) with a fine diagonal hatch.** Before, these parts were grey
  (#8a8f98 for no model, #c9ccd2 for no value here).
  - In 3D the hatch is screen-space: light #d9cfe6 stripes about 1.6 px wide every 7 px, the same at any zoom.
  - The same hatch is on the tree tags, the Inspect legend swatches and the main contour legend.
  - Legend line (one line): **"hatched purple = no sim value (not a 0.0)"**. Its tooltip, the tags and the panel still
    say which kind: "no model" or "no value here".
- **Real materials** (`looks.js` `REAL_MATERIALS` / `REAL_RULES`): one appearance per CAD part, matched on the product
  name.
  - **Limbs:** gloss black (Gabriel).
  - **7075-T6:** cams, PlateMidarmV2, PlateSliderV3, SliderSpacer, LimbClamp, Tensioner, TriggerLeft/Right,
    EccentricBush. They are a shade warmer than 6061.
  - **6061-T6:** every other aluminium part. It uses Gabriel's "PX2 brushed plate aluminum.p2m" values.
  - **NutV2:** D2 tool steel. The design lock froze it (§3), although the CAD still says 7075.
  - **Sear and SearRoller:** 42CrMo4 / 4140.
  - **Steel hardware:** hardened ground dowels and pins, black-oxide screws, zinc nuts and washers, oiled spring
    wire.
  - **Plastics:** iglidur W300 in yellow (the CAD's grade; parts.json says G from a name rule), black PLA
    LimbClampSpacer, black TPU LimbCushion, natural POM spacers.
  - **Strings:** they stay the neutral Dyneema off-white. The data gives no string colour, and the string drawing
    belongs to STR-SEAT and was not touched.
  - **Sources:** the alloys come from `data/cad_exports/2026-11-30_v1/mass_properties.json` and the later CAD
    snapshots (CAD-A, B, C, D, D4, D5, A3, TIP-PIN, GAB2), listed in the code comment. The colours and finishes are
    display choices (`assumed`).
  - Inspect → Selection → Look now names the part's CAD material and the source of its appearance.
  - The engineering look (flat colour by class) is unchanged.

## Files
- **Mine:** `ws_v/a/va_look.js` (new: toggles, remembering, `?lookcheck`), `ws_v/a/a.css` (dark theme, legend),
  `looks.js` (real materials), `effort.js` (colour constants, hatch shader, legend), `ui4b_shots.py`,
  `test_va_look.py`.
- **Small edits in shared or other-owned files, kept minimal for the parallel merges:**
  - `ws_v/a/a.js`: 3 lines (an import, `initLookUi()`, `bootLook()`, and the `?lookcheck` hook). UI4-C also edits
    this file.
  - `viewer.js`: the import, the hatch pixel ratio, the tree-tag background and the Look row.
  - `viewer.css`: the `.ef-tag.nm` / `.nv` swatches.
  - `ws/workstation.js`: the contour legend's two grey swatches became the one hatched line.
  - `README.md`: the colour states.
  - `index.html` is **not** edited. The toggles are inserted into More by `va_look.js`.
- **Seen in UI4-A's file, not edited:** `ws/mech.js:239` fills the cam view's limb stroke with `K.noModel`, now the
  0.0 purple, but with no hatch.
  - The limbs only lack a value outside draw_force's range, so this shows rarely. It is listed under ideas.

## Screenshots (`docs/twin_ui/ui4_b/`, sample 100 = latched, p2_pick)
- **before/:** `light.png`, `effort_off.png` (limbs green GFRP, everything aluminium one colour), `phone.png`,
  `phone_effort_off.png` (light: there was no theme before).
- **after/:** `light.png`, `dark.png`, `effort_off.png`, `effort_off_dark.png`, `phone.png`, `phone_dark.png`,
  `phone_effort_off.png` (dark).
- Phone shots are 375 × 812 at 2×. Each page's own `?vacheck` passed: min text 13 px, no overlaps, all 5 sections
  and all curves inked.
- Redo the pictures: start `python -m px2_twin.cli serve --port 8795`, then run
  `python px2_twin/web/3d/ws_v/a/ui4b_shots.py --url http://127.0.0.1:8795`.
  - For the before set, add `--before` and point at a server of the old code.

## Tests (12-05, PowerShell)
- `ws_v/a/test_va_look.py` (4 tests):
  - Every CAD product of the p2_pick export has a CAD appearance (none unassigned), including 26 named
    product → material checks.
  - No value = `EFFORT_STOPS[0]`.
  - LF and no external URL.
  - The headless `?lookcheck=1` run, then `?lookcheck=2` on the same profile, checks:
    - Dark is on, with its viewport.
    - Every no-value part is #440154 and hatched; no part with a value is hatched.
    - The legend line and its hatched swatch are there.
    - Materials: effort off, realistic look, limbs black (luminance below 0.01), the keys of cam, midarm, handle, nut,
      spacer, slider, dowel and screw, and the legend hidden.
    - Both choices are remembered on the second visit.
- The existing self-tests are untouched and pass. The TWIN-10 effort self-test compares against the constants, which
  now hold the purple.
- Browsers are closed by `browser_life.Headless` / `dump_dom`. `leftovers()` → `[]`. No videos.

## Decisions
- **No-value cue: a fine diagonal hatch.**
  - Alternatives: lower saturation, or a thin outline.
  - Why the hatch:
    - It is the established "no data" sign. The 2D sections already hatch no-value areas.
    - It reads the same on the dark and light backgrounds, and in a colour-blind or greyscale view.
    - It costs one shader branch: screen-space, no UVs, one shared program, no recompile on toggle.
  - Why not the others:
    - A desaturated purple is close to the scale's 0.1–0.2 band colours and to dark grey.
    - An outline needs feature edges, which vanish on round parts (dowels) and cost a draw per part on a phone.
  - The stripes were softened after the first picture (mix 0.8 → 0.6, 2.0 → 1.6 px), because most of the assembly is
    "no model" and the first hatch was loud.
- **Both grey states take the same purple and hatch.**
  - The spec groups them as "parts with no sim value", and one cue keeps the legend to one line.
  - The words ("no model" / "no value here") still tell them apart.
- **The 2D figures stay light paper in dark mode.**
  - Their colours carry data (load bands, series, limits). The shared `plot.js` and `sec2d.js` (the latter UI4-A's)
    draw hard-coded white label boxes with theme ink.
  - Darkening them would need edits to both files, or a CSS invert that shifts the load colours away from the
    legend.
- **Materials by product-name rules in `looks.js`, not a regenerated mesh export.**
  - STEP carries no material, and parts.json's material classes are name rules too.
  - A new export would change shared data for a display task.
  - The rules follow the newest CAD read, and the design lock where it is newer (the D2 nut).
- **The toggles live in More** (where Look already is), inserted by `va_look.js`, so `index.html` stays untouched
  for the parallel UI4-A / UI4-C edits.
