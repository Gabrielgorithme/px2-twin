# Strings, cable anchors and limb section: the design-space map (STR-02)

2026-12-01, WINDER, third issue (rework after audit STR-02.2). Preset `frozen_2026_11_29`, snapshot `2026-11-29_baseline`, solver `draw_force`, cams frozen. The second issue is in `docs/strings/_archive/map.issue2.md`.

Every number is `simulated` unless marked otherwise. E is `assumed` (35 GPa, range 30 to 40). The section is `scaled_25mm` (`assumed`, STR-01 §6.1). The 120° cam-rotation limit is `assumed` (lane brief). The lever hand force comes from `carriage_statics` (`simulated`, not audited for this use). Values read from the CAD export meshes are CAD geometry in a display tessellation. What is built on them is `assumed`: the z gaps, and the primary track past the R6 corner (§3.1), on which 500 of the 914 valid rows were solved.

The tables in §5 are copied by script from `docs/strings/map_tables.md`, which `map_report.py` generates from the data.

## 1. Answer

**With the cams frozen the best fill factor is 0.333 with the cable anchored where the CAD knob can sit, and 0.338 if the cable could run through the body. Today's build has 0.2625. The 41 J aim needs 0.545.**

| 517 N at the nut, E 35, strain ≤ 1.0 %, t 5 | Anchor B | Limb width | Fill | Stored J (E 30 / 35 / 40) | Hand N | What it needs that today's CAD does not have |
|---|---|---|---|---|---|---|
| Today's build | −188.2, 27.7 | 20.0 | 0.2625 | 16.9 / 19.76 / 22.6 | 100.9 | nothing (strain 1.009 % with the membrane term) |
| Strings only | −188.2, 27.7 | 20.5 | 0.2635 | 17.0 / 19.80 / 22.6 | 102.5 | nothing. Strings alone gain nothing |
| **Best fill and best energy, anchor on its own side** | −130, 25 | 29.9 | **0.333** † | 21.2 / **24.78** / 28.3 | 121.5 | knob 58 mm forward on a new bracket; limbs wider than the 25 mm stack; primary on the cam's flat at brace (`assumed` geometry) |
| Same, primary never on the flat | −135, 21.5 | 29.6 | 0.3323 | 21.2 / 24.68 / 28.2 | 119.8 | knob 53 mm forward, its cable loop touching the body plate; wider limbs |
| Same, knob moved in x only (CAD y) | −130, 27.7 | 29.6 | 0.3312 | 21.1 / 24.65 / 28.2 | 119.0 | knob 58 mm forward; wider limbs |
| Own side, limbs ≤ 25 mm (CAD stack) | −140, 37.5 | 24.9 | 0.296 † | 18.8 / 21.87 / 25.0 | 110.2 | knob 48 mm forward and 10 mm outboard; primary on the flat at brace |
| Own side, ≤ 25 mm, primary never on the flat | −115, 60 | 24.7 | 0.2886 | 18.5 / 21.58 / 24.7 | 102.9 | post 7.5 mm from the cam's sweep, between the limbs |
| Own side, hand force ≤ today's | −115, 60 | 23.6 | 0.277 † | 17.7 / 20.65 / 23.6 | 100.3 | same post; primary on the flat at brace |
| Any anchor (cable through the body) | −210, −80 | 29.9 | **0.338** † | 21.5 / **25.06** / 28.6 | 125.3 | not mountable: the +Y cable crosses the body plates and the other cable |
| Any anchor, limbs ≤ 25 mm | −200, −5 | 24.6 | 0.2965 | 19.1 / 22.27 / 25.5 | 112.3 | not mountable with the CAD knob (\|y\| < 21.5) |

† The primary lies on the cam's flat at brace. The sweep rows give these fills about 0.5 % high (0.3345 and 0.3396 for the two bold rows; the other two were not re-solved at other radii), because the flat is solved with a 400 mm radius. The bold values are the straight-flat limit (§6). Energies are not affected (0.004 J).

- **Best fill = best energy.** On the cam the CAD shows, the fill and the stored energy peak at the same builds. The second issue's separate "max fill" family (0.373 at B(−107.5, 45), short stroke) existed only on a piece of primary track the cam does not have. The same strings and anchor on the real track give 0.319 (§3.1).
- **Gain over today: 19.76 → 24.8 J (+25 %)**, about 16 J at the bolt at 65 % (`assumed`). It needs 29.6 to 29.9 mm limbs, which the 25 mm stack does not take. On the stack as drawn the gain is 19.76 → 21.9 J (+11 %).
- 41 J at 517 N needs a fill of 0.545. Out of reach by strings, anchor and section.
- Every row is at 443 N at E 30 and 591 N at E 40.

**What limits it, hardest first:**

1. **Limb material at the strain limit.** ΔU = η·EI·κ_max²·L, with κ_max = 2ε/t; η measures how evenly the bending fills the limb. Four 30 × 5 limbs at 1.0 % hold 58.5 J at uniform curvature (48.7 J with 25 mm limbs). The largest η in any valid-track geometry is 0.680, at B(−240, 60), on the edge of the searched range; auditor AUD-M extended the range to x −320, y 120 and found a plateau at 0.683. A sampled maximum, not a proof. At η 0.68 the ceiling is 39.8 J with 30 mm limbs and 33.1 J with 25 mm. 41 J needs η ≥ 0.70 (30 mm) or 0.84 (25 mm), whatever the fill.
2. **The fatter curves use the limb less evenly.** Over the 3 329 solved, non-slack geometries within 120° on CAD-shown track, η falls as the fill rises (correlation −0.73). Moving the anchor turns the limb load from column toward bending: column angle 23° → 37°. The best points have η 0.43 against today's 0.51, so they need 29.9 mm limbs where today's build needs 20.
3. **Limb width.** With the width free the best found is 26.8 J (a lower bound: no search was run there). The 30 mm stock caps it at 25.1 J, the 25 mm stack (§7.1) at **22.3 J** (21.9 J on the own side).
4. **Strain.** §5.3. At STR-05's draft limit of 0.77 % (unaudited) no geometry reaches 517 N with limbs of 30 mm or less. With 30 mm limbs the best is **15.7 J at 498 N**, below today's build, and slack to within 0.5 N at brace.
5. **Where the knob can sit.** The energy is a ridge that follows the cable's line of action (§5.4): 24.5 to 25.1 J from B(−210, −80) to B(−115, 45), flat to 0.1 J per 30 mm along it. The body plates cut the ridge at y 21.5, the cam at its forward end. The part of the ridge behind the plates (y < 21.5) is worth 0.3 J more at most. So the anchor position costs little, provided the anchor is on the ridge: the CAD anchor B(−188.2, 27.7) is 47 mm off it and gets nothing.
6. **The catch.** The best points brace 1.6 to 2.9 mm behind the catch seat. Without the catch test the best stays the same (§5.2).
7. **Hand force.** Over the 914 valid geometries every joule costs about 3.7 N at the lever grip (fit 0.273 J/N, figure 5). Held at today's 100.9 N, the gain stops at 20.7 J.

Not limits (corrections to the second issue):

- **The cable track.** The second issue's limit 5 was its cable-length convention, not the cam (§3.2). In the 1 899 solutions that recorded it, the cable leaves the R28 arc at 52.3° at the most (25.6° among valid rows); the arc ends at 56.5°.
- **Cam rotation.** The valid rows turn the cam 118.0° at the most and the best points 100 to 103°. The 15 rows beyond 120° that pass every other test reach 22.7 J, less than the best valid point.

