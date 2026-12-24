# CAM-FLOW-CAD: the smooth cams are in his CAD, drawn in his own sketches with named dimensions

## Result (session 1, 2026-12-24)
Status: ready.
Decided: t5 drawn by correcting his original sketches, 19 features, every patch of 12-13..12-23 gone. `LeftCam` and `MirrorLeftCam` saved, 0 rebuild errors, all 16 sketches
"editable" by `sketch_quality`, 0 sharp inside corners on both.
The export is 0.097 mm off t5 at one spot (edge round of the cable post's hole), 0.021 elsewhere, so it was solved again: dry fire u 1.40 (post neck) and 1.31 (cable feet), t5's 1.39 and 1.30;
shot u 0.508. The dry-fire values are over 1 (linear): the small permanent mark ledger rule 28 accepts, no metal added.
**Check first: `PX2.SLDASM` was changed too.** Redrawing the cam broke its four cam angle mates, and in Load the first repair stood both cams 85.5 deg wrong with no error shown.
They are repaired and the poses compared (`px2_mates.py`).
Two slider leftovers: unused sketch deleted in two plates; the three nut-stop bumps are tied by name, not by a link.
Not done: the twin still shows the 12-20 cam until CAD-RESYNC-LAST.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Cam volume / mass | 6899.47 mm3 / 19.39 g (was 6957.08 / 19.55) | t5 6898.83 | | measured in CAD | data/cad_snapshots/2026-12-24_CAM-FLOW-CAD.json |
| Largest distance to t5 | 0.097 mm at (-4.1, 20.6, 4.2); 0.021 elsewhere | 0.02 or solve again | solved again | measured on exports | docs/cad/CAM-FLOW-CAD/boolean.json |
| Saved file against solved file | 0.0, 177 of 177 faces | same | | measured on exports | same.py |
| Dry fire, string post neck | 642 MPa | 460 | u 1.396 / 1.395 (mid / fine) | simulated, linear | docs/cad/CAM-FLOW-CAD/fe.json |
| Dry fire, cable feet | 601 / 598 MPa | 460 | u 1.306 / 1.300 | simulated, linear | same |
| Shot, 190 gr, 1415.75 N | 172 / 171 MPa | 338 (25 000 cycles) | u 0.508 / 0.505, margin 1.97 (target 1.3) | simulated | same |
| Groove cutter inside metal | head 0.006 mm, shank -0.15 mm | 0 / air | | geometry | docs/cad/CAM-FLOW-CAD/check.json |
| Reach against the old cam, all heights | 0.01 mm inside | 0 | | geometry | same |
| Cam to limb clamps | 0.4 mm, both sides | as before | | measured in CAD | snapshot |
| Cord to metal | 0.20 mm free cable, 0.37 mm free string | > 0 | | t5's, not run again (shape within 0.021 mm there) | docs/cam_tracks/clear.json |

Step 2a: f4's chip and step line are gone. Sections at z -0.55, -0.3, -0.05 show no edge under 0.6 mm (f4: one of 0.29 mm at z -0.3).
At z 0.3 three of f4's four are gone; the fourth (0.21 mm at (7.6, 0.1)) is by the string post's foot, not one of the two leftovers.

`sketch_quality` (all fully defined, 0 odd values without a reason, all editable):
| Sketch | Dimensions | Odd, explained | Agent standard |
|---|---|---|---|
| Sketch_StringPlate | 10 | 4 | no: 2 fixed relations of his, there before |
| Sketch_HubArm / HubCircles / CablePost | 6 / 2 / 0 | 2 / 0 / 0 | yes |
| Sketch_NeckPlate / StringPost / Windows / PostHole | 2 / 3 / 15 / 1 | 0 / 2 / 1 / 0 | yes |
| Sketch_PostFoot / PostFootCurve | 1 / 7 | 0 / 0 | yes |
| Path_CableGroove / PostGroove / StringGroove | 6 / 5 / 5 | 1 / 1 / 1 | yes |
| three Sketch_*_Cutter | 2 each | 0 | yes |

`edit_test` on the copy (same shape within 0.0001 mm), no error, all came back: Waist_R 100 -> 110 (+1.18 mm3), ArmRound_R 4 -> 5 (-1.70), NeckRound_R 5 -> 6 (+1.39),
RoundHub_R 12.5 -> 12.6 (+11.3), Rim_W 4 -> 4.5 (+55.0), Dish_R 8 -> 7.5 (-0.03), Plate_T 0.6 -> 0.8 (+4.20). A real limit: Foot_R does not go to 1.3, the foot would pass the dish.

`patch_audit`, 7 rows of 19:
| Feature | Sure | Why it stays |
|---|---|---|
| Boss_CablePost, Boss_StringPost | yes | his own two posts, own height and sketch |
| Fillet_Windows_R1 | yes | his R1 window rounds, on the redrawn edges |
| Boss_NeckPlate, Boss_PostFoot, Cut_PostFoot | look | other heights than the plate; the dish is a separate ball-mill pass |
| Fillet_HubFoot_R15 | look | R1.5 foot, a separate pass |

## Decisions
- 12-24 Decided: grooves are solid sweeps of his cutter without the shank; SolidWorks refused every sweep with it. The shank is checked on the export.
- 12-24 Decided: solve again rather than copy t5's 0.1 mm sliver step at the hole; the clean round is what he would mill.
- 12-24 Decided: repair and save `PX2.SLDASM`, beyond "both cams": left alone, his next rebuild would have shown two broken mates.
- 12-24 Decided: `Fillet_Windows_R1` stays though `patch_audit` says "yes": his own R1 window rounds, remade because the window edges were redrawn.
- 12-24 Decided: no link of the nut-stop bumps to SlotMaster (order of features, no link in MidPlate2); names instead.
- 12-24 Pin: `test_bolt190_cad_cam_fatigue_factor` reads this cam's record and solves, as its docstring asks. u 0.515 -> 0.504 at 1404.3 N. Threshold (factor >= 1.0) unchanged.
- 12-24 One bad solve thrown away: `shot fine`, run after `neck` in one process, got the neck's dry-fire loads (u 1.47). Solved again with its own loads: 0.505. `run_fe.py` now takes one load per process.

## Next steps
None for this task. CAD-RESYNC-LAST has to read both cams and PX2 again.
