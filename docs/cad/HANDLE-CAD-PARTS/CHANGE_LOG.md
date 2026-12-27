# HANDLE-CAD-PARTS change log, 2026-12-27

Authority: spec HANDLE-CAD-PARTS (coordinator 12-27). Backup (before): `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-27_HANDLE-CAD-PARTS_run2.zip`.
**New files only.** All 177 files of Components, Fasteners, Assemblies and Materials have the same SHA-256 before and after; hashes of the 18 new ones: `data/cad_snapshots/2026-12-27_HANDLE-CAD-PARTS.json`.
Each part is written by its own script here (`bone_right.py` and so on, with `common.py` and `grip_loft.py`). Shape against the solve: `compare.py` -> `compare.json`. Picture: `parts.png` (`picture.py`).
**HandleBoneRight, last edit:** `Sketch_KeySlots` Slot1Low_V 3.5 -> 3.55, Slot1_H 7.0 -> 7.1, Slot2Low_V 7.6 -> 7.55, Slot2_H 5.6 -> 5.7; saved, read back from disk, 0 errors, 35525.7 mm3. Its triangles in `compare.json`, `fit.json` and `parts.png`, and its rows below, are from just before this edit: the export of the final file crashed SolidWorks twice.

## Sketches (`sketch_quality`, on the saved files)

**HandleLayout: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Pivots | yes | 6 | 9 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Grip | yes | 5 | 11 | 0 | 0 | 2 | 0 | yes | yes |

0 features, 0 sketched ones under 0.5 mm3 (None = not measured); 20 sketch dimensions.

**HandleLinkShort: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Link | yes | 6 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_SetScrews | yes | 9 | 3 | 0 | 0 | 0 | 0 | yes | yes |

3 features, 0 sketched ones under 0.5 mm3 (None = not measured); 8 sketch dimensions.

**HandleLinkLong: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Link | yes | 22 | 18 | 0 | 2 | 0 | 0 | yes | yes |
| Sketch_SetScrewBow | yes | 5 | 2 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_SetScrewHandle | yes | 5 | 3 | 0 | 0 | 1 | 0 | yes | yes |

5 features, 0 sketched ones under 0.5 mm3 (None = not measured); 23 sketch dimensions.

**HandleKey: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Rod | yes | 23 | 17 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_FirstBar | yes | 8 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_SecondBar | yes | 8 | 5 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Wedge | yes | 10 | 8 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_CrankSlot | yes | 4 | 3 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Crown | yes | 7 | 8 | 0 | 0 | 1 | 0 | yes | yes |

8 features, 0 sketched ones under 0.5 mm3 (None = not measured); 46 sketch dimensions.

**HandleLever: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Arm | yes | 20 | 18 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Lip | yes | 6 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_GutterSide | yes | 5 | 5 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_GutterCorner | yes | 5 | 4 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_GutterDown | yes | 4 | 4 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Groove1 | yes | 5 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Groove2 | yes | 5 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Groove3 | yes | 5 | 4 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Groove4 | yes | 5 | 4 | 0 | 0 | 1 | 0 | yes | yes |

10 features, 0 sketched ones under 0.5 mm3 (None = not measured); 50 sketch dimensions.

**HandleBowPiece: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Plate | yes | 8 | 8 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_PlateCorner | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_BowStep | yes | 8 | 11 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Pivots | yes | 0 | 4 | 0 | 3 | 0 | 0 | yes | yes |
| Sketch_Ears | yes | 10 | 11 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_SeatBlock | yes | 4 | 5 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Pocket | yes | 7 | 8 | 0 | 1 | 1 | 0 | yes | yes |
| Sketch_M6 | yes | 3 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_M6Head | yes | 3 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Pins | yes | 2 | 1 | 0 | 0 | 0 | 0 | yes | yes |

14 features, 0 sketched ones under 0.5 mm3 (None = not measured); 60 sketch dimensions.

