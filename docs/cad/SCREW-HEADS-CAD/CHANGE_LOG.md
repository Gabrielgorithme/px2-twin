# SCREW-HEADS-CAD change log, 2027-01-01

Backup before the first edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2027-01-01_SCREW-HEADS-CAD_run2.zip` (tested; all 264 files equal to his before the edit).
Rehearsed twice on copies (`C:/PX2work/sw_jobs/SCREW-HEADS-CAD/r1`, `r2`), then once on his files: `run_his_parts.py`, `run_his_asm.py`, `px2_save.py`. 264 files compared with the backup: 12 changed, 3 new, `NutV2` identical (`data/cad_snapshots/2027-01-01_SCREW-HEADS-CAD.json`). Simulated geometry, mm.

| File | What changed | Volume mm3, old -> new | SHA-256, old -> new |
|---|---|---|---|
| FrontLimbHolder | `Plate_T` 6 -> 7; the two screw holes 4.1 -> 3.2 (`Screw_D`, `Screw2_D` in `Sketch2`); in: `Sketch_Csk`, `Cut-Csk` (`Csk_D` 6.4, 90 degrees) | 2 816.041 -> 3 580.161 | ff7ecc74 -> bbe33f6d |
| RearLimbHolder | `Height` 6 -> 7 (11.35 thick in all); recess `Head_Deep` 1 -> 2.8, `Head_D` 7.5 -> 7.7; its note rewritten | 12 874.436 -> 14 947.205 | 79eeb035 -> 3ddbba1d |
| RiserStock | front holes `FrontTap_D` 3.3 -> 2.5 in `Sketch9` | 34 554.557 -> 34 598.288 | 65718cd5 -> 070db1fb |
| RiserLeft, RiserRight | rebuilt only | 34 554.557 -> 34 598.288; 34 554.817 -> 34 598.548 | 11f65aeb -> 3e2bad7f; 829129d0 -> 3c5bc850 |
| LimbCushion | new configuration `Fitted` (`Head_L` 0.85, `Tip_R` 2.0). The printed shape, `Default`, is the same | 2 127.6 (Fitted 2 104.971) | 48c982ae -> edef5de2 |
| 10x12 Dowel (keeps its name) | `Dowel_L` 12 -> 12.5 | 924.858 -> 964.128 | 0565882c -> 1cda6ac6 |
| SliderBody_OutPlateV2 | `Cut-FrontBolts` keeps the lower 3.0 hole only; in: `Sketch_FrontScrew`, `Cut-FrontScrew` (`FrontScrew_D` 3.2), `Sketch_Csk`, `Cut-Csk` (`Csk_D` 6.2); configuration `M3 thread side` (2.5, no countersink) | 7 883.379 -> 7 868.535 | a0e34404 -> d06e6395 |
| MirrorSliderBody_OutPlateV2 | mirrors `M3 thread side` | 7 883.379 -> 7 889.646 | 5d573c21 -> 793288fc |
| M3x10 Countersunk, M3x25 Countersunk, M4x10 LowHead | new | 84.907; 188.109; 223.603 | 45fa9bc7; 81fb1290; 01cb4c52 |
| A. Riser | 8 screws swapped, their four mates pointed at the new ones; `HolderDowel1/2_OutOfFace` 0.5 -> 0 in both configurations; cushions `Fitted` | | e723ee30 -> 7f67095a |
| A. Slider | front screw swapped, its mates and `Concentric53` pointed again; nut out with its two mates | | d9d90a28 -> adc30d96 |
| PX2 | saved after a rebuild, nothing edited (see below) | | 1ce01f2d -> 894fbfdb |

## Why PX2 was saved too
PX2 keeps its own copy of where the parts of a flexible subassembly stand. Left unsaved, it opened with the body's new screw 3.0 out of the plate until the first rebuild, with no message.
Before saving, both configurations were compared with themselves as opened: that screw was the only part that moved, and a second rebuild moved nothing. Opened again: every part in place.

## Different from `docs/screws/SIZES.md`
- **Heads are level (0.00), not 0.2 under.** A catalogue head (DIN 7991, 6.0 x 1.7, `assumed`; the standard itself not read) fills a Ø6.4 cone exactly.
- **Body's front screw:** the same head stands 0.1 out of a Ø6.2 cone. Ø6.2 is the most the edge allows, so the head is filed 0.1 and the screw is drawn as fitted, 24.9 long, tip 0.1 under the right face.
- **Front screws go 4.5 into the riser,** not 4.7.
- **Edge beside the body's countersink:** hole to edge 3.70 measured (3.68 in the proposal), so 0.60 of metal is left, not 0.58.

## Traps for the next edit
- `UpdateExternalFileReferences` to another configuration does nothing, and says nothing, unless the source part is open.
- After a screw is replaced its mates are broken: put it in place first, then give the same mates its faces (`asm_lib.py`: `stand`, `point`).
- After a part is replaced in a flexible subassembly, compare PX2 as opened with PX2 rebuilt (`px2_save.py`).
