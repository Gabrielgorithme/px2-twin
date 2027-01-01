# Whole bar at once: bodies for Fusion (route 2)

Gabriel, 1 January 2027: "re do the study in Fusion for everything at once so it's already blended". Ready to run, not run. Frame B (x forward, y left, z up), mm, N. Loads assumed. Made by `build.py`; numbers in `setup.json`.
The bar's middle is y -0.05: the right hand is the left one mirrored there.

## Bodies (`step/`), units mm, do not move them
| File | Use | What |
|---|---|---|
| `keep_mount` | preserve | as in the first study: block, screw holes, nose strip |
| `keep_sleeve_left`, `_right` | preserve | as in the tip study: open sleeve, 1.8 of wall round the D13 hole, its floor and the screw's seat, z 9 to 19. No round disc |
| `nogo_plug_left`, `_right` | obstacle | the knob's hole, filled, 0.05 smaller in radius |
| `nogo_cable_left`, `_right` | obstacle | above z 19 only: cable over the cycle with 1 mm beside it, and 15 mm round the knob |
| `nogo_rear_left`, `_right`, `nogo_bow_body`, `nogo_frame` | obstacle | the first study's neighbours: side handle, lever, riser, plates, trigger parts, screws, and the 14 mm of height |
| `nogo_hole_*` (5) | obstacle | the mount's screw holes, filled, 0.05 smaller in radius (Fusion refused the exact ones) |

Checked: one solid in each file, no keep body shares volume with another body.

## Settings
1. Generative study, new document in `AGENT-PRACTICE`, both hands in one go. Read the cost line before Generate; stop if anything is asked.
2. Hold: `keep_mount`'s side faces y 10.5 and y -10.6, fixed in x, y, z. Gravity off.
3. Three load cases, both hands in each. Each row is one total force over all faces named:

| Case | bore wall, front half: 2 faces, centres (-188.3, 43.2, 15.9), (-184.7, 35.9, 15.9) | sleeve's top, front half: 1 face, (-186.8, 41.7, 19) | screw's seat: 3 large cone faces at z 10.4 |
|---|---|---|---|
| ring_up | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +5143.3 |
| ring_down | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +4923.3 |
| dry_level | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +4983.3 |

   Right hand: the same with y force -3321.3; faces at y' = -0.1 - y, so (-188.3, -43.3, 15.9), (-184.7, -36.0, 15.9), (-186.8, -41.8, 19).
4. Material: Fusion's Aluminum 7075 (yield 503 MPa). Factor 1.37 on it is 367 MPa, our 460 / 1.25.
5. Making: 3-axis milling only, directions +z and -z, 4 mm cutter, shoulder 40, head 60. In the two studies before, Fusion had no field for a ball end or a thinnest wall here. If one shows: corner radius 1.5 or more, wall 3.
6. No starting shape. Two objectives, two studies if need be:
   - **(a) most stiffness at 65 g total, factor at least 1.37.** First choice. Least mass gave thin arms that sank 0.72 mm at the knob against 0.41 today (simulated, `../fusion/judge.json`). The extra metal is also the only way left to ask for thicker walls.
   - (b) least mass, factor 1.37: the same as the picked outcomes, for comparison.
7. Finest resolution offered. Export STL and, if offered, the smooth body as STEP.

Do not judge the factor at the held side faces' top edge or at the bore's upper edge at the ends of the loaded half: marks of the plain hold and load. Ringing is not in Fusion's answer: judge the result with `../judge.py`.