**HandleSpacer: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Spacer | yes | 2 | 2 | 0 | 0 | 0 | 0 | yes | yes |

1 features, 0 sketched ones under 0.5 mm3 (None = not measured); 2 sketch dimensions.

**HandlePinShort: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Pin | yes | 1 | 1 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Flat | yes | 4 | 4 | 0 | 0 | 1 | 0 | yes | yes |

2 features, 0 sketched ones under 0.5 mm3 (None = not measured); 5 sketch dimensions.

**HandlePinLong: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Pin | yes | 1 | 1 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Flat | yes | 4 | 4 | 0 | 0 | 1 | 0 | yes | yes |

3 features, 0 sketched ones under 0.5 mm3 (None = not measured); 5 sketch dimensions.

**HandleSpring: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Profile | yes | 5 | 2 | 0 | 0 | 0 | 0 | yes | yes |

1 features, 0 sketched ones under 0.5 mm3 (None = not measured); 2 sketch dimensions.

**HandleWoodMiddle: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Places | yes | 2 | 16 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Outline | yes | 25 | 26 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_SpringRoom | yes | 4 | 3 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Holes | yes | 4 | 9 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Windows | yes | 8 | 8 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_ToeWindow | yes | 4 | 6 | 0 | 0 | 1 | 0 | yes | yes |

8 features, 0 sketched ones under 0.5 mm3 (None = not measured); 68 sketch dimensions.

**HandleBoneRight: editable yes, agent standard yes.** 

| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Up20 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up15 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up10 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Up5 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down0 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down5 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down12 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down25 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down40 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down55 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down70 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down85 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down100 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down113 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down124 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Down132 | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Butt | yes | 4 | 5 | 0 | 1 | 0 | 0 | yes | yes |
| Sketch_Inside | yes | 4 | 4 | 0 | 0 | 2 | 0 | yes | yes |
| Sketch_Places | yes | 2 | 17 | 0 | 3 | 0 | 0 | yes | yes |
| Sketch_Neck | yes | 12 | 14 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Top | yes | 10 | 11 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_BackField | yes | 7 | 7 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_FrontField | yes | 6 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_KeySlots | yes | 8 | 8 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Pins | yes | 3 | 2 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_Screws | yes | 3 | 6 | 0 | 0 | 0 | 0 | yes | yes |
| Sketch_BackDeep | yes | 8 | 8 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_FrontDeep | yes | 8 | 9 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_PlatePocket | yes | 9 | 13 | 0 | 1 | 1 | 0 | yes | yes |
| Sketch_PlateCorner | yes | 6 | 6 | 0 | 0 | 1 | 0 | yes | yes |
| Sketch_Hollows | yes | 12 | 16 | 0 | 0 | 0 | 0 | yes | yes |

24 features, 0 sketched ones under 0.5 mm3 (None = not measured); 228 sketch dimensions.

## Dimensions changed and put back (`edit_test`, nothing saved)

