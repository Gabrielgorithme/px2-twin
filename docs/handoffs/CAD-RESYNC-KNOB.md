# CAD-RESYNC-KNOB: the flush-screw cable knob is in the twin, and the drawn cable lies in its groove

## Result (session 2, 2027-01-01)
Status: ready. Session 2 fixed the one test the merge run failed, `tests/test_fe_cam.py::test_geometry_and_mirror_verified`: the cam mirror check was still keyed to the 12-30 mesh set (see Pins).
- One read-only read of the bow (134 parts, 209 instances, rebuild clean): only KNOB-B-CAD's parts differ. Mesh set `px2_2027-01-01`. `cad_stale` clean, no picture on an older shape (91 fields).
- The cable was drawn to the knob's centre, 2.04 mm inside it. It now lies on the groove floor on both sides, in the timeline (763 places) and in Play (389): at most 0.001 mm inside the knob (limit 0.1), z 21.0 (simulated, read from the scene).
- Mass of the bow 2094.78 -> 2036.25 g (CAD, not weighed).
- Worst u (simulated): shot knob 0.71, bar 0.63, screw 0.53; dry fire knob 0.80, bar 0.78, screw 0.57. With the arm ringing, the bar's low rear edge reads 0.88 in nine dry fires of ten, 0.83 to 1.02 with its spread: known from KNOB-B-CHECK, in the row's note.
- **Not delivered from step 2: a stress picture of the screw.** Its solved body has a plain D5.06 core and no socket, so it fails the page's position check (median 0.026 mm, limit 0.01). Not exempted. Its two Effort rows carry the result; the shoulder screw had no picture either.
- Auditor first: the test edits under Pins, above all the Tensioner's governing row.
- Tests session 1 had not run: see "Tests".

## Numbers
MPa, N per side; contact solves with play 0.02, clamp about 4.2 kN and friction 0.2 assumed. Cable 1520 N in the design shot, 5050 N in a dry fire. Source: `docs/cad/CAD-RESYNC-KNOB/effort_src.json`.
| Quantity | Value (coarse / fine mesh) | Limit | u | Label |
|---|---|---|---|---|
| Knob, dry fire | smallest 353 / 349, largest 344 / 366 | 460 | 0.80 | simulated, two densities |
| Knob, 25 000 shots | u 0.58 / 0.68, x 1.05 for the largest knob | 338 | 0.71 | simulated, two densities, 16 % apart: not converged |
| Edge of the knob's hole, dry fire | smallest 263 / 357, largest 283 / 321 | 460 | 0.78 | simulated, one node of a contact edge, not converged; highest element average 245 / 261 (u 0.57) |
| Same, design shot, yield | 268 solved, 288 on the row's line | 460 | 0.58, row 0.63 | simulated |
| Same, 25 000 shots | u 0.52 / 0.52 | 338 | 0.52 | simulated, two densities |
| Screw core, dry fire | 539 / 500 | 940 | 0.57 | simulated, two densities |
| Screw, half swing at 1520 N | 27 / 93 | 256 | 0.36 | simulated, meshes far apart, higher kept |
| Bar, rear corner, dry fire | 324 (was 357) | 460 | 0.70 | simulated, two densities and a cut-out |
| Bar, low rear edge, dry fire, no ringing | 267 (was 260) | 460 | 0.58 | simulated, cut-out |

Masses, old -> new, g each: bar 80.16 -> 78.69, knob 1.80 -> 4.60, load cable 1.18 -> 1.32, M6x10 screw 3.10 in; M8 shoulder screw 22.63, nut 5.82 and washer 6.11 out.

Rear corner 324, not 357: the mesh is ruled out (a cut-out at 0.25 mm agrees). The old joint's model also pulled about 30 N down at the arm's end, about half the gap. The rest is not traced.

The knob's fit decides its margin (KNOB-B-CHECK): at 0.03 play the largest knob reads 0.91 in a dry fire, at 0.06 it yields.

