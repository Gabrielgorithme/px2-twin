# CAD-RESYNC-BOW: the changed bow is in the twin, with stress pictures on its new shapes

## Result (session 4, 2026-12-29)
Status: ready. Covers CAD-RESYNC-HANDLE too (`CAD-RESYNC-HANDLE.md`): both merge here.
- **CAD in the twin:** the 12-29 read is mesh set `px2_2026-12-29`. `cad_stale`: no live file behind its CAD. `merge_problems`: empty.
- **Loads:** the shots' first swing stays 13 % or more under the loads the parts were judged at. The dry fire's sits on them (cable at the cam 5058 against 5050 N, 0.2 %). Its string peaks later, 2201 to 3134 N in nine runs: 3100 N still stands, with about no margin. **One load grew: the string's second swing after a shot, up to 1023 N with a 158 gr bolt (873 before). Cam string post u 0.63 -> 0.74, fatigue.** Simulated.
- **Corrected in session 4:** the two lower clamps' stress pictures were turned instead of mirrored, up to 2.6 mm off the part; same stresses, now in place. Latch margin solved again on the 12-29 CAD: 0.46 mm, unchanged. Simulated.
- **The missing pictures are made:** 24 fields, on limb posts, front holders and riser halves; 91 pictures again. Highest u: front holder 0.83, upper post 0.77, lower post 0.74, riser 0.67, all in one dry fire. Under 0.85, simulated.
- **16 of the 91 pictures are still of the shape before 12-28,** marked "older shape" on the page: cams, outer plates (latched), arms, middle arms, spacer, sear, trigger halves.
- **Changed in his CAD (session 2):** trigger halves, `Web_Y` 17.0 -> 16.85, front gap 1.81 -> 1.94 mm (1.90 needed). M3x10 and M4x10 now say alloy steel.
- **Frame time:** no slowdown shown, none ruled out. Moving frames -3 % (95 % range -19 to +45), slower in 5 of 10 turns; session 2 read +33 % (-3 to +52). Measured, shared PC.

Auditor first: the limb-root table, `limb_root_solve.py` (riser pin share 0.6), the pin-end strip marked "not judged", the test edits, the two tool fixes under session 4.

## Numbers
Per side, N, limb E 37. Simulated on assumed inputs. `docs/cad/CAD-RESYNC-BOW/shot.json`.

| Load | Now | Judged at | Margin |
|---|---|---|---|
| Dry fire, cable at knob / cam | 5049 / 5058 | 5050 | 0 / -0.2 % (noise) |
| Dry fire, axle | 4427 | 4535 (axle), 4750 (clamp) | 2.4 % / 6.8 % |
| Dry fire, limb end | 3781 | 3920 | 3.5 % |
| Dry fire, string at the cam, first swing only (6.3 ms) | 2296 | no load of its own | - |
| Dry fire, string at the cam, later swings (19 to 32 ms) | 2201 to 3134, median 2464 (old tips 2650 to 3741, median 3017) | 3100 (rule 28) | about none: 8 of 9 runs under, the highest 1 % over |
| Shot 154 gr, axle / cable at knob | 1523 / 1324 | 2020 / 1520 | 25 % / 13 % |
| Shot 190 gr, axle / cable at knob | 1361 / 1169 | 2020 / 1520 | 33 % / 23 % |
| **Shot, string's second swing, 150 to 400 gr** | **462 to 1023** (648 at 190 gr) | **873** | **grew 17 %: post 250 of 338 MPa, u 0.74** (row `cam_post_neck_fatigue`, `px2_twin/effort/rows.json`) |

Later swings: `late_dry_string` in `shot.json`, EA 309 to 317 kN, run to 35 ms, no bolt guide in the model; they scatter by hundreds of N with tiny changes. The auditor's seven runs gave the same range. In one of the nine the limb end reaches 3963 N at 19 ms, 1 % over 3920; the coordinator queued that and the cam post's fatigue as SHOT-SWING.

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

**Limb root, per limb.** Post push / cushion / rear holder / along the limb, N: latched 1143 / 707 / 367 / 401, shot 1308 / 720 / 392 / 582, dry fire 1540 / 741 / 416 / 1960. Hardest cushion, 100 MPa (assumed). Simulated; loads, keys and riser peaks in `limb_root.json`, post peaks in `data/fe_fields/{Top,Bottom}CylLimbRetainer/*_pins.json` (`governing_peak`).

