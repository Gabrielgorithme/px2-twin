# CAD-FIX handoff (session 1, stopped: SolidWorks stopped answering)

Change log: `docs/cad/CAD-FIX.md`. Backup: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-FIX_run2.zip`.

## Per defect
| Defect (`docs/cad/toolbox/defects_found.md`) | State |
|---|---|
| §1 LeftCam / MirrorLeftCam Fillet4 suppressed | **fixed and saved**: volume 5986.126 → 6170.655 mm³, concave R1.49 4 → 37, inventory_diff clean, zero errors |
| §2 LimbClamp end cap | not started (SolidWorks hang) |
| §3 PlateSliderV3 Fillet1 3 → 1 edges | not started |
| §3 Sear, NutV2, LeftCam Fillet8/9 | deliberate and logged by their tasks: nothing to do |
| §4 plate findings | CAD-R's scope (defects_found §4) |

## Validated number touched
- **Cam mass 16.82 → 17.34 g (+3.1 %, `measured` CAD).** Inputs that used 16.82 g (AS-SIZE, BAL moving masses, twin) are low by 0.52 g per cam. The groove geometry the string runs on is unchanged (see change log).

## For the next session
1. Open PX2 and check the in-context string parts after the cam change (errors, string lengths unchanged); snapshot both configurations.
2. LimbClamp end cap: the end wall (EndWall / EndWallLower, a −3 … 0) ends in a convex R2.55 half-circle tangent to the two slot walls at the open (spacer) end: tangent cusps no flat end mill reaches. Read the spacer's extent in a before choosing between a square end with R ≥ 1.1 corners and a full-width end wall.
3. Avoid `ShowNamedView2` / zoom with `fast=False` in a script: that call hung SolidWorks in this session.

## Decisions
1. **Fillet4 restored by unsuppressing it and dropping its dead face reference, not by a new fillet.** Alternative: a new fillet on the same edges. Rejected: DESIGN_LOCK §6 (edit the originating feature, no patch). The 14 edges are the intended ones (both adjacent faces from Cut-Sweep2 or Cut-Revolve2).
2. **The 0.30 mm lug steps and 0.02 mm groove-end edges are listed, not edited.** The cam is not a plate part (DESIGN_LOCK §6); they are cutter-formed in practice.
