# GAB-CAM-EDIT: cam floor-end re-shape applied to Gabriel's LeftCam and MirrorLeftCam

## Plain summary

**Done: Gabriel's LeftCam now has CAM-FLOOR's re-shaped floor end** (a 30° ramp running down into an R0.5 foot, in
place of the 0.2 mm step with its R0.2 foot), applied as CAM-FLOOR's 7 steps say, and MirrorLeftCam follows it.
Both files were backed up first, read back before the edit (identical to what CAM-FLOOR read), and read back from
disk after the save.

- **The saved LeftCam is the copy CAM-FLOOR proved, to the last number** (measured in CAD): 6240.453 mm³, 17.536 g,
  one body, 242 faces, 0 rebuild errors, Fillet4 14 edges, every sketch fully defined. Its whole toolbox inventory is
  identical to the copy's, and its STEP matches the copy face for face over the floor end. So **no FE re-run**:
  CAM-FLOOR's numbers hold (simulated, 190 gr shot): floor-end fatigue share 0.928 → 0.810, whole cam 0.899 (the R4.5
  window corner top edge now governs), string gap ≥ 1.032 mm (limit 1.0).
- **MirrorLeftCam** rebuilt and saved: 6240.446 mm³ (0.007 under LeftCam, as before), 0 rebuild errors.
- **Nothing else in his CAD changed**: of 301 CAD files, only LeftCam.SLDPRT and MirrorLeftCam.SLDPRT differ.
- **The twin and studies are now behind on the cam** (stale list below): that is CAD-RESYNC-1220's job. The `cad_sync`
  read for the two parts is committed, and the accept commands are written below for the coordinator.

Picture: `docs/cards/GAB-CAM-EDIT_floor.png` (side view of the floor end, before / after from the STEPs, with
CAM-FLOOR's copy dotted on top of the after line).

![floor](../cards/GAB-CAM-EDIT_floor.png)

## Backup
- `C:/Users/gabri/OneDrive/PX2/_archive/GAB-CAM-EDIT_before_2026-12-20.zip`, SHA-256
  `e4660270d7931b41eef3b14bdcadb87c9606d8e5f8e4b7e0339bea6ea611a9e7`, holds `Components/LeftCam.SLDPRT`
  (d5ce3f0bbc2d3ce933d5387c15fdb64a9a1f4504b3ffc0d59e922d006b6333d2) and `Components/MirrorLeftCam.SLDPRT`
  (159162db7893c824b056466390fd8b83e966d7afe8cc56260f4e019d88fa8587); testzip clean. Made before any SolidWorks call
  that could write. The run's own zip `_backups/PX2_backup_2026-12-20_GAB-CAM-EDIT_run2.zip` is there too.
- Inventory of his CAD folder before (every .SLDPRT/.SLDASM/.SLDDRW/.STEP outside `_archive*`, `_backups`: size,
  mtime, SHA-256): 301 files.

## Read-back before the edit (measured in CAD) = CAM-FLOOR's
LeftCam SHA-256 d5ce3f0b...6333d2, MirrorLeftCam 159162db...a8587 (both 12-14 23:28); LeftCam 6240.447 mm³,
17.536 g, one body, 238 faces, 0 rebuild errors, What's Wrong empty, `sketch_audit` empty, last features
`Sketch_LedgeFill`, `Boss_LedgeFill_45`, `Fillet_LedgeFillEnd_R04`, `Fillet_FlankWall_R01`; `Sketch_FloorDrop` D2 1.52,
D3 0.674398, D4 1.602922, D5 15.699078; Fillet4 14 edges. Toolbox `inventory` identical to CAM-FLOOR's `inv0.json`
(fetched from Winder with `winder_sw.py fetch CAM-FLOOR`). `fillet_record` taken. All matched, so the edit went ahead.

## Steps as applied (old → new)
1. Rollback bar to before `Fillet_FloorDrop_R02`.
2. `Sketch_FloorDrop`: D2 1.52 → **1.039615**, D4 1.602922 → **1.424570**, D3 0.674398 → **0.496046**, D5 15.699078 →
   **16.145127**. Volume with the bar there **6240.256 → 6240.303 mm³** (copy 6240.26 → 6240.30). Sketch still fully
   defined. Saved.
3. New `Sketch_FloorRamp` on `Boss-Extrude7`'s wall face (normal (0.928524, −0.371274, 0)); sketch frame identical to
   the copy's. Vertical line t 0 from z 1.3 to 0.6, ramp 30° below horizontal to (14.556961, 0.466987), arc R0.5 centre
   (14.806961, 0.9) tangent to it and to the z 0.4 line, z 0.4 line to 14.906961, vertical up to 1.3, back along z 1.3.
   Fully defined with the copy's dimensions and relations (R0.5, 14.326576, 1.3, 0.4, 0.580385, 120°, 0.7; 2 vertical,
   2 horizontal, 2 tangent). `Cut_FloorRamp_R05` blind 1.0 mm toward the window. Volume with the bar there
   **6240.303 → 6240.267 mm³** (copy 6240.27). Saved. (First try cut toward the lobe, 6239.817; flipped in place before
   any save, see Decisions.)
