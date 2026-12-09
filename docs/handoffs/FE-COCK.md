# FE-COCK handoff: cocking & lever plates in CalculiX on Winder

Status: **ready**. All five parts solved on Winder (11 solves + the OutPlateV2 twin-part field solve), spot table done,
fields registered in `data/fe_fields/manifest.d/FE-COCK.json`, export-all idempotent (0 exported, 21 skipped),
`tests/test_fe_cock.py` and `tools/fe/test_fe.py` pass.

**OutPlateV2 governing peak: 137.9 MPa on the rear slot flank, u 0.50, SF 2.00** (simulated, STEP solve
33468b247a7614d1 with real radii, converged +0.13 %, slot-pin bound share 0.5). The 119.1 MPa in the twin field is the
pivot-bore peak only (see Decisions 10 and 11).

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
9. **What is registered** (5 entries, `data/fe_fields/manifest.d/FE-COCK.json`, all `case_group: latched`, linear
   scaling on `midarm_N` or `hand_N`): OutPlateV2 + mirror (field from the twin-part solve e6f80d901bc044cb, same
   loads/supports as the STEP reference 33468b247a7614d1, with display mesh), PlateArm#1 rear stop, PlateArm_ M#1 hand
   peak, PlateMidarmV2 L/R. Not on the 12-04 twin: the CAR-W SliderSpacer and PlateSliderV3 L/R (the GLB carries the
   pre-CAR-W carriage: 3 coincident points, spacer median 4.2 mm off) and the PlateArm#1 hand peak (5.25 % > 5 % at a
   coincident node of the STEP field); see Next steps. Sharp corners go in `not_converged`, with the radius widened to
   reach the nearest twin vertex where the 12-04 GLB predates the STEP.