| Part | Dimension | Tried | Volume change, mm3 | Errors | Came back |
|---|---|---|---|---|---|
| HandleBowPiece | PinA0_X@Sketch_Pivots | 19.6 -> 19.8 | -0.45 | 0 | yes |
| HandleBowPiece | SeatToPin@Sketch_Pocket | 6.7 -> 6.9 | -12.11 | 0 | yes |
| HandleBowPiece | Foot_R@Fillet_EarFoot | 3.0 -> 2.5 | -27.79 | 0 | yes |
| HandleBowPiece | Plate_T@Sketch_Plate | 12.0 -> 12.5 | 190.13 | 0 | yes |
| HandleLinkShort | Pins_L@Sketch_Link | 20.2 -> 20.6 | 43.06 | 0 | yes |
| HandleLinkShort | BowEnd_R@Sketch_Link | 6.7 -> 6.6 | -31.89 | 0 | yes |
| HandleLinkLong | Pins_L@Sketch_Link | 32.5 -> 33 | 41.39 | 0 | yes |
| HandleLinkLong | DownWedge_A@Sketch_Link | 4.0 -> 5 | 2.08 | 0 | yes |
| HandleLinkLong | Outer_R@Fillet_EdgeOuter | 2.0 -> 1.5 | 49.17 | 0 | yes |
| HandleKey | Crown_X@Plane_Crown | 24.0 -> 24.2 | 0.34 | 0 | yes |
| HandleKey | NoseStock_Z@Sketch_Rod | 13.25 -> 13.4 | 1.2 | 0 | yes |
| HandleKey | Foot_R@Fillet_FirstBarFoot | 0.75 -> 0.9 | 0.56 | 0 | yes |
| HandleKey | Slot_X@Sketch_CrankSlot | 44.3 -> 44 | 0.0 | 0 | yes |
| HandleLever | Pad_H@Sketch_Arm | 10.5 -> 11 | 12.29 | 0 | yes |
| HandleLever | Crank_L@Sketch_Arm | 8.45 -> 8.6 | 4.03 | 0 | yes |
| HandleLever | Ball_R | 5.0 -> 4.8 | 5.33 | 0 | yes |
| HandleWoodMiddle | Travel@Sketch_Places | 5.4 -> 5.8 | -10.29 | 0 | yes |
| HandleWoodMiddle | SpacerHole_D@Sketch_Holes | 10.3 -> 10.5 | -81.35 | 0 | yes |
| HandleWoodMiddle | Half_T@Boss_Wood | 4.15 -> 4.3 | 586.7 | 0 | yes |
| HandleWoodMiddle | Key_A@Sketch_Places | 6.0 -> 6.5 | 65.4 | 0 | yes |
| HandleBoneRight | Slot2_L@Sketch_KeySlots | 17.6 -> 18 | -11.36 | 0 | yes |
| HandleBoneRight | PlateEdge_D@Sketch_PlatePocket | 2.2 -> 2.4 | 24.44 | 0 | yes |
| HandleBoneRight | Deep_T@Cut_BackDeep | 3.0 -> 3.2 | -172.93 | 0 | yes |
| HandleBoneRight | Screw_D@Sketch_Screws | 4.2 -> 5 | -121.39 | 0 | yes |
| HandleBoneRight | Plate_T@Boss_Neck | 5.0 -> 5.2 | 29.06 | Fillet_SlotEdges swFeatureErrorFilletNoEdge | yes |

## `patch_audit` and `flat_mill_check`

| Part | Features | Rows | Milling, best axis: fails |
|---|---|---|---|
| HandleBowPiece | 14 | none | y: 12 |
| HandleLinkShort | 3 | none | x: 0 |
| HandleLinkLong | 5 | none | y: 0 |
| HandleKey | 8 | Boss_SecondBar (look) | y: 4 |
| HandleLever | 10 | none | x: 4 |
| HandleWoodMiddle | 8 | none | wood, not checked |
| HandleBoneRight | 24 | Cut_BackDeep (look); Cut_FrontDeep (look); Fillet_DeepCorners (look) | y: 1 |

- **No row says "yes"** (a patch). "look" rows: the key's second bar stands on the rod and shares four of its edges; the bone's two deeper fields share the walnut's border with the fields they sit in, at another depth: separate cuts of the cutter.
- **Milling fails, all planned in `docs/handles/fold/grip_a/DESIGN.md` part 5:** bow piece R3 and R1.5 rounds (ball mill, 3 set-ups), key corners where the bars stand on the rod (2 set-ups), lever's gutters (ball mill), bone R0.75 at the floor of the side plates' pocket (cutter with that corner).
- **HandleBoneRight, Plate_T:** thickening the plate alone gives one warning (a slot-edge round loses an edge), because `Outside_Y` (plane, 9.2) must move with it. Change the two together.
- **Lofted dimensions of the bone** (LobeB_R, Front_X of a section) come back to 0.003 mm3 in 35565, not to the last digit, so the test calls them "no": rounding in the lofted surface.
