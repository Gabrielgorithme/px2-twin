# HOLDER-CAD change log: stronger rear limb holders, a steel pin instead of the middle screw (2026-12-26)

**Backup:** `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-25_DRYFIRE-PARTS-CAD_run2.zip`. At the start no CAD file differed from it. To restore, copy the files below out of it.
**Changed files** (every other SolidWorks file outside `_backups` and `_archive` is byte-identical):

| File | SHA-256 before | after |
|---|---|---|
| `Assemblies/A. Riser.SLDASM` | f8f758b03305 | 18a0fa060ce9 |
| `Assemblies/PX2.SLDASM` | fbc61d35db29 | 5cc83afa933a |
| `Components/RearLimbHolder.SLDPRT` | 172024659f29 | 7727cee96edf |
| `Components/RiserLeft.SLDPRT` | c74f2efe1502 | 72fcb594a7c5 |
| `Components/RiserRight.SLDPRT` | 4260ad9f63f1 | bce3f5a2c932 |
| `Components/RiserStock.SLDPRT` | 2137cd8e2381 | 2ad077e4c845 |
| `Fasteners/8mm/8x12 Dowel.SLDPRT` | (new) | 768befeaab1d |

## What changed
| Where | Before | After |
|---|---|---|
| Holder, `Sketch_Profile` Height | 5 mm | **6 mm** |
| Holder, front end (`Boss-Extrude1` second direction) | - | **1 mm longer** |
| Holder, `Lip_Depth` | 9.35 mm | 10.35, by equation Height + 4.35: the lip stays where it was |
| Holder, rear end round (`Fillet3`) | R5 | **R2** |
| Holder, limb-side round (`Fillet2`) | 4 x 15 | 4 x 16, up to the longer front end |
| Holder, lip inner round (`Fillet7`) | R1 | R0.95 (R1 + R2 filled the 3 mm lip exactly and failed on any height change) |
| Holder, `Sketch_Holes` | 3 x Ø4.1 | **Ø4.3, Ø8 (pin), Ø4.3**, at the same places |
| Holder, `Sketch_Heads` | 3 head pockets Ø7.5 | 2: the middle circle deleted, the front one drawn open ahead |
| Holder, edges | sharp | `Chamfer_ScrewSeats` 0.2, `Chamfer_DowelMouth` 0.1 |
| Holder, property `AssemblyNote` | - | screws 12.9 only, threadlocker, how to drill and ream |
| `RiserStock`, `Sketch_RearHolderHoles` (RiserLeft and RiserRight follow) | 3 x Ø3.3 tapped | **Ø3.3, Ø8, Ø3.3**; `Chamfer_DowelMouth` 0.1 |
| `Fasteners/8mm/8x12 Dowel` | - | new part, from a copy of his 3x10 Dowel; end chamfers 1.6 mm x 15 deg (assumed) |
| A. Riser, `LocalLPattern2` (rear M4 x 8) | 3 at 11.5 mm | 2 at 23 mm |
| A. Riser, dowels | - | 2, each mated in its hole, 0.2 mm under the outer face |
| A. Riser, right holder | copy made by `MirrorComponent2` | **`RearLimbHolder-3`, mated to RiserRight** like the left one: face on face, two holes |

**Found and corrected here: the right holder sat 0.69 mm off its holes in the first save (09:41).** `MirrorComponent2` centres a copy on SolidWorks' loose bounding box. The
new round made that box lopsided (-34.86 / +34.17 mm) although the part is symmetric (+-34.15), so the copy, its dowel and its three holes moved 0.69 mm
sideways (z), with 0 rebuild errors. The mirror's other alignment settings gave the same place, so the right holder left the mirror and has its own mates, on in both configurations.
`apply.py` now refuses to save unless every hole axis of both holders is within 0.002 mm of the riser's. Read back: 0.0000 mm, six of six.

