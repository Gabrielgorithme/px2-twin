# Trigger build and bench sheet (TRIG-HW, one page)

Frame B, mm, N, deg. Design values from `docs/handoffs/TRIG-HW.md`. Every pass line below is a bench criterion. Nothing here has been measured yet.

## 1. Before cutting the real plates: calibration coupon (7075, same tools, same CAM)
1. Mill a coupon with: two Ø3 holes 50.00 apart; the three pivot spacings (nut–sear, sear–trigger, trigger–bolt bush) drilled 0.15 under and reamed H7; one Ø6.5 H7 bush hole; one release-block pocket.
2. Push ground pins (Ø3 dowels, Ø6.5 gauge or drill blank) into the holes. Measure over the pins with calipers and subtract one pin diameter (measured with the micrometer). Correct steps/mm until each spacing is within ±0.03 of the drawing.
3. Block pocket: the release block goes in by hand with no shake.

## 2. Assembly order
1. Plates: clamp both plate stacks together with the frame screws. Drill, then ream **in one pass through both stacks**: Ø3 H7 (nut, sear, trigger pivots), Ø2 H7 (sear stop, nut stop, spring pins C and D), Ø6.5 H7 (bolt bushes). Deburr, separate, clean.
2. Trigger halves: drill/ream the pivot Ø3 H7 in each half. Fit the trigger spring in the boss cavity (leg T1 in its notch). Fit the release block and its Ø1 dowel, screw the halves together (M3).
3. Sear: roller and 9 greased needles on the Ø2 axle, nose dowel, lock pin (as bought).
4. Fit the sear spring on pin D before pin D goes in. Fit the nut, sear and trigger between the plates, then push the Ø3 pivot pins through. Pins are fixed in the plates with retaining compound (Loctite 638); the parts turn on the pins. Dry first; bond only after test 0 passes.
5. Pins C, D, sear stop and nut stop: Ø2 h6, retaining compound. Lay leg T2 and leg S2 on pin C, leg S1 under the sear lobe.
6. Safety-stop bolt: eccentric bushes in the Ø6.5 holes with their index marks at 12 o'clock (nominal, β = 0), bolt through, detent wire on the +y outer plate.
7. The nut–sear contact stays dry (no oil). Grease only the needles.

## 3. Setting the rest stop (the engagement)
- Turning **both** bushes together moves the trigger rest by 0.028 deg per degree of bush turn (1 deg of trigger per 36 deg of bush) around the nominal; full range ±1.58 deg at ±90 deg of bush. Keep the two index marks parallel.
- Turning the marks toward the **front** (+x) gives more creep (rest moves away from the pull); toward the back, less.
- Target after test 1: break after **1.2–2.0 mm** of finger travel at the groove (2.3–3.9 deg). Then lock the bushes with medium threadlocker (Loctite 243).

## 4. Bench tests (rig: trigger module clamped, short steel cable in the string groove, ratchet strap through a 100–300 kg crane scale; padding, out of the cable line, eye protection)
**Start at 100 N, then 300 N, then 517 N.** The release kicks the nut and the sear into their stops; look at both stop pins after each step (see TRIG-HW §7).

| # | Test | Pass |
|---|---|---|
| 0 | No load: every part turns freely, side play present. Push the nut closed by hand 20 times | sear clicks in 20/20; trigger returns to the bolt every time; nut stays open on its stop after each release |
| 1 | About 100 N: latch, pull slowly, measure finger travel to the break at the groove. Set the rest stop (§3) | break after 1.2–2.0 mm |
| 2 | **Self-return**: 517 N, trigger spring leg T2 lifted off pin C, ease the trigger halfway through its creep and let go | snaps back to the bolt on its own |
| 3 | **Marker test**: marker on the catch face and the block face, latch at 517 N, release | even line across the whole width (one end only: re-ream or bond the pins in place) |
| 4 | **Overload**: 600 N latched for 5 min, then fire | no crack, no dent you can feel; pins roll straight on glass; creep unchanged |
| 5 | **Pull force** at 517 N, 5 readings with a luggage scale at the groove | 15–45 N (expected 15–33 N) |
| 6 | **Knock**: 517 N, 10 firm mallet blows top, bottom, sides, front, back; tap the trigger onto the bolt; drop the padded rig 5 cm | no release, creep unchanged (fails: more creep at §3) |
| 7 | **Safety** at 517 N: safety on, pull 150 N at the groove; off, fire. Then, uncocked (trigger resting at about 15 deg on the roller), try to push the bolt to Safe | holds 150 N; fires when off; the bolt **cannot** go to Safe uncocked |
| 8 | **Endurance**: 50 latch and release cycles at 517 N (cable, never a dry fire), then inspect faces, pins and both stop pins; re-measure creep | no change you can see or measure; no peening on the stop pins |
| 9 | In the bow: 20 shots, then re-check creep, pull, stop pins | unchanged |
