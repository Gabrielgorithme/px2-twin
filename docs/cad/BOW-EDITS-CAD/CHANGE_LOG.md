# BOW-EDITS-CAD change log, 2026-12-28

Backup, made before the first edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-28_BOW-EDITS-CAD_run2.zip`.
Rehearsed on a copy (`C:/PX2work/sw_jobs/BOW-EDITS-CAD/copy`), then run on his files by `batch.py` + `run_edit.py`: open, edit, read back, 0 errors, save, close, next.
One line per script, with every dimension and mate before and after: `real_runs.jsonl`. Hashes: `data/cad_snapshots/2026-12-28_BOW-EDITS-CAD.json`.

23 existing files changed, 2 new, 6 moved to `PX2/_archive/BOW-EDITS-CAD_2026-12-28/` (hash checked), the other 236 keep their SHA-256, `NutV2` and the cams among them.

## In the order they were saved

| Change | Script | Files | Volume mm3, old -> new | Tree and visible edges, old -> new |
|---|---|---|---|---|
| Limb clamp in one piece | `limbclamp_edit.py` | LimbClamp, MirrorLimbClamp, SDSliderTest/MirrorLimbClamp1 | 4578.0 -> 5639.7 | the two arms are joined by an end wall; cap seat, its 2 screw holes and the 2 bolt holes gone; blind axle hole (his R0.5 floor kept) in a nose with R7 corners and R5 into the wall; pocket's 4 mouths opened (`Sketch_Opening_*`); 2.0 drift hole; outer edges 0.5 |
| Cam axle | `axle_edit.py` | 6X25, Mirror6X25 | 730.5 -> 733.3 | drawn 26.1 -> 26.2; cut to 26.3 to 26.4 (note on the dimension) |
| Caps, spacers, screws out | `tips_asm_edit.py` | A. Cam, MirrorA. Cam | | 42 parts out, clamps mated on the axle; MirrorA. Cam's lower clamp was 0.23 off, now on its axle |
| Lever magnet | `midplate_edit.py` | SliderBody_MidPlateV2, mirror | 12631.1 -> 12625.5 | strip pocket out of `Sketch_LugPockets`; one slot per plate for the bought block magnet (`Cut-MagnetSlot`) |
| Hole edge | `outplate_edge_edit.py` | SliderBody_OutPlateV2, mirror | 7881.62 -> 7881.43 | R0.3 on the outer face at the lever pivot's hole |
| | `slider_asm_edit.py` | A. Slider; new `Magnet 10x3x2 N52` | | block magnet in, MagnetStrip out, round magnet 0.05 higher |
| Safety bolt | `../BODY-PINS/safety_edit.py` | SafetyBolt | 310.6 -> 305.7 | a 0.8 slot in each end |
| Lever arms | `arms_r2_edit.py` (with `../BODY-PINS/pivot_arms_edit.py`) | PlateArm, PlateArm_ M | 15459.1 -> 15589.5; 15265.0 -> 15395.3 | hub R5.0 -> R5.7; pivot hole blind, 1 mm of metal left outside, R0.3 at its mouth; R2 kept where the hub meets the arm |
| Lever pivot | `../BODY-PINS/pivot_asm_edit.py` | A. Arm; new `3x31.4 Dowel` | 222.0 (new) | the 33 pin replaced by a 31.4 one, centred between the arms |
| Carriage pins | `../BODY-PINS/carriage_pins_edit.py` | 3x33 Dowel, 5x33 Dowel, A. Slider | 280.1 -> 314.6; 784.1 -> 877.2 | head on the left, clip groove on the right; two loose 4 mm spacers out |
| Lever clear of the trigger | `midarm_touch_edit.py` | PlateMidarmV2, _M | 7774.4 -> 7570.5; 7572.3 -> 7368.4 | front of the trigger pocket drawn again (`TriggerPocketSketch`), foot round R1.0 |
| | `trigger_tip_edit.py` | TriggerLeft, TriggerRight | 3394.8 -> 3346.9; 3284.1 -> 3236.2 | lower tip redrawn R2.0 higher up, straight line to the front arc; lower M3 screw 0.25 back; front round made again |
| | `trigger_free_edit.py` | TriggerLeft | same | the back arc gets its own place, so the tip's radius and place can be changed; nothing moved |
| Opening in place | `settle.py` | A. Slider, PX2 | | rebuilt and saved once: the new magnet stood at a stale place until the first rebuild |

Moved to the archive: MagnetStrip, MirrorExtLimbClamp, MirrorLimbClampSpacer, MirrorM3x8 Countersunk, MirrorM4 Nut, MirrorM4 Washer.
Left in place, out of the bow: ExtLimbClamp and LimbClampSpacer. `SDSliderTest/SliderPlatesAssembly.SLDASM`, his old test assembly, still opens them.

## What the scripts got wrong, found on the copy and corrected before his files
- `pivot_arms_edit.py`: the blind hole was cut from the wrong face; it is now made blind from the inner face, no plug feature.
- `slider_asm_edit.py`: the magnet seemed 130 mm away and clashing. PX2 had been opened without a rebuild; its real place is (-10.59, 0, 3.5).
- `trigger_tip_edit.py`: the tip was fully defined but could not be changed. Found by `edit_test` after the save, corrected with `trigger_free_edit.py`.
