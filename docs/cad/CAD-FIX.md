# CAD-FIX change log (2026-12-04): cam groove fillets restored, limb-tip end cap squared, the rest checked

Backup before the first edit (made by the orchestrator, checked: no PX2 part or assembly newer than it):
`OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-FIX_run2.zip`. Values are `measured` in SolidWorks 33.5 (nominal CAD).

## Done and saved

| Part | Feature | Change |
|---|---|---|
| LeftCam | Fillet4 (R1.49, 14 edges: concave corners of the primary string groove `Cut-Sweep2` and the H1 groove `Cut-Revolve2`) | **unsuppressed** with dependents (it had been suppressed by CAD-A's suppress/unsuppress probe of Cut-Revolve1, `defects_found.md` §1). Its stale face selection (1 face of the deleted `Cut-Sweep1`, read back as `None`) was **removed from the definition**: warning `swFeatureErrorFilletNoFace` (11) gone. No new feature, no sketch touched |
| LeftCam | result | What's Wrong empty, no feature error, no under-defined sketch. Volume 5986.126 → **6170.655 mm³**, mass 16.82 → **17.34 g** (7075-T6, 2810 kg/m³). Concave R1.49 faces 4 → **37**. `inventory_diff(before, after)`: clean (no line). Saved (`save_verified` ok) |
| MirrorLeftCam | (derived, rebuilt) | same: 6170.647 mm³, 17.34 g, 37 concave R1.49, zero errors. Saved |

Concave R1.49 count is 37, not the 58 before Run 2: the other 21 were on the old R28 cable groove (`Cut-Sweep1`), which CAD-A replaced by `Cut-Revolve3`; that groove carries its R1.49 corners in its own sketch (4 faces).

## Groove and string (checked)
- Strings and cables are Ø3.0 (TWIN-3, CAD-09). Grooves are 3.0 wide with R1.49 corners: 0.02 mm of flat bottom is left. A Ø3.0 cord seats on that flat with its centre 1.5 above the groove bottom, exactly where it sat on the square bottom (clearance to each corner arc 0.004 mm). So **the string and cable pitch radii, and the string path and lengths validated from CAD, do not change** (`measured` geometry; hand check).
- **Not yet checked:** PX2's in-context string parts (Load/Preload) follow cam edges. The groove's bottom corner edges are now fillet faces, so the string sketches must be rebuilt in PX2 and read for errors and for unchanged lengths. PX2 was not opened in this session.

## `flat_mill_check` on LeftCam (z set-up, list only: the cam is not a plate part, DESIGN_LOCK §6)
- 12 FAIL lines are Fillet4's R1.49 groove corners themselves: the grooves are cut with a form or ball cutter (as Cut-Revolve1/3's own R1.49 corners), which is the intended state.
- The four tiny sharp edges from the scan are still there and are listed, not edited: two 0.30 mm steps where the lug top (z 0.3) meets the primary lobe / H1 hub (already listed in CAD-A), and two 0.02 mm edges at the cable-groove ends (the 0.02 groove-bottom flat meeting the revolve's radial end faces; the cutter leaves the end rounded).

## Session 1 stop (SolidWorks hang, kept for the record)
A view-orientation call on LimbClamp (`ShowNamedView2` + zoom, `fast=False`) left SolidWorks not responding for more than 8 minutes. Session 2 hung again on LimbClamp (equation-manager reads plus `inventory`) and changed nothing. Session 3 opened LimbClamp alone and used only `part_check`, volumes, `sketch_describe` and a feature face count (coordinator limits, 04:15). No call ran longer than 55 s.

## Session 3: LimbClamp end cap (saved)
Backup for this round: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-FIX_run2_round3.zip` (04:22). LimbClamp was unchanged since it.

**Edit (originating sketch only, `EndWallSketch`, used by `EndWall` x 0…3 in Default and `EndWallLower` x 17…20 in Lower):**

| | Before | After |
|---|---|---|
| Profile top (open, spacer end) | `Arc2` R2.55 convex half-circle, centre z +12.45, tangent to the slot walls: two zero-angle tips in the opening above it | flat top `Line5` at **z 11.95**, two **concave R2.0** corners `Arc3`/`Arc4`, centres (y ±0.55, z 13.95), tangent to the walls (`Line3`/`Line4`, y ±2.55, z 12.45…13.95) and to the top |
| `Arc2` | profile | **construction**: it keeps `D2` (24.9, centre to centre) and its equation to Sketch1, so no equation is touched |
| New dimensions | – | `D4` = R2.0 (Arc3, Arc4 equal), `D5` = 0.5 from the `Arc2` centre to the top line: the top follows the slot length through the existing equation |
| Sketch state | fully defined | **fully defined** (`sketch_describe`), real lines and arcs only |
| U-bottom end (`Arc1`, `D1`, `D3`) | – | unchanged |

Note: the session 2 plan called the top arc `Arc1`. It is `Arc2` (centre z +12.45, the convex face `find_faces` returns on `EndWall`); `Arc1` is the U-bottom end at z −12.45.

**Result (`measured`):**

| Check | Before | After |
|---|---|---|
| Volume, Default | 4542.335 mm³ (12.764 g) | **4509.193 mm³ (12.671 g)**: −33.14 mm³, equal to the hand value (opening area 12.764 − 1.717 = 11.047 mm² × 3 mm) |
| Volume, Lower | not read | 4509.267 mm³ |
| `EndWall` faces | 3 (floor, convex R2.55 top, …) | 5 (floor, flat top, two concave R2.0, …) |
| Concave R2.0 faces | 0 | 2 per configuration, axis along x (Default x 0…3, Lower x 17…20) |
| What's Wrong, feature errors, under-defined sketches | none | **none, both configurations** |
| MirrorLimbClamp | 4542.267 | **4509.125** mm³, clean, saved (it updated only with LimbClamp open: then `ForceRebuild3`) |
| `SDSliderTest\MirrorLimbClamp1` | 4542.271 | **4509.129** (Lower) / 4509.125 (Default), clean, saved |

**Machining (hand check, confirmed in session 4 by `flat_mill_check` on scratch copies: x set-up 1 FAIL before and after, the pre-existing half-bore; see the handoff):** the opening above the cap is cut along x in the set-up that already profiles the slot. Its internal corners are R2.0 ≥ R1.1, so the slot's Ø4 end mill forms them (L/D 5 over 20 mm). The convex round between two walls (the checker's blind spot in `defects_found.md` §2) no longer exists. No new set-up. The part's other two set-ups (z: R3.025 axle half-bore; y: holes) are Gabriel's pre-Run-2 geometry and are listed, not redesigned (handoff decision 4).

**Function (hand geometry, `simulated`):** the cap floor at x 3 (the limb's axial stop, STR-08 T3) keeps 136.5 of 147.6 mm² of limb end-face bearing (−7.6 %; the 30 mm CAD limb covers the whole floor): 367 N worst gives 2.49 → **2.69 MPa** bearing on 7075-T6. STR-08's 3.7 MPa (AS-SIZE row 65, twin) is on 100 mm², a 20 mm strip: not changed by this edit and still the conservative figure. The wall's bending span (5.1 between walls, 3.0 thick) is unchanged, so AS-SIZE row 64 (15 MPa, margin 18) stands. Clearance from the new corner to the spacer leg tips (R0.5 at y ±2.05, z 14.708): **0.41 mm**. The tip location (slot, U-bottom, holes) and TIP-PIN's room (x 3…20) are untouched.

## PlateSliderV3 Fillet1 (checked, no edit)
`Fillet1` R3.5 has 1 edge, no error; its one face is concave at (−4.6, −7.0). The rear end is now the R4.75 arc of `Boss-Extrude1` (centre x 6.11, body max x 10.86): the two rear corners the old 3-edge fillet rounded no longer exist. CAD-C logged it (`docs/cad/CAD-C.md` line 17). Volume 682.69 mm³, clean. Nothing to fix.

## PX2: strings and nothing moved (read, not saved)
PX2 was opened (it opened in Load, needing a rebuild), positions were snapshotted, then `ForceRebuild3` ran with the new cam and clamps (53 s), and positions and strings were read again. Preload: switched (no rebuild pending after the switch), snapshotted, force-rebuilt (54 s), read again.

| | Load | Preload |
|---|---|---|
| Components moved (224, tol 1e-7) | **none** | **none**; `MirrorA. Cam-3/MirrorM4x12-9…12` were re-created by `MirrorComponent1` as `-17…20`: same place relative to MirrorLimbClamp-1 and MirrorExtLimbClamp-1, equal to Load to 0.001 mm |
| Primary string path (Sketch2) | 351.2656 → 351.2656 mm | 372.6741 → 372.6741 mm |
| Secondary cable paths | 133.9388 / 55.6854 unchanged; volume 4090.293 unchanged | 88.8908 / 53.1872 unchanged; volume 6609.097 → 6609.403 mm³ (+0.31 mm³, the swept body meets the restored groove fillet; the path is unchanged) |
| What's Wrong | MirrorA. Cam-3 (warning), LoadPrimaryString, LoadSecondaryString (warning) | MirrorA. Cam-3 (warning), PreloadPrimaryString |

The What's Wrong lists are the same as CAD-D4's (`2026-12-04_CAD-D4_latch.json`, `rebuild`): the string errors are CAD-A3's, not this task's. PX2 was **closed without saving**: the force rebuild flags every component dirty (about 100 files) and nothing in the assembly changed. No PX2 file other than LimbClamp, MirrorLimbClamp and `SDSliderTest\MirrorLimbClamp1` is newer than the round-3 backup (checked with `find -newer`).

## STEP exports (after the last save)
`OneDrive\PX2\STEP\LimbClamp.step` (134 kB), `OneDrive\PX2\STEP\LeftCam.step` (552 kB). Snapshot: `data/cad_snapshots/2026-12-04_CAD-FIX_fixes.json`.
