The rounds Gabriel approved can't go on cleanly, so nothing in his CAD was changed. Most of the Sear's "layer steps" are not real steps. They are hairline ledges, 0.02 to 0.62 mm wide, where the cheek outline and the centre outline were drawn almost on top of each other. His smallest cutter that makes a round of R0.25 or more is the r0.5, and its round is wider than those ledges, so it would leave a knife-edge lip (measured from his CAD STEP, 2026-12-21). Gabriel decides how to remove the ledges. Picture: `docs/cards/SEAR-EDGE_ledges.png`.

# SEAR-EDGE handoff (2026-12-21, session 1): stopped at needs_human before any CAD edit

## What was done
- **Read-back before any edit: pass.** `Components/Sear.SLDPRT` SHA-256 `65772b22c50f...` is the same file SEAR-CAD
  session 21 saved and CAD-RESYNC-1219 / FE-SEAR-1219 read. SolidWorks volume 947.529 mm3 (FE-SEAR-1219: 947.53).
- **Backup** (taken before the trial, kept): `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-EDGE_before_2026-12-21.zip`,
  SHA-256 `88d5f88b5662af016b6a1a914e872611d68391747f6910917fca12d5b5d032a6` (Sear.SLDPRT, A. Slider, PX2,
  SDSliderTest/SliderPlatesAssembly(_MS); testzip clean). The run's zip is `_backups/PX2_backup_2026-12-21_SEAR-EDGE_run2.zip`.
- **CAD inventory**: 210 files before and 210 after (size, mtime, SHA-256; `docs/cad/SEAR-EDGE/inv.py`). Nothing added,
  removed or changed. Gabriel's Sear was only opened read-only. Every trial ran on a scratch copy
  (`scratch/se/scr_Sear.SLDPRT`), which was closed without saving.
- **Which edges are the layer steps.** Measured from the CAD STEP `docs/fe/inputs/Sear_2026-12-20.step` (byte copy of the
  CAD-RESYNC-1219 export of this same file). Every edge lying in a centre/cheek joint plane (part z 1.75 / 8.75, i.e. y_B ±3.5)
  was classified with a point-in-solid test in the four quadrants around its midpoint (gmsh `isInside`;
  `docs/cad/SEAR-EDGE/classify.py` -> `layer_edges.json`). Result: 28 concave (re-entrant) step edges, 10 on -y and 18 on +y
  (the halves differ in the lug zone). All of them matched a SolidWorks edge within 0.05 um.
- **Ledge width at each step**, meaning how far the lower layer stands out past the wall before its own outer edge. This is
  the land a bull-nose round has to sit on. It was measured as the distance from points along each step edge to the other
  layer's outline (`outlines.py`, `ledge.py` -> `ledges.json`). Measured from the CAD:

| step edge (B x, z), half | length mm | ledge median (min..max) mm | trial fillet in SolidWorks (copy) | verdict |
|---|---|---|---|---|
| (-192.70, 10.95) and (-192.55, 8.59), both halves | 3.11 + 1.74 | 0.05 (0.003..0.05) | R0.75 "built" only by spilling over the cheek edge; R0.5 / R0.25 fail | no round fits |
| (-193.37, 14.82), both | 0.36 | 0.02 (0.003..0.06) | same chain | no round fits |
| (-193.41, 14.50), both | 0.28 | 0.13 (0.07..0.22) | same chain | no round fits |
| (-193.30, 16.26), both | 2.13 | 0.40 (0.01..1.10) | builds R0.25-0.75 by overflow | knife edge |
| (-193.43, 18.26), both | 1.65 | 0.47 (0.05..0.95) | builds R0.25-0.75 by overflow | knife edge |
| (-194.17, 12.82), both | 1.75 | 0.47 (0.06..1.15) | chain above | knife edge |
| (-193.73, 14.01), both | 0.89 | 0.62 (0.27..0.99) | chain above | r0.5 leaves < 0.12 land: knife edge |
| +y (-193.95, 19.38) / (-195.13, 19.40) | 0.92 / 0.61 | 0.07 / 0.12 | R0.25 only / builds | no round fits |
| +y (-196.26, 14.33) / (-197.00, 13.28) | 1.36 / 1.31 | 0.17 / 0.28 | builds / fails at every radius | no round fits |
| +y (-199.04, 12.98) | 1.30 | 0.54 (0.05..1.02) | builds | knife edge at r0.5 |
| (-193.25, 17.39), both | 0.13 | 1.07 | builds | fits R0.5 |
| (-199.91, 3.95), both: axle-lug / roller-fork arc | 4.94 | 1.22 (0.21..2.26) | builds R0.25-0.75 | fits R0.75 (tapered end) |
| +y (-195.09, 16.05), (-194.78, 18.29) | 2.88, 1.74 | 1.08, 1.26 | fail at R0.5 / R0.75 (next to the lug R1 fillets), R0.25 builds | R0.25 only: no cutter makes R0.25-0.5 |
| +y (-200.43, 11.57) | 2.70 | 1.17 | builds | fits R0.75 |

  21 of the 28 step edges have a median ledge of 0.02-0.62 mm. His cutters with a round of R0.25 or more are r0.5 and r0.75
  (`docs/fe/fe1212/GABRIEL_CAM_EDIT.md`, CAM_ROOT_TENSIONER "r0.75 your biggest corner cutter"). r0.2 is the next one down.
  When the ledge is narrower than the round, the round runs off the ledge onto the lower layer's outer wall. On a 0.05 mm
  ledge an r0.5 round ends 0.28 mm up that wall at a sharp angle: a feather edge. That breaks the acceptance's "no knife
  edges". SolidWorks "builds" several of these only by overflowing onto the next face. SEAR-CAD's 0.19 mm tooth ledge
  (s11/s12) showed the same thing: it was filled, not rounded.
