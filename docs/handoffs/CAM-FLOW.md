# CAM-FLOW: the dry-fire cam redrawn as one shape (f2), corners clean; not yet solved

## Result (session 1, 2026-12-23)
Status: continue. Stopped early on the coordinator's request, only to free the SolidWorks lane. No SolidWorks call was made.
Design only from now on (coordinator 12-23; CAM-FLOW-CAD draws it after his yes).

- **Shape f2 is drawn, its strength is NOT known yet: no FE has been run.** `docs/cam_flow/shape.py` -> `docs/cam_flow/geom/f2.step`.
- Drawn on his cam from before the dry-fire metal, with four tangent outlines (neck, waist, arm, hub) instead of patches.
- **Corners:** `tools/inside_corners.py` finds one sharp inside corner on f2, (9.17, -2.48), z -2.1: the end of the cable groove, in his own track,
  where the D6 T-cutter leaves its R3. No round under R1.1. On the saved cam it finds 30 rows (26 sharp, 4 it could not read), the six he and the coordinator saw among them.
- 18.95 g (saved cam 19.55 g), inertia 6876 g mm2 (7019.5).
- String eye to new metal 0.23 mm (0.19 before), string tail 0.29, cable eye 0.29, free cable 0.59 (0.73 before): all over the 0.2 guideline.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Mass, inertia about the axle | 18.945 g, 6876.2 g mm2 | - | - | geometry | `docs/cam_flow/shape.json` |
| String eye / tail / cable eye / free cable to new metal | 0.229 / 0.286 / 0.294 / 0.594 mm | 0.2 guideline | - | geometry, cord poses simulated | `docs/cam_flow/clear.json` |
| Cutter at the string post: shank / head to other metal | 0.249 / 0.082 mm | > 0 | - | geometry | `docs/cam_flow/cutter.json` |
| Cutter at the cable post: shank / head | 2.165 / 0.509 mm | > 0 | - | geometry | same |
| Bolt energy, 190 gr, limb E 35 / 37 | 12.6 / 13.2 J | > 11 J | - | simulated, on the first draft f1 (18.99 g, 6881 g mm2), not kept; re-run on f2 | - |
| Dry fire of its own, per side | cable 3434 N, string 1707 N | - | - | same draft f1 | - |

## Named dimensions of f2 (mm, deg; for CAM-FLOW-CAD)
| Name | Value | What |
|---|---|---|
| Waist_R | 100 | hollow arc, tangent to the hub's R7.5 and the dead end's R10 |
| Neck edge | none | straight, tangent to the cable post's R8 and to the arc round the string post |
| NeckArc | tangent | concentric with the string post, tangent to the hub's R7.5 (comes out at R7.72: a relation, not a typed size) |
| NeckToArm_R | 5 | neck plate into the arm's top edge |
| PostArm_HubRound_R, _Angle | 4, -10 deg | arm's pull side into the hub's R11; the arm edge is tangent to the post's R4 |
| HubNose_R, _Angle | 5, 105 deg | where the hub's R11 turns down into the cable groove |
| HubFoot_R | 1.49 | under the neck plate; his groove's own radius |
| Window_Web, _Top, _CornerR, _EdgeR | 3, y -13, 2.5, 1 | window by the dead end: metal left to the groove's root, top edge, corners, edge rounds |
| Foot_R | 0.5 | flange feet, as his |

## Decisions
- 12-23 Decided: start from the cam before the dry-fire metal (`docs/cad/DRYFIRE-GAINS/LeftCam_gr02.step`), so no patch is left under the new shape.
- 12-23 Decided: the string groove's depth carries on along neck and waist, as on the rest of his outline.
- 12-23 Decided: the waist is an R100 arc, not a straight line: the straight one left the string's tail 0.10 mm.
- 12-23 Decided: the window's top edge is level at y -13, its right side follows the waist. The other three windows are untouched.
- 12-23 Decided: his small ramp from the hub's disc to the old waist goes (0.99 mm3): it stuck out past the new edge.

## Next steps
1. Read the updated `run2/specs/CAM-FLOW.md` on main.
2. `python -m docs.cam_flow.run price f2` (over 2 min: run it in the background), then `python -m docs.cam_flow.run fe scr own f2`, `mid`, `fine`; then `mid` and `fine` with `shot`;
   `ep own` if u is near 1. `run.py fe` is written but has never been run. Post neck u about 1.00 accepted, shot margin >= 1.3.
3. If short: HubFoot_R up to about 1.9 (cutter gap), PostArm_HubRound, NeckToArm_R, Window_Web. Keep values round. Two shapes at most.
4. Not done: cam against limbs, clamps, frame (repeat `docs/cad/CAM-DRYPROOF-CAD/swept.py` on f2) and a check that both string and cable
   tracks, bore and holes equal the base (boolean of f2 against the base).
5. Final still from `docs/cam_flow/stills.py` with a plain title, in `docs/cards/`; the draft is `docs/cam_flow/stills_f2.png` (left saved, right new).
6. Mirror cam: same shape mirrored, nothing separate to solve.

## Open for Gabriel
Not to be asked before the solve: "Are you okay for changing the cams to this smoother shape, for making them millable and in one flow?"