10. **OutPlateV2 pivot-bore peak on the twin (continuation 2).** The twin-part field's highest value outside the
   masked rear slot flank (119.1 MPa, simulated; the pivot-bore peak, not the part's governing peak, see Decision 11) sits 0.13 mm inside the lever-pivot bore wall just below the y 12.5 face; the stress there is a
   through-thickness plateau (116.8 MPa at the nearest face vertex, 117.5 MPa on the far face, 1.87 mm away), so the
   field self-check picked the far-face vertex and failed "peak within one element" (gap 1.69 mm > 0.38 mm). I added an
   opt-in manifest value `peak_to_nearest_vertex: "fe_node"` in `tools/fe/twin.py`: when the nearest twin vertex is an
   FE node within one element of the FE peak and reads lower, the FE peak is carried onto it and its seam duplicates
   (never lowers a value; recorded as `check.peak_projection_mode` and `check.peak_vertex_lifted_from_MPa` 116.8).
   Result: twin peak 119.1 = FE 119.1 MPa, gap 0.00 mm, 169 coincident points, max rel diff 1.93 %. Only the
   OutPlateV2 entry (and its mirror) uses it; FE-CAM's `true` keeps its old behaviour. Alternatives: a `peak_in`
   window on one half of the thickness (new Winder solve, and it would report 117.7 instead of 119.1, under-stating
   the peak); a coarser bore mesh so one element spans the thickness (games the check, loses accuracy); editing the
   test (forbidden).

11. **Governing peak and the masked flank (auditor fix).** The part's governing finite peak is the rear slot flank,
   137.86 MPa, u 0.50, SF 2.00 (STEP solve 33468b247a7614d1, converged +0.13 %); recorded in the manifest entry as
   `governing_peak_note`. On the faceted 12-04 GLB the same flank (0.65 mm away) changes +7.0 % between densities: that
   comes from the GLB facets, not from a sharp CAD corner, since the real-radius STEP converges there. The flank stays
   masked in `not_converged` of the twin field (a facet artefact should not set the twin colour scale), but is now
   labelled "rear slot flank ... from the GLB facets, not a CAD corner" with the STEP value in its note
   (`export_cock.py` `NC_LABEL`). Alternatives: unmask the flank (the twin would show 146.7 MPa, a non-converged
   facet value 6 % above the true 137.9); re-solve on the 12-07_final mesh set (FE-EXPORT's job). Fields re-exported
   from cache, no new solve; `test_outplate_governing_peak_is_the_converged_rear_flank` pins the labels.
12. **OutPlateV2 without display mesh (merge fix, continuation 3).** The 12-09 merge failed on
   `test_fe_tex_browser_selftest` (300 s wait). Measured on this PC, idle, swiftshader, after merging main (test call
   time; phase times from `res.phase_s`, now written by `fe_check.js`):
   | run | call s | 8c FE-on/off sample-step ratio (limit 1.15) |
   |---|---|---|
   | branch, cold cache (setup 42 s) | 309.7 (timeout) | n/a |
   | branch | 250.9 | 1.137 |
   | branch (earlier run) | ~245 | 1.112 |
   | branch with phase marks | 252.4 | **1.155 (fail)** |
   | FE-COCK fields hidden (main's fields) | 247.5 | 1.116 |
   | branch after this fix, PC at 80 % CPU (other agents, 22 Edge), setup 56 s | 303.5 (timeout) | n/a |
   | same, second run, setup 43 s | 320.8 (timeout) | n/a |

   Where the time goes (branch, s since navigation): viewer ready 20; FE-off baseline 18; FE switch-on and program
   compile 70; vertex probes + 60-step upload sweep 42; 8c sample-step ratio 54 (72 steps at ~0.65 s each even at
   320 × 200, so it is per-step CPU/vertex work, not pixels); rest 46. The viewer boot is not the cost, and my fields
   add about 1 % to the total: the timeout is the suite's load on a test that already uses ~250 of its 300 s
   (systemic, also hit FE-MOVE). What my fields did cause is the 8c ratio: the OutPlateV2 + mirror display meshes add
   2 × 14 490 triangles drawn only with FE on, which moved the ratio from 1.116 to 1.11-1.155 against 1.15.
   Chosen: draw OutPlateV2 on the twin vertices (`display_mesh: false`, as the STEP-reference case and the PlateArm /
   PlateMidarm fields already are). The field values, the governing-peak vertex (fe_node lift) and the masked flank
   are unchanged (field self-check: 119.1 MPa twin vs 119.1 FE, +0.0 %); only the finer surface colouring between
   twin vertices is lost. Alternatives: keep the display mesh and raise the 1.15 ratio or the 300 s wait (a limit
   change, not mine to make); thin the display mesh (still adds triangles, more work for the same check).
   `python -m tools.fe export-all` from cache: 0 exported, 21 skipped. The post-fix ratio could not be re-measured
   (both runs timed out under the other agents' load); the fix rests on the triangle count, which is now main's.
   The 300 s timeout itself is left for a test-side task (see Next steps); raising it is not this task's call.

## Next steps

Task complete on `px2_2026-12-04`. All solves are cached (`docs/fe/cocking/ckpt.json`, `fe_cock_results.json`):
`python docs/fe/cocking/export_cock.py` re-writes the spot table, `manifest.d/FE-COCK.json` and the fields from cache;
`python -m tools.fe export-all` then skips all 21 fields (idempotent). Left for FE-EXPORT, when p2_pick moves to
`px2_2026-12-07_final`: set `MESH_SET_HAS_CARW_SPACER = True` in `export_cock.py` to register the CAR-W SliderSpacer
and PlateSliderV3 L/R fields (archived 12-04 versions in `_archive/FE-COCK_pre12-07/`), and register the PlateArm#1
hand-peak field once a twin-part solve meshes (gmsh "wrong topology of boundary mesh" on the 12-04 GLB part).

Not this task, for the coordinator: `test_fe_tex_browser_selftest` uses ~250 s of its 300 s wait on an idle PC with
or without the FE-COCK fields (decision 12 table) and times out whenever the PC is loaded. `res.phase_s` in its
printed result now shows where: FE switch-on 70 s, 8c sample-step ratio 54 s, vertex probes + upload sweep 42 s.