A cam change is the only route to the 41 J aim with these limbs at 1.0 %. It must give fill ≥ 0.545 (force held through the stroke, by let-off or a rising lever ratio) and keep η ≥ 0.70 with 30 × 5 limbs, or ≥ 0.58 with 30 × 6. With 30 × 5 at 1.2 % the bound is η ≥ 0.49 (what-if). STR-03 writes the proposal. None is implemented here.

## 2. What was swept

| Axis | Range | How |
|---|---|---|
| Primary half, from the Load string 166.50 | −10 to +80 mm (today +20) | grid 10–15 mm, then root-finding on the strain line |
| Cable | 34 to 255 mm absolute (CAD 165.02) | grid 5–7.5 mm; 2.5 mm around the leading anchors |
| Cable anchor x in B | −240 to −85 (CAD −188.187) | 175 anchors: 161 from the first two issues, 12 on the lines y 21.5 and y 23.5, 2 beyond y −40 on the ridge |
| Cable anchor y in B | −80 to +75 (CAD +27.677) | |
| Limb width | whatever gives 517 N; reported against ≤ 30 (stock) and ≤ 25 (CAD stack) | exact scaling |
| Thickness | 5 and 6 mm | exact scaling |
| E | 30, 35, 40 GPa | exact scaling |

**6 710 full solutions** (`draw_force`, the whole limb–cam–string system at every hook position, brace to the nut), one row each in `docs/strings/map_sweep.csv` (8 006 rows with the 1 118 `no_reference` placeholders of §3.2). 6 061 rows are from the first two issues, on the twin's primary track. 1 945 are new, on the mesh track with absolute cable lengths: the 40 anchors of §3.2 (914 solves), the own-side lines, the ridge extension, the re-solve of every strain-line point that left the cam past the groove, and a 2.5 mm cable refinement around the leading anchors.

**Section and E are exact scalings.** The equilibrium is homogeneous in forces, moments and E·I. Positions, cam angles, curvature, stroke, fill and rotation depend only on the string lengths and the anchor. Every force and energy, the hand force included, scales with E·I. Bending strain is (t/2)·κ. `test_sweep.py` re-solves a moved-anchor geometry at 30 × 6 mm with E 40 and at 24 × 5 mm rectangular with E 30: the scaled values match to 10⁻⁶. So each geometry is solved once, at 20 × 5 and E 35, and the width is then sized to put 517 N at the nut at E 35.

**Resolution of the stated optima.**
- Anchors: 5 mm along the ridge (2.5 mm near its forward end), y 21.5 / 23.5 / 25 / 27.7 on the own-side edge.
- Cable: 2.5 mm at the leading anchors. The best point of an anchor sits where the strain line meets the 30 mm width line, so it moves with the cable step: neighbouring anchors on the ridge alternate between 24.6 and 24.9 J for that reason. Read the stated bests as ± 0.1 J.
- Primary: root-found; a search stops with the strain in [cap − 0.003 %, cap], never above it.

## 3. Feasibility

A geometry is valid for thickness t when all of these hold. The CSV has one column per test and `reject_1.0_w30` with the first that fails.

| Test | Rule | Source |
|---|---|---|
| Not slack | brace Tp > 0 and Ts > 0 | lane brief |
| Cam rotation | ≤ 120° | `assumed`, lane brief |
| Solved and conservative | work on the hook = ΔU within 0.01 J + 0.1 %; first solved point within 6 mm of brace | |
| **Primary on track the CAD shows** (`track_ok`) | solved on the mesh track, or solved on the twin's track with the string leaving the cam inside the R6 groove (≥ 131.8°) at brace and at full draw | §3.1; audit STR-02.2 F1 |
| Cable post outside the cam | post centre to cam axle ≥ **42.57 mm** at brace and every draw position (`post_axle_min_mm`, `cam_clear_mm`) | largest pitch radius 33.57 (same on both tracks) + CableKnob with its cable 9.0 (CAD-02) |
| Brace at or behind the catch | brace x ≤ **−38.01** (`catch_ok`) | HANDOFF 3.3, 4 |
| Width | ≤ 30 mm at 517 N (stock); also reported at ≤ 25 mm (CAD stack) | North Star 4; §7.1 |
| Strain | bending + membrane bound ≤ cap | the larger definition, audit STR-01.1 O1 |

Anchor sets (not validity tests; every pick is given per set):

| Set | Rule | Source |
|---|---|---|
| Own side (`own_side`) | post centre y ≥ **21.5** | SliderBody_OutPlateV2 outer face y 12.50, z up to 23.0, x −265.7 to +14.0 (export 2026-11-30_v1) + CableKnob with its cable R 9.0 at z 18–22. Audit STR-02.2 F3 |
| Own side, CAD-10 r2 | y ≥ 23.5 | request STR-1796099652 (CAD-10 r2, not audited): front-pin hardware stands outboard of the plates along x −164 to −5 |
| Any | none | anchors with \|y\| < 21.5 put the knob in the body plates; y ≤ −21.5 sends the +Y cable through the body. Upper bound only |

### 3.1 The primary track past the R6 corner

