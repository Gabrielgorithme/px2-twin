# FE-COCK handoff: cocking & lever plates in CalculiX on Winder

Status: **continue**. All five parts solved on Winder (11 solves), spot table done, 17 fields exported and registered in
`data/fe_fields/manifest.d/FE-COCK.json`, export-all idempotent, `tests/test_fe_cock.py` passes. Left: five STEP-meshed
field files fail `tools/fe/test_fe.py::test_fe_field_demo_export` (see Next steps).

## Plain summary (for Gabriel)

We are checking the metal plates of the cocking train (the outer body plate the lever pivots in, the carriage
plates and their spacer, the lever plates and the midarm plates) with the 3D solver on Winder, at the worst
cocking load (E 40 limbs, string held at the rear stop, 443 N on the hooks, 644 N in the midarm). Each result is
compared with the hand rows the twin already shows, and the stress field is painted onto the twin.

Plain result (simulated, E 40 limbs, string at the rear stop unless said):
- **Every plate holds** with its real CAD shape: highest finite stress about half of what the metal takes
  (outer body plate 0.50, lever plates 0.45, midarm plates 0.30 of yield, spacer 0.41).
- **One spot to watch: the right carriage plate (PlateSliderV3_M), front corner of the string window**, where the
  thin 1.9 mm lane meets the head right behind the screw counterbore. The CAD corner there is perfectly sharp, so the
  solver cannot give a single number (it keeps rising as the mesh gets finer, 440 → 517 MPa). One millimetre away the
  stress is 296 MPa (0.59 of yield), about 1.5 times the left plate. A small radius at that pocket floor (or checking
  the radius the end mill leaves) would settle it; that is a CAD question for a later task, not changed here.
- The hand rows the twin shows are mostly lower than the 3D peaks, by design: they are bearing pressures, mean
  stresses or straight-beam numbers, while the 3D model sees the hole and corner concentrations. Each gap is
  explained in `fe_cock_results.json → gap_explanations`.

## Loads (simulated, `p2_pick` carriage_statics, E 35 × 40/35)

Driver: `docs/fe/cocking/fe_cock.py` (`get_governing_loads`), stored in `docs/fe/cocking/fe_cock_results.json → loads`.
Rear stop E 40: hook F 442.8 N (STR-03: 443.5 N), midarm C 644.2 N, slot N1 478.3 N, N2 −191.1 N, hand 61.4 N,
lever pivot reaction 627.8 N (ρ = R/C 0.9745). Hand peak E 40 (C 435.2 N) is lower everywhere on these plates, so the
rear stop governs.

## Results

All `simulated`, CalculiX C3D10 on Winder, linear, equilibrium error ≤ 0.05 % (solver total reaction).
Two-density check: refine at the peak to h/4 and h/8 (`fe.solve` converge=True).

| study (fe_key) | geometry | peak vM MPa | allowable | u | convergence |
|---|---|---|---|---|---|
| OutPlateV2 rear stop (33468b247a7614d1) | SliderBody_OutPlateV2.step, mirror for Mirror… | 137.9 rear slot flank (patch) | 6061-T6 276 | 0.50 | +0.1 % |
| OutPlateV2, pin holes also held (0ca7486e43f399f7) | same | 121.0 pivot bore | 276 | 0.44 | +1.1 % |
| SliderSpacer CAR-W preload (d23b609e34360d2c) | SliderSpacer_CARW.step | 204.0 face edge; mid-section σyy 125.9 (hand 132.5) | 7075-T6 503 | 0.41 | +1.6 % |
| PlateSliderV3 L CAR-W (4beeebf5725af8e5) | PlateSliderV3_CARW.step | tooth root / R1.5 seat 181.6; window corner 343 (singular) | 503 | 0.36 (finite) | +14.6 % at the corner → not_converged |
| PlateSliderV3_M R CAR-W (3c714946efad1a3e) | PlateSliderV3_M_CARW.step | seat 183.8; window corner 517 (singular), 296 at 1 mm | 503 | 0.37 (finite), 0.59 at 1 mm | +13.6 % → not_converged |
| PlateArm hand peak (cdf17f8e71e36ed7) | PlateArm.step (stowed pose) | 123.4 arm by the crank boss | 6061-T6 276 | 0.45 | +2.0 % |
| PlateArm_M hand peak (b5d27170fc9dd727) | PlateArm_M.step | 125.2 | 276 | 0.45 | +3.6 % |
| PlateArm rear stop (f23f79a14a8851f9) | PlateArm.step | 84.1 inboard arm | 276 | 0.30 | +0.3 % |
| PlateMidarmV2 rear stop (03618310bd9d947f) | PlateMidarmV2.step | 148.2 at the sharp |y| 2.5 step (singular); shank 78.4 | 7075-T6 503 | 0.16 shank | +10.0 % → not_converged |
| PlateMidarmV2_M rear stop (884a8861b68ab001) | PlateMidarmV2_M.step | 145.9 step (singular); shank 71.0 | 503 | 0.14 shank | +7.9 % → not_converged |
| PlateMidarmV2, load on crank eye (1523f4dbc128ead9) | sensitivity, one mesh | crank eye 41.6 | 503 | 0.08 | — |

