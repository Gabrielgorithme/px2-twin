# HOLDER-PINHOLE change log: a 10 mm pin in the rear limb holders (2026-12-26)

**Backup:** `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-26_HOLDER-PINHOLE_run2.zip`. To undo: copy the first six files below out of it.

| File | SHA-256 before | after |
|---|---|---|
| `Assemblies/A. Riser.SLDASM` | 18a0fa060ce9 | 9f4b445a9646 |
| `Assemblies/PX2.SLDASM` | 5cc83afa933a | 6d15969a70cb |
| `Components/RearLimbHolder.SLDPRT` | 7727cee96edf | e7fba27feaf3 |
| `Components/RiserLeft.SLDPRT` | 72fcb594a7c5 | d628c2287fff |
| `Components/RiserRight.SLDPRT` | bce3f5a2c932 | 53c3a79a1c1a |
| `Components/RiserStock.SLDPRT` | 2ad077e4c845 | de970ab8b778 |
| `Fasteners/10mm/10x12 Dowel.SLDPRT` | (new, copy of the 8x12) | 999a557c7c68 |

`Fasteners/8mm/8x12 Dowel.SLDPRT` is untouched and no longer used by A. Riser; it stays where it is.

| Where | Before | After |
|---|---|---|
| Holder `Sketch_Holes` Dowel_D; Middle_X; FrontToMiddle; MiddleToRear | 8; 16; 11.5; 11.5 | **10; 17.5; 13; 10** (screw holes stay, pin hole 1.5 mm back) |
| Holder `Fillet3` RearRound_R (outer rear end) | R2 | **R1** |
| Holder `AssemblyNote` | 8 mm pin, 7.8 / 8 H7 | 10 mm pin, 9.8 / 10 H7, pin 0.5 mm out, plus HOLDER-THREAD's tightening text |
| Riser master `Sketch_RearHolderHoles` | pin hole tied to the middle of a 30 mm line, screws hung on it | tie removed; new dimension `EndToFront` 3.5; Dowel_D 10, 13 / 10 spacing |
| Dowel: Dowel_D; End_L (both ends) | 8; 1.6 | 10; 2.0 (end shape assumed from ISO 8734) |
| A. Riser: both dowels | 8x12, 0.2 mm under the face (`HolderDowel1/2_UnderFace`) | 10x12, **0.5 mm out of the face** (`HolderDowel1/2_OutOfFace`) |

**A mistake, made and undone here.** The first save (22:01-22:08) moved the riser's two screw holes 1.5 mm forward instead of the pin back, and both holders went with them, with
0 rebuild errors and hole axes at 0.0000 mm. Found by the holder to front holder distance (28.93 instead of 30.43 mm). The five files were restored from the backup and redone.
`apply.py` now checks each hole's place in the sketch, and that none of the other 60 parts of A. Riser moves. Copies of the wrong files: `C:/PX2work/cad_scratch/HOLDER-PINHOLE_wrong_place`.
The corrected riser sketch and the assemblies after it were not rehearsed on copies; the holder, the dowel and the dowel swap were.

## Checks on the saved files
- Rebuild: 0 errors, A. Riser and PX2, Load and Preload. PX2 still shows the known `A. Slider-1` warning on opening, gone after a rebuild.
- Feature trees of holder and riser master: same names and order as in the backup (36 and 73 entries). `patch_audit` since 12-26: holder 14 features, 0 patches; riser 38, 0 patches,
  1 that could not be compared (also there at HOLDER-CAD).
- `sketch_quality`: Sketch_Profile, Sketch_Lip, Sketch_Holes, Sketch_Heads and the riser's Sketch_RearHolderHoles (6 dimensions): fully defined, editable, agent standard met, no odd value.

