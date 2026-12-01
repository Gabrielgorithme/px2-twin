# Strings, cable anchors and limb section: the design-space map (STR-02)

2026-12-01, WINDER, second issue (rework after audit STR-02.1). Preset `frozen_2026_11_29`, snapshot `2026-11-29_baseline`, solver `draw_force` 1.0.0, cams frozen.

Every number is `simulated` unless marked otherwise. E is `assumed` (35 GPa, range 30 to 40). The section is `scaled_25mm` (`assumed`, STR-01 §6.1). The 120° cam-rotation limit is `assumed` (lane brief). The lever hand force comes from `carriage_statics` (`simulated`, not audited for this use). Values read from the CAD export meshes are CAD geometry in a display tessellation; the z gaps computed from them are `assumed` hand calculations.

All tables below are copied from `docs/strings/map_tables.md`, which `map_report.py` generates from the data.

## 1. Answer

**With the cams frozen, a fatter curve under the same 517 N is possible, but not enough, and most of it cannot be mounted on today's CAD.**

- Best fill factor: **0.373** (today 0.2625), at B(−107.5, 45). It stores 24.0 J because the stroke falls to 124 mm.
- Best stored energy: **24.95 J** (today 19.76 J), fill 0.336, at B(−150, 0). About 16 J at the bolt at 65 % (`assumed`).
- The aim is 41 J stored, which needs a fill of 0.545 at 517 N. Out of reach.

What each physical check leaves, at 517 N, E 35, strain ≤ 1.0 %, t 5:

| Build | Anchor B | Limb width | Fill | Stored J (E 30 / 35 / 40) | Hand N | What it needs that today's CAD does not have |
|---|---|---|---|---|---|---|
| Today's build | −188.2, 27.7 | 20.0 | 0.2625 | 16.9 / 19.76 / 22.6 | 100.9 | nothing (strain 1.009 % with the membrane term) |
| Strings only | −188.2, 27.7 | 20.5 | 0.2635 | 17.0 / 19.80 / 22.6 | 102.5 | nothing. Strings alone gain nothing |
| Max energy | −150, 0 | 29.9 | 0.336 | 21.4 / **24.95** / 28.5 | 121.6 | anchor on the centreline, limbs wider than the stack, primary 11° past the groove the mesh shows |
| Max energy, anchor on its own side | −135, 20 | 29.8 | 0.334 | 21.3 / **24.80** / 28.4 | 120.1 | the same, without crossing the body |
| Max energy, knob moved in x only | −130, 27.7 | 29.5 | 0.327 | 21.1 / **24.60** / 28.1 | 117.3 | knob 58 mm forward, wider limbs, primary 5° past |
| Max energy, limbs ≤ 25 mm | −200, −5 | 24.5 | 0.297 | 19.0 / **22.18** / 25.4 | 113.0 | anchor in the body band, primary 4.5° past |
| Same, anchor on its own side | −120, 55 | 25.0 | 0.296 | 18.7 / **21.83** / 25.0 | 106.4 | anchor 13 mm from the cam, primary 15° past |
| ≤ 25 mm and primary inside the mesh groove | −188.2, 0 | 24.1 | 0.288 | 18.5 / **21.62** / 24.7 | 106.6 | knob moved to the centreline |
| Same, anchor on its own side | −165, 27.7 | 22.8 | 0.277 | 17.9 / **20.83** / 23.8 | 103.1 | knob 23 mm forward at the CAD y, off the Tensioner |
| Max fill | −107.5, 45 | 29.4 | **0.373** | 20.6 / 23.98 / 27.4 | 127.1 | all of the above; brace 21 mm behind the catch; primary 54° past |
| Hand force ≤ today's | −140, 45 | 25.5 | 0.267 | 17.2 / 20.01 / 22.9 | 99.4 | knob moved; primary inside |

So the gain that passes every check known today is **19.8 → 20.8 J** (+5 %) with the knob moved 23 mm forward, or 21.6 J (+9 %) with the cable anchored on the centreline. Reaching 24.6 to 24.95 J (+25 %) needs two things from the CAD: room for 29.5 to 29.9 mm limbs (request CAD-1796097257), and confirmation of the primary groove past the R6 corner (request CAD-1796092216). Every row above is at 591 N at E 40.

**What limits it, hardest first:**

