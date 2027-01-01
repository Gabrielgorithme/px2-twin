# HANDLE-REAR-LOOK: rear of the folding handle reshaped as one (in progress: three shapes begun, none ready to show)

## Result (session 2, 2027-01-01)
Status: continue. Stopped at the coordinator's request for a restart of the run. No CAD file, no twin file touched. **Nothing sent for Gabriel to choose from yet.**
- **Three shapes begun** in `docs/handles/rear/shapes.py`. New in all: grip halves swell outward and fill the gap up to the handle sides, 0.4 seam; the handle side's wavy underside and its wood become one line; the wood's thin tip gives way to metal.
  - `flow`: one round line (R about 60) that meets the bow's face square, so the bow piece's low side carries it on.
  - `wedge`: a short round, then one straight line on through the bow piece.
  - `slim`: the line of `flow`, bow piece with two round ends about the outer screws.
- **What is good:** handle sides, wood cheeks, grip halves and grip wood are valid solids in `flow` and `wedge`, and for the halves and grip wood in `slim`. In the pictures the hollow is gone.
- **What is not:** the bow piece is wrong in all three. `flow`, `wedge`: the solid is invalid and part of the old plate still shows round the screw, with holes in the new one. `slim`: its chamfer fails, so its pictures still show **today's** bow piece.
- **Mark 2 is not identified.** Looked for near the handle's rear in renders, no sure match. Nothing can be said yet on his cutters there.
- **Not checked:** fold, cutter reach, strength, riser clearance of the wider bow piece.
- From session 1, unchanged: the bow piece's low outer ends are nearly idle, at most 56 MPa, u 0.12 (simulated, one density, old solves, cocking not among the cases). The low edge does press on the bow in the knock, so a shorter one needs a new solve.

## Numbers
| Quantity | Value | Limit / target | u | Label | Source file |
|---|---|---|---|---|---|
| Bow piece's outer ends, low: highest | 56 MPa | 460 | 0.12 | simulated, one density | `docs/fe/handle_rear/work_map.json` |
| Same, typical (median, worst case) | 13 MPa | 460 | 0.03 | same | same |
| Round the outer screw: highest | 262 MPa | 460 | 0.57 | simulated, two meshes (HANDLE-LOOK) | same |
| Left grip half, today -> `flow` / `wedge` | 33 787 -> 35 098 / 35 296 mm3 | - | - | simulated, geometry | `shapes.py` |
| Handle's outline at x -290, used for the new skin | rows, smoothed about 0.1 | - | - | simulated, geometry | `docs/handles/rear/flank.json` |

## Decisions
- 01-01 Decided: geometry is today's STEP export, placed with the 12-28 `places.json`; it matches mesh set `px2_2027-01-01` (session 1, `reg.py`). Middle plate: the trimmed one of `run2/PLATE-TRIM-CAD`.
- 01-01 Decided: a dead level line to the rear was dropped: its low rear corner needed a round that left a new hollow in front of the bow piece. `wedge` took its place.
- 01-01 Decided: the bow piece is to take the handle's rear outline, 0.5 set back all round (half-width 23.0, today 20.3), so the 3.2 ledge of mark 4 goes.
- 01-01 Decided: shapes drawn with build123d from a folder (`PYTHONPATH`); the shared venv is unchanged.

## Next steps
1. In the worktree root: copy `C:/PX2work/scratch/handle_rear/session2/rear` to `scratch/rear` and `.../session2/ocp` to `scratch/ocp`.
2. Repair `bow()` in `shapes.py`. Step by step on `flow` (`scratch/rear/dbg.py flow`), every step is valid up to the middle screw's bore; the **last cut, the slot `sl`, gives the invalid solid**. The old slot is still in the kept middle, so cut it only from the new plate, before the union. Then see why old plate is left beside the screw (|y| over 9.2, 0 to 10 off the face should be gone). `slim`: chamfer 1.0 on the rear outline fails; try a smaller one, or draw the outline without the split at the middle.
3. Look again: a faint line in the wood at x -290, the overhang at the seam's rear end, the swell's blunt rear end, the small wood step low on the seam (x -290, z -15). `middle()` is an empty stub: `HandleMiddle` is unchanged.
4. Mark 2: ask the coordinator which part Gabriel meant, or search further out.
5. Send STEPs (already in frame B) and one picture to COORDINATOR **before** any long solve. Then spec steps 5 to 7: exact fold, reach, solves with cocking, card, `CAD.md`.

Run: `PYTHONPATH=scratch/ocp python -W ignore docs/handles/rear/shapes.py flow|wedge|slim [sides] [halves] [bow]` (STEP and STL to `scratch/rear/<name>/`; the three parts can run side by side), then, without that PYTHONPATH, `python docs/handles/rear/sheet.py OUT his,mark4,seam now,flow,wedge,slim [code]`. `flank.py` reads the outline. Others as before: `view.py`, `room.py`, `sect.py`, `sect2.py`, `reg.py`, `kin.py`, `cache.py`.
Best looks so far, working pictures only, not for Gabriel: `C:/PX2work/scratch/handle_rear/session2/rear/a.png` (bow's colours) and `b.png` (coloured by part). Folders `curve` and `level` there are dropped drafts.
Not yet done: the motion in `kin.py` compared with the Folded places in `places.json`.
