# Nut pivot at the CAD bore (B z 16.0): the latch run where the nut really turns (TRIG-14)

2026-12-01, TRIG lane, PC Winder; rework 3 on 2026-12-02 (§0), its last step (TRIG-20 merged, every run again) on MSI (§0.1). Frame B, mm, N, deg. Every latch number here is `simulated` (2D latch twin, rigid
parts, Coulomb friction, quasi-static); geometry numbers are CAD or derived from CAD; springs, friction and material
constants are `assumed`. Nothing here is measured or validated. No check, threshold, window, tolerance band, test or
preset was changed.

**First lines (for the handoff).**
- **As built, the latch does not hold.** On the CAD outlines (NutV2, Sear, TriggerLeft y 0 face) the solved latched pose
  puts the sear's R 1.25 notch on the trigger's R 0.25 catch-edge fillet. The force line passes 5.59 mm from the trigger
  pivot: hold angle **+36.6°** (self-opening; friction would need μ ≥ 0.74). Break at 0°, pull 0 N, at both pivots,
  every μ and both loads. The nut bears on the sear with the sear's Chamfer1 **vertex** on the nut shelf (0.000 mm from the
  sear corner), the trigger v1 pattern. This is the pre-v3 mechanism; it is reported, and it fails R1, R3, R4, R6, R7, R8.
- **The committed v3 candidate is the forbidden mix.** Its nut turns about the CAD bore (z 16.0), but its claws, groove and
  closer face are the STEP-study simulator nut moved down 1.0 mm (`trigger_v3.py` places `nut_poly_rel` at
  `nut_pivot_B`). Re-derived on the CAD NutV2 outline about the bore (route b), the string arm goes 8.50 → 8.97 mm
  (the reported pull at 517 N, μ 0.15 goes 35.48 → 36.20 N).
- **v3, worse of the two pivots (routes b and c, nominal + 7 worst instances, μ 0.05/0.15/0.30, 517/600 N, 48 runs
  each), on the merged simulator (TRIG-12's governing pull and force envelope):** R8 fails 32 of 48 on both pivots: every
  run at μ 0.15 (z 16: 35.31–41.41 N, z 17: 33.34–39.23 N, limit 30) and at μ 0.30 (z 16: 61.72–72.52 N, z 17:
  58.08–68.52 N, limit 45), at 517 N already. R4 fails 20 of 48 (all μ 0.30, and 4 at μ 0.15: min 0.289 mm), R7 16 of 48
  (all μ 0.30: 4.24–4.52°). The twin's closing-push check fails 12 of 48 at every step level computed (z 17, μ 0.30, six
  instances: 14.2–16.0° at the preset step, never above 16.04° from step /1 to /16, limit 16.70°) and is **not
  established** on 2 of 48 (z 17 nominal μ 0.30, both loads: 16.655–16.765° across the levels, on both sides of the
  limit; §8.1). R1, R3, R6, capture and interference pass everywhere.
- **The dry contact (μ 0.30) fails R4, R7 and R8 on every route: the release relies on oil** (R4, R7 unchanged from
  TRIG-11; R8 at μ 0.30 fails since TRIG-12's pull model, 58–73 N against 45).
- **R8 fails at μ 0.15 on every route, nominal, 517 N** (34.32 / 35.48 / 36.20 N on c / a / b). Before the TRIG-12 merge
  the twin reported the legacy pull (24.89 / 27.14 / 28.42 N) and only the 600 N overload failed, on (a) and (b). R8 no longer separates
  the routes; the pull budget is TRIG-04's (`pull_model.md`). On v3a16 and v3c17 the governing model is
  `statics_cad_seat`, whose arm is the CAD groove's 9.0831 about the z 16 bore whatever the design (request
  SUP-1796183840; v3c17 with its own contact arm: 31.96 N, still a FAIL).
- **Sear tail, R9(d), as built: FAIL on the CAD material** (6061-T6, allowable 138 MPa at SF 2) at 600 N, μ 0.30:
  163.8 MPa at the tail tip, 0.9 mm from the sear-trigger contact, and 153.9 MPa through the blind-hole mouth; 141.1 MPa
  at 517 N, μ 0.30. Passes on the 7075-T6 basis (251.5 MPa, SF 3.07). Listed for TRIG-09 with options (§3.1).
- Break, R3, R4, hold and pull are step- and lattice-independent (≤ 0.00024°, ≤ 0.00016 mm, ≤ 0.01 N) on every run
  except v3b16 at μ 0.30 on the merged simulator: break up to 0.0039°, R4 0.0006 mm, pull 0.02 N between step levels, no
  status change (§8, SUP-1796188280). The as-built hold angle depends on the outline chord (36.58° / 38.18°).
  **The closing push angle is not** (latching phase, `relax()`): its value moves by up to 2.4° on v3 and 5.1° on the
  as-built at z 17 between step levels, non-monotone (§8.1). A push status is counted here only where it is the same at
  every step level computed; a latching-phase convergence task is requested (SUP-1796158780).
- **Recommended route: (b)**, v3 re-derived on NutV2 about the bore as built. The supervisor picks (Gabriel 2026-12-01).
  R8 fails on all three routes alike (32 of 48 each), so the trade is the closing push and the CAD: (c) moves six holes,
  leaves 0.06 mm of SliderBody_MidPlate2 wall unless that plate's end arc is re-centred, and fails the dry closing push
  on six of the seven worst instances at every step level (at nominal: not established); (b) keeps 33.7–36.1°.

## 0. Rework 3 (audit TRIG-14.3): every run on the merged simulator

TRIG-12 was merged into main (88e5753) and into this branch (5bf7c10) after audit #2. Since then the twin reports
`peak_trigger_pull_N` = the largest pull of the governing models (`seat_is_cad` is false on every design here) and
`latched_N_ns_N` / `latched_N_st_N` = the force envelope over friction senses and models. Every run of this document was
made again on the branch head (28bad5f6, `audit_out/trig14r3/runs.jsonl`, 4 workers, the same jobs as before: main,
tband, pushfine, step, lattice, play, chord). Tables, figures, the sear tail and the Hertz figures are regenerated from
those runs; `nut_pivot_compact.md` prints the doc's compact tables and the before/after comparison.

| Finding | Change |
|---|---|
| 1. Route R8 numbers and counts stale | R8 now fails 32 of 48 on every route (all μ 0.15 and μ 0.30 runs, from 517 N): it no longer separates the routes. Route table and pick rationale restated (§4, §6); the pick (b) stands on the closing push and the CAD cost. |
| 2. Sear tail R9(d) on 6061 | FAIL at 600 N, μ 0.30 (163.8 MPa tail, 153.9 at the hole mouth, allowable 138) and 517 N, μ 0.30 (141.1); passes on 7075. Options for TRIG-09 with numbers (§3.1). |
| 3. N_ns / N_st, Hertz, item-2 patch | All on the envelope (§3, §5); the "legacy … what the twin reports" sentence corrected. |
| out of scope 1 | Test `test_committed_tables_match_the_simulator_on_this_branch` recomputes v3b16 nominal 517 N μ 0.15 and compares pull, N_ns, N_st, break and R4 with `nut_pivot_tables.json`. |
| out of scope 2 | The five TRIG-14 scripts under `docs/trigger_v3/` are LF. |
| found on the rerun | v3b16 break not step-independent to one lattice step on the merged simulator (≤ 0.0039° at μ 0.30, §8; SUP-1796183840 and SUP-1796188280); the as-built hold depends on the outline chord (36.58 / 38.18°, also before the merge; now listed, §8); the play runs carry N_st 1.4 % above the centred one (§3.2); the cad_seat arm on z 17 designs (§4). |