| Part, spot | Latched | Shot | Dry fire | Meshes |
|---|---|---|---|---|
| Upper post, mouth of the loaded pin hole | 166 MPa, u 0.63 | 187, u 0.71 | 213, u 0.77 | two, within 2 % |
| Lower post, same | 157, u 0.59 | 178, u 0.67 | 203, u 0.74 | two, within 3 % |
| Front holder, edge of the M4 hole | 379, u 0.83 | same solve | same solve | two, 379 and 388 |
| Riser half, front 5 mm pin hole; dry fire: 10 mm hole | 162, u 0.48 | 193, u 0.57 | 310, u 0.67 | dry fire two (+0.1 %), others one |

Limits: 6061 264 MPa fatigue (assumed) and 276 yield; 7075 338 and 460. The largest tension at the same post edge is higher than the von Mises shown: 219 MPa upper, 221 lower, dry fire. The back of the post's root rose 4 to 11 % between the two meshes, so it is not converged; the fine mesh reads 206 MPa there, u 0.75, below the governing spot.
Not judged in the post pictures: the strip where the pin's end presses, up to 171 MPa on the coarse mesh and 234 on the fine (lower post, dry fire, u 0.85, still rising). It is the mark under 0.1 mm deep Gabriel accepted 12-28 (`POST-ONE-KIND.md`).

**Where the 91 pictures stand.** Reused: front holders, 6 fields, from FEWER-SCREWS' solve of this shape (volume 2816.6 against CAD 2816.0 mm3). Solved here: posts 12, riser halves 6. Still older: the 16 above. The rest were settled in session 2.

**Sketch tables (trigger).** `sketch_quality`, TriggerLeft Sketch1: defined yes, 58 segments, 79 dimensions, 42 odd without reason, 17 bare points, 67 default names, editable no, agent standard no. It is his old sketch; one named dimension's value changed. `edit_test`: Web_Y 16.85 -> 17.0 (+8.74 mm3), WebCorner_R 3.0 -> 2.5 (-0.92), BevelBack_W 0.5 -> 0.4 (+0.45): all came back, 0 errors. `patch_audit`: 13 features, one corrects an earlier one ("Block recess", 21.49 mm3, older, not mine). Largest shape change 0.15 mm.

**Session 4 (the merge suite's six failures, all this branch's omissions).**
- Lower clamps: his `Lower` clamp is the upper one's mirror image about z 23.40 (0.035 mm on the meshes); `fields.py` had placed the upper one's solve turned 180 deg. Surface off by 2.64 mm before, 0.24 after (chords of the drawing), as on the upper clamps. Governing spot x -65.03 -> -66.64, 153 MPa both. The overlay's clip list, made for the old clamp fused with its spacer, hid it: clamps and riser halves are out of that list, so the position check now sees them whole.
- `tools/fe/twin.py` `interpolate`: a curved element counted a point as inside when its iteration had stopped 0.6 mm short. All 91 fields exported again and compared: 2 drawn points on each lower clamp change (4.5 MPa at most), 89 fields identical.
- `fe_mesh.json` made again on the 12-29 set: 59 meshes, 11.7 MB. `docs/latch_margin/margin.json` solved again, 45 cases: margin 0.4625 mm, 0 of 1000 draws miss, both as before.
- Small movers: the arm's set screw follows the arm again on the 12-14 set, which still has it.
- Test edits, new, not yet seen by the coordinator (old -> new): `test_fe_tex.py` and `test_twin_honest.py` lists of pictures on 338 MPa, old names -> the 12-29 ones, plus clamps, riser halves and carriage plate that were on 460 (stricter); knob dry fire u 0.65 -> 0.63; `test_va_black.py` clamp's name; `test_small_movers.py` parts of each set as that set has them. **Look at this one:** `test_view_mesh.py` temporary exemption, by its own `OLDER_SHAPE` list, for the four arms marked "older shape" (0.95, 1.0, 3.25, 3.25 mm; limit 1.0, and 0.25 for 95 % of the mesh). BOW-FIELDS solves them and takes it out; the test goes red if it stays.

