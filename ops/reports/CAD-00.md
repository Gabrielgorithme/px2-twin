# CAD-00 Backup, open, baseline
Branch `task/CAD-00`, 1 commit, 2026-11-30. Read-only task: no SolidWorks file was edited or saved.

## Result
- **Backup.** `C:\PX2work\run\CAD.scratch\PX2_backup_2026-11-30_CAD-00_SW.zip`: 157 SW files, `testzip` None, sha256 `3c47140e…75e1`.
- **Open state.** PX2 was opened from disk with no document in memory. Load is the saved configuration, deterministic on reopen (max |dT| 0). What's Wrong is empty in Load.
- **Frame check.** Load world = B within 0.0035 mm at the nut, sear, trigger and lever pivots.
- **Position snapshot.** `data/cad_snapshots/2026-11-30_CAD-00_positions.json`: 211 components, Load (saved) and Preload (as solved). Baseline written up in `docs/cad/CAD-00_baseline_2026-11-30.md`.

Things found (all geometry read from the CAD, nothing measured):

| Finding | Numbers |
|---|---|
| The saved "Load" pose has the mechanism **stowed**, not at full draw | Rear pin (−19.178, 6.0), front pin (1.285, −4.113), crank R 86.400, L 125.400, α 7.01°. Matches CAD_CHANGES_2026-11-29 §1. |
| Preload is not a saved pose. It re-solves and the whole assembly shifts in x | Body dx = −231.72 mm vs Load, the same from a config switch and from a direct open. Handoff P frame says 5.24. Relative to the body it agrees: cam axle x_body = −68.258, as in HANDOFF §2. |
| Cause of the float | The only fixed components in PX2 are the virtual string parts. No structural part is fixed. |
| MirrorA. Cam: 6 broken concentric mates (error 48) | All on mirrored hardware (Mirror6X25, MirrorM4x12/Nut/Washer). This is the known UI open item. It shows in PX2 What's Wrong only in Preload (MirrorA. Cam-3, code 1, warning). |
| NutV2 Ø3 hole still at z 16.00 | The HANDOFF §2 nut-pivot discrepancy (sim uses z 17) is unchanged. |

## Acceptance
- **zip passes testzip: PASS.** `testzip()` = None on 157/157 entries. Shown by `python -I C:\PX2work\run\CAD.scratch\backup.py <zip>`, result in `CAD.scratch\backup_result.json`. The location deviates from the brief (see "What I did not do").
- **PX2 opened from the saved state (not a stale in-memory pose): PASS.**
  - `GetDocuments()` was [] before OpenDoc6. The open gave err 0 / warn 0, the document was not dirty, and the configuration was Load.
  - A second close-and-reopen gave identical transforms for all 211 components.
- **Baseline rebuild errors listed: PASS.** See `docs/cad/CAD-00_baseline_2026-11-30.md` § "Rebuild / What's Wrong baseline" and the JSON key `baseline_errors`.
  - Load: 0 errors.
  - MirrorA. Cam document: 6 × error 48.
  - Preload: 1 warning.
  - No rebuild was run, to avoid re-solving the mechanisms.

## Assumptions
- B landmark values are from HANDOFF §2 and the CAD lane brief: `assumed` reference constants, checked here against the CAD.
- The landmark pivot is taken as the Ø3 (Ø3.05 for PlateArm) cylinder with its axis along y nearest the B value.

## Alternatives considered
None needed.

## What I did not do or check
- **Backup location.** The backup is not in `OneDrive\PX2_backup_<date>_SW.zip`. Writing to the OneDrive root was denied by the auto-mode permission system, and CLAUDE.md forbids writes outside `C:\PX2work` and `OneDrive\PX2`. The zip is in `CAD.scratch`, which is local, unsynced and outside git. The denied command was a python zip script writing `C:\Users\gabri\OneDrive\PX2_backup_2026-11-30_CAD-00_SW.zip`. The supervisor should decide where CAD backups live before CAD-03, the first edit.
- No rebuild (EditRebuild3) was run; the error list is the state as loaded.
- I did not check whether each of PX2's 9 suppressed mates is config-intended, nor why IgliCoating-4 is suppressed.
- I did not export meshes or mass properties. That is CAD-01/02.
- The Preload transforms in the snapshot are a solver result, not a saved pose (flagged in the file).

## For the next lane
- `data/cad_snapshots/2026-11-30_CAD-00_positions.json` is not a `CadSnapshot` schema file. It is a position and transform record:
  - `load_saved_pose.components[name].{R_rowvec, T_mm}`, with world = p·R + T;
  - `frame_check`;
  - `baseline_errors`.
- **Preload: use body-relative coordinates.** Subtract body dx = −231.72 for the current solve. Do not use x_B = x_P + 5.24 on fresh CAD reads.
- **Grounding.** Fixing A. Slider-1 (or a body plate) in PX2 would stop the float. That is a CAD edit; it is proposed for CAD-03 or later and not done here.
- **"Load" means Load string and limb parts, mechanism stowed.** Full-draw poses must be set explicitly (CAD-01/02).
