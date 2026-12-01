# Nut pivot at the CAD bore (B z 16.0): the latch run where the nut really turns (TRIG-14)

2026-12-01, TRIG lane, PC Winder. Frame B, mm, N, deg. Every latch number here is `simulated` (2D latch twin, rigid
parts, Coulomb friction, quasi-static); geometry numbers are CAD or derived from CAD; springs, friction and material
constants are `assumed`. Nothing here is measured or validated. No check, threshold, window, tolerance band, test or
preset was changed.

@@HEADLINE@@

## 1. Where the simulator nut and its z 17.0 come from, and what each design is drawn with

**The simulator polygon.** `CadSnapshot.latch.nut_poly_rel` (`px2_twin/core/cad_import.py`, snapshot
`2026-11-29_baseline`) is `Handoff_2026-11-29/data/latch_geom_nut_frame.json` key `"nut"` (85 points), in the latch
simulator frame N. HANDOFF.md §2: "N — latch simulator frame. x_N rearward, y_N up, origin at the nut axis from
`Nut_Slider_study.step`", `x_B = −185.99 − x_N`, `z_B = 17.00 + y_N`. So the 17.0 is the nut axis of the
`Nut_Slider_study.step` study, and the polygon is that study's nut. It is not NutV2: lower flank R 6.750 about
N(−1.249, −0.028) against NutV2's R 5.4652 about its bore N(−0.003, −1.000); the simulator's pivot lies on its own
shelf line (0.002 mm), NutV2's bore is 1.000 mm below its shelf (CAD-02, `2026-12-01_asbuilt.json`
`nut_pivot.discrepancy_1mm`, merged). The handoff does not name the nut revision of that STEP beyond the file name;
HANDOFF §2 already listed the 1 mm as an open discrepancy. The latch simulator's frame origin
(`px2_twin/core/frames.py` `DEFAULT_NUT_ORIGIN_B = (−185.99, 17.0)`) is the same point.

**The CAD.** NutV2-1, its M3x35-23-1 screw and the d3.0 holes of SliderBody_MidPlateV2-1,
MirrorSliderBody_MidPlateV2-2, SliderBody_OutPlateV2-1 and both SliderBody_MidPlate2 are coaxial at
B(−185.9867, 16.0) (CAD-02 `nut_pivot`, merged; CAD-12 `pivot_pins.nut`, `2026-12-01_asbuilt_3.json` on
`origin/task/CAD-12`, not merged). Gabriel 2026-12-01: the bore at z 16.0 stands as built.

| Design (this doc) | Nut outline | Nut drawn about | Nut turns about | Sear, trigger | Where |
|---|---|---|---|---|---|
| as-built CAD parts (`asbuilt16`) | CAD NutV2-1, face y 3.4 (band 1.5..3.4) | its bore B(−185.9867, 16.0) | B(−185.9867, 16.0) | CAD Sear-1 (±5.25 face), CAD TriggerLeft-1 y 0 face (notch closed, band 2.1..3.75), CAD pivots | `nut_pivot_cases.asbuilt_spec`, `nut_pivot_asbuilt_spec.json` |
| as-built, bore moved (`asbuilt17`) | same, same place in B | — | B(−185.9867, 17.0) | same | same |
| legacy presets (`legacy17` = `asbuilt_2026_12_01`; also `frozen_2026_11_29`, `cad_baseline`, `asbuilt_2026_11_30`) | simulator nut (STEP study) | N(0,0) = B z 17.0 | B(−185.99, 17.0) | simulator sear and trigger (legacy polygons) | `CadSnapshot.latch.*_poly_rel` |
| `frozen_cad_nut_z16` (not run here) | simulator nut | moved with the pivot to z 16.0 | B(−185.99, 16.0) | legacy | the mix the task forbids |
| **v3 candidate as committed** (`v3a16`) | **simulator nut base** (claws, groove, front) + v3 periphery, notch, blade | the generator places `nut_poly_rel` at `nut_pivot_B` z 16.0, i.e. **1.0 mm below where it was drawn** | B(−185.99, 16.0) | v3 sear (derived from the nut pivot), v3 trigger = legacy trigger outline below z −3 + v3 arm and blade | `trigger_v3.py` `_nut(p, L, lc.nut_poly_rel)`, preset `trigger_v3_candidate` |
| v3 re-derived about the bore (`v3b16`) | CAD NutV2-1 base kept where the CAD has it + v3 features | B(−185.9867, 16.0) | B(−185.9867, 16.0) | v3, derived from that pivot | generator option `nut_base: "cad_nutv2"` (new, this task) |
| v3 with the bore moved (`v3c17`) | CAD NutV2-1 base kept where the CAD has it + v3 features | B(−185.9867, 17.0) | B(−185.9867, 17.0) | v3, derived from that pivot (sear pivot 1.0 mm higher) | same option, `nut_pivot_B` z 17.0 |