What did not move: break, R3, R4, hold angle and closing push are identical to the pre-merge runs on 157 of the 162
step-1 runs; on five v3b16 runs at μ 0.30 (mc777_95 at 517 N, _102 and _131 at both loads) the break moved by
≤ 0.0032° and R4 by ≤ 0.0005 mm (cause not traced; the break is still within 0.0032° of the pre-merge value, 13 break-lattice steps); no status changed. The as-built "does not hold, +36.58°" result stands.

### 0.1 TRIG-20 merged during rework 3: every run again (2026-12-02, MSI)

`origin/main` merged into the branch at 96425dd2 and 28654b54 brings TRIG-20: the twin measures R1, R3 and R4 to the
true features (arcs, flats) on specs that carry features, which the three v3 routes do; the as-built and legacy designs
have none. Nothing else under `px2_twin/sims/latch_contact` or `px2_twin/core` changed since
(`git diff --stat 96425dd2 HEAD -- px2_twin/sims/latch_contact px2_twin/core` is empty). Winder, where the first rerun
of the merged head ran, was retired at 08:17 with its run files on its disk; all 478 runs were made again on MSI
(`audit_out/trig14r5/runs.jsonl`, 2 workers; 14 runs ended in MemoryError with four loops on the 15.8 GB PC and were
re-run with 1 worker; 0 errors in the file). Every table, the compact tables, the push steps, the figures and the sear
tail are regenerated from it. The before/after-TRIG-12 table reads its "before" rows from `nut_pivot_tables.json` at
fab21ec8 (`nut_pivot_old_rows.py`), the same runs the earlier version printed.

Against the runs of §0 (step 1, 162 runs): break, hold, pull, N_ns, N_st and closing push identical on every run;
v3 R1 moves by ≤ 0.0005 mm, R3 by ≤ 0.0011, R4 by ≤ 0.0013 (nominal R3 0.879 → 0.880). The push steps, the figures and
the sear tail section are byte-identical. One status changes: **v3a16 mc777_102, 600 N, μ 0.15, R4 0.29996 FAIL →
0.30088 PASS**: route (a) R4 fails 20 → 19 of 48. Routes (b) and (c) and the worse of the pivots keep their counts
(R4 20, R7 16, R8 32, push 12 + 2 not established). R4 failing ranges: (a) 0.202–0.298, (b) 0.204–0.299, (c)
0.200–0.298 mm; least R3 0.846 (a, b) / 0.847 (c). The flip of R4 between the pivots stays (mc777_102 600 N μ 0.15:
0.302 at z 16, 0.298 at z 17). Independence (§8) is unchanged in kind: R4 moves ≤ 0.00011 mm over step levels on v3a16 /
v3c17, ≤ 0.0006 on v3b16. The pick (§6) does not depend on any of these.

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
| v3 re-derived about the bore (`v3b16`) | CAD NutV2-1 base kept where the CAD has it + v3 features | B(−185.9867, 16.0) | B(−185.9867, 16.0) | v3, derived from that pivot | generator option `nut_base: "cad_nutv2"` with `nut_base_outline_B` = the NutV2 points (new, this task; `nut_pivot_cases.nutv2_outline_B()` reads them, the generator does not import the reader) |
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

## 3. As-built run: where the nut bears on the sear, latched and solved

Design `asbuilt16` (§1), CAD pivots, nut about the bore B(−185.9867, 16.0); `asbuilt17` the same outlines with the nut
turning about z 17.0. Polygon contacts (the CAD parts have no generator features), outlines at chord 0.002 mm.
Trigger outline: the CAD TriggerLeft y 0 face (the R 26 blade), band 2.1..3.75 (notch closed). The bands y 1.0 (notch),
y 4.5 lobe and y 4.5 `bracket_outer` give identical results (18 + 18 runs, every number equal: the R 0.25 catch corner
is in every band; table in `nut_pivot_tables.md`).

![latched poses](nut_pivot_latched_mu0.15_517.png)

