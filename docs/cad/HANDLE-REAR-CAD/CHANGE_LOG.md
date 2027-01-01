# HANDLE-REAR-CAD change log, 2027-01-01

Backup before the first edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2027-01-01_TENS-TIP-CONFIG_run2.zip` (opened and tested; every file equal to his before the edit).
Rehearsed on copies (`C:/PX2work/sw_jobs/HANDLE-REAR-CAD/r1`), then run once on his files. 262 files compared with the backup: 8 changed, 2 new, the rest identical, `NutV2` and both upper woods among them (`data/cad_snapshots/2027-01-01_HANDLE-REAR-CAD.json`). Simulated geometry, mm.

## What changed, in the order saved
| File | Script | Volume mm3, old -> new | What |
|---|---|---|---|
| HandleBowPiece | `bow_piece.py` | 15 950.33 -> 16 295.14 | ends redrawn, R2 corner |
| HandleBoneLeft, HandleBoneRight (grip's metal halves) | `bone.py` | 33 812.8 -> 34 440.4; 40 584.7 -> 41 271.8 | carried up at the rear, strip's pockets |
| HandleWoodLeft, HandleWoodRight (side woods) | `woods.py` | 5 532.2 -> 5 579.3; 6 335.0 -> 6 382.3 | tip goes on to the metal |
| HandleSeal (new, printed strip) | `seal_all.py` | 358.0 in the bow, 359.4 to print | one piece, two configurations |
| A. Handles | `handles_asm.py` | | strip in, mates `Strip_PegInHole`, `Strip_OnLevelTop`, `Strip_Straight`; fully held |
| PX2 | `px2_asm.py` | | strip's colour in the display states "Colorful" and "Materials"; no part moved |
| SDSliderTest/MirrorLimbClamp1 | table in the handoff | unchanged | material set again, so it has the others' colour |
| SDSliderTest/STL/HandleSeal.stl (new) | `seal_stl.py` | 359.1 | print file, free shape |

## Trees
- **Bow piece, out:** `Corner_C`, `Front_C_Ends`. **In:** `Plane_EndBack`, `Sketch_EndFace`, `Sketch_EndBack`, `Boss_Ends`, `Mirror_Ends`. **Made again:** `Edge_C_Plate`, `Slot_C` (no low side), `Mirror_FrontLow`, `Fillet_LowFoot` (R1 -> R2). `Boss_Plate` is narrower: the middle only.
- **Grip halves, corrected:** the plate's pocket, the top, the key's first slot. **In:** `Cut_MiddleRoom`, `Cut_KeySlotUp`, `Cut_PegsRear`, `Cut_PegsFront`, `Drill_PegHole`; left only `LeverRimLow_C`, `LeverRimCorner_C`, `LeverRimSide_C`, `LeverFront_C`. Their fillets made again.
- **Side woods:** existing sketches corrected, no new feature.
- **Strip:** 27 features, 31 sketches; the squeeze is one named size (`Squeeze`, 0 or 0.1).

## Where the saved shape differs from the target (`compare.json`, both ways)
| Part | Place | mm | Why |
|---|---|---|---|
| Bow piece | low corner | up to 0.84 | the R2, asked for after the target |
| Bow piece | slot's low mouth; arm's foot blend; outer screws' pocket floor; rim bevel | 0.28; 0.43; 0.21; 0.15 | square there as specified; the two programs blend rounds and bevels differently |
| Grip halves | hand-drilled peg holes | 2.5 and 2.8 | not in the target |
| Left half | wood joint's bevel and its corner | 0.7 and 0.9 | one small spot under the wood |
| Grip halves | front corner; seam's corners | 0.4; 0.2 to 0.4 | cutter's corner rounds |
| Side woods | corner at the metal | 0.37 and 0.57 | R1.1 of the cutter |
| Everywhere else | | 0.05 metal, 0.1 wood, **except** small areas up to 0.22 on the halves | |

## Not accepted, kept as a record
The redrawn upper woods: `cheek.py`; copies in `C:/PX2work/sw_jobs/HANDLE-REAR-CAD/cheeks_not_accepted/`. Not in his files.

## Which sizes can be changed (tried on copies)
Yes: `LowFoot_R` 1.8, `Foot_R` 2.8, `TopStart_Y` 19.2, `LowRound_Z` 2.5; halves `PlateEdge_D`, `Under_Edge`, `Hole_D`; woods `PlateEdge_D`.
**No: on the bow piece, `Plate_T`, `PlateTop_Z`, `Half_W`, `Half_W_Back`, `Out_Y`, `Out_Y_Back`** and their copies in the end outlines: +/-0.1 gives errors, and the part before this task took them (audit, 1 January). Fix written, not run: `bow_tie.py`. Open, see the handoff.
