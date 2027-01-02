# Whole bar at once: bodies for Fusion (route 2)

Gabriel, 1 January 2027: "re do the study in Fusion for everything at once so it's already blended". Second version of the bodies (after his "I don't like the blending ... do a whole optimisation again"). Run by the coordinator on 1 January with these bodies. Frame B (x forward, y left, z up), mm, N. Loads assumed. Made by `build.py`; numbers in `setup.json`.
The bar's middle is y -0.05: the right hand is the left one mirrored there.

## Bodies (`step/`), units mm, do not move them
| File | Use | What |
|---|---|---|
| `keep_mount` | preserve | as in the first study: block, screw holes, nose strip |
| `keep_sleeve_left`, `_right` | preserve | as in the tip study: open sleeve, 1.8 of wall round the D13 hole, its floor and the screw's seat, z 9 to 19. Nothing else is given at the tip: Gabriel, 1 January: "Make sure to not force shapes at the arm tips so it can grow organically" |
| `nogo_plug_left`, `_right` | obstacle | the knob's hole, filled, 0.05 smaller in radius |
| `nogo_cable_left`, `_right` | obstacle | above z 19 only: cable over the cycle with 1 mm beside it, and 15.1 mm round the knob, ending in a hollow R5 and a round R9 up to z 23 instead of an upright wall |
| `nogo_rear_left`, `_right`, `nogo_bow_body`, `nogo_frame` | obstacle | the first study's neighbours: side handle, lever, riser, plates, trigger parts, screws, and the 14 mm of height |
| `nogo_hole_*` (5) | obstacle | the mount's screw holes, filled, 0.05 smaller in radius (Fusion refused the exact ones) |

Checked: one solid in each file, no keep body shares volume with another body.

## What changed since the first version
- **Wall beside the hole: not given.** Our contact solve read 488 MPa at 21.1 mm wide, 367 (u 0.80) at 24.4 (`../judge.json`, one density), and Fusion's plain push does not show this stress. So look there first; if it is too weak, metal is added there only, as little as needed and in the shape's own lines. `GIVEN` in `build.py` holds a wall that was drawn and dropped.
- **Hollow behind the cable's room:** the upright wall gave the ledge Gabriel marked red, and our highest stresses (z 19.1 in `../fusion/judge.json`).
- **Factor 2.5, not 1.37:** Fusion's stress is too kind. Shapes it sized to 367 MPa (1.37) read 690 to 900 in our linear solve, over yield; the one sized to 201 MPa (outcome 06) read 350, u 0.76. So 503 / 2.5 = 201 MPa. Ringing is on top of that and only our solver shows it.

## Settings
1. Generative study, new document in `AGENT-PRACTICE`, both hands in one go. Read the cost line before Generate; stop if anything is asked.
2. Hold: `keep_mount`'s side faces y 10.5 and y -10.6, fixed in x, y, z. Gravity off.
3. Three load cases, both hands in each. Each row is one total force over all faces named:

| Case | bore wall, front half: 2 faces, centres (-188.3, 43.2, 15.9), (-184.7, 35.9, 15.9) | sleeve's top, front half ring: 1 face, (-186.8, 41.7, 19) | screw's seat: 3 large cone faces at z 10.4 |
|---|---|---|---|
| ring_up | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +5143.3 |
| ring_down | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +4923.3 |
| dry_level | 3804.1, 3321.3, 0 | 0, 0, -4983.3 | 0, 0, +4983.3 |

   Right hand: the same with y force -3321.3; faces at y' = -0.1 - y, so (-188.3, -43.3, 15.9), (-184.7, -36.0, 15.9), (-186.8, -41.8, 19).
4. Material: Fusion's Aluminum 7075 (yield 503 MPa). Safety factor 2.5.
5. Making: 3-axis milling only, directions +z and -z, 4 mm cutter, shoulder 40, head 60. In the two studies before, Fusion had no field for a ball end or a thinnest wall here. If one shows: corner radius 1.5 or more, wall 3.
6. No starting shape. If a symmetry plane is offered: y -0.05. If not, the better hand is mirrored afterwards.
   Two studies, both most stiffness, factor at least 2.5: **(a) 65 g in all, (b) 75 g in all.** Kept bodies count: mount 15.2 g, both sleeves 6.1 g. Today's bar is 78.8 g. Gabriel picks by looks; least mass is left out, it gave thin arms that sank 0.72 mm at the knob against 0.41 today (simulated).
7. Finest resolution offered. Export STL and, if offered, the smooth body as STEP.

Do not judge the factor at the held side faces' top edge or at the bore's upper edge at the ends of the loaded half: marks of the plain hold and load. Ringing is not in Fusion's answer: judge the result with `../judge.py`.

## Our own optimiser on the same bodies (1 January, Gabriel: "look into" open source programs on this PC)
Solver: PARDISO, or TOF3D (MIT, `C:/PX2work/tools_ext/tof3d/NOTES.md`) on the graphics card; for the card copy its `tof3d/*.py` to `scratch/tof3d` and use its Python with `PYTHONUTF8=1`.
1. `python -m docs.tens_topo.whole.wholeopt grid 19`
2. `python -m docs.tens_topo.whole.wholeopt run own 75 19 card=1 stress=1 round=7 rh=7 rp=5 steps=100 hard=0.55` (about 5 min)
3. `python -m docs.tens_topo.whole.skin own` -> `local/own.stl`, the optimiser's shape as one surface, nothing drawn
4. `python -m docs.tens_topo.smooth own keep=1` -> `../result/Tensioner_own.step` (needs `nanocct` in `scratch/ocp`)
5. `python -m docs.tens_topo.whole.verify <STEP> [element size]`: CalculiX, same hold and pushes; `whole.card`: the picture

