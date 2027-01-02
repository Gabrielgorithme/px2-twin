# PLATE-BAR-FIT: the two large middle plates and the cable bar are drawn into each other

TENS-BAR-CAD reports 3.43 mm3 of overlap between `Tensioner` and each `SliderBody_MidPlateV2` (4.07 with the old bar, so it is older). Coordinator's look at the export of 1 January (frame B): it sits just under the bar's cross screw (M4x30), x -226.3 to -220.2, z 13.5 to 17.1, over the inner 2 mm of the plate (y 5.5 to 7.5, and mirrored). The plate's upper edge there (R13.05 about x -216.74, z 4.55; R3.5 about -228.19, 16.50) follows the bar's underside (R12 about -215.99, 5.90; R3.5 about -226.81, 17.00), but lies roughly half a millimetre too high. Both parts are still to be milled: as drawn they do not go together.

## Part 1: what it is, and one picture (then stop with needs_human)
1. Read both parts and their places as saved today (the newest export if the files are unchanged). Confirm the overlap, its largest depth, and that the two parts are fixed to each other in the real bow. Look at every other place where the bar and the body plates come close, in the same pass. If it turns out to be meant or not real, say so and finish without a question.
2. The fix that disturbs least. First choice: lower the plate's edge there, both plates, one contour of his own sketch, so that it clears the bar by 0.3 mm with a round he can mill (R1.1 or more, a little over a stock cutter's). The bar stays as he approved it. Check the plate's strength beside that edge, old against new, with the loads its last study used; u 0.85 or under.
3. One picture, close, on the bow: the clash marked, then the new edge. needs_human, at most 40 words, simple words ("cable bar", "middle plates of the body"), options "Yes, trim the plates (Recommended)" and "No, leave it".

## Part 2: only after his yes
Backup, the edit in `SliderBody_MidPlateV2` through SolidWorks (its mirror follows), rebuild clean, overlap zero in Load and Preload, clearances over the cycle as before, nothing else changed. Cut and milling lists brought up to date. The twin's plate mesh: the smallest read that shows it, in the same task if the tools allow, else one line to the coordinator.

## Don't
Touch `NutV2`, the Tensioner or any limit. Any other edit in his CAD.
