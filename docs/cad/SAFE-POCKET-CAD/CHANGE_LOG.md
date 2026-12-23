# SAFE-POCKET-CAD change log: one round safety pocket in TriggerLeft (2026-12-23)

**Backup:** `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-23_SAFE-POCKET-CAD_run2.zip` (231 files; its TriggerLeft is the file edited, 938ab52d).
To restore, copy `Components/TriggerLeft.SLDPRT` out of it.

**Changed file:** `Components/TriggerLeft.SLDPRT` only, saved 12-23 06:49. SHA-256 938ab52d002c717d... -> ee2a74637ab0bedf.... The other 212 SolidWorks files
outside `_backups` and `_archive` are byte-identical.

| `SafetyKeyholeSketch` | Before | After |
|---|---|---|
| D7, pocket radius | 2.08 mm | **2.15 mm** |
| D4, pocket centre from the drawn bolt line | 1.6 deg (closed end) | **1.3 deg** (the one centre) |
| D5, second end; Line6, Arc1, Arc2, Arc8, Arc9 | 0.1 deg | deleted: the pocket is one arc, Arc10 |
| D1 6.39, D2 1.5, D3 1.534556 deg, D6 22.6 deg, D8 slot R1.5, D9 waist R0.3 | - | unchanged |

- Read back from the saved file: centre (6.308, 1.814) mm from the trigger pivot (part frame), R2.15, slot 3.00, waist R0.3. Every sketch fully defined, 0 rebuild
  errors in `Default` and `RightBlank`.
- Volume 3396.958 -> 3395.035 mm3. The section change times the 5.25 mm plate gives the same 1.92 mm3, so nothing else moved. `RightBlank` 3421.276 mm3 (keyhole
  suppressed there) and TriggerRight 3284.298 mm3 are unchanged.
- `inventory_diff` against the backup, all explained by the pocket: cylinder faces 58 -> 54; R2.08 faces 3 -> 0 (now one R2.15); the two joining arcs R8.644 and
  R4.484 gone.
- `flat_mill_check` along z: 0 FAIL, 5 WARN, the same count as before the edit.

**How:** `edit.py`, rehearsed on a copy on Winder (`edit.rehearsal.json`), replayed once on his file (`edit.replay.json`, `saved`, equal to the rehearsal).
**Also here:** `TriggerLeft_saved.step` (export of the saved part), `margins.py` / `margins.json`, `card.py`. Nothing was written in `OneDrive/PX2/STEP`.
Full CAD read after the edit: `data/cad_sync/pending/2026-12-23_safepocket.json`.
