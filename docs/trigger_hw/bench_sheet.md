# Trigger build and bench sheet (TRIG-HW, one page)

Frame B, mm, N, deg. Design values from `docs/handoffs/TRIG-HW.md`. Every pass line below is a bench criterion. Nothing here has been measured yet.

## 1. Before cutting the real plates: calibration coupon (7075, same tools, same CAM)
1. Mill a coupon with: two Ø3 holes 50.00 apart; the three pivot spacings (nut–sear, sear–trigger, trigger–bolt bush) drilled 0.15 under and reamed H7; one Ø6.5 H7 bush hole; one release-block pocket.
2. Push ground pins (Ø3 dowels, Ø6.5 gauge or drill blank) into the holes. Measure over the pins with calipers and subtract one pin diameter (measured with the micrometer). Correct steps/mm until each spacing is within ±0.03 of the drawing.
3. Block pocket: the release block goes in by hand with no shake.

## 2. Assembly order
1. Plates: clamp both plate stacks together with the frame screws. Drill, then ream **in one pass through both stacks**: Ø3 H7 (nut, sear, trigger pivots), Ø2 H7 (sear stop, nut stop, spring pins C and D), Ø6.5 H7 (bolt bushes). Deburr, separate, clean.
2. Trigger halves: drill/ream the pivot Ø3 H7 in each half. Fit the release block and its Ø1 dowel, screw the halves together (M3). **First build without the plunger and trigger spring** (tests 0–2 need it out; the spring sits inside the screwed halves).
3. Sear: roller and 9 greased needles on the Ø2 axle, nose dowel, lock pin (as bought).
4. Fit the sear spring on pin D before pin D goes in. Fit the nut, sear and trigger between the plates, then push the Ø3 pivot pins through. Pins C, D, sear stop and nut stop: Ø2 h6. Sear spring: leg S2 under pin C, leg S1 under the sear lobe's left flank. **All pins dry** for tests 0–2. With TRIG-STOPS's design S applied: pin D is a Ø3 dowel with the two PETG spacers (6.05 mm on −y, 1.15 mm on +y, trimmed so S1 sits on the rib), S1 on the rib at the +y face, the sear-stop sleeve pushed against the −y inner plate.
5. Safety-stop bolt: eccentric bushes in the Ø6.5 holes with their index marks **pointing to the rear (−x), both the same** (nominal, β = 0), bolt through, detent wire on the +y outer plate.
6. After test 2: push the pins out, open the trigger halves, fit plunger and trigger spring in the blade channel, close, reassemble.
7. **Bond the pins:** wet the plate ends of every pin with Loctite 638, assemble, latch and hold about 50 N on the cable strap for the full cure (24 h). The load pushes each pivot pin onto the same side of both plate stacks, so the pins cure parallel to each other (TRIG-HW §5.1). The parts turn on the pins; aluminium never rubs on a moving pin.
8. The nut–sear contact stays dry (no oil). Grease only the needles.

## 3. Setting the rest stop (the engagement)
- Start at the nominal: both index marks to the rear. That is the twin's validated rest (break 2.8–3.4 deg, pull 15.6–29.0 N on the groove, `simulated`).
- Turning **both** bushes together moves the rest by about 1.585 x sin(bush turn): 0.028 deg per degree of bush turn near nominal (1 deg of trigger for about 39 deg of bush). Each degree of rest moves the break by 1.0 deg and the groove pull by about 6–8 N. Keep the two marks parallel.
- Marks turned **down** (toward the grip): rest moves away from the pull = more engagement, more creep, more pull. **Never more than 39 deg down** (rest −1.0 deg): beyond about −1.2 deg the sear lands on another trigger surface (twin, TRIG-HW §6).
- Marks turned **up**: less engagement, less creep, less pull. Up to 90 deg is mechanically possible; the pull floor sets the real limit.
- Rule on the bench: pull below 15 N (test 5) or a release in test 6 → turn the marks down 15 deg and repeat; pull above 45 N or break past 2.0 mm (4 deg) → up 15 deg. Then lock the bushes with medium threadlocker (Loctite 243) and record the angle.

## 4. Bench tests (rig: trigger module clamped, short steel cable in the string groove, ratchet strap through a 100–300 kg crane scale; padding, out of the cable line, eye protection)
~~**Start at 100 N, then 300 N, then 517 N.** The release kicks the nut and the sear into their stops; look at both stop pins after each step (see TRIG-HW §7).~~
**Corrected by TRIG-STOPS (12-14): no release under any load on the hard Ø2 stop pins, not even 100 N.** The release
model (docs/handoffs/TRIG-STOPS.md, `simulated`) gives the Ø2 nut-stop pin about 1.1 GPa at a 100 N release when
the pull behaves like the bow, and about 3.0 GPa when it comes from a ratchet strap. A strap stores much more energy
than the bow's string (`assumed` hand calculation). Until soft stops are fitted:
- Tests 0, 2, 4 (hold only), 6 (hold only) and 7 (safety hold) are allowed. Before any trigger pull that would fire,
  **let the strap off to zero**, then fire.
