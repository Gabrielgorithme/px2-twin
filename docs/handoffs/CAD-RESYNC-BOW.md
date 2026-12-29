# CAD-RESYNC-BOW: the changed bow is in the twin; 22 stress pictures of reshaped parts are still missing

## Result (session 2, 2026-12-29)
Status: continue. Covers CAD-RESYNC-HANDLE too (`CAD-RESYNC-HANDLE.md`): both merge here.
- **CAD in the twin:** the 12-29 read is mesh set `px2_2026-12-29`. `cad_stale`: no live file behind its CAD. `merge_problems`: empty, and no `waits_for` is left.
- **Loads:** one dry fire and one shot are at or below the loads the parts were judged at (cable at the cam 5058 against 5050 N, 0.2 %). **One load grew: the string's second swing, up to 1023 N with a 158 gr bolt (873 before). Cam string post u 0.62 -> 0.73, fatigue.** Simulated.
- **Changed in his CAD:** trigger halves, `Web_Y` 17.0 -> 16.85, front gap 1.81 -> 1.94 mm (1.90 needed). OTHER-EDGES-CAD's round had cost that gap. M3x10 and M4x10 now say alloy steel.
- `test_fe_field_demo_export` passes unchanged (knob, rear holder and clamp repaired).
- **Not done: 22 pictures** (front posts, front holders, risers latched and shot) were solved on shapes that are gone. They are archived. `test_fe_pick.py` counts 69 fresh pictures and wants 91; the coordinator keeps 91, so they get made here.
- **Failing now, for that reason:** `test_fe_pick.py` (2), `test_fe_riser.py` (2), `test_field_shape.py` (3).
- **Frame time is not within 5 %:** moving frames 27.5 -> 35.5 ms, +33 % (95 % range -3 to +52), 9 of 12 turns slower. Not proven, but it points to slower. Measured, shared PC.

Auditor first: `tools/fe/twin.py` `_unmasked_fe_governing_peak`, the loads table, the test edits below.

## Numbers
Per side, N, limb E 37. Simulated on assumed inputs. `docs/cad/CAD-RESYNC-BOW/shot.json`.

| Load | Now | Judged at | Margin |
|---|---|---|---|
| Dry fire, cable at knob / cam | 5049 / 5058 | 5050 | 0 / -0.2 % (noise) |
| Dry fire, axle | 4427 | 4535 (axle), 4750 (clamp) | 2.4 % / 6.8 % |
| Dry fire, limb end | 3781 | 3920 | 3.5 % |
| Dry fire, string at the cam | 2296 | 3100 | 26 % |
| Shot 154 gr, axle / cable at cam | 1361 / 1523 | 2020 / 1520 | 33 % / -0.2 % (noise) |
| Shot 190 gr, axle / cable at knob | 1361 / 1169 | 2020 / 1520 | 33 % / 23 % |
| **String's second swing, 150 to 400 gr** | **462 to 1023** (648 at 190 gr) | **873** | **grew 17 %: post 248 of 338 MPa, u 0.73** |

| Quantity | Before | Now | Label | Source |
|---|---|---|---|---|
| Tip mass per side, with cam / without | 75.71 / 56.32 g | 60.89 / 41.53 g | CAD, not weighed | `px2_2026_12_29.json` |
| Bolt, 190 gr, page's bow (E 35) | 12.47 J, 45.0 m/s | 12.80 J, 45.6 m/s | simulated | `bow_old_new.json` |
| Latched force; rear stop | 364.2; 429.9 N | 364.2; 430.7 N | simulated | same |
| All drawn parts | 2131.9 g | 2014.1 g | CAD, not weighed | `../CAD-RESYNC-HANDLE/mass.json` |
| Folding handle to the arm, whole cocking | - | 17.9 mm at least (18.6 before) | simulated, geometry | `fold_clear.json` |
| Clamp, yield / fatigue | u 0.70 | 0.66 / 0.66 | simulated | `effort_rows.py` |
| Clamp, edge of the accepted dent | - | 485 MPa, u 1.05 | simulated | same |
| Tensioner, dry fire | u 0.85 | 0.78 (359 MPa) | simulated | same |
| Axle, shot / dry fire | u 0.62 / 0.56 | 0.71 / 0.55 | simulated | same |
| Knob / its screw / rear holder | u 0.65 / 0.71 / 0.65 | 0.63 / 0.60 / 0.66 | simulated, BOW-FINER-CHECKS | same |
| Lever pivot, bore edge at the rear stop | - | 402 MPa, u 0.87 at one node | simulated, not a row | same |

