# BAR-FLARE-CAD: the longer hidden round in the cable bar's knob holes

BAR-TOP-LOAD solved the strongest dry fire (5350 N) with the worst fit his build sheet allows: the knob holes' upper edge reads u 0.99 of yield on the saved bar, and 0.94 with the flare R10 over 3.5 mm instead of R6 over 2.5. Gabriel was told 0.96 at worst. Standing rule (Gabriel 12-21): a hidden shape change that buys strength and is not harder to machine goes into his CAD with a backup, and he is shown it after.

## Gabriel's yes
2 January 2027, 12:27, to the redrawn neck and the plates' edge (`docs/cards/BAR-NECK_neck.png`), "Put both in your CAD?": **"Yes, put it in"**. The corner with everything at its worst at once (5350 N and frequencies 3 % off: 0.97 to 0.99 by scaling) needs no solve: worst cases are not stacked (DESIGN_LOCK, 2 January). On its own each stays at 0.91 or about 0.89, no yield.

## Steps
1. Input: the flare that KNOB-ON-FLARE names (its handoff), and BAR-TOP-LOAD's handoff. If its sizes differ from the ones below, its sizes win. How the bar is built in SolidWorks, and its rehearsal scripts: `docs/handoffs/TENS-BAR-CAD.md`, `docs/cad/TENS-BAR-CAD/`.
2. Backup by hash, rehearse on copies, then change the two knob holes of `Tensioner.SLDPRT` in place: mouth D14.3, as sizes of his own features if the flare is one, else the flare as a new named feature with its sizes. Arms, outline, seats, mount untouched.
3. Against the target solid within 0.05 mm at the flares, nothing else moved. `A. Handles` and `PX2`, Load and Preload: 0 errors, knobs and screws where they were.
4. The neck between mount and arms as BAR-NECK designed it and Gabriel approved it, in the same edit, built the way its handoff says, no seam left. Then `Sketch13` of `SliderBody_MidPlateV2` follows the new underside (its construction lines and `Gap` 0.3; mirror rebuilt): overlap zero, gap even within 0.05 mm. `Bar_Ramp_A` 138 and `Bar_Crown_R` 12 change in the same save as the bar: the new bar hits the old plate edge by 0.17 mm. Swapping `Skin_Arms` was never tried: rehearse it on copies, then run `tools.seam_check` on the STEP exported from his part and look at cuts across part x 21.8 to 32.
   **Knob, in the same save as the bar** (KNOB-ON-FLARE): `CableKnob`, `Root_R` of `Fillet_SpigotRoot` 0.4 -> 0.6, every configuration, hidden. Never R0.6 on a bar with the old hole mouth. Tolerance 0 / -0.1, so a stock cutter with a 0.5 mm corner radius will do: R0.5 reads 443 to 445 MPa with everything at its worst at 5350 N, by scaling about 420 at the design load 5050 N (u 0.91). That replaces the handoff's 0 / -0.05 (worst cases are not stacked, Gabriel 2 January). The note says how to cut the round and to look at it before the knob is used.
5. Milling note, cut list and `CUT_GATE` row of the bar: new flare, and the state after this check (strength no longer holds it back; say what still does: plate of 16 mm or more, PLATE-BAR-FIT).

## Don't
Any other edit. `NutV2`. Any limit.
