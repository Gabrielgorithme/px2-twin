# MOUNT-TAKEUP: one straight take-up slot in the cable mount, 2026-12-25

Old against new: `old_new.png`. Edit script `tensioner_edit.py`, run by `apply.py` (stages part, assemblies).
Backup of the state before (hashes checked against it before any save): `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-25_DRYFIRE-PARTS-CAD_run2.zip`.
**Not saved in his CAD yet.** Everything below was done and measured on a copy (`scratch/mt/cad`), with PX2 opened on that copy in memory and closed unsaved. Fresh backup, equal to the 12-25 zip and to the disk: `PX2_backup_2026-12-25_MOUNT-TAKEUP_run2.zip`.

| Part | Before -> after | How |
|---|---|---|
| Tensioner | 26594.1 -> 28338.2 mm3; 74.7 -> 79.6 g; 14.0 mm high as before | `Sketch_KnobSlot` and `Sketch_Arm` corrected, no new feature |
| A. Handles, PX2 | the two knobs with their screw, washer and nut follow the slot's knob point by 0.016 mm | rebuilt only |

- **Slot (`Sketch_KnobSlot`):** the front end, its centre and the width (R5.05, 0.5 x 45 deg edges) stay. The front leg is drawn along the cable's pull, 42 deg from the bow's length, 3.5 mm between centres; the second leg is gone. Knob point 0.5 mm behind the front centre: 3.0 back, 0.5 forward.
- **Arm (`Sketch_Arm`):** its three round corners were centred on points converted from the old slot. They now stand on their own dimensions (`Nose_X/Z`, `Bend_X/Z`, `RearLeg_L`, `RearEnd_Z`), rounded by at most 0.02 mm, so the outline no longer follows the slot.
  Outside the slot the part is where it was within 0.029 mm, the meshes' own scatter (`compare_rest.py`).

## `sketch_quality` (sketches edited)
| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|
| Sketch_Arm | yes | 16 | 20 | 0 | 4 | 2 | yes | yes |
| Sketch_KnobSlot | yes | 6 | 6 | 0 | 0 | 0 | yes | yes |

## `edit_test` (on a copy; every shape came back, 0 errors)
| Dimension | Tried | Volume change, mm3 |
|---|---|---|
| Slot_L@Sketch_KnobSlot | 3.5 -> 3.0 | +101.4 |
| SlotFront_X@Sketch_KnobSlot | 57.35 -> 57.0 | 0 (the slot moves) |
| Slot_R@Sketch_KnobSlot | 5.05 -> 5.2 | -118.0 |
| RearLeg_L@Sketch_Arm | 5.0 -> 5.5 | +426.1 |

## `patch_audit` (features since 12-25)
| Feature | mm3 | Verdict |
|---|---|---|
| Cut_CornerPass | 74.5 | "look": the Ø16 cutter pass of DRYFIRE-PARTS-CAD, not this task's. None of mine |

`flat_mill_check`: the slot adds nothing; the 11 "round not along the tool axis" rows are the root rounds and body curves that were there before.

## Room at the slot's rear end (rehearsed on a copy in PX2, Load, mm)
Knob to the slider's outer plate 15.0, washer 12.0, nut to the arm plate 15.95. The drawn cable still follows the old knob and overlaps it, as before (CAD-RESYNC-MOUNT).
