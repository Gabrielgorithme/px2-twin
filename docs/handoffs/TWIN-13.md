# TWIN-13 handoff: the current CAD in the 3D twin (mesh set `px2_2026-12-04`)

**Outcome.** PX2.SLDASM was exported, Load configuration, to `OneDrive\PX2\STEP\PX2_2026-12-04.STEP`: a new file,
15 953 046 bytes, AP214, sha256 `52f4360a…a418e`. Nothing in the CAD was edited or saved. The pipeline gives 214
parts, frame check **PASS (0.0001 mm)**. The part map for build `p2_pick` animates 9 of the 10 rigid parts within
0.5 mm, the 4 limbs and the strings. The **trigger** stays static, with its reason (section 4).
`?build=p2_pick` loads the new set and its badge reads "matches this build". The pose check is **0.033 mm** (≤ 1.0): simulated full-draw axle (−65.0818, 84.9961) against the mesh axle (−65.0865, 84.963).
The preset view (`cad_baseline`) keeps the 2026-11-15 set, which is the geometry it simulates. Any set is
selectable with `?mesh=<id>`. How to repeat: `docs/cad/TWIN-13_export.md`.

Labels: positions and outlines are `measured from CAD` (SolidWorks API or the STEP tessellation). The full-draw
axle is `simulated` (p2_pick). The material classes are `assumed` (name rules). Nothing is measured on a part.

## 1. SolidWorks (read-only)

- The session had PX2 open with about 100 documents flagged dirty (an in-memory rebuild by an earlier session).
  It was closed **without saving** and PX2 reopened from disk (`OpenDoc6`, Load; load warning `NeedsRegen`), then
  `EditRebuild3`.
- What's Wrong after the rebuild: `LoadPrimaryString^PX2-1` **error**; `LoadSecondaryString^PX2-1` and
  `MirrorA. Cam-3` warnings. All three predate this task and are on record (CAD-A2 §"PX2", CAD-D1, CAD-FIX: the
  in-context string sweeps dangle; CAD-A3 redraws the strings). No other error, so the export went ahead
  (decision 1). Effect: the primary string has no body in the STEP (section 4).
- Export: `export_step` (SaveAs3 with the Copy option, AP214); the document kept its path. Then everything was
  closed without saving. PX2 was opened read-only twice more: once to read the 6X25 axle (section 2), once,
  without the assembly, to read the LeftCam / MirrorLeftCam faces (`OpenDoc6` read-only option).
- **CAD files unchanged.** All 147 `*.SLDPRT / *.SLDASM` under Assemblies, Components, Fasteners and Bearings have
  the same size and modification time before and after (`diff` of the two listings: identical). Newest file in
  each folder, before = after: Assemblies `PX2.SLDASM` 2026-12-04 09:20:55; Components `SafetyStopBolt.SLDPRT`
  09:02:29; Fasteners 2026-12-03 09:11:59; Bearings 2026-12-03 09:11:13.

  | Folder | Folder mtime before | after |
  |---|---|---|
  | Assemblies | 2026-12-04 07:16:33 | 09:59:52 |
  | Components | 2026-12-04 07:16:35 | 09:59:52 |
  | Fasteners | 2026-12-03 09:11:13 | 2026-12-03 09:11:13 |
  | Bearings | 2026-12-04 07:16:35 | 09:59:52 |

  The folder times moved because SolidWorks creates and deletes its `~$` lock files when it opens and closes
  documents. The file list is the check.

## 2. Mesh set

`python -m tools.mesh_pipeline --step …\PX2_2026-12-04.STEP --id px2_2026-12-04 --snapshot data/cad_snapshots/2026-12-04_TWIN-13_export.json --build p2_pick`

- 214 parts, 264 437 faces. `px2.glb` 7.5 MB, `parts.json` 88 kB. Served copy in sync (`--check-mirror`).
- **Frame check.** The default reference (the frozen `2026-11-29_baseline`, axle (−69.259, 47.317)) gives FAIL
  by 37.88 mm, because CAD-A2 moved the Load axle to the pick's full-draw pose. The reference is now measured in
  SolidWorks this session: `A. Cam-1/6X25-1` axis at (−65.0866, 84.9630) mm, centre z 23.317
  (`2026-12-04_TWIN-13_export.json`). The mesh gives (−65.087, 84.963): **0.0001 mm, PASS** (tolerance 0.05
  unchanged). CAD-A2 measured (−65.0865, 84.963) and simulated (−65.0811, 84.9657) for the same axle (decision 2).
- The STEP's top product is named after the file (`PX2_2026-12-04`). The pipeline now treats the root product
  as `PX2` whatever its name. It used to make a spurious `asm:PX2_2026-12-04` group.
