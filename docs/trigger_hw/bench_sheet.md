# Trigger build and bench sheet (TRIG-HW, one page; order and pins updated by TRIG-REVIEW-CHK 12-14, rest stop by TRIG-HOLD 12-14, sear roller and rest stop by SEAR-BUSH 12-16, stop bolt and bushes by TRIG-STOCK 12-16, sear stop and sear spring by HW-LIST5 12-20 from SEAR-CAD Part D)

Frame B, mm, N, deg. Design values from `docs/handoffs/TRIG-HW.md`. Every pass line below is a bench criterion. Nothing here has been measured yet.

**Sear stop and sear spring changed (Gabriel 12-19 ~20:55, "Yes, apply all"; SEAR-CAD session 21).** The sear now
stops with a flat lug on a printed **StopBlock98A** (Flexfill TPU 98A) seated on a **2.5 mm 7075 backer bar** across
the two MidPlateV2, instead of the round TPU 95A sear sleeve on a Ø3 stop dowel; the sear spring is the **stock 1.4 mm /
OD 7 / 3-turn spring** on pin D moved 2.5 mm. Its tests are §5 below (SEAR-CAD Part D items 7-10). Where this sheet
still speaks of the sear sleeve, its stop dowel or the 198.6° spring jig, those passages are marked **replaced** and
kept for the record; the nut sleeve and everything else stand.

## 1. Before cutting the real plates: calibration coupon (7075, same tools, same CAM)
1. Mill a coupon with: two Ø3 holes 50.00 apart; the three pivot spacings (nut–sear, sear–trigger, trigger–bolt bush) drilled 0.15 under and reamed H7; one Ø6 H7 bush hole; one release-block pocket.
2. Push ground pins (Ø3 dowels, Ø6 gauge or drill blank) into the holes. Measure over the pins with calipers and subtract one pin diameter (measured with the micrometer). Correct steps/mm until each spacing is within ±0.03 of the drawing.
3. Block pocket: the release block goes in by hand with no shake.

## 2. Assembly order (test dry first, bond last, bond removably)
1. Plates: clamp both plate stacks together with the frame screws. Drill, then ream **in one pass through both stacks**: Ø3 H7 (nut, sear, trigger pivots), Ø2 H7 (sear stop, nut stop, spring pins C and D), Ø6 H7 (bolt bushes, TRIG-STOCK 12-16: was Ø6.5). Deburr, separate, clean. With TRIG-STOPS's soft stops applied in CAD (designs F and S, §4): Ø3 H7 for the nut stop (in the new plate boss), the sear stop and pin D; pin C is then the only Ø2 hole in the latch.
2. Trigger halves: drill/ream the pivot Ø3 H7 in each half. Fit the release block and its Ø1 dowel, screw the halves together (M3) with the block pushed home on its floor and end wall. **First build without the plunger and trigger spring** (tests 0–2 need it out; the spring sits inside the screwed halves).
3. Springs, before fitting (shopping list S1/S2 acceptance): trigger spring **1.90–2.00 kg at L 24.66 and ≤ 2.68 kg at L 22.76** on a kitchen scale; sear spring leg S1 **0.66–0.80 kg at 7.0 mm** from the coil axis at its installed angle (45–55 N·mm). Both together keep the sear closing ≥ 1.5 × the trigger spring's push while cocking (TRIG-HW §4.2), and the 2.00 kg top keeps the held trigger from self-opening at the bow's 331 N (§3, test 2b).
   - **Replaced (HW-LIST5 12-20): the sear spring is the stock 1.4 mm spring, accepted by the shopping list's "P02 acceptance" (0.72-0.76 kg at 9.4 mm on a 192.4° Ø3 jig) and §5 item 8. Kept for the record:** ~~**Sear spring for design S** (the build: every loaded release needs it, §4). Same scale method, at design S's own installed angle: leg S1 cut to 7.0 ± 0.1 from the coil axis, the coil on a **Ø3 rod**, leg S2 against a stop at an included angle of **198.6°** (print it; bend S2 first against a 192.5° free-angle template), S1 pressed down to the angle with the scale at 7.0 mm: **0.71–0.80 kg** (48.7–54.9 N·mm). Under 0.71 kg the cocking balance against the stiffest accepted trigger spring falls under 1.5; more is better than less up to 0.80 (TRIG-STOPS §4b, session 6). Don't use the 197.2° jig for design S: a spring accepted there carries 57–66 N·mm once fitted.~~
   - Today's Ø2 pin D lets the stock coil (bore 3.6) sit 0.8 mm low under its legs' push, where the installed angle is about 191° rather than 197.2° (TRIG-STOPS session 6, `simulated`). If test 0 fails because the sear does not click in, that is the likely cause; the build uses design S anyway.
