# Trigger build and bench sheet (TRIG-HW, one page; order and pins updated by TRIG-REVIEW-CHK 12-14)

Frame B, mm, N, deg. Design values from `docs/handoffs/TRIG-HW.md`. Every pass line below is a bench criterion. Nothing here has been measured yet.

## 1. Before cutting the real plates: calibration coupon (7075, same tools, same CAM)
1. Mill a coupon with: two Ø3 holes 50.00 apart; the three pivot spacings (nut–sear, sear–trigger, trigger–bolt bush) drilled 0.15 under and reamed H7; one Ø6.5 H7 bush hole; one release-block pocket.
2. Push ground pins (Ø3 dowels, Ø6.5 gauge or drill blank) into the holes. Measure over the pins with calipers and subtract one pin diameter (measured with the micrometer). Correct steps/mm until each spacing is within ±0.03 of the drawing.
3. Block pocket: the release block goes in by hand with no shake.

## 2. Assembly order (test dry first, bond last, bond removably)
1. Plates: clamp both plate stacks together with the frame screws. Drill, then ream **in one pass through both stacks**: Ø3 H7 (nut, sear, trigger pivots), Ø2 H7 (sear stop, nut stop, spring pins C and D), Ø6.5 H7 (bolt bushes). Deburr, separate, clean.
2. Trigger halves: drill/ream the pivot Ø3 H7 in each half. Fit the release block and its Ø1 dowel, screw the halves together (M3) with the block pushed home on its floor and end wall. **First build without the plunger and trigger spring** (tests 0–2 need it out; the spring sits inside the screwed halves).
3. Springs, before fitting (shopping list S1/S2 acceptance): trigger spring **1.90–2.09 kg at L 24.66 and ≤ 2.68 kg at L 22.76** on a kitchen scale; sear spring leg S1 **0.66–0.80 kg at 7.0 mm** from the coil axis at its installed angle (45–55 N·mm). Both together keep the sear closing ≥ 1.5 × the trigger spring's push while cocking (TRIG-HW §4.2).
4. Sear: roller and 9 greased needles on the Ø2 axle, nose dowel (needle roller Ø3 × 9.8 pressed into an R7 nose hole; with an H7 hole use an m6 dowel), lock pin (as bought).
5. Pivot pins are **needle rollers Ø3 × 23.8** (h-fit, ≥ 58 HRC): the sear and the trigger must each spin freely on their own pin before anything else. Fit the sear spring on pin D before pin D goes in. Fit the nut, sear and trigger between the plates, then push the Ø3 pivot pins through. Pins C, D, sear stop and nut stop: Ø2. Sear spring: leg S2 under pin C, leg S1 under the sear lobe's left flank. **All pins dry** until step 9; check the pin ends are flush-in before each test.
6. Safety-stop bolt: eccentric bushes in the Ø6.5 holes with their index marks **pointing to the rear (−x), both the same** (nominal, β = 0), bolt through, detent wire on the +y outer plate.
7. Dry, spring out: tests 0, 1 (100 N) and 2.
8. Push the pins out, open the trigger halves, fit plunger and trigger spring in the blade channel, close, reassemble (pins still dry). Repeat test 0 with the spring in (the sear must click in 20/20 against it), test 1 at 100 N, and a **dry marker test at 300 N** (test 3 method). An uneven line now: re-ream before bonding.
9. **Bond the pins with Loctite 641** (medium strength, comes apart with a pin punch, no heat): grease the nut, sear and trigger bores first, then put a drop on each pin end **at the plate faces only**, from outside, so nothing wicks into a bore a part turns in. Assemble, latch and hold about 50 N on the cable strap for the full cure (24 h). The load pushes each pivot pin onto the same side of both plate stacks, so the pins cure parallel to each other (TRIG-HW §5.1: bonded unloaded, the tilt can reach 2.48 mrad and fail R9a; this step is not optional). The parts turn on the pins; aluminium never rubs on a moving pin.
10. After the cure: a **paint mark across each pin end and the plate** (a dab of nail varnish). A broken mark means the pin walked or turned.
11. The nut–sear contact stays dry (no oil). Grease only the needles.
12. Opening it again (to swap the release block): push the trigger pivot pin out with a Ø2.5 pin punch, clean the old compound off the pin and the holes, and repeat steps 9–10 and test 3.

