# BOW-CAD: CAD items from the 12-14 build-readiness sweep (cam bearing, LimbClamp corner, Tensioner wing)

Source: docs/reviews/BUILD_READINESS_2026-12-14.md, items 2, 4 and 7, and BOW-PAPER's bearing choice. Gabriel's
12-14 direction ("make my life easier", the hobby rules in DESIGN_LOCK) and his 12-13 dry-fire pick (the Tensioner wing)
cover these edits.

1. **Cam bearing:** insert the HK0608 (INA) bearing part (OneDrive\PX2\Bearings\HK0608.SLDPRT) into A. Cam on both
   sides, mated in the Ø10 bore on the Ø6 pin (Gabriel 12-14: the real cams have them). Check the tip assembly mass
   (the shot model's 55-70 g band), clearances and the twin's CAD re-read.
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
- **Limb-tip mass:** the bearing adds mass to the cam (69.79 g before it, band 55-70 g). Report the new mass and, if it
  leaves the band, what that band protects and what changes; don't redesign the cam to get back in it.
