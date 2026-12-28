# HANDLE-CAD-BODY change log, 2026-12-27

Authority: spec HANDLE-CAD-BODY (coordinator 12-27). Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-27_HANDLE-CAD-BODY_run2.zip`.
Changed: `Assemblies/A. Handles.SLDASM`, `Assemblies/PX2.SLDASM`, `Components/HandleLeft.SLDPRT`, `Components/HandleLinkLong.SLDPRT`, `Components/HandleMiddle.SLDPRT`, `Components/HandleRight.SLDPRT`, `Components/HandleStock.SLDPRT`. The other 200 part and assembly files have the same SHA-256. Hashes, volumes, mates: `data/cad_snapshots/2026-12-27_HANDLE-CAD-BODY.json`.
Run by `replay.py` (parts, then A. Handles, then PX2); read back by `px2_check.py`. Rehearsed twice on copies, the second time start to finish.

Volumes, mm3 (old -> new): HandleStock 63440 -> 15999; HandleLeft 62600 -> 15521; HandleRight 60571 -> 14623; HandleMiddle 34878 -> 18234.

## Trees: old features

`HandleStock` is the master of both halves; HandleRight is its mirror image. `X-HandleStock` sketches are the ones a derived part inherits.

**HandleStock** (43 entries before, 55 after)

| Old | What happened | Now |
|---|---|---|
| Sketch1 | redrawn in place, 21 mm shorter | Sketch_Outline |
| Boss-Extrude1 | stays | Boss_Half |
| Sketch16 | pinned where it was, for HandleSwivel only: goes with it | Sketch16 |
| Sketch8 | re-dimensioned, holes where they were | Sketch_RiserHoles |
| Cut-Extrude4 | stays | Cut_RiserHoles |
| Sketch12 | re-dimensioned, hole where it was | Sketch_FrontHole |
| Sketch13 | only the two cross holes that stay | Sketch_CrossHoles |
| Sketch18 | names only | Sketch_BowBore |
| Cut-Extrude6 | stays | Cut_BowBore |
| Sketch2, Cut-Extrude1, Sketch3, Sketch4, Sketch5, Axis1, Axis2, Sketch7, Cut-Loft1, Chamfer3, Chamfer5, Fillet1, Fillet2, Chamfer6, Fillet3, Fillet6, Chamfer10, VarFillet1, Fillet7, Sketch9, Fillet5, Plane1, Axis3, Plane2, Sketch11, Sketch10, Loft1, Fillet11, VarFillet2, Sketch17, Cut-Extrude5, Fillet12, VarFillet3, Chamfer11 | goes | |

New: Plane_Joint, Sketch_Nose, Cut_Nose, Sketch_Taper, Cut_Taper, Sketch_LeverRoom, Cut_LeverRoom, Fillet_RoomFloor, Sketch_RoundMark, Split_RoundMark, Fillet_TopRound, Fillet_NoseIn, Sketch_Rear0, Plane_Joint_1, Sketch_Rear1, Plane_Joint_2, Sketch_Rear2, Plane_Joint_3, Sketch_Rear3, Plane_Joint_4, Sketch_Rear4, Plane_Joint_5, Sketch_Rear5, Plane_Joint_6, Sketch_Rear6, Plane_Joint_6_6, Sketch_Rear6_6, Plane_Joint_7_2, Sketch_Rear7_2, Plane_Joint_7_8, Sketch_Rear7_8, Cut_RearFlow, Sketch_Roll0, Sketch_Roll1, Sketch_Roll2, Sketch_Roll3, Sketch_Roll4, Sketch_Roll5, Cut_Roll, Plane_PocketHigh, Plane_PocketLow, Sketch_Pocket, Cut_Pocket, Sketch_PocketLow, Cut_PocketLow, Fillet_PocketStep.

**HandleLeft** (14 entries before, 9 after)

| Old | What happened | Now |
|---|---|---|
| HandleStock | stays | HandleStock |
| Cut-Extrude1 | stays | Cut_FrontHole |
| Cut-Extrude2 | stays | Cut_FrontHead |
| Sketch2 | two of four points stay | Sketch_CrossTaps |
| Tap Drill for M4 Tap1 | stays | Tap_CrossM4 |
| CrankRelief140_A_Sketch | untouched | CrankRelief140_A_Sketch |
| CrankRelief140_A | untouched | CrankRelief140_A |
| Sk_TensionerCornerRelief | hung on the new top face, same place | Sk_TensionerCornerRelief |
| Cut_TensionerCornerRelief | stays | Cut_TensionerCornerRelief |
| Tap Drill for M4 Tap2, CrankRelief140_B_Sketch, CrankRelief140_B, CrankRelief140_DogBone_Sketch, CrankRelief140_DogBone | goes | |

New: none.

**HandleRight** (22 entries before, 16 after)

| Old | What happened | Now |
|---|---|---|
| HandleStock | stays | HandleStock |
| Sketch12 | stays | Sketch_FrontHole |
| Cut-Extrude1 | stays | Cut_FrontHole |
| Mirror1 | stays | Mirror_Half |
| Body-Delete/Keep 1 | stays | Body-Delete/Keep 1 |
| Sketch15 | two of four points stay | Sketch_CrossHoles |
| M4 Clearance Hole1 | stays | Hole_CrossM4 |
| Sketch17 | two of four points stay | Sketch_CrossHeads |
| Ø7.5 (7.5) Diameter Hole1 | stays | Hole_CrossHeads |
| CrankRelief140_A_Sketch | stays | CrankRelief140_A_Sketch |
| CrankRelief140_A | stays | CrankRelief140_A |
| Sk_TensionerCornerRelief | hung on the new top face, same place | Sk_TensionerCornerRelief |
| Cut_TensionerCornerRelief | stays | Cut_TensionerCornerRelief |
| Sketch13, Cut-Extrude2, Fillet1, Sketch19, M4 Clearance Hole2, Sketch24, Cut-Extrude3, CrankRelief140_B_Sketch, CrankRelief140_B | goes | |

New: Sketch_NutPocket, Cut_NutPocket, Fillet_NutPocket.

**HandleMiddle** (20 entries before, 17 after)

| Old | What happened | Now |
|---|---|---|
| HandleStock | stays | HandleStock |
| Sketch1 | redrawn in place with the tongue in it | Sketch_Outline |
| Boss-Extrude1 | 14.9 thick straight away, starts 3.1 in (was 21.1, then cut and mirrored) | Boss_Plate |
| Plane1 | stays | Plane1 |
| Sketch3 | stays | Sketch_Groove |
| Cut-Extrude2 | scope only | Cut_Groove |
| Fillet1 | stays | Fillet_Groove |
| Plane2 | stays | Plane2 |
| Sketch4 | re-dimensioned, holes where they were | Sketch_RiserHoles |
| Cut-Extrude3 | scope only | Cut_RiserHoles |
| Sketch6 | only the two cross holes that stay | Sketch_CrossHoles |
| Cut-Extrude4 | stays | Cut_CrossHoles |
| Sketch7 | re-dimensioned, hole where it was | Sketch_BowBore |
| Cut-Extrude5 | stays | Cut_BowBore |
| Body-Delete/Keep 1 | stays | Body-Delete/Keep 1 |
| Sketch2, Cut-Extrude1, Mirror1, Chamfer1, Chamfer2 | goes | |

New: Sketch_TongueSides, Cut_TongueSides.

## Sketches and patches (`sketch_quality`, `patch_audit`, on the saved files)

- `Cut_PocketLow` is listed as "look": it is the pocket's second depth (6.6 against 9.5 from the inside face), a separate pass of the cutter, not a correction. `Fillet_PocketStep` is the cutter's R1.5 in that step.
- Not editable: `CrankRelief140_A_Sketch` in both halves (old, untouched) and one sub-sketch the hole tool draws itself (Sketch3 left, Sketch16 right).
- Default names: ten radii of `Fillet_TopRound` (SolidWorks makes one per point).

**HandleStock: editable yes, agent standard NO.** 1 more sketch(es) short of the agent standard: Sketch16; 10 feature dimension(s) with a default name: D09@Fillet_TopRound, D08@Fillet_TopRound, D07@Fillet_TopRound, D06@Fillet_TopRound

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Outline | yes | 12 | 13 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Nose | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch16 | yes | 1 | 3 | 0 | 2 | 0 | 0 | yes | no |
| Sketch_RiserHoles | yes | 2 | 4 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_FrontHole | yes | 2 | 4 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_CrossHoles | yes | 2 | 5 | 0 | 3 | 0 | 0 | yes | yes |
| Sketch_BowBore | yes | 1 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Taper | yes | 5 | 5 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_LeverRoom | yes | 5 | 5 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_RoundMark | yes | 4 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Rear0 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear1 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear2 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear3 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear4 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear5 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear6 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear6_6 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear7_2 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Rear7_8 | yes | 4 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll0 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll1 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll2 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll3 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll4 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Roll5 | yes | 5 | 6 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Pocket | yes | 5 | 8 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_PocketLow | yes | 4 | 2 | 0 | 0 | 0 | 0 | yes | yes |

14 features, 0 sketched ones under 0.5 mm3 (None = not measured); 158 sketch dimensions.

**HandleStock: 14 features, 2 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|
| Cut_PocketLow | 817.98 | Cut_Pocket | Sketch_Pocket | its sketch repeats 3 of its 4 segments from this feature's sketch | look |
| Fillet_PocketStep | 0.71 | Cut_PocketLow | Sketch_Pocket | fillet or chamfer on an edge of a patch: goes with it | look |

**HandleLeft: editable NO, agent standard NO.** 2 of 4 sketches not editable; 1 odd feature value(s): D19@CrankRelief140_A=12.7212; 2 feature dimension(s) with a default name: D1@CrankRelief140_A, D19@CrankRelief140_A

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_CrossTaps | yes | 0 | 0 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch3 | yes | 5 | 2 | 1 | 0 | 0 | 0 | no | no |
| CrankRelief140_A_Sketch | yes | 8 | 15 | 13 | 0 | 4 | 15 | no | no |
| Sk_TensionerCornerRelief | yes | 3 | 2 | 0 | 1 | 0 | 0 | yes | yes |

6 features, 0 sketched ones under 0.5 mm3 (None = not measured); 19 sketch dimensions.

**HandleLeft: 6 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleRight: editable NO, agent standard NO.** 2 of 8 sketches not editable; 1 odd feature value(s): D19@CrankRelief140_A=20.2603; 1 more sketch(es) short of the agent standard: Sketch18; 2 feature dimension(s) with a default name: D1@CrankRelief140_A, D19@CrankRelief140_A

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_FrontHole | yes | 1 | 1 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_CrossHoles | yes | 0 | 0 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch16 | yes | 5 | 2 | 1 | 0 | 0 | 0 | no | no |
| Sketch_CrossHeads | yes | 0 | 0 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch18 | yes | 6 | 3 | 0 | 0 | 0 | 0 | yes | no |
| CrankRelief140_A_Sketch | yes | 8 | 14 | 13 | 0 | 2 | 14 | no | no |
| Sk_TensionerCornerRelief | yes | 3 | 2 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_NutPocket | yes | 7 | 3 | 0 | 0 | 0 | 0 | yes | yes |

10 features, 0 sketched ones under 0.5 mm3 (None = not measured); 25 sketch dimensions.

**HandleRight: 10 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

**HandleMiddle: editable yes, agent standard NO.** 1 feature dimension(s) with a default name: D1@Plane2

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Outline | yes | 15 | 17 | 0 | 2 | 0 | 0 | yes | yes |
| Sketch_TongueSides | yes | 8 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Groove | yes | 5 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_RiserHoles | yes | 4 | 5 | 0 | 2 | 0 | 0 | yes | yes |
| Sketch_CrossHoles | yes | 2 | 5 | 0 | 4 | 0 | 0 | yes | yes |
| Sketch_BowBore | yes | 1 | 3 | 0 | 1 | 0 | 0 | yes | yes |

9 features, 0 sketched ones under 0.5 mm3 (None = not measured); 38 sketch dimensions.

**HandleMiddle: 9 features, 0 of them only correct an earlier one.**

| Feature | mm3 | Corrects | Belongs in | Why | Sure |
|---|---|---|---|---|---|

## Edit tests (`edit_test`, on the rehearsal copies; every value came back)

| Part | Dimension | Old | Tried | Volume change, mm3 | Rebuilds | Errors |
|---|---|---|---|---|---|---|
| HandleStock | Body_H@Sketch_Outline | 26.0 | 27 | 1306.98 | **no** | Fillet_TopRound, Fillet_NoseIn |
| HandleStock | Tip_X@Sketch_Nose | 10.2 | 10.7 | 33.93 | yes |  |
| HandleStock | Floor_X@Plane_PocketHigh | 9.5 | 9.0 | -135.85 | yes |  |
| HandleStock | Flat_T@Sketch_Taper | 13.0 | 12.5 | 466.42 | **no** | Fillet_TopRound |
| HandleMiddle | Plate_T@Boss_Plate | 14.9 | 15.4 | 641.6 | yes |  |
| HandleMiddle | Hook_T@Sketch_Outline | 5.0 | 5.5 | 9.33 | yes |  |
| HandleMiddle | Low_Z@Sketch_Outline | 13.15 | 13.4 | 27.39 | yes |  |
| HandleStock | Body_H@Sketch_Outline | 26.0 | 26.2 | 139.28 | yes |  |
| HandleStock | Body_H@Sketch_Outline | 26.0 | 25.5 | 255.28 | **no** | Fillet_TopRound, Fillet_NoseIn |
| HandleStock | Body_H@Sketch_Outline | 26.0 | 25 | 0.0 | **no** | Sketch_Outline |
| HandleStock | Flat_T@Sketch_Taper | 13.0 | 13.2 | 42.1 | yes |  |
| HandleStock | Flat_T@Sketch_Taper | 13.0 | 12.8 | 553.39 | **no** | Fillet_TopRound |
| HandleStock | Rear_Y@Sketch_Outline | 50.0 | 50.5 | 95.86 | yes |  |
| HandleStock | Corner_L@Sketch_Outline | 13.0 | 13.5 | 553.89 | **no** | Fillet_TopRound, Fillet_NoseIn |
| HandleStock | Tip_Y@Sketch_Outline | 35.0 | 35.5 | 633.56 | **no** | Fillet_TopRound |
| HandleStock | Front_R@Sketch_Pocket | 51.2 | 50.5 | 67.4 | yes |  |
| HandleStock | Room_R@Sketch_LeverRoom | 8.0 | 8.5 | 2.17 | yes |  |

**The limit to know:** `Fillet_TopRound` (his R6.1 round along the arm, one variable fillet) only just fits. It fails when the blank's outline or thickness changes by about half a millimetre (Body_H, Flat_T thinner, Corner_L, Tip_Y); shortening `Hold_Y` did not help. After such a change, make it again with `stock4.py`'s steps. The old blank's `D2@Sketch1` failed the same way at 0.5 mm on its own variable fillets.