**Sketch tables (trigger).** `sketch_quality`, TriggerLeft Sketch1: defined yes, 58 segments, 79 dimensions, 42 odd without reason, 17 bare points, 67 default names, editable no, agent standard no. It is his old sketch; one named dimension's value changed. `edit_test`: Web_Y 16.85 -> 17.0 (+8.74 mm3), WebCorner_R 3.0 -> 2.5 (-0.92), BevelBack_W 0.5 -> 0.4 (+0.45): all came back, 0 errors. `patch_audit`: 13 features, one corrects an earlier one ("Block recess", 21.49 mm3, older, not mine). Largest shape change 0.15 mm.

**Test edits, for the coordinator's yes** (old -> new): tip mass 75.71 -> 60.89 g; `test_effort.py` pins as in the table, rows of parts that left the CAD retired; picture and mesh pins 12-27 -> 12-29 (`test_fe_export`, `test_fe_dmesh`, `test_fe_pick`, `test_twin_honest`); `test_fe_knob.py` accepts the bush's new field as it already did the knob's; `test_allowable_7075.py` lets the superseded 6061 front holder fields keep 276 MPa, as it already did the rear one's; `test_motion.py` swivel or folding handle (CAD-RESYNC-HANDLE).

## Decisions
- 12-29 Decided: new masses in a new preset, `px2_2026_12_29.json`, which also carries plate_y_band [7.85, 10.1]; schema default, `drift.py` and the old study's `HOOK_FACES` stay, they describe older shapes.
- 12-29 Decided: `Web_Y` 16.85, after WebCorner_R 2.25 gave only 1.82 mm (coordinator approved).
- 12-29 Decided: a peak window drawn on another body of a solve is ignored; the arm's window had cut the knob's true peak (208 named, 280 real).
- 12-29 Decided: rear holder's picture moved 0.0044 mm onto the part (rounded axes in the solve).
- 12-29 Decided: clamp picture from a finer solve; the judged value stays the higher, first one (223 MPa).
- 12-29 Decided: pictures on gone shapes are taken out, not shown as current; the riser's dry fire stays, marked older.
- 12-29 Decided: the 12-27 mesh set is back as main has it; its two `waits_for` marks, for the handle, are removed.
- 12-29 Coordinator: the floor of 91 stays, the pictures are made in this task.

## Next steps
Coordinator's order: reuse, then solve on Winder (idle), riser latched and shot first, dry fire after; two meshes only from u 0.6; list reused / solved / still older here.
1. **Upper post, dry fire: reusable.** Key `7feed6011f673871`, body 0, 1540 N, final holes (0.0185 radial slack), a half model (one post of the pair), so the post itself is whole. FE volume 6378 against CAD 6342 mm3. It sits on the twin's TopCylLimbRetainer#1 turned 15.09 deg about z, axis at (-269.821, 69.962), z = 23.4 + FE z - 0.03: vertices to nearest FE node median 0.10, worst 0.86 mm (node spacing, not a surface distance: run `field_shape`). The -0.03 needs explaining.
2. Not checked: the lower post (CAD 6771 mm3, another shape: the upper's solve does not stand for it). `969dfe758251ac85` (1308 N shot) is not in this PC's cache: look on Winder. `8fd01c502e4b2b39` (1015 N) has 4.3 deep holes, the CAD 4.6. No latched post solve found. Model: `docs/retainer_flat/post.py`, `run_post.py`.
3. Front holder, 6 mm 7075: `docs/fe/fewer_screws/front_results.json`. Quarter and half models with keys `FS_...`, outside `tools/fe`'s cache: a whole-part solve is probably simpler. Compare its final shape with the 12-29 CAD first.
4. Riser halves: nothing on the new shape found. `docs/retainer_flat` has only a patch of the web. STEPs: `docs/cad/CAD-RESYNC-BOW/steps/RiserLeft.step`, `RiserRight.step`; loads from `docs/fe/riser`.
5. TopCylLimbRetainer#3 is now #2 in the mesh set. Entries go in `fields.py`; then `exp_all`, `python -m tools.fe export-bc`, `fields.py shapes`.
6. Then `test_field_shape.py`: name the pictures still on older shapes (cams, outer carriage plates, arms, middle arms, spacer, sear, trigger halves), and settle `test_fe_pick`, `test_fe_riser`.
7. Frame time: `speed_12-29.json`. Draw calls fell (317 -> 296), triangles rose 311 000 -> 362 000: rear holders +11 000 each, knobs +8 000 each, handle bones +10 000 each. Try coarser tessellation there. `speed.py` stops at its last line because it expects more calls than main, so the medians were worked out from its printed turns.
8. `test_handle_fold.py` gives no result here: alone it was stopped at 170 s without a line of output. `test_motion.py` was not reached. Find out whether it hangs or is only slow. `test_guide_real.py` still names the 12-27 set.