## 3. Setting the rest stop (the engagement)
- Start at the nominal: both index marks to the rear. That is the twin's validated rest (break 2.8–3.4 deg, pull 15.6–29.0 N on the groove, `simulated`).
- Turning **both** bushes together moves the rest by about 1.585 x sin(bush turn): 0.028 deg per degree of bush turn near nominal (1 deg of trigger for about 39 deg of bush). Each degree of rest moves the break by 1.0 deg and the groove pull by about 6–8 N. Keep the two marks parallel.
- Marks turned **down** (toward the grip): rest moves away from the pull = more engagement, more creep, more pull. **Never more than 39 deg down** (rest −1.0 deg): beyond about −1.2 deg the sear lands on another trigger surface (twin, TRIG-HW §6).
- Marks turned **up**: less engagement, less creep, less pull. Up to 90 deg is mechanically possible; the pull floor sets the real limit.
- Rule on the bench: pull below 15 N (test 5) or a release in test 6 → turn the marks down 15 deg and repeat; pull above 45 N or break past 2.0 mm (4 deg) → up 15 deg. Then lock the bushes with medium threadlocker (Loctite 243) and record the angle.
- Don't set the rest heavier than this to make the bow's pull heavier: half a degree of extra engagement (about 18° of bush turn down) already breaks the hold rule R6 on nominal parts (twin −5.65° at rest −0.5°; on nominal parts every rule passes only from −0.22° to +0.10°). In the bow the pull is lighter than on the bench: the twin gives **11.5–21.7 N at the real 331–408 N latched load** against 15.6–29.0 N at 517/600 N (`simulated`, `docs/trig_review_chk/review_twin.json`). That is expected; the knock test in the bow (test 9) is what checks it.

## 4. Bench tests (rig: trigger module clamped, short steel cable in the string groove, ratchet strap through a 100–300 kg crane scale; padding, out of the cable line, eye protection)
**Start at 100 N, then 300 N, then 517 N.** The release kicks the nut and the sear into their stops; look at both stop pins after each step (see TRIG-HW §7).

| # | Test | Pass |
|---|---|---|
| 0 | No load, trigger spring out: every part turns freely, side play present. Push the nut closed by hand 20 times | sear clicks in 20/20; nut stays open on its stop after each release |
| 1 | About 100 N, trigger spring out: latch, pull slowly, measure finger travel to the break at the groove | break after 1.3–1.9 mm at the nominal setting (2.8–3.4 deg on finger arms 26–32 mm); outside: re-check the bush marks and the coupon |
| 2 | **Self-return**: 517 N, trigger spring still out, ease the trigger halfway through its creep and let go. Then §2 step 8 (spring in, still dry) | snaps back to the bolt on its own; with the spring: trigger back on the bolt 20/20 |
| 3 | **Marker test** (dry at 300 N in §2 step 8, then bonded at 517 N after §2 step 9): marker on the catch face and the block face, latch, release | even line across the whole width (one end only: re-ream, or bond the pins into their parts under load, TRIG-FIX §4) |
| 4 | **Overload**: 600 N latched for 5 min, then fire | no crack, no dent you can feel; pins roll straight on glass; creep unchanged |
| 5 | **Pull force** at 517 N, 5 readings with a luggage scale at the groove. Set the rest stop (§3) on this | 15–45 N (twin 15.6–29.0 N at nominal) |
| 6 | **Knock**: 517 N, 10 firm mallet blows top, bottom, sides, front, back; tap the trigger onto the bolt; drop the padded rig 5 cm | no release, creep unchanged (fails: more creep at §3) |
| 7 | **Safety** at 517 N: safety on, pull 150 N at the groove; off, fire. Then, uncocked (trigger resting at about 15 deg on the roller), try to push the bolt to Safe | holds 150 N, trigger moves ≤ 0.5 mm at the groove; fires when off; the bolt **cannot** go to Safe uncocked |
| 8 | **Endurance**: 50 latch and release cycles at 517 N (cable, never a dry fire), then inspect faces, pins and both stop pins; re-measure creep | no change you can see or measure; no peening on the stop pins |
| 9 | In the bow: before the first shot, repeat the **knock test (6) at the real draw** with the bow cocked and no bolt, then measure the pull (5 readings); 20 shots, then re-check creep, pull, stop pins and the **paint marks on the pin ends** | no release in the knock test; pull recorded (twin 11.5–21.7 N, `simulated`); creep unchanged; no broken paint mark |
| 10 | **Bolt-hold foot** (in the bow, bolt removed): press the kitchen scale up under the foot at the bolt's height | about 150 g (1.5 N, BOLT-G); then the heaviest bolt stays put muzzle-down and upside down |