1. **Limb material at the strain limit.** ΔU = η·EI·κ_max²·L, with κ_max = 2ε/t; η measures how evenly the bending fills the limb. Four 30 × 5 limbs at 1.0 % hold 58.5 J at uniform curvature (48.7 J with 25 mm limbs). The largest η in any solved geometry is 0.680, at B(−240, 60), which is on the edge of the searched range. The auditor extended the range to x −320, y 120 and found a plateau at 0.683. This is a sampled maximum, not a proof. At η 0.68 the ceiling is 39.8 J with 30 mm limbs and 33.1 J with 25 mm. 41 J needs η ≥ 0.70 (30 mm) or 0.84 (25 mm), whatever the fill.
2. **The fatter curves use the limb less evenly.** Over the 3 489 solved, non-slack geometries within 120°, η falls as the fill rises (correlation −0.59). Moving the anchor turns the limb load from column toward bending: column angle 23° → 37°. The best-energy point has η 0.43 against today's 0.51, so it needs 29.9 mm limbs where today's build needs 20.
3. **Limb width.** The 30 mm stock caps the energy at 24.95 J; without that cap the best is 25.5 J. The CAD stack is built for 25 mm (§7.1), which caps it at **22.2 J**.
4. **Strain.** §5.3. With STR-05's draft limit of 0.77 % (unaudited) the best is **14.4 J**, below today's build, and nearly slack at brace (Tp 2.9 N).
5. **The cable track of the frozen cam.** Fill and energy both rise as the anchor moves forward and inward, up to the line where the cable can no longer leave the R8/R28 track tangentially. 40 of the 161 anchors searched have no tangent. Both optima sit on the last anchor before that line (figure 2). The twin ends the R28 arc at 56.5°; the LeftCam export mesh has the groove bottom (r 26.50) up to 56.53–56.58° and then turns inward (r 26.18 at 60°, 23.7 at 65°). So the modelled end is the real end of the arc. The corner that follows is not in the twin; whether a cable may bear on it is a CAD question (request CAD-1796092216).
6. **Cam rotation.** The max-fill point turns the cam 119.9° of the ~120° allowed (`assumed`). Geometries past 120° reach a fill of 0.400 but only 24.1 J.
7. **The primary track past the R6 corner** (found in the rework, §7.2). A flag, not an exclusion.
8. **Hand force.** Over the 952 valid geometries every joule costs about 4.0 N at the lever grip (fit 0.249 J/N, figure 5). Held at today's 100.9 N, the gain stops at 20.0 J.

The cam keep-out and the catch (§3) remove 118 and 733 rows, but neither moves the optimum: dropping either gives the same best fill and energy.

A cam change is the only route to the 41 J aim with these limbs at 1.0 %. It must give fill ≥ 0.545 (force held through the stroke, by let-off or a rising lever ratio) and keep η ≥ 0.70 with 30 × 5 limbs, or ≥ 0.58 with 30 × 6. With 30 × 5 at 1.2 % the bound is η ≥ 0.49 (what-if). STR-03 writes the proposal. None is implemented here.

## 2. What was swept

| Axis | Range | How |
|---|---|---|
| Primary half, from the Load string 166.50 | −10 to +75 mm (today +20) | grid 10–15 mm, then root-finding on the strain line |
| Cable, from its reference (below) | −20 to +20 mm | grid 5–7.5 mm; 2.5 mm in the refined zones |
| Cable anchor x in B | −240 to −85 (CAD −188.187) | 161 anchors: 106 on the first grids, 55 added in the rework: |
| Cable anchor y in B | −40 to +75 (CAD +27.677) | a 5 mm strip along the no-tangent line (28 anchors, some already on the grid) and a 2.5 mm grid at the forward corner (35) |
| Limb width | whatever gives 517 N; reported against ≤ 30 (stock) and ≤ 25 (CAD stack) | exact scaling |
| Thickness | 5 and 6 mm | exact scaling |
| E | 30, 35, 40 GPa | exact scaling |

**6 061 full solutions** (`draw_force`, the whole limb–cam–string system at every hook position, brace to the nut), one row each in `docs/strings/map_sweep.csv`. 4 453 are from the first submission; 1 608 are new (refinement and root searches). 2 292 rows of the first sweep were solved a second time to record the axle path and the primary leaving point; peak, fill and strain reproduce to 10⁻⁶.