## Pins, old -> new
No limit or tolerance changed. All follow from the new mount.
| Test | Old | New |
|---|---|---|
| `test_effort.py`, design shot | knob 0.56, Tensioner 0.44 | 0.71, 0.63 |
| `test_effort.py`, dry fire | knob 0.63, screw 0.60, Tensioner 0.78 | 0.80, 0.57, 0.78 |
| Tensioner's governing row (`test_effort.py`, `test_twin_honest.py`) | rear corner; in the shot the hole edge on fatigue | the hole edge on yield |
| `test_effort.py`, screw rows | `knob_screw_m8_*`, swing u 0.08 | `knob_screw_b_*`, swing u 0.36 |
| `test_effort.py`, studies the table is held to | TENSIONER-EDGE-CAD, `knob_edge.json` | KNOB-B-CHECK's four solves and this task's shot |
| `test_twin_honest.py`, the knob's note | 0.56 / 0.63 | 0.71 / 0.80 |
| `test_fe_cam.py`, hash in `docs/fe/cam/results.json`, made again by `cam_geom.check_geometry_and_mirror()` | px2_2026-12-30, ad5a73a3 | px2_2027-01-01, 63f1ae23; every geometry value identical |
| `test_fe_bow.py`, `test_fe_tex.py`, `test_effort_timeline.py`, `test_field_shape.py` | old case, row and mesh-set names | new names |

**To judge:** `test_effort.py` said fatigue is the worse one for every 7075 part. That is no longer true of the Tensioner: the screw's steady squeeze (yield, 0.63) is worse than fatigue (0.52). I took the Tensioner out of that loop and pinned its governing row and its 0.52 instead.

## Tests
- Session 2: `test_fe_cam.py` 6 passed (not slow). The merge's affected run (not slow, not nightly, 111 files, on the branch merged with main) had failed on that one test only.
- Passed on the final code: `test_effort.py` 411, `test_fe_export.py` 97, `test_effort_timeline.py` 4, `checks/test_string_clearance.py` 6.
- Passed earlier, not repeated after later edits: `test_cad_stale.py` 17, `test_cad_sync.py` 32, `test_line_endings.py` 4, `test_fe_bow.py` 3, `test_field_shape.py` 10, `test_fe_knob.py` 10, `test_fe_pick.py` 2, `test_view_mesh.py` 5, `test_fe_tex.py` 16, `test_knob_cable.py` 2.
- `test_twin_honest.py`: two failed in the full not-slow run; both pass since, run alone.
- Not run by hand in session 1: `tools/fe/test_fe.py` (targeted list), `test_cad_outline.py`, `test_drift_classification.py`, `test_string_model.py`, `test_string_seat.py`, `test_twin_meas.py`, and the guide, carriage, toy and string-wrap tests of modules that moved to the new mesh set.

## Decisions
- 2027-01-01 Decided: shot pictures and rows at the design shot's 1520 N; alternative 1416 N as before; why: the load the rows are judged at.
- 2027-01-01 Decided: the bar's picture from a linear solve of the bar alone on the saved STEP (one density); alternative the contact solve; why: its colours keep following the cable through the cycle. Its note gives the joint's numbers.
- 2027-01-01 Decided: knob pictures from one contact solve per event; before, all were scaled from the dry fire.
- 2027-01-01 Decided: a yield line starts higher where the 1520 N solve lies above it; why: a row never reads under a solve.
- 2027-01-01 Decided: M8 knob rows kept as inactive references, M8 screw rows removed; 9 old pictures moved to `data/fe_fields/_archive/CAD-RESYNC-KNOB_superseded`.
- 2027-01-01 Decided: older builds keep the old cable eye; parts KNOB-B-CAD did not change keep their 12-30 triangles.
- 2027-01-01 Decided: `string_clearance.py` tests the cable as drawn. On `p2_sized` its list went from 54 groups to 10, no knob left. The ten are the same with the old script and mesh set: string in the slider plates 1.57 mm, cable in the left cam 1.08 mm after the shot. Not this task's parts.
- 2027-01-01 Decided: new `px2_twin/web/3d/test_knob_cable.py` holds the 0.1 mm in the timeline, and shows that a cable drawn to the centre is caught. Play was measured once, by `checks/knob_cable.py`.
- 2027-01-01 Decided: the cable's own row keeps 4777 N at the knob end (STR-SIZE); out of scope.

## Change log
No CAD edited. Backup: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2027-01-01_CAD-RESYNC-KNOB_run2.zip`.
