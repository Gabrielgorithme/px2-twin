# HANDLE-SKIN-CAD change log, 2027-01-01

Backup before the first edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2027-01-01_HANDLE-SKIN-CAD_run2.zip` (tested; every file equal to his before the edit).
Rehearsed on copies (`C:/PX2work/sw_jobs/HANDLE-SKIN-CAD/r1`), then the same scripts once on his files (`all_parts.py`). 264 files compared with the backup: 6 changed, none new, `NutV2` identical (`data/cad_snapshots/2027-01-01_HANDLE-SKIN-CAD.json`). `A. Handles` and `PX2` rebuilt, read and closed, not saved. Simulated geometry, mm.

| File, order saved | Script | Volume mm3, old -> new | SHA-256, old -> new |
|---|---|---|---|
| HandleCheekLeft | `cheek.py` | 1 802.64 -> 1 826.49 | ac741ffa -> a561f38a |
| HandleCheekRight | `cheek.py` | 1 832.94 -> 1 826.62 | 060bbab6 -> 0ebddca4 |
| HandleStock (the metal strip) | `stock.py` | 16 146.81 -> 16 094.28 | 7990df1b -> c185d774 |
| HandleLeft, HandleRight (rebuilt only) | `sides.py` | 15 668.90 -> 15 616.37; 14 767.64 -> 14 715.00 | 703f15c1 -> c52718f8; fb6bd3f0 -> ae7ef663 |
| HandleBowPiece | `bow_piece.py` | 16 295.14 -> 16 306.04 | 0957e954 -> 598c85de |

## Trees
- **Upper woods, out:** `Cut_Flow`, its level sketches and planes. **Changed:** `Cheek_T` 6.4 on both; `Rear_X@Sketch_Step` (the step stops 1.0 in front of the origin). **In:** `Plane_StepRear`, `Sketch_StepRear`, `Cut_StepRear` (rear part of the step, corner `Cove_R` 2.7; three equations follow the front step), `Skin_Tool`, `Cut_Skin`.
- **HandleStock, out:** `Cut_RearFlow`, its ten sketches, four `Plane_Joint_*` nothing else used. **In:** `Skin_Tool`, `Cut_Skin` (same place in the tree), `Plane_StepRound`, `Sketch_StepRound`, `Round_StepEdge` (R2.7, hidden under the wood).
- **Bow piece, redrawn:** `Sketch_EndFace`, `Sketch_EndBack` (`Half_W` 23.55, no `LowRound`, `Low_Z` 18.0), `Boss_Ends` as its own body. **In:** `Skin_Tool`, `Cut_Skin`, `Join_Ends`. **Made again, same sizes:** `Mirror_Ends`, `Edge_C_Plate` 1.0, `Fillet_LowFoot` R2.0.

## How the skin is held, and how to change it
Way A of `docs/handles/skin/CAD.md`: the skin is a fixed body, `Skin_Tool`, subtracted by `Cut_Skin`. No link to a file. A sheet or lines drawn in SolidWorks were not needed: A is exact.
**Not editable by a size: the skin itself.** Everything round it is (outline, step, pocket, holes, rounds).
To change the skin:
1. Edit the heights in `docs/handles/skin/master.json`.
2. `cad.py HandleStock OUT`, then the same for `HandleCheekLeft`, `HandleCheekRight`, `HandleBowPiece` (writes `docs/handles/skin/cad/Tool_<part>.step`).
3. In each part: back up, roll back to `Skin_Tool`, delete it with `Cut_Skin`, run `bring_tool` and `combine` of `lib.py` again with the new file, roll forward. Edges that `Edge_C_Plate`, `Fillet_LowFoot` and `Round_StepEdge` name may have to be picked again. Not tried.

## Where the saved shape differs from the target (`compare.json`, both ways)
| Part | Place | mm | Why |
|---|---|---|---|
| Upper woods | everywhere | 0.044 or less | |
| Metal strip, drawn to target | everywhere | 0.035 or less | |
| Metal strip, target to drawn | two hidden faces of the target file | up to 1.17 | they have no thickness: a sharp corner left drawn over its round. Same volume on both sides |
| Bow piece, the skin | all but 11 of 2 280 spots | 0.05 or less; the 11: 0.12 at most | the 11 lie along the bevel's edge |
| Bow piece, bevel 1.0 | along the rim | up to 0.15 | SolidWorks and the target's program lay the same bevel differently (0.15 there before this task too) |
| Bow piece, foot round R2 | rear end, by the ear | up to 0.45 (target to drawn 0.53) | same: the two programs end the round differently |

In all 2.5 % of the bow piece's spots are over 0.05, 4.6 % counted from the target. One target face of 4.0 mm2 could not be measured.

## Sizes of the bow piece after this
- `Plate_T`, `PlateTop_Z` +/-0.1 and `Half_W@Boss_Plate` +0.1: 0 errors.
- **`Half_W@Boss_Plate` -0.1 (to 9.1) breaks `Fillet_LowFoot`**; 9.15 works. This is the one that no longer can.
- `Half_W@Sketch_EndFace` (23.55) belongs to the skin: +0.1 breaks the bevel.
- The equation on `Low_Z@Sketch_EndBack` is gone, as planned; the other eight stay.

## SolidWorks traps
- `ActivateDoc3` on a copy open without a window crashed it (17:09; only copies were open). Parts are opened by `OpenDoc6` in a window, scripts with `fast=False`.
- A STEP with a product tree opens as an assembly: write one bare solid. Import with 3D Interconnect off leaves no link.
- Combine "add" wants no main body given.
- The bevel refused a sliver where the flat side and the soft turn only touch: the bow piece's tool carries a 2 mm strip of the flat side.
- Zebra stripes (command 365) work in a part, not in an assembly, and show only after the script has returned. `together.py` puts the three parts in one temporary part. At the finest display quality small jags stay in the stripes: they come from the display's triangles (`card.py`, last row, shows the exact surface).

## Pictures
`docs/cards/HANDLE-SKIN-CAD_before_after.png`: `picture_sw.py`, `together.py`, `stripes_sw.py`, `card.py`. "Before" is the backup, unpacked in `sw_jobs`.