**Section and E are exact scalings.** The equilibrium is homogeneous in forces, moments and E·I. Positions, cam angles, curvature, stroke, fill and rotation depend only on the string lengths and the anchor. Every force and energy, the hand force included, scales with E·I. Bending strain is (t/2)·κ. `test_sweep.py` re-solves a moved-anchor geometry at 30 × 6 mm with E 40 and at 24 × 5 mm rectangular with E 30: the scaled values match to 10⁻⁶. So each geometry is solved once, at 20 × 5 and E 35, and the width is then sized to put 517 N at the nut at E 35.

**Cable length convention.** For each anchor the reference length is the one that puts the cam at the CAD Load pose (axle, φ) with that anchor. With the CAD post it is the Load secondary, 165.02 mm (tested). Absolute lengths Lp (per half) and Ls are in the CSV. Load strings throughout; nothing from Preload.

**Resolution of the stated optima.**
- Best fill 0.373: anchors on a 2.5 mm grid, cable in 2.5 mm steps, primary root-found. Along its row the fill rises 0.010 per 2.5 mm toward the no-tangent line (0.354, 0.363, 0.373 at x −112.5, −110, −107.5; no tangent at −105). The true corner between the no-tangent line, 120° and the strain line may be up to about 0.01 higher. All solver steps halved twice: 0.37333 → 0.37332.
- Best energy 24.95 J: anchors on a 5 mm strip, cable in 2.5 mm steps. Along the strip the best per anchor is 24.55 to 24.95 J from B(−175, −25) to B(−115, 40): the optimum is flat. Two anchors of the strip, B(−125, 30) and B(−120, 35), have no valid point at ≤ 30 mm. At B(−150, 0) the cable gives 24.84 / 24.95 / 24.91 J at −2.5 / 0 / +2.5 mm.
- Root searches stop with the strain in [cap − 0.003 %, cap], never above it. The first submission accepted ± 0.003 %, so some of its roots lay just above the cap and gave no valid point; stage `polish` redid those (607 searches, 609 solves).

## 3. Feasibility

A geometry is valid for thickness t when all of these hold. The CSV has one column per test and `reject_1.0_w30` with the first that fails.

| Test | Rule | Source |
|---|---|---|
| Not slack | brace Tp > 0 and Ts > 0 | lane brief |
| Cam rotation | ≤ 120° | `assumed`, lane brief |
| Solved and conservative | work on the hook = ΔU within 0.01 J + 0.1 %; first solved point within 6 mm of brace | |
| Cable post outside the cam | post centre to cam axle ≥ **42.57 mm** at brace and every draw position (`post_axle_min_mm`, `cam_clear_mm`) | largest pitch radius of the twin's cam 33.57 (LeftCam mesh 33.56) + CableKnob with its cable 9.0 (CAD-02: groove circle R 7.5, cable radius 1.5; knob z 18–22 lies inside the cam's z 19.08–27.48) |
| Brace at or behind the catch | brace x ≤ **−38.01** (`catch_ok`) | catch rear pin −35.21, string seat in the hooks C(−2.8, 19.5): HANDOFF 3.3, 4 |
| Width | ≤ 30 mm at 517 N (stock); also reported at ≤ 25 mm (CAD stack) | North Star 4; §7.1 |
| Strain | bending + membrane bound ≤ cap | the larger definition, audit STR-01.1 O1 |

The strain compared with the cap is the bending strain plus an upper bound on the membrane term (the full axle load taken as axial on the two limbs). It adds 0.006–0.009 %. On it today's build is at 1.009 %.

**The axle path is solved, not assumed.** The axle does not travel between the CAD Preload and Load poses: with a longer primary the limbs are less bent at full draw. Today's build has the axle at B(−71.5, 129.3) at brace and B(−65.8, 65.0) at full draw; the max-energy point at B(−69.7, 122.0) and B(−65.4, 69.4). The CAD Load pose, B(−69.3, 47.3), is the unlengthened string. The post-to-axle distance is therefore taken from each solution. The 290 rows that were not solved again (strain above 1.3 % at t 5) carry an estimate (`post_axle_src = envelope`); they only enter the frontier above 1.3 %.

**Not a feasibility test, but flagged:** `pri_in_mesh_groove` (§7.2), and the anchor's side (`post_y ≥ 15` keeps the cable off the body band).

## 4. Excluded combinations (shown, not hidden)

By solver status, all 6 061 rows:

