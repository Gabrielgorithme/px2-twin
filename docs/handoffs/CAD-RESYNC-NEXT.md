# CAD-RESYNC-NEXT: the twin is on the CAD of 12-22; over-travel margin 1.77 deg on the new meshes

## Result (session 2, 2026-12-23, main merged in)
Status: ready. The seven failures of the merge try are fixed. Affected set on the merged state: 818 passed, 5 skipped, 0 failed (106 of 110
files, `not slow and not nightly`; the other 4 are the targeted ones, the orchestrator's).
- **Not seen passing** (test minutes spent): the new test in `test_build.py`, and the slow `test_play_trigger`, cut off at 560 s without a
  result. The page's trigger step was compared with the Python one directly instead: 8 runs, both schemes, equal to the last bit.
- **Read first: the build cache could hand one worktree's trigger shape to another.** A cached build names the latch spec by the absolute path
  of the checkout that computed it (`wt2/merge`, back on main's R6 block): a pack baked here from it read 12.51 N and 3.899 deg, not
  16.94 N and 3.712. `run_build` now points a cache hit at its own checkout's file. This re-keys every build once.
- `cad_stale`: no live row behind the CAD, the reference row included (accepts done). Set `px2_2026-12-22`, `p2_sized` on it.
- Trigger model: checks failed because the approved R4 block returns the trigger faster; model fixed, limits untouched (Numbers).
- **Over-travel margin 1.77 deg = 0.57 mm** (0.71 deg = 0.23 mm on the 12-21 set); worst stack 1.06 deg.
- Pull at 331 / 408 N: 11.62 -> **15.59 N** / 13.44 -> **18.35 N**; creep 3.84 / 3.60 deg.
- **Rebuilding PX2 in `Load` throws the sear's stop block and backer 240 mm away** ("Stop block" below).
- Step 2b (exports for machining): not done, Gabriel 12-22.
Auditor first: `run_build`'s cache hit; `lattice_break`, `SUBSTEPS` in `px2_twin/toy/`; the exemption in `test_fe_bow.py`.

Coordinator, 12-23 01:25: Gabriel saved PX2 and four subassemblies at 00:37. Compared with the 12-22 backup (hashes of this read): every part
byte-identical, mates and dimensions unchanged; source hashes re-stamped, evidence in `docs/cad/CAD-RESYNC-NEXT/colour_save_*` and `_log/`.
Winder's SolidWorks is busy tonight with SLIDER-STOP-MATE's rehearsal: an audit of this task reads the record and the exports instead.

## Changes in the CAD since the 12-21 read (SHA-256 equal to each task's change log)
| File | Task |
|---|---|
| Tensioner; HandleLeft, HandleRight | TENSIONER-SLOT-NOSE; TENSIONER-CORNER |
| TriggerLeft, TriggerRight; TriggerReleaseBlock | TRIG-STOP-TRIM; TRIG-SELFHOLD |
| PlateSliderV3_M, IgliCoating, M2.5x16; BoltGuide | PLATE-ROUNDS-CAD; BOLTGUIDE-WALLS |
| A. Handles, new M6x20 Countersunk (replaces M6x16) | KNOB-M6X20-CAD |
| A. Cam, A. Slider, PX2 (12-21 19:49 to 19:50) | saved with Gabriel's Tensioner fillet; no placement change found in the saved file |

## Stop block and backer (for SLIDER-STOP-MATE)
| Origin in frame B, mm | StopBlock98A-1 | BackerFlatHSS2x4-1 |
|---|---|---|
| As saved: Load as opened, and Preload | (-195.432, 2.6, 9.59) | (-195.432, 7.4, 9.59) |
| Load after a rebuild or a configuration switch | (22.138, -98.856, 9.59) | (22.138, -94.056, 9.59) |
- Right on disk: `PX2.SLDASM` (12-21 19:50:08, 19747efd) and `A. Slider.SLDASM` (12-21 19:49:38, bdefac74; there both sit at the sear pivot's x, z).
  Part files unchanged since 12-20 10:17. Shift (+217.571, -101.456, 0), no turn.
- Reproduced: open PX2 read-only in Load (right), one `EditRebuild3` (wrong, and the same after two more); also Load -> Preload -> Load.
  A STEP export rebuilds too. Nothing else moves but the needles (0.024 mm).
- Likely cause (not proven): `Lock1` in A. Slider (backer to SliderBody_MidPlateV2; `Lock2` ties the block to the backer), solved wrongly while
  A. Slider is flexible in PX2.
- `step_as_saved.py` puts the two occurrences back in the STEP copy; the diff is their placements only. **Until the mate is replaced every
  cad_sync read meets this again, and saving PX2 after a rebuild would store the wrong places.**

## Numbers
| Quantity | Value | Limit / target | Margin | Label | Source |
|---|---|---|---|---|---|
| Trigger stop / angle the roller needs, 12-22 set | 21.61 / 19.84 deg | > 1.06 deg apart | 1.77 deg, 0.57 mm at the roller | simulated, rigid | `overtravel.json` |
| Same, 12-21 set | 20.55 / 19.84 deg | same | 0.71 deg, 0.23 mm | same | same |
| Stop on TRIG-STOP-TRIM's finer mesh | 21.75 deg | same | 1.91 deg | same | its `measure.json` |
| Changed parts' STEP volume vs SolidWorks | <= 0.004 % | 0.01 % | - | measured | `step_volumes.json` |
| HandleSwivel, RiserClamp, M5x50 x2, RiserLeft, TopHandle | -0.17, -0.06, 0.05, 0.05, 0.05, 0.03 % | 0.01 % | **not met**, files unchanged; maybe OpenCASCADE's integration, not proven | measured | same |
| Mesh centre vs SolidWorks, worst of 232 nodes | 0.041 mm | - | - | measured | `mesh_check.json` |
| Block face centre B; dowel rel. sear | (-194.946, -0.704) R4; (-6.412, -8.944) | same | 0 | measured | spec |
| Rim point beside the arm to the block, least | 0.67 mm | >= 0.5 (Gabriel 12-22) | 0.17 mm | simulated, rigid | `rim_point.json` |
| Pull, 331 / 408 N, mu 0.15 | 15.59 / 18.35 N (old spec 11.62 / 13.44) | >= 10 real, 15 target, <= 45 guideline | 5.59 / 8.35 N | simulated, assumed friction | `latch_old_new.json` |
| Creep to release, 331 / 408 N | 3.84 / 3.60 deg (old 4.09 / 3.74) | >= 1.5 real, <= 4 guideline | 2.34 / 2.10 deg | same | same |
| Trigger pack at 368.9 N: pull, creep | 16.94 N, 3.71 deg (old 12.51 N, 3.90 deg) | same | 6.94 N, 2.21 deg | same | build cache |
| Trigger's return force at rest, 368.9 N | 9.59 -> 13.4 N (R6 -> R4 block, approved) | - | - | simulated, assumed friction | trigger pack |
| Return time from 1 deg | 1.09 -> 0.929 ms | - | - | same | same |
| Step error, comparison scheme "baseline" | 0.456 -> 0.534 (failed) -> **0.269 %** with two inner steps | 0.5 % | 0.231 | simulated | `scheme_study` |
| Step error, "halfstep", the one Play ships | 0.0018 -> 0.0047 % | 0.5 % | 0.495 | simulated | same |
| Break on the lattice, pack / build | 3.7122 / 3.7119 (failed) -> 3.7119 / 3.7119 deg | equal | 0 | simulated | `return_sweep` |
| Trigger inertia, 12-12 -> 12-22 set | 9.405e-6 -> 9.307e-6 kg m2 (-1.0 %) | - | - | assumed densities | same |
| Swivel rule, 12-21 -> 12-22 set | 266 rows, largest difference 0 deg | - | - | geometry | `swivel_rule_px2_2026-12-22.json` |
| Mid-plate moving field: key, rows, peak | dc49c374c7a8, 19489 -> b02e68e24c81, 19362; 134.77 MPa, u 0.293 both | u <= 0.85 | 0.557 | simulated | field JSON |
| Its five check samples, largest change in u | 0.00083 (0.38 MPa) | - | - | simulated | `_check/` |
The 0.14 deg between the two stop values is the coarser facets of the window wall: the rest angle shifts by the same 0.13 deg.

**Why the break differed:** it lies 1.8e-8 deg above a lattice angle, and the pack rounded a value interpolated over a 1/64 deg cell. Now the
exact pose at that lattice angle decides, as in the sim. **Why the step error grew:** a first-order step arrives h/2 = 5 us early whatever the
motion, so a quicker return means a larger share. Both come from the approved block, not from main.

## Test edits (old -> new)
- `test_cad_contact.py`, block radii: [6.0, 1.5] -> [4.0, 1.5] (approved R4 face).
- `test_cad_contact.py`, roller vertices: the point at rim +12.86 deg failed at 0.0814 mm (limit 0.05). It is as far from the 12-21 outline; the
  R4 face turned the contact normal 1.8 deg and brought it into the 25.8 deg cone (27.5 -> 25.7 deg off). **Gabriel 12-22 18:08
  (ROLLER-CHECK-2): "Yes: leave that point out, and check instead that the trigger block stays at least 0.5 mm away from it".**
  Selected before: rim -38.57, -25.71, -12.86, 0, +12.86. Now: the same without +12.86, plus the distance check. Cone and 0.05 mm unchanged.
- `test_fe_bow.py`, Tensioner#1 only: 0.5 -> 2.65 mm while `manifest.d/TENSIONER-FIELD.json` does not exist (coordinator 12-22, same form as in
  `test_fe_export.py`, e0f5c320). Measured 2.639 mm.
- `test_build.py`: new test, a cached build names this checkout's latch spec.
- Set names 12-21 -> 12-22: `test_fe_export.py`, `test_fe_pick.py`. `build_cad11.py`'s countersink check is real now: broken twice, it failed twice.

## Decisions
- 2026-12-22 Decided: go on, not park, on the moved stop block; why: the saved CAD is unchanged, only SolidWorks' rebuild moves it.
- 2026-12-22 Decided: correct two placements in a STEP copy; alternative: fixing the parts in SolidWorks' memory; why: no CAD edit, a diff to audit.
- 2026-12-22 Decided: keep the side-view sear outline; a cut at the roller's width would drop arm that stands within the block's width.
- 2026-12-22 Decided: leave the toy's 20.51 deg clamp; why: it errs on the short side and changing it voids the packs just baked.
- 2026-12-22 Decided: `cad_sync` writes its STEP in the repo and reads without redraw (coordinator).
- 2026-12-22 Decided: heal the path when the cached build is read, not in the toy bake; why: every reader of a cached build is covered.
- 2026-12-22 Decided: the "baseline" trigger step takes two inner steps; alternatives: 5 us for both schemes (twice the work in Play, and the
  check reads 10 us), a looser limit (not allowed); why: Play ships "halfstep", so nothing it shows changes from this.
- 2026-12-22 Decided: trigger inertia from the 12-22 set (it still read 12-12); why: -1.0 %, far inside its +-20 % band, but it is his current CAD.
- 2026-12-22 Decided: leave the unreferenced `mv_*` files of older sets; why: never delete; listed under Next steps.

## Next steps
- Coordinator: `run2/specs/TENSIONER-FIELD.md` step on the exemption must also name `tests/test_fe_bow.py` (it names only `test_fe_export.py`).
- Coordinator: MAINRED-MIDPLATE-EXPORT is done here. No other moving field needs a re-export: the outer plate's was made fresh in session 1 and
  the two `px2_2026-12-14` variants stay as they are (finer than needed, no red test).
- Seven `data/fe_fields/mv_*` sets are read by nothing (05d3, 1e69, 742e, 9dc8, c1d5, dc49, fdfa): old exports kept in the repo.
- The toy trigger's over-travel clamp is a constant, 20.51 deg (`px2_twin/toy/toy_trigger.py`, assumed); the CAD's stop is now 21.6 to 21.75.
- SLIDER-STOP-MATE: replace the mate that moves the stop block.
Session history, and the accept commands as run: `_log/CAD-RESYNC-NEXT.md`.
