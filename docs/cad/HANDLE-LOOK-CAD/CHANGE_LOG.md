# HANDLE-LOOK-CAD change log, 2026-12-29

Backup before the first edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-29_POSTS-SCREWS-CAD_run2.zip` (its PX2.SLDASM has the same SHA-256 as his before the edit).
Done on a copy first (`C:/PX2work/sw_jobs/HANDLE-LOOK-CAD/r1`), then on his files, one by one. 7 files changed, 1 new, 206 keep their SHA-256, `NutV2` among them (`data/cad_snapshots/2026-12-29_HANDLE-LOOK-CAD.json`).

**Compare the saved bow piece with the shape drawn again after the second look, not with the old STEP** (`docs/handles/look/HandleBowPiece_look.step`): `bow_target.py` draws it, `against.py` compares, `compare.json` holds the result.

## What changed, in the order saved
| File | Script | Volume mm3, old -> new | New or changed |
|---|---|---|---|
| HandleBowPiece (block that bolts the handle to the bow) | `bow_piece.py` | 16 159.3 -> 15 950.3 | table below |
| M6x18 (new, from M6x20) | - | | shank 20 -> 18 |
| HandleBoneLeft, HandleBoneRight (the grip's metal halves) | `others.py` | 33 846.7 -> 33 812.8; 40 618.8 -> 40 584.7 | `ArmTopOut_C` 1.0, `ArmTopIn_C` 0.5 |
| HandleLever (moves the key) | `others.py` | 919.7 -> 910.4 | `LeverFace_C` 0.5, `LeverLip_C` 0.5 |
| HandleKey (locks the handle) | `others.py` | 3 058.0 -> 3 056.6 | `KeyEnd_C` 0.3 |
| A. Handles | `handles_asm.py` | | M6x20-1 and -3 are now M6x18; `M6_L_Seat`, `M6_R_Seat` on the seats 0.85 deeper |
| PX2 | `px2_cams.py` | | cam mates, below |

## Bow piece, tree
| Feature | Size | Note |
|---|---|---|
| `Sketch_Ears` (his sketch, corrected) | `Root_R` 6 | the arm leaves the plate in a round |
| `Corner_C`, `Edge_C_Plate`, `Front_C_Ends` | 2.5, `Edge_C` 1.0, `Front_C` 0.5 | the plate; its top edge against the bow stays square, it carries |
| `Nose_C`, `Edge_C_Ears`, `Fillet_LowFoot` | 0.3, `Edge_C` 1.0, `LowFoot_R` 1.0 | `Edge_C` is one global size for plate and ears |
| `Plane_NoseSide`, `Sketch_FrontLow`, `Cut_FrontLow`, `Mirror_FrontLow` | `Front_C` 0.5 | low edge beside the nose |
| `Slot_C`, `MidRim_C`, `Pin_C` | 0.5, 0.6, 0.3 | |
| `Sketch_M6HeadOut`, `Cut_M6_HeadsOut`, `HeadFloor_R` | `HeadSink` 0.85, 0.5 | outer two screw heads |

Which sizes can be changed (tried on a copy): `HeadSink` 0.5 to 0.95, `Edge_C` 0.9 to 1.2, `Root_R` 5 to 7, `Corner_C` 2.0, `Slot_C` 0.4, `HeadFloor_R` 0.3 to 0.5. These stop with an error, and going back repairs it: `HeadSink` 1.0 and `Edge_C` 0.8 (`HeadFloor_R` then has no room, because the sunk head opens through the plate's side), `MidRim_C` 0.5.

## Intended differences from the drawn shape (accepted by the coordinator, 12-29)
Largest distance between the surfaces, mm (geometry, simulated). Everywhere else is within 0.02 on all five parts.
| Place | mm | Why |
|---|---|---|
| Middle screw's opening, `MidRim_C` | 0.30 | SolidWorks keeps the bevel's depth, the drawing kept its width: 0.6 wide at the top, narrower downwards |
| Slot's mouth, top edge and its two rounds, `Slot_C` | 0.94 | same reason; looked at from behind and above, it reads even, so 0.5 stays |
| Slot's mouth, low side, `Slot_C` | 0.36 | same; **no mill reaches it, it is filed** (8 a side) |
| Arm's foot, where the rounds meet (x 12, y 9.4, z 6) | 0.08 | the two programs blend three rounds differently |

Mine, same kind, told here for the auditor:
| Place | mm | Why |
|---|---|---|
| Nose's two upright front edges | 0.21 | square in the CAD, **filed 0.3**: as a chamfer it ran up through the ear |
| Nose's tip | 0.04 | end of the 0.3 bevel |
| Ends of the bevels on the halves | 0.71 | SolidWorks lets a bevel run out, the drawing ended it square. By the key's slot it stops at x -31.9 (drawing -32.55) |
| Ends of the bevels on the lever; its lip | 0.50; 0.35 | same |
| Key: ends of the bevels | 0.22 | the bevel runs the crown's whole end edge, x 20.4 to 30.8 (drawing 24 to 30.5) |

Not drawn: `HeadRim_C`, the 11.6 hole (dropped by the coordinator), `Hook_C` (optional in CAD.md, HandleMiddle is another change).

## PX2: the cams' angle in configuration Load
`Angle1` and `AngleRightCam` had two solutions 85.5 degrees apart. Now a plane hangs on the same limb face at the same angle (`Plane_CamLoadLeft`, `Plane_CamLoadRight`, dimension `Cam_A` 42.751, editable), and the cam's flat is parallel to it with the side fixed (`CamLoad_Left`, `CamLoad_Right`). Active in Load only. Preload's two angle mates are as they were.

**A slip, repaired.** The first save on his PX2 had the right cam 85.5 degrees off in Load: while the new planes were being built, the old mates flipped that cam, the script read its place then, and it checked only Preload before saving. PX2.SLDASM was put back from the backup (same SHA-256 as before the task), the script now reads the cams first and refuses to save unless both configurations are right, the copy was proven again, and his file was edited again and saved once. The wrong file is in `C:/PX2work/sw_jobs/HANDLE-LOOK-CAD/kept/`.

| Proof | Where | Result |
|---|---|---|
| 3 saves, reopening, 10 changes of configuration | copy | cams 0.0 mm, 0.0 deg; every other part within 0.00002 |
| Cam pushed 60, 85.5, 175, -110 deg, rebuilt | copy | Load: always back to 0.0. Preload (his old mates): back, but right cam after 175 deg stopped 0.06 mm / 0.28 deg off |
| Saved once, reopened | his file | both configurations: cams 0.0, every other part within 0.00001; 0 errors. The mark on A. Slider in Preload was there before |
| Lever and carriage as free as before | his old file against the copy | same constraint status counts (12 free parts), same movement in 8 pushes (`px2_drag.py`). **A mouse drag was not done:** from a script SolidWorks' drag moves nothing, before or after |