**Test edits, accepted by the coordinator 12-29** (old -> new): tip mass 75.71 -> 60.89 g; `test_effort.py` pins as in the table, rows of parts that left the CAD retired; picture and mesh pins 12-27 -> 12-29 (`test_fe_export`, `test_fe_dmesh`, `test_fe_pick`, `test_twin_honest`); `test_fe_knob.py` accepts the bush's new field as it already did the knob's; `test_allowable_7075.py` lets the superseded 6061 front holder fields keep 276 MPa, as it already did the rear one's; `test_motion.py` swivel or folding handle (CAD-RESYNC-HANDLE). Session 3: `test_field_shape.py` list of older parts, risers -> the 12 above, and the sets of parts caught against the 12-27, 12-22 and 12-21 reads; `test_fe_pick.py` sear "older shape" again, as between CAD-RESYNC-LAST and FIELDS-TODAY; `test_fe_riser.py` its retired fields must be superseded, the same checks now run on the new ones; `test_fe_bow.py` Tensioner and clamp names, keys and spots, clamp limit 460 -> 338 (stricter); `test_fe_dmesh.py` mid-plate solve c0202d8c -> 4a44accc, 13937 / 55826 -> 13983 / 56010 points; `test_fe_cock.py` 6 -> 5 fields. **Look at this one:** `test_fe_cock.py` now has the branch for a redrawn part that `tools/fe/test_fe.py` has had since Gabriel's 12-20 line, because PlateArm shares 10 points with its old solve, not 20; it holds only for pictures marked "older shape", and BOW-FIELDS takes it out again.

## Decisions
- 12-29 Decided: new masses in a new preset, `px2_2026_12_29.json`, which also carries plate_y_band [7.85, 10.1]; schema default, `drift.py` and the old study's `HOOK_FACES` stay, they describe older shapes.
- 12-29 Decided: `Web_Y` 16.85, after WebCorner_R 2.25 gave only 1.82 mm (coordinator approved).
- 12-29 Decided: a peak window drawn on another body of a solve is ignored; the arm's window had cut the knob's true peak (208 named, 280 real).
- 12-29 Decided: rear holder's picture moved 0.0044 mm onto the part (rounded axes in the solve).
- 12-29 Decided: clamp picture from a finer solve; the judged value stays the higher, first one (223 MPa).
- 12-29 Decided: pictures on gone shapes are taken out, not shown as current.
- 12-29 Decided: the 12-27 mesh set is back as main has it; its two `waits_for` marks, for the handle, are removed.
- 12-29 Coordinator: the floor of 91 stays, the pictures are made in this task.
- 12-29 Decided: posts solved on the saved STEP. The upper post's older dry fire `7feed6011f673871` has sharp flange edges, up to 0.35 mm off his CAD; it serves as a cross-check (213 to 214 MPa against 213 here).
- 12-29 Decided: riser half solved alone, linear, pins carrying 60 % of the push along the limb: HOLDER-PINHOLE's contact solve gives 3920 N less about 1020 friction and 570 on the screws. With all of it on the pins the 10 mm hole read 351 MPa against that solve's 221, so 310 here still reads high.
- 12-29 Decided: one front holder solve, at its largest push (765 N per cushion), stands for all three loads.
- 12-29 Decided: rear holders, knobs and handle bones keep their fine facets. Hiding all six saves 5 % of a moving frame (1 to 12), so coarser ones would save less, and the pictures need the points.
- 12-29 Decided: the dry fire's string is compared with rule 28's 3100 N only from runs past 20 ms; the 16 ms run ends before its second swing.

- 12-29 Decided: `interpolate`'s fault fixed at its source instead of loosening the clamp's 0.5 mm check, after checking all fields.

## Next steps
1. BOW-FIELDS (queued, with the lever pivot's u 0.87): solve the 16 pictures marked older, and empty `OLDER_SHAPE` in `test_view_mesh.py`. Arms and middle arms first (6 % of the metal changed), then trigger halves, sear, outer plates; cams and spacer changed 0.1 and 1.6 %. New STEPs: `docs/cad/CAD-RESYNC-BOW/steps/`.
2. SHOT-SWING (queued): cam post's fatigue on a crowd of shots, limb end over the later dry-fire swings.