4. Rolled to the end: `Fillet_FloorDrop_R02` rebuilt by itself (1 edge, R0.2, the tangent chain up the foot and ramp).
5. `Fillet_StepCorner_R02` (in error, its edges gone): R0.2 kept, its 3 edges replaced by the step-5 edges, each found
   within 0.0002 mm of the copy's: ramp top edge at z 0.6 (−1.286, 15.943) → (−1.417, 15.996); up the floor-drop round
   (−1.417, 15.996, 0.6) → (−1.603, 16.070, 0.831); vertical (−1.603, 16.070) z 0.831 → 1.1.
6. Check: no error, one body, **6240.453 mm³, 17.536 g, 242 faces, Fillet4 14 edges**. Saved. STEP exported after the
   save to `scratch/gce/LeftCam_GAB-CAM-EDIT.step` (not in his `STEP/` folder).
7. MirrorLeftCam opened (it had already followed LeftCam on load: 6240.446 mm³, 242 faces), rebuilt, saved.

Change log with every value: `docs/cad/GAB-CAM-EDIT.md`. Record: `data/cad_snapshots/2026-12-20_GAB-CAM-EDIT.json`.

## Read-back after (from disk, files closed and reopened read-only; measured in CAD)
| | before | after | acceptance |
|---|---|---|---|
| LeftCam SHA-256 | d5ce3f0b...6333d2 | ff360b5a9e8a5257a40108df2a369cfd5d8b2346c257f96d08c0f2fd325e89ae | changed |
| LeftCam volume | 6240.447 mm³ | **6240.453 mm³** | 6240.453 ✓ |
| LeftCam mass | 17.536 g | **17.536 g** | 17.536 ✓ |
| LeftCam faces / bodies | 238 / 1 | **242 / 1** | 242 / 1 ✓ |
| rebuild errors / What's Wrong | 0 / empty | **0 / empty** | ✓ |
| Fillet4 | 14 edges R1.49 | **14 edges R1.49** | ✓ |
| Fillet_StepCorner_R02 | 3 edges | **3 edges R0.2** | ✓ |
| under-defined sketches | none | **none** | ✓ |
| MirrorLeftCam SHA-256 | 159162db...a8587 | 5da382c8493b253254637732dabd756aabc4d13f19f502c991a4b58906dde897 | changed |
| MirrorLeftCam volume / errors | 6240.440 / 0 | **6240.446 mm³ / 0** | ~6240.45 ✓ |

- `inventory_diff` (before → after): `plane faces 71 -> 70`, `cylinder faces 98 -> 97`, `concave R0.200 faces 8 -> 7`:
  CAM-FLOOR's three lines, nothing else. The after-inventory equals the copy's `inv1.json` entry for entry.
- His CAD folder after: 301 files, **299 identical; changed only `Components/LeftCam.SLDPRT` and
  `Components/MirrorLeftCam.SLDPRT`**; none added or removed (re-checked after the `cad_sync` read: unchanged).

## Same as CAM-FLOOR's copy → no FE re-run
STEP of the saved LeftCam against `docs/fe/inputs/LeftCam_FLOOR_rampdown.step` (gmsh/OCC, `scratch/gce/stepcmp.py`):
286 faces each, volume 6240.5059 mm³ each (OCC), and the 19 faces touching the floor-end box x −2.4..−0.5,
y 15.0..17.0, z 0.2..1.2 all pair up by type, area and centroid; worst area + centroid difference 1e-5. Together with
the identical inventory (volume to 0.001 mm³, every face and radius count), the saved geometry is the copy's.
CAM-FLOOR's results therefore apply unchanged (simulated, CalculiX, 190 gr shot, `docs/cam_floor/factors.json`):
floor end u 0.928 → 0.810; cam part max 0.899 at the R4.5 window corner top edge (margin 10.1 % to the fatigue
limit); dry fire floor end 703 → 617 MPa (local yield mark accepted by the lock, as before); string gap ≥ 1.032 mm
against 1.0 (margin 0.032 mm, unchanged by this edit).

