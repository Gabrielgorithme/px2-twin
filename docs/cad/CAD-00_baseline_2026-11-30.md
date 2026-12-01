# PX2 CAD baseline, 2026-11-30 (task CAD-00, read-only)

No SolidWorks file was edited or saved. Every number here is read from the CAD (label: geometry read from the CAD, nothing measured; no physical test).
Machine-readable copy: `data/cad_snapshots/2026-11-30_CAD-00_positions.json`.

## Backup
- `C:\PX2work\run\CAD.scratch\PX2_backup_2026-11-30_CAD-00_SW.zip`, 157 files (*.SLDPRT/ASM/DRW under OneDrive\PX2, `~$` skipped), 56.4 MB, `testzip()` = None, sha256 `3c47140e7af16f58ce83e50ba00f46602e8706dc32173fe8b4dc4f208c8875e1`.
- It is not at `OneDrive\PX2_backup_*` as the lane brief asks: that write was denied by the permission system. CLAUDE.md also limits writes to `C:\PX2work` and `OneDrive\PX2`. Decision logged.
- Before the first edit task, CAD-03 needs a backup in a durable location. `CAD.scratch` is outside git and not synced.

## Open state
- SolidWorks 33.5.0. No document was open before (`GetDocuments()` = []), so nothing stale was in memory.
- `PX2.SLDASM` (mtime 2026-11-30 07:04:33) was opened with OpenDoc6: err 0, warn 0, 94 docs loaded. It opened in Load (the saved active configuration) and was not dirty after the open.
- Load is deterministic: a second close-and-reopen gave identical transforms for all 211 components (max |dT| = 0, |dR| = 0).

## Frame check (Load world vs B)
| Landmark | Ø3 hole axis in CAD (x, z) | B value | Residual |
|---|---|---|---|
| Nut pivot, NutV2-1 | (−185.9867, 16.0000) | (−185.99, 16.0) | 0.0033 |
| Trigger pivot, TriggerLeft-1 | (−215.8867, 6.0000) | (−215.89, 6.00) | 0.0033 |
| Sear pivot, Sear-1 | (−195.0898, 14.3135) | (−195.09, 14.31) | 0.0035 |
| Lever pivot, PlateArm-1 (Ø3.05) | (−229.8867, 6.0000) | (−229.89, 6.0) | 0.0033 |

Load world = B. The residuals are rounding in the B constants: the CAD x values end in .x867.
The NutV2 hole is still at z 16.00, i.e. N(0, −1.0). The open discrepancy in HANDOFF §2 (the simulator pivots the nut at z 17) is unchanged.

## Saved Load pose: mechanism stowed
The configuration called "Load" uses the Load limb and string parts, but its saved carriage and lever pose is **stowed**, not full draw:
- rear pin at (−19.178, 6.0); front pin at (1.285, −4.113), the end of the PinPaths R17 arc;
- crank pin at (−144.133, −4.549);
- crank R 86.400, midarm L 125.400, α 7.01°.

These match CAD_CHANGES_2026-11-29 §1 (R 86.4, L 125.4, α at stow 7.01°). A consumer that reads "Load" as "carriage at the nut" is wrong.

## Preload: not a saved pose, and the P frame does not hold
- Preload re-solves on every activation: the document is dirty right after `OpenDoc6(..., "Preload")`.
- Switching from Load and opening directly in Preload gave the same result. Every body part is shifted dx = **−231.72 mm** from Load.
  - Relative to the body, the geometry matches HANDOFF §2: cam axle (−299.978 + 231.72, 115.511) = (−68.258, 115.511).
  - The world offset does not match: the handoff's P frame (x_B = x_P + 5.24) is not reproduced.
- Cause: the only fixed components in PX2 are the virtual string parts. No structural part is fixed, so the assembly floats in x.
- Rule for the next lanes: read Preload geometry relative to a body landmark, never in world. Grounding A. Slider-1 is a CAD edit, left for CAD-03 or later.
- PX2 was closed without saving after each Preload read and reopened in Load (verified identical, see above).

## Rebuild / What's Wrong baseline
- PX2, Load: What's Wrong is empty and no top-level feature has an error.
- PX2, Preload: one entry, `MirrorA. Cam-3`, code 1 (swFeatureErrorUnknown, warning). It comes from the sub-assembly below.
- Mate errors, per assembly document (no rebuild run):

| Assembly | Mates | Errors | Suppressed mates |
|---|---|---|---|
| PX2 | 26 | 0 | 9: Concentric4, Concentric5, Concentric8, Concentric10, Parallel1, Coincident11, Parallel3, Coincident18, Parallel4 (config switching of limbs/strings, not checked one by one) |
| A. Arm | 26 | 0 | 0 |
| A. Slider | 97 | 0 | 2: Parallel6, Parallel7 |
| A. Handles | 43 | 0 | 0 |
| A. Riser | 46 | 0 | 0 |
| A. Cam | 19 | 0 | 0 |
| MirrorA. Cam | 15 | **6** (error 48, broken) | 0 |

- The broken MirrorA. Cam mates are all concentrics on mirrored hardware:
  - Concentric1: Mirror6X25-1 / MirrorLimbClamp-1
  - Concentric2: Mirror6X25-1 / MirrorExtLimbClamp-1
  - Concentric4: Mirror6X25-1 / MirrorLeftCam-1
  - Concentric5: MirrorLimbClamp-1 / MirrorM4x12-1
  - Concentric6: MirrorM4 Washer-1 / MirrorM4x12-1
  - Concentric7: MirrorM4 Nut-1 / MirrorM4x12-1
- This is the known open item "mirrored hardware copies in MirrorA. Cam (UI fix)" from the SKILL notes: fasteners and bearings are mirrored as opposite-hand copies. Fixing it needs the UI (Edit Mirror Components, step 2).
- Components: 211 in total, 9 suppressed per configuration. Load suppresses the Preload limbs and strings; Preload suppresses the Load ones. IgliCoating-2/-3/-4 are suppressed in both configurations. -2/-3 are explained in CAD_CHANGES_2026-11-29 §3. -4 is not mentioned there; not investigated.
- `GetConstrainedStatus` returns 3 (fully defined) for all 211 components. It is reported per parent sub-assembly, so it says nothing about the free mechanisms.