4. Sear: the roller is the DIN 179 A 4 × 7 drill bush cut to 6.0 (shopping list S9): 9 greased Ø1 × 5.8 needles in its bore, on the Ø2 × 10.3 axle through both cheeks (reamed together), an M2 washer each side between the bush and the cheeks (SEAR-BUSH); nose dowel (needle roller Ø3 × 9.8 pressed into an R7 nose hole; with an H7 hole use an m6 dowel), lock pin (as bought).
5. Pivot pins are **needle rollers Ø3 × 23.8** (h-fit, ≥ 58 HRC): the sear and the trigger must each spin freely on their own pin before anything else. Fit the sear spring on pin D before pin D goes in. Fit the nut, sear and trigger between the plates, then push the Ø3 pivot pins through. Pins C, D, sear stop and nut stop: Ø2. Sear spring: leg S2 under pin C, leg S1 under the sear lobe's left flank. **All pins dry** until step 9; check the pin ends are flush-in before each test. With TRIG-STOPS's soft stops applied: the nut stop is a Ø3 dowel in the plate boss carrying its TPU sleeve (design F); pin D is a Ø3 dowel with the two PETG spacers (6.05 mm on −y, 1.15 mm on +y, trimmed so S1 sits on the rib), S1 on the rib at the +y face, ~~and the sear-stop Ø3 dowel's sleeve pushed against the −y inner plate (design S). TRIG-STOPS2: the sear carries the tooth (a hollow that wraps the sleeve) and the sleeve is eccentric: push it on with its notch (the thick side) toward the sear's head, ±15°.~~ **Replaced (HW-LIST5): the sear stop is the backer bar (the HSS flat P42 since HW-LIST6, was 7075) slid through the two MidPlateV2 slots with the StopBlock98A seated on it (§5 item 9); pin D is at its moved hole, the PETG spacers re-set for the 5.6 mm coil (SEAR-ASM).** Test 0b on the 95A reel before the nut sleeve goes in, §5 item 7 on the 98A reel before the block is printed, test 0c once the sear stop is in.
6. Safety-stop bolt (TRIG-STOCK 12-16): eccentric bushes in the Ø6 holes, both turned the same way **down from the rear (−x, toward the grip) for a rest of −0.80°** (SEAR-BUSH, §3: about 30° by TRIG-HW's formula, 23° in the CAD; set it on the trigger, not on the mark; §3's table converts the rest to marks for your bushes' measured offset). The bolt is a plain Ø4 × 24 pin (ISO 8734 4 × 24 hardened dowel as bought, or a Ø4 HSS drill shank cut to 24 ± 0.1 with a cut-off wheel and its ends broken on the diamond plate): push it through both bushes, ends 0.5 below both outer plate faces (calipers, ± 0.2). No detent wire any more. Each bush's slotted face goes outward: the slots are only for turning the bush (a 1 mm screwdriver blade). After §3 has set the rest: one drop of Loctite 641 on the bolt at the +y bush face (it holds the bolt axially; the lever plates cover both ends 0.3-1.0 mm away as a backup), then lock both bushes as §3 says.
7. Dry, spring out: tests 0 and 2. Test 1 (100 N) fires: only with both soft stops fitted (§4).
8. Push the pins out, open the trigger halves, fit plunger and trigger spring in the blade channel, close, reassemble (pins still dry). Repeat test 0 with the spring in (the sear must click in 20/20 against it). With both soft stops fitted (§4, under its rig rule): test 1 at 100 N and a **dry marker test at 300 N** (test 3 method). An uneven line now: re-ream before bonding.
9. **Bond the pins with Loctite 641** (medium strength, comes apart with a pin punch, no heat): grease the nut, sear and trigger bores first, then put a drop on each pin end **at the plate faces only**, from outside, so nothing wicks into a bore a part turns in. Assemble, latch and hold about 50 N on the cable strap for the full cure (24 h). The load pushes each pivot pin onto the same side of both plate stacks, so the pins cure parallel to each other (TRIG-HW §5.1: bonded unloaded, the tilt can reach 2.48 mrad and fail R9a; this step is not optional). The parts turn on the pins; aluminium never rubs on a moving pin. After the cure, fire only as §4 allows (on the hard Ø2 stop pins: strap off to zero first).
10. After the cure: a **paint mark across each pin end and the plate** (a dab of nail varnish). A broken mark means the pin walked or turned.
11. The nut–sear contact stays dry (no oil). Grease only the needles.
12. Opening it again (to swap the release block): push the trigger pivot pin out with a Ø2.5 pin punch, clean the old compound off the pin and the holes, and repeat steps 9–10 and test 3.

## 3. Setting the rest stop (the engagement)
- **Set point (SEAR-BUSH, 12-16; replaces TRIG-HOLD's 12° for the Ø7 drill-bush roller): rest −0.80°.** Both bushes
  turned down from the rear by the same angle: about 30° by TRIG-HW's formula (1.585 × sin 30.3° = 0.80), about 23° in
  the CAD (its slot, bolt and trigger nose sit about 0.03 mm off the formula), so **set it on the trigger, not on the
  mark**. It keeps the bench pull within 15–45 N and the creep within 2–4° at 517/600 N with the part tolerances, with
  0.2° of creep margin at the worst build (`simulated`, `docs/sear_bush/bush_twin.json`, `docs/sear_bush/mc_summary.json`,
  `docs/handoffs/SEAR-BUSH.md`). Twin at the set point, nominal parts: hold −4.64°, break 2.93–3.38°, groove pull
  17.2–32.2 N at 517/600 N; across the full tolerance Monte Carlo (12 draws: faces, edge break, seats, outline offsets, pivots) break 3.11–3.69° at 517 N μ 0.30, worst 3.795° with the nut face, pull ≥ 15.21 N (517 N μ 0.05) and ≤ 34.8 N, hold ≤ −4.07°.
- Turning **both** bushes together moves the rest by about 1.585 x sin(bush turn): near the set point 0.024 deg per
  degree of bush turn (1 deg of trigger for about 42 deg of bush). Each degree of rest moves the break by about 1.0 deg,
  the hold by 2.3 deg and the groove pull by about 5.5 N. Keep the two bushes parallel.
- **The rule is the rest angle; the mark angles follow the bush offset (PINS-SIMPLE, 12-15).** The bushes are made to
  fit on assembly, offset 0.20 ±0.03 (both in one set-up), so the rest moves by 1.585 × (e / 0.200) × sin(bush turn).
  Measure each bush's offset e with calipers, (thickest wall − thinnest wall) / 2, and use the mean of the two. The mark
  angles on this sheet (30°, 37°, 23°, 39°) are TRIG-HW's formula at e = 0.200; for another e, turn the marks to give
  the same **rest**: mark = asin(rest / (1.585 × e / 0.200)). Read from the table (`assumed`, hand, TRIG-HW's formula;
  the CAD needs about 7° less for the same rest, so the trigger decides, not the mark):

  | Offset e (mm) | Set point, rest −0.80° | Fallback (7° down at 0.200), rest −0.96° | Lighter step (7° up at 0.200), rest −0.63° | **Never past, rest −1.0°** |
  |---|---|---|---|---|
  | 0.17 | 36.4° down | 45.4° | 27.9° | 47.9° |
  | 0.20 | 30.3° | 37.3° | 23.4° | 39.1° |
  | 0.23 | 26.0° | 31.8° | 20.2° | 33.3° |

  The bush no longer limits the turn (TRIG-STOCK 12-16: the detent wire is gone, so the 40° notch and its 45° cap no
  longer apply): the limit is the rest angle only. Using the 0.200 marks on a 0.23 bush would put 39° down at rest
  −1.15°, past the −1.0° limit: that is why the limit is written as a rest angle. If the two bushes differ by more than 0.02, remake
  the off one.
- Bushes turned **further down** (toward the grip): more engagement, more hold, more creep, more pull. **Never past
  −1.0° of rest** (about 39° by the formula at e 0.200, TRIG-HW's cap): twin at −1.0° on nominal parts 3.58° of creep at 517 N μ 0.30 and about 4.0° at the worst build, R3 0.923 (≤ 1.0), every rule passing; beyond about −1.2° the sear lands on another trigger surface (TRIG-HW §6).
- Bushes turned **back up**: less engagement, less hold, less creep, less pull. The pull floor comes first (15 N at
  about −0.4° of rest on nominal parts); the hold limit (−2°) is further up.
- Rule on the bench (test 5 at 517 N): pull below 15 N or a release in test 6 → turn both bushes 7° further down (the table's
  fallback for your offset) and repeat, never past −1.0° of rest; pull above 45 N or break past 4° (2.0 mm at the groove) → 7° back up and repeat.
  Then lock the bushes **in place**, without taking them out (TRIG-STOCK, from the 12-14 review): one drop of thin
  cyanoacrylate (household superglue, liquid, not gel) at each bush's rim joint on the outer plate face; it wicks into
  the 0.01-0.03 gap. Record the angle. Friction alone already holds a set bush: at the 150 N yank the bolt load (about
  333 N per bush) turns a bush with at most 333 × 0.20 = 67 N·mm, and plate friction resists about 0.15 × 333 × 3.0
  = 150 N·mm (μ 0.15 `assumed`, hand); the glue is the backup. To reset later: a sharp twist with pliers on a screwdriver
  in the slot breaks the glue, or acetone.
- **In the bow the pull is lighter and the creep longer than on the bench**, as expected at the lower load: twin at the
  set point **12.4–23.6 N** and break **3.44–3.92°** (3.65–4.25° at 331 N μ 0.30 across the Monte Carlo) at the real 331–408 N latched load (against 17.2–32.2 N
  and 2.93–3.38° at 517/600 N). Longer creep at the real load is finger travel before the break, not less hold; the
  pull and creep bands are judged at 517/600 N (TRIG-HOLD Decision 1).
- **Self-return at the bow's real load** (rule R6: a trigger eased part-way through its creep must be pushed back by
  the sear, never pulled on toward the break). Twin at 331 N, μ 0.30, stiffest accepted trigger spring: the least
  self-closing held position is **−0.53°** at the set point (−0.39° worst across the full Monte Carlo). Test 2b and test 9 still check it.
- **If test 2b fails** (the trigger does not snap back at 331 N, or creeps on to a release): turn both bushes **7°
  further down** (the table's fallback), never past −1.0° of rest, then repeat test 5 first: go on only if the break at 517 N stays ≤ 4°
  (2.0 mm at the groove) and the pull ≤ 45 N; then tests 2b and 1. If it still fails, or the break passes 4°, stop and
  report.
- Before SEAR-BUSH (Ø6 tire): set point 12° down (rest −0.33°), never more than 25° down (rest −0.67°, TRIG-HOLD;
  PINS-SIMPLE's table gave them for e 0.17-0.23). Those numbers do not apply to the Ø7 bush: at −0.33° its pull floor
  falls under 15 N.

## 4. Bench tests (rig: trigger module clamped, short steel cable in the string groove, ratchet strap through a 100–300 kg crane scale; padding, out of the cable line, eye protection)
~~**Start at 100 N, then 300 N, then 517 N.** The release kicks the nut and the sear into their stops; look at both stop pins after each step (see TRIG-HW §7).~~
**Corrected by TRIG-STOPS (12-14): no release under any load on the hard Ø2 stop pins, not even 100 N.** The release
model (docs/handoffs/TRIG-STOPS.md, `simulated`) gives the Ø2 nut-stop pin about 1.1 GPa at a 100 N release when
the pull behaves like the bow, and about 3.0 GPa when it comes from a ratchet strap. A strap stores much more energy
than the bow's string (`assumed` hand calculation). Until soft stops are fitted:
- Tests 0, 2, 4 (hold only), 6 (hold only), 7 (safety hold) and 10 are allowed. Before any trigger pull that would
  fire, **let the strap off to zero**, then fire.
- Tests 1, 3, 5, 8 and 9 (each fires under load), test 2b (it probes the held trigger's self-opening margin at 331 N,
  which the twin puts inside its own scatter, so a fail is a release) and the 100 N and 300 N releases of §2 steps
  7–8 wait for the soft stops. **Soft stops means both** (TRIG-STOPS,
  session 2): the nut's TPU sleeve on a Ø3 dowel at the plate boss (TRIG-STOPS §3, design F) and the sear's
  stepped lobe with its TPU sleeve on a Ø3 dowel, the stock spring on a Ø3 pin D (TRIG-STOPS §4b, design S, session
  4). With only the nut stop fitted, still no loaded release: the sear's hard Ø2 pin takes 1.4-1.7 kN at 331 N.
  Both fitted, tests 0b and 0c pass first.
- With soft stops fitted, the rig's stored energy decides the release load. Mark the cable and measure how much the
  whole rig stretches (strap, cable and scale) between 0 and the test load F, with calipers. Release only when
  F x stretch / 2 ≤ 0.25 J (517 N: stretch ≤ 0.97 mm, 331 N: ≤ 1.51 mm, 300 N: ≤ 1.67 mm). In practice that means
  a steel cable with a turnbuckle in place of the ratchet strap for the 517 N releases. Then go 100 → 300 → 517 N, look at both stops
  after each step, and check that **the nut stays open on its stop** after every release (a bouncing nut can swing
  back far enough for the sear spring to close it).

| # | Test | Pass |
|---|---|---|
| 0 | No load, trigger spring out: every part turns freely, side play present. Push the nut closed by hand 20 times | sear clicks in 20/20; nut stays open on its stop after each release |
| 0b | **Sleeve modulus** (TRIG-STOPS §4b), before fitting either sleeve (sear and nut are printed from the same reel). Print two test sleeves OD 6.5, ID 2.9, 10.0 long with the real ones' settings. Each on a Ø3 dowel between two flat steel bars (vice jaws with a dial gauge across them, or weights on a lever); read the total approach a (mm) after 10 s at 50, 100, 150, 200 N. E_c = 3 F t / (4 L √6.5 (a/2)^1.5), t 1.75, L 10.0 | ~~**sear sleeve: every reading inside 54.3-65 MPa** (SEAR-CAD, Gabriel 12-19: the two-half 7075 sear's tooth stops on this sleeve; its 3D FE passes up to 65 MPa, u 0.99 at 600 N; at 100 N: a 0.42 mm at 54.3, 0.37 mm at 65).~~ **The sear-sleeve window 54.3-65 MPa is replaced (HW-LIST5 12-20): no sear sleeve any more; the sear's 98A block is tested by §5 item 7 (E_c 40.3-200 MPa).** The rest of this row still holds for the nut sleeve; its sear-sleeve sentences are replaced too. **Nut sleeve: every reading inside 54.3-143.5 MPa** (TRIG-STOPS2, unchanged). A reel reading 65-143.5 may print the nut sleeve only; the sear sleeve then needs a softer reel or print setting that reads 54.3-65 (TRIG-STOPS2's long-life note, strain 0.358 at 408 N on a 54.3 reel, still holds) (at 100 N: a 0.30 mm at 90.7, 0.22 mm at 143.5; TPU 95A as assumed, 60 MPa: 0.39 mm). Use the lowest reading for life and the floor, the highest for the dowel. OD back within 0.05 mm after 1 min. **Any reading under 54.3 MPa (a over 0.42 mm at 100 N): reject the reel for both sleeves, sear and nut.** At 600 N (test 4 fires at it) the sear sleeve would go past its 0.60 maximum strain, so fit neither sleeve and make no loaded release until a harder grade (98A or 64D) measures at least 54.3. ~~54.3-90.7: the sear sleeve is a wear part~~ (superseded by TRIG-STOPS2: both sleeves are long-life from 54.3 up). Over 143.5: fail, the sear dowel goes past its allowable at 408 N (796 MPa at 143.5 against 992 at 25 000 cycles, TRIG-STOPS2 decision 3; on TRIG-STOPS' infinite-life 743 MPa the top would be 122.5). A new reel is a purchase: Gabriel's call |
| 0c | **Replaced in part (HW-LIST5): the spring check is §5 item 8, the stop check §5 item 9; the S1-on-the-rib and snap-back checks stand.** ~~**Sear leg and spring** (design S fitted, no load, trigger spring out): S1 measures 10.0 ± 0.1 mm from its tip to the far side of the coil, and the spring passed §2 step 3 on the 198.6° jig (0.71–0.80 kg at 7.0 mm). At the latch S1 bears on the rib only. The sleeve's notch faces the sear's head (±15°, TRIG-STOPS2); recheck it at every inspection. Open the sear by hand onto its sleeve and hold: the sear's tooth sits in the sleeve, not on its edge~~ Spring and stop fitted (§5 items 8-9), no load: S1 bears on the rib only; open the sear by hand onto the 98A block and hold: the lug's face sits flat on the block | S1 still on the rib's flank below its corner; let go: the sear snaps back to the latch 10/10 |
| 1 | About 100 N, trigger spring out: latch, pull slowly, measure finger travel to the break at the groove | break after 1.3–2.2 mm at the set point, rest −0.80° (2.9–3.9 deg on finger arms 26–32 mm: the twin's 331–600 N range; 100 N is below it, so expect the long end); outside: re-check the bush marks and the coupon |
| 2 | **Self-return**: 517 N, trigger spring still out, ease the trigger halfway through its creep and let go. Then §2 step 8 (spring in, still dry) | snaps back to the bolt on its own; with the spring: trigger back on the bolt 20/20, and cocking slowly, the sear clicks in 20/20 (the sear spring beats the trigger's push: TRIG-HW §4.2, TRIG-STOPS §4b) |
| 2b | **Self-return at the bow's load**: as test 2 at **331 N** (the bow's real latched load), trigger spring out, 10 times; then with the spring in, 20 times. Ease the trigger slowly to about half its break travel (≈ 0.9–1.1 mm at the groove: the twin break at 331 N is 3.65–4.3° at the set point), hold 2 s, let go. A fail is a release at 331 N, so run it only with both soft stops fitted and under §4's rig rule | snaps back to the bolt on its own every time, no release; fails: §3, marks 7° further down (19° in all), gated on test 5 |
| 3 | **Marker test** (dry at 300 N in §2 step 8, then bonded at 517 N after §2 step 9): marker on the catch face and the block face, latch, release | even line across the whole width (one end only: re-ream, or bond the pins into their parts under load, TRIG-FIX §4) |
| 4 | **Overload**: 600 N latched for 5 min, then fire | no crack, no dent you can feel; pins roll straight on glass; creep unchanged |
| 5 | **Pull force** at 517 N, 5 readings with a luggage scale at the groove. Set the rest stop (§3) on this | 15–45 N (twin 17.2–32.2 N at the set point, rest −0.80°); break ≤ 4° (≤ 2.0 mm at the groove) |
| 6 | **Knock**: 517 N, 10 firm mallet blows top, bottom, sides, front, back; tap the trigger onto the bolt; drop the padded rig 5 cm | no release, creep unchanged (fails: more creep at §3) |
| 7 | **Safety** at 517 N: safety on, pull 150 N at the groove; off, fire. Then, uncocked (trigger resting at about 15 deg on the roller), try to push the bolt to Safe | holds 150 N, trigger moves ≤ 0.5 mm at the groove; fires when off; the bolt **cannot** go to Safe uncocked |
| 8 | **Endurance**: 50 latch and release cycles at 517 N (cable, never a dry fire), then inspect faces, pins and both stop pins; re-measure creep | no change you can see or measure; no cut, flat or crack on the TPU stops (nut sleeve, sear 98A block), no peening on any bare pin |
| 9 | In the bow: before the first shot, with the bow cocked and no bolt, repeat the **self-return (2b) at the real draw**: ease the trigger to half its creep, hold 2 s, let go, 20 times (spring in). Then the **knock test (6) at the real draw**, then measure the pull (5 readings); 20 shots, then re-check creep, pull, stop sleeves and pins and the **paint marks on the pin ends** | trigger back on the bolt 20/20 and no release in the self-return or the knock test; pull recorded (twin 12.2–23.6 N at the set point, `simulated`); creep unchanged; no broken paint mark; sleeves whole (spares on hand: they are safety parts) |
| 10 | **Bolt-hold foot** (in the bow, bolt removed): press the kitchen scale up under the foot at the bolt's height | about 150 g (1.5 N, BOLT-G); then the heaviest bolt stays put muzzle-down and upside down |

## 5. Sear stop and sear spring (SEAR-CAD Part D items 7-10, Gabriel 12-19 ~20:55; HW-LIST5 12-20)

Part D's items 1 and 3 (session 11: the sear-sleeve modulus window **54.3-65 MPa** and the sleeve stop check after the
first 20 shots) are **replaced** by items 7 and 10 below, because the round sear sleeve has left the sear stop. They stay
in `docs/handoffs/SEAR-CAD.md` for the record; the nut sleeve's test 0b (54.3-143.5 MPa) is unchanged. Labels: the
limits come from SEAR-CAD's simulations (stop law, CalculiX, spring model with assumed data); nothing is measured yet.

| # | Test | Pass |
|---|---|---|
| 7 | **Test 0b for the 98A reel** (P40), before the block is printed. Print a **10 x 10 x 4 mm coupon** from the reel with the block's settings (same job, 100 % infill). Squeeze it to **20 %** (0.8 mm) between flat steel bars on the bench (vice with a dial gauge, or weights on a lever) and read the force F: E_c = (F / 100 mm²) / 0.20 | **E_c 40.3-200 MPa**, i.e. **F 806-4 000 N at 0.8 mm** (hand: E_c × 0.20 × 100 mm²). The low end decides the margin; the §4 crane scale (up to 300 kg, about 2 940 N) covers it, and a reading still under 2 940 N at 0.8 mm also proves ≤ 147 MPa. A reel that needs more than 2 940 N: measure the top end on a stronger rig before accepting. 40.3 keeps the stop's soft-end ratio at x1.25 (SEAR-CAD 1.31 at 42.3, simulated); 200 is the lug FE's stiff end (u 0.82 ≤ 0.85). Outside: another 98A reel or print setting, re-measured |
| 8 | **Spring cocking check (kitchen scale)**, the stock spring (P02, accepted on the jig) on pin D, sear at the latch: the torque the sear spring gives at the nose | **≥ 1.5 x the latch closing, i.e. a latch closing of 40.5-43.1 N·mm** (worst tolerance corner: 1.48 at 39.2, about 1.50 at 40.5 by interpolation, 1.53 at 43.1; nominal 1.63; SEAR-CAD `spring_s18.json`, assumed spring data). Less: open S2 a degree and repeat, or the next stock spring up |
| 9 | **Block and backer fit:** the HSS flat 2 x 4 (P42, cut to 14.8 ± 0.1, edges broken; HW-LIST6: replaces the 7075 bar from P41, Gabriel 12-20) slides into both MidPlateV2 slots (4.05 x 2.05) by hand (0.05 mm fit), no rock; the printed block seats on the bar; marking blue on the lug's face, sear closed onto the block | bar in by hand, no rock; **≥ 80 % blue contact over r 6.0-9.75**. The bar is 14.8 ± 0.1 long (15.0 mm room between the two MidPlateV2 faces) |
| 10 | **First 20 shots at 100-300 N** (under §4's rig rule), then look at the stop | block thickness within **0.1 mm** of new after 1 min, no cut where the face meets it; the lug's foot (R1.5) and the nose-arm corner free of marks |

Machining note (SEAR-CAD): the lug foot R1.5 (Ø3 end mill) and the six R1.0 lug fillets (Ø2) as drawn; at the
centre/cheek layer steps a bull-nose cutter ≥ R0.25.
