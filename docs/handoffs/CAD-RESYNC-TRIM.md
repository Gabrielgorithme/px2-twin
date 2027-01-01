# CAD-RESYNC-TRIM: the trimmed middle plate and the rounded stop block are in the twin

## Result (session 1, 2027-01-01)
Status: ready.
- One read-only read of the bow (134 parts, 209 instances, rebuild clean, no CAD file changed by it). **Only two shapes differ from the last read (CAD-RESYNC-KNOB):** `SliderBody_MidPlate2` and `StopBlock98A`. No part added or removed.
- Mass of the bow 2036.25 -> 2031.19 g (CAD, not weighed).
- New mesh set `px2_2027-01-01_trim`. `cad_stale` exits 0: no row behind the CAD, no pending read, no Effort row on an old hash. 91 fields, none on an older shape.
- Middle plate solved again on the saved shape: 131.0 MPa at the nut pin hole, u 0.285 of yield (simulated, two densities), 130.9 before. The trim is away from the load: its new lower edge carries 14.8 MPa.
- Stop block: squash 0.357 in the 408 N shot (was 0.349) and 0.471 at 600 N (was 0.460), simulated by a law, softest 98A. **u 0.89 and 0.79 of assumed caps.** The 408 N row was already 0.87, over the 0.85 design target; the cap itself is assumed, not sourced.
- Auditor first: "To judge" under Pins, then the accepts (`sync.py accept`).

## Shape changes since the last read
| Part | Volume mm3, old -> new | Mass g each | What |
|---|---|---|---|
| SliderBody_MidPlate2 (2 in the bow) | 8125.05 -> 7225.73 | 22.83 -> 20.30 | PLATE-TRIM-CAD's rear outline (14 -> 13 cylindrical faces read) |
| StopBlock98A | 166.927 -> 166.667 | 0.167 -> 0.167 | 0.2 mm rounds on the landing face's two long edges |

117 instances moved by re-solving alone: at most 0.0062 mm and 7e-6 rad. Those are noise, accepted as such (27 parts). Table: `docs/cad/CAD-RESYNC-TRIM/compare.json`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Middle plate, nut pin hole, latched 517 N | 131.0 MPa | 460 yield | 0.285 | simulated, two densities (0.05 % apart); half the load per plate assumed | `docs/cad/CAD-RESYNC-TRIM/plate_solve.json` |
| Same, against fatigue | 131.0 MPa | 338 | 0.388 | same | same |
| Same plate at 600 N | 150 MPa | 338 | 0.444 | simulated, one density | PLATE-TRIM-CAD's handoff |
| Window corner R3.5 / M4 holes / new lower edge | 109 / 31.8 / 14.8 MPa | 460 | 0.24 / 0.07 / 0.03 | simulated | `plate_solve.json` |
| Stop block squash, 408 N shot | 0.357 (0.340 if the rounds close as drawn) | 0.40 assumed | 0.89 | simulated, law estimate | `block_strain.json` |
| Stop block squash, 600 N shot | 0.471 (0.449) | 0.60 assumed | 0.79 | simulated, law estimate | same |
| Block law against SEAR-CAD session 18, sharp edges | 0.26 % apart | - | - | method check | same |
| Latch margin at the rear stop | 0.4625 mm, 0 of 1000 draws miss | - | - | simulated, assumed bands | `docs/latch_margin/margin.json` |

What the change does not touch, checked:
- Latch: the export was cut again. Only the block's mesh differs; every contact spot, both open stops and the trigger outline come out the same numbers.
- Play and motion rules (cam and slider outlines, folding, small movers, bolt carriage): identical apart from the set's name. Nothing added or removed in the trigger zone's outline.

Not there, as before: the stop block has no stress picture, and the middle plate has no Effort row (its picture carries its number).

