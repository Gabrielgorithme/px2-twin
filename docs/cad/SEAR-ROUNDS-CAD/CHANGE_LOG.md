# SEAR-ROUNDS-CAD change log: two larger rounds on the sear (2026-12-23)

**Backup:** `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_CAM-STRONGER-CAD_run2_round3.zip` (its Sear is the file edited, adea466f).
To restore, copy `Components/Sear.SLDPRT` out of it. It matched the CAD folder before the edit, except that it does not hold the two nut
drawings under `Quotes/TriggerNut` (not touched).

**Changed file:** `Components/Sear.SLDPRT` only, saved 12-23. SHA-256 adea466f7b8d51fc... -> 9fd1d52d12097b29.... The other 210 SolidWorks files
outside `_backups` and `_archive` are byte-identical.

| Dimension, mm | Before | After | What |
|---|---|---|---|
| D13@CheekSketch | 0.75 | **1.5** | nose-arm corner, both cheeks |
| D15, D19@CheekSketch | 1.135549, 1.275445 | 1.355154, 1.537165 | keep the corner's flank where it is |
| D22@CheekSketch, D7@Sketch1 | 2.0 | **2.2** | axle lugs (cheeks, centre layer); the trigger-dowel-side flank follows, up to 0.2 out |
| SpringFlank, in both sketches | tangency | 2.0 | the flank under the sear spring's leg stays where it was |
| D24, D25, D26, D29, D32@Sketch1 | 0.506228, 0.063048, 0.267075, 0.755957, 0.079816 | 0.379847, 0.088085, 0.292112, 0.882339, 0.104853 | keep the hook where it is |

Read back from the saved file:
- 0 rebuild errors, 2 bodies, 952.420 -> 959.171 mm3, 2.676 -> 2.695 g. `Sketch1` and `CheekSketch` fully defined. `Sketch3` is under-defined, as it
  was in the backup; no feature uses it. Left alone: the spec allows nothing else.
- The script checks that every hole keeps its wall area and that only the five surfaces it lists per half are gone.
- `inventory_diff` against the backup: one concave R0.75 and one convex R2.0 face fewer per half. Those are the two rounds.
- `flat_mill_check`: 12 FAIL along z, the draft's count for today's part too (R0.75 layer-step rounds, bull-nose cut, SEAR-EDGE).
- `Sear_saved.step` meshes to the same vertices (0.000 mm) as the STEP that was solved, `Sear_rounds_2026-12-23.step`.

Clearance in `A. Slider` at the drawn pose (SolidWorks, closed without saving), 0 rebuild errors:

| Sear to | mm | | Sear to | mm |
|---|---|---|---|---|
| TriggerReleaseBlock | 0.44 | | NutStopSleeve | 0.26 (centre layer, not a changed face) |
| TriggerLeft, TriggerRight | 0.59 | | StopBlock98A | 0.90 |
| TriggerBlockDowel | 1.52 | | TriggerPivotPin-1 | 1.16 |

Overlaps: SearSpring 0.411 mm3, the drawn leg preload, same value as in `docs/cad/SEAR-BACKER.md`; 3x10 dowel 0.001 mm3 twice, in its unchanged bore.

**How:** `edit.py`, rehearsed on a copy on Winder by SEAR-ROUNDS-DRAFT (`edit.rehearsal.json`), replayed once on his file (`edit.replay.json`, `saved`,
equal to the rehearsal). Nothing was written in `OneDrive/PX2/STEP`. Full CAD read after the edit: `data/cad_sync/pending/2026-12-23_searrounds.json`.
