# GAB-CAM-EDIT: CAM-FLOOR's cam floor-end re-shape applied to Gabriel's LeftCam and MirrorLeftCam (Gabriel 12-20 ~13:40)

Added 2026-12-20 by the coordinator. Tier 1, `needs_sw: true` (the local SolidWorks; his OneDrive\PX2 files are on this
PC), after CAM-FLOOR. Until 12-20 ~13:40 this id was a manual placeholder ("Gabriel edits his cams himself"); it is now a
worker task that SAVES his CAD, but only the edit below. The id is kept so CAD-RESYNC-1220's dependency stays as it is.

## Gabriel's approval
- The shape: "Re-shape + Koyo (Recommended)", 12-20 ~09:05, his answer to MARGIN-SWEEP's card
  (`run2/lock/2_build.md`, the "Cam floor-end re-shape + Koyo cam bearing" entry): re-shape the cam floor end (R0.5
  foot, ramped floor end, string >= 1.0 mm) in a cam study. CAM-FLOOR did that study on a Winder copy and ended with 7
  edit steps and a picture (`docs/handoffs/CAM-FLOOR.md`, "Steps for Gabriel"; `docs/cards/CAM-FLOOR_steps.png`).
- Who applies it, 12-20 ~13:40, verbatim: "Why would I do this myself when I built this whole automatic CAD setup?
  If there's no reason have a worker do it". This replaces "Gabriel edits his cams himself ... his cam is never saved by
  a task" of the 09:05 entry, for this edit only (`run2/lock/2_build.md`, 12-20 ~13:40 entry).

## The edit (only this; part coordinates in mm, +z = string side)
CAM-FLOOR's "Steps for Gabriel", **as written**, steps 1-7: LeftCam (roll back below `Fillet_FloorDrop_R02`; edit
`Sketch_FloorDrop` D2 1.52 -> 1.0396, D4 1.602922 -> 1.424570, D3 0.674398 -> 0.496046, D5 15.699078 -> 16.145127;
new `Sketch_FloorRamp` on the lobe wall face with the 30 deg ramp and R0.5 foot, fully defined as listed;
`Cut_FloorRamp_R05` blind 1.0 mm away from the lobe; roll to the end; re-pick `Fillet_StepCorner_R02`'s 3 edges, R0.2),
then MirrorLeftCam (open, rebuild, save). Read the handoff's step text for each value and check; this list is a summary.
The intermediate checks are part of the steps: volume with the bar after step 2 = 6240.30 mm³ (from 6240.26); after
step 3 = 6240.27 mm³ (a cut into the lobe would remove about 0.6 mm³).

Reference, read only: CAM-FLOOR's edited copy `C:/PX2work/sw_jobs/CAM-FLOOR/LeftCam_FLOOR.SLDPRT` on Winder, its
`inv0.json` / `inv1.json` (before / after inventories: fetch them with `run2/coord/winder_sw.py fetch CAM-FLOOR ...`),
and the STEP `docs/fe/inputs/LeftCam_FLOOR_rampdown.step`. Use Winder only to read those; the edit runs on the local
SolidWorks.

## How (SEAR-BACKER's pattern, `run2/lock/6_solidworks.md` in full, CAD toolbox recipe)
1. **Backup first**: zip `Components/LeftCam.SLDPRT` and `Components/MirrorLeftCam.SLDPRT` to
   `C:/Users/gabri/OneDrive/PX2/_archive/GAB-CAM-EDIT_before_<date>.zip` (path and SHA-256 in the handoff), and an
   inventory of his CAD folder (size, mtime, SHA-256 of every file) before.
