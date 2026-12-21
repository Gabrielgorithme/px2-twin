# TRIG-SELFHOLD change log: TriggerReleaseBlock, roller face only (2026-12-21)

Gabriel's yes: `TRIG-SELFHOLD-CAD`, 2026-12-21 21:10, "Yes, apply it and show me after". One file edited:
`Components/TriggerReleaseBlock.SLDPRT`, sketch `BlockProfile`; its `STEP/TriggerReleaseBlock.step` re-exported after the save.

| `BlockProfile` dimension (mm) | Old | New |
|---|---|---|
| D1, roller face radius | 6.0 | **4.0** |
| D6 / D7, face to release-arc junction from the origin | 5.780553 / 17.064391 | 5.7478186 / 17.0804296 |
| D8 / D9, face to foot-break junction from the origin | 8.096712 / 16.489347 | 8.1809606 / 16.7003634 |
| D12, face centre to the back's lower corner | 0.15156 | 0.9553277 |
| Release arc R1.5, back, chamfer, spine, breaks, width 7.0, dowel hole | - | unchanged |

- Edited in the original sketch: no relation or dimension added or removed; fully defined before and after; 0 rebuild errors.
  Volume 39.475 -> 38.307 mm³. `inventory_diff`: only "convex R6.000 1 -> 0" (the edit). Description property: R6.0 -> R4.0.
- **Milling.** `flat_mill_check` 0 FAIL on x, y, z. The profile is convex all round: no inside corner anywhere. The "0.2 mm step" is
  between two parts (block foot against the pocket's front edge); nothing is milled there and the halves don't change.
- **Read back:** reopened from disk, same sketch; its STEP is the copy's to 1e-14 mm. PX2 opened read-only (Load): 0 errors, block
  fully placed at the same transform, 0 interference; closed without saving, `PX2.SLDASM` hash unchanged.
- **Backup:** `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-21_TRIG-SELFHOLD_run2.zip`. It has no STEP folder: the old
  STEP is `TriggerReleaseBlock_before.step` here. Hashes: `data/cad_snapshots/2026-12-21_TRIG-SELFHOLD.json`.

| SHA-256 (first 16) | Before | After |
|---|---|---|
| TriggerReleaseBlock.SLDPRT | c80353586f05261b | 267a52c5aa853002 |
| TriggerLeft / TriggerRight / Sear | 5c3d7d5da92efa46 / db2387165e2078f6 / adea466f7b8d51fc | same |
| NutV2 (frozen) | 9614f194cbad90b3 | same |

Files here: `TriggerReleaseBlock_before.step`, `_copy.step` (what the runs used), `_saved.step` (his CAD now).