| `edit_test`, on copies of the saved parts | Change | Volume | Errors, comes back |
|---|---|---|---|
| Holder Dowel_D | 10 -> 9.8 | +14.0 mm3 | 0, yes |
| Holder Middle_X | 17.5 -> 17.0 | +3.75 mm3 | 0, yes |
| Holder RearRound_R | 1 -> 1.5 | -18.2 mm3 | 0, yes |
| Riser EndToFront | 3.5 -> 3.4 | -0.13 mm3 | 0, yes; tool says not ok because Sketch2 and Sketch4, not touched here, are not fully defined |

- Clearances in PX2 (Preload), same on both sides: pin to limbs **1.60 mm** (was 2.60), pin to rear screw **1.58** (was 4.08), to front screw 4.53; limit to park 0.5.
  Holder to front holder 30.4345 and to top handle 10.93 / 11.02, as before.
- Volume: holder 12957.9 -> 12874.4 mm3 (34.99 -> 34.76 g), riser master 34227.8 -> 34015.7 mm3.
- Checked on 2026-12-26 evening, files unchanged (same hashes), nothing saved:
  - `inventory_diff` against the backup: holder `Fillet3` R2 -> R1 (one R2 face fewer) and the R4 hole face gone (now R5); riser master the R4 hole face gone (now R5). All intended, nothing else.
  - `flat_mill_check`: same number of FAILs before and after in the best set-up (holder 6, riser master 9), all there before; the only new entry read is the Ø10 hole in place of the Ø8.
  - Clearances in **Load**: 0 rebuild errors, the same as in Preload on both sides (pin to limbs 1.60, to rear screw 1.58, to front screw 4.53, holder to front holder 30.4345, to top handle 10.93 / 11.02 mm).
- The full `cad_sync` read is left to CAD-RESYNC-MOUNT, which waits for this task and reads these parts.

`RearLimbHolder_new.step`: export of a copy with the same dimensions and the same volume as the saved part (12874.436 mm3), the shape solved. Old against new: `old_new.png`.

## Second edit, 2026-12-27: 7075 holders, and the pin as he cuts it
Gabriel 12-27: "Yes, 7075 for the two holders". Scripts: `metal.py` (holder, dowel), `pin_mate.py` (A. Riser). **Backup:** `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-27_HOLDER-PINHOLE_run2.zip`,
compared by hash before each edit. To undo: copy these three files out of it. PX2.SLDASM was opened, rebuilt and closed without saving (same hash).

| File | SHA-256 before | after |
|---|---|---|
| `Components/RearLimbHolder.SLDPRT` | e7fba27feaf3 | 814651827332 |
| `Fasteners/10mm/10x12 Dowel.SLDPRT` | 999a557c7c68 | c0c156074b27 |
| `Assemblies/A. Riser.SLDASM` | 9f4b445a9646 | 4a0a234190f0 |

| Where | Before | After |
|---|---|---|
| Holder: material | 6061-T6 (SS) | **7075-T6 (SN)**, the riser halves' card; 34.76 -> 36.18 g, volume the same, `inventory_diff` clean |
| Holder `AssemblyNote` | 10 m6 x 12 | 7075-T6; 10 m6 x 16 cut to 12, how to cut it, maker's end in the riser, cut end outside |
| Dowel `Chamfer_Outer` | 2.0 mm x 15 deg | **0.3 mm x 45 deg** (the cut end); `inventory_diff`: only this line; `Chamfer_Inner` stays |
| A. Riser `HolderDowel1/2_OutOfFace` | on in Load, off in Preload | **on in both** |

The mates: found on read-back. In Preload nothing held the pins along their axis; they sat in the right place by luck. No part of the 62 moves (0.0 mm) in either configuration.
No sketch and no feature was added or changed on the holder or the riser, so the `sketch_quality`, `edit_test` and `patch_audit` rows above still stand.
Read back from disk: 0 rebuild errors in A. Riser and PX2, Load and Preload (PX2 shows the known `A. Slider-1` warning on opening); both holders read 7075-T6 (SN).
Pin to limbs 1.60 mm in both poses, to the rear screw 1.50 (was 1.58), to the front screw 4.50; limit to park 0.5.