- Material rules for the CAD-D5 parts (CAD-D5 §3): StopPin2x24, SafetyStopBolt, DetentWire, TriggerPlunger,
  TriggerSpring and SearSpring are steel; EccentricBush is aluminium. Nothing changes for the 11-15 set (checked
  on its manifest). `parts.json` is now written with LF; the committed 11-15 file stays as it is (CRLF).

## 3. Part map

`python -m tools.twin_partmap --mesh px2_2026-12-04 --build p2_pick --cam-faces data/cad_exports/2026-12-04_TWIN-13_raw/twin13_cams_allfaces.json`

- New `--build`: the reference geometry is the build's own, i.e. `build_design(p2_pick)` (STR-03 preset with the
  final-trigger latch spec) and its snapshot (`2026-11-29_baseline`), the inputs `run_build` simulates. The map's
  preset reads `build:p2_pick`, so the viewer badge can match (decision 3).
- Cam reference: the frozen cam's CAD-11 face export has three holes. Cam D has two: the bearing bore r 5 and H1
  r 3.5 (CAD-A deleted H2). LeftCam's faces were exported read-only from SolidWorks (volume 6170.655 mm³ =
  CAD-FIX) to `data/cad_exports/2026-12-04_TWIN-13_raw/`. Script (sw_run_script): open the part with
  `OpenDoc6(path, 1, 3, "", 0, 0)`; for every face of `GetBodies2(0, False)`, write area, `GetBox`, and the
  `CylinderParams` / `PlaneParams` in mm; close the part.