| Status | Rows | Where |
|---|---|---|
| ok (solved, not slack, ≤ 120°, conservative) | 3 489 | |
| slack at brace (Tp or Ts ≤ 0) | 859 | long primary with long cable, anchors rearward and outboard (grey ×, figures 1 and 3) |
| cam rotation > 120° | 359 | short primary with short cable, forward anchors (orange) |
| no cable tangent at the Load pose | 1 118 | 40 anchors, forward and inward of the line in figure 2 |
| not solved | 132 | long cables (Δref ≥ +10), next to slack cases |
| discarded: energy not conserved or sweep stopped early | 104 | primary +60/+75 with a short cable: the sweep from the nut stops 25–85 mm before brace. One is plainly a wrong branch (W − ΔU = −9 kJ). 102 have fill ≤ 0.30; the other two reach 0.324. Counted on their brace and full-draw solutions they would give at most 18.45 J at 1.0 % |

First failing test at t 5, 1.0 %, ≤ 30 mm, for the 3 489 `ok` rows: cable post inside the cam 118, brace forward of the catch 733, width 820, strain 866, **valid 952** (109 anchors). Of the valid rows 660 have the anchor on its own side, 335 fit 25 mm limbs, and 225 keep the primary inside the mesh groove.

- Rows valid but for the catch: 144, up to 24.79 J. The best points sit close to this line: the max-energy pick braces 1.9 mm behind the catch, the knob-in-x pick 0.22 mm.
- Rows valid but for the cam keep-out: 19, at B(−95, 75), B(−105, 75) and B(−105, 60), up to 23.9 J. The first submission's picks at B(−95, 75) were among them.
- The max-fill points brace at x −58 to −59. The carriage then runs 21 mm upright before it meets the string, which needs the HANDOFF 3.3 return-path check at the new brace. Not done here.

## 5. Results

### 5.1 Picks

Width is sized to 517 N at E 35; "(rect.)" is the width of a rectangular rip (STR-01 §6.1). Brace tensions and hand force at E 35.