**Nut on sear, latched (μ 0.15, 517 N; the same at every μ and load).** Contact B(−190.233, 16.950): the sear's
**vertex** between its Chamfer1 face (0.2 × 45, the nose's lower front edge) and the underside flat of the nose, on
the nut's shelf (lobe top flat, B(−191.3723, 16.9297)–(−189.8725, 16.9493)). Distance from the contact to the nearest
convex corner: sear **0.000 mm** (it is the corner); nut 1.138 mm (rear end of the shelf B(−191.3723, 16.9297), where
the shelf meets the R 5.4652 flank). The front end of the shelf, 0.36 mm away, is a concave junction into the nut's
front face. Normal (−0.011, 1.000): the sear presses straight down on the shelf. Nut at +0.068°, sear at −0.223° from
the saved pose. This is the place CAD-12 found the outlines interfering by 0.0140 mm in the saved pose
(`nut_sear_least_distance`, vertex B(−190.2231, 16.9307)), not CAD-02's 0.0949 place (the nut corner against the
sear's R 1.25 notch, 1.149 mm away) and not CAD-09's saved-pose reading (nut corner on the sear's concave R 1.25):
loaded, the sear sits on its chamfer vertex.

**Sear on trigger, latched.** Contact B(−206.913, 8.096) on the trigger's **Fillet1 R 0.25** (catch edge, centre
B(−206.6867, 7.9905)), inside the sear's concave R 1.25 notch (centre B(−205.8134, 7.5973)): a convex corner in a
concave notch, the force along the line of centres. Hand check: unit line of centres (0.9118, −0.4105), lever about the
trigger pivot B(−215.8867, 6.0) r = (8.972, 2.093), |r × n| = 5.59 mm, r · n = 7.32 mm, atan = 37.4° (twin 36.58°, from
the faceted normal, 1.6° off the radial). The force opens the trigger: **hold angle +36.6°** (R6 needs −5..−2°, never
> 0). Friction would hold it only at μ ≥ tan 36.6° = 0.74. Result: break at 0° (the pull statics finds no held
position), pull 0 N (twin `latch_trigger_pull` FAIL at 0 N), at both pivots, every μ and both loads.

| design | μ | F N | captured | break ° | hold ° | contact-corner mm, nut / sear | R3 / R4 mm | N_ns N (517 / 600) | N_st N (517 / 600) | string arm mm | interference | push ° |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| asbuilt16 | 0.05 | both | yes | 0 | +36.58 | 1.138 / 0.000 | 0.000 / 0.000 | 1161 / 1347 | 581 / 675 | 8.949 | legacy closer 0.199 mm into NutV2 | 27.4 |
| asbuilt16 | 0.15 | both | yes | 0 | +36.58 | 1.138 / 0.000 | 0.000 / 0.000 | 1189 / 1380 | 683 / 793 | 8.949 | 0.199 (closer) | 27.4 |
| asbuilt16 | 0.30 | both | yes | 0 | +36.58 | 1.138 / 0.000 | 0.000 / 0.000 | 1234 / 1432 | 882 / 1024 | 8.949 | string squeezed nut/slider 2.268 | 27.4 |
| asbuilt17 | 0.05 | both | yes | 0 | +36.58 | 1.139 / 0.000 | 0.000 / 0.000 | 1106 / 1283 | 554 / 643 | 7.949 | 0.214 (closer) | 13.9 |
| asbuilt17 | 0.15 | both | yes | 0 | +36.58 | 1.139 / 0.000 | 0.000 / 0.000 | 1106 / 1283 | 635 / 738 | 7.949 | 0.214 (closer) | 13.9 |
| asbuilt17 | 0.30 | both | yes | 0 | +36.58 | 1.139 / 0.000 | 0.000 / 0.000 | 1106 / 1283 | 790 / 917 | 7.949 | string squeezed 2.325 | 14.0 (FAIL < 16.7) |
| legacy17 (comparison only: simulator polygons, not the CAD parts) | 0.05 / 0.15 / 0.30 | 517 | yes | 1.426 / 7.998 / 10.502 | +1.83 | 1.191 / 0.000 | 1.665 / 0.012 | 1090 | 668 / 827 / 1201 | 7.928 | none | 18.3 |

N_ns, N_st are what the twin reports on this branch since TRIG-12 was merged (5bf7c10): the latched force envelope, the
largest over the four friction senses and the governing pull models (`latched_force_envelope`; `pull_model.md`). The
present values are 1.075–1.21 × the legacy force evaluator's N_ns and 1.13–1.67 × its N_st on these rows (asbuilt16 517 N μ 0.15: 1055 / 517 N
before, 1189 / 683 after; table "Before and after" in `nut_pivot_compact.md`). With no held trigger position
they are the forces at the latched pose, not a holding state. Rules failing on the as-built parts at **both** pivots:
R1, R3, R4, R6, R7, R8 and the twin's interference check (legacy closer into NutV2 at μ 0.05 / 0.15; string squeezed
between nut and slider at μ 0.30); at z 17 also the closing push at μ 0.30 (FAIL at every step level /1 to /16: 14.03–16.55°, §8.1). Between the pivots only the push changes
status (27.4° at z 16, 14.0° at z 17). The legacy polygons differ from the CAD exactly where it matters: the legacy
trigger meets the sear with a flat under a flat (hold +1.83°, the value D11 recorded for "today's design"); the CAD
trigger's Fillet1 sits in the sear's R 1.25 notch.