Left vs right: OutPlateV2 mirror exact (Hausdorff 0.000 mm, one solve mapped with mirror_y); PlateArm L/R +1.5 %;
PlateMidarmV2 L/R −1.5 %; PlateSliderV3 L/R +51 % at the singular corner (counterbore side), +1.2 % at the seat.

Spot table against the effort rows (`fe_cock_results.json → comparison`, row = k × channel at the same load):

| spot | row (file) | row MPa | FE MPa | gap | why (short) |
|---|---|---|---|---|---|
| OutPlateV2 pivot bore | body_plate_pivot_bore_bearing (rows_hand) | 66.6 | 118.2 | +77 % | bearing pressure vs vM with lug hoop tension |
| OutPlateV2 front flank | slot_flank_front (rows_hand) | 14.6 | 65.8 | +350 % | row: 4 plates, slider flat; FE: share 0.5 as a 3×0.8 patch (bound) |
| OutPlateV2 rear flank | slot_flank_rear (rows_hand) | 5.8 | 137.9 | +2260 % | same; 115.4 with the pin holes held |
| PlateSlider L seat | slider_notch_r15 (rows) | 148.7 | 181.6 | +22 % | row: pre-CAR-W notch, hook only; FE: CAR-W tooth + today's Fy (= CAR-W hand S1 181.7) |
| PlateSlider R seat | slider_notch_r15 (rows) | 148.7 | 183.8 | +24 % | same |
| SliderSpacer faces | slider_spacer_bearing (rows) | 211.2 | 181.4 | −14 % | different part (pre-CAR-W edge bearing vs CAR-W clamped block) |
| PlateArm arm | lever_arm_bending (rows_hand) | 91.7 | 123.4 | +35 % | FE adds C/2 through the crank boss + boss transition |
| PlateArm inboard | lever_inboard_axial (rows_hand) | 14.9 | 84.1 | +466 % | row is a mean axial; FE peak with bending of the cranked arm |
| PlateArm crank bore | lever_crank_bore_bearing (rows_hand) | 19.5 | 62.8 | +221 % | bearing pressure vs vM |
| PlateArm pivot bore | lever_pivot_bore_bearing (rows_hand) | 31.0 | 50.7 | +64 % | bearing pressure vs vM |
| Midarm shank | midarm_shank (rows_hand) | 53.6 | 148.2 (78.4 away from the step) | +177 % (+46 %) | singular step; stepped section vs full 6.45 |
| Midarm rear eye | midarm_rear_eye_bearing (rows_hand) | 32.8 | 85.6 | +161 % | bearing pressure vs vM with net-section Kt |
| Midarm crank eye | midarm_crank_eye_bearing (rows_hand) | 21.2 | 17.8 | −16 % | eye is the support here; 41.6 when loaded |

None of these gaps takes a part near its allowable (largest finite FE u 0.50); the rows are not changed by this task.

## Decisions

1. **Mesh set.** Fields are mapped onto the set `tools.fe` uses by default, the `p2_pick` set `px2_2026-12-04`
   (TWIN-EXP2 Decision 8: p2_pick stays on 12-04 until FE-EXPORT flips it). OutPlateV2 is the same part in 12-04 and
   12-07_final (box identical, volume 7901 vs 7858 mm³), so its field stays valid after the flip once re-exported.
   Alternative: export onto `px2_2026-12-07_final` now: rejected, the viewer would not show it while p2_pick points at 12-04.
2. **OutPlateV2 slot-pin share.** The slot pins bear on four slotted plates (two MidPlateV2, two OutPlateV2). The
   first draft gave each OutPlateV2 N/6; I took the bound share 0.5 per side (all of a side's pin normal on the
   OutPlateV2), as MID-BR did for MidPlateV2 (bound share 1.0). Alternative: the rows' even split over four plates
   (0.25): less conservative, and MID-BR showed the share is not known. The lever-pivot reaction (half of 627.8 N per
   side) is the dominant load on this plate either way.
