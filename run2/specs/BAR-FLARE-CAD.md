# BAR-FLARE-CAD: the longer hidden round in the cable bar's knob holes

BAR-TOP-LOAD solved the strongest dry fire (5350 N) with the worst fit his build sheet allows: the knob holes' upper edge reads u 0.99 of yield on the saved bar, and 0.94 with the flare R10 over 3.5 mm instead of R6 over 2.5. Gabriel was told 0.96 at worst. Standing rule (Gabriel 12-21): a hidden shape change that buys strength and is not harder to machine goes into his CAD with a backup, and he is shown it after.

## Steps
1. Input: the flare that KNOB-ON-FLARE names (its handoff), and BAR-TOP-LOAD's handoff. If its sizes differ from the ones below, its sizes win. How the bar is built in SolidWorks, and its rehearsal scripts: `docs/handoffs/TENS-BAR-CAD.md`, `docs/cad/TENS-BAR-CAD/`.
2. Backup by hash, rehearse on copies, then change the two knob holes of `Tensioner.SLDPRT` in place: mouth D14.3, as sizes of his own features if the flare is one, else the flare as a new named feature with its sizes. Arms, outline, seats, mount untouched.
3. Against the target solid within 0.05 mm at the flares, nothing else moved. `A. Handles` and `PX2`, Load and Preload: 0 errors, knobs and screws where they were.
4. The bar's underside has a leftover step of 0.24 to 0.27 mm at x -222.6 (PLATE-BAR-FIT's handoff): the optimised arms met the kept mount there. Gabriel dislikes patched shapes, so take it out while the part is open if one clean change does it: the underside runs smoothly from the mount into the arms, adding material only, at least 0.3 mm left to the redrawn middle plates, the mount's corner not touched. Added material there needs no new solve. If it takes a pile of features or moves the loaded corner, leave it and say so.
5. Milling note, cut list and `CUT_GATE` row of the bar: new flare, and the state after this check (strength no longer holds it back; say what still does: plate of 16 mm or more, PLATE-BAR-FIT).

## Don't
Any other edit. `NutV2`. Any limit.
