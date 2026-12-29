# POCKET-RIM-CAD change log: the carriage notch's front edge 0.22 further out (2026-12-29)

Backup before the edit: `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-29_CAD-RESYNC-BOW_run2.zip` (tested; 212 files equal his files before the edit, the 3 in `Materials/` are not in it and were not touched).
Worked out on a copy (`C:/PX2work/sw_jobs/POCKET-RIM-CAD/r1`), then the same script, `rim.py`, once on his files. SHA-256 of the three files: `data/cad_snapshots/2026-12-29_POCKET-RIM-CAD.json`. The 212 others keep theirs.

| File | Dimension or feature | Old | New | Volume, mm3 |
|---|---|---|---|---|
| `SliderBody_SlotMaster` | `Nose_X@MidPocket` | 14.2 | **14.0** | sketches only |
| `SliderBody_MidPlateV2` | none: takes the sketch from the master | - | - | 12629.364 -> 12625.621 |
| `MirrorSliderBody_MidPlateV2` | none: a mirror, it follows | - | - | 12629.359 -> 12625.616 |

- **What it moves:** the round nose of the notch (R3.3) and the straight edge below it, 0.22 mm forward and down. Only metal off, 3.74 mm3 per plate, none added (boolean of the two solids).
- **Why this file:** the notch's outline is drawn there and nowhere else. The spec listed only the plates; the coordinator added the master (12-29).
- **Everything else that takes something from the master** rebuilds to the same solid (volume, faces, every corner point): FrontLock, FrontSpacer, IgliCoating, both OutPlateV2. Not saved. `edit_saved.json`.
- **Corners of the notch:** R1.1, R3.3, R30.7, R30.05, unchanged. Same cutter, same pass, no new feature; tree before = tree after.
- **What else stands at the notch:** no pin, nut or closer. The front M3 screw sits in its own hole; the metal between that hole and the notch goes from 1.58 to 1.51 mm. As metal only came off, no gap to these plates got smaller.

## Can he edit it
| Sketch | Defined | Dimensions | Odd | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|
| `MidPocket` | yes | 16, all named | 0 | 0 | yes | yes |

`edit_test`, on the copy. The helper reads a volume, and the master has no solid, so the same test was made by hand on `SliderBody_MidPlateV2`: 0 errors and the volume came back each time.

| Dimension | Value -> tried | Plate volume, mm3 |
|---|---|---|
| `Nose_X` | 14.0 -> 14.1 | 12627.484 |
| `Nose_R` | 3.3 -> 3.4 | 12625.691 |
| `Corner_R` | 1.1 -> 1.2 | 12623.051 |

`patch_audit`: no feature made or edited here, so no row of this task. The plate's 13 rows are older; `Cut-MidPocket` is not among them.

## Checks on his saved files
- `part_check` clean on both plates, `inventory_diff` empty.
- `A. Slider` and `PX2` (Preload, Load) opened read-only: 0 errors, no part and no cam moved (0.0). Not saved: they didn't ask for it.
- `flat_mill_check`, lying flat: 3 FAIL, the R2.0 floor rounds of the stow groove for a ball cutter, as before (`docs/cad/PLATE-CAD/CHANGE_LOG.md`).

## Files here
`rim.py` (the edit), `edit_saved.json`, `gaps_copy.json` (carriage to every part near it, 72 poses, by CARRIAGE-TAPE-CAD's `gaps.py`, on the copy), `gaps_saved.py`/`gaps_saved.json` (his saved files), `gap_map.py`/`gap_map.json` (every near place, not only the smallest, from STEP), `solve.py`/`fe.json`, `SliderBody_MidPlateV2_drawn.step`, `record.py`, `hashes_before.txt`.
