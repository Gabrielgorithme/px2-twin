# GUIDE-LUG: the bolt guide's front lug and the slope beside it have larger rounds; the lug's play is in the notes

## Result (session 2, 2026-12-27)
Status: ready.
- **Saved in his CAD, `BoltGuide` only:** front lug's end rounds R2.0 -> R4.0 (12-26); round at the foot of the slope just ahead of it R2.0 -> R20 (12-27). Both in the feature that makes them, nothing added to the tree, 0 errors.
- **The slope's foot was the worse spot, and session 1 left it out.** Meshed properly it stood at u 0.90 at 9 in 10 and 1.11 in the worst of 30; **now 0.68 and 0.83** (0.05 mm play; second mesh 0.70 and 0.85). Room is unchanged: carriage 0.50 mm at the sides, string stops 3.6 mm short of the round.
- **Front lug, 9 in 10: u 0.65** (0.74 before the task), 0.71 at most up to 0.15 mm play. Worst of 30: 0.94 to 1.00 by mesh, so **at yield in the worst dry fire**, not clear of it.
- **The lug's reading changed, check that.** By PLATE-CAD's own rule (two peaks 7 mm apart added) the lug still misses the target: 0.87 before, 0.87 to 0.90 now. No shape tried gets that sum under 0.85. The new reading adds stresses at the same point and moment, as PLATE-CAD does for the rear lug and pockets.
- **Found, not fixed: the carriage's front pads run into the guide's underside**, up to 0.12 mm, from PLATE-CAD's deeper guide. Task GUIDE-PAD; readings below.
- Play 0.05 mm, 0.1 at most, feeler-checked: in `docs/mfg/MACHINING_NOTES.md` (no drawing sheet exists) and the shopping list's "Assembly notes".

Check first: `docs/cad/GUIDE-LUG/strength.py` (`step_fields`, `shape_fields`, `read`), `CHANGE_LOG.md`.

## Numbers
Higher of PLATE-CAD's two spring fits. Limit 276 MPa (6061-T6). Simulated on assumed inputs, elastic, unless said. Typical / 9 in 10 / worst of 30.

| Quantity | Before | Now | Target | Source file |
|---|---|---|---|---|
| Slope's foot, 0.05 mm play | 0.39 / 0.90 / 1.11 | 0.33 / **0.68** / 0.83 | 0.85 at 9 in 10 | `docs/cad/GUIDE-LUG/strength.json`, foot2, foot20 |
| same, 0.10 mm | 0.39 / 0.79 / 0.85 | 0.33 / 0.63 / 0.72 | 0.85 | same |
| same, 0.15 mm | 0.41 / 0.78 / 1.13 | 0.34 / 0.60 / 0.89 | 0.85 | same |
| Foot, coarser mesh against this one | +3 % | +3 % | 5 % | same |
| Front lug, 0.05 mm play (before: R2.0 lug) | 0.48 / 0.74 / 1.13 | 0.41 / **0.65** / 0.98 | 0.85 | same, today, cad |
| Front lug, 0.10; 0.15 mm, 9 in 10 | 0.79; 0.79 | 0.70; 0.71 | 0.85 | same |
| Lug with the R2 foot; with the R20 foot, same mesh | 0.65 / 0.96 | 0.64 / 0.94 | not worse | same, foot2, foot20 |
| PLATE-CAD's sum of peaks at the lug, 0.05 mm | 0.87 to 0.89 | 0.87 to 0.90 | 0.85, **missed** | same |
| Lug seat pressure, worst of 30 | 66 MPa | 79 MPa (hand, x 8/6.7) | about 390, assumed | `PLATE-CAD/strength` |
| Plates' front pocket, worst of 30 | u 0.32 | at most 0.38 (hand, x 8/6.7) | 0.85 | same |
| Guide's top to the carriage's metal parts, whole path | 0.50 mm | 0.50 mm | 0.2 (guideline) | `docs/cad/GUIDE-LUG/room.json` |
| Plates to the carriage | 0.217 mm | not touched | 0.2 (guideline) | `PLATE-CAD/check.json` |

The bolt was not swept again: the trough it slides in is unchanged, and the new round lies below the wall top (1.98 mm) that the fletching already clears by about 1.5 mm (BOLT-GUIDE-REAL).
The replay takes the bar's stiffness as before the R20 round (+2.8 mm3). `strength.py` needs GUIDE-HOLD's earlier code (`git archive fd99c1e7`, command in its header).

## For GUIDE-PAD: the front pads against the guide's underside
- **Read in SolidWorks** (measured in CAD, `A. Slider` opened read-only, the pose it is saved in): `BoltGuide-1` overlaps `2x1 Oblong Slider-4` and `-5` by 0.0607 mm3 each, at part x 13.07 to 14.40, |y| 2.5 to 3.53, z -3.24 to -3.10. Script: `interference(d, "BoltGuide-1")`, then the box of each `IInterference` body turned into the guide's frame.
- **Along the slot** (simulated on CAD geometry, `docs/cad/GUIDE-LUG/pads.py` -> `pads.json`; flange as an R3.0 disc about z 17, |y| 2.5 to 3.5): depth 0.115 mm at x -171, 0.097 at -165, 0.079 at -159.4 (the saved pose), 0.050 at -150, 0.019 at -140, 0.007 at -136, none from -133 forward. The same with the guide before the R20 round.
- Cause: PLATE-CAD lowered the underside by 0.5 mm, to z 19.88 at the rear; the pad's top is at 20.0. CUSHION-ONE-OP had 0.41 mm there. The room checks of GUIDE-HOLD, GUIDE-GLUE and PLATE-CAD leave the plastic sliders out.

## Decisions
- 2026-12-27 Coordinator's scope addition: the step ahead of the lug read as a spot of its own, and enlarged where there is room.
- 2026-12-27 Decided: R20 at the slope's foot; alternative R12 (0.71 / 0.86); why: it is about the largest that ends before the top round and starts ahead of the string's stop, and costs nothing more to machine.
- 2026-12-27 Decided: second mesh coarser (0.28 mm), not finer; why: 0.14 mm passed the 2.8 GB meshing limit.
- 2026-12-27 Decided: the pads are left alone; why: out of this task, the coordinator queued GUIDE-PAD.
- 2026-12-26 Decided: lug R4.0 with a 6.7 mm flat; alternatives R3, R6, a longer front pocket; why: it fits today's pocket, so only the guide changes.
- 2026-12-26 Decided: the front lug is read point by point, both readings reported; why: the sum of two far-apart peaks is a shortcut, and it misses part of the bend peak.
- 2026-12-26 Decided: rehearsals on a copy in this PC's SolidWorks (lock 12-26); notes in `MACHINING_NOTES.md`, as neither part has a drawing.

## Next steps
For the coordinator: `python -m tools.cad_sync accept BoltGuide --by GUIDE-LUG` (after PLATE-CAD's accepts, if those have not run). Not run here. The twin's mesh of the guide follows at the next CAD resync.
GUIDE-PAD before anything of the guide is machined.
