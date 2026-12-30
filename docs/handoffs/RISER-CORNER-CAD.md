# RISER-CORNER-CAD: the riser's window corner by the body is R6

## Result (session 1, 2026-12-30)
Status: ready.
- **Saved in his CAD, 0 errors:** the window's inside corner by the body is R6, was R3, on both riser halves. One new dimension, `BodyCorner_R`, in `RiserStock`'s `Sketch4`; both halves follow. +0.43 g a half, only metal added.
- **Dry fire, simulated:** u at that corner 0.67 in nine of ten (was 0.91), 0.74 in the highest (was 1.00), **0.80 when the riser rings** (was 1.09; 0.82 with less damping). Target 0.85.
- **The neighbour window's corner (R3.0) gains too** and is now level with it: 0.67, 0.73, 0.80 ringing (was 0.82, 0.90, 0.98). Left as it is.
- **Smallest new gap:** handle cheeks 1.28 left, 1.22 right (were 2.15 and 2.12). Spec asks 0.5. The handle's nose keeps 0.127.
- The 212 other CAD files are byte-identical. PX2 opens in Load and Preload with 0 errors, no part and no cam moved, and was not saved.
- **Not solved again:** the 10 mm pin's hole with contact. The simple load here reads it at 0.92 ringing (was 0.95); POST-SWING's contact solve, on the old shape, gives 0.69.
- Auditor first: the relation change in `Sketch4` (change log), then the pin's hole.

Picture: `docs/cards/RISER-CORNER-CAD_done.png`. CAD details: `docs/cad/RISER-CORNER-CAD/CHANGE_LOG.md`.

## Numbers
Files are in `docs/cad/RISER-CORNER-CAD/`. u against 460 MPa (7075-T6), target 0.85. Loads: POST-SWING's 30 dry fires as they stood on 12-30 at 05:20, after its audit's correction. "Ringing" is nine in ten.

| Spot, dry fire | Nine in ten, before / now | Highest | Ringing | Ringing, less damping | Label | Source |
|---|---|---|---|---|---|---|
| This corner | 0.91 / **0.67** | 1.00 / 0.74 | 1.09 / **0.80** | 1.12 / 0.82 | simulated, two densities within 0.3 % (0.30, 0.18 mm) | `fe.json` |
| Neighbour window's corner, R3.0 | 0.82 / 0.67 | 0.90 / 0.73 | 0.98 / 0.80 | 1.00 / 0.82 | simulated, two densities within 1 % (0.25, 0.16 mm) | same |
| 10 mm pin's hole, smooth push (reads high) | 0.79 / 0.77 | 0.88 / 0.85 | 0.95 / 0.92 | 0.97 / 0.94 | simulated, two densities within 0.1 % | same |
| same, with contact, old shape | 0.55 | 0.63 | 0.69 | 0.71 | simulated | POST-SWING `load.json` |

Not counted: (-306.9, 17.1, 23.7), 0.89 ringing (was 0.95 to 0.98), 1 mm beside the edge of the model's rigid hold, where the stress has no limit. Judged a support effect, not proven.

| Gap near the corner, mm, Load and Preload, handle down and folded | Before | Now | Source |
|---|---|---|---|
| Handle's nose (HandleLeft, HandleRight, HandleStock) | 0.127 | 0.127 | `gaps_saved.json` |
| Handle cheek, left / right | 2.15 / 2.12 | **1.28 / 1.22** | same |
| Riser clamp | 3.39 | 3.30 | same |
| M4x18 screw | 6.71 | 5.64 | same |
| M6x18 screw | 14.5 | 11.1 | same |
| Handle bones, smallest of 24 fold angles | 20.6 | 20.6 | triangle meshes of the CAD solids |
| Lever, shot and cocking | - | 5.6 or more | `motion.py`, boxes, the twin's timeline |

Gaps are simulated, nominal CAD. The motion was not run in SolidWorks.

## Decisions
- 2026-12-30 Decided: correct the arc in `Sketch4`; alternative, a fillet on top; why: the corner is drawn there.
- 2026-12-30 Decided: a construction circle and line hold the rib's old place; alternative, an angle dimension on the rib; why: with the angle, `D1` at 3.5 broke the sketch, today's sketch takes it.
- 2026-12-30 Decided: the neighbour corner stays R3.0; why: 0.80 ringing, under 0.85.
- 2026-12-30 Decided: this window's edge break stays as SolidWorks makes it (under 0.1 smaller); alternative, pick another wall; why: that changes the look more.
- 2026-12-30 Decided: solve not repeated on the saved files; why: the same solid, 0 mm3 apart.

## Next steps
None for this task. `cad_stale` now lists the riser in the guard reference, the twin's mesh set and the two `riser_window_end` Effort rows: expected, they follow at CAD-RESYNC-RISER. `solve.py` and `read_u.py` need POST-SWING merged.