2. **CAD read-back first** (DESIGN_LOCK "CAD read-back first"): LeftCam SHA-256
   `d5ce3f0bbc2d3ce933d5387c15fdb64a9a1f4504b3ffc0d59e922d006b6333d2`, MirrorLeftCam
   `159162db7893c824b056466390fd8b83e966d7afe8cc56260f4e019d88fa8587` (both 12-14 23:28; = CAM-FLOOR's read); LeftCam
   6240.447 mm³, 17.536 g, one body, 238 faces, 0 rebuild errors, last features as CAM-FLOOR lists, `Sketch_FloorDrop`
   dims as in step 2's "old" values, `Fillet4` 14 edges. Toolbox `inventory` and `fillet_record` before the first edit.
   If anything differs: no edit, park `needs_human` with one picture.
3. **Apply steps 1-7** inside `quiet()`, saving after each feature (6_solidworks). `sketch_audit` before and after;
   `Sketch_FloorRamp` and the edited `Sketch_FloorDrop` end fully defined with CAM-FLOOR's design-intent dimensions and
   relations (no auto-dimensioning).
4. **Checks before the final save of each file** (acceptance below), then `part_check`, `inventory_diff` against the
   before-inventory, `flat_mill_check` is not required (the cam is not a plate part; say so), `save_verified`, STEP
   export after the last save.
5. **Read back from disk after save**: SHA-256 of both files, LeftCam volume / mass / faces / bodies / rebuild errors /
   `Fillet4` edge count, MirrorLeftCam volume and rebuild errors. Inventory diff of his CAD folder: only LeftCam and
   MirrorLeftCam changed (plus a STEP under `STEP/` if the recipe writes one there).
6. **Same as the copy**: compare the saved LeftCam with CAM-FLOOR's copy (volume to 0.002 mm³, face count, toolbox
   inventory against the copy's `inv1.json`, and the new faces' positions from the STEP export against
   `LeftCam_FLOOR_rampdown.step` over CAM-FLOOR's floor-end box x -2.4..-0.5, y 15.0..17.0, z 0.2..1.2). If they match,
   **no FE re-run**: CAM-FLOOR proved this shape on the identical copy; cite its numbers (floor-end u 0.928 -> 0.810,
   part max 0.899, string gap >= 1.032 mm, simulated). If the saved geometry differs from the copy while the numbers
   below hold, say exactly where and park `needs_human` with a picture: the coordinator decides on an FE re-run.
7. **cad_sync** for the two saved parts per `docs/cad/CAD-RESYNC.md` steps 1-2 and 4, as SEAR-BACKER did: stale list
   before and after (`python -m px2_twin.cad_stale --parts LeftCam MirrorLeftCam --json`),
   `python -m tools.cad_sync cosmetic --task GAB-CAM-EDIT --no-step --no-mesh` (a refusal is committed under
   `data/cad_sync/pending/`), the accept and `pending --close` commands written in the handoff for the coordinator,
   never run. The full resync (new mesh set, field export, derived rows) is CAD-RESYNC-1220's, not this task's.
8. **Picture**: `docs/cards/GAB-CAM-EDIT_floor.png`, the floor end of the saved LeftCam before / after (cheap: read from
   the two CAD states or the STEP exports, the same view as `docs/cards/CAM-FLOOR_steps.png`).
9. Change log `docs/cad/GAB-CAM-EDIT.md`, snapshot `data/cad_snapshots/2026-12-20_GAB-CAM-EDIT.json`, handoff
   `docs/handoffs/GAB-CAM-EDIT.md` (plain summary first, the steps as applied with old -> new values, the read-back,
   the copy comparison, the cad_sync commands, `## Decisions`).

## Acceptance (the copy's numbers, measured in CAD)
- LeftCam: **6240.45 mm³ (6240.453)**, **17.536 g**, **242 faces**, **one body**, **0 rebuild errors**, What's Wrong
  empty, **`Fillet4` 14 edges** (R1.49, before and after), `Fillet_StepCorner_R02` 3 edges, every other fillet keeps
  its edge count, **every new or edited sketch fully defined**.
- `inventory_diff` against his file = CAM-FLOOR's diff: `plane faces 71 -> 70, cylinder faces 98 -> 97, concave R0.200
  faces 8 -> 7`, the rest as the copy's `inv0.json` -> `inv1.json`. **Nothing else on the cam changes.**
- MirrorLeftCam rebuilt and saved: about **6240.45 mm³** (it read 0.007 mm³ under LeftCam before), 0 rebuild errors.
- Gabriel's CAD inventory: only LeftCam and MirrorLeftCam changed; no assembly or other part saved.

## If a step fails or a number misses
Stop, restore both files from the backup zip (show the SHA-256 back to the step-2 values), and park `needs_human` with
one cheap picture and the step that failed. **Do not improvise a different shape** (no other angle, radius, depth or
edge set): the shape is the one CAM-FLOOR proved and Gabriel approved.

## Out of scope (say so, do not fix)
- FE fields, twin cam rows, meshes and derived files that the save makes stale: CAD-RESYNC-1220 covers them (it depends
  on this task). List them from the stale list.
- The Koyo bearing (HW-LIST6, no CAD change), the cam's other spots (R4.5 top edge, H1 root), the RightCam side if it is
  not MirrorLeftCam's MirrorStock.

## Rules
`run2/lock/6_solidworks.md` in full and `run2/lock/2_build.md` (cam entries). No limit lowered, no check redefined,
numbers labelled simulated / measured in CAD / assumed. If SolidWorks stops answering: stop at once, `needs_human`.
