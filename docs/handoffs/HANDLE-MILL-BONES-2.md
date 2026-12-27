# HANDLE-MILL-BONES-2: grip halves turned over once, no hidden undercut, no thin long cutter

## Result (session 2, 2026-12-27)
Status: ready.
- The design is `docs/handles/fold/mill/bones_2/DESIGN.md`, the picture `bones_2.png` beside it. Goal as Gabriel put it on 12-27: a better part, not a shop plan. So hours are given as clampings, tilts and awkward cuts, not minutes.
- **Two clampings instead of three:** inside up (mechanism), then outside up on that flat face, held by the halves' own three screws; the walnut is glued in while the piece stays there.
- **Found in his current CAD:** the band overhangs the side plates' pocket, 20.5 mm2 (right) and 12.1 mm2 (left) that no cutter reaches. Lengthening one cut that exists already (`Cut_PlateCorner`) removes it. The pocket's end also needed a 1.5 mm ball 15 mm long; now a 4 mm cutter.
- 11 small CAD changes, all hidden. Solved again with 1 to 4: worst bone UWORST (target 0.85). Fold: nothing new touches.
- **Not better everywhere:** the left half alone under the knock goes from u 0.439 to 0.528 and is 4 % softer; still far under target.
- **Nothing is in the CAD, nothing was built.** Not done: a move-by-move replay of the order in the run's checker (`Job`); it was checked for shape only (`hard_spots`).
- Audit first: `fe.py` (its solids come from `solids.py`), then `newshape.py`, which cuts the same functions into the CAD exports for the cutter checks.

## Numbers
| Quantity | Value (drawn -> new) | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Clampings per half | 3 -> 2 | fewer | - | plan on paper | DESIGN.md 1, 7 |
| Area no cutter reaches, right / left | 20.5 / 12.1 -> 0.2 / 0.1 mm2 (mesh noise) | 0 | - | simulated, 0.2 mm grid | reach.json |
HARDROWS
| Stick-out, most | 21.7 mm | 25 fine | 3 | simulated, nut radius assumed | reach.json |
FEROWS
| Stress in the metal the longer cut removes | 67 MPa; 100 beside it | 460 | - | simulated, read back | notch.json |
| Least gap, bones to side plates | 0.40 -> 0.44 mm | touch | 0.44 | simulated, exact meshes, 47 positions | fold.json |
| Web by the first key slot, at its foot | 0.85 -> 1.1 mm | - | - | geometry | solids.py |
| Screw end to hole floor, right | 0.4 -> 1.4 mm; skin 2.8 -> 1.8 | - | - | geometry | DESIGN.md 3 |
| Volume, right / left | 35 516 -> 35 434 / 28 658 -> 28 603 mm3 | - | - | simulated | newshape.py |

## Decisions
- 12-27 Decided: one longer cut that already passes through all layers opens the hidden pocket; alternatives a T-cutter, or a lower band edge (look); why: no new feature, no new cutter, hidden.
- 12-27 Decided: pocket floor R1.0 with floor and wall 0.1 further; alternatives keep R0.75, or wall 0.2 (thinned the web to 0.65); why: a cutter one can buy, and more round at a loaded corner.
- 12-27 Decided: walnut glued in while the half stays clamped, then skin and lever pocket; alternative a third clamping; why: wood and metal are one surface and the thin tower is backed.
- 12-27 Decided: hollows, deep beds and key slot radii stay; why: weight and play, plain pockets (DESIGN.md 4).
- 12-27 Decided: the middle wood is glued to the right half only; why: otherwise the lock can never be taken out.
- 12-27 Decided: no second density: every bone is under u 0.6; `fe.py --fine` is ready.
- 12-27 Decided: no tool wish. MILL-REACH's long 4 mm with R1 corners fits as listed (its session had ended when I answered).

## Fable review
Each point checked against the files.
1. Mesh refinement misplaced in `fe.py`: right, it used the CAD's direction in the solver's frame. Corrected; the solves are from after.
2. Glue the walnut in place, two clampings: right, taken; it is the core of the plan.
3. Left screw holes 5.3: right, taken (the pins place the halves, screws must not).
4. Pin bores 8.02 to 8.03: right, taken; the reamer comes first, then easing with the pin itself.
5. The beds' corners change the woods' tongues: right; tongues get 2.1 corners and 0.15 air.
6. Toe hollow wall 0.82: right, measured again on the CAD solid; rear side 1.0 forward, now 1.7.
Coordinator's two faults: screws bottoming (hole 8 deep) and the web by the first key slot (run-out moved), both taken.

## Next steps
None for this task. For the CAD worker who draws the chosen plan: the table in DESIGN.md section 3 gives sketch names, old and new values.