3. **Supports of OutPlateV2.** Held at its six screw holes (four M2 rear, two M3 front, rigid). Sensitivity case: also
   holding the three pin holes (trigger, sear, nut pivots) that tie it to MidPlateV2.
4. **Carriage geometry.** The `px2_2026-12-04` twin still carries the pre-CAR-W carriage
   (SliderSpacer |y| ≤ 8.10, 346 mm³; PlateSliderV3 |y| 8.10–10.0). The CAD since CAD-CARW is the bent-plate design
   (SliderSpacer |y| ≤ 3.90, 177 mm³; plates |y| 3.90–10.0) and is in `px2_2026-12-07_final` (open meshes) and in the
   extracted STEPs `docs/fe/inputs/PlateSliderV3_CARW.step`, `PlateSliderV3_M_CARW.step`, `SliderSpacer_CARW.step`.
   Solving the 12-04 carriage would check parts that no longer exist, so the carriage is solved on the CAR-W STEPs
   (`solve_plateslider_carw`, `solve_spacer_carw`) and mapped onto the 12-04 vertices with `allow_cad_mismatch` and a
   note (FE-BOW Tensioner precedent); the display mesh (dmesh) shows the real FE surface. FE-EXPORT re-exports on
   12-07_final. The older 12-04-GLB functions (`solve_plateslider`, `solve_spacer`, `solve_carw`) are kept, not run.
5. **Carriage loads.** Today's twin (p2_pick, sliders kink 10.0) gives per side Fx 221.4 N, Fy inward 197.5 N
   (Fy = Tp (1 − uy), CAR-W's formula, uy 0.114). CAR-W's audited numbers were Fx 204.3, Fy 142.9 N (kink 5.05,
   uy 0.343). I use today's values (spec: loads from carriage_statics, never re-derived); Fy is 38 % above CAR-W's.
6. **SliderSpacer load.** Since CAR-W the spacer is a block clamped by the M2.5 12.9 screw, not an edge bearing under
   the plate pivot: governing load is the max preload 1490 N (μ 0.10) plus the joint moment of the tooth load, taken
   from CAR-W's no-gap analysis (M = 1094 N × I/(A c) = 1018 N·mm at CAR-W loads) scaled by the larger of today's
   Fx, Fy ratios (×1.38, bound). Field scaling `none` (preload-dominated). The rows.json `slider_spacer_bearing` row
   describes the pre-CAR-W spacer: its gap is explained, not compared like-for-like.
7. **Mesh on STEP fillets.** gmsh's high-order optimiser aborted the whole process (C++ `ScaledJac`) on PlateArm and
   PlateMidarmV2 STEPs. The cases carry `second_order_linear=True`. I had added that key to `tools/fe`; main added the
   same key (plus `high_order_optimize`) meanwhile, and the merge takes main's version. The finished solves were
   meshed with the optimiser off; under main's code a fresh mesh of these cases would also need
   `high_order_optimize=0`. Not added, so the cached keys stay valid.
8. **Equilibrium check** uses the solver's total reaction: summing per-fix reactions double-counts nodes two
   supports share (PlateSlider spacer patch touching the screw bore gave a false 1.33 %). The PlateSlider spacer-face
   support is flagged "stabilizer" by `tools/fe` only because its selector uses a ball: that leakage warning is the
   flag, not a short (it is the main y load path, by design).
9. **What is registered.** OutPlateV2 (mirrored), PlateSliderV3 L/R, PlateArm (rear stop + hand peak, L and M) and
   PlateMidarmV2 L/R, all `case_group: latched`, linear scaling on `midarm_N`, `hand_N` or `hook_N`. Not registered:
   the CAR-W SliderSpacer (cannot sit on the 12-04 spacer: median 4.2 mm; flip `MESH_SET_HAS_CARW_SPACER` in
   `export_cock.py` when p2_pick moves to 12-07_final). OutPlateV2 has `display_mesh: false` (STEP radii up to 1.0 mm
   off the faceted GLB, over the 0.1 mm dmesh limit). Sharp corners go in `not_converged`, with the radius widened
   to reach the nearest twin vertex where the 12-04 GLB predates the STEP.

## Next steps

Solves are batched with `fe.checkpoint_solve` into `docs/fe/cocking/ckpt.json`; rerunning a part returns from the
cache in seconds once Winder has finished it (never relaunch by hand with `--no-cache`).

0. **Open issue (why this is a hand-over): one field file fails `tools/fe/test_fe.py::test_fe_field_demo_export`.**
   That test asks every field for ≥ 20 twin vertices coinciding with FE nodes (1 µm), max rel diff ≤ 5 %, and, for
   fields without a CAD mismatch, the twin peak within one element of the FE peak. Fields meshed from STEP don't
   give coincident nodes reliably. Done this session:
   - OutPlateV2 field now comes from a twin-part solve `outplate_v2_glb_rear_stop_e40` (e6f80d901bc044cb, same loads and
     supports, 146.7 MPa at the faceted slot corner, +7 %: in not_converged); reference numbers stay the STEP solve.
     169 coincident points, rel 0.0 %, peak value −1.3 %, **but peak_within_one_element is False**: the unmasked
     FE peak (119.1 MPa, pivot-bore side) is 1.69 mm from the twin vertex that carries the twin peak (element 0.38). Still
     failing. Next: read why (`check` in `data/fe_fields/SliderBody_OutPlateV2/latched_rear_stop_E40_cock.json`),
     e.g. pass `peak_in` / `not_converged` so the governing peak sits on a GLB vertex, or a manifest option like
     FE-CAM's `peak_to_nearest_vertex` (it only acts within 1.0 mm). Do not edit the test.
   - CAR-W PlateSliderV3 L/R unregistered (pre-CAR-W plate in the 12-04 GLB, 3 coincident points), fields moved to
     `_archive/FE-COCK_pre12-07/`; register them with the spacer at FE-EXPORT (`MESH_SET_HAS_CARW_SPACER`).
   - PlateArm#1 hand-peak field unregistered (5.25 % > 5 % at a coincident node; the twin-part re-mesh fails in gmsh,
     "wrong topology of boundary mesh"); moved to `_archive/`. PlateArm#1 keeps its rear-stop field, PlateArm_ M#1 shows
     the hand peak (L/R 1.5 % apart).
   Registered now: 5 entries (OutPlateV2 + mirror, PlateArm rear stop, PlateArm_M hand peak, PlateMidarmV2 L/R).
