# SEAR-EDGE: the Sear's R0.25 layer-step rounds into Gabriel's CAD, then the unconverged Sear spots solved

Gabriel 12-20 ~23:05, verbatim: "Yes, queue it" — to: "Queue a worker to add the R0.25 edge rounds to the sear CAD and re-solve those spots?"
Then, same minute: "Add more than 0.25 if possible and keep it machinable". So R0.25 is the floor: use the largest radius
that each step can take and his cutters can make.
Why (coordinator, 12-20 ~23:00, read-only check of FE-SEAR-1219): the Sear's verdict (146.8 MPa, u 0.319, smooth face
B(-194.18, -2.17, 13.13)) excludes 22 `not_converged` spheres (data/fe_fields/manifest.d/FE-TRIG.json; tools/fe/twin.py
mask_not_converged; 586 of 2526 display vertices): 18 unrounded centre/cheek layer steps (233-401 MPa, rising 7-60 % per
mesh halving, rule < 5 %) and 4 load holes (nose dowel r2.2, roller axle r1.9). The axle hole never converged (hand lug
check u <= 0.71); the nose-dowel edge is an estimate (u 0.87). SEAR-CAD's machining note puts a bull-nose >= R0.25 at those
steps (docs/handoffs/SEAR-CAD.md:85, :735), but the CAD has sharp steps (docs/handoffs/FE-SEAR-1219.md:18, :38, Decision 6).

## Read first
docs/handoffs/FE-SEAR-1219.md (whole), docs/handoffs/SEAR-CAD.md (machining note, the R0.25 study near :735, the s20 lug
cases), data/fe_fields/manifest.d/FE-TRIG.json (the 22 spheres), run2/specs/GAB-CAM-EDIT.md and docs/handoffs/SEAR-BACKER.md
(the CAD-edit pattern: backup, read-back, cad_sync), run2/lock/2_build.md (7075-T6 460 static / 369.8 fatigue at R 0,
25 000 cycles), docs/handoffs/SEAR-7075B.md.

## Do
1. CAD (local SolidWorks, his file Components/Sear*.SLDPRT — find the exact name in the CAD inventory): backup first, read
   back, add rounds on exactly the centre/cheek layer-step edges the machining note names (the 18 step spots), nothing
   else. Radius: the largest of his corner-radius / ball cutters (the project's tool list: r0.2, r0.5, r0.75 and any other
   in the CAM docs) that is >= R0.25 and fits each step: no knife edge or sliver, wall left >= the project's minimums, the
   step's height and the neighbouring faces allow it, the cutter reaches it from the setup SEAR-CAD's machining note uses,
   and no new interference with mating parts over the swing. One radius for all steps if possible (one tool), else per step;
   table: step, radius chosen, what limits it; read back from disk; volume/mass before/after; no interference over the sear swing (SEAR-BACKER's poses); cad_sync.
   A failed step or a missed check: restore from backup, needs_human with one picture; never improvise another shape.
2. FE on the saved geometry (tools/fe, Winder runner, one solve at a time): the FE-SEAR-1219 load cases, the steps now
   rounded, converged to < 5 % per halving at every former step spot; the two load holes with their bearing modelled the way
   SEAR-CAD's lug cases do, converged or bounded by a sourced hand check. Rate each spot (u vs 460 static at 600 N and 369.8
   fatigue at 408 N), report the new max over the whole Sear and the remaining not_converged spheres (should be none).
   Any rated u > 0.85: needs_human with one picture and the geometric options inside the room (Gabriel 12-19: geometry, not
   material windows).
3. Note for CAD-RESYNC-1220: the Sear's twin mesh and FE field must be re-exported from the rounded CAD.