## cad_sync (docs/cad/CAD-RESYNC.md steps 1-2 and 4)
**Stale list** (`python -m px2_twin.cad_stale --parts LeftCam MirrorLeftCam --json`):
- before (run on the two backup files, Decision 4): `"stale": []` for LeftCam / MirrorLeftCam.
- after the save (and again after the `cad_sync` read, unchanged), exit 1, four live rows behind on the two cams:
  - `data/cad_sync/reference.json` (guard reference; LeftCam, MirrorLeftCam changed);
  - `data/cad_exports/2026-12-14_TWIN-MESH_cam` (cam mass properties, read by `px2_twin/core/masses.py`);
  - `data/meshes/px2_2026-12-20` (the twin's mesh set and FE part map);
  - `docs/cad/CAD-RESYNC-1219/cad11_reread_2026-12-20` (LeftCam re-read, LeftCam only).
  All four are CAD-RESYNC-1220's (spec, out of scope). `pending` before the read: SEAR-BACKER's two open refusals.

**Read**: `python -m tools.cad_sync cosmetic --task GAB-CAM-EDIT --no-step --no-mesh` (PX2 Load opened from disk,
rebuild OK, What's Wrong empty, 120 parts / 240 instances in 391 s; "CAD read-only: 178 SolidWorks files, size and time
identical before and after"). Record `data/cad_sync/pending/2026-12-20_sync.json`.
- **LeftCam and MirrorLeftCam pass the guard**: mass 17.535 → 17.536 g (+0.001 %, within 1 %), listed under "changes
  that do not touch a sim input". Nothing about the cams is refused.
- **REFUSED** on 7 parts, parked as `data/cad_sync/pending/2026-12-20_sync.pending.json` (committed): BackerBar7075
  (absent), M4x14 (A. Cam, 0.0000 mm moved, rotation 2.37e-02 about its own axis), SearNeedle (2.933 mm),
  SearSpring (0.300 mm), SearSpringSpacerA/B and StopBlock98A (mass). These are **exactly the 7 parts of SEAR-BACKER's
  open refusal** `2026-12-20_searbacker2.pending.json` (its saves of 12-20, not this task's); its handoff already
  carries their accept commands. Nothing in this refusal comes from the cam edit.

**Commands for the coordinator (not run here):**
```
python -m tools.cad_sync accept LeftCam MirrorLeftCam --by GAB-CAM-EDIT --record data/cad_sync/pending/2026-12-20_sync.json
# after SEAR-BACKER's accepts (docs/handoffs/SEAR-BACKER.md: accept BackerBar7075 StopBlock98A SearSpringSpacerA
# SearSpringSpacerB SearSpring / accept SearNeedle M4x14, record 2026-12-20_searbacker2.json) and its pending --close:
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-20_sync.pending.json --by GAB-CAM-EDIT
```
The cam accept is safe on its own: the shape is CAM-FLOOR's FE-proved copy (above), and the cams were not refused.
The mesh set, the TWIN-MESH cam export and the CAD-RESYNC-1219 re-read stay behind until CAD-RESYNC-1220.

## Out of scope (left for CAD-RESYNC-1220)
The rows the stale list names (guard reference, the TWIN-MESH cam mass export, the 12-20 mesh set, CAD-RESYNC-1219's
LeftCam re-read) and the STEP files in Gabriel's `STEP/` folder. The Koyo bearing (HW-LIST6) and the cam's other spots
are untouched.

## Decisions
1. **D2 = 1.039615, not the rounded 1.0396 of the step text.** The step moves the back edge 0.480 mm along the wall;
   the copy's sketch holds 1.039615 (1.52 − 0.480385), and `Sketch_FloorRamp`'s 0.580385 (= 0.1 + 0.480385) puts the
   R0.5 foot's end exactly on that corner. Using the copy's full value keeps the two sketches meeting at one point, as
   on the copy; 1.0396 would leave a 0.000015 mm step. Alternative: the rounded text value. Chosen: the copy's, which
   is what the acceptance numbers come from.
2. **Cut direction: flipped after the first try.** `FeatureCut4` with default arguments cut toward the lobe
   (−0.486 mm³ instead of −0.036 mm³); step 3's own check catches exactly this. I reversed the direction in the same
   feature (the copy's `ReverseDirection = True`) before any save, and the check then matched (6240.267). This is the
   step as written, not another shape, so no restore was needed.
3. **STEP export kept out of his `STEP/` folder** (in the worktree's ignored `scratch/gce/`). The spec allows one there,
   but his folder then shows only the two cam files changed, and the twin's STEP set is CAD-RESYNC-1220's.
4. **Stale list "before" taken from the backup.** I ran `cad_stale` after the edit only, so the "before" list was run
   with `--cad` pointing at the two files extracted from the backup zip (`scratch/gce/cad_before`): nothing stale for
   LeftCam / MirrorLeftCam, which is what the read-back hashes (= the rows' recorded hashes) say.
5. **No FE re-run**: the saved geometry is the copy's (above), as the spec's step 6 asks.
6. `flat_mill_check` not run: the cam is not a plate part (spec step 4).
