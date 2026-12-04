# TWIN-7: the CAD parts move with the simulation

Branch `run2/TWIN-7`. Spec: `docs/handoffs/TWIN-PLAN.md` section 7 "TWIN-7" (rules 3.2, tests 3.3, geometry
section 4). Uses TWIN-2's contract v1 reader and TWIN-3's part map. The viewer computes no physics: every
position drawn is a payload pose or shape placed with the part map.

## What was built

- **`px2_twin/web/3d/animate.js`** (new): the `Animator`.
  - Rigid parts (lever, midarm, carriage, nut, sear, trigger, cam_left, cam_right, limb_tip_left,
    limb_tip_right; 81 nodes): nodes move by `T = pose(u) ∘ cad_pose⁻¹` (right-handed rotation about
    `axis_B` through `origin_B`, the `cycle.place_rigid` convention). `PX2V.partMatrix(id)` returns T.
  - Limbs (4): on load, every vertex gets a station and a signed offset on the CAD limb's **own** centreline
    (mid-height section of the mesh, midpoints across the thickness; see Decisions 1). Per frame: root
    (station ≤ the contract's first limb point, the clamp exit) static; free length re-placed on the
    contract's limb shape at the same arc length with the same offset; the CAD's straight 50 mm tip rides the
    limb-tip pose. Normals and bounds recomputed (picking works on the bent limb).
  - Strings: `LoadPrimaryString` and `LoadSecondarySpring` hidden; 4 tubes (2.996 / 2.994 mm, the part map's
    CAD diameters) along `string_primary_left/right` and `cable_secondary_left/right`.
  - Hold: where the contract has no pose or shape for a moving part, the last one is held (Decisions 2).
  - Blend: between two samples of one segment, origin and angle (and shapes, via TWIN-2's `blendFrame`) are
    blended for drawing; across a segment boundary or a hold edge nothing is blended.
- **`viewer.js`** hooks: part-map load per mesh set, `Animator.update` in `setU`, look switch (tube materials,
    bent-limb edges in the engineering look), the **mesh badge**, part-tree marks (`<part>`, `bends`, `tube`,
    `not animated`), a status line under the read-out (what moves, which drawn poses are mirrored / held /
    adapter), amber hold marks under the timeline, console-error capture, the TWIN-7 self-test block
    (`selftest=1` runs it with the others; `selftest=anim` alone), `PX2V.partMatrix / anim / namedSamples`.
- **`index.html`**: `#mesh-badge`, `#anim-status`. **`viewer.css`**: their marks.
- **`checks/render_checks.py`**: step 14 (brace, half draw, full draw, latched, stowed screenshots
  `docs/show/checks/14a_brace.png` … `14e_stowed.png`; Play at 4× and every sample once; console errors),
  `--only` to run chosen steps (writes `render_checks_<steps>.json`); its JSON is now written with LF.
- **`test_animate.py`** (new, 9 tests) and `README.md` (section "Moving parts").

## Results (cad_baseline, the preset this mesh was exported from; numbers derived from the CAD or read from the payload, nothing simulated here)

| Check (acceptance) | Result |
|---|---|
| page `partMatrix` vs Python `place_rigid` (8 bbox corners of every node of every rigid part; 27 samples: every 12th, the last, 3 in hold gaps, the 5 named; 17 496 points, 28 held part-samples) | max 1.1e-13 mm, limit 0.01; meshes carry exactly that matrix (difference 0) |
| full draw (sample 107, latch.close, draw 147.3 mm): rigid-part mesh features on the sim's points | max 0.109 mm (limb_tip_right, TWIN-3's CAD asymmetry), others ≤ 0.010; limit 0.5 |
| brace (sample 29): cam angle on screen vs payload | 0.000° (175.004° left, −175.004° right) |
| limb root vertices (110 / 74 per limb, station ≤ clamp exit) over the 5 named samples | 0.000 mm moved, limit 0.05 |
| bent limb mid-surface vs the sim centreline at full draw (29 interior points, distance to both faces) | max 0.052 mm, limit 0.5; thickness 4.998–5.001 mm (CAD 5.000) |
| CAD free length vs contract limb length | 181.990 mm vs 181.998 mm (+Y); 182.058 mm (−Y CAD limbs, 0.1 mm further out) |
| CAD centreline to the contract's root point / tip start | +Y 0.002 / 0.010 mm; −Y 0.098 / 0.101 mm |
| string tubes vs contract shapes at full draw | 0 mm; mirrored halves translucent + amber dashed, sim / derived solid |
| badge | `geometry: CAD of 2026-11-15 (mesh set px2_2026-11-15) · matches this build (preset cad_baseline)`; with an override: `not this build …` (the existing browser test's limb-width-22 run) |
| `animated: false` (exercised on the nut) | matrix and mesh identity at full draw, tree mark `not animated`, status line lists it; the map has none |
| whole cycle, sample by sample, every moving part | 20 large steps, all explained: 3 wrap seams of the contract (nut −4.28°, trigger 0.25°), 13 hold edges, 4 contract steps inside one segment (trigger snap 115→116 13.7 mm, sear 131→132 0.4 mm, string tangent point 34→35 7.4 mm ×2) that play blended (halfway frame half-way between them); **0 unexplained** |
| console errors (whole cycle through the playback path, 5 rendered states; render step 14: Play 8 s at 4× + every sample) | 0 |

The CAD limb is drawn in a shape no sample of the simulation has: its centreline is 5.3 mm from the
sim's latched centreline (sample 131) and 1.8 mm at best (sample 212); its straight tip is at −25.0° where
the latched sim tip is at −21.0°. Placing the limbs by the sim therefore moves the limb-tip groups
4.3 mm and 4° from where the CAD drew them, also at the CAD's own Load pose. That is the simulation's
position, shown as such.

## Tests

`python -m pytest -q tests/test_line_endings.py tests/test_twin_partmap.py px2_twin/web/3d` (result in the
run2_result block). `test_viewer3d.py::test_viewer_selftest_in_headless_browser` now also requires the TWIN-7
block (`pass_anim`) on its limb-width-22 page; none of its assertions changed. `render_checks.py --only 14`:
PASS (`docs/show/checks/render_checks_14.json`).

## Still missing

- Launch and after-shot have no poses for cams, limbs and strings in contract v1 (TWIN-5 not merged here):
  they are held from the last release sample and marked; when TWIN-5 lands they move with no change here.
- In latch samples 108–130 the contract gives no cam, limb or string (string beyond draw_force's range
  near the rear stop): held, marked, the jump at sample 131 listed as a hold edge.
- The cam wrap of the string is not in the contract shapes, so the tubes end at the cam tangent points.
- Outlines are the 2026-11-15 export's (frozen cam, 25 mm limbs) until TWIN-13's export; the badge says so
  whenever the preset is not the map's.
- `render_checks.py` steps 05 and 06 still read draft fields (TWIN-2 note): not changed.

## Decisions

1. **Limb reference = the CAD limb's own centreline, not "the centreline at the sample matching the CAD
   pose"** (the plan's wording). No sample matches: the CAD limb is 1.8–5.3 mm from every simulated
   centreline. Using a sim centreline as the reference would have kept that error in every vertex offset
   (feature points off by up to 5 mm against the 0.5 mm acceptance). The CAD centreline passes 0.002 mm
   (+Y) / 0.098 mm (−Y) from the contract's root point and its free length equals the contract's within
   0.06 mm, so stations map one to one (scaled by the length ratio, 1.00005). Root and tip segments are
   split at the contract's clamp exit and at TWIN-3's tip-start origin.
2. **Missing pose or shape: hold the last one, marked**, rather than snap to the CAD pose (a jump the
   contract does not have) or interpolate across the gap (motion no sim computed). The hold edges are shown
   under the timeline and counted as listed jumps in the self-test.
3. **Jump rule**: a step between two samples is a jump when it exceeds 0.2 mm and three times the steps
   on either side. At a segment boundary it must be a reported seam or a hold edge; inside one segment it
   is the contract's own motion and is blended while playing (checked at the halfway frame). Alternative:
   any large step must be a seam, which would flag the trigger snap the latch sim computes.
4. **Animation self-test inside the existing self-test** (`pass_anim` in `pass`) plus a light
   `selftest=anim` mode for `test_animate.py`: the existing browser test now proves the motion on its
   override page too, and `test_animate.py` compares with Python on the default page without running
   the whole UI suite twice.
5. **Assumed tubes translucent with an amber dashed centre line** (the overlays' amber); right limbs keep
   full opacity and are marked in the status line ("mirrored"), so the real part is still readable.
6. **The right limbs follow the mirrored contract shape absolutely**, so their bent free length sits
   0.10 mm inboard of the CAD's −Y limbs (TWIN-3 Decisions 6, CAD asymmetry); the static root keeps the
   CAD's position. Not forced symmetric.