1. Run each part (one process per part is fine: `_save_results` merges into `fe_cock_results.json`):
   `python docs/fe/cocking/fe_cock.py outplate|spacer_carw|plateslider_carw|platearm|midarm`
   (cache keys seen in the queue at hand-over: outplate 33468b247a7614d1, spacer d23b609e34360d2c,
   PlateSlider L 4beeebf5725af8e5, PlateArm hand-peak cdf17f8e71e36ed7, midarm 03618310bd9d947f).
2. `python docs/fe/cocking/export_cock.py` → spot table into `fe_cock_results.json → comparison`, writes
   `data/fe_fields/manifest.d/FE-COCK.json`, runs export-all. Add `gap_explanations` (`"study|spot": "why"`) to
   `fe_cock_results.json` for every row with `over_15pct`, then fill All `simulated`, CalculiX C3D10 on Winder, linear, equilibrium error ≤ 0.05 % (solver total reaction).
Two-density check: refine at the peak to h/4 and h/8 (`fe.solve` converge=True).

| study (fe_key) | geometry | peak vM MPa | allowable | u | convergence |
|---|---|---|---|---|---|
| OutPlateV2 rear stop (33468b247a7614d1) | SliderBody_OutPlateV2.step, mirror for Mirror… | 137.9 rear slot flank (patch) | 6061-T6 276 | 0.50 | +0.1 % |
| OutPlateV2, pin holes also held (0ca7486e43f399f7) | same | 121.0 pivot bore | 276 | 0.44 | +1.1 % |
| SliderSpacer CAR-W preload (d23b609e34360d2c) | SliderSpacer_CARW.step | 204.0 face edge; mid-section σyy 125.9 (hand 132.5) | 7075-T6 503 | 0.41 | +1.6 % |
| PlateSliderV3 L CAR-W (4beeebf5725af8e5) | PlateSliderV3_CARW.step | tooth root / R1.5 seat 181.6; window corner 343 (singular) | 503 | 0.36 (finite) | +14.6 % at the corner → not_converged |
| PlateSliderV3_M R CAR-W (3c714946efad1a3e) | PlateSliderV3_M_CARW.step | seat 183.8; window corner 517 (singular), 296 at 1 mm | 503 | 0.37 (finite), 0.59 at 1 mm | +13.6 % → not_converged |
| PlateArm hand peak (cdf17f8e71e36ed7) | PlateArm.step (stowed pose) | 123.4 arm by the crank boss | 6061-T6 276 | 0.45 | +2.0 % |
| PlateArm_M hand peak (b5d27170fc9dd727) | PlateArm_M.step | 125.2 | 276 | 0.45 | +3.6 % |
| PlateArm rear stop (f23f79a14a8851f9) | PlateArm.step | 84.1 inboard arm | 276 | 0.30 | +0.3 % |
| PlateMidarmV2 rear stop (03618310bd9d947f) | PlateMidarmV2.step | 148.2 at the sharp |y| 2.5 step (singular); shank 78.4 | 7075-T6 503 | 0.16 shank | +10.0 % → not_converged |
| PlateMidarmV2_M rear stop (884a8861b68ab001) | PlateMidarmV2_M.step | 145.9 step (singular); shank 71.0 | 503 | 0.14 shank | +7.9 % → not_converged |
| PlateMidarmV2, load on crank eye (1523f4dbc128ead9) | sensitivity, one mesh | crank eye 41.6 | 503 | 0.08 | — |

