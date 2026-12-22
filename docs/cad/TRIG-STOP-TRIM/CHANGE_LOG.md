# TRIG-STOP-TRIM change log: over-travel end of the stop-bolt window, both trigger halves (2026-12-22)

Gabriel's yes: G1, 2026-12-21 21:10, "Yes, trim both halves". Two files changed: `Components/TriggerLeft.SLDPRT` and
`Components/TriggerRight.SLDPRT`. Assemblies were not saved.

| TriggerLeft `SlotSketch` (mm) | Old | New |
|---|---|---|
| D4, over-travel end centre | 1.15062 | **1.24** |
| D1, D2 (outer, inner radius), D3 (rest end) | 9.327809, 4.927809, 0.363628 | unchanged |

- D4 is set in **both** configurations of TriggerLeft. TriggerRight is derived from `RightBlank`: setting `Default` alone leaves it
  untrimmed (seen in this session before any save).
- Volume: TriggerLeft 3399.314 -> 3396.958 mm3, TriggerRight 3286.654 -> 3284.298 mm3 (2.356 each).
- 0 rebuild errors, every sketch fully defined, `inventory_diff` clean on both. `flat_mill_check` (z): 0 FAIL, 5 WARN per half, as in
  TRIG-STOCK. The window's end radius stays R2.2 (ledger #33).
- **Read back:** closed, reopened from disk, same dimensions and volumes. PX2 opened read-only (Load): 0 errors, both halves fully
  constrained at the same place; closed without saving.
- **Interference before the save** (`sw_sweep.py`, `sweep.json`): A. Slider, closed without saving.
- **STEP:** `OneDrive/PX2/STEP/TriggerLeft.step` and `TriggerRight.step` replaced by the `_saved.step` files here; the old ones are in
  `OneDrive/PX2/_archive/STEP_2026-12-22_TRIG-STOP-TRIM/`.
- **Backup:** `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-21_TRIG-SELFHOLD_run2_round2.zip`. Against it, 228 of 230 files are
  identical and only the two halves differ.

| SHA-256 (first 16) | Before | After |
|---|---|---|
| TriggerLeft.SLDPRT | 5c3d7d5da92efa46 | 938ab52d002c717d |
| TriggerRight.SLDPRT | db2387165e2078f6 | c3b385812257cd41 |
| NutV2 (frozen) / A. Slider / PX2 | 9614f194cbad90b3 / bdefac7451b4e8c3 / 19747efdf4e53dab | same |
