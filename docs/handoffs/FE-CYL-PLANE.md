# FE-CYL-PLANE: the wrong clamp is fixed in the FE tool, and no current margin moves

## Result (session 1 and a test rework, 2026-12-27)
Status: ready.
- **No margin got worse. Nobody has to act.** One current number came from a model with the fault: today's sear, latched at 600 N. Solved again on two meshes: 271 MPa, u 0.59, as before (simulated).
- **The fault:** where a bore held with `cyl=` meets a plane held with a plain fix, CalculiX read the plane's direction in the bore's axes and clamped the turn. On a lever with a free pin the stop took 79 N instead of the 150 N of the hand sum; now 150.0 N.
- **The fix converts, it doesn't refuse:** those nodes get axes of their own along the directions asked for. Decks without such nodes are byte for byte the same, and so are their keys.
- **Old wrong results can't come back unseen:** such a case gets a second key and is solved again; loading the old key prints a warning.
- **Every kept solve was checked, not only the listed files:** 832 decks with turned axes, 86 with the fault, 58 of those solved. Table: `docs/fe/CYL_PLANE.md`.
- Two neighbours of the fault: a tie on turned nodes is now refused; a load on a `rect=` hold only warns (still read in the hold's axes; 1.9 N of 333 N in the guide case looked at).
- **Rework:** the twin's sear colours now come from the new solve (key `74f5455de9f03d36` -> `5abc9cd6506c7ddc`): peak 270.5 MPa both, largest change at a twin vertex 0.94 MPa.
- **Check first:** `mixed_axes` and `_joint_hold` in `tools/fe/ccx.py`, `result_key` in `tools/fe/api.py`, the lever test.

## Numbers
| Quantity | Value | Limit / target | u or margin | Label | Source |
|---|---|---|---|---|---|
| Lever test, force on the stop, old / new | 79.3 / 150.0 N | 150 by hand | - | simulated | `test_bore_and_mirror_plane_do_not_clamp_the_turn` |
| Today's sear, latched 600 N, mesh A, old / new | 270.8 / 270.8 MPa | 460 | 0.589 | simulated | fields_today/results.json |
| Same, mesh B, old / new | 270.5 / 270.5 MPa | 460 | 0.588 | simulated, two meshes 0.1 % apart | fields_today/results.json |
| Largest stress change anywhere in mesh B | 1.1 MPa, at a support node | - | - | simulated | CYL_PLANE.md |
| Sear stop, 408 N, corner / axle bore | 258 / 266 MPa | 338 | 0.76 / 0.79 | simulated; not affected, not solved again | docs/fe/sear_stop/rounds.json |
| Picked grip's tongue | 362 MPa | 460 | 0.79 | simulated; not affected | grip_a/fe.json |
| Cam studies | 324 decks, none affected | margin 1.3 | unchanged | read from the decks | CYL_PLANE.md |

## Decisions
- 12-27 Decided: convert the direction; alternative raise an error; why: the asked-for supports are clear, and an error would make every study write the workaround by hand.
- 12-27 Decided: the fault is judged per node on the directions held by all its fixes together; why: a node clamped in all three, or a plane along the bore's axis, was right and keeps its key and result.
- 12-27 Decided: a faulty cached result keeps its folder and the case gets a second key; alternative bump the tool's version; why: a bump would throw away every cached solve.
- 12-27 Decided: a tie on turned nodes is an error; only two unsolved runs of handle option 6 ever had it.
- 12-27 Decided: loads on `rect=` holds warn and are not converted; why: the spec keeps results of cases without shared nodes unchanged.
- 12-27 Decided: only the sear was solved again; why: every other affected solve belongs to a shape that was replaced or not picked.
- 12-27 Decided: the twin's sear colours are exported again from the new solve (replaces "keeps its old key"); why: `test_fe_fields_manifest_and_exported_v11` rightly wants the picture and `results.json` to name the same solve. Test unchanged.
- 12-27 Decided: option 6's `tongue_down` and `lock_folded` marked not valid in its own files (HANDLE-GRIP's audit note).

## Next steps
None.