| Pick | Anchor B | Primary Δ / half Lp | Cable Δref / Ls | Width (rect.) | Fill | Stored J E30 / 35 / 40 | Stroke | Strain % bend / +membr. | Cam rot. ° | Brace x (behind catch) | Post–axle min (clear of cam) | Primary leaves at, min ° (≥ 131.8 = inside mesh groove) | Limb–cam z gap lower / upper | Brace Tp / Ts N | Ts full E40 | Hand N E35 / E40 | Column ° | η |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| today's build | −188.2, 27.7 | +20.00 / 186.50 | +0.00 / 165.02 | 20.00 (18.36) | 0.2625 | 16.94 / **19.76** / 22.59 | 145.6 | 1.0004 / 1.0096 | 85.5 | −38.05 (0.04) | 128.0 (85.4) | 151.4 | 4.78 / 5.02 | 18.7 / 25.0 | 412 | 100.9 / 115.3 | 23.1 | 0.507 |
| strings only (CAD anchor) | −188.2, 27.7 | +27.92 / 194.42 | −5.00 / 160.02 | 20.54 (18.85) | 0.2635 | 16.97 / **19.80** / 22.63 | 145.3 | 0.9898 / 0.9985 | 84.9 | −38.32 (0.31) | 128.3 (85.8) | 139.8 | 4.51 / 4.75 | 17.6 / 24.4 | 420 | 102.5 / 117.2 | 23.2 | 0.505 |
| max energy, width ≤ 30 | −150.0, 0.0 | +32.94 / 199.44 | +0.00 / 147.95 | 29.93 (27.47) | 0.3357 | 21.38 / **24.95** / 28.51 | 143.7 | 0.9928 / 0.9985 | 101.4 | −39.90 (1.89) | 109.4 (66.9) | 120.6 | −0.19 / 0.05 | 44.9 / 57.9 | 420 | 121.6 / 139.0 | 36.9 | 0.434 |
| max energy, own side (y ≥ 15), ≤ 30 | −135.0, 20.0 | +32.55 / 199.05 | +0.00 / 123.21 | 29.84 (27.39) | 0.3336 | 21.26 / **24.80** / 28.35 | 143.8 | 0.9928 / 0.9985 | 102.2 | −39.83 (1.82) | 85.3 (42.8) | 120.5 | −0.14 / 0.10 | 45.6 / 57.9 | 421 | 120.1 / 137.3 | 36.7 | 0.433 |
| max energy, knob moved in x only, ≤ 30 | −130.0, 27.7 | +28.52 / 195.01 | +2.50 / 116.84 | 29.53 (27.10) | 0.3272 | 21.08 / **24.60** / 28.11 | 145.4 | 0.9939 / 0.9997 | 102.1 | −38.23 (0.22) | 76.8 (34.2) | 126.7 | 0.02 / 0.26 | 45.4 / 58.3 | 420 | 117.3 / 134.1 | 36.3 | 0.433 |
| max energy, width ≤ 25 (CAD stack) | −200.0, −5.0 | +33.41 / 199.91 | −5.00 / 185.28 | 24.51 (22.49) | 0.2972 | 19.01 / **22.18** / 25.35 | 144.3 | 0.9914 / 0.9986 | 91.0 | −39.32 (1.31) | 152.9 (110.3) | 127.3 | 2.53 / 2.77 | 27.2 / 38.3 | 419 | 113.0 / 129.2 | 28.5 | 0.473 |
| max energy, own side, ≤ 25 | −120.0, 55.0 | +35.39 / 201.88 | −7.50 / 84.08 | 24.99 (22.93) | 0.2962 | 18.71 / **21.83** / 24.95 | 142.6 | 0.9912 / 0.9982 | 100.7 | −41.07 (3.06) | 56.0 (13.4) | 117.0 | 2.29 / 2.53 | 36.8 / 45.9 | 416 | 106.4 / 121.6 | 29.3 | 0.456 |
| max energy, primary inside mesh groove, ≤ 25 | −188.2, 0.0 | +6.99 / 173.49 | +15.00 / 192.63 | 24.09 (22.11) | 0.2875 | 18.53 / **21.62** / 24.71 | 145.5 | 0.9925 / 0.9995 | 92.8 | −38.17 (0.16) | 140.2 (97.6) | 169.3 | 2.74 / 2.98 | 29.1 / 38.2 | 391 | 106.6 / 121.8 | 29.2 | 0.468 |
| max energy, own side, primary inside, ≤ 25 | −165.0, 27.7 | +11.11 / 177.61 | +10.00 / 153.76 | 22.81 (20.94) | 0.2768 | 17.85 / **20.83** / 23.80 | 145.5 | 0.9910 / 0.9985 | 92.2 | −38.14 (0.13) | 107.0 (64.5) | 162.5 | 3.37 / 3.61 | 27.0 / 35.2 | 399 | 103.1 / 117.9 | 27.0 | 0.477 |
| max fill, ≤ 30 | −107.5, 45.0 | +50.89 / 217.39 | −12.50 / 73.56 | 29.39 (26.98) | 0.3733 | 20.56 / **23.98** / 27.41 | 124.3 | 0.9935 / 0.9987 | 119.9 | −59.38 (21.37) | 49.0 (6.4) | 77.7 | 0.08 / 0.32 | 55.9 / 43.4 | 361 | 127.1 / 145.3 | 40.7 | 0.424 |
| max fill, primary inside mesh groove, ≤ 30 | −200.0, −25.0 | +30.00 / 196.50 | +2.50 / 204.35 | 28.32 (26.00) | 0.3043 | 19.59 / **22.86** / 26.12 | 145.3 | 0.9533 / 0.9595 | 92.4 | −38.38 (0.37) | 165.8 (123.2) | 133.6 | 0.62 / 0.86 | 30.1 / 41.1 | 424 | 113.9 / 130.2 | 32.0 | 0.456 |
| max energy, hand ≤ today, ≤ 30 | −140.0, 45.0 | +10.00 / 176.50 | +15.00 / 128.84 | 25.53 (23.43) | 0.2667 | 17.15 / **20.01** / 22.87 | 145.2 | 0.9312 / 0.9380 | 93.0 | −38.48 (0.47) | 79.7 (37.1) | 167.8 | 2.01 / 2.25 | 25.6 / 33.9 | 397 | 99.4 / 113.6 | 28.5 | 0.464 |
| max energy, t 6, 1.0 % | −105.0, 52.5 | +52.17 / 218.66 | +0.00 / 79.29 | 22.95 (21.06) | 0.3275 | 19.25 / **22.46** / 25.67 | 132.7 | 0.9931 / 0.9991 | 102.7 | −50.97 (12.96) | 49.9 (7.3) | 97.1 | 3.31 / 3.55 | 37.0 / 36.2 | 402 | 117.3 / 134.1 | 43.3 | 0.424 |
| max energy, 1.2 % what-if (grid point) | −165.0, −15.0 | +30.00 / 196.50 | −12.50 / 156.66 | 23.47 (21.54) | 0.3718 | 23.42 / **27.32** / 31.23 | 142.1 | 1.1685 / 1.1756 | 111.4 | −41.50 (3.49) | 120.8 (78.2) | 109.4 | 3.05 / 3.29 | 54.6 / 72.5 | 406 | 134.6 / 153.8 | 35.0 | 0.438 |
| max energy, 0.77 % (STR-05 draft) | −165.0, 37.5 | +66.97 / 233.46 | −20.00 / 119.86 | 27.89 (25.60) | 0.2362 | 12.37 / **14.43** / 16.50 | 118.2 | 0.7629 / 0.7685 | 101.0 | −65.42 (27.41) | 110.9 (68.3) | 75.8 | 0.84 / 1.08 | 2.9 / 4.7 | 308 | 89.9 / 102.8 | 27.9 | 0.456 |

