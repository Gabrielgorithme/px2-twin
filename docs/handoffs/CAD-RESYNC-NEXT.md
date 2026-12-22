# CAD-RESYNC-NEXT: the twin is on the CAD of 12-22; over-travel margin 1.77 deg on the new meshes

## Result (session 1, 2026-12-22)
Status: ready, with one known red test outside the targeted list:
`test_fe_export.py::test_tensioner_and_limbclamp_sit_on_the_final_cad` (2.63 mm against 0.5 mm). It is right to fail: the Tensioner's three
stress fields are of the shape before the slot nose. TENSIONER-FIELD replaces them but waits for this task: coordinator, see Next steps.
- **Unlisted finding, first: rebuilding PX2 in `Load` throws the sear's stop block and its steel backer 240 mm away.** The saved file
  has both in place, so this is not a design change. Cause and values: "Stop block" below. The read and the STEP use the saved places.
- Read of 12-22 (120 parts, What's Wrong empty): every other change belongs to a listed task. No SolidWorks file changed during the task.
- New set `px2_2026-12-22`, `p2_sized` on it: 237 nodes, frame check 0.0002 mm. All changed parts within 0.004 % of SolidWorks' volume;
  6 instances of unchanged parts are not within 0.01 % (Numbers).
- Latch spec cut from it: R4 block face, sear zero -2.7905 deg, stops 5.31 / 51.6 deg. Every value of TRIG-SELFHOLD's table is met.
- Pull at 331 / 408 N latched: 11.62 -> **15.59 N** / 13.44 -> **18.35 N**; creep 4.09 -> 3.84 / 3.74 -> 3.60 deg; every pose on the exact roller contact.
- **Over-travel margin 1.77 deg = 0.57 mm** (0.71 deg = 0.23 mm on the 12-21 set by the same script); worst stack 1.06 deg.
- `cad_stale`: 8 stale and 2 governing -> 1 stale (`reference.json`, waiting for the accepts) and 0 governing.
- 91 FE fields re-mapped, peaks within 5 %. Viewer: 237 parts, 0 missing, pose 0.099 mm (limit 1.0).
- Step 2b (exports for machining): not done, Gabriel 12-22.
Auditor first: `step_as_saved.py`, the test edit in `test_cad_contact.py`, `overtravel.py` (all scripts in `docs/cad/CAD-RESYNC-NEXT/`).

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
The 0.14 deg between the two stop values is the coarser facets of the window wall: the rest angle shifts by the same 0.13 deg.

## Test edits (old -> new)
- `test_cad_contact.py`, block radii: [6.0, 1.5] -> [4.0, 1.5] (approved R4 face).
- `test_cad_contact.py`, roller vertices: the point at rim +12.86 deg failed at 0.0814 mm (limit 0.05). It is as far from the 12-21 outline; the
  R4 face turned the contact normal 1.8 deg and brought it into the 25.8 deg cone (27.5 -> 25.7 deg off). **Gabriel 12-22 18:08
  (ROLLER-CHECK-2): "Yes: leave that point out, and check instead that the trigger block stays at least 0.5 mm away from it".**
  Selected before: rim -38.57, -25.71, -12.86, 0, +12.86. Now: the same without +12.86, plus the distance check. Cone and 0.05 mm unchanged.
- Set names 12-21 -> 12-22: `test_fe_export.py`, `test_fe_pick.py`. `build_cad11.py`'s countersink check is real now: broken twice, it failed twice.

## Accept commands (for the coordinator; not run; order replayed by `accept_order_check.py`, guard then passes)
```
R=data/cad_sync/pending/2026-12-22_resyncnext.json
python -m tools.cad_sync accept Tensioner TriggerLeft TriggerRight TriggerReleaseBlock --by CAD-RESYNC-NEXT --record $R
python -m tools.cad_sync accept "M6x16 Countersunk" "M6x20 Countersunk" --by CAD-RESYNC-NEXT --record $R
python -m tools.cad_sync accept SearNeedle M4x14 --by CAD-RESYNC-NEXT --record $R
python -m tools.cad_sync accept BoltGuide HandleLeft HandleRight IgliCoating PlateSliderV3_M M2.5x16 --by CAD-RESYNC-NEXT --record $R
python -m tools.cad_sync pending --close data/cad_sync/pending/2026-12-22_resyncnext.pending.json --by CAD-RESYNC-NEXT
python docs/cad/CAD-RESYNC-NEXT/reference_row_after_accept.py
```
SearNeedle (0.146 mm) and M4x14 (5.6e-4 turn) re-solve each time the assembly opens; cosmetic. The others were validated by their own tasks.

## Decisions
- 2026-12-22 Decided: go on, not park, on the moved stop block; why: the saved CAD is unchanged, only SolidWorks' rebuild moves it.
- 2026-12-22 Decided: correct two placements in a STEP copy; alternative: fixing the parts in SolidWorks' memory; why: no CAD edit, a diff to audit.
- 2026-12-22 Decided: keep the side-view sear outline; a cut at the roller's width would drop arm that stands within the block's width.
- 2026-12-22 Decided: leave the toy's 20.51 deg clamp; why: it errs on the short side and changing it voids the packs just baked.
- 2026-12-22 Decided: `cad_sync` writes its STEP in the repo and reads without redraw (coordinator).

## Session notes
- The first read was stopped by me and left a STEP in `OneDrive/PX2/STEP` (the coordinator removes it). The second ended in a SolidWorks crash;
  my stop may have caused it. The third, used here, ran before the no-redraw guard existed, so **that guard is tested offline only**.
- Not in any mesh set, before or now: two of the four IgliCoating liners and HandleStock (the STEP export leaves them out).
- Baked: packs trigger and trigger_loads; latch, cocking and lever bake on the first Play. `reference.json` was not touched.
- Fields still of an older shape, within 0.5 mm: PlateSliderV3_M (0.38 mm; the newer solve 4187590c626daff2 is not registered). The fields of
  TriggerLeft, TriggerRight and TriggerReleaseBlock are also solves of the shape before their edits; no test sees it.

## Next steps
- Coordinator: the red Tensioner test. Either a temporary exemption with TENSIONER-FIELD as the task that removes it (rule of 12-16), or
  TENSIONER-FIELD before the merge. Its spec names TENSIONER-FILLET-REJUDGE's solves, whose shape TENSIONER-SLOT-NOSE has since replaced.
- Coordinator: the accept commands above, after the merge.
- The toy trigger's over-travel clamp is a constant, 20.51 deg (`px2_twin/toy/toy_trigger.py:47`, assumed); the CAD's stop is now 21.6 to 21.75.
- SLIDER-STOP-MATE: SolidWorks work here is finished, no document open, nothing saved.