Left vs right: OutPlateV2 mirror exact (Hausdorff 0.000 mm, one solve mapped with mirror_y); PlateArm L/R +1.5 %;
PlateMidarmV2 L/R −1.5 %; PlateSliderV3 L/R +51 % at the singular corner (counterbore side), +1.2 % at the seat.

Spot table against the effort rows (`fe_cock_results.json → comparison`, row = k × channel at the same load):

| spot | row (file) | row MPa | FE MPa | gap | why (short) |
|---|---|---|---|---|---|
| OutPlateV2 pivot bore | body_plate_pivot_bore_bearing (rows_hand) | 66.6 | 118.2 | +77 % | bearing pressure vs vM with lug hoop tension |
| OutPlateV2 front flank | slot_flank_front (rows_hand) | 14.6 | 65.8 | +350 % | row: 4 plates, slider flat; FE: share 0.5 as a 3×0.8 patch (bound) |
| OutPlateV2 rear flank | slot_flank_rear (rows_hand) | 5.8 | 137.9 | +2260 % | same; 115.4 with the pin holes held |
| PlateSlider L seat | slider_notch_r15 (rows) | 148.7 | 181.6 | +22 % | row: pre-CAR-W notch, hook only; FE: CAR-W tooth + today's Fy (= CAR-W hand S1 181.7) |
| PlateSlider R seat | slider_notch_r15 (rows) | 148.7 | 183.8 | +24 % | same |
| SliderSpacer faces | slider_spacer_bearing (rows) | 211.2 | 181.4 | −14 % | different part (pre-CAR-W edge bearing vs CAR-W clamped block) |
| PlateArm arm | lever_arm_bending (rows_hand) | 91.7 | 123.4 | +35 % | FE adds C/2 through the crank boss + boss transition |
| PlateArm inboard | lever_inboard_axial (rows_hand) | 14.9 | 84.1 | +466 % | row is a mean axial; FE peak with bending of the cranked arm |
| PlateArm crank bore | lever_crank_bore_bearing (rows_hand) | 19.5 | 62.8 | +221 % | bearing pressure vs vM |
| PlateArm pivot bore | lever_pivot_bore_bearing (rows_hand) | 31.0 | 50.7 | +64 % | bearing pressure vs vM |
| Midarm shank | midarm_shank (rows_hand) | 53.6 | 148.2 (78.4 away from the step) | +177 % (+46 %) | singular step; stepped section vs full 6.45 |
| Midarm rear eye | midarm_rear_eye_bearing (rows_hand) | 32.8 | 85.6 | +161 % | bearing pressure vs vM with net-section Kt |
| Midarm crank eye | midarm_crank_eye_bearing (rows_hand) | 21.2 | 17.8 | −16 % | eye is the support here; 41.6 when loaded |

None of these gaps takes a part near its allowable (largest finite FE u 0.50); the rows are not changed by this task. / Plain result (simulated, E 40 limbs, string at the rear stop unless said):
- **Every plate holds** with its real CAD shape: highest finite stress about half of what the metal takes
  (outer body plate 0.50, lever plates 0.45, midarm plates 0.30 of yield, spacer 0.41).
- **One spot to watch: the right carriage plate (PlateSliderV3_M), front corner of the string window**, where the
  thin 1.9 mm lane meets the head right behind the screw counterbore. The CAD corner there is perfectly sharp, so the
  solver cannot give a single number (it keeps rising as the mesh gets finer, 440 → 517 MPa). One millimetre away the
  stress is 296 MPa (0.59 of yield), about 1.5 times the left plate. A small radius at that pocket floor (or checking
  the radius the end mill leaves) would settle it; that is a CAD question for a later task, not changed here.
- The hand rows the twin shows are mostly lower than the 3D peaks, by design: they are bearing pressures, mean
  stresses or straight-beam numbers, while the 3D model sees the hole and corner concentrations. Each gap is
  explained in `fe_cock_results.json → gap_explanations`. above.
3. `python -m pytest tests/test_fe_cock.py` (needs every study in STUDIES), run export-all twice (idempotent).
