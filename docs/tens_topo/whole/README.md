# Whole bar at once: bodies for Fusion (route 2)

Gabriel, 1 January 2027: "re do the study in Fusion for everything at once so it's already blended". Second version of the bodies (after his "I don't like the blending ... do a whole optimisation again"): nothing to fatten afterwards. Ready to run, not run. Frame B (x forward, y left, z up), mm, N. Loads assumed. Made by `build.py`; numbers in `setup.json`.
The bar's middle is y -0.05: the right hand is the left one mirrored there.

## Bodies (`step/`), units mm, do not move them
| File | Use | What |
|---|---|---|
| `keep_mount` | preserve | as in the first study: block, screw holes, nose strip |
| `keep_sleeve_left`, `_right` | preserve | the tip study's open sleeve (z 9 to 19) inside a wall shaped by the load, z 13.4 to 19 only: 5.6 beside the hole, 4.5 ahead, 2.3 behind; 24.4 wide, 19.8 long, pointed at the front. Below z 13.4 and outside it the shape is free |
| `nogo_plug_left`, `_right` | obstacle | the knob's hole, filled, 0.05 smaller in radius |
| `nogo_cable_left`, `_right` | obstacle | above z 19 only: cable over the cycle with 1 mm beside it, and 15.1 mm round the knob, ending in a hollow R5 and a round R9 up to z 23 instead of an upright wall |
| `nogo_rear_left`, `_right`, `nogo_bow_body`, `nogo_frame` | obstacle | the first study's neighbours: side handle, lever, riser, plates, trigger parts, screws, and the 14 mm of height |
| `nogo_hole_*` (5) | obstacle | the mount's screw holes, filled, 0.05 smaller in radius (Fusion refused the exact ones) |

Checked: one solid in each file, no keep body shares volume with another body.

## Why these three changes
- **Wall:** beside the hole the contact solve read 488 MPa at 21.1 mm wide, 367 (u 0.80) at 24.4 (`../judge.json`, one density). The wall ahead of the axis is the outline that read 367. Fusion's plain push on the wall does not show this stress, so it has to be given.
- **Hollow behind the cable's room:** the upright wall gave the ledge Gabriel marked red, and our highest stresses (z 19.1 in `../fusion/judge.json`).
- **Factor 2.5, not 1.37:** Fusion's stress is too kind. Shapes it sized to 367 MPa (1.37) read 690 to 900 in our linear solve, over yield; the one sized to 201 MPa (outcome 06) read 350, u 0.76. So 503 / 2.5 = 201 MPa. Ringing is on top of that and only our solver shows it.

## Settings
1. Generative study, new document in `AGENT-PRACTICE`, both hands in one go. Read the cost line before Generate; stop if anything is asked.
2. Hold: `keep_mount`'s side faces y 10.5 and y -10.6, fixed in x, y, z. Gravity off.
3. Three load cases, both hands in each. Each row is one total force over all faces named:

| Case | bore wall, front half: 2 faces, centres (-188.3, 43.2, 15.9), (-184.7, 35.9, 15.9) | sleeve's top, front half ring, 28.8 mm2: 1 face, (-186.8, 41.7, 19). Not the wider face round it (141 mm2) | screw's seat: 3 large cone faces at z 10.4 |
|---|---|---|---|
| ring_up | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +5143.3 |
| ring_down | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +4923.3 |
| dry_level | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +4983.3 |

   Right hand: the same with y force -3321.3; faces at y' = -0.1 - y, so (-188.3, -43.3, 15.9), (-184.7, -36.0, 15.9), (-186.8, -41.8, 19).
4. Material: Fusion's Aluminum 7075 (yield 503 MPa). Safety factor 2.5.
5. Making: 3-axis milling only, directions +z and -z, 4 mm cutter, shoulder 40, head 60. In the two studies before, Fusion had no field for a ball end or a thinnest wall here. If one shows: corner radius 1.5 or more, wall 3.
6. No starting shape. If a symmetry plane is offered: y -0.05. If not, the better hand is mirrored afterwards.
   Two studies, both most stiffness, factor at least 2.5: **(a) 65 g in all, (b) 75 g in all.** Kept bodies count: mount 15.2 g, both sleeves 10.6 g. Today's bar is 78.8 g. Gabriel picks by looks; least mass is left out, it gave thin arms that sank 0.72 mm at the knob against 0.41 today (simulated).
7. Finest resolution offered. Export STL and, if offered, the smooth body as STEP.

Do not judge the factor at the held side faces' top edge or at the bore's upper edge at the ends of the loaded half: marks of the plain hold and load. Ringing is not in Fusion's answer: judge the result with `../judge.py`.