Contact stress on the common width (§2), on the envelope forces above. As-built nut-sear is a vertex on a flat: no
Hertz value exists, it is a corner load (1189 N on 6.80 mm = 175 N/mm at 517 N, μ 0.15; 205 N/mm on 5.80 mm if the
nut's R 0.5 fillets were on the shelf's y edges, which CAD-09 says they are not; 1432 N, 211 / 247 N/mm at 600 N, μ 0.30).
Sear-trigger, R 0.25 in R 1.25 (R* 0.3125 mm), 6061-T6 on both (CAD assignment; E* 38 660 MPa, assumed handbook E
68.9 GPa, ν 0.33): 683 N (517 N, μ 0.15) on 10.5 mm = 65.1 N/mm → p0 = √(w E* / (π R*)) = 1601 MPa; on 8.5 mm (the
trigger's 0.5 chamfers on all four y-face edges at the corner, which edges carry them is not read) 1779 MPa; at 600 N
1725 / 1917 MPa; at 600 N, μ 0.30 (1024 N) 1960 / 2178 MPa. Far above any 6061 or 7075 contact allowable. Reported for
TRIG-02 / TRIG-09; no rule of this task is evaluated on it.

### 3.1 Sear tail with the blind hole (R9(d) at 517 and 600 N)

`sear_tail_section.py` → `nut_pivot_sear_tail.json`. Cut faces square to the pivot-contact line, integrated over y
(dy 0.05 mm) from `section(y)` (hole as built for |y| < 0.8: CAD-02 `stack.blind_hole`, mouth B(−206.527, 12.534),
floor B(−204.779, 10.746)). The load path from the sear-trigger contact (13.36 mm from the pivot) to the pivot crosses
the hole: the hole spans 10.2–11.0 mm along that line. Free body beyond the cut: N_st along the latched normal plus
μ N_st along the tangent in the sense that raises the moment. Net-section σ = N/A + M e/I.

N_st is the envelope the twin now reports (§3). Values `simulated` (forces) on CAD geometry; Sy `assumed` (handbook).

| case | σ through the hole, as built: floor / mid / mouth MPa | same cuts without the hole | largest anywhere on the tail | allowable SF 2: 6061-T6 (CAD) / 7075-T6 (basis) |
|---|---|---|---|---|
| asbuilt16, 517 N, μ 0.15 (N_st 683) | 93.3 / 98.6 / 101.1 | 87.1 / 89.4 / 91.7 | 101.3 | 138 / 251.5 |
| asbuilt16, 600 N, μ 0.15 (793) | 108.3 / 114.5 / 117.4 | 101.1 / 103.7 / 106.4 | 117.6 | 138 / 251.5 |
| asbuilt16, 517 N, μ 0.30 (882) | 120.6 / 128.2 / 132.6 | 112.6 / 116.4 / 120.5 | **141.1** | 138 / 251.5 |
| asbuilt16, 600 N, μ 0.30 (1024, worst) | 140.0 / 148.8 / **153.9** | 130.7 / 135.1 / **139.9** | **163.8** | 138 / 251.5 |
| asbuilt17, 600 N, μ 0.30 (917) | 125.4 / 133.3 / 137.8 | 117.0 / 121.0 / 125.3 | **146.7** | 138 / 251.5 |

**R9(d) fails on the CAD material (6061-T6) at 600 N, μ 0.30**: 163.8 MPa against 138 (SF 1.68 on Sy 276), and at
517 N, μ 0.30 (141.1). At μ 0.15 it passes (117.6 at 600 N, SF 2.35). On the 7075-T6 design basis it passes everywhere
(SF 3.07 at 163.8). The earlier sentence "R9(d) passes on either material" (computed on the legacy N_st, 614.7 N at
600 N, μ 0.30) is withdrawn. The largest stress is not at the hole: it is the cut 12.5 mm from the pivot, 0.9 mm before
the contact, where the tail is 3.0 mm deep (the beam formula is an approximation that close to the load; the contact
stress there is §3's). The hole adds 10 % on the cuts it crosses (153.9 against 139.9 at the mouth). As in §3, these are
the forces the sear would carry if the as-built trigger held it; it does not hold (+36.6°).

Options for TRIG-09 (`nut_pivot_sear_tail.json` key `alternatives_for_TRIG09`; governing row asbuilt16, 600 N, μ 0.30,
both friction senses, the same cuts; option geometry derived, not CAD):

| option | largest σ on the tail MPa | largest σ on the hole cuts MPa | SF 6061 / 7075 | R9(d) on 6061 |
|---|---|---|---|---|
| as built (d 1.6 hole, 2.50 deep) | 163.8 | 153.9 | 1.68 / 3.07 | FAIL |
| hole 1.5 deep | 163.8 | 153.0 | 1.68 / 3.07 | FAIL |
| hole 1.0 deep | 163.8 | 151.2 | 1.68 / 3.07 | FAIL |
| no hole on the tail (spring seat moved off the load path) | 163.8 | 139.9 | 1.68 / 3.07 | FAIL |
| tail outline offset outward 0.15 mm, hole as built | 136.6 | 133.2 | 2.02 / 3.68 | PASS |
| tail outline offset outward 0.15 mm, no hole | 136.6 | 121.2 | 2.02 / 3.68 | PASS |
| 7075-T6, the design basis, geometry as built | 163.8 | 153.9 | – / 3.07 | (7075: PASS) |

The hole options cannot fix it alone: the governing cut is beyond the hole. A 0.15 mm outward offset of the tail (3.0 →
3.3 mm at the governing cut) or the basis material does. Nothing is fixed here and no rule is changed.

Not covered by a section check: the **0.201 mm wall** between the hole and the tail radius at the mouth (CAD-12; the
hole edge is 0.20 mm from the start of the R 5 tail radius). A wall under 0.25 mm beside a drilled d 1.6 hole will
break out in drilling or yield under the spring. Listed for TRIG-09, with the arithmetic options: mouth moved 0.8 mm
away from the radius along the tail face (wall 1.0 mm), a d 1.2 hole (0.4 mm), or the seat on the tail flat.

### 3.2 As-built with the nut screw's play

`nut_pivot_study.py ... play`: the whole nut (outline and bore) moved by ±0.15 mm in x and in z, the radial play of the
M3x35-23-1 screw's reduced shank (r 1.35) in the r 1.5 NutV2 bore (CAD-12 `pivot_pins.nut`), at both pivots, every μ and
both loads: 48 runs. Break 0° and pull 0 N in all 48; hold +36.58° (z and +x shifts) and +47.98° (nut −0.15 in x); the
nut-sear contact stays on the sear's chamfer vertex (sear corner ≤ 0.0005 mm), 0.988–1.225 mm from the nut's shelf
corner (0.988 with the nut +0.15 in x: below 1.0 on the nut side as well); string arm 7.881–8.949 mm; interference
0–2.37 mm (closer into the nut, string squeezed at μ 0.30). Status changes against the centred nut: at z 16, μ 0.05
the nut shifted +0.15 in x or in z clears the legacy closer (interference 0, PASS); at z 17, μ 0.30 one shift lifts the
closing push over its limit. N_ns 988–1443 N, N_st 387–1039 N (envelope); the largest N_st, 1038.5 N (z 16, 600 N,
μ 0.30, shifted), is 1.4 % above the centred 1024.3 N the sear-tail check uses (§3.1: 163.8 → about 166 MPa). Nothing in
the as-built verdict (does not hold) depends on the play.

## 4. v3 at both pivots (nominal and the reviewer's worst 20)

Designs `v3a16` (as committed), `v3b16` (route b), `v3c17` (route c), §1. Cases: nominal and the 7 as-built instances of
the reviewer's worst-20 list (`audit_out/review_runs/r14.jsonl`, the instances TRIG-01 and TRIG-11 used),
regenerated with the same deviations for every route. μ 0.05 / 0.15 / 0.30, 517 / 600 N: 48 runs per route. Exact
sear-trigger and nut-sear contacts in every run (0 polygon fallbacks). Trigger outline: the v3 trigger (legacy
simulator trigger below z −3 plus the v3 arm and blade), **not the CAD R 26 blade** (SUP 15:40 line); finger radius the
preset's 38 mm. Pull (R8) is the twin's reported `peak_trigger_pull_N` (since the TRIG-12 merge: the largest of the
governing pull models), N_ns and N_st the force envelope (§3). Full tables: `nut_pivot_tables.md`; the two below and a
before/after-TRIG-12 table are printed by `nut_pivot_compact.py` (`nut_pivot_compact.md`).

**Nominal, side by side**

| quantity | mu | F | v3a16 (as committed) | v3b16 (NutV2, z 16) | v3c17 (NutV2, z 17) |
|---|---|---|---|---|---|
| break deg (R7) | 0.05 | 517 | 3.378 | 3.371 | 3.393 |
| break deg (R7) | 0.05 | 600 | 3.359 | 3.353 | 3.372 |
| break deg (R7) | 0.15 | 517 | 3.759 | 3.751 | 3.775 |
| break deg (R7) | 0.15 | 600 | 3.738 | 3.732 | 3.752 |
| break deg (R7) | 0.3 | 517 | 4.311 | 4.301 | 4.329 |
| break deg (R7) | 0.3 | 600 | 4.286 | 4.278 | 4.302 |
| R3 mm | 0.05 | 517 | 0.880 | 0.880 | 0.880 |
| R3 mm | 0.05 | 600 | 0.880 | 0.880 | 0.880 |
| R3 mm | 0.15 | 517 | 0.880 | 0.880 | 0.880 |
| R3 mm | 0.15 | 600 | 0.880 | 0.880 | 0.880 |
| R3 mm | 0.3 | 517 | 0.880 | 0.880 | 0.880 |
| R3 mm | 0.3 | 600 | 0.880 | 0.880 | 0.880 |
| R4 mm | 0.05 | 517 | 0.375 | 0.376 | 0.373 |
| R4 mm | 0.05 | 600 | 0.378 | 0.379 | 0.376 |
| R4 mm | 0.15 | 517 | 0.318 | 0.319 | 0.316 |
| R4 mm | 0.15 | 600 | 0.321 | 0.322 | 0.319 |
| R4 mm | 0.3 | 517 | 0.236 | 0.237 | 0.233 |
| R4 mm | 0.3 | 600 | 0.240 | 0.241 | 0.237 |
| hold deg (R6) | 0.05 | 517 | -4.50 | -4.50 | -4.50 |
| hold deg (R6) | 0.05 | 600 | -4.50 | -4.50 | -4.50 |
| hold deg (R6) | 0.15 | 517 | -4.50 | -4.50 | -4.50 |
| hold deg (R6) | 0.15 | 600 | -4.50 | -4.50 | -4.50 |
| hold deg (R6) | 0.3 | 517 | -4.50 | -4.50 | -4.50 |
| hold deg (R6) | 0.3 | 600 | -4.50 | -4.50 | -4.50 |
| pull N (R8) | 0.05 | 517 | 20.38 | 20.76 | 19.78 |
| pull N (R8) | 0.05 | 600 | 23.03 | 23.47 | 22.33 |
| pull N (R8) | 0.15 | 517 | 35.48 | 36.20 | 34.32 |
| pull N (R8) | 0.15 | 600 | 40.57 | 41.41 | 39.23 |
| pull N (R8) | 0.3 | 517 | 61.67 | 63.00 | 59.56 |
| pull N (R8) | 0.3 | 600 | 70.98 | 72.52 | 68.52 |
| string arm mm | 0.05 | 517 | 8.500 | 8.971 | 7.970 |
| string arm mm | 0.05 | 600 | 8.500 | 8.971 | 7.970 |
| string arm mm | 0.15 | 517 | 8.500 | 8.971 | 7.970 |
| string arm mm | 0.15 | 600 | 8.500 | 8.971 | 7.970 |
| string arm mm | 0.3 | 517 | 8.500 | 8.971 | 7.970 |
| string arm mm | 0.3 | 600 | 8.500 | 8.971 | 7.970 |
| N_ns N | 0.05 | 517 | 773.1 | 791.2 | 773.1 |
| N_ns N | 0.05 | 600 | 897.2 | 918.3 | 897.2 |
| N_ns N | 0.15 | 517 | 799.9 | 818.7 | 799.9 |
| N_ns N | 0.15 | 600 | 928.4 | 950.2 | 928.4 |
| N_ns N | 0.3 | 517 | 843.9 | 863.8 | 843.9 |
| N_ns N | 0.3 | 600 | 979.4 | 1002.5 | 979.4 |
| N_st N | 0.05 | 517 | 270.4 | 276.6 | 260.5 |
| N_st N | 0.05 | 600 | 314.0 | 321.2 | 302.5 |
| N_st N | 0.15 | 517 | 292.0 | 298.7 | 281.3 |
| N_st N | 0.15 | 600 | 339.1 | 346.9 | 326.7 |
| N_st N | 0.3 | 517 | 322.8 | 330.2 | 311.0 |
| N_st N | 0.3 | 600 | 374.8 | 383.4 | 361.1 |
| push deg (R12, preset step) | 0.05 | 517 | 26.2 | 35.8 | 16.7 |
| push deg (R12, preset step) | 0.05 | 600 | 26.2 | 35.8 | 16.7 |
| push deg (R12, preset step) | 0.15 | 517 | 26.2 | 35.8 | 16.7 |
| push deg (R12, preset step) | 0.15 | 600 | 26.2 | 35.8 | 16.7 |
| push deg (R12, preset step) | 0.3 | 517 | 26.2 | 35.8 | 16.7 |
| push deg (R12, preset step) | 0.3 | 600 | 26.2 | 35.8 | 16.7 |
| R1 mm | 0.05 | 517 | 1.345 | 1.345 | 1.345 |
| R1 mm | 0.05 | 600 | 1.345 | 1.345 | 1.345 |
| R1 mm | 0.15 | 517 | 1.345 | 1.345 | 1.345 |
| R1 mm | 0.15 | 600 | 1.345 | 1.345 | 1.345 |
| R1 mm | 0.3 | 517 | 1.345 | 1.345 | 1.345 |
| R1 mm | 0.3 | 600 | 1.345 | 1.345 | 1.345 |

**Worst over nominal and the 7 instances**

| quantity | mu | F | v3a16 | v3b16 | v3c17 |
|---|---|---|---|---|---|
| break max deg | 0.05 | 517 | 3.498 | 3.490 | 3.513 |
| break max deg | 0.05 | 600 | 3.477 | 3.471 | 3.490 |
| break max deg | 0.15 | 517 | 3.905 | 3.897 | 3.922 |
| break max deg | 0.15 | 600 | 3.882 | 3.875 | 3.896 |
| break max deg | 0.3 | 517 | 4.495 | 4.482 | 4.515 |
| break max deg | 0.3 | 600 | 4.467 | 4.459 | 4.484 |
| break min deg | 0.05 | 517 | 3.290 | 3.283 | 3.310 |
| break min deg | 0.05 | 600 | 3.269 | 3.264 | 3.287 |
| break min deg | 0.15 | 517 | 3.701 | 3.694 | 3.722 |
| break min deg | 0.15 | 600 | 3.678 | 3.672 | 3.697 |
| break min deg | 0.3 | 517 | 4.276 | 4.264 | 4.300 |
| break min deg | 0.3 | 600 | 4.250 | 4.240 | 4.271 |
| R4 min mm | 0.05 | 517 | 0.353 | 0.354 | 0.351 |
| R4 min mm | 0.05 | 600 | 0.356 | 0.357 | 0.354 |
| R4 min mm | 0.15 | 517 | 0.291 | 0.292 | 0.289 |
| R4 min mm | 0.15 | 600 | 0.295 | 0.296 | 0.293 |
| R4 min mm | 0.3 | 517 | 0.202 | 0.204 | 0.200 |
| R4 min mm | 0.3 | 600 | 0.206 | 0.208 | 0.204 |
| R3 min mm | 0.05 | 517 | 0.846 | 0.846 | 0.847 |
| R3 min mm | 0.05 | 600 | 0.846 | 0.846 | 0.847 |
| R3 min mm | 0.15 | 517 | 0.846 | 0.846 | 0.847 |
| R3 min mm | 0.15 | 600 | 0.846 | 0.846 | 0.847 |
| R3 min mm | 0.3 | 517 | 0.846 | 0.846 | 0.847 |
| R3 min mm | 0.3 | 600 | 0.846 | 0.846 | 0.847 |
| pull max N | 0.05 | 517 | 20.38 | 20.76 | 19.78 |
| pull max N | 0.05 | 600 | 23.03 | 23.47 | 22.33 |
| pull max N | 0.15 | 517 | 35.48 | 36.20 | 34.32 |
| pull max N | 0.15 | 600 | 40.57 | 41.41 | 39.23 |
| pull max N | 0.3 | 517 | 61.67 | 63.00 | 59.56 |
| pull max N | 0.3 | 600 | 70.98 | 72.52 | 68.52 |
| pull min N | 0.05 | 517 | 19.70 | 20.15 | 19.14 |
| pull min N | 0.05 | 600 | 22.24 | 22.77 | 21.59 |
| pull min N | 0.15 | 517 | 34.42 | 35.31 | 33.34 |
| pull min N | 0.15 | 600 | 39.34 | 40.37 | 38.08 |
| pull min N | 0.3 | 517 | 60.09 | 61.72 | 58.08 |
| pull min N | 0.3 | 600 | 69.14 | 71.03 | 66.82 |
| N_ns max N | 0.05 | 517 | 775.6 | 796.6 | 775.6 |
| N_ns max N | 0.05 | 600 | 900.1 | 924.5 | 900.1 |
| N_ns max N | 0.15 | 517 | 803.3 | 825.0 | 803.3 |
| N_ns max N | 0.15 | 600 | 932.3 | 957.4 | 932.3 |
| N_ns max N | 0.3 | 517 | 848.9 | 871.6 | 848.8 |
| N_ns max N | 0.3 | 600 | 985.1 | 1011.5 | 985.1 |
| N_st max N | 0.05 | 517 | 270.4 | 276.6 | 260.5 |
| N_st max N | 0.05 | 600 | 314.0 | 321.2 | 302.5 |
| N_st max N | 0.15 | 517 | 292.0 | 298.7 | 281.3 |
| N_st max N | 0.15 | 600 | 339.1 | 346.9 | 326.7 |
| N_st max N | 0.3 | 517 | 322.8 | 330.2 | 311.0 |
| N_st max N | 0.3 | 600 | 374.8 | 383.4 | 361.1 |
| push min deg | 0.05 | 517 | 26.1 | 33.7 | 14.2 |
| push min deg | 0.05 | 600 | 26.1 | 33.7 | 14.2 |
| push min deg | 0.15 | 517 | 26.1 | 33.7 | 14.2 |
| push min deg | 0.15 | 600 | 26.1 | 33.7 | 14.2 |
| push min deg | 0.3 | 517 | 26.1 | 33.7 | 14.2 |
| push min deg | 0.3 | 600 | 26.1 | 33.7 | 14.2 |
| hold max deg | 0.05 | 517 | -4.38 | -4.38 | -4.38 |
| hold max deg | 0.05 | 600 | -4.38 | -4.38 | -4.38 |
| hold max deg | 0.15 | 517 | -4.38 | -4.38 | -4.38 |
| hold max deg | 0.15 | 600 | -4.38 | -4.38 | -4.38 |
| hold max deg | 0.3 | 517 | -4.38 | -4.38 | -4.38 |
| hold max deg | 0.3 | 600 | -4.38 | -4.38 | -4.38 |

**Rules that change status between the pivots** (same NutV2 outline in B: routes b and c; every row of the generated
table, grouped). R8 is not among them any more: it fails on both pivots in the same 32 runs (before the TRIG-12 merge it
flipped at 600 N, μ 0.15).

| rule | where | z 16 (b) | z 17 (c) |
|---|---|---|---|
| twin closing push (wedging limit atan μ = 16.7° at μ 0.30) | μ 0.30, both loads: pivot_nut[z]−0.048, mc777_55, _102, _163, _131, _193 | PASS 33.7–36.1° (every level) | FAIL 14.2–16.0° at the preset step, 14.93–16.04° over steps /1 to /16 (FAIL at every level, §8.1) |
| twin closing push | μ 0.30, both loads: nominal | PASS 35.8° (every level) | not established: 16.734 / 16.675 / 16.659 / 16.655 / 16.765° at step /1, /2, /4, /8, /16 |
| R4 (≥ 0.3 mm) | mc777_102, 600 N, μ 0.15 | PASS 0.302 | FAIL 0.298 |

Nominal at z 17, μ 0.30: push 16.73° against 16.70° at the preset step, but below the limit at /2, /4 and /8 and above
it at /16: its status is not established until the latching phase converges (SUP-1796158780). R12 as the brief writes it (≥ 12°) passes on all
three routes (min 14.2°); the twin's wedging check is stricter at μ 0.30 and is the one reported.

**Worse of the two pivots** (b and c, 48 (case, μ, load) each): R4 fails 20 (z 16: 19, z 17: 20), R7 16 (16 / 16),
R8 32 (32 / 32), closing push 12 FAIL at every step level + 2 not established (0 / 12 + 2); capture, R1, R3, R6 and
interference 0. Rules are judged on the worse until this task has passed audit.

**Torque arm of the string** about the pivot (string centre height minus pivot height, latched): v3a16 8.500 mm,
v3b16 8.971, v3c17 7.970; as-built 8.949 (z 16) / 7.949 (z 17); legacy 7.928. The CAD groove (CAD-12
`nut_head.string_groove`, r 2.25 about B(−184.1053, 25.0831)) gives 9.083 about z 16 for a horizontal string force;
the twin's string sits at the carriage hook seat, 0.112 mm (v3b) and 0.134 mm (as-built) lower. The merged simulator
already carries the CAD arm as a model (`statics_cad_seat`, 9.0831 mm): on v3b16 at 517 N, μ 0.15 it gives 35.46 N
against the governing `statics` 36.20 N (contact arm 8.971), so the reported route-(b) pull covers the CAD seat. On
v3a16 and v3c17 that model governs (35.48 / 34.32 N) with the 9.0831 arm, which is not their arm (v3c17: the same groove
is 8.083 from the z 17 pivot; own-arm `statics` 25.87 / 31.96 N). Request SUP-1796183840; the route ranking does not
depend on it (R8 fails on every route with either model).

## 5. Item 2: the latched nut-sear contact against the corners

Contact-to-corner distance (twin measure: convex turn ≥ 30° within 0.25 mm) in the latched frame, minus the Hertz
half-width b of the line contact (v3: Ø3 nose dowel on the flat blade, steel on steel E* 115 385 MPa assumed, on
6.6 mm), on the envelope N_ns (§3). Worst over every case, μ and load (full table `nut_pivot_tables.md`).

| design | contact B (worst case) | nut corner mm | sear corner mm | b mm | patch edge to nearest corner mm | R3 mm (min) |
|---|---|---|---|---|---|---|
| asbuilt16 | (−190.233, 16.950) | 1.138 | 0.000 | – (vertex) | **0.000** | 0.000 |
| asbuilt17 | (−190.233, 16.950) | 1.139 | 0.000 | – | **0.000** | 0.000 |
| v3a16 | (−192.114, 13.736), mc777_102 μ 0.30 600 N | 1.222 | 6.478 | 0.049 | 1.173 | 0.846 |
| v3b16 | (−192.111, 13.736), same | 1.222 | 6.476 | 0.050 | 1.172 | 0.846 |
| v3c17 | (−192.109, 14.735), same | 1.224 | 13.529 | 0.049 | 1.174 | 0.847 |

The saved-pose numbers this line quoted (sear 0.095 mm from the nut corner vertex B(−191.37, 16.93), R 5.465 from the
pivot) are superseded by CAD-12 (0.0140 mm interference at the sear chamfer vertex). Latched, the as-built contact is
1.138 mm from that nut corner and on the sear's own corner: R1 fails on the sear side by the full 1.0 mm. Reported, not
waived. All three v3 routes keep the patch edge ≥ 1.17 mm from any corner (R1 passes) at every tolerance extreme run
(b ≤ 0.050 mm on the envelope N_ns, 0.046–0.049 on the legacy N_ns before the TRIG-12 merge).

## 6. Alternatives: what each route costs in the CAD

| | (a) v3 as committed, about 16.0 | **(b) v3 re-derived on NutV2 about 16.0** | (c) bore moved to 17.0 |
|---|---|---|---|
| nut outline | simulator nut moved 1.0 mm down + v3 features: claws, groove, front 1.0 mm below NutV2 | NutV2 + v3 features | NutV2 + v3 features about the new bore |
| nut bore | as built | as built | moved +1.0 mm; wall to the outline 2.50 → 2.39 mm (R11 ≥ 1.5 passes) |
| plates and screw | none | none | five plate holes and the M3x35-23-1 screw move. OutPlateV2 wall 5.5 → 4.5; MidPlateV2 (both) to the slot 2.82 → 2.74, to the x −189.5 step 2.01 (unchanged); **MidPlate2 (both) 1.00 → 0.06 mm** to their front end arc R 2.5, centred on today's bore: the arc must be re-centred too |
| v3 sear pivot (a new hole anyway) | z 9.590 | z 9.590 | z 10.590 (derive() follows the nut) |
| string arm | 8.50 (not the CAD's) | 8.97 (CAD 9.08) | 7.97 |
| fails of the 48 runs | R4 19 (20 before TRIG-20, §0.1), R7 16, R8 32 | R4 19, R7 16, R8 32 | R4 20, R7 16, R8 32, **closing push 12** (FAIL at every step level; 2 more not established) |
| R8, nominal 517 N μ 0.15 (limit 30) | 35.48 N | 36.20 N | 34.32 N (31.96 on its own arm, SUP-1796183840) |
| allowed by the task? | no: new pivot with the old polygon | yes | yes |

Pick **(b)** by North Star 5.6: CAD numbers over assumptions (the NutV2 outline and the bore as built; Gabriel: the
bore stands), strong over minimal (no plate wall goes to 0.06 mm, no hole moves, the dry closing push keeps 33.7–36.1°
instead of 14.2–16.0°). On the merged simulator R8 fails on all three routes in the same 32 of 48 runs (every μ 0.15 and
μ 0.30 run, at 517 N already); (b) pulls 0.7–2.0 N more than (a) and 1.8–4.4 N more than (c) in those runs (its arm is the longest), which
does not change any status. The pull budget is TRIG-04's (`pull_model.md`). Before the TRIG-12 merge this paragraph
said "(b) costs R8 only at 600 N μ 0.15 by 1.0–2.4 N; (c) passes R8": withdrawn (legacy pull). The supervisor picks
(Gabriel 2026-12-01). The other routes stay on this branch as generator parameters: `nut_pivot_cases.v3_spec("a16" |
"b16" | "c17")` rebuilds each, so no separate alt branch is needed.

No preset was written. If (b) is picked, the dated preset points to the committed spec
`docs/trigger_v3/nut_pivot_v3b16_spec.json` (`trigger_v3.generate` with `nut_base: "cad_nutv2"`, `nut_base_outline_B`
= the CAD NutV2 outline in `nut_pivot_nutv2_outline_B.json`, `nut_pivot_B: [-185.9867, 16.0]`), copied by CORE
(CORE-1796158719). The as-built preset with the
CAD outlines and the bore at 16.0 together is requested the same way (§10).

## 7. TriggerSpringSupport-1 and the CAD-03 zones

`nut_pivot_neighbours.py` → `nut_pivot_neighbours.json`. Support outline from the CAD-01 envelope moved +0.2306 mm in
z (CAD-03 `IF3_trigger_spring_support`, read from `origin/task/CAD-03`, not merged). Trigger swept −30..+30°, sear
−45..+2°, each about its own pivot:

| design | trigger least mm (at) | sear least mm (at) |
|---|---|---|
| asbuilt16 | 0.607 (−13.5°; 0.608 at 0°; CAD-03 says 0.6066) | 3.284 (+2°) |
| v3a16 / v3b16 | 0.608 (+18°) | 9.586 / 9.589 |
| v3c17 | 0.608 (+18°) | 9.442 |
| asbuilt16, support before CAD-03 | 0.383 | 3.192 |

Neither part reaches it. MidPlateV2 inner faces at |y| 5.5 for x ≤ −189.5 (CAD-03): the v3 cheeks (|y| ≤ 5.30) and the
as-built sear and trigger (±5.25) are inside; no contact of this run uses that zone. The centred midarm is not part of
this run (review B1 / IF-2, its own task); CAD's request TRIG-1796147824 (18:57) withdraws the "eye coplanar with the
closer bushings" statement of the 14:15 line (no x-z overlap, 4.8–6.0 mm apart) and gives the IF-2 midarm-trigger
volumes after centring, for that task.

## 8. Step, lattice, outline and band independence (TRIG-01, on the runs reported)

Generated tables: `nut_pivot_tables.md` (section "Step, lattice, chord and trigger-band independence", every run) and
`nut_pivot_compact.md` (section "Independence", largest change per design and variant, with N_ns, N_st and hold).
Reference: the preset's steps (0.05 mm / 0.125°), hold lattice 2^-6°, outlines as in §3–§4. All on the merged simulator.

| design | variant | runs | largest change: break ° / R3 mm / R4 mm / pull N / N_ns, N_st N | rule status changed |
|---|---|---|---|---|
| v3a16, v3c17 | step /2 and /4 (nominal + 7 instances × 3 μ, 517 N) | 2 × 48 | 0.00024 / 0 / 0.00011 / 0.00 / 0.0 | only the closing push of v3c17 nominal μ 0.30 (§8.1) |
| v3b16 | step /2 and /4 | 48 | **0.0039** / 0 / 0.0006 / 0.02 / 0.4 | none |
| v3c17 (8 cases, μ 0.30), asbuilt17 (nominal, 3 μ) | step /8 and /16 (517 N) | 22 | 0 / 0 / 0.00011 / 0.00 / 0.0 | none beyond the line above (§8.1) |
| every design | hold lattice 2^-8 and 2^-10° (nominal × 3 μ, 517 N) | 36 | 0 / 0 / 0 / 0 / 0 | none |
| asbuilt16, asbuilt17 | outline chord 0.0005 mm (default 0.002) | 12 | 0 / 6e-5 / 6e-5 / 0 / N_ns ≤ 21.7, N_st ≤ 52.6; **hold 36.58 → 38.18°** | none |
| asbuilt16, asbuilt17 | trigger band y 1.0, y 4.5 lobe, y 4.5 bracket | 36 | 0 / 0 / 0 / 0 / 0 | none |
| asbuilt16, asbuilt17, legacy17 | step /2 and /4 | 18 | 0.00024 / 0 / 0.00016 / 0.00 / 0.1 | none |

On v3a16, v3c17 and the as-built designs the break moves by at most one break-lattice step (2^-12° = 0.00024°), R3/R4
by ≤ 0.00016 mm, the pull by ≤ 0.01 N, the hold angle not at all: TRIG-01's step and lattice independence holds there.
**On v3b16 it no longer holds to one lattice step on the merged simulator**: at μ 0.30 the break moves by up to 0.0039°
(16 lattice steps; mc777_193 517 N at step /4) and R4 by 0.0006 mm between levels, in both directions (mc777_102:
4.3286 / 4.3286 / 4.3318° at /1, /2, /4; before the TRIG-12 merge 4.3318° at every level). Twelve v3b16 μ 0.30 runs
moved; nothing else did. No status depends on it (those runs fail R7 at 4.24–4.48° and R4 at 0.20–0.24 mm with
margins over 60 × the spread). Against TRIG-01's stated tolerance (`convergence.md` §8.3: break 0.001°, R4 0.001 mm,
pull 0.05 N) the break **exceeds it by 3.9 ×**; R4 and pull are within. Request SUP-1796188280; not fixed here (it is
the merged pull statics, not this task's geometry).

**The as-built hold angle depends on the outline chord**: 36.58° at chord 0.002 mm, 38.18° at 0.0005 (hand check from the
true arcs 37.4°, §3). It is the facet normal of the R 0.25 fillet; it was so before the merge as well and the earlier
version of this table did not list the hold. TRIG-01's hold tolerance is 0.01° (set on the v3 feature contacts, before polygon contacts existed): the as-built
polygon contact **exceeds it by 160 ×**. Status unchanged (R6 needs ≤ −2°, margin 38°). The envelope N_st is 4–5 % lower at
the finer chord, so the default chord gives the larger force for the sear tail (§3.1).

**Not step-independent: the closing push angle** (latching phase, `relax()`, which TRIG-01 did not touch).

### 8.1 Closing push across step levels (audit TRIG-14.1 finding 1)

`nut_pivot_push_steps.py audit_out/trig14r5/runs.jsonl` → `nut_pivot_push_steps.md` (identical, value for value, to the
pre-merge version: the push does not read the pull models) (every (design, case, μ) with its
value at each step level). Steps /1, /2, /4 on every design; /8 and /16 added (22 runs, set `pushfine` of
`nut_pivot_study.py`) where the push sits near the limit: v3c17 at μ 0.30, all 8 cases, and asbuilt17 nominal. The push
does not depend on the string force (517 and 600 N equal on every pair at the preset step), so each 517 N value stands
for both loads. The limit is the twin's, atan μ (16.70° at μ 0.30), unchanged.

| design | runs (both loads) | PASS at every level | FAIL at every level | not established | largest spread over the levels |
|---|---|---|---|---|---|
| v3a16 | 48 | 48 | 0 | 0 | 0.50° (min 25.91°) |
| v3b16 | 48 | 48 | 0 | 0 | 2.40° (min 33.72°) |
| v3c17 | 48 | 34 | 12 | 2 | 1.19° |
| asbuilt16 | 6 | 6 | 0 | 0 | 0.03° |
| asbuilt17 | 6 | 4 | 2 | 0 | 5.14° (μ 0.05: 8.75° at /2, limit 2.86°) |

- v3c17, μ 0.30, the six failing instances: 14.93–16.04° over all five levels, never above 16.04°, 0.66° under the
  limit at the closest. Their FAIL holds at every level computed; it is still a value of an unconverged phase.
- v3c17 nominal, μ 0.30: 16.734 / 16.675 / 16.659 / 16.655 / 16.765° (/1 … /16), on both sides of 16.70°, non-monotone.
  **Not established**: it is neither counted as a pass nor as a fail. The earlier text ("route (c) fails the dry
  closing push at nominal as well") is withdrawn.
- asbuilt17 μ 0.30: 14.03 / 16.55 / 16.53 / 16.53 / 16.53°: FAIL at every level.

The route ranking does not depend on it: (b) is at or above 33.72° at every level, (c) at or below 17.13° at every level.
A latching-phase convergence task is requested (SUP-1796158780); until it is done, a push within the spread above of its
limit is not a settled status.

## 9. What the CAD-12 values change (`2026-12-01_asbuilt_3.json`, read from `origin/task/CAD-12`, not merged)

| key | value | what it changes here |
|---|---|---|
| `nut_sear_least_distance` | 0.0140 mm interference at the sear chamfer vertex (supersedes CAD-02's 0.0949) | the solved latched contact is at that vertex (§3); no number of the run depends on the saved-pose gap |
| `sear_trigger_contact` | 0.0423 mm, R 0.25 in R 1.25 | the solved contact is on that fillet (§3) |
| `nut_head` | groove r 2.25, slot floor R 1.5, 3.31 mm² outside the flat outline for 1.5 < \|y\| < 2.9 | head only (z ≥ 22.5), no contact; string arm 9.083 against the twin's 8.949 / 8.971 (§4) |
| `pivot_pins` | nut on M3x35-23-1: 0.05 mm radial in the plates, 0.15 in NutV2 (reduced shank r 1.35) | as-built play runs (§3.2); v3 assumes Ø3 H7/h6 (D3), which this screw is not |
| `trigger_blend` | sections of 3.75 < \|y\| < 5.25 | the contact corner is in every band: y 1.0 / 3.0 / 4.5 / bracket give the same result |
| `closer_bushing` | read; y 2.5..7.5; orientation at full draw unresolved | common width 0.9 per side (§2); the run keeps the legacy closer |
| `nut_stop`, `springs` | none in the CAD | nut limits −15 / 46° and both spring torques stay `assumed` (presets) |

## 10. Requests filed

- CORE-1796148262: dated presets, outline and pivot together: (1) as-built = asbuilt_2026_12_01 with the CAD-outline
  spec `nut_pivot_asbuilt_spec.json` and the bore B(−185.9867, 16.0); (2) v3 route (b), only if picked. No frozen
  preset, `trigger_v3_candidate` or `frozen_cad_nut_z16` touched.
- CORE-1796158719 (audit TRIG-14.1 finding 2): corrects item (2) of CORE-1796148262. The route (b) spec is committed as
  data, `docs/trigger_v3/nut_pivot_v3b16_spec.json` (its parameters carry the CAD NutV2 outline, also in
  `nut_pivot_nutv2_outline_B.json`; written by `make_v3b16_spec.py`; `test_trig14` checks it regenerates
  bit-identically). The old recipe without `nut_base_outline_B` raises ValueError by design.
- SUP-1796158780 (audit finding 1): a TRIG task for latching-phase (`relax()`) convergence of the closing push angle.
- CORE-1796158820: commit the reviewer's `review_runs/*.jsonl` (git-ignored now) so TRIG-01 / TRIG-14 reproduce from a
  clean clone.
- CAD-1796148268: SliderBody_MidPlate2 (both) leave 1.00 mm of wall to their R 2.5 front end arc around the nut screw
  (0.06 mm if the bore moved to z 17); latch parts are 6061-T6 in the CAD against the 7075-T6 basis.

- SUP-1796183840 (rework 3): the merged pull model `statics_cad_seat` uses the CAD groove arm 9.0831 (about the z 16
  bore) on every design; on v3c17, v3a16 and asbuilt17 it governs the reported pull and force envelope with an arm that
  is not theirs (v3c17: 34.32 N against 31.96 N on its own arm, 517 N, μ 0.15). Asks for a TRIG-12 follow-up; not
  changed here.
- SUP-1796188280 (rework 3): v3b16 break no longer step-independent to one lattice step on the merged simulator (≤ 0.0039°
  at μ 0.30, §8); asks the TRIG-12 follow-up to trace it.