- Name table, 9 rows added (the old rows unchanged, so the 11-15 map has identical poses; only its recorded
  `name_table` grew, and it was regenerated):
  - carriage pins `3x33 Dowel` (front) and `5x33 Dowel` (rear, CAD-C);
  - carriage riders: `2x2 Oblong Slider_RearPin_D5`, `4.3x0 Oblong Slider`, `Mirror2x1 Oblong Slider Trimmed`,
    `3x7.5 Dowel` (closer rods, CAD-09), M3 / M5 4 mm spacers;
  - latch pivots `TriggerPivotPin` ×3 (they sit on the build's nut, sear and trigger pivots to 0.003 mm);
  - sear: `SearRoller` (outline: the sim's sear outline runs over the roller rim), axle and needles;
  - trigger: `TriggerReleaseBlock` (outline), block dowel, plunger, trigger spring;
  - static: stop pins, safety bolt, eccentric bushes, detent wire, sear spring;
  - `LoadSecondaryString^` (the cable's new name).
- Carriage pin order: rear = smaller x_B. The old rule, rear = lower z, holds near the latch but not at stow,
  which is where this export is: front pin down on the path's arc, z −4.12, against the rear pin's 6.23. The x
  rule gives the same pair on the 11-15 export.
- The primary string has no CAD body (section 1). Its tubes get the diameter of the cable body measured in the
  same mesh (2.993 mm), with `node: null` and the method said in the map.

## 4. Results (residual = worst reference point vs the mesh feature)

| Part | Nodes | Residual (mm) | Animated |
|---|---|---|---|
| lever | 5 | 0.0033 | yes |
| midarm | 5 | 0.0000 | yes |
| carriage | 20 | 0.0017 | yes |
| nut | 1 | 0.2983 | yes |
| sear | 12 | 0.0237 | yes |
| **trigger** | 8 | **1.566** | **no** |
| cam_left / cam_right | 1 / 1 | 0.0004 / 0.0003 | yes |
| limb_tip_left / right | 23 / 23 | 0.01 / 0.11 | yes |

Limbs 4 (deformed mesh), string 1 body plus 1 fallback, static 110, unassigned 0. Cam angle in the mesh
174.607°, matching the LeftCam transform read in SolidWorks (174.61°).

**Trigger, not animated.** The build's trigger outline (`p2_pick_latch_spec.json`, TRIG-FIX's generated profile,
337 vertices) and the CAD halves (CAD-D3 / CAD-D5) differ. At the rest angle (0°) the front zone, where the
release block meets the sear (x > −205), agrees to **0.48 mm** worst, rms 0.06. The finger (z < −15) is off by up
to 1.86 mm and the rear body by 1.65 mm. The best fit tilts 1.6° to split that difference and still ends at
1.57 mm. So it is a real difference between the sim's trigger profile and the drawn one, outside the latch
contact, and the trigger stays static with the "not animated" mark (decision 4). The nut fits at 0.30 mm worst
(rms 0.10) against the frozen NutV2.

## 5. Viewer

- `index.json`: `default` stays `px2_2026-11-15` (the preset view simulates `cad_baseline`, whose geometry that
  export is; `test_viewer3d` pins it). The new key `builds: {"p2_pick": "px2_2026-12-04"}`; `viewer.js` loads that
  set in `?build=p2_pick` mode. `?mesh=` overrides both.
- Headless `?build=p2_pick&selftest=anim` (headless Edge, the `test_shot` harness): `mesh_id` px2_2026-12-04;
  badge "geometry: CAD of 2026-12-04 (mesh set px2_2026-12-04) · matches this build (preset build:p2_pick)";
  `pose_check.d_mm` 0.0335. 214 parts, none missing. Rigid features at full draw ≤ 0.11 mm, limb mid-surface
  ≤ 0.034 mm, 4 tubes, CAD string hidden, the trigger marked "not animated", no console error. The self-test's
  overall `pass` is false on its single count `rigid_parts ≥ 10` (9: the trigger, section 4). That self-test is
  not in a pytest on this mesh: `test_animate` runs the preset view, on 11-15. The threshold was not changed.
- The anim-only self-test result also carries `mesh_id`, `badge` and `pose_check` (additive).

## Decisions

1. **Exported with the known string error.** The acceptance says zero rebuild errors. The one error
   (`LoadPrimaryString^PX2-1`) predates this task, is recorded by CAD-A2, CAD-D1 and CAD-FIX, and is assigned to
   CAD-A3 (the coordinator's note says the strings are redrawn later). Fixing it would mean editing the CAD, which
   this read-only task must not do. Not exporting would leave the viewer on the 11-15 geometry. The twin draws
   strings from the sims, so the only effect is a borrowed tube diameter. Alternatives: stop with `needs_human`;
   repair the sweep (an edit, out of scope).
2. **Frame reference measured in SolidWorks.** The pipeline's default reference is the frozen 11-29 snapshot, made
   stale by CAD-A2's move of the axle. Options: pass a reference measured independently of the mesh (chosen, same
   check, same 0.05 mm); take it from CAD-A2's snapshot (older than CAD-B..FIX); or loosen the check (forbidden).
   The new file holds only the axle; the sims keep their snapshot.
3. **The part map uses the build's reference geometry (`--build p2_pick`).** That is what the viewer animates in
   build mode, and the badge only matches when the map's preset is the run's (`build:p2_pick`). Alternative:
   map with `cad_baseline`, which is a different design from this CAD.
4. **Trigger left static.** The tolerance stays 0.5 mm. Making the trigger fit would mean changing the build's
   trigger profile (a sim input) or the CAD, both outside this task. Listed as an idea.
5. **Index default kept on 11-15, build mapped to 12-04.** Each view shows the geometry it simulates. It is the
   least change: the preset view, its tests and the 2D app are untouched. Alternative: make 12-04 the default,
   which would break `test_served_by_existing_app` (pinned default) and show `cad_baseline` sims on cam D geometry.
6. **New names go in the table; old rows stay.** The old map is regenerated only for its `name_table` field
   (poses checked identical against HEAD).
7. **Classified the new snapshot and export for drift (merge round).** The first merge failed five
   `tests/test_drift.py` tests: `data/cad_exports/2026-12-04_TWIN-13_raw` (and the snapshot
   `2026-12-04_TWIN-13_export.json`) were not in `data/cad_snapshots/classification.json`, so drift exited 3
   (STALE). Added both entries as "drift reads nothing from it", as the file's own rule asks of the task that adds
   them. Alternatives: move the cam-face read out of `data/cad_exports/` (more churn, the how-to points there), or
   run drift with `--allow-stale` (would hide the next real stale pack). The how-to now says to add these lines.
8. **Finger arrow on the static trigger (second merge round).** TWIN-10, merged meanwhile, draws the trigger-finger
   arrow only on an animated trigger, and its `?build=p2_pick&selftest=effort` check (`test_effort.py`) needs that
   arrow. On the 12-04 mesh the trigger is static (decision 4), so the arrow was dropped and `forces_ok` failed.
   `viewer.js` now places it on a static trigger too: a non-animated part keeps the identity matrix, so the arrow
   sits on the blade as drawn (CAD pose), at the payload's 38 mm finger radius from the pivot (CAD and sim pivots
   agree to 0.003 mm), and its label says so. The check is unchanged and passes. Alternatives: raise the 0.5 mm
   tolerance to animate the trigger (forbidden); keep p2_pick on the 11-15 mesh (loses this task's purpose);
   rotate the arrow with the sim pose while the blade stays still (arrow off the drawn blade by a few mm).
