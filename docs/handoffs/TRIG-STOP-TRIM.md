# TRIG-STOP-TRIM: the trim works, but it takes a 1.50 mm wall to 1.46 mm; parked for a yes, nothing saved

## Result (session 1, 2026-12-21/22)
Status: needs_human.
- **His CAD is unchanged.** The trim was tried on the open parts, exported, and both were closed without saving. TriggerLeft
  `5c3d7d5da92efa46` and TriggerRight `db2387165e2078f6` on disk equal the backup, so no restore was needed.
- **Why parked:** the spec says park on "a wall under 1.5 mm". The wall between the window's lower end and the trigger's outer edge is
  1.4999 mm today, so every trim goes below: 1.472 mm at the smallest trim that reaches 21.5 deg, 1.464 mm at the one tried.
- **The trim itself does its job:** one dimension, `D4@SlotSketch` in TriggerLeft, 1.15062 -> 1.24 mm (0.133 mm off the flank).
  TriggerRight is derived from TriggerLeft and follows by itself. Stop 20.68 -> **21.75 deg**, rest unchanged, margin
  0.86 -> **1.93 deg** (needs more than 1.06).
- The 1.5 mm is a guideline, not a real limit: `0_rules_and_sources.md` rows 5, 6, 10, 11, 12, "walls >= 1.5 / 2.0 mm ... guidelines
  (screens; FE u decides)". The loss is 0.036 mm, under the lock's 0.05 mm precision. Recommended: accept.
- Not done: SolidWorks interference sweep, save, read-back, snapshot.

## Numbers
All simulated (rigid), one density, from SolidWorks STEP meshes: `docs/cad/TRIG-STOP-TRIM/measure.json`, unless said. Both halves equal.

| Quantity | Today | Trimmed (not saved) | Limit / target |
|---|---|---|---|
| Stop angle | 20.68 deg | 21.75 deg | >= 21.5 |
| Rest contact | -0.005 deg | -0.005 deg | unchanged within 0.02 |
| Margin over the 19.82 deg the roller needs (TRIG-INSERT) | 0.86 deg | 1.93 deg | > 1.06 |
| Same, over the 2D need of 19.85 deg (TRIG-SELFHOLD) | 0.83 deg | 1.90 deg | > 1.06 |
| Wall beside the window, full-depth part (abs(y) > 2.15) | 1.500 mm | 1.464 mm | 1.5 guideline; the spec's park line |
| Wall at the spring channel (abs(y) < 2.15) | 0.733 mm | 0.733 mm | already there, not touched by the trim |
| Volume, TriggerLeft / TriggerRight (SolidWorks) | 3399.314 / 3286.654 mm3 | 3396.958 / 3284.298 mm3 | - |
| Least gap to a fixed part that shrinks with the longer swing (3x33 dowel) | 1.63 mm | 1.43 mm | > 0 |

- TRIG-INSERT quoted the stop as 20.56 deg and the margin as 0.74 deg. The difference is the faceted bolt and window of the assembly
  export; here the bolt is an exact D4 and the halves are meshed finely. TRIG-STOCK's CAD overlap gives the same rest-to-stop travel:
  19.871 + 0.805 = 20.68 deg. In TRIG-INSERT's coarser frame the trimmed stop is about 21.63 deg, margin about 1.81 deg.
- The gap check covers fixed parts only, cuts every 0.6 mm in y, trigger every 1 deg and at the stop. It leaves out the sear group,
  nut, plunger, spring and the trigger's own screws.
- In memory: 0 rebuild errors, SlotSketch fully defined, `inventory_diff` clean on both halves. End radius stays R2.2 (ledger #33).

| D4 (mm) | Trim (mm) | Stop (deg) | Wall (mm) |
|---|---|---|---|
| 1.15062 (today) | 0 | 20.68 | 1.500 |
| 1.22 | 0.103 | 21.51 | 1.472 |
| 1.24 (tried) | 0.133 | 21.75 | 1.464 |

## Backup
`C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-21_TRIG-SELFHOLD_run2_round2.zip`: every part and assembly in it matched the
live CAD by SHA-256 before the trial and after closing.

## Decisions
- 2026-12-21 Decided: change `D4@SlotSketch` only; alternatives D3 (the rest end), a new cut; why: D4 places the over-travel end alone.
- 2026-12-21 Decided: 1.24 mm, not the bare 1.22; why: the approved "about 0.13 mm", and 0.25 deg spare for 0.008 mm of wall.
- 2026-12-22 Decided: park, not save; why: the spec's park line is explicit, though its 1.5 mm is a guideline.

## Next steps
On a yes to (a):
1. Open TriggerLeft and TriggerRight, set `D4@SlotSketch` to 1.24 (all configurations), rebuild both, save Left then Right.
2. Export both STEPs to `OneDrive\PX2\STEP` and as `docs/cad/TRIG-STOP-TRIM/<part>_saved.step`; run `measure.py saved` (about 4 min).
3. `flat_mill_check` on both; interference sweep in A. Slider from rest to 21.7 deg with the sear open, closed without saving; check
   that the bought trigger spring is not coil-bound at 21.75 deg (TRIG-HW sized its spring to 22.1 deg).
4. Reopen and read back, hashes, change log, `data/cad_snapshots/2026-12-22_TRIG-STOP-TRIM.json` with its line in `classification.json`.

## Open for Gabriel
Are you okay for the wall beside the stop-bolt window going from 1.50 to 1.46 mm, for purpose of the sear never jamming on the trigger?
Picture: `docs/cards/TRIG-STOP-TRIM_wall.png`.
