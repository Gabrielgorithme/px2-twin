# OTHER-EDGES: four of his soft edges come back with no added cutting, five stay as today

## Result (session 2, 2026-12-28)
Status: continue: one thing left, the solve of the plates with their final small rounds (queued on Winder).
**Back, 0 operations added:** the carriage plates' front corner (both plates), the front spacer's round notch, the trigger's smooth front corner, and the trigger's back edge as a 0.5 bevel.
**Stay as today:** the trigger's finger groove, the mid arms' hollow, the rear holder's large round, the right plate's old countersink, the bolt guide's bevels.
Plates, cocking to the rear stop, fatigue, simulated: right plate today u 0.846, target 0.85, so there is almost no room. A single R5 round was solved and refused (u about 0.855). The two R3.0 rounds take a fifth of that metal; **expected u about 0.848 (estimate, not solved)**. Left plate u 0.687 today, 0.678 with the R5 round (first pass).
Clearance, plate to front spacer while stowing: 0.512 mm today, 0.395 after, limit 0.3 (simulated, nominal); the same with today's plates, so the parts can change one by one.
Trigger: groove, pull, sear, safety and stop outlines are not touched. Both new spots carry u 0.022 or less.
Nothing was changed in SolidWorks. Five STEPs `docs/cad/OTHER-EDGES/*_soft.step`, sizes below, picture `docs/cad/OTHER-EDGES/old_new.png`.
Auditor, check first: the operation count of the trigger's bevel (it rests on the 0.5 chamfer pass the part already has), and the plate rows in `plate_fe.json`.

## Edge by edge (counted from the CAD features; no CAM program exists for these parts)
| Edge | Operations today | With the edge | Verdict, why |
|---|---|---|---|
| Trigger halves, corner a third down the front edge | outline pass | the same pass | **Back**: R1.05 → R3.0 on the outline |
| Trigger halves, finger groove below it | outline pass | the same pass | Stays: he decided it on 12-03 and it sets the pull (margin 0.2-0.3 %, `TRIG-CHK1.md` section 6) |
| Trigger halves, bevelled shoulder behind | outline, 0.5 x 45 chamfer pass from the outer side | the same two | **Back as 0.5 x 45**, same side and cutter. His 1.3-2.7 mm wide facet would need its own pass. The short piece between the two bevels stays bare: the cutter would hit the 1.2 mm step |
| Mid arm and mirror, rounded hollow | flat-mill passes | + ball-end pass | Stays: a round across the tool. The metal it was cut in is gone, so that the lever stows (`CAD-GAB3.md`) |
| RearLimbHolder, large outer round | small edge-round pass (R1) | + larger cutter | Stays. R2 instead of R1 also raised the rear rim's stress 6.5 %: u about 0.61 → 0.65, more than +0.02 (scaled from simulated) |
| Carriage plate and mirror, pointed chin | outline pass | the same pass | **Back**: both points rounded R3.0 |
| Right carriage plate, countersink | none (hole gone) | + countersink | Stays: its screw is now the M2.5 in the counterbore |
| BoltGuide, bevels along the channel | no chamfer cutter | + tool and pass | Stays; it is also beside the string |
| FrontSpacer, round belly notch | outline pass | the same pass | **Back**: R1.1 → R2.5; rounder takes too much of the stowing gap |

## The edits, for OTHER-EDGES-CAD (part frames, mm)
- **PlateSliderV3, Sketch1** (the right plate follows as mirror): one R3.0 sketch round on each end of the short flat (-23.572, 1.191) to (-23.336, -0.917). Upper: centre (-20.452, 0.289), tangent points (-22.796, 2.162) and (-23.434, -0.045). Lower: centre (-20.412, -0.073), tangent points (-23.393, -0.407) and (-23.112, -1.379). Volume 959.96 → 959.56, right 915.36 → 914.96 mm³.
- **FrontSpacer, `StowNotch`**: bottom arc R1.1 → **R2.5**, tangent to the R29.94 arc and the lower line. Centre (-9.814, 244.148), tangent points (-10.577, 246.529) and (-8.575, 246.319). Volume 455.03 → 455.40 mm³.
- **TriggerLeft, Sketch1** (the right follows as mirror): the R1.05 between the R26 front edge and the web's lower edge → **R3.0**, tangent to both; the R0.1 edge break beside it goes. Centre (3.419, 20.014), tangent points (0.721, 18.702) and (3.405, 17.014).
- **TriggerLeft, existing 0.5 x 45 chamfer**: add two edges at the outer face, **tangent propagation off** (with it on, the bevel runs round the sear, safety and stop outlines): the straight back edge (-12.84, 16.02) to (-10.81, 6.45), and the blade's back edge from the present chamfer's end (-17.62, 24.91) to the inside corner (-14.16, 21.51). Volumes with the corner: 3395.10 → 3406.33, right 3284.30 → 3295.53 mm³.

