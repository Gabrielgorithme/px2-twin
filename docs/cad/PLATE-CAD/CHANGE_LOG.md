# PLATE-CAD change log, 2026-12-26

Authority: Gabriel 12-26 on the closed pockets and longer lugs (`run2/lock/2_build.md`, "Bolt guide, settled"); the notch is margin by geometry (12-21).
Backup (before): `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-26_PLATE-CAD_run2.zip`.
Saved 16:32 by `edit.py` through `tools/cad_rehearse.py replay`, after a full run on copies in this PC's SolidWorks (lock 12-26: CAD edits run here). Raw: `edit.rehearsal.json`, `edit.replay.json`. Picture: `old_new.png`.

| File | Volume mm3, before -> after | Mass g | SHA-256 before -> after |
|---|---|---|---|
| SliderBody_SlotMaster | sketches only | - | d12f431fb0a28896 -> fb1e3b7dbe74eff0 |
| SliderBody_MidPlateV2 | 12688.291 -> 12641.654 | 35.65 -> 35.52 | 54200f03acb52af9 -> 3ff41b6cce14ecfc |
| MirrorSliderBody_MidPlateV2 (follows) | 12688.291 -> 12641.649 | 35.65 -> 35.52 | 6011308b6fbed3aa -> 54cc4519f132e82d |
| IgliCoating (follows; its relief slot shortened) | 1195.086 -> 1195.179 | 1.48 | e3873e6f7767f3e5 -> e30d3fd4c0378361 |
| BoltGuide | 3139.865 -> 3745.302 | 8.48 -> 10.11 | 8b99ae99e0e39c9c -> fa8402548bbbffcb |

## The crash at 16:35
- Three minutes after the save, SolidWorks crashed during a check: PX2 open **read-only** from his folder, overlaps being read in `Load`. Not on copies, and nothing was being saved.
- **No real file was damaged.** 213 files against the backup: only the five above differ, and each equals the hash the replay wrote down when it ended. Nothing was restored.
- After the restart the five parts were opened read-only again: same volumes, 0 errors. That overlap check was not run again.
- The crash left 129 `~$...` lock files of 6 bytes beside his CAD files (Components, Assemblies, Fasteners, Bearings). They hold no CAD. Left in place for the coordinator.

## Tree, before and after (parts edited)
- **MidPlateV2.** Changed: `Sketch18` -> `Sketch_LugPockets`, `Cut-Extrude12` -> `Cut-LugPockets`, `StowGroove`, `StowStep1`, `StowStep2` and their cuts' depths. Gone: `Fillet8` (it broke the old open pockets' edges).
  New: `Cut_PocketMouth` (0.55 deep, another depth), `Fillet_StowFront`, `Fillet_StowRear`, `Fillet_Step1Front`, `Fillet_Step2Front` (floor rounds). No cut only removes what another feature added.
- **BoltGuide.** Changed: `Sketch1` (one dimension), `Sketch_Lugs`, `Boss-Lugs`, `Sketch_LugReliefs`. New: `Boss-LugFront` (rounds seen from above, which the side view cannot draw), `Fillet_RearLug`.
- **IgliCoating:** `LinerRelief` redrawn. **SlotMaster:** `MidPocket`. Same features before and after in both.

## `sketch_quality` (sketches made or edited)
| Sketch | Fully defined | Editable | Agent standard | Odd values, with reason |
|---|---|---|---|---|
| MidPocket; StowGroove, StowStep1, StowStep2 | yes | yes | yes | - |
| Sketch_LugPockets | yes | yes | yes | FrontFloor_X 20.32: keeps the guide's slope |
| Sketch_PocketMouth; LinerRelief | yes | yes | yes | - |
| Sketch_Lugs | yes | yes | yes | Underside_Z 3.18 |
| Sketch_LugFront, Sketch_LugReliefs | yes | yes | yes | - |
| BoltGuide Sketch1 (Gabriel's own, one dimension changed) | yes | **no** | **no** | D4 1.98 without a reason, three default names |

## `edit_test` (on copies; every shape came back, 0 errors)
| Dimension | Tried | Volume change, mm3 |
|---|---|---|
| RearPocket_H | 2.15 -> 2.3 | -1.45 |
| Mouth_L | 1.2 -> 1.4 | -0.24 |
| Side_R (StowStep2) | 29.8 -> 29.6 | -1.38 |
| LugFront_L / Underside_Z / Relief_D (guide) | 8.5 / 3.1 / 1.4 | +1.70 / -82.9 / -1.52 |

## `patch_audit`, `inventory_diff`, `flat_mill_check`
- `patch_audit`: guide and liner none of mine; plate three "look" rows: `Cut_PocketMouth` (its own depth), `Fillet_Step1Front`, `Fillet_Step2Front` (rounds on two floors).
- `inventory_diff`: the old pockets' R0.9 reliefs, the old groove arcs and `Fillet8` are gone, as meant; fewer plane faces on guide and liner.
- `flat_mill_check`, axis z: plate 3 FAIL, the R2.0 floor rounds, cut in fine steps (MID-WEB README 3); guide 3 FAIL on `Boss-Extrude1` and `Fillet2`, not edited; liner 0; mirror a fourth, a sharp corner at y 47.9 that was there before.

## PX2, read-only after the save
0 errors after a rebuild in `Preload` and `Load`, 263 parts. The guide drops 0.008 mm to the new floors; nothing else moves. The guide overlaps nothing (`Preload`).

## Fitting it
1. **The bolt guide goes in before the second inner plate**, and only comes out with one inner plate off.
2. Pockets: 1.2 mm end mill (corners R0.6). Break their edges by 0.2.
3. Up-and-down play of the guide: 0.05 mm as drawn, keep it under 0.1. Check with a feeler gauge between lug and roof before closing.

Superseded later the same day: the guide's front lug (R4.0 rounds, 6.7 long) by `docs/cad/GUIDE-LUG/`. The fitting notes now live in `docs/mfg/MACHINING_NOTES.md` and the shopping list's "Assembly notes".