## Feature trees
- **Holder before:** Sketch1, Boss-Extrude1, Sketch2, Boss-Extrude2, Fillet2, Mirror1, Fillet3, Fillet4, Sketch3, Cut-Extrude1, Plane1, Sketch5, Cut-Extrude2, Fillet5, Fillet6, Fillet7, Fillet8
- **Holder after:** Sketch_Profile, Boss-Extrude1, Sketch_Lip, Boss-Extrude2, Fillet2, Mirror1, Fillet3, Fillet4, Sketch_Holes, Cut-Extrude1, Plane1, Sketch_Heads, Cut-Extrude2, Fillet5, Fillet6, Fillet7, Fillet8, Chamfer_ScrewSeats, Chamfer_DowelMouth
- **Riser master before:** Bounding Box, Sketch1, Boss-Extrude1, Plane1, Sketch2, Boss-Extrude2, Sketch15, Boss-Extrude11, Sketch5, Boss-Extrude6, Fillet6, Fillet3, Fillet4, Fillet10, Fillet2, VarFillet1, Fillet8, Sketch13, Sketch14, Boss-Extrude8, Boss-Extrude9, Sketch6, Cut-Extrude2, Sketch8, Cut-Extrude3, Sketch9, Cut-Extrude4, Cut-Extrude5, Sketch10, Chamfer5, Sketch20, Cut-Extrude11, Boss-Extrude10, Sketch11, Cut-Extrude6, Fillet18, Sketch4, Cut-Extrude1, Fillet9, Fillet12, VarFillet2, Sketch21, Chamfer6, Chamfer10, Fillet19, Fillet22, Sketch22, Cut-Extrude13, Cut-Extrude14, VarFillet3, Chamfer11, Fillet23, Chamfer12
- **Riser master after:** Bounding Box, Sketch1, Boss-Extrude1, Plane1, Sketch2, Boss-Extrude2, Sketch15, Boss-Extrude11, Sketch5, Boss-Extrude6, Fillet6, Fillet3, Fillet4, Fillet10, Fillet2, VarFillet1, Fillet8, Sketch13, Sketch14, Boss-Extrude8, Boss-Extrude9, Sketch_RearHolderHoles, Cut-Extrude2, Sketch8, Cut-Extrude3, Sketch9, Cut-Extrude4, Cut-Extrude5, Sketch10, Chamfer5, Sketch20, Cut-Extrude11, Boss-Extrude10, Sketch11, Cut-Extrude6, Fillet18, Sketch4, Cut-Extrude1, Fillet9, Fillet12, VarFillet2, Sketch21, Chamfer6, Chamfer10, Fillet19, Fillet22, Sketch22, Cut-Extrude13, Cut-Extrude14, VarFillet3, Chamfer11, Fillet23, Chamfer12, Chamfer_DowelMouth

No feature only covers older material and nothing new is suppressed. Gabriel's sketches stay, renamed.

## Checks on the saved files
| `sketch_quality` | Status | Dims | Odd values | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|
| Sketch_Profile | fully defined | 7 | 0 | 0 | yes | yes |
| Sketch_Lip | fully defined | 1 | 0 | 0 | yes | yes |
| Sketch_Holes | fully defined | 5 | 0 | 0 | yes | yes |
| Sketch_Heads | fully defined | 1 | 0 | 0 | yes | yes |
| Sketch_RearHolderHoles (riser) | fully defined | 5 | 0 | 0 | yes | yes |

| `edit_test` (on the rehearsal copy, same script) | Change | Volume | Rebuilds, comes back |
|---|---|---|---|
| Height | 6 -> 6.2 | +448.4 mm3 | yes |
| Dowel_D | 8 -> 7.8 | +11.2 mm3 | yes |
| RearRound_R | 2 -> 2.5 | -32.9 mm3 | yes |
| Screw_D | 4.3 -> 4.4 | -4.8 mm3 | yes |

| `patch_audit` since 12-26 | Features | Patches | Failed comparisons |
|---|---|---|---|
| RearLimbHolder | 14 | 0 | 0 |
| RiserStock | 38 | 0 | 1 (one of the 38 could not be compared; not identified) |

- Volume: holder 10246.0 -> 12957.9 mm3 (27.7 -> 35.0 g each); riser master 34540.8 -> 34227.8 mm3; both riser halves follow it.
- `flat_mill_check` from the outer face: the same 6 FAIL and 2 INFO before and after, all on his existing lip corners (R2.5, R1.7). This edit adds none.
- Clearances: `readback_clearance.json` (PX2, both configurations), `limb_room.json` (over the draw).
- Rebuild: 0 errors in A. Riser and PX2, both configurations. PX2 still shows the known `A. Slider-1` warning on opening, gone after a rebuild.

**How:** `apply.py` (stages parts, riser, right, px2) with `parts_edit.py` and `asm_edit.py`. Parts, riser and px2 were rehearsed on copies; "right" was tried unsaved in memory first.
**Also here:** `RearLimbHolder_new.step` (export of the saved part, the shape solved), `old_new.png` and `card.py`. Nothing was written in `OneDrive/PX2/STEP`.
Full CAD read after the edit: `data/cad_sync/pending/2026-12-26_holdercad.json`. Snapshot: `data/cad_snapshots/2026-12-26_HOLDER-CAD.json`.
