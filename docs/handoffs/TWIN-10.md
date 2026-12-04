# TWIN-10: parts coloured by effort, part panel with sources, complete force arrows

Branch `run2/TWIN-10`. Spec: `docs/handoffs/TWIN-PLAN.md` section 7 "TWIN-10" (rules 3.2, tests 3.3, effort table
section 5). Uses TWIN-8's effort block (`POST /api/twin/timeline` with `"effort": true`), TWIN-9's shot mode and
TWIN-7's moving parts. The page computes no stress and no utilisation: every number is a payload field.

## What was built

- **`px2_twin/web/3d/effort.js`** (new): the one colour function `effortColour(u)` (viridis, 11 stops over u 0..1,
  linear in sRGB between them; above 1.0 the red `#e8112d` the scale never reaches), the greys (`NO_MODEL` #8a8f98
  "no model", `NO_VALUE` #c9ccd2 "no value here"), the legend, and `EffortView`: CAD part -> effort parts through the
  rows' `cad_products` (as `px2_twin.effort` matches them), paint, legend, part panel.
  - Mode **now**: `effort.samples[i][part].u`; mode **peak of this shot**: `effort.peaks[part].u`.
  - A CAD part covered by several effort parts (the 3x27 dowel: carriage and lever; the sear: nut and trigger pins;
    the trigger halves: trigger and trigger pins) takes the largest u and its panel lists all their rows.
  - Part panel: every row of the part (check, load now or at the peak, stress / allowable = u, source file with the
    source key and allowable basis on hover, tag), reference rows marked "does not colour", and the section-5 scaling
    note. Grey part: the grey group, why, and what it would take.
- **`px2_twin/twin/effort_timeline.py`** (v1.1.0): `effort.sample_rows[i]` = every row valid at sample i with a value,
  `{u, stress, load_value}` from the same `row_value` as `utilisation`. The panel needs every row's stress and the page
  may not compute one (Decisions 2). Nothing else in the block changed.
- **`overlays.js`**: the `stress` overlay is real ("Effort colours (stress / allowable)", on by default where the
  answer has an effort block; in the preset view it stays n/a with the reason). `FORCE_FAMILIES` (string and cable
  tensions, limb-tip, axle, hook and nut, latch contacts, slot normals and friction, midarm, hand, trigger finger) with
  a toggle each; the latch-contact and placed arrows go in a `force-extra` sub-group at the same scale and legend.
- **`viewer.js`**: `applyAppearance` (look, then effort paint), legend, part-tree tags, the panel, the latch-contact
  arrows (payload contacts `nut_sear`, `sear_trigger` with point, normal and `normal_on`), the placed hand and finger
  arrows, family toggles, hover labels for the new arrows, self-test `selftest=effort`, `PX2V.setEffortMode`,
  `setForceFamily`, `effortState`, `fitSelected`.
- **`cycle.js`**: the viewer asks for `"effort": true`; contacts carry `on` (the payload's `normal_on`).
- `index.html` (Effort section, family toggles), `viewer.css`, `README.md` (section TWIN-10), `checks/render_checks.py`
  step 16, `test_effort.py` (new, 6 tests).

## Results (simulated loads, assumed models and allowables from the effort rows; EA 300 kN unless stated, `assumed`)

| check (acceptance) | p2_pick_strbal (AS-SIZE's loads) | p2_pick (cam D) |
|---|---|---|
| displayed u = payload `effort.samples[i][part].u`, 15 effort parts, at full draw (sample 92), latch pull-away (128, limbs' peak), launch (223) | equal, all 15 x 3 (value and 2-decimal text) | equal, all 15 x 3 |
| every CAD part's colour = `effortColour` of the payload u (or the grey), and its tree tag | 191 / 191 at each sample | 191 / 191 |
| no-row part | BoltGuide: no model, grey, tag "no model", panel says why and what it would take; 139 of 191 CAD parts are grey "no model" (mostly fasteners) | same |
| legend stops = colour function | ticks 0 / 0.5 / 1.0 carry `effortColour(u)`; "stress / allowable"; over-limit red is in no stop | same |
| cam panel at full draw | 17 rows (cams: 10 active + 7 reference), each u = `sample_rows`, source and tag shown | 17 rows, equal |
| **154 gr stop peak**, peak of this shot | cam colour **u 0.81** (R0.2 post root as drawn, 409.5 MPa, governs); panel row **AS-SIZE R0.25 post root: 0.75** (u 0.7523, 378.4 MPa at Tp 679.0 N) | cam u 0.80 (403.1 MPa); R0.25 row 0.74 (372.5 MPa at Tp 668.4 N) |
| **dry fire EA 1200**, peak of this shot | cam **u 2.31** (1163 MPa), shown in the over-limit red | cam **u 2.32** (1166 MPa), red |
| force families, one scale | full draw: string 4, tip 2, axle 4, hook/nut 1, slot 4, midarm 1, hand 1; trigger pull: string 4, tip 2, axle 4, nut 1, latch 2, finger 1; arrow length / N = legend's to 1e-9; one legend; switching "string" off removes only those 4 | same |
| hand arrow (full draw, 80.2 N) | at 216.77 mm from the lever pivot (the note's grip radius), normal to the radius (dot 5e-15) | same |
| finger arrow (trigger pull, 4.87 N) | 38.1 mm from the trigger pivot (note: 38.0), pointing rearward (-0.997, 0, 0.074) | same |
| console errors, "validated" claims | none, 0 | none, 0 |

Screenshots (`render_checks.py --only 16`, PASS, `docs/show/checks/render_checks_16.json`): `16a` full draw
engineering look, `16b` full draw realistic look, `16c` 154 gr stop peak with the cam selected (peak of this shot),
`16d` dry fire EA 1200 with the cam selected (u 2.32, red), `16e` a no-model part selected (BoltGuide) in the trigger
pull, with the latch-contact and finger arrows. Each about 0.3 MB.

Found on the way (no change made, listed for the next tasks):
- **In a dry fire the 241-sample timeline never shows the cam over 1 in mode "now".** The dry-fire peak is at the brace
  crossing (6.30 ms), after the last launch sample; the after-shot samples carry no load (u `null`, "no value here").
  The largest cam u on the timeline samples is 0.29 (latch). Only "peak of this shot" (the run maxima) shows 2.32.
- `SliderBody_MidPlate2` is matched by no row and no grey group: it shows "no model, not in any effort row or grey
  group" (TWIN-12's slotted-plate rows match `MidPlateV2` and `OutPlateV2` only).
- The grip radius the hand arrow uses (216.77 mm, as-built ArmSpacer centroid) is 0.64 mm short of the 2026-11-15 mesh's
  ArmSpacer centroid (217.41 mm from the lever pivot): the mesh is the older export.
- String tubes (the CAD string bodies are hidden, TWIN-7) are not coloured; the string's u (eye rows, at most 0.05)
  is in the legend list and in the panel of its CAD node, selectable in the tree.

## Display-only arithmetic in effort.js and the arrow placement (no physics)

1. `effortColour`: the colour of a u (interpolation between two stops).
2. Formatting: u to 2 decimals, stresses and loads to 1-3 decimals; the unit of a load from its name's suffix
   (`_N`, `_pct`, `_MPa`).
3. A CAD part's colour is the largest u of its effort parts (a max of payload values).
4. Hand arrow: point = lever pivot (payload pose origin) + grip radius (number in the payload force's note) along the
   unit vector to the ArmSpacer centroid moved with the lever's drawn matrix; direction = pose axis x radius, signed by
   the lever angle change over the payload's draw samples (the grip moves the way the hand pushes while cocking).
5. Finger arrow: the trigger blade's front-most CAD vertex at the finger radius (the note's 38.0 mm, +-0.75 mm) from the
   CAD trigger pivot, moved with the trigger's drawn matrix; direction normal to the radius, rearward.
6. The peak sample for the screenshots and the self-test: the sample nearest the peak's `u`.

## Decisions

1. **The cam's colour is its governing row; AS-SIZE's 0.75 is the cam panel's R0.25 row, checked on
   `p2_pick_strbal`.** The acceptance says "at the 154 gr stop peak the cam shows AS-SIZE's post-root utilisation
   (0.75)". The effort table holds the cam as drawn (root R0.2, CAD-A) as the active row and AS-SIZE's R0.25 as a
   reference row; on `p2_pick_strbal` (AS-SIZE's loads, TWIN-8 Decisions 3) the R0.2 row governs at 0.81 and the R0.25
   row reads 0.75 (378 MPa, AS-SIZE's figure). The page shows both: colour 0.81, panel "AS-SIZE R0.25 ... 0.75". On
   `p2_pick` (cam D, Tp -1.6 %) the same row reads 0.74. Alternatives: colour the cam by R0.25 (understates the cam as
   drawn, and redefines TWIN-4's active row), or check 0.75 on `p2_pick` (it is not 0.75 there). The test asserts the
   panel text "0.75" on `p2_pick_strbal` and runs every other check on both builds.
2. **`effort.sample_rows` added to the answer (effort_timeline 1.1.0).** The panel must list each row's stress; the
   samples carry only the governing row. Alternatives: compute `k * load^n` in the page (breaks rule 3.2-1, the
   viewer computes no physics) or list only the governing row (fails the acceptance). Cost: +1.2 MB of JSON per
   answer (about 6.1 MB, 0.51 MB gzipped, measured); TWIN-8's tests untouched (the samples and every existing key are
   unchanged; `set(e) == parts` still holds).
3. **Hand and finger arrows are placed by the viewer, labelled so.** The payload gives their values only ("point and
   direction not exported by the sim"). Alternatives: export a point and direction from the cycle adapter (audited
   TWIN-5 code; changes TWIN-6's whole-payload answers and the engine-output hash), or no arrow (fails the acceptance).
   The placement uses only the payload's own words (radius in the force note, "normal to the lever / radius") and the
   drawn poses; the arrows are amber, translucent, and their label says "arrow placed by the viewer ... assumed". The
   read-out still lists them as value-only forces (TWIN-2's test reads that).
4. **Colour scale viridis, over-limit red, two greys.** Viridis is perceptually even, cool to warm, readable in grey and
   by colour-blind eyes; red is in none of its stops, so "above 1" cannot be mistaken for a value on the scale. A
   modelled part with no value at this sample is a lighter grey than a part with no model, so rule 3.2-3's two greys
   stay distinct. A hatch needs UVs the GLB does not have: the "no model" tag (tree and panel) is used instead.
5. **"Peak of this shot" = `effort.peaks`**, the largest u over the whole answer (loading and this shot's run maxima),
   as TWIN-8 sends it; the legend says so and names where each peak is. Alternative: a shot-only peak computed in the
   page (a max over payload samples would miss the run maxima, which are point results). The limbs' 0.99 in the
   latch pull-away is therefore their peak in every bolt answer.
6. **Extra arrows in a `force-extra` sub-group.** TWIN-2's self-test counts the frame's force arrows; the latch-contact
   and placed arrows sit beside them at the same scale and legend, so that count keeps its meaning and no existing
   test is edited. A click or hover finds the frame's arrows first, then these.

No sensitivity study: the task adds no physics and no number.

## Tests

`python -m pytest -q tests/test_line_endings.py tests/test_twin_consistency.py px2_twin/web/3d px2_twin/twin
tests/test_twin_api.py`: result in the run2_result block. `render_checks.py --only 16`: PASS.
