# BOLT-GUIDE-WALL-CAD: change log (2026-12-23)

Only `Components/BoltGuide.SLDPRT` was saved; the 230 other files in the backup zip are unchanged (SHA-256).
- Backup: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-23_BOLT-GUIDE-WALL-CAD_run2.zip` (holds the old guide).
- SHA-256: 4c4dbd6bd02827db... -> 8b99ae99e0e39c9c4bffc6b49e50fd826254cb16110383da497f350e2d9b679a.
- Edit: `D4@Sketch1` 1.78 -> 1.98 mm. No other dimension, feature or sketch changed (67 dimensions compared).
- `tools/cad_rehearse.py`: rehearsed on a copy on Winder, then replayed once on his file with the same script (`BOLT-GUIDE-WALL-CAD/edit.py`; records `edit.rehearsal.json`, `edit.replay.json`).

## Read back from the saved file (cad_read; part frame, mm: X along the bar, z above the trough bottom)
| Item | Before | After |
|---|---|---|
| Wall top z | 1.78 | 1.98 |
| Flat top, X | 152.96 to 154.885 | 153.51 to 154.335 |
| Slopes | 20 deg, rear from X 147.6 | same, 0.2 higher at the top |
| Rear strip (zone A) z | 0.30 to 0.15 | same |
| Top rounds (`Fillet1`) | R5, four edges | R5, four edges |
| Volume / mass | 3139.071 mm3 / 8.4755 g | 3139.865 mm3 / 8.4776 g |

- 0 rebuild errors, five sketches fully defined, one body.
- STEP boolean, his file against the old one: metal only added, 0.79 mm3, X 151.25 to 156.6, z 1.48 to 1.98. Against the rehearsed export: no difference.
- `flat_mill_check`, best axis z: 3 FAIL, as before (trough and `Fillet2`, both ball-nose). Same single set-up.
- `A. Slider`, opened read-only and closed unsaved: no errors, the guide's three mates hold, the guide interferes with nothing. The same check lists the two carriage plates 38.7 mm3 into the mid plates, in the pose that file is saved in; the guide is not involved.
- No export into `OneDrive\PX2\STEP`. The twin's mesh shows the old wall until the next CAD resync.