## Numbers (simulated on CAD shapes, nominal, no play, unless said)
| Quantity | Value | Limit / target | Source file |
|---|---|---|---|
| Right plate, slot corner, today | 285.8 MPa, u 0.846 | 338 MPa; target u 0.85 | `plate_pass1.json` |
| Same, R5 round (refused) | 288.2 MPa, u 0.853; +1.0 % at the same points on both meshes | same | `plate_pass1.json`, `plate_same_points_r5.json` |
| Same, two R3.0 rounds (final shape) | **not solved yet**; estimate u 0.848 | same | Next steps |
| Left plate, slot corner, today / R5 round | 232.1 / 229.2 MPa peak, u 0.687 / 0.678; +1 to 2 % at the same points | same | same |
| Front rim of the right plate, today / R5 round | 95 / 96 MPa, u 0.28 (one density) | same | read from the solves |
| Plate to spacer while stowing | 0.512 mm today, 0.395 after | 0.3 mm | `docs/cad/OTHER-EDGES/room.json` |
| Spacer's added metal to the next moving part | 3.5 mm or more, checked with a larger R6 notch (it touches the four body plates it is clamped between, as today) | - | same |
| Trigger's added corner to everything else through the pull | 9.8 mm | - | same |
| Trigger's added corner to the mid arm at the rear stop | 1.09 mm with today's arm; 2.06 mm with TRIGGER-TOUCH's new arm (branch, not merged) | 1.95 mm there | same; `edges.py` |
| Fingertip R9 in the groove (assumed) to the added corner | 3.3 mm; 2.5 mm to the trigger metal of today | - | same |
| Trigger stress at the bevels / the corner, latched at 600 N | 6.5 / 10.2 MPa, u 0.014 / 0.022 (read from TRIGGER-FIELD, today's shape) | worst in the part 227 MPa | `trig_stress.json` |

## Decisions
- 12-28 Decided: the plate's two points get R3.0 each, not one arc R5.0. R5.0 was solved first and raised the right plate's slot corner by 1.0 % at the same points on both meshes, u 0.846 → about 0.855, over 0.85 (`plate_same_points_r5.json`, `plate_pass1.json`). R3.0 takes off a fifth of that metal.
- 12-28 Decided: spacer notch R2.5; R3.0 leaves 0.35 mm and R4.0 0.255 mm. R2.5 keeps 0.1 mm over the 0.3 limit for cutting error.
- 12-28 Decided: trigger corner R3.0, not R4.0; R4.0 leaves 1.89 mm to TRIGGER-TOUCH's new arm, under its 1.95.
- 12-28 Decided: the shoulder comes back as the 0.5 bevel the part already has, not as his wide facet, which needs its own pass.
- 12-28 Decided: no new trigger solve; both spots are at u 0.022 or less, far from the loaded sear and pivot.
- 12-28 Decided: the plates are solved, because the chin's edge carries 51-94 MPa today.

## Next steps
1. The three final solves were left in Winder's queue (sent about 15:14; cases `oe3_R`, `oe3_Rcoarse`, `oe3_L`). Their results land in `C:/PX2work/fe_cache/`: `9e27d7fd86f7c7d4` (right, fine), `60edd08628e937ee` (right, coarse), `df7fb407c0aeee3b` (left).
   When `oe3_*.frd` is in all three: `python docs/cad/OTHER-EDGES/plate_same_points.py r3` gives the peaks and the change at the same points, nothing to solve again.
   If a request is gone and its `.frd` missing: `python docs/cad/OTHER-EDGES/plate_fe.py R` (or `Rcoarse`, `L`), one process each.
2. Judge the right plate by today's u 0.846 times the same-point ratio of the slot corner, and by the peaks. At 0.85 or less: put the numbers in the Result block and the table, status ready.
3. Over 0.85: set `CHIN_R` in `build.py` to 2.0, run `build.py`, delete nothing but the two `docs/fe/inputs/other_edges/*_soft_B.step`, solve again. If that fails too, the plate's corner stays as today.
4. The spacer, the trigger and the refusals are finished; the notch R2.5 does not depend on the plate's rounds.