- **Where the 18 FE spots sit.** The 14 nose-arm spots (7 per side) are on the narrow-ledge chain around x -193.3, z 12-19.
  Two of them, B(-190.44, 11.35) and B(-190.22, 15.83), are on outside (convex) edges, not steps at all. The 4 axle-lug /
  roller-fork spots are on the (-199.91, 3.95) arc, whose 1.22 mm ledge takes R0.75.
- **FE: not run.** The acceptance needs the rounded geometry saved first. A solve on today's sharp geometry repeats
  FE-SEAR-1219 (key f059a61ad6cdfcdf). No load-hole check was re-run either, because the nose-dowel and axle holes sit on the
  same unchanged geometry: SEAR-CAD's F3 nose-dowel row is still an estimate at u 0.87-0.89 (fatigue), above 0.85.
  The next session has to deal with it (Next steps 3).
- **cad_sync: nothing to sync.** No CAD file was saved, so there is no refusal or record and no accept command.
  CAD-RESYNC-1220 has nothing new from this task.

## Question for Gabriel (card)
Picture: `docs/cards/SEAR-EDGE_ledges.png`. Blue and orange are the cheek and centre outlines of the +y half. The numbers are
the ledge widths, and the black circle is the r0.5 round.
- (a) **Recommended.** Wherever the two outlines are within about 0.65 mm of each other on the nose arm (the 21 hairline
  ledges), draw them as one contour, the way SEAR-CAD session 20 did in the lug zone. Then round the real steps that are left
  (the axle-lug arc, the lug-zone and tail steps, 1.1-1.3 mm wide) with the r0.75 or r0.5 bull-nose, and solve. Which outline
  wins at each ledge needs one more check: the centre is cut back for clearance around the nut, so the default would be the
  cut-back (smaller) outline, which removes at most 0.62 mm of cheek. That gets an interference check over the swing.
- (b) Round only the 7 wide steps now. The 21 hairline ledges stay sharp, get the "break edges <= 0.1" deburr, and their
  stress stays reported, not rated.
- (c) Use the r0.2 cutter on the hairline ledges, below his R0.25 floor. Even R0.2 is wider than the 0.02-0.13 mm ledges,
  so those would still be knife edges.

## Decisions
1. **Stopped before saving any CAD edit.** The acceptance's failed-step rule says to restore and park with one picture, and
   never improvise another shape. Alternatives: round only the edges that take it (that leaves most of the 18 spots
   unrounded, and it is option (b), Gabriel's call), or merge the two outlines myself (that is a new shape, option (a)).
   Nothing needed restoring: his file was never written (inventory identical, same SHA-256).
2. **Step edges found by geometry, not by the FE sphere list.** The machining note names "the centre/cheek layer steps", so
   every concave edge in the joint planes counts (28 edges), not only the 18 spots FE-SEAR-1219 happened to land on. Two of
   those 18 spots sit on convex edges, which no bull-nose touches.
3. **Knife-edge threshold: a ledge narrower than the round plus about 0.1 mm of land counts as a knife edge.** The 0.1 is
   the drawing's edge-break note, so a smaller land would be deburred away anyway.
4. **No FE solve** on the unchanged geometry (it would repeat FE-SEAR-1219's cached result).

## Next steps (after Gabriel answers)
1. Option (a): edit `CheekSketch` / `Sketch1` (or a one-contour feature like `Common centre in lug zone`) at the nose arm
   so each ledge of 0.65 mm or less disappears. Re-run `docs/cad/SEAR-EDGE/classify.py` and `ledge.py` on the new STEP. Every
   remaining step should have a ledge >= R + 0.1.
2. Round the remaining steps. A plain `FeatureFillet3(131, R, ...)` on the step edges, one feature per radius, worked on the
   copy for the wide steps. Then part_check, inventory_diff, flat_mill_check, save_verified, export STEP, cad_sync cosmetic.
3. FE: `docs/fe/sear_1219/latched.py` pointed at the new STEP, with a refine ball (h 0.1 and then 0.05) at each former step
   spot. Check convergence per spot (< 5 %). Static 600 N against 460 MPa governs, since the linear 408/600 scaling gives
   fatigue an effective 543.8 MPa at the 600 N stress. Plus the nose-dowel / axle holes modelled as pin bearings, or a
   sourced lug hand check (the F3 row is at u 0.87 today).
4. Note for CAD-RESYNC-1220 (once the Sear is saved): re-export the Sear's twin mesh and FE field from the rounded CAD.
