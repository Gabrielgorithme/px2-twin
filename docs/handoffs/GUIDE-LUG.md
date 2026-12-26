# GUIDE-LUG: the bolt guide's front lug has 4 mm rounds, and its play is in the notes

## Result (session 1, 2026-12-26)
Status: ready.
- **Saved in his CAD: `BoltGuide` only.** Front lug's end rounds R2.0 -> R4.0, its flat 8.0 -> 6.7 mm, three dimensions of `Sketch_LugFront`. 0 errors, read back; the plates and their pockets are untouched. Picture: `docs/cad/GUIDE-LUG/old_new.png`.
- **Front lug, 9 in 10: u 0.65 at 0.05 mm play, 0.70 at most up to 0.15 mm** (old lug, same reading: 0.74 and 0.79). **Worst of 30: 0.98** (old 1.13): it no longer yields.
- **The reading changed, check that first.** By PLATE-CAD's own rule the lug stays over the target: 0.87 before, 0.87 to 0.89 now (worst 1.06 -> 0.98). That rule adds two peaks 7 mm apart. No shape tried gets it under 0.85, a longer pocket included. The new reading adds stresses at the same point and moment, as PLATE-CAD does for the rear lug and the pockets.
- So the old lug already met the target by the new reading; the gain of the new shape is 0.09 at 9 in 10 and 0.15 at worst.
- Play 0.05 mm, 0.1 at most, feeler-checked: in `docs/mfg/MACHINING_NOTES.md` (these parts have no drawing sheet) and the shopping list's "Assembly notes".

Check first: `docs/cad/GUIDE-LUG/strength.py` (`shape_fields`, `read`), `CHANGE_LOG.md` "The two readings".

## Numbers
Higher of PLATE-CAD's two spring fits and of two meshes. Limit 276 MPa (6061-T6). All simulated on assumed inputs, elastic.

| Quantity | Before | Now | Target | Source file |
|---|---|---|---|---|
| u, 0.05 mm play: typical / 9 in 10 / worst | 0.48 / 0.74 / 1.13 | 0.41 / **0.65** / 0.98 | 0.85 at 9 in 10 | `docs/cad/GUIDE-LUG/strength.json` |
| u, 0.10 mm play | 0.47 / 0.79 / 1.04 | 0.41 / 0.68 / 0.90 | 0.85 | same |
| u, 0.15 mm play | 0.47 / 0.79 / 1.04 | 0.40 / 0.70 / 0.90 | 0.85 | same |
| PLATE-CAD's sum of peaks, 0.05 mm: mesh 1; finer | 0.87; 0.89 | 0.89; 0.87 | 0.85, **missed** | same |
| Bend peak at the round, times the bar's stress | 1.43 (finer 1.38) | 1.23 (1.24) | - | same |
| Two meshes, 9 in 10 and worst | within 3 % | within 1 % | 5 % | same |
| Lug seat pressure, worst of 30 | 66 MPa | 79 MPa (hand, x 8/6.7) | about 390, assumed | `PLATE-CAD/strength` |
| Plates' front pocket, worst of 30 | u 0.32 | not solved again; at most 0.38 (hand, x 8/6.7) | 0.85 | same |
| Lug's half length where it enters the plate | 5.11 mm | 5.11 mm | 5.15 | solids |
| Room to the carriage | 0.217 mm (plate) | same: plates not touched, guide's underside on the same plane | 0.2 (guideline) | `PLATE-CAD/check.json` |

The replay of PLATE-CAD's 30 runs was repeated with the same code and gives its front-lug stresses back within 0.5 MPa. It does not depend on the lug's shape, so the web, the rear lug and the rear pocket keep their values.
Not read: overlaps in `Load`. `strength.py` needs GUIDE-HOLD's earlier code (`git archive fd99c1e7`, command in its header): the merged version of `hold.py` no longer runs PLATE-CAD's `loads`.

## Decisions
- 2026-12-26 Decided: R4.0 with a 6.7 mm flat; alternatives R3, R6, a longer front pocket; why: it fits today's pocket, so only the guide changes, and the longer pocket gains nothing more at 9 in 10.
- 2026-12-26 Decided: the front lug is read point by point, both readings reported; why: the sum of two far-apart peaks is a shortcut, and it misses part of the bend peak.
- 2026-12-26 Decided: rehearsed on a copy in this PC's SolidWorks; why: lock 12-26, CAD edits run here.
- 2026-12-26 Decided: the drawing notes go in `MACHINING_NOTES.md`; why: neither part has a drawing. Lug tops are cut last, to fit the pockets.

## Next steps
For the coordinator: `python -m tools.cad_sync accept BoltGuide --by GUIDE-LUG` (after PLATE-CAD's accepts, if those have not run). Not run here. The twin's mesh of the guide follows at the next CAD resync.
