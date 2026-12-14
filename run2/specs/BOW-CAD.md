# BOW-CAD: CAD items from the 12-14 build-readiness sweep (cam bearing, LimbClamp corner, Tensioner wing)

Source: docs/reviews/BUILD_READINESS_2026-12-14.md, items 2, 4 and 7, and BOW-PAPER's bearing choice. Gabriel's
12-14 direction ("make my life easier", the hobby rules in DESIGN_LOCK) and his 12-13 dry-fire pick (the Tensioner wing)
cover these edits.

1. **Cam bearing, check only (Gabriel 12-14):** "don't add the bearing to the cam part, it's a separate part. I'm pretty
   sure it's already inside the assembly." Don't edit the cam part for it. Look in the assembly (A. Cam / the bow
   assembly) for the HK0608 as its own component on both sides, mated in the Ø10 bore on the Ø6 axle. If it is there,
   report where and its mass, and that's all. Only if it is missing from the assembly, insert the bearing part
   (OneDrive\PX2\Bearings\HK0608.SLDPRT) as a separate component and mate it; never merge it into the cam part.
   Then the tip assembly mass (the shot model's 55-70 g band), clearances and the twin's CAD re-read.
1b. **LeftCam step 10, the ledge fill (Gabriel 12-14: "Yes, add it"):** apply step 10 exactly as written in
   docs/fe/fe1212/GABRIEL_CAM_EDIT.md (Sketch_LedgeFill, Boss_LedgeFill_45, Fillet_LedgeFillEnd_R04,
   Fillet_FlankWall_R01) to his LeftCam, after a checked backup; the mirror cam follows. Check the volumes it gives
   (6240.44 then 6240.45 mm³, ± 0.01) against his part's starting volume, zero rebuild errors, one body.
2. **LimbClamp blind-end axle-bore corner (item 4):** drawn sharp, the FE grows 628 → 818 MPa with mesh refinement
   (FE-BOW.md:15) and it yields on every shot as drawn (DRY-FIX.md:192-194, 319-325). Give it a corner radius he can
   machine (his end mills: 0.2, 0.5, 0.75 mm corner radius, DESIGN_LOCK machinability rule; a drill-point or a
   ball-end shape is fine if it is how he'd make it), then re-solve that corner on Winder (until 12-15 17:00) or
   locally under 3 GB, converged, against the 7075 limits. If no machinable radius passes, stop and card it.
3. **Tensioner wing +2.5 mm / R10.45 (item 7):** his 12-13 pick from DRY-FIX, not yet in his CAD; the shopping list
   already carries the matching M6 x 20 screws. Apply it as DRY-FIX wrote it, and check it with the dry-fire margins
   DRY-FIX gives.
For every edit: a backup zip of every file you'll save, checked before the first save; mem_guard before saves (at least
1.5 GB of free commit); zero rebuild errors; interference check; twin re-read for the changed parts. Hand in
docs/handoffs/BOW-CAD.md, plain summary first, then ## Decisions.

## Added 12-14 17:30 from the queue review (docs/reviews/QUEUE_REVIEW_2026-12-14.md, model output, checked by the coordinator)
- **Limb-clamp spacers to black POM** (BOW-PAPER §1.4 step 6): set the spacer parts' material and appearance to POM,
  black.
- **The LimbClamp corner solve:** at the design case E37, worst dry fire and shot, and judge fatigue at 25 000 cycles
  (design life 5 000 shots x 5, DESIGN_LOCK 12-14). Quote the load source.
- **Limb-tip mass:** if the bearing was missing and you add it, it adds mass to the tip (69.79 g before it, band 55-70 g). Report the new mass and, if it
  leaves the band, what that band protects and what changes; don't redesign the cam to get back in it.
