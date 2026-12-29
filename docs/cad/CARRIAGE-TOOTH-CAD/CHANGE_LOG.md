# CARRIAGE-TOOTH-CAD change log: 0.10 off the carriage tooth's outer face (2026-12-29)

Backup before the edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-29_HANDLE-LIP-CAD_run2_round2.zip` (tested; 212 files equal his files before the edit, the 3 in `Materials/` are not in it and were not touched).
Two files changed, saved one by one; the 213 others keep their SHA-256, `NutV2` among them (`data/cad_snapshots/2026-12-29_CARRIAGE-TOOTH-CAD.json`).
Worked out on a copy (`C:/PX2work/sw_jobs/CARRIAGE-TOOTH-CAD/r1`), then the same script, `tooth.py`, on his files.

| File | Feature | Old | New | Volume, mm3 |
|---|---|---|---|---|
| `PlateSliderV3` | new `Cut_ToothRelief` (`Tooth_Relief`), sketch `Sketch_ToothRelief`, placed right after the string's round | - | **0.10** | 1066.37 -> 1063.554 |
| | `Fillet_CARW_ToothRoot`, R1.0 kept | 3 edges | the same corner on the new face, 2 edges | |
| | `Fillet_CARW_ChannelEdgeBreak`, R0.3 kept | 3 edges | 5: also the shallow edge where the string's round now ends | |
| `PlateSliderV3_M` | none: a mirror, it follows | - | - | 1021.164 -> 1018.35 |

Tooth's outer face |y| 6.00 -> 5.90 (tooth 2.00 -> 1.90 thick). Unchanged: string's round R1.5 and its centre (|y| 4.50), seat channel, inner face, head, lane 2.25, full width 6.10, every edge that shows.

## Why a cut and not the tooth's own thickness
The R1.5 round is tangent to the tooth's outer face. A thinner tooth (`Boss_CARW_Tooth`) takes the round and the string 0.10 towards the middle: string to post 0.753 -> 0.660 (`cord.json`), which the spec forbids. No existing dimension gives a lower face with the round where it was, so it is one cut, the way the face is milled. `patch_audit` says "yes" for it all the same: see below.

## Can he edit it
| Sketch | Defined | Segments | Dimensions | Odd | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|
| `Sketch_ToothRelief` | yes | 4 | 3 (`Past_Front` 1.0, `Past_Bottom` 1.0, `Relief_L` 12.0) | 0 | 0 | yes | yes |

The sketch is a plain rectangle past the tooth on three sides, its fourth side on the head's underside line; its three dimensions only carry it past the tooth, so changing them moves nothing.

`edit_test` (on a copy, each changed and put back, 0 errors, volume came back):

| Dimension | Value -> tried | Volume change, mm3 |
|---|---|---|
| `Tooth_Relief@Cut_ToothRelief` | 0.10 -> 0.05 / 0.12 | +1.43 / -0.58 |
| `D1@Fillet_CARW_ToothRoot` | 1.0 -> 0.9 | -0.41 |
| `D1@Fillet_CARW_ChannelEdgeBreak` | 0.3 -> 0.2 | +0.07 |

`Tooth_Relief` at 0.15 fails: the 0.3 edge break no longer fits.

`patch_audit`, the rows touched here (19 features, 18 before; the other rows are older):

| Feature | mm3 | Corrects | Sure | Answer |
|---|---|---|---|---|
| `Cut_ToothRelief` | 3.00 | `Boss_CARW_Tooth` | yes | stays, reason above |
| `Fillet_CARW_ToothRoot` | 2.06 | string's round | look | older, edges picked again |
| `Fillet_CARW_ChannelEdgeBreak` | 0.13 | `Boss_CARW_Tooth` | look | older, two edges added |

## Checks on his saved files
- `part_check` clean on both plates. `inventory_diff`: only the root round's edges 3 -> 2.
- `A. Slider` and `PX2` (Preload, Load) opened read-only: 0 errors, every part and both cams where they were (largest 0.00001, a needle bearing's turn). Not saved: they didn't ask for it.
- `flat_mill_check`, lying flat: left plate 1 FAIL, right plate 3, all floor rounds for a ball end mill, all there before. No new cutter or set-up.

## Files here
`tooth.py` (the edit), `asm_check.py`, `gaps_copy.json` (all gaps, 72 poses, made by CARRIAGE-TAPE-CAD's `gaps.py` on the copy), `gaps_saved.json` (24 readings on his saved files), `tooth_map.py` (gap per area of the tooth, from STEP), `cord.py`/`cord.json` (string), `solve.py`/`fe_final.json`, STEP files, `record.py`, `picture.py`. The STEP and place inputs in `scratch/` (`old_*.step`, `places.json`) are exports of the parts before the edit; the backup holds those parts.
