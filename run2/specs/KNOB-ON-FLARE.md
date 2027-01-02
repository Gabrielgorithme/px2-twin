# KNOB-ON-FLARE: does the longer hidden round in the bar cost the knob its strength?

The bar's knob hole gets a longer flare (BAR-TOP-LOAD: hole's edge u 0.99 -> 0.94 at 5350 N). The straight wall that holds the knob's spigot gets 1 mm shorter, and the audit read the knob itself 4 to 6 % higher in the builder's own solves. By scaling, not solved, for the knob: about 0.84 at 5050 N and 0.89 at 5350 N with 0.02 mm of play. KNOB-B-CHECK already had u 0.91 at 5050 N with 0.03 mm of play, so that fit could reach yield. `BAR-FLARE-CAD` is held until this is answered.

## Steps
1. What fit his build sheet and the drawings really allow: largest play of spigot in hole, smallest and largest knob. Use these, no wider.
2. Solve knob (bore corner, first and last thread) and hole's edge together on `docs/tens_topo/result/Tensioner_final.step` and `Tensioner_flare.step`, 5350 N, at both ends of that fit, tip models of BAR-TOP-LOAD. 5050 N for the worst of them. Two meshes where u is 0.85 or more. Batch the cases, reuse cached solves.
3. In the same solves, read the corner under the knob screw's head (788 MPa at one sharp node on one mesh at 5050 N, element mean 455): with a real under-head radius (sourced) or by a second mesh. No study of its own.
4. Pick the flare that makes the worst of hole and knob lowest: R10 x 3.5, the old R6 x 2.5, or one between (at most two more shapes). Hole's edge 0.96 or under with any fit he can build is what Gabriel was told. If no flare keeps both at 0.96 or under, try the knob's own hidden side first (spigot length, thread start, bore corner), within his machining, and bring the numbers back.
5. Hand BAR-FLARE-CAD its file and sizes, or say that the one from BAR-TOP-LOAD stands. If another flare wins: check the mount's corner once (0.852 / 0.843 with the long one; 0.87 comes back).

## Don't
His CAD, `NutV2`, any limit, the visible shape. No wider fit study.
