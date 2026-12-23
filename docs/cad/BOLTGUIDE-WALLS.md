# BOLTGUIDE-WALLS: change log (2026-12-22)

Only `Components/BoltGuide.SLDPRT` was saved. The 208 other CAD files in the backup are unchanged (SHA-256).
- Backup: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-22_TRIG-CHEEK-REJUDGE_run2_round2.zip` (holds the old guide, d9d1640d...).
- SHA-256: d9d1640df672... -> 4c4dbd6bd02827dba8e491ed621ad82f08a5a22c2f0255dfb94fd7ebb3c96bf0.
- Tried first on a copy (`C:/PX2work/cad_scratch/bgw_BoltGuide.SLDPRT`), then the same two scripts on his file, opened alone with nothing else loaded.

## Edits (part frame, mm: X along the bar, z above the trough bottom)
| Feature | Before | After |
|---|---|---|
| `Sketch_ZoneA` / `Cut-ZoneA`, rear end of the cradle | square step at X 149.101 | 20 deg line from X 147.6 |
| same sketch, front end | not cut | second contour: the old R5 round up to z 0.20, then a 20 deg line up |
| `Chamfer1` 0.3 x 45 deg | on the step's top edge | deleted, the edge is gone |
| `Fillet1` R5 | front top edges (2) | the four top edges of the two slopes |
| `Fillet2` R2 | foot of the step (2) | foot of the rear slope (2) |

Scripts: `BOLTGUIDE-WALLS/edit_sketch.py`, then `edit_fillets.py`. Between the two, Fillet1 and Fillet2 report errors; after the second there are none.

## Checks (cad_read)
- 0 rebuild errors, 0 under-defined sketches, one body, 3147.4 -> 3139.1 mm3, 8.498 -> 8.475 g. No metal added (STEP boolean, 0.005 mm tolerance).
- `inventory_diff`: one line, `Chamfer1` gone (intended).
- `flat_mill_check` (on the copy, slope start 0.1 mm further back), best axis z: 3 FAIL and 8 WARN before and after, on the same features (the trough and Fillet2, both ball-nose; the lug reliefs). Still one set-up from the top; the slopes are contoured like the R5 he already had.
- `A. Slider` opened read-only and closed unsaved: no errors, the guide's three mates hold, no interference with the guide.
- Not re-exported: `STEP/BoltGuide.step` and the twin's meshes still show the old shape until CAD-RESYNC-NEXT.