The frozen snapshot and HANDOFF 3.1 run the primary R6 corner (pitch radius 6.0) from 180° to 61.9° about its centre. The LeftCam mesh of export 2026-11-30_v1, cut in the primary string plane, has the R6 groove bottom (r 4.50) from 180° to **131.82°**, then a **straight flat 23.04 mm long** in the direction 42.10° (the arc's tangent there is 41.82°), then a corner of bottom radius **6.51 mm** (46 vertices, fit residual 0.012 mm) that turns 154°. Auditor AUD-W read the same (131.82°, 23.03 mm, 6.51 mm).

- The snapshot is frozen and is not edited. The corrected track is a new file, `px2_twin/sims/string_opt/primary_track_mesh_2026-11-30_v1.json`, written by `mesh_track.py` from the mesh. It is `assumed` until CAD-11 reads the sketch. `draw_force` is not modified: `mesh_track.primary_track("mesh")` swaps its cam polyline builder for one solve.
- Inside the groove the two tracks are the same curve. Today's build leaves at 151° at the least and is identical on both (517.01 N, 19.762 J, fill 0.26254, brace −38.047; tested).
- A string that leaves past 131.8° lies on the flat. The second issue's max-fill build, same strings, anchor and width: fill 0.3733 → **0.3188**, brace x −59.38 → −40.12, stroke 124.3 → 143.5 mm, cam rotation 119.9° → 110.4°, peak 517 → 512 N. The auditor found 0.3187.
- Stored energy, peak, strain and fill depend on the brace and full-draw poses only. So a twin-track row is kept when both poses leave inside the groove (454 of the valid rows), and rejected otherwise (`reject_1.0_w30 = primary_track`, 2 165 solved rows, 1 807 of them otherwise `ok`). Every such row that sat on a strain line (1.0 % at t 5 and t 6, 0.77 % at t 5) was solved again on the mesh track and the strain line found again (stages `mesh_resolve_*`, 637 solves).
- In a kept twin-track row the string may still pass the groove end in mid-draw. That changes the curve's shape (the auditor measured −3 N at the most, −1.5 %), not the energy or the fill. The hand force of such a row may be off by about 1 %.
- The flat is given a radius of 400 mm in the solver so that the tangent point moves continuously (sagitta 0.17 mm). This matters for the 460 valid rows that brace on the flat: their brace sits 0.4 to 0.7 mm too far back and their fill is about 0.5 % high. Energy, peak, strain and rotation do not move (§6, radii 200 to 6400 mm and the straight-flat limit). No such row is within 0.7 mm of the catch line, so no validity changes.
- The flat is laid along the tangent of the R6 arc at 131.82° (41.82°); the mesh gives 42.10°. Over 23 mm that is 0.11 mm at the far end.
- **What the string bears on along the flat is not known**: groove walls, or a bare edge. Every pick marked "on the flat" needs that answer from the CAD (CAD-11) before it is used.

### 3.2 Cable length is absolute; "no cable tangent" was a convention

The first two issues referenced each anchor's cable length to the length that puts the cam at the CAD Load pose with that anchor. 40 anchors have no cable tangent at that pose, so they got no reference and 1 118 grid cases were never solved. The second issue called this "the cable track of the frozen cam" and listed it as a limit. It is not: the lengthened-string builds never visit the CAD Load pose.

- `solve_case(..., ls_abs=)` takes the cable length in mm. No reference is needed. The 1 118 placeholder rows stay in the CSV with status `no_reference`.
- All 40 anchors are now solved: 914 solutions, cable in 5 mm steps over a 40 mm window, primary root-found on the 1.0 % line, plus one round at 2.5 mm between neighbouring cable lengths that failed for different reasons.
- **13 of the 40 have a valid point** (≤ 30 mm, 1.0 %), up to 25.01 J at B(−180, −40). The other 27 have none at ≤ 30 mm: 6 are next to the cam (x −85, and B(−95, 45), B(−95, 52.5)): inside the keep-out wherever they solve, and B(−85, 52.5) and B(−85, 60), 21 to 26 mm from the full-draw axle, do not solve on the 1.0 % line at all. The remaining 21 have solutions all along the 1.0 % line, and each fails a test that is not about the cable track: more than 30 mm of width for 517 N at the longer cables, more than 120° of rotation at the shorter ones, and for 9 of them the catch in between. The auditor's coarser search on the twin's track found 15 anchors with a valid point; on the mesh track it is 13.
- Whether the cable runs off its track is now read from the solved poses: `sec_leave_brace_deg`, `sec_leave_full_deg`, `sec_leave_max_deg`, the angle about the R28 centre where the cable leaves the arc, which ends at 56.5° (twin; the mesh has the groove bottom to 56.5–56.6°). Largest value over all 1 899 rows that record it: 52.3°.
- The old column `dLs_rel_mm` is kept where the reference exists. `Ls_mm` is the absolute length in every solved row.

### 3.3 Other notes on the tests

- The strain compared with the cap is the bending strain plus an upper bound on the membrane term (the full axle load taken as axial on the two limbs). It adds 0.006–0.009 %. On it today's build is at 1.009 %.
- **The axle path is solved, not assumed.** Today's build has the axle at B(−71.5, 129.3) at brace and B(−65.8, 65.0) at full draw. The post-to-axle distance is taken from each solution. 290 first-issue rows (strain above 1.3 % at t 5) carry an estimate (`post_axle_src = envelope`); they have no leaving angle either, so they are not valid rows now.
- **Slack is tested at brace, as the rule says.** In the new rows the least cable tension over the stroke is recorded too (`min_Ts_N`, `min_Tp_N`): it can be below the brace value (by up to 10 N at the reference section), and it is positive in every valid new row (least 5.1 N cable, 3.0 N primary, at 20 × 5 and E 35).

## 4. Excluded combinations (shown, not hidden)

By solver status, all 8 006 rows:

| Status | Rows | Where |
|---|---|---|
| ok (solved, not slack, ≤ 120°, conservative) | 5 136 | |
| slack at brace (Tp or Ts ≤ 0) | 859 | long primary with long cable, anchors rearward and outboard (grey ×, figures 1 and 3) |
| cam rotation > 120° | 567 | short primary with short cable, forward anchors (orange) |
| no reference length (never solved; superseded, §3.2) | 1 118 | the 40 anchors, first two issues |
| not solved | 178 | long cables next to slack cases; anchors next to the cam |
| discarded: energy not conserved or sweep stopped early | 148 | primary +60/+75 with a short cable; short cables at the 40 anchors. The sweep from the nut stops before brace |

First failing test at t 5, 1.0 %, ≤ 30 mm, for the 5 136 `ok` rows: primary on the twin's arc past the groove 1 807, cable post inside the cam 78, brace forward of the catch 689, width 977, strain 671, **valid 914** (135 anchors). Of the valid rows 547 have the anchor on its own side, 326 fit 25 mm limbs (190 on the own side), 500 were solved on the mesh track and 454 do not use the flat at brace or full draw.

- The `width` rows are mostly points on the 1.0 % line that need more than 30 mm for 517 N. With 30 mm limbs they are builds that peak below 517 N; counting them moves the best from 25.06 to 25.15 J (any anchor) and from 24.78 to 24.83 J (own side), at 516 N. Table in §5.5.
- The long-primary builds now brace at x −39 to −45, on the flat, not at −58 to −59. The second issue's note about the carriage running 21 mm before it meets the string no longer applies.

## 5. Results

### 5.1 Picks

Width is sized to 517 N at E 35; "(rect.)" is the width of a rectangular rip (STR-01 §6.1). Brace tensions and hand force at E 35. "Cable Δref" is `n/a` where the anchor has no Load-pose reference (§3.2).

| Pick | Anchor B | Primary Δ / half Lp | Cable Δref / Ls | Width (rect.) | Fill | Stored J E30 / 35 / 40 | Stroke | Strain % bend / +membr. | Cam rot. ° | Brace x (behind catch) | Post–axle min (clear of cam) | Track; primary leaves at brace / full ° (< 131.8 = on the flat) | Cable leaves R28 at, max ° (arc ends 56.5) | Limb–cam z gap lower / upper | Brace Tp / Ts N | Ts full E40 | Hand N E35 / E40 | Column ° | η |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| strings only (CAD anchor) | -188.2, 27.7 | +27.92 / 194.42 | -5.00 / 160.02 | 20.54 (18.85) | 0.2635 | 16.97 / **19.80** / 22.63 | 145.3 | 0.9898 / 0.9985 | 84.9 | -38.32 (0.31) | 128.3 (85.8) | twin; 157.4 / 164.3 | n/a | 4.51 / 4.75 | 17.6 / 24.4 | 420 | 102.5 / 117.2 | 23.2 | 0.505 |
| max energy, own side (y ≥ 21.5), ≤ 30 | -130.0, 25.0 | +36.14 / 202.64 | -2.50 / 113.64 | 29.90 (27.44) | 0.3345 | 21.24 / **24.78** / 28.32 | 143.3 | 0.9928 / 0.9985 | 103.4 | -40.34 (2.33) | 78.4 (35.9) | mesh; 54.7 / 153.8 | 12.3 | -0.17 / 0.07 | 45.4 / 58.9 | 417 | 121.5 / 138.8 | 37.1 | 0.431 |
| max energy, own side, y ≥ 23.5 (CAD-10 r2), ≤ 30 | -130.0, 25.0 | +36.14 / 202.64 | -2.50 / 113.64 | 29.90 (27.44) | 0.3345 | 21.24 / **24.78** / 28.32 | 143.3 | 0.9928 / 0.9985 | 103.4 | -40.34 (2.33) | 78.4 (35.9) | mesh; 54.7 / 153.8 | 12.3 | -0.17 / 0.07 | 45.4 / 58.9 | 417 | 121.5 / 138.8 | 37.1 | 0.431 |
| max energy, knob moved in x only, ≤ 30 | -130.0, 27.7 | +32.08 / 198.58 | -0.00 / 114.34 | 29.62 (27.19) | 0.3312 | 21.13 / **24.65** / 28.17 | 144.0 | 0.9930 / 0.9988 | 102.4 | -39.65 (1.64) | 76.9 (34.3) | mesh; 134.6 / 160.4 | 17.9 | -0.03 / 0.21 | 45.6 / 57.6 | 421 | 119.0 / 136.0 | 36.3 | 0.433 |
| max energy, own side, primary not on the flat, ≤ 30 | -135.0, 21.5 | +33.00 / 199.50 | -0.51 / 121.68 | 29.63 (27.20) | 0.3323 | 21.15 / **24.68** / 28.20 | 143.6 | 0.9923 / 0.9980 | 102.0 | -40.01 (2.00) | 84.5 (41.9) | mesh; 133.4 / 158.9 | 16.4 | -0.04 / 0.20 | 45.0 / 57.2 | 420 | 119.8 / 136.9 | 36.3 | 0.434 |
| max energy, own side, ≤ 25 (CAD stack) | -140.0, 37.5 | +40.46 / 206.96 | -10.00 / 107.02 | 24.89 (22.85) | 0.2957 | 18.75 / **21.87** / 25.00 | 143.1 | 0.9909 / 0.9978 | 98.8 | -40.58 (2.57) | 80.5 (38.0) | mesh; 54.3 / 145.3 | -8.6 | 2.33 / 2.57 | 32.4 / 46.9 | 402 | 110.2 / 126.0 | 29.8 | 0.459 |
| max energy, own side, primary not on the flat, ≤ 25 | -115.0, 60.0 | +30.64 / 197.14 | -5.00 / 80.30 | 24.67 (22.64) | 0.2886 | 18.50 / **21.58** / 24.67 | 144.7 | 0.9914 / 0.9986 | 100.9 | -38.99 (0.98) | 50.1 (7.5) | twin; 137.7 / 161.4 | n/a | 2.44 / 2.68 | 37.1 / 46.7 | 421 | 102.9 / 117.6 | 28.6 | 0.457 |
| max fill, own side, ≤ 30 | -130.0, 25.0 | +36.14 / 202.64 | -2.50 / 113.64 | 29.90 (27.44) | 0.3345 | 21.24 / **24.78** / 28.32 | 143.3 | 0.9928 / 0.9985 | 103.4 | -40.34 (2.33) | 78.4 (35.9) | mesh; 54.7 / 153.8 | 12.3 | -0.17 / 0.07 | 45.4 / 58.9 | 417 | 121.5 / 138.8 | 37.1 | 0.431 |
| max fill, own side, primary not on the flat, ≤ 30 | -135.0, 21.5 | +33.00 / 199.50 | -0.51 / 121.68 | 29.63 (27.20) | 0.3323 | 21.15 / **24.68** / 28.20 | 143.6 | 0.9923 / 0.9980 | 102.0 | -40.01 (2.00) | 84.5 (41.9) | mesh; 133.4 / 158.9 | 16.4 | -0.04 / 0.20 | 45.0 / 57.2 | 420 | 119.8 / 136.9 | 36.3 | 0.434 |
| max fill, own side, ≤ 25 | -140.0, 37.5 | +40.46 / 206.96 | -10.00 / 107.02 | 24.89 (22.85) | 0.2957 | 18.75 / **21.87** / 25.00 | 143.1 | 0.9909 / 0.9978 | 98.8 | -40.58 (2.57) | 80.5 (38.0) | mesh; 54.3 / 145.3 | -8.6 | 2.33 / 2.57 | 32.4 / 46.9 | 402 | 110.2 / 126.0 | 29.8 | 0.459 |
| max energy, any anchor (through the body), ≤ 30 | -210.0, -80.0 | +36.96 / 203.46 | n/a / 245.06 | 29.89 (27.43) | 0.3396 | 21.48 / **25.06** / 28.64 | 142.8 | 0.9928 / 0.9985 | 100.4 | -40.89 (2.88) | 208.0 (165.4) | mesh; 54.8 / 152.4 | 11.1 | -0.17 / 0.07 | 42.6 / 58.3 | 416 | 125.3 / 143.2 | 37.2 | 0.436 |
| max energy, any anchor, ≤ 25 | -200.0, -5.0 | +29.94 / 196.44 | -2.50 / 187.78 | 24.60 (22.58) | 0.2965 | 19.09 / **22.27** / 25.45 | 145.3 | 0.9914 / 0.9986 | 90.7 | -38.36 (0.35) | 152.9 (110.3) | mesh; 149.0 / 162.5 | 7.1 | 2.48 / 2.72 | 27.3 / 38.0 | 422 | 112.3 / 128.3 | 28.5 | 0.473 |
| max fill, any anchor, ≤ 30 | -210.0, -80.0 | +36.96 / 203.46 | n/a / 245.06 | 29.89 (27.43) | 0.3396 | 21.48 / **25.06** / 28.64 | 142.8 | 0.9928 / 0.9985 | 100.4 | -40.89 (2.88) | 208.0 (165.4) | mesh; 54.8 / 152.4 | 11.1 | -0.17 / 0.07 | 42.6 / 58.3 | 416 | 125.3 / 143.2 | 37.2 | 0.436 |
| max fill, any anchor, primary not on the flat, ≤ 30 | -150.0, 0.0 | +32.94 / 199.44 | +0.00 / 147.95 | 29.93 (27.47) | 0.3357 | 21.38 / **24.95** / 28.51 | 143.7 | 0.9928 / 0.9985 | 101.4 | -39.90 (1.89) | 109.4 (66.9) | twin; 134.2 / 159.1 | n/a | -0.19 / 0.05 | 44.9 / 57.9 | 420 | 121.6 / 139.0 | 36.9 | 0.434 |
| max energy, own side, hand ≤ today, ≤ 30 | -115.0, 60.0 | +44.13 / 210.62 | -15.00 / 70.30 | 23.63 (21.69) | 0.2774 | 17.70 / **20.65** / 23.60 | 144.0 | 0.9915 / 0.9986 | 103.2 | -39.63 (1.62) | 50.1 (7.5) | mesh; 52.7 / 138.9 | -17.2 | 2.97 / 3.21 | 32.4 / 50.0 | 384 | 100.3 / 114.6 | 28.8 | 0.456 |
| max energy, t 6, 1.0 %, own side, ≤ 30 | -95.0, 37.5 | +50.00 / 216.50 | n/a / 95.66 | 26.15 (24.00) | 0.3176 | 20.04 / **23.38** / 26.72 | 142.4 | 0.9644 / 0.9693 | 101.0 | -41.25 (3.24) | 55.9 (13.3) | mesh; 52.9 / 144.5 | 27.4 | 1.71 / 1.95 | 37.7 / 48.1 | 413 | 115.3 / 131.8 | 53.5 | 0.411 |
| max energy, 1.2 % what-if, own side, ≤ 30 | -115.0, 27.7 | +33.00 / 199.50 | n/a / 96.98 | 28.04 (25.73) | 0.3651 | 23.52 / **27.44** / 31.36 | 145.4 | 1.1026 / 1.1084 | 112.9 | -38.28 (0.27) | 59.7 (17.2) | mesh; 53.7 / 152.1 | 20.3 | 0.76 / 1.00 | 57.0 / 77.1 | 408 | 130.1 / 148.7 | 41.4 | 0.413 |
| max energy, 0.77 % (STR-05 draft), own side, ≤ 30 | none valid | | | | | | | | | | | | | | | | | | |
| max energy, t 6, 1.0 %, ≤ 30 | -95.0, 37.5 | +50.00 / 216.50 | n/a / 95.66 | 26.15 (24.00) | 0.3176 | 20.04 / **23.38** / 26.72 | 142.4 | 0.9644 / 0.9693 | 101.0 | -41.25 (3.24) | 55.9 (13.3) | mesh; 52.9 / 144.5 | 27.4 | 1.71 / 1.95 | 37.7 / 48.1 | 413 | 115.3 / 131.8 | 53.5 | 0.411 |
| max energy, t 6, 1.0 %, ≤ 25 | -105.0, 45.0 | +50.00 / 216.50 | n/a / 88.72 | 24.13 (22.15) | 0.3114 | 19.65 / **22.93** / 26.21 | 142.4 | 0.9842 / 0.9899 | 100.2 | -41.23 (3.22) | 55.2 (12.6) | mesh; 52.9 / 143.0 | 12.5 | 2.71 / 2.95 | 35.0 / 46.8 | 412 | 113.8 / 130.1 | 45.6 | 0.419 |
| max energy, 1.2 % what-if, ≤ 30 | -115.0, 0.0 | +33.00 / 199.50 | n/a / 122.42 | 29.58 (27.14) | 0.3774 | 24.35 / **28.41** / 32.47 | 145.6 | 1.1109 / 1.1161 | 114.7 | -38.05 (0.04) | 79.2 (36.6) | mesh; 53.5 / 152.5 | 31.4 | -0.01 / 0.23 | 61.7 / 82.5 | 405 | 133.3 / 152.4 | 47.7 | 0.399 |
| max energy, 1.2 % what-if, ≤ 25 | -165.0, -25.0 | +33.00 / 199.50 | n/a / 164.38 | 24.80 (22.77) | 0.3627 | 23.38 / **27.28** / 31.17 | 145.5 | 1.1461 / 1.1527 | 111.5 | -38.18 (0.17) | 128.5 (86.0) | mesh; 53.6 / 148.3 | 10.2 | 2.38 / 2.62 | 51.5 / 79.5 | 403 | 130.9 / 149.6 | 37.0 | 0.430 |
| max energy, 0.77 % (STR-05 draft), ≤ 30 | none valid | | | | | | | | | | | | | | | | | | |
| max energy, 0.77 %, ≤ 25 | none valid | | | | | | | | | | | | | | | | | | |

Notes:
- **A 6 mm limb does not help at 1.0 %.** Its best found is 23.4 J against 24.8 J (own side), with the primary 30 mm longer than today's. That point is at 0.969 %, not on the cap: the 40 anchors were root-found for t 5 only, so the 6 mm figures are lower bounds, by a few tenths of a joule at most. It fits the 25 mm stack at 22.9 J, 1.1 J more than the 5 mm limb there, with the post 13 mm from the cam's sweep. No 6 mm case is valid at 0.77 %.
- **Energy ranks the picks** (decision 2026-12-01 02:37). On the mesh track the same build has the best fill.
- The 1.2 % rows are what-ifs and lower bounds: no root search was run on a 1.2 % line.
- Every pick's strain is on the cap by construction, the best picks have −0.2 to +0.2 mm between limb and cam on today's centres, and the knob-in-x pick braces 1.6 mm behind the catch. STR-03 must take its margin on all three.
- Positions do not depend on E. Forces are at E 35 unless marked.

### 5.2 What each constraint costs (t 5, 1.0 %)

| Constraint set | ≤ 30 mm: best fill | ≤ 30 mm: best J | ≤ 25 mm: best fill | ≤ 25 mm: best J |
|---|---|---|---|---|
| all constraints | 0.3396 | 25.06 | 0.3015 | 22.27 |
| anchor on its own side | 0.3345 | 24.78 | 0.2957 | 21.87 |
| primary not on the flat | 0.3357 | 24.95 | 0.3015 | 22.27 |
| own side and primary not on the flat | 0.3323 | 24.68 | 0.2886 | 21.58 |
| without strain cap | 0.3774 | 28.41 | 0.3627 | 27.28 |
| without width cap | 0.3600 | 26.82 | 0.3600 | 26.82 |
| without cam keep out | 0.3396 | 25.06 | 0.3015 | 22.27 |
| without catch | 0.3396 | 25.06 | 0.3015 | 22.27 |
| over 120deg rotation | 0.3234 | 22.68 | n/a | n/a |
| discarded suspect | 0.3257 | 22.65 | n/a | n/a |
| twin arc the cam does not have | 0.3733 | 24.95 | 0.3300 | 22.18 |

The last line is the second issue's data set, kept to show what the track correction removed: its 0.3733 is on the arc the cam does not have. "Without" lines and the over-120° line are the best rows found, lower bounds.

### 5.3 Frontier against the strain cap

Only the 1.0 % line (t 5 and t 6) was root-found on the mesh track. The other caps are the best points found under the cap: lower bounds.

| Cap % | t 5 ≤ 30: fill | J | t 5 ≤ 25: fill | J | t 6 ≤ 30: fill | J | t 6 ≤ 25: fill | J |
|---|---|---|---|---|---|---|---|---|
| 0.8 | 0.2204 | 16.07 | n/a | n/a | n/a | n/a | n/a | n/a |
| 0.9 | 0.2710 | 20.18 | 0.2359 | 17.55 | 0.3040 | 22.22 | 0.2669 | 19.44 |
| 1.0 | 0.3396 | 25.06 | 0.3015 | 22.27 | 0.3176 | 23.38 | 0.3114 | 22.93 |
| 1.1 | 0.3729 | 28.01 | 0.3324 | 24.76 | 0.3347 | 24.93 | 0.3347 | 24.93 |
| 1.2 | 0.3774 | 28.41 | 0.3627 | 27.28 | 0.3599 | 26.82 | 0.3599 | 26.82 |
| 1.3 | 0.3774 | 28.41 | 0.3627 | 27.28 | 0.3736 | 28.03 | 0.3736 | 28.03 |

### 5.4 The ridge

Best valid energy per anchor (t 5, 1.0 %, ≤ 30 mm), along the cable's line of action, from far behind the body to the cam:

| Anchor B | −210, −80 | −195, −60 | −180, −40 | −165, −15 | −150, 0 | −145, 5 | −135, 20 | −135, 21.5 | −130, 25 | −130, 27.7 | −120, 40 | −115, 45 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Stored J | 25.06 | 25.04 | 25.01 | 24.83 | 24.95 | 24.89 | 24.80 | 24.68 | 24.78 | 24.65 | 24.55 | 24.64 |
| Fill | 0.3396 | 0.3393 | 0.3389 | 0.3334 | 0.3357 | 0.3363 | 0.3336 | 0.3323 | 0.3345 | 0.3312 | 0.3297 | 0.3313 |
| Side | through the body | | | | | | knob in the plate | own | own | own | own | own |

- Auditor AUD-W's observation O3 holds: anchors along the cable's line of action give nearly the same curve. Moving the anchor along it only changes how much the cable's direction swings over the stroke.
- **The best over all anchors is on the edge of the searched range, and the edge is not physical.** It is the far end of the ridge, B(−210, −80). The gain along the last 50 mm is 0.05 J (25.01 → 25.04 → 25.06) and falling: the limit is a cable of fixed direction, about 25.1 J. Every point of the ridge with y < 21.5 is behind the body plates or across the body, so this end is an upper bound, not a build.
- **On the own side both ends of the ridge are physical**: the plate at y 21.5 (the knob's cable loop touches it) and the cam keep-out forward of B(−115, 45) (12.7 mm clear there). Between them the ridge is flat within the cable step: 24.6 to 24.8 J.
- Off the ridge the energy falls 0.2 to 0.4 J per 5 mm sideways (B(−140, 15) 24.75 → B(−140, 21.5) 24.23 → B(−140, 23.5) 24.05).
- Fills in this table are sweep values. For the anchors that brace on the flat (the first three, B(−145, 5) and B(−130, 25)) the straight-flat value is about 0.0017 lower.

### 5.5 Limbs at the width cap, peak allowed below 517 N

| Cap %, thickness | Anchors | Width cap | Stored J E35 | Peak N E35 | Width | Fill | Stroke | Anchor B | Primary Δ | Cable Ls | Track | Brace Tp / Ts N | Hand N |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.77, t 5 | any | 30 | **15.65** | 498 | 30.00 | 0.2194 | 143.3 | -140.0, 60.0 | +31.24 | 114.75 | twin | 0.5 / 0.7 | 86.5 |
| 0.77, t 5 | own side | 30 | **15.65** | 498 | 30.00 | 0.2194 | 143.3 | -140.0, 60.0 | +31.24 | 114.75 | twin | 0.5 / 0.7 | 86.5 |
| 0.77, t 5 | any | 25 | **13.04** | 415 | 25.00 | 0.2194 | 143.3 | -140.0, 60.0 | +31.24 | 114.75 | twin | 0.4 / 0.6 | 72.1 |
| 0.77, t 5 | own side | 25 | **13.04** | 415 | 25.00 | 0.2194 | 143.3 | -140.0, 60.0 | +31.24 | 114.75 | twin | 0.4 / 0.6 | 72.1 |
| 1.0, t 5 | any | 30 | **25.15** | 516 | 30.00 | 0.3393 | 143.7 | -210.0, -80.0 | +33.51 | 247.56 | mesh | 43.3 / 57.8 | 124.0 |
| 1.0, t 5 | own side | 30 | **24.83** | 516 | 30.00 | 0.3349 | 143.7 | -130.0, 25.0 | +32.71 | 116.14 | twin | 46.5 / 58.4 | 120.0 |
| 1.0, t 5 | any | 25 | **22.40** | 514 | 25.00 | 0.3005 | 145.1 | -188.2, 0.0 | +30.58 | 175.13 | mesh | 29.4 / 40.7 | 112.3 |
| 1.0, t 5 | own side | 25 | **22.01** | 513 | 25.00 | 0.3012 | 142.5 | -140.0, 37.5 | +37.04 | 109.52 | mesh | 33.8 / 44.8 | 110.1 |
| 1.2, t 5 | any | 30 | **28.41** | 517 | 29.58 | 0.3774 | 145.6 | -115.0, 0.0 | +33.00 | 122.42 | mesh | 61.7 / 82.5 | 133.3 |
| 1.2, t 5 | own side | 30 | **27.44** | 517 | 28.04 | 0.3651 | 145.4 | -115.0, 27.7 | +33.00 | 96.98 | mesh | 57.0 / 77.1 | 130.1 |
| 1.2, t 5 | any | 25 | **27.28** | 517 | 24.80 | 0.3627 | 145.5 | -165.0, -25.0 | +33.00 | 164.38 | mesh | 51.5 / 79.5 | 130.9 |
| 1.2, t 5 | own side | 25 | **26.58** | 517 | 24.99 | 0.3536 | 145.4 | -130.0, 21.5 | +33.00 | 107.60 | mesh | 51.3 / 74.4 | 126.9 |
| 0.77, t 6 | any | 30 | none | | | | | | | | | | |
| 0.77, t 6 | own side | 30 | none | | | | | | | | | | |
| 0.77, t 6 | any | 25 | none | | | | | | | | | | |
| 0.77, t 6 | own side | 25 | none | | | | | | | | | | |
| 1.0, t 6 | any | 30 | **23.38** | 517 | 26.15 | 0.3176 | 142.4 | -95.0, 37.5 | +50.00 | 95.66 | mesh | 37.7 / 48.1 | 115.3 |
| 1.0, t 6 | own side | 30 | **23.38** | 517 | 26.15 | 0.3176 | 142.4 | -95.0, 37.5 | +50.00 | 95.66 | mesh | 37.7 / 48.1 | 115.3 |
| 1.0, t 6 | any | 25 | **22.93** | 517 | 24.13 | 0.3114 | 142.4 | -105.0, 45.0 | +50.00 | 88.72 | mesh | 35.0 / 46.8 | 113.8 |
| 1.0, t 6 | own side | 25 | **22.93** | 517 | 24.13 | 0.3114 | 142.4 | -105.0, 45.0 | +50.00 | 88.72 | mesh | 35.0 / 46.8 | 113.8 |
| 1.2, t 6 | any | 30 | **26.82** | 517 | 20.02 | 0.3595 | 144.3 | -120.0, -40.0 | +37.35 | 169.37 | mesh | 56.3 / 72.3 | 128.6 |
| 1.2, t 6 | own side | 30 | **26.59** | 517 | 20.12 | 0.3556 | 144.6 | -95.0, 37.5 | +41.35 | 85.66 | mesh | 56.1 / 73.0 | 124.7 |
| 1.2, t 6 | any | 25 | **26.82** | 517 | 20.02 | 0.3595 | 144.3 | -120.0, -40.0 | +37.35 | 169.37 | mesh | 56.3 / 72.3 | 128.6 |
| 1.2, t 6 | own side | 25 | **26.59** | 517 | 20.12 | 0.3556 | 144.6 | -95.0, 37.5 | +41.35 | 85.66 | mesh | 56.1 / 73.0 | 124.7 |

At 0.77 % the best point is slack to within 0.5 N at brace. It is the edge of the slack region, not a build.

## 6. Convergence and cross-checks

Direct solves of the picks at the sized width, with the absolute cable length and the track of the pick. Every solver step changed together (draw step 0.5 mm, RK4 60 steps, cam polyline 0.025 mm): doubled, halved, quartered. For picks on the mesh track, the flat's radius (nominal 400 mm) at 200 and 1600 mm, and the same build on the twin's track.

| Run | Peak N | ΔU J | Fill | Strain % (bending) | Cam rot. ° | Brace x | Hand N | W − ΔU mJ | Monotonic |
|---|---|---|---|---|---|---|---|---|---|
| today's build | 517.012 | 19.7624 | 0.26254 | 1.0004 | 85.523 | -38.047 | 100.93 | -0.45 | True |
| today's build, mesh track | 517.012 | 19.7624 | 0.26254 | 1.0004 | 85.523 | -38.047 | 100.93 | -0.45 | True |
| max energy, own side, <= 30 | 517.073 | 24.7821 | 0.33446 | 0.9928 | 103.408 | -40.342 | 121.50 | -1.92 | True |
| max energy, own side y >= 23.5, <= 30 | 517.073 | 24.7821 | 0.33446 | 0.9928 | 103.408 | -40.342 | 121.50 | -1.92 | True |
| max energy, knob moved along x only (CAD y) | 516.992 | 24.6515 | 0.33115 | 0.9930 | 102.358 | -39.653 | 118.98 | -2.73 | True |
| max energy, own side, primary not on the flat | 516.981 | 24.6762 | 0.33232 | 0.9923 | 102.003 | -40.012 | 119.79 | -2.12 | True |
| max energy, own side, <= 25 (CAD stack) | 516.966 | 21.8698 | 0.29570 | 0.9909 | 98.757 | -40.580 | 110.23 | -1.40 | True |
| max energy, own side, not on the flat, <= 25 | 516.959 | 21.5833 | 0.28863 | 0.9914 | 100.933 | -38.991 | 102.89 | -1.37 | True |
| max fill, own side | 517.073 | 24.7821 | 0.33446 | 0.9928 | 103.408 | -40.342 | 121.50 | -1.92 | True |
| max fill, own side, primary not on the flat | 516.981 | 24.6762 | 0.33232 | 0.9923 | 102.003 | -40.012 | 119.79 | -2.12 | True |
| max energy, any anchor (through the body) | 516.970 | 25.0614 | 0.33959 | 0.9928 | 100.374 | -40.891 | 125.32 | -1.80 | True |
| max fill, any anchor | 516.970 | 25.0614 | 0.33959 | 0.9928 | 100.374 | -40.891 | 125.32 | -1.80 | True |
| strings only (CAD anchor) | 517.044 | 19.7990 | 0.26349 | 0.9898 | 84.891 | -38.315 | 102.55 | -0.56 | True |
| max energy, own side, hand <= today | 517.020 | 20.6537 | 0.27738 | 0.9915 | 103.165 | -39.625 | 100.29 | -1.19 | True |
| max energy, t6, own side | 517.042 | 23.3856 | 0.31764 | 0.9644 | 101.046 | -41.251 | 115.31 | -2.94 | True |
| max energy, 1.2 % (what-if), own side | 517.073 | 27.4398 | 0.36508 | 1.1026 | 112.885 | -38.283 | 130.11 | -2.51 | True |
| conv | max energy, own side, <= 30 | all steps x2 (coarser) | 517.074 | 24.7843 | 0.33448 | 0.9928 | 103.408 | -40.342 | 121.50 | -3.03 | True |
| conv | max energy, own side, <= 30 | all steps /2 | 517.073 | 24.7816 | 0.33445 | 0.9928 | 103.408 | -40.342 | 121.50 | -1.88 | True |
| conv | max energy, own side, <= 30 | all steps /4 | 517.073 | 24.7815 | 0.33445 | 0.9928 | 103.408 | -40.342 | 121.50 | -1.99 | True |
| conv | max energy, any anchor (through the body) | all steps x2 (coarser) | 516.970 | 25.0636 | 0.33962 | 0.9928 | 100.374 | -40.891 | 125.32 | -3.69 | True |
| conv | max energy, any anchor (through the body) | all steps /2 | 516.970 | 25.0609 | 0.33959 | 0.9928 | 100.374 | -40.891 | 125.32 | -1.69 | True |
| conv | max energy, any anchor (through the body) | all steps /4 | 516.970 | 25.0607 | 0.33958 | 0.9928 | 100.374 | -40.891 | 125.32 | -1.77 | True |
| main pick, E 30 | 443.206 | 21.2418 | 0.33446 | 0.9928 | 103.408 | -40.342 | 104.14 | -1.65 | True |
| main pick, E 40 | 590.941 | 28.3224 | 0.33446 | 0.9928 | 103.408 | -40.342 | 138.86 | -2.20 | True |
| main pick, rectangular rip | 563.377 | 27.0014 | 0.33446 | 0.9928 | 103.408 | -40.342 | 132.38 | -2.09 | True |

- Solver steps: the best own-side pick gives ΔU 24.784 / 24.782 / 24.782 / 24.781 J and fill 0.33448 / 0.33446 / 0.33445 / 0.33445 at ×2 / nominal / ÷2 / ÷4. The any-anchor pick: 25.064 / 25.061 / 25.061 / 25.061 J, fill 0.33962 / 0.33959 / 0.33959 / 0.33958. Peak, strain, rotation, brace and hand force do not move in the digits shown. The energy moves by 0.003 J, always downward as the step shrinks.
- E: the main pick gives 443.2 / 517.1 / 590.9 N and 21.24 / 24.78 / 28.32 J at E 30 / 35 / 40; fill 0.33446 at all three.
- The rectangular line shows that the rip matters: at the scaled_25mm width a rectangular strip puts 563 N at the nut at E 35. The "(rect.)" width in §5.1 corrects for it.
- Today's build is the same on both tracks to the last digit shown.
- All direct solves are monotonic with the peak at the nut; |W − ΔU| ≤ 3.7 mJ.

**Radius given to the flat.** Same build and width; only the radius changes.

| Pick | Flat radius mm | Fill | ΔU J | Stroke | Brace x | Peak N | Cam rot. ° |
|---|---|---|---|---|---|---|---|
| max energy, own side, <= 30 | 200 | 0.33594 | 24.7843 | 142.68 | -40.96 | 517.07 | 103.43 |
| max energy, own side, <= 30 | 400 | 0.33446 | 24.7821 | 143.30 | -40.34 | 517.07 | 103.41 |
| max energy, own side, <= 30 | 800 | 0.33363 | 24.7802 | 143.64 | -40.00 | 517.07 | 103.39 |
| max energy, own side, <= 30 | 1600 | 0.33321 | 24.7790 | 143.82 | -39.83 | 517.07 | 103.37 |
| max energy, own side, <= 30 | 3200 | 0.33300 | 24.7784 | 143.90 | -39.74 | 517.07 | 103.36 |
| max energy, own side, <= 30 | 6400 | 0.33290 | 24.7780 | 143.95 | -39.69 | 517.07 | 103.36 |
| max energy, own side, <= 30 | **straight flat (limit)** | 0.33279 | 24.7777 | 143.99 | -39.65 | 517.07 | 103.36 |
| max energy, own side, <= 30 | twin's R6 arc (not on the part) | 0.33799 | 24.7868 | 141.83 | -41.82 | 517.07 | 103.46 |
| max energy, any anchor (through the body) | 200 | 0.34058 | 25.0622 | 142.34 | -41.30 | 516.97 | 100.38 |
| max energy, any anchor (through the body) | 400 | 0.33959 | 25.0614 | 142.75 | -40.89 | 516.97 | 100.37 |
| max energy, any anchor (through the body) | 800 | 0.33878 | 25.0604 | 143.09 | -40.55 | 516.97 | 100.36 |
| max energy, any anchor (through the body) | 1600 | 0.33837 | 25.0597 | 143.26 | -40.38 | 516.97 | 100.35 |
| max energy, any anchor (through the body) | 3200 | 0.33816 | 25.0593 | 143.35 | -40.30 | 516.97 | 100.35 |
| max energy, any anchor (through the body) | 6400 | 0.33805 | 25.0591 | 143.39 | -40.25 | 516.97 | 100.35 |
| max energy, any anchor (through the body) | **straight flat (limit)** | 0.33795 | 25.0589 | 143.43 | -40.21 | 516.97 | 100.34 |
| max energy, any anchor (through the body) | twin's R6 arc (not on the part) | 0.34157 | 25.0629 | 141.93 | -41.71 | 516.97 | 100.39 |

- The fill moves with the radius as 1/R: 0.3359 → 0.3345 → 0.3336 → 0.3332 → 0.3330 → 0.3329 for the own-side pick, limit **0.3328**. The any-anchor pick: limit **0.3379**. The brace moves 0.69 mm forward between 400 mm and the limit; ΔU moves 0.004 J, the peak not at all.
- The other own-side pick, B(−135, 21.5), never touches the flat and has 0.3323 with no such correction. Two builds, two routes, the same answer: **0.333**.
- The last line of each block is the same build on the twin's R6 arc: 0.338 and 0.342. For these builds, which brace just past the groove end, the track correction is worth 0.005 of fill. For the second issue's max-fill build, which braced 49° past it, it was 0.055.

Independent check: auditor AUD-W solved ten cases with his own elastica (`solve_ivp`, tolerance 10⁻¹¹), closed-form arc lengths and tangency tests, among them one anchor of §3.2. Worst residuals over 30 states: axle closure 1.6·10⁻⁷ mm, string and cable length 0.007 mm, ΔU against this solver 0.0006 J, fill 0.00002 (audit STR-02.2, "Checked and fine"). He also checked that the cable does not pass through the cam body in those cases. Neither check has been repeated on the new picks of this issue.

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

On these centres the gap between limb and cam is 14.78 − w/2 below and 15.02 − w/2 above (`assumed`, hand calculation): 2.28 / 2.52 mm at 25 mm, an overlap of 0.17 mm at 29.90 mm. So no limb wider than 25 mm goes on today's stack. CAD-10 (not merged when this was written) answers request CAD-1796097257: the stack can grow outward with the limb-to-cam gaps unchanged; LimbClamp ×4, spacers ×4 and screws change.

### 7.2 The primary track

§3.1. Request CAD-1796092216 became board task CAD-11 (read the sketch: what follows the R6 corner, where the groove walls end). Until it is done the mesh track is `assumed`, and so is every pick whose "Track" column says `mesh` with a brace angle under 131.8°.

### 7.3 Anchor positions

- **This map is not an anchor envelope.** CAD-10 r2 (not audited) gives one; board task STR-13 re-runs the map inside it, per carrier, and STR-03 takes its anchors from STR-13. What this issue fixes is the own-side rule (y ≥ 21.5) and the y ≥ 23.5 variant.
- **CableKnob and Tensioner** (export): knob x −195.69 to −180.69, z 18 to 22; Tensioner front edge x −180.70, y ± 35.2. Every anchor forward of about x −188 is off the Tensioner and needs a new bracket (figure 2). The best own-side anchors are 53 to 73 mm forward of the CAD knob.
- **B(−135, 21.5)** has the knob's cable loop touching the plate face (0.0 mm). B(−130, 25) has 3.5 mm, and passes CAD-10 r2's y ≥ 23.5.
- **Anchors near x −105 to −120, y 40 to 60** are 7 to 13 mm clear of the cam's swept radius and under the limb's sweep. CAD-10: B(−115, 45) is in free space but has no carrier.
- **Cable against the limb in XY.** Today's build already crosses the limb centreline in XY: the cable runs between the two limbs. So XY clearance excludes nothing here.

## 8. Figures

1. `map_fill_vs_strain.png`: every solved geometry, fill against strain (t 5), class by colour; the twin-arc rows the track correction removed are in pale violet; frontier.
2. `map_anchor_best_fill.png`: anchor map in B, best valid energy and best valid fill per anchor; the body plates (|y| < 12.5) and the band where the CAD knob does not fit (|y| < 21.5); anchors inside the cam; the CAD knob, the Tensioner outline and the solved axle positions.
3. `map_string_plane.png`: primary × cable plane at the CAD anchor and at B(−165, −15), first-issue grids, with the twin-track points past the groove marked.
4. `map_draw_curves.png`: draw curves of the picks.
5. `map_energy_vs_hand.png`: stored energy at 517 N against lever hand force.

## 9. Reproduce

From the repository root. Use at most 4 workers on these PCs (`--workers`, default at most 4); about 60 solves a minute on Winder. All stages are resumable or refuse to overwrite their file.

```
# first two issues (twin track, cable relative to the Load-pose reference)
python -m px2_twin.sims.string_opt.sweep --stage coarse
python -m px2_twin.sims.string_opt.sweep --stage fine
python -m px2_twin.sims.string_opt.sweep --stage edge
python -m px2_twin.sims.string_opt.sweep --stage contour_coarse_1.0_5
python -m px2_twin.sims.string_opt.sweep --stage contour_fine_1.0_5
python -m px2_twin.sims.string_opt.sweep --stage contour_fine_1.0_6
python -m px2_twin.sims.string_opt.sweep --stage contour_fine_0.77_5
python -m px2_twin.sims.string_opt.sweep --stage contour_edge_1.0_5
python -m px2_twin.sims.string_opt.sweep --stage hand
python -m px2_twin.sims.string_opt.sweep --stage refine_energy
python -m px2_twin.sims.string_opt.sweep --stage refine_fill
python -m px2_twin.sims.string_opt.sweep --stage polish_1.0_5
python -m px2_twin.sims.string_opt.sweep --stage polish_1.0_6
python -m px2_twin.sims.string_opt.sweep --stage polish_0.77_5
python -m px2_twin.sims.string_opt.sweep --stage axle
python -m px2_twin.sims.string_opt.sweep --stage refine_corner
# third issue (mesh track, absolute cable length)
python -m px2_twin.sims.string_opt.mesh_track                       # prints the track read from the mesh
python -m px2_twin.sims.string_opt.sweep --stage abs_notan          # the 40 anchors of section 3.2
python -m px2_twin.sims.string_opt.sweep --stage abs_own            # anchors on y 21.5 and y 23.5
python -m px2_twin.sims.string_opt.sweep --stage mesh_resolve_1.0_5 # strain-line points past the groove, t 5
python -m px2_twin.sims.string_opt.sweep --stage abs_ridge          # two anchors beyond y -40 on the ridge
python -m px2_twin.sims.string_opt.sweep --stage mesh_resolve_1.0_6_valid
python -m px2_twin.sims.string_opt.sweep --stage mesh_resolve_0.77_5_valid
python -m px2_twin.sims.string_opt.sweep --stage abs_refine1        # cable +/- 2.5 and 5 mm at the leading anchors
python -m px2_twin.sims.string_opt.sweep --stage mesh_resolve_0.77_5
python -m px2_twin.sims.string_opt.sweep --stage abs_notan_wide     # the 40 anchors, cable window widened
python -m px2_twin.sims.string_opt.sweep --stage abs_refine2
python -m px2_twin.sims.string_opt.sweep --stage abs_gap1           # 2.5 mm between cable lengths that fail differently
python -m px2_twin.sims.string_opt.map_report            # map_sweep.csv, map_summary.json, map_tables.md, figures
python -m px2_twin.sims.string_opt.sweep --stage details # reads the picks from map_summary.json
python -m px2_twin.sims.string_opt.map_report --details audit_out/str02/details.json
python -m pytest -q px2_twin/sims/string_opt
```

The refine and gap stages read the data solved so far, so their job lists depend on the order above. The raw stage CSVs go to `audit_out/str02/` (git-ignored). `docs/strings/map_sweep.csv` is their merge and is enough to check every number here without re-solving: columns `track`, `track_ok`, `own_side`, `valid_1.0_w30`, `valid_1.0_w25`, `reject_1.0_w30`, `sec_leave_max_deg`, `stored517_J`, `width517_t5_mm`, `strain_t5_pct`; `map_summary.json` → `picks`, `limiting`, `frontier`, `width_capped`, `valid_t5_cap1p0_w30`, `details`.
