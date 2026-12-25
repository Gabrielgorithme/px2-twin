# MOUNT-TAKEUP: a plain hole for the knob in the cable mount, and knob sizes, 2026-12-25

**Not saved in his CAD: waits for Gabriel's yes and the coordinator's go.** Everything below was done, saved and measured on a copy of the whole CAD (`scratch/mt/cad`, unpacked from the backup).
Old against new: `old_new.png`. Edit: `apply.py` (stages before, parts, assemblies) with `hole_edit.py` and `free_arm` of `tensioner_edit.py`; the rest of `tensioner_edit.py` and `Tensioner_drawn.step` are the dropped straight slot, kept because the solves of README 9 used it.
Backup: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-25_MOUNT-TAKEUP_run2.zip`, all 234 files equal to his CAD at 23:01; `apply.py` checks each file against it again before editing.

| Part | Before -> after | How |
|---|---|---|
| Tensioner | 26594.1 -> 29050.2 mm3; 74.7 -> 81.6 g; same height and outline | `Sketch_KnobSlot` and `Sketch_Arm` corrected, no new feature |
| CableKnob | Default (groove floor Ø15.0) unchanged; six more configurations, `Floor_15.4` to `Floor_17.4` | `Knob_R` and `Foot_R` per configuration, no new feature |
| A. Handles, PX2 | the two knobs with their screw, washer and nut move 0.009 mm to the hole's centre | rebuilt only |

- **Hole:** Ø10.1 at X 57.0, Z 38.55, on his own knob point, so the mate in A. Handles keeps its reference. `Chamfer_Slot` (0.5 x 45 deg) was reapplied to the hole's two edges.
- **Arm:** its three round corners stood on points converted from the old slot; they now have their own dimensions, rounded by at most 0.02 mm. Away from the slot the shape is where it was within 0.029 mm, the meshes' own scatter (`compare_rest.py`).
- **Places** (`places_rehearsal.json`, 263 parts, Load then Preload): everything but the knob group within 0.0008 mm. 0 rebuild errors.
- **The saved part is the solved part:** STEP of the saved copy against `Tensioner_hole.step`: 0.000 mm.

## Knob sizes (volume, mm3)
| Floor Ø | 15.0 | 15.4 | 15.8 | 16.2 | 16.6 | 17.0 | 17.4 |
|---|---|---|---|---|---|---|---|
| Outside / foot Ø | 18.0 / 16.0 | 18.4 / 16.4 | 18.8 / 16.8 | 19.2 / 17.2 | 19.6 / 17.6 | 20.0 / 18.0 | 20.4 / 18.4 |
| Volume | 641.2 | 693.0 | 746.1 | 800.5 | 856.1 | 912.9 | 971.1 |

## `sketch_quality` (sketches edited)
| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|
| Sketch_Arm | yes | 16 | 20 | 0 | 4 | 2 | yes | yes |
| Sketch_KnobSlot | yes | 1 | 3 | 0 | 0 | 0 | yes | yes |
| Sketch_Knob (CableKnob) | yes | 6 | 5 | 0 | 0 | 1 | yes | yes |

## `edit_test` (every shape came back, 0 errors)
| Dimension | Tried | Volume change, mm3 |
|---|---|---|
| Hole_D@Sketch_KnobSlot | 10.1 -> 10.3 | -64.3 |
| Hole_X@Sketch_KnobSlot | 57.0 -> 56.5 | 0 (the hole moves) |
| Hole_Z@Sketch_KnobSlot | 38.55 -> 38.3 | 0 (the hole moves) |
| RearLeg_L@Sketch_Arm | 5.0 -> 5.5 | +426.1 |
| Knob_R@Sketch_Knob | 9.0 -> 9.2 | +41.9 |
| Foot_R@Sketch_Knob | 8.0 -> 8.2 | +8.1 |

## `patch_audit` (features since 12-25)
| Feature | mm3 | Verdict |
|---|---|---|
| Tensioner Cut_CornerPass | 74.5 | "look": the Ø16 cutter pass of DRYFIRE-PARTS-CAD, not this task's. None of mine |
| CableKnob | - | none |

`flat_mill_check`, tool along Y: the hole adds nothing; the 11 "round not along the tool axis" rows are the root rounds and body curves that were there before.