## Pins, old -> new
No limit or tolerance changed.
| Where | Old | New |
|---|---|---|
| Stop block rows, `px2_twin/effort/rows.json` | 0.349 / 0.460 | 0.357 / 0.471 |
| Middle plate's field, `manifest.d/FE-HANDLE.json`, case `latched_517_mu030` | solve 55f96d3e, 130.88 MPa | d0cf4434, 131.0 MPa; its two masked spots dropped, this solve converges there |
| `test_fe_export.py`, `test_fe_pick.py`, `test_effort.py`, modules that name the set | px2_2027-01-01 | px2_2027-01-01_trim |
| `test_field_shape.py` | five older sets | a sixth row (px2_2027-01-01) and the two middle plates in each older set's expected list |
| `test_view_mesh.py`, allowed shape differences | both middle plates exempt (1.62 mm off) | exemption removed: 0.107 mm at most (limit 1.0) |
| `docs/fe/cam/results.json`, made by its own check | 63f1ae23 | 68de8b82; every geometry value identical |
| `px2_twin/core/bolt_carriage.py`, hash of its outline file | a81a22cd | c6940a7b; layers identical, only the set's name and the source stamp differ |
| `p2_pick_latch_spec.json` | latch_2026-12-29 | latch_2027-01-01_trim; only the name and hash differ |
| `docs/latch_margin/margin.json`, solved again by its own study | key 0ebbc2e5, margin 0.4625 mm | new key, every result identical |
| Play's trigger part version | 1.4.7 | 1.4.8 (Play bakes again once) |

**To judge:** in `data/cad_sync/derived.json` the "governing" mark moved from the old latch export to the new one, because the latch sim now reads the new one. CAD-RESYNC-LAST and -BOW left their old exports the same way. With the mark on both, `cad_stale` would report a file nothing reads.

## Tests
Run by me, not slow, all passing on the final code:
- `test_cad_sync.py` 32, `test_cad_stale.py` 17, `test_effort.py` 411, `test_line_endings.py` 4, `test_allowable_7075.py` 3.
- `test_field_shape.py` 11, `test_fe_handle.py` 13, `test_fe_export.py` 97, `test_fe_pick.py` 2, `test_fe_cam.py` 6, `test_view_mesh.py` 5 (one in a browser).
- `test_cad_contact.py` 11, `test_latch_margin.py` 4, `test_trigger_touch.py` 3, `test_guide_real.py` 7, `test_bolt_carriage.py` 2, `test_handle_fold.py` 3, `test_small_movers.py` 2, `test_motion.py` 4.
- `test_twin_cushions.py` 20, `test_twin_partmap.py` 9, `test_cad_outline.py` 8, `test_drift_classification.py` 23, `test_build.py` 2, `test_twin_api.py` 13, `test_twin_honest.py` 12 (11 in one run, the twelfth alone after its fix).

Two failures found and fixed on the way: the timeline answered an error because the carriage file's hash was not updated, and the latch margin read "not solved for this latch" until its study ran again.
Not run by me: `tools/fe/test_fe.py` (targeted list), the browser tests of Play and the nightly set.

## Decisions
- 2027-01-01 Decided: the stop block rows show the upper estimate, rounds carrying nothing; alternative the rounds as drawn (0.340 / 0.449); why: it cannot read under the truth, and the difference is 5 %.
- 2027-01-01 Decided: the plate is solved again rather than kept; why: the spec asks for the rear, and its picture must be on the saved outline.
- 2027-01-01 Decided: only the plates and the block come from the new export, the other parts keep their triangles; why: every other picture stays valid as it is.
- 2027-01-01 Decided: the accepts were run in this task, as in the last resyncs. The script stops at any other part, or any move over 0.01 mm.
- 2027-01-01 Decided: the latch margin study was solved again (45 cases) instead of adding the new key to the old result.
- 2027-01-01 Decided: `docs/string_rub` and `docs/tens_topo` keep naming px2_2027-01-01; why: studies of other tasks on parts that did not change, and the set is kept.

## Session facts
- PX2 was open with unsaved changes in six assemblies. Gabriel agreed to closing it without saving (SW-CLOSE). My close call was refused by the permission check and I did not go around it; the coordinator then restarted SolidWorks at Gabriel's request. The read ran on the files as saved, nothing was saved, and nothing of mine is left open.
- No CAD edited.
