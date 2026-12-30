# TENSIONER-EDGE-CAD: the Tensioner's low rear edge is broken and has no ledge

## Result (session 1, 2026-12-30)
Status: ready.
- **Saved in his CAD, 0 errors, both hands:** the rib under the rear corner leaves no ledge, and the low edge is broken 1.3 x 45 degrees. Six dimensions corrected, two features added. 80.18 -> 80.16 g. Hidden: seen from above nothing changes.
- **Dry fire, simulated, 2 % damping, cable level:** u of the low edge 0.97, was 1.45 (fine mesh). Under yield, no more than that.
- **Over yield and left as it is, on the coordinator's word (12-30):** with the cable 0.5 degree down from the knob, 2 %: **1.09** (was 1.70). A small mark is possible there in a dry fire.
- **The spec's aim is missed:** 0.95 at 5 % against 0.85.
- **Normal shot, every swing counted, at 1520 N and 2 %:** fatigue u **0.73**, was 1.03. Aim 0.85 met.
- **The arm can already touch the body's plate in a dry fire, before and after this edit:** forward of the corner the underside sinks 0.31 mm (0.36 with the cable down) and the gap is 0.30. At the corner it sinks 0.10 and has 0.23.
- The 259 other CAD files compared are byte-identical. PX2 opens in Load and Preload with 0 errors and was not saved.
- Auditor first: the 0.97, one hold and assumed damping; then the plate swing, for which the model has no plates.

Picture: `docs/cards/TENSIONER-EDGE-CAD_done.png`. CAD details and undo: `docs/cad/TENSIONER-EDGE-CAD/CHANGE_LOG.md`.

## Numbers
Files are in `docs/cad/TENSIONER-EDGE-CAD/`. All simulated on assumed inputs (weight, damping, hold at the riser's lip). Old / new.

Dry fire, 30 runs, both pulls, nine in ten, u against 460 MPa (7075-T6). "Low edge" takes in the ledge's spot. Mesh 0.30 mm coarse, 0.18 mm fine.

| Spot | Case | Coarse | Fine |
|---|---|---|---|
| Low edge | 2 %, level | 1.34 / **0.96** | 1.45 / **0.97** |
| Low edge | 5 %, level | 1.10 / 0.94 | 1.21 / 0.95 |
| Low edge | 2 %, cable 0.5 deg down | 1.56 / **1.10** | 1.70 / **1.09** |
| Corner's side, middle height | 2 %, level | 0.78 / 0.79 | 0.77 / 0.79 |
| Corner's top (judged) | 2 %, level | 0.75 / 0.76 | 0.75 / 0.75 |
| Corner's top (judged) | 2 %, cable 0.5 deg down | 0.78 / 0.78 | 0.78 / 0.78 |

The new shape agrees on both meshes within 1 %. The old sharp edge differs by 8 to 10 %: read the old values as "at least".

Normal shot, SHOT-RING's own count (30 shots, 190 gr, stiff cord), fatigue u against 338 MPa, brought up from the runs' 1327 N to 1520 N. It gives SHOT-RING's 0.88 and 1.01 back on the old shape.

| Spot | Case | Coarse | Fine |
|---|---|---|---|
| Low edge | 2 %, level | 1.01 / **0.74** | 1.03 / **0.73** |
| Low edge | 5 %, level | 0.72 / 0.57 | 0.77 / 0.57 |
| Low edge | 2 %, cable 0.5 deg down | 1.15 / 0.78 | 1.15 / 0.77 |
| Corner's top | 2 %, level | 0.40 / 0.38 | 0.40 / 0.38 |

Joint in contact, 5050 N slowly pulled, new shape, 0.25 / 0.12 mm: corner's top 356 / 357 MPa (u 0.78, as TENSIONER-CHAMFER had it), corner's low side 259 / 261, root 296 / 297, front 195 / 195, middle 219 / 219.

| Gap, mm, Load and Preload, handle down and folded | Before | Now |
|---|---|---|
| Middle body plate, left / right | 0.31 / 0.31 | **0.23 / 0.26** |
| Outer body plate, left / right | 0.51 / 0.58 | the same |
| Stop pin | 1.46 | 1.39 |
| Handle, screw, nut | as drawn | the same |

Over the twin's firing cycle no moving part comes within 6.8 mm of the metal added, and no cable is among the 14 nearest parts (up to 19.6 mm). The knob's slot is untouched, so its adjustment range is too.

## Decisions
- 2026-12-30 Decided: the corner does not move back; why: the handle's nose is 0.25 mm away already, the spec's 0.5 mm is not met today either.
- 2026-12-30 Decided: correct the rib in its sketches, then two passes (hollow round, edge break); alternative, break the edge alone; why: with the ledge there SolidWorks refuses it or leaves a wide facet.
- 2026-12-30 Decided: stop at u 0.97; alternatives, four sister shapes (edge 1.5 mm or rounded, rib a little flatter) at 1.00 to 1.04 level and 1.01 to 1.06 with the cable down; why: the only one under 1.0 on both meshes with a level cable, which is what the coordinator asked for, and no more searching.
- 2026-12-30 Decided (coordinator): the body's plates stay. Lowering their tops 1 mm under the corner, with the rib following, gave 0.86 at 2 %, 0.84 at 5 % and 1.01 with the cable down (one density, not drawn).

## Next steps
None for this task. The twin's mesh and an Effort row for this edge follow at the next CAD resync. Not solved: the side-grip hold on the new shape, 10 % damping, contact at 5350 and 1520 N.

## Coordinator, 2026-12-30
Scope cut on Gabriel's word ("getting out of the hobby territory"): the first aim of 0.85 in a dry fire was mine, not his; the shape is judged under yield with the cable level and under 0.85 in a normal shot. The 1.09 with the cable 0.5 degree low is reported to him and goes on the cut page as known. The body plates stay as they are. This branch contains RISER-CORNER-CAD's (one shared list in classification.json).
