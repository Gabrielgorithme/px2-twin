# TWIN-CAM-STILL: both cams turn again on the twin's page, and the map tool refuses a part left still

## Result (session 1, 2027-01-02)
Status: ready. **No recorded verdict or number of CAD-RESYNC-REAR or HANDLE-KEY-STATE changes:** none of their files was made from the wrong cam pose.
- The map of `px2_2027-01-01_rear` is made again with the cam's own holes. Both cams are animated, residual 0.0003 mm (21.163 before). The cam entries equal those of `..._trim`. Nothing else in the map changed.
- `test_animate.py` passes on both builds (11 of 11), file untouched.
- The spec expected a wrong `cam_outline_px2_2027-01-01_rear.json`. It was right: it holds the good pose (174.9024 deg), and made again it is identical. So the map was first made right, then written again without `--cam-faces` (inferred from the files; both are in one commit).
- `tools/twin_partmap.py` now takes the cam's current export by default with `--build`, gives each circle to one hole only, and ends with an error and no map when a part that must move would stand still. `--allow-still <part> "<reason>"` allows it and writes the reason into the map.
- A quick test checks every part that must move in each set the twin shows.
- Auditor first: the map's diff, then `still_parts` in the tool, then `KNOWN_STILL` in the test.

## Files made from the map, old against new
| File or check | Reads the cam pose? | Old -> new |
|---|---|---|
| `partmap_..._rear.json`, `cam_left` / `cam_right` | it is the pose | angle -132.831 / 132.8309 -> 174.9024 / -174.9025 deg; origin x -62.6031 -> -65.3011, y 76.2886 / -76.3886 -> 85.8679 / -85.9678 mm |
| Same, every other entry | - | identical (exact comparison) |
| Sliders (`twin_cushions --check`) | no | up to date |
| `movers_rule`, `bolt_carriage.json`, `fold_rule` (`--check`) | no | up to date |
| `slider_outlines`, made again | no | identical |
| `cam_outline`, made again | yes | identical |

## Checks of the two tasks
| Check | Reads the cam pose? | Old -> new |
|---|---|---|
| String and cable clearance (`string_clearance.py`, p2_sized) | yes | not in either handoff; run here with both maps, next table |
| Fold clearance (`fold_clear.json`) | no: lever, midarm, carriage only | not run again |
| Mass, `docs/fe/cam/results.json`, trigger zone outline, latch export, all solves | no: CAD read, mesh or STEP | not run again |
| Stress colours on the cams | no: tied to the mesh's own points | files unchanged; they were shown on a cam that stood still. `test_fe_tex.py` 19 and `test_fe_cam.py` 6 pass on the new map |
| Page tests that load the map | yes, as a page | `test_small_movers.py` 3, `test_handle_fold.py` 4, `test_motion.py` 6, `test_twin_honest.py` 12, `test_bolt_carriage.py` 3 pass again |
| HANDLE-KEY-STATE, all | no: handle parts only | not run again |

## Numbers
All simulated poses on CAD meshes, p2_sized, whole cycle with ring-down; raw output not committed (command: `string_clearance.py --build p2_sized`).
| Quantity | Wrong pose | Right pose | Limit |
|---|---|---|---|
| String into the cam, deepest | 3.32 mm | no clash | 0.02 mm counts as a touch |
| Cable into the cam, deepest | 1.29 mm | 0.024 mm | 0.029 mm, the mesh's flats in the round groove |
| String into the bolt guide, ring-down | 1.29 mm | 1.29 mm | known, not from the cams (DRYFIRE-RING: 1.34 mm, contact not modelled) |
| Groups not explained | 16 | 1 (the bolt guide) | - |

## Why no quick test caught it
- `test_twin_partmap.py` asked for moving parts only in the old 2026-11-15 set; `test_twin_cushions.py` looked only at the sliders of the shown sets.
- The one test that saw it, `test_anim_selftest_passes`, is slow: quick runs leave it out. CAD-RESYNC-REAR's handoff does not list `test_animate.py` among the tests it ran.
- The tool wrote the still cams and ended without an error.

## Decisions
- 2027-01-02 Decided: default cam holes are the 12-04 export's with `--build`; without it, still the 1 December cam; why: the 2026-11-15 set really has two post holes. A new test holds the default's holes to the last accepted CAD read within 0.005 mm.
- 2027-01-02 Decided: a refused map is not written at all, and `cad_sync` stops there; alternative, write it and return an error; why: a written map can be committed by mistake.
- 2027-01-02 Decided: p2_pick's trigger (`px2_2026-12-14`) is a named exception in the test, its map unchanged; why: known since TWIN-13 (1.552 mm outline difference), and the page turns that trigger by the simulated angle anyway.
- 2027-01-02 Decided: resync command: `CAD-RESYNC-HANDLE.md` already had `--cam-faces`. `docs/twin/HOWTO.md` left it and `--build` out, corrected; `docs/cad/TWIN-13_export.md` updated.

## Tests
On the final code: `test_twin_partmap.py` 15 (without its slow one), `test_line_endings.py` 4, `test_cad_sync.py` 32, `test_cad_stale.py` 17, `test_twin_cushions.py` 24, `test_animate.py` 11, and the page and stress tests in the table above. Not run here: `test_twin_ui.py`.
