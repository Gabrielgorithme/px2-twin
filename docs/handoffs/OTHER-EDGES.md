# OTHER-EDGES: four of his soft edges come back with no added cutting, five stay as today

## Result (session 2, 2026-12-28)
Status: @@STATUS@@
**Back, 0 operations added:** the carriage plates' front corner (both plates), the front spacer's round notch, the trigger's smooth front corner, and the trigger's back edge as a 0.5 bevel.
**Stay as today:** the trigger's finger groove, the mid arms' hollow, the rear holder's large round, the right plate's old countersink, the bolt guide's bevels.
@@FE@@
Clearance, plate to front spacer while stowing: 0.512 mm today and after (simulated, nominal). **The plates and the spacer must change together**: the new spacer with today's plates leaves 0.05 mm.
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
| Carriage plate and mirror, pointed chin | outline pass | the same pass | **Back**: R5.0 |
| Right carriage plate, countersink | none (hole gone) | + countersink | Stays: its screw is now the M2.5 in the counterbore |
| BoltGuide, bevels along the channel | no chamfer cutter | + tool and pass | Stays; it is also beside the string |
| FrontSpacer, round belly notch | outline pass | the same pass | **Back**: R1.1 → R6.0 |

## The edits, for OTHER-EDGES-CAD (part frames, mm)
- **PlateSliderV3, Sketch1** (the right plate follows as mirror): the short flat (-23.572, 1.191) to (-23.336, -0.917) becomes one arc **R5.0**, tangent to both long front edges. Centre (-18.187, -0.079), tangent points (-22.093, 3.042) and (-22.688, -2.257). Volume 959.96 → 957.85, right 915.36 → 913.25 mm³.
- **FrontSpacer, `StowNotch`**: bottom arc R1.1 → **R6.0**, tangent to the R29.94 arc and the lower line. Centre (-10.156, 240.314), tangent points (-12.341, 245.902) and (-7.183, 245.526). Volume 455.03 → 457.99 mm³.
- **TriggerLeft, Sketch1** (the right follows as mirror): the R1.05 between the R26 front edge and the web's lower edge → **R3.0**, tangent to both; the R0.1 edge break beside it goes. Centre (3.419, 20.014), tangent points (0.721, 18.702) and (3.405, 17.014).
- **TriggerLeft, existing 0.5 x 45 chamfer**: add two edges at the outer face, **tangent propagation off** (with it on, the bevel runs round the sear, safety and stop outlines): the straight back edge (-12.84, 16.02) to (-10.81, 6.45), and the blade's back edge from the present chamfer's end (-17.62, 24.91) to the inside corner (-14.16, 21.51). Volumes with the corner: 3395.10 → 3406.33, right 3284.30 → 3295.53 mm³.

## Numbers (simulated on CAD shapes, nominal, no play, unless said)
| Quantity | Value | Limit / target | Source file |
|---|---|---|---|
@@ROWS@@
| Plate to spacer while stowing | 0.512 mm today, 0.512 after | 0.3 mm | `docs/cad/OTHER-EDGES/room.json` |
| Spacer's added metal to the next moving part | 3.5 mm (it touches the four body plates it is clamped between, as today) | - | same |
| Trigger's added corner to everything else through the pull | 9.8 mm | - | same |
| Trigger's added corner to the mid arm at the rear stop | 1.09 mm with today's arm; 2.06 mm with TRIGGER-TOUCH's new arm (branch, not merged) | 1.95 mm there | same; `edges.py` |
| Fingertip R9 in the groove (assumed) to the added corner | 3.3 mm; 2.5 mm to the trigger metal of today | - | same |
| Trigger stress at the bevels / the corner, latched at 600 N | 6.5 / 10.2 MPa, u 0.014 / 0.022 (read from TRIGGER-FIELD, today's shape) | worst in the part 227 MPa | `trig_stress.json` |

## Decisions
- 12-28 Decided: chin R5.0; larger radii start to thin the walls to the string slot (4.05 and 5.68 mm, unchanged at R5).
- 12-28 Decided: spacer notch R6.0, so that it follows the plate's round corner at today's 0.512 mm.
- 12-28 Decided: trigger corner R3.0, not R4.0; R4.0 leaves 1.89 mm to TRIGGER-TOUCH's new arm, under its 1.95.
- 12-28 Decided: the shoulder comes back as the 0.5 bevel the part already has, not as his wide facet, which needs its own pass.
- 12-28 Decided: no new trigger solve; both spots are at u 0.022 or less, far from the loaded sear and pivot.
- 12-28 Decided: the plates are solved, because the chin's edge carries 51-94 MPa today.

@@NEXT@@