Notes:
- **A 6 mm limb does not help at 1.0 %.** For the same geometry it reaches the cap at 5/6 of the curvature. Its best is 22.5 J against 24.95 J, and that needs the primary at +52 mm (32 mm longer than today's) with the brace 13 mm behind the catch. It does fit the 25 mm stack (22.9 mm), where it beats the 5 mm limb by 0.3 J. No 6 mm case is valid at 0.77 %.
- **Energy, not fill, ranks the picks** (decision 2026-12-01 02:37). The max-fill point stores 1.0 J less than the max-energy point because its stroke is 19 mm shorter.
- The "primary inside" rows are the best among the rows that happen to satisfy the flag. No search was run along that boundary, so they are lower bounds: at least 21.6 J at ≤ 25 mm and 22.9 J at ≤ 30 mm.
- The 0.77 % point is nearly slack at brace (Tp 2.9 N) and no 0.77 % point fits 25 mm limbs.
- Every pick's strain is on the cap by construction, the max-energy picks have 0.0 to 0.3 mm between limb and cam, and one braces 0.22 mm behind the catch. STR-03 must take its margin on all three.
- Positions do not depend on E. Forces are at E 35 unless marked.

### 5.2 What each constraint costs (t 5, 1.0 %)

| Constraint set | ≤ 30 mm: best fill | best J | ≤ 25 mm: best fill | best J |
|---|---|---|---|---|
| all constraints | 0.3733 | 24.95 | 0.3300 | 22.18 |
| without the strain cap | 0.3922 | 29.22 | 0.3922 | 29.22 |
| without the width cap | 0.3733 | 25.52 | 0.3733 | 25.52 |
| without the cam keep-out | 0.3733 | 24.95 | 0.3300 | 22.18 |
| without the catch | 0.3733 | 24.95 | 0.3300 | 22.18 |
| rows over 120° rotation, other tests kept | 0.3995 | 24.12 | 0.3573 | 21.02 |
| discarded rows, other tests kept | 0.2993 | 18.45 | 0.2993 | 18.45 |

### 5.3 Frontier against the strain cap

Only the 1.0 % column (t 5 and t 6) and 0.77 % (t 5) were root-found. The other caps are the best grid points under the cap: lower bounds.

| Cap % | t 5 ≤ 30: fill | J | t 5 ≤ 25: fill | J | t 6 ≤ 30: fill | J | t 6 ≤ 25: fill | J |
|---|---|---|---|---|---|---|---|---|
| 0.77 | 0.236 | 14.43 | none | none | none | none | none | none |
| 0.8 | 0.2460 | 16.50 | none | none | 0.2555 | 18.30 | none | none |
| 0.9 | 0.3277 | 20.78 | 0.2796 | 17.55 | 0.2931 | 20.81 | 0.2924 | 19.44 |
| 1.0 | 0.3733 | 24.95 | 0.3300 | 22.18 | 0.3335 | 22.46 | 0.3335 | 22.46 |
| 1.1 | 0.3778 | 26.51 | 0.3438 | 24.54 | 0.3440 | 23.43 | 0.3440 | 23.43 |
| 1.2 | 0.3789 | 27.32 | 0.3789 | 27.32 | 0.3733 | 25.52 | 0.3733 | 25.52 |
| 1.3 | 0.3922 | 29.22 | 0.3922 | 29.22 | 0.3778 | 25.88 | 0.3778 | 25.88 |

## 6. Convergence and cross-checks

Every solver step changed together (draw step 0.5 mm, RK4 60 steps, cam polyline 0.025 mm): doubled, halved, quartered. Direct solves at the sized width.

| Pick | Quantity | ×2 coarser | nominal | /2 | /4 |
|---|---|---|---|---|---|
| Max energy B(−150, 0) | ΔU J | 24.949 | 24.947 | 24.946 | 24.946 |
| | fill | 0.33572 | 0.33569 | 0.33568 | 0.33568 |
| Max energy, own side B(−135, 20) | ΔU J | 24.806 | 24.804 | 24.804 | 24.803 |
| | fill | 0.33361 | 0.33358 | 0.33358 | 0.33358 |
| Max fill B(−107.5, 45) | ΔU J | 23.983 | 23.981 | 23.980 | 23.980 |
| | fill | 0.37337 | 0.37333 | 0.37332 | 0.37332 |

Peak (516.99 / 517.04 / 516.92 N), bending strain (0.9928 / 0.9928 / 0.9935 %), cam rotation (101.35 / 102.18 / 119.94°) and hand force (121.6 / 120.1 / 127.1 N) do not move in the digits shown. The energy moves by 0.003 J, always downward as the step shrinks.

| Main pick, direct solve | Peak N | ΔU J | Fill | Hand N |
|---|---|---|---|---|
| E 30 | 443.13 | 21.383 | 0.33569 | 104.2 |
| E 35 | 516.99 | 24.947 | 0.33569 | 121.6 |
| E 40 | 590.84 | 28.510 | 0.33569 | 139.0 |
| rectangular rip at the scaled_25mm width | 563.28 | 27.181 | 0.33569 | 132.5 |

- The 517 N sizing holds to ± 0.1 N in the direct solves (516.92 to 517.10).
- The rectangular line shows that the rip matters: at the scaled_25mm width a rectangular strip puts 563 N at the nut at E 35. The "(rect.)" width in §5.1 corrects for it.
- All direct solves of the picks are monotonic with the peak at the nut. W − ΔU is in `map_tables.md` (last table).

## 7. What the CAD has to settle before any of this is used

### 7.1 Limb width against the z stack

The limb's width runs along z. Read from the export meshes `data/cad_exports/2026-11-30_v1` (CAD geometry):

| Part | z in B |
|---|---|
| Lower limbs | −8.20 to 16.80 (centre 4.3) |
| Upper limbs | 30.00 to 55.00 (centre 42.5) |
| LeftCam, between the pair | 19.08 to 27.48 |
| Limb clamps (LimbClamp, ExtLimbClamp) | up to 18.68, and from 27.88 |
| Cable Ø3 on the cam | centre z 21.29 |

On these centres the gap between limb and cam is 14.78 − w/2 below and 15.02 − w/2 above (`assumed`, hand calculation): 2.28 / 2.52 mm at 25 mm, 0.03 / 0.27 mm at 29.5 mm, and an overlap of 0.19 mm at 29.93 mm. The clamp walls are 0.4 mm closer still. So no limb wider than 25 mm goes on today's stack without moving the limbs apart, about 2.5 mm each for 30 mm. That touches the riser holders, the limb clamps and the axle. Request CAD-1796097257.

### 7.2 The primary track past the R6 corner

Found while answering audit finding F6. The twin runs the primary R6 corner from 180° to 61.9° about its centre (cam frame). In the LeftCam export mesh the R6 groove (bottom r 4.50) is present from 180° to **131.8°** only; no groove vertices from there to 61.9°. Either a flat follows, which a display mesh shows without vertices, or the twin's pitch curve runs 70° (7.3 mm) past the real corner. Request CAD-1796092216.

Where the primary leaves the cam, least angle over the stroke: today's build 151°, strings-only pick 140°, the ≤ 25 mm "inside" picks 162–169°. The max-energy picks leave at 120.5°, 11° past; the max-fill pick at 78°, 54° past.

What it would change: if the string lifts off at the end of the corner instead of following an R6 arc, the tangent point is off by at most R·(1 − cos Δ) with R 6: 0.11 mm at 11°, 2.5 mm at 54°, on a lever arm of about 30 mm. So the max-energy numbers would barely move, but the string would bear on whatever follows the groove, an edge or a flat. The max-fill number is not to be trusted until the CAD answers.

### 7.3 Anchor positions

- **No anchor envelope exists yet.** CAD-02 delivered the knob geometry, not where a post may sit.
- **CableKnob and Tensioner** (export): knob x −195.69 to −180.69, z 18 to 22; Tensioner front edge x −180.70, y ± 35.2. Every anchor forward of about x −188 is off the Tensioner and needs a new bracket (figure 2).
- **Anchors with |y| < 15** put the +Y cable through the band where the carriage and string run (cable z 21.3, plates top 23.0), and both cables meet at y 0. The max-energy anchor B(−150, 0) and both "≤ 25 mm" centreline picks are there. The own-side picks give 0.15 J less at ≤ 30 mm and 0.35 J less at ≤ 25 mm.
- **Anchors near x −105 to −120, y 40 to 55** are 6 to 13 mm clear of the cam's swept radius and under the limb's sweep. A post there must sit between the two limbs of the pair and be carried by a bracket the limbs and cam clear.
- **Cable against the limb in XY.** Today's build already "crosses" the limb centreline in XY: the cable runs between the two limbs. So XY clearance is not a criterion and excludes nothing here.

## 8. Figures

1. `map_fill_vs_strain.png`: every solved geometry, fill against strain (t 5), class by colour (the two new exclusions included), frontier.
2. `map_anchor_best_fill.png`: anchor map in B, best valid energy and best valid fill per anchor; no-tangent anchors, anchors inside the cam, the CAD knob, the Tensioner outline, the body band and the solved axle positions.
3. `map_string_plane.png`: primary × cable plane at the CAD anchor and at the moved anchor with the densest grid, B(−165, −15), with the root-found 1.0 % line.
4. `map_draw_curves.png`: draw curves of the picks.
5. `map_energy_vs_hand.png`: stored energy at 517 N against lever hand force.

## 9. Reproduce

From the repository root. Use at most 4 workers on these PCs (`--workers`, default at most 4); about 55 solves a minute on Winder. Grid, hand and axle stages are resumable; a refine stage refuses to overwrite its file.

```
python -m px2_twin.sims.string_opt.sweep --stage coarse
python -m px2_twin.sims.string_opt.sweep --stage fine
python -m px2_twin.sims.string_opt.sweep --stage edge
python -m px2_twin.sims.string_opt.sweep --stage contour_coarse_1.0_5
python -m px2_twin.sims.string_opt.sweep --stage contour_fine_1.0_5
python -m px2_twin.sims.string_opt.sweep --stage contour_fine_1.0_6
python -m px2_twin.sims.string_opt.sweep --stage contour_fine_0.77_5
python -m px2_twin.sims.string_opt.sweep --stage contour_edge_1.0_5
python -m px2_twin.sims.string_opt.sweep --stage hand
python -m px2_twin.sims.string_opt.sweep --stage refine_energy   # rework: 5 mm strip along the no-tangent line
python -m px2_twin.sims.string_opt.sweep --stage refine_fill     # rework: 2.5 mm grid at the forward corner
python -m px2_twin.sims.string_opt.sweep --stage polish_1.0_5    # rework: roots just inside the cap
python -m px2_twin.sims.string_opt.sweep --stage polish_1.0_6
python -m px2_twin.sims.string_opt.sweep --stage polish_0.77_5
python -m px2_twin.sims.string_opt.sweep --stage axle            # rework: axle path and primary leaving point for the first sweep
python -m px2_twin.sims.string_opt.sweep --stage refine_corner   # rework: forward of refine_fill, up to the no-tangent line
python -m px2_twin.sims.string_opt.map_report            # map_sweep.csv, map_summary.json, map_tables.md, figures
python -m px2_twin.sims.string_opt.sweep --stage details # reads the picks from map_summary.json
python -m px2_twin.sims.string_opt.map_report --details audit_out/str02/details.json
python -m pytest -q px2_twin/sims/string_opt
```

The raw stage CSVs go to `audit_out/str02/` (git-ignored). `docs/strings/map_sweep.csv` is their merge and is enough to check every number here without re-solving: `map_summary.json` → `picks`, `limiting`, `frontier`, `valid_t5_cap1p0_w30`, `axle_envelope_check`, `suspect`, `corr_eta_fill_status_ok`.