So the committed v3 candidate is the "new pivot with the old polygon" mix the task forbids: its nut turns about the
CAD bore, but its claws, groove, closer face and front are the STEP-study nut moved down 1.0 mm (figure
`nut_pivot_nut_bases.png`: red dashed against the blue NutV2). Its v3 features (periphery R 8, notch, catch blade) are
built about the 16.0 pivot and are self-consistent. The string's lever arm is where it shows: 8.50 mm in `v3a16`
against 8.97 in `v3b16` (§4).

The new generator option leaves the committed candidate bit-identical (`nut_base` default `"sim"`; the spec file
regenerates exactly, tested in `test_trig14.py`).

![nut bases](nut_pivot_nut_bases.png)

## 2. Y bands and common width of each contact pair (before any plan-view contact)

| Pair | Part A y | Part B y | Common y, width | Source |
|---|---|---|---|---|
| as-built nut-sear | NutV2 −3.4..+3.4 (slot \|y\| < 1.5 is in the head, z ≥ 22.5) | Sear −5.25..+5.25 | −3.4..+3.4, **6.80** | TRIG-16 doc §4 (CAD-02, merged); CAD-12 `nut_sear_least_distance.y_extent` |
| as-built sear-trigger | Sear −5.25..+5.25 | TriggerLeft 0..5.25, TriggerRight −5.25..0 (the R 0.25 corner is in every band) | −5.25..+5.25, **10.50** | TRIG-16 §4 |
| as-built nut-closer | NutV2 −3.4..+3.4 | closer bushings `2x1 Oblong Slider Trimmed-1` y 2.5..7.5 and its mirror −7.5..−2.5 | 2.5..3.4 and −3.4..−2.5, **2 × 0.90 = 1.80** | CAD-12 `closer_bushing` (origin/task/CAD-12); CAD-03 `midarm_centred` (closer faces at \|y\| 2.5) |
| v3 nut-sear | nut 6.6 (±3.3), catch blade 6.6 | nose cross dowel Ø3 × 10 across the cheeks (\|y\| 3.55..5.30) | **6.6** (blade length) | `docs/trigger_v2/04_handoff.md` |
| v3 sear-trigger | tail dowel Ø2 × 6 on the centre plate (±3.45) | trigger blade insert ≥ 6.5 wide, centred | **6.0** (dowel length) | same |
| v3 nut-closer | nut ±3.3 | closer bushings \|y\| 2.5..7.5 | **2 × 0.80 = 1.60** | same + CAD-12 |

The simulator's closer is still the legacy "closer bushing" polygon (`CadSnapshot.latch.bush_upper_plate_C`) for every
design: the CAD closer is read by CAD-12 but its orientation at full draw is flagged unresolved there (Parallel14 keeps
the stow angle; "in the 4.2 mm straight slot at z 17 it cannot fit in that orientation"). So the nut-closer contact of
every run below is the legacy closer on the design's nut; it is reported, and its common width is the 1.6–1.8 mm above,
not a part thickness. No closer stress rule is evaluated here.

Not modelled, stated: the trigger blade is rounded (VarFillet1 0 to 5 mm; the flat at \|y\| 3.75 is 119.1 mm² of
317.4 mm² of outline) — the contact corner (R 0.25, Fillet1) is in every band, so the plan-view contact is unchanged,
but the width a blade load spreads over is not 10.5 below z −8. Edge treatments of the as-built parts
(`latch_polygons.parts.*.edge_treatments`, CAD-02): nut Fillet1 R 0.5, Fillet4 R 0.5, Fillet5 R 1.5; sear Chamfer1
0.2 × 45, Fillet1/2 R 3.0; trigger Fillet1 R 0.25, Chamfer1 0.5 × 45, Fillet4 R 3.0, Fillet6 R 2.0. CAD-09
(`2026-12-01_asbuilt_2.json` `latch.contacts_vs_treatments`, merged) placed the in-plane ones at the contacts: the sear
Chamfer1 0.2 is the nose's lower front edge (in the outline), the trigger Fillet1 R 0.25 is the catch edge (in the
outline), the nut corner at the shelf is a plain corner (nearest treated face 3.06 mm). Which y-face edges carry the
0.5 trigger chamfers is not read (CAD-09): the common width is therefore given with and without them (§3).

@@RESULTS@@