The shape in `local/own.stl` was run with 0.1 mm over the plates; `wholeopt.py` now keeps 0.3, so a new run comes out slightly different.

## Fusion's tip B held, only the arm optimised (1 January, 19:04: "the same look at the tip")
1. `python -m docs.tens_topo.whole.tipkept tip` (heights of his CAD's tip with rolled edges; `tipkept cad <fusion_full.step>` made `../tip/cad_heights.npz`)
2. `wholeopt grid 19`, then on the card `wholeopt run tipb 54 19 card=1 tip=1 stress=1 round=7 rh=7 rp=5 steps=45 hard=0.5` (50 s; the shape came out at 52 g, its room was full)
3. `python -m docs.tens_topo.whole.tipkept solid tipb keep=1` -> `../result/Tensioner_tipb.step`
4. `whole.verify <STEP> [element size]`, `whole.gaps tipb`, `mill tipb`; `whole.tipcard`: the picture

## The thin bridge back, surfaces cleaned, strength finished (1 January, 20:09: "almost")
1. Copy `scratch/tens_topo/whole/tipb.npz` to `bridge.npz` (same arm and tip), then `python -m docs.tens_topo.whole.tipkept solid bridge keep=1` -> `../result/Tensioner_bridge.step` (his part's frame); the same solid in frame B is `../result/bridge_frame_B.step`.
2. What shapes it is in `SOLID` in `tipsolid.py`: `tie`, `win_*` the bridge and its window; `wall`, `till` the metal beside the knob's hole; `corner`, `lean`, `heel`, `rise` the corner where the arm leaves the mount; `wing*`, `crest*`, `lam*` how hard the surfaces are smoothed. Any of them can be given on the command line for a trial: `tipkept solid bridge out=try1 corner=11`.
3. Look at the reflections before any solve: `python -m docs.tens_topo.stripes <out.png> <STEP in frame B>`.
4. `judge contact bridge`, `judge ring bridge`, then `ringpost` and `shot`; each also with `bridge_fine`. `whole.gaps bridge`, `mill bridge`.

Trials: a larger round at the corner (12.5) is worse, its lower edge rings higher; a smaller one (9.3) moves it to the top edge. A bevel under 0.95 there makes a sharp spot. Do not run two trials of one name, nor name one with `z` first (the ringing tool reads `_z` as a height).

## The knob hole's upper edge (2 January, the last check before his CAD)
1. **Final file:** `python -m docs.tens_topo.whole.holeround docs/tens_topo/result/Tensioner_bridge.step 6 2.5 final` -> `../result/Tensioner_final.step` and `final_frame_B.step`. The solid he approved, with both knob holes flared: R6 over the top 2.5 mm, 0.55 wider at the top, in place of the 0.6 bevel. Everything else within 0.01 mm.
2. **Do not draw `bridge` again for this.** `tipkept solid bridge` run today gives arms up to 0.17 mm off the approved file, cause not found: the STEP is the master. The trials with a wider tip (`bw115`, `bw130`) carry that difference too.
3. **How the edge is judged:** `judge tip [<shape>[~r<R>[h<from the top>]]@]<solved contact>:<mm>[:<deg>]`. Arm cut 16.5 mm behind the knob, knob, screw and the real 5050 N whole. It gives KNOB-B-MESH's settled values back on today's bar (250 / 256 MPa at 0.41 / 0.13 mm against 250 to 253 / 258 to 261).
   `judge edge` (that study's small cut-out) does not work here: bar and knob are both held by the whole solve's movement, and 3 um of difference between its meshes moves the stress by 25 %.
   With <deg> only that flank is fine: read nothing on the other one.
4. What the spot is: the arm bends, so the metal beside the hole is stretched, most at the top; where the knob's pressure on the wall ends, a thin line adds to it.

## The neck, where the mount meets the arms (2 January, BAR-NECK)
1. `python -m docs.tens_topo.whole.neck` -> `../result/Tensioner_neck.step`, `neck_frame_B.step`: the flared bar (`flare_frame_B.step`) with one underside, one outline and one pair of edge breaks through the neck. Sizes are in `LINE` and `NECK`; `NECK["flare"]` holds the knob holes' round. `out=<name>` is a trial, `solid=0` the drawing only (2 s).
2. `python -m tools.seam_check <step>`: ledges and kinks on the whole part. `python docs/cad/BAR-NECK/check.py`: cuts every 1 to 2 mm, and what moved.
3. `judge ring neck`, `ring neck_fine`, `ringpost`, `shot`; `whole.gaps today flare neck`; `mill neck`.
4. For his CAD: `neck plain=1`, then `docs/cad/BAR-NECK/arms.py`; the plate's edge: `docs/cad/BAR-NECK/plate.py`.

Trial: the left outline ending at x -216.5 instead of -218 bends tighter at the corner (R9.7 instead of R10.9): u 0.851 / 0.863, and 0.95 with frequencies 3 % off.