- Tests 1, 3, 5, 8 and 9 (each fires under load) wait for the soft stops. **Soft stops means both** (TRIG-STOPS,
  session 2): the nut's TPU sleeve on a Ø3 dowel at the plate boss (TRIG-STOPS §3, design F) and the sear's
  stepped lobe with its TPU sleeve on a Ø3 dowel, the stock spring on a Ø3 pin D (TRIG-STOPS §4b, design S, session
  4). With only the nut stop fitted, still no loaded release: the sear's hard Ø2 pin takes 1.4-1.7 kN at 331 N.
  Both fitted, tests 0b and 0c pass first.
- With soft stops fitted, the rig's stored energy decides the release load. Mark the cable and measure how much the
  whole rig stretches (strap, cable and scale) between 0 and the test load F, with calipers. Release only when
  F x stretch / 2 ≤ 0.25 J (517 N: stretch ≤ 0.97 mm, 300 N: ≤ 1.67 mm). In practice that means a steel cable with a
  turnbuckle in place of the ratchet strap for the 517 N releases. Then go 100 → 300 → 517 N, look at both stops
  after each step, and check that **the nut stays open on its stop** after every release (a bouncing nut can swing
  back far enough for the sear spring to close it).

| # | Test | Pass |
|---|---|---|
| 0 | No load, trigger spring out: every part turns freely, side play present. Push the nut closed by hand 20 times | sear clicks in 20/20; nut stays open on its stop after each release |
| 0b | **Sleeve modulus** (TRIG-STOPS §4b), before fitting either sleeve (sear and nut are printed from the same reel). Print two test sleeves OD 6.5, ID 2.9, 10.0 long with the real ones' settings. Each on a Ø3 dowel between two flat steel bars (vice jaws with a dial gauge across them, or weights on a lever); read the total approach a (mm) after 10 s at 50, 100, 150, 200 N. E_c = 3 F t / (4 L √6.5 (a/2)^1.5), t 1.75, L 10.0 | every reading inside **90.7-143.5 MPa** (at 100 N: a 0.30 mm at 90.7, 0.22 mm at 143.5; TPU 95A as assumed, 60 MPa: 0.39 mm). Use the lowest reading for life and the floor, the highest for the dowel. OD back within 0.05 mm after 1 min. **Any reading under 54.3 MPa (a over 0.42 mm at 100 N): reject the reel for both sleeves, sear and nut.** At 600 N (test 4 fires at it) the sear sleeve would go past its 0.60 maximum strain, so fit neither sleeve and make no loaded release until a harder grade (98A or 64D) measures at least 54.3. 54.3-90.7: the sear sleeve is a wear part (inspect after every session, spares); the nut's stays under its long-life strain. Over 143.5: fail, the sear dowel goes past its 743 MPa fatigue limit at 408 N. A new reel is a purchase: Gabriel's call |
| 0c | **Sear leg and spring** (design S fitted, no load, trigger spring out): S1 measures 10.0 ± 0.1 mm from its tip to the far side of the coil, the free angle 194.6 ± 1° on the template. At the latch S1 bears on the rib only. Open the sear by hand onto its sleeve and hold | S1 still on the rib's flank below its corner; let go: the sear snaps back to the latch 10/10 |
| 1 | About 100 N, trigger spring out: latch, pull slowly, measure finger travel to the break at the groove | break after 1.3–1.9 mm at the nominal setting (2.8–3.4 deg on finger arms 26–32 mm); outside: re-check the bush marks and the coupon |
| 2 | **Self-return**: 517 N, trigger spring still out, ease the trigger halfway through its creep and let go. Then §2 steps 6–7, and repeat test 0 with the spring in | snaps back to the bolt on its own; with the spring: trigger back on the bolt 20/20, and cocking slowly, the sear clicks in 20/20 (the sear spring beats the trigger's push: TRIG-HW §4.2, TRIG-STOPS §4b) |
| 3 | **Marker test** (pins bonded, §2 step 7): marker on the catch face and the block face, latch at 517 N, release | even line across the whole width (one end only: re-ream, or bond the pins into their parts under load, TRIG-FIX §4) |
| 4 | **Overload**: 600 N latched for 5 min, then fire | no crack, no dent you can feel; pins roll straight on glass; creep unchanged |
| 5 | **Pull force** at 517 N, 5 readings with a luggage scale at the groove. Set the rest stop (§3) on this | 15–45 N (twin 15.6–29.0 N at nominal) |
| 6 | **Knock**: 517 N, 10 firm mallet blows top, bottom, sides, front, back; tap the trigger onto the bolt; drop the padded rig 5 cm | no release, creep unchanged (fails: more creep at §3) |
| 7 | **Safety** at 517 N: safety on, pull 150 N at the groove; off, fire. Then, uncocked (trigger resting at about 15 deg on the roller), try to push the bolt to Safe | holds 150 N, trigger moves ≤ 0.5 mm at the groove; fires when off; the bolt **cannot** go to Safe uncocked |
| 8 | **Endurance**: 50 latch and release cycles at 517 N (cable, never a dry fire), then inspect faces, pins and both stop pins; re-measure creep | no change you can see or measure; no cut, flat or crack on the TPU stop sleeves, no peening on any bare pin |
| 9 | In the bow: 20 shots, then re-check creep, pull, stop sleeves and pins | unchanged; sleeves whole (spares on hand: they are safety parts) |
