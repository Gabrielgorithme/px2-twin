# Trigger build and bench sheet (TRIG-HW, one page; order and pins updated by TRIG-REVIEW-CHK 12-14, rest stop by TRIG-HOLD 12-14, rest band and the bow's low load by STRETCH-TIDY 12-25, sear roller and rest stop by SEAR-BUSH 12-16, stop bolt and bushes by TRIG-STOCK 12-16, sear stop and sear spring by HW-LIST5 12-20 from SEAR-CAD Part D; pins, spacers, rest setting, new release block and nut check by BUILD-DOCS-FIX 12-22; grease, slow release, safety test and handling by SAFE-REAL 12-23)

**The whole body, start to finish, with what must go in before the plates close: §9 (BODY-PINS 12-28). §2 is the trigger's own part of it.**

Frame B, mm, N, deg. Design values from `docs/handoffs/TRIG-HW.md`; hold, break and pull figures from STRETCH-TIDY, TRIG-TOL-REAL and TRIG-SELFHOLD (new release block, R4 face, in his CAD since 12-21). Every pass line below is a bench criterion. Nothing here has been measured yet.

**Sear stop and sear spring changed (Gabriel 12-19 ~20:55, "Yes, apply all"; SEAR-CAD session 21).** The sear now
stops with a flat lug on a printed **StopBlock98A** (Flexfill TPU 98A) seated on a **HSS flat 2 x 4 x 14.8** (P42; was a 7075 bar) across
the two MidPlateV2, instead of the round TPU 95A sear sleeve on a Ø3 stop dowel; the sear spring is the **stock 1.4 mm /
OD 7 / 3-turn spring** on pin D moved 2.5 mm. Its tests are §5 below (SEAR-CAD Part D items 7-10). The old passages in §2 and §5 were taken out on 30 December
(the file's history has them); in §4 the few that are left are marked **replaced**. The nut sleeve and everything else stand.

**Corrected 12-23 (SAFE-REAL).** Each changed line carries its source in brackets. "Unbonded" below means no Loctite yet; it does not mean
ungreased. **Cut the trigger halves only from the CAD saved 12-23 06:49 or later**: since then
the safety's pocket in TriggerLeft is one round Ø4.30 pocket (`docs/handoffs/SAFE-POCKET-CAD.md`). With the older drawing about one build in 17
gets a pocket too tight for the safety bolt, and Safe stops the trigger closer to the release (`simulated`, assumed tolerances).

## 1. Before cutting the real plates: calibration coupon (7075, same tools, same CAM)
1. Mill a coupon with: two Ø3 holes 50.00 apart; the three pivot spacings (nut–sear, sear–trigger, trigger–bolt bush) drilled 0.15 under and reamed H7; one Ø6 H7 bush hole; one release-block pocket.
2. Push ground pins (Ø3 dowels, Ø6 gauge or drill blank) into the holes. Measure over the pins with calipers and subtract one pin diameter (measured with the micrometer). Correct steps/mm until each spacing is within ±0.03 of the drawing.
3. Block pocket: the release block goes in by hand with no shake.
4. **Nut catch, before the sear's nose-dowel holes are drilled** (NUT-CATCH-REAL; repeat after any lapping of the catch face). A low catch has one remedy, and it moves those holes: once they are drilled, a low nut needs a new sear.
   - Measure a 4 mm hex key across its flats (3.93-4.00): that is K. The drawn gap is **G = K − 3.54** (K less half the Ø3 dowel, 1.50, less the drawing's 2.04 from bore centre to catch face). Drawing band: G ± 0.05.
   - Push a Ø3 dowel through the nut's bore, sticking out one side. Lay the key flat on the catch face, against the nut's wall, sticking out the same side. Lay a steel rule on the key's top, reaching over the dowel, and **hold the rule down on the key with a finger**: the flat is only about 2.3 mm wide and the dowel about 5.6 mm away, so a feeler that lifts the rule makes a low catch look good.
   - Feel the gap between rule and dowel with feelers. **Pass: K − 3.59 goes in, K − 3.49 does not.** Examples: K 3.93 → 0.34 goes, 0.44 does not; K 4.00 → 0.41 goes, 0.51 does not. The reading is good to about ± 0.03 (assumed): within 0.03 of a limit, measure again.
   - **Gap too small = catch too low** by (K − 3.54) − gap. Grease does not excuse it. Don't drill the nose-dowel holes: they would go lower (toward the catch) by that same amount, and the wall and stress at that hole must be checked first. Report it.
   - **Gap too large = catch too proud.** Don't cock with it: the nut may not latch. Report it.
   - In the band: change nothing.

## 2. Assembly order (test unbonded first, bond last, bond removably)
1. Plates: clamp both plate stacks together with the frame screws. Drill, then ream **in one pass through both stacks**: **Ø3 H7** for the nut, sear and trigger pivots, the **nut stop** and the spring's **pin D**; **Ø2 H7** for **pin C** only; Ø6 H7 for the bolt bushes. The **sear stop has no pin**: it is the slot in the two MidPlateV2 (§5 item 9). The Ø3 hole of the old sear stop at B(−202.5, 14.18), still drawn in the other four plates, stays empty. Deburr, separate, clean.
2. Trigger halves: drill/ream the pivot Ø3 H7 in each half. The halves must have the 12-22 trim of the stop-bolt window (TRIG-STOP-TRIM; wall beside the window 1.46 mm, was 1.50): §3's rest applies only with it. Fit the release block (R4 face since 12-21) and its Ø1 dowel, screw the halves together (M3) with the block pushed home on its floor and end wall. **First build without the plunger and trigger spring** (tests 0–2 need it out; the spring sits inside the screwed halves). The spring is still a **needed part of the bow**: never cock the bow without it. On a build at the bad end of the tolerances, friction in the trigger's pivot can stop the string from pushing a half-pulled trigger back; the spring does it (hand estimate: string 63 N·mm, greased pivot about 50, spring 134–144). [review 12-22, finding 4]
3. Springs, before fitting (shopping list S1/S2 acceptance): trigger spring **1.90–2.00 kg at L 24.66 and ≤ 2.68 kg at L 22.76** on a kitchen scale; sear spring (stock 1.4 mm wire) **0.72–0.76 kg at 9.4 mm** from the coil axis on the 192.4° Ø3 jig (shopping list, "P02 acceptance"), then §5 item 8 in the module. Both together keep the sear closing ≥ 1.5 × the trigger spring's push while cocking (TRIG-HW §4.2), and the 2.00 kg top keeps the held trigger from self-opening at the bow's 323 N (§3, test 2b).
4. Sear (nut check of §1 item 4 passed first): the roller is the DIN 179 A 4 × 7 drill bush cut to 6.0 (shopping list S9), **at least 5.9 long, both edges broken by 0.3 at most** (shorter or rounder ends press harder on the release block; ROLLER-TILT): 9 greased Ø1 × 5.8 needles in its bore, on the Ø2 × 10.3 axle through both cheeks (reamed together), no washers: the sear's own cheeks guide the bush (SMALL-PARTS, in the CAD since 28 December); nose dowel (needle roller Ø3 × 9.8 pressed into an R7 nose hole; with an H7 hole use an m6 dowel), lock pin (as bought).
   - **Face the pivot bosses to the measured slot.** Measure the slot between the two inner plate faces at the sear pivot (drawn 11.00) and the sear over its two Ø6 bosses (drawn 10.86). Face both bosses evenly until the sear is **0.10-0.16 narrower than the slot**, that is 0.05-0.08 play per side. Leave at least 0.12 of boss on each side (over the bosses never under 10.74).
   - **Swings free:** sear on its dry pivot pin between the clamped plates, no spring: it falls under its own weight from both ends of its swing, 10/10, with no rub mark on its sides (marker).
5. Pivot pins are **needle rollers Ø3 × 23.8** (h-fit, ≥ 58 HRC): the sear and the trigger must each spin freely on their own pin before anything else. Fit the sear spring on pin D before pin D goes in. Fit the nut, sear and trigger between the plates, then push the Ø3 pivot pins through. **Pin C: Ø2 x 24 (P11, as bought). Pin D and the nut stop: Ø3 x 24 dowels (P13); the nut stop carries its TPU sleeve. Pins C and D get no glue: the Tensioner's wings stand 1.5 and 2.0 mm in front of their ends, and D has to come out to change the stop block (BODY-PINS). Sear stop: no pin.** Pin D carries the coil between the two printed spacers: **A 4.975 on −y, B 0.425 on +y** (P34); the 5.6 mm coil fills the 5.6 mm between them, so trim B if it binds. Sear spring: leg S2 under pin C, leg S1 under the lobe on the sear's +y cheek. **Grease now, before the first loaded test:** a thin film in the nut, sear and trigger bores, on the sear's boss faces and on the **sear's nose dowel** (grease or MoS2 film). Wipe the pin ends and keep the plate holes clean: Loctite goes there in step 9. No Loctite until step 9. [lock 3, Gabriel 12-18; review 12-22, finding 4 for the trigger's pivot] Check the pin ends are flush-in before each test. The sear stop is the HSS flat (P42) slid through the two MidPlateV2 slots with the StopBlock98A on it. Order: §5 item 7 on the 98A reel before the block is printed, item 9 (fit), then slide the flat through the block's hook, the block's end against the −y MidPlateV2 face. **No glue** (STOP-BLOCK-KEEP 12-23: the block hooks round the flat; the shot presses it onto the flat). The first print gets §5 item 9's fit check. Test 0b on the 95A reel before the nut sleeve goes in, test 0c once the sear stop is in.
   - **S1 wire clears the lug:** marker on the sear's lug and on the rounded step beside the +y cheek, spring in, swing the sear end to end 10 times. Pass: the wire marks only the +y cheek it bears on, nothing on the lug or the step, and the leg stays on the cheek's width (drawn 0.175 mm from each edge).
   - **Coil clears the trigger:** with the trigger in (its spring out), pull it slowly to its rear stop and back while a strip of printer paper (about 0.1 mm) lies between the coil and the trigger. Pass: the paper still slides at every trigger position (gap 0.17 mm with the coil pushed onto its pin as in use, `simulated`; 0.76 as drawn).
6. Safety-stop bolt (TRIG-STOCK 12-16): eccentric bushes in the Ø6 holes, both turned the same way **down from the rear (−x, toward the grip) for a rest of −1.07°** (§3: about 42.5° by TRIG-HW's formula, about 34° in the CAD; set it on the trigger with §3's strip, not on the mark). The bolt is a plain Ø4 × 24 pin (ISO 8734 4 × 24 hardened dowel as bought, or a Ø4 HSS drill shank cut to 24 ± 0.1 with a cut-off wheel and its ends broken on the diamond plate): push it through both bushes, ends 0.5 below both outer plate faces (calipers, ± 0.2). No detent wire any more. Each bush's slotted face goes outward: the slots are only for turning the bush (a 1 mm screwdriver blade). What keeps the bolt in is the lever's hub: with the hub at R5.7 (BODY-PINS) it stands 0.85 mm over the bolt's end at every lever angle (`simulated`; 0.15 with the old R5.0, too little: don't build it so). The bushes can then only be turned with the lever off. After §3 has set the rest: one drop of Loctite 641 on the bolt at the +y bush face (it holds the bolt while the lever is off; the hubs hold it for good), then lock both bushes as §3 says.
7. Unbonded, greased (step 5), spring out: test 0, then with both soft stops fitted (§4) tests 1 (100 N, it fires) and 2.
8. Push the pins out, open the trigger halves, fit plunger and trigger spring in the blade channel, close, reassemble (pins greased in the bores, still unbonded). Repeat test 0 with the spring in (the sear must click in 20/20 against it). With both soft stops fitted (§4, under its rig rule): test 1 at 100 N (**with the spring in, the break at 100 N comes late: 3.0–4.1 mm at the groove, not a fault**) and the **marker test at 300 N, still unbonded** (test 3 method). An uneven line now: re-ream before bonding.
9. **Bond the pins with Loctite 641** (medium strength, comes apart with a pin punch, no heat): renew the grease in the nut, sear and trigger bores first, **degrease the pin ends and the plate holes (acetone on a cotton bud)**, then put a drop on each end of the nut, sear and trigger pins and of the nut stop **at the plate faces only**, from outside, so nothing wicks into a bore a part turns in. Assemble, latch and hold about 50 N on the cable strap for the full cure (24 h). The load pushes each pivot pin onto the same side of both plate stacks, so the pins cure parallel to each other (TRIG-HW §5.1: bonded unloaded, the tilt can reach 2.48 mrad and fail R9a; this step is not optional). The parts turn on the pins; aluminium never rubs on a moving pin. After the cure, fire only as §4 allows (on bare stop pins: strap off to zero first).
10. After the cure: a **paint mark across each pin end and the plate** (a dab of nail varnish). A broken mark means the pin walked or turned.
    - **10b. Stake the ends (BODY-PINS 12-28; not tried yet).** Glue alone should not hold a pin that carries the string. With the pins centred, 0.5-0.6 under both plate faces:
      three centre-punch dents 0.3-0.4 from the hole's edge, 0.3 deep. Nut and sear pins: all three within 45° of the point **opposite** the pin's push on the plate, never at the hole's sides, where the plate works hardest; the others: evenly round. The dent pushes
      the edge over the pin. Do it on the nut pin, the sear pin, the trigger pin and the nut stop, both sides. **Not on the bushes** (their wall is 0.8 mm; a blow turns them).
      A block of wood under the other side; never strike the pin. Stone the dents' raised rims flat: the lever arm runs 0.1 from the plate.
    - **First on scrap:** a Ø3 pin 0.5 deep in a reamed hole in 2 mm 7075, three dents, no glue. It must hold **5 kg** pushed on the end (hand estimate: about 100 N per side).
      Less: deeper dents, try again.
11. **Grease (or MoS2 film) on the sear's nose dowel and on the sear's pivot**, always: at assembly, after any strip-down, and at every session. Also the
    trigger's pivot and the roller's needles. Dry, a nut pushed slowly can stop halfway with the string still loaded.
    [lock 3, Gabriel 12-18 "Let's do this then"; replaces "the nut–sear contact stays dry". Slow push locks from friction 0.23 on a
    nominal build, 0.18 on the worst; grease is 0.08–0.15: NUT-CATCH-REAL, computed + handbook]
12. Opening it again (to swap the release block): push the trigger pivot pin out from the left with a Ø2.5 pin punch (it shears the right side's stakes; the left side's stay for good, new ones go beside the old on the right), clean the hole's edge with the Ø3 reamer by hand from the right, clean the old compound off the pin and the holes, and repeat steps 9–10 and test 3.

- **Closer bushings on the carriage (CLOSER-CLEAR-CAD 12-24; not tried yet):** measure the round flange of both with calipers: **Ø5.1 ±0.1 mm**, slot body 5.0 mm long. On the assembled carriage pull the lever slowly back: the latch must catch **before** the rear stop (0.45 mm before on the drawn parts, `simulated`). If it only catches against the stop or not at all, don't shoot: a larger flange catches earlier but starts to press the nut on the midarm.

## 3. Setting the rest stop (the engagement)
- **Set point: rest −1.07°. Never lighter than −1.04°, never past −1.10°**, as the strip below reads it (STRETCH-TIDY 12-25; replaces −1.00° and
  "never lighter than −0.90°" of 12-22: the strings stretch, so the bow latches at 323 N at its lowest, not 331 N).
  **Only with the trimmed trigger halves** (in his CAD since 12-22, §2 step 2). With untrimmed halves −1.07° leaves too little
  over-travel after the shot (0.47°): don't use it.
- **Why:** with every tolerance at its worst end at once, a half-pulled trigger is still pushed back at 323 N, and the pull stays
  above the 10 N minimum (10.5 N). Lighter than −0.95° that build pulls under 10 N, and at −0.80° it opens by itself; the light limit
  leaves 0.03 mm for reading the strip. Past −1.10° the sear roller comes too close to the trigger halves.
- **Set it on the trigger, with a strip.** Mill a strip of scrap and measure its width with the micrometer: aim for **6.34 mm**.
  Dry, sear and nut out, the sear's Ø3 pivot pin pushed back in, the trigger in and held forward on its stop bolt. The strip goes
  between that pin and the top of the release block. Turn both bushes together until the strip is just held without shake:

  | Width of the strip that is just held | 6.33 | **6.34** | 6.35 | 6.36 | 6.40 |
  |---|---|---|---|---|---|
  | Rest | −1.10° (the limit) | **−1.07°** | −1.04° (the limit) | −1.00° (old set point, too light) | −0.90° (old limit, too light) |

  The band is only 0.02 mm of strip, so measure the strip with the micrometer. Any strip from 6.33 to 6.35 will do.

  0.034 mm is 0.1° (`computed` from the CAD, block as saved 12-21). Then sear, nut and pins go back in.
- **Bush marks, to start from.** Both bushes turn down from the rear by the same angle. Measure each bush's offset e with calipers,
  (thickest wall − thinnest wall) / 2, and use the mean of the two; if they differ by more than 0.02, remake the off one.
  mark = asin(rest / (1.585 × e / 0.200)) (`assumed`, hand, TRIG-HW's formula; the CAD needs about 8-12° less turn for the same
  rest, estimate, so the strip decides, not the mark):

  | Offset e (mm) | Set point, rest −1.07° | Lightest, rest −1.04° | **Never past, rest −1.10°** |
  |---|---|---|---|
  | 0.17 | 52.6° down | 50.5° | 54.7° |
  | 0.20 | 42.5° down | 41.0° | 43.9° |
  | 0.23 | 35.9° down | 34.8° | 37.1° |

  Near the set point 0.1° of rest is about 5° of bush (4 to 7°), so the whole band is 2 to 4° of bush. Keep the two bushes parallel.
- **What 0.1° more rest (bushes further down) does:** break +0.10°, hold at latch 0.25° firmer, hold at half travel 0.12° firmer, pull at r 38
  +0.4 to +0.6 N at 323–408 N and +0.7 N at 517 N (`simulated`).
- **What to expect at −1.07°** (`simulated`, trigger spring in; r 38 = 38 mm from the trigger pivot, the lower finger position):

  | | In the bow, 323–408 N | On the bench, 517 N |
  |---|---|---|
  | Hold at latch, nominal / worst of 28 tolerance draws | −6.8° / −5.5° (limit −2°) | −6.9° / −5.6° |
  | Least hold at half travel, nominal / worst draw / all worst | −1.49° / −0.90° / −0.25° (limit 0°) | −2.16° / −1.55° / −0.94° |
  | Break, nominal | 3.7–4.35° | 3.5–3.85° |
  | Break, over the draws | 3.15–4.75° | 3.0–4.2° |
  | Pull at r 38, nominal | 14.5–20.1 N | 21.2–24.6 N |
  | Pull at r 38, lightest draw / all worst | 12.4 / 10.5 N (minimum 10, target 15) | 17.8 / 14.6 N |

  **Pull read in the groove:** a scale hooked at arm a reads 38/a times the r 38 figure. Mid-groove (a = 29.1 mm) that is 1.3 times:
  18.9–26.3 N in the bow, 28–32 N on the bench. One degree is 0.51 mm there.
- **Pull measured under 10 N at r 38 in the bow (under 13 N mid-groove): bushes further down**, never past −1.10°, and measure again. Still under
  10 N at −1.10°: stop and report.
- **Rule on the bench (test 5 at 517 N):**
  - Pull under 20 N mid-groove, or a release in test 6 → bushes further down, **never past −1.10°**, and repeat. Still failing: stop and report.
  - Break over 4° (2.0 mm mid-groove) → **this is safe**: a long-travel build reads 4.2° here, and long travel goes with more hold. If you want
    it shorter, or if the pull is over 45 N, turn the bushes up, **never lighter than −1.04°**, and repeat. Still over 4° at −1.04°: leave it at −1.07°.
  - Break over 4.9° (2.5 mm; the build with every tolerance at its long end, estimate) or under 1.5° (0.8 mm): stop and report.
- Then lock the bushes **in place**, without taking them out (TRIG-STOCK, from the 12-14 review): one drop of thin
  cyanoacrylate (household superglue, liquid, not gel) at each bush's rim joint on the outer plate face; it wicks into
  the 0.01-0.03 gap. Record the angle. Friction alone already holds a set bush: at the 150 N yank the bolt load (about
  333 N per bush) turns a bush with at most 333 × 0.20 = 67 N·mm, and plate friction resists about 0.15 × 333 × 3.0
  = 150 N·mm (μ 0.15 `assumed`, hand); the glue is the backup. To reset later: a sharp twist with pliers on a screwdriver
  in the slot breaks the glue, or acetone.
- **If test 2b fails** (the trigger does not snap back at 323 N, or creeps on to a release): bushes further down, never past −1.10°,
  then test 5, then 2b again. If it still fails, stop and report.

## 4. Bench tests (rig: trigger module clamped, short steel cable in the string groove, ratchet strap through a 100–300 kg crane scale; padding, out of the cable line, eye protection)
**Never cock the bow while it is clamped in a vise or to a bench. Hold it in your hands.** If the lever slips while the bow can't move, the lever's middle arm bends for good (560 to 590 MPa at 2708 N, over the metal's limit). In the hand it doesn't (u 0.75 to 0.79 at 1670 N). Simulated.

**Before every cocking, on the bench or in the bow: nut rolled fully open.** Cocking onto a half-closed nut crushes the string, on any build (NUT-CATCH-REAL).

~~**Start at 100 N, then 300 N, then 517 N.** The release kicks the nut and the sear into their stops; look at both stop pins after each step (see TRIG-HW §7).~~
**Corrected by TRIG-STOPS (12-14): no release under any load on bare stop pins, not even 100 N.** The release
model (docs/handoffs/TRIG-STOPS.md, `simulated`) gives the Ø2 nut-stop pin about 1.1 GPa at a 100 N release when
the pull behaves like the bow, and about 3.0 GPa when it comes from a ratchet strap. A strap stores much more energy
than the bow's string (`assumed` hand calculation). Until soft stops are fitted:
- Tests 0, 4 (hold only), 7a and 10 are allowed. Before any trigger pull that would
  fire, **let the strap off to zero**, then fire.
- Tests 1, 3, 5, 8, 9 and 11 (each opens the latch under load), tests 2, 2b, 6 and 7b (they pull or knock a loaded latch,
  so a fail is a release) [2, 6 and 7b added 12-23, by the reason already given for 2b] and the 100 N and 300 N releases of §2 steps
  7–8 wait for the soft stops. **Soft stops means both** (TRIG-STOPS,
  session 2): the nut's TPU sleeve on its Ø3 dowel at the plate boss, and the sear's StopBlock98A on its HSS flat (§5).
  With only the nut stop fitted, still no loaded release: the sear would land on bare metal at 1.4-1.7 kN at the bow's low load (computed at 331 N, for the old bare pin).
  Both fitted, tests 0b and 0c pass first.
- With soft stops fitted, the rig's stored energy decides the release load. Mark the cable and measure how much the
  whole rig stretches (strap, cable and scale) between 0 and the test load F, with calipers. Release only when
  F x stretch / 2 ≤ 0.25 J (517 N: stretch ≤ 0.97 mm, 323 N: ≤ 1.55 mm, 300 N: ≤ 1.67 mm). In practice that means
  a steel cable with a turnbuckle in place of the ratchet strap for the 517 N releases. Then go 100 → 300 → 517 N, look at both stops
  after each step, and check that **the nut stays open on its stop** after every release (a bouncing nut can swing
  back far enough for the sear spring to close it).

| # | Test | Pass |
|---|---|---|
| 0 | No load, trigger spring out: every part turns freely, side play present. Push the nut closed by hand 20 times. Then hold the trigger back **on its rear stop** and swing the sear open and closed by hand, 10 times | sear clicks in 20/20, **and 20/20 again with the module upside down** (a missing or misplaced sear spring still latches by gravity when upright); nut stays open on its stop after each release; with the trigger on its rear stop the **roller never touches the trigger halves or the block** (drawn 1.66° of room at rest −1.07°, `computed`; a touch means the sear can jam after a shot: report it) [TRIG-TOL-REAL; review 12-22, finding 6] |
| 0b | **Sleeve modulus** (TRIG-STOPS §4b), before fitting either sleeve (sear and nut are printed from the same reel). Print two test sleeves OD 6.5, ID 2.9, 10.0 long with the real ones' settings. Each on a Ø3 dowel between two flat steel bars (vice jaws with a dial gauge across them, or weights on a lever); read the total approach a (mm) after 10 s at 50, 100, 150, 200 N. E_c = 3 F t / (4 L √6.5 (a/2)^1.5), t 1.75, L 10.0 | ~~**sear sleeve: every reading inside 54.3-65 MPa** (SEAR-CAD, Gabriel 12-19: the two-half 7075 sear's tooth stops on this sleeve; its 3D FE passes up to 65 MPa, u 0.99 at 600 N; at 100 N: a 0.42 mm at 54.3, 0.37 mm at 65).~~ **The sear-sleeve window 54.3-65 MPa is replaced (HW-LIST5 12-20): no sear sleeve any more; the sear's 98A block is tested by §5 item 7 (E_c 65-200 MPa).** The rest of this row still holds for the nut sleeve; its sear-sleeve sentences are replaced too. **Nut sleeve: every reading inside 54.3-143.5 MPa** (TRIG-STOPS2, unchanged). A reel reading 65-143.5 may print the nut sleeve only; the sear sleeve then needs a softer reel or print setting that reads 54.3-65 (TRIG-STOPS2's long-life note, strain 0.358 at 408 N on a 54.3 reel, still holds) (at 100 N: a 0.30 mm at 90.7, 0.22 mm at 143.5; TPU 95A as assumed, 60 MPa: 0.39 mm). Use the lowest reading for life and the floor, the highest for the dowel. OD back within 0.05 mm after 1 min. **Any reading under 54.3 MPa (a over 0.42 mm at 100 N): reject the reel for both sleeves, sear and nut.** At 600 N (test 4 fires at it) the sear sleeve would go past its 0.60 maximum strain, so fit neither sleeve and make no loaded release until a harder grade (98A or 64D) measures at least 54.3. ~~54.3-90.7: the sear sleeve is a wear part~~ (superseded by TRIG-STOPS2: both sleeves are long-life from 54.3 up). Over 143.5: fail, the sear dowel goes past its allowable at 408 N (796 MPa at 143.5 against 992 at 25 000 cycles, TRIG-STOPS2 decision 3; on TRIG-STOPS' infinite-life 743 MPa the top would be 122.5). A new reel is a purchase: Gabriel's call |
| 0c | **Replaced in part (HW-LIST5): the spring check is §5 item 8, the stop check §5 item 9; the S1-on-the-rib and snap-back checks stand.** ~~**Sear leg and spring** (design S fitted, no load, trigger spring out): S1 measures 10.0 ± 0.1 mm from its tip to the far side of the coil, and the spring passed §2 step 3 on the 198.6° jig (0.71–0.80 kg at 7.0 mm). At the latch S1 bears on the rib only. The sleeve's notch faces the sear's head (±15°, TRIG-STOPS2); recheck it at every inspection. Open the sear by hand onto its sleeve and hold: the sear's tooth sits in the sleeve, not on its edge~~ Spring and stop fitted (§5 items 8-9), no load: S1 bears on the rib only; open the sear by hand onto the 98A block and hold: the lug's face sits flat on the block | S1 still on the rib's flank below its corner; let go: the sear snaps back to the latch 10/10 |
| 1 | About 100 N, trigger spring out: latch, pull slowly, measure finger travel to the break mid-groove (29 mm from the trigger pivot) | break after **1.1–1.7 mm** at rest −1.07° (nominal 1.45 mm = 2.85°, tolerance draws 2.3–3.3°, `simulated` at 100 N with the spring out); outside: check the rest with §3's strip, then the coupon |
| 2 | **Self-return**: 517 N, trigger spring still out, ease the trigger 0.7 mm at mid-groove (half its creep without the spring) and let go. Then §2 step 8 (spring in, still unbonded) | snaps back to the bolt on its own (if it only stays where it was left: see 2b); with the spring: trigger back on the bolt 20/20, and cocking slowly, the sear clicks in 20/20 (the sear spring beats the trigger's push: TRIG-HW §4.2, TRIG-STOPS §4b) |
| 2b | **Self-return at the bow's load**: as test 2 at **323 N** (the bow's lowest latched load), trigger spring out, 10 times; then with the spring in, 20 times. Spring out: ease the trigger slowly **0.7 mm** mid-groove (half of its 2.85° break). Spring in, after test 5: ease it to **0.55 × the break travel test 5 gave** (about 1.0 mm: half the travel at the bow's load, where the trigger breaks a little later than at test 5's 517 N). Hold 2 s, let go. A fail is a release at 323 N, so run it only with both soft stops fitted and under §4's rig rule | snaps back to the bolt on its own every time, no release. **It stays where it was left, spring out: that is friction.** Clean and grease the trigger's pivot and the roller, repeat. If it still stays but comes back 20/20 with the spring in, the build is good: note it (the spring is a needed part) [review 12-22, finding 4]. It creeps toward release, or stays with the spring in: §3, bushes further down, never past −1.10° |
| 3 | **Marker test** (unbonded at 300 N in §2 step 8, then bonded at 517 N after §2 step 9): wipe the grease off the catch face, the nose dowel, the block face and the roller, marker on the catch face and the block face, latch, load, **let the load off to zero**, open by hand, look. Then **grease again** and release once at the same load [grease: lock 3, 12-18] | even line across the whole width (one end only: re-ream, or bond the pins into their parts under load, TRIG-FIX §4) |
| 4 | **Overload**: 600 N latched for 5 min, then fire | no crack, no dent you can feel; pins roll straight on glass; creep unchanged |
| 5 | **Pull force** at 517 N, 5 readings with a luggage scale mid-groove (29 mm from the trigger pivot). Set the rest stop (§3) on this | **20–45 N** mid-groove (twin 28–32 N at rest −1.07°; 20 N here is 15 N at r 38, and leaves about 10.5 N at r 38 in the bow against the 10 N minimum); break 1.5–4° (0.8–2.0 mm); up to 4.9° (2.5 mm) is safe, see §3's rule |
| 6 | **Knock**, on the bench only: at 517 N, then again at **323 N** (the bow's lowest load, where the string holds the trigger least): 10 firm mallet blows top, bottom, sides, front, back; tap the trigger onto the bolt; drop the padded rig 5 cm | no release, creep unchanged (fails: more rest at §3, never past −1.10°) |
| 7a | **Safety, no load** (test 5 done first; bolt sleeves S1 and S2 measure 3.98–4.00 outside). Rest set, latch closed: push the bolt to Safe 10 times. Then on Safe, press the trigger lightly and measure its travel mid-groove, from rest to where Safe stops it | goes in 10/10 by a thumb push (6–12 N); travel **at least 0.3 mm less than test 5's break travel** on this same build. Expected: Safe stops at 0.76 mm (1.05 mm if the halves were cut to the old pocket), break at 1.75–1.9 mm, `simulated`. Less than 0.3 mm: don't do 7b, don't use the bow; fit a sleeve S2 nearer 4.00, measure again, else report. Safe refuses: bushes further down, never past −1.10°, else report [SAFE-REAL; replaces "moves ≤ 0.5 mm", which a nominal build fails] |
| 7b | **Safety at 517 N**, both soft stops fitted, §4's rig rule: safety on, pull 150 N at the groove; off, fire. Then, uncocked (trigger resting at about 18.6 deg on the roller), try to push the bolt to Safe | holds 150 N, no release, 7a's travel unchanged afterwards (± 0.1 mm); fires when off; the bolt **cannot** go to Safe uncocked |
| 8 | **Endurance**: 50 latch and release cycles at 517 N (cable, never a dry fire), then inspect faces, pins and both stop pins; re-measure creep. **Then the marker test 3 once more, looking at the roller's line on the release block** | the line on the block is even over the roller's 5.4 mm width (still heavier at one end after the 50 cycles: re-seat or re-face the block, then 50 cycles again; ROLLER-TILT); otherwise no change you can see or measure; no cut, flat or crack on the TPU stops (nut sleeve, sear 98A block), no peening on any bare pin |
| 9 | **In the bow, in your hands, after test 11. From here a bolt is on the string whenever the trigger is touched, the bow pointed at the backstop: if the latch lets go, it is a normal shot and not a dry fire** [SAFE-REAL; the old test ran without a bolt]. Nut rolled fully open before cocking. **Self-return (2b) at the real draw**: ease the trigger to 0.55 × test 5's break travel, hold 2 s, let go, 20 times (spring in). Then measure the pull: 5 readings, each one a shot. In all 20 shots, then re-check creep, pull, stop sleeves and pins and the **paint marks on the pin ends**. No mallet or drop test on a cocked bow: test 6 at 323 N covers it | trigger back on the bolt 20/20 and no release in the self-return; pull **at least 13 N mid-groove** (= the 10 N minimum at r 38; twin 18.9–26.3 N at rest −1.07°, `simulated`; under it: §3, bushes further down); creep unchanged; no broken paint mark; sleeves whole (spares on hand: they are safety parts) |
| 10 | **Bolt-hold foot** (in the bow, **not cocked**, bolt removed): press the kitchen scale up under the foot at the bolt's height | about 150 g (1.5 N, BOLT-G); then the heaviest bolt stays put muzzle-down and upside down |

| 11 | **Slow release, once per build** (and after any strip-down), in the bow, in your hands, no bolt on the string, **never letting go of the lever**: grease on the sear's nose dowel and pivot; cock, keep holding the lever so the carriage still has the string; Fire; pull and hold the trigger; ease the lever forward **slowly**, so that the string pushes the nut open. 10 times greased. Then 10 times with the dowel wiped dry, for information, and **grease again** | greased: the nut swings fully open without stopping, **10/10**. It stops halfway: §6's hung-bow rule, clean and grease, repeat the ten; a second stop: don't shoot, report (the way out is a Ø3 roller sleeve on the nose, SEAR-CAD). Dry: a stop is expected on some builds, only write it down [lock 3, Gabriel 12-18; SEAR-CAD Part D items 6–7] |
| 12 | **Bolt speed, first shots** (after test 9; the bow never clamped while you cock; string and cables made and bedded by `docs/strings/BUILD_STRINGS.md`): weigh the 190 gr bolt, chronograph 1–2 m from the muzzle, 20 shots. **Write in the mean of shots 16–20: ______ m/s** | twin **43.8 m/s** best estimate, 41.9–45.4 (`simulated`, less `assumed` losses; limb E 35, cord 222.5 kN). **In the band:** the twin's energy and losses fit together. **Under 41.9:** first check axle to axle (256.0 mm uncocked): wider means the cords have grown, correct them and shoot again; if it is right, the bow loses more than the twin says, or the limbs are softer. **Over 45.4:** cables too short (axles closer than 256) or stiffer limbs. 11 J needs 42.3 m/s at 190 gr. Speed falling from shot to shot: the cords are still bedding |

## 5. Sear stop and sear spring (SEAR-CAD Part D items 7-10, Gabriel 12-19 ~20:55; HW-LIST5 12-20)

The nut sleeve has its own test, 0b in §4 (54.3-143.5 MPa). Labels: the
limits come from SEAR-CAD's simulations (stop law, CalculiX, spring model with assumed data); nothing is measured yet.

| # | Test | Pass |
|---|---|---|
| 7 | **Test 0b for the 98A reel** (P40), before the block is printed. Print **two 10 x 10 x 4 mm coupons** from the reel with the block's settings (same job, 100 % infill, the lines crossing at 90° from layer to layer: lines all one way split along the beads when squeezed). Squeeze the first to **20 %** (0.8 mm) between flat steel bars, **clean and dry** (vice with a dial gauge, or weights on a lever), in a few seconds, and read the force F at once: E_c = (F / 100 mm²) / 0.20 | **E_c 65-200 MPa**, i.e. **F 1 300-4 000 N at 0.8 mm** (hand: E_c × 0.20 × 100 mm²). The §4 crane scale (up to 300 kg, about 2 940 N) covers the low end, and a reading still under 2 940 N at 0.8 mm also proves ≤ 147 MPa. A reel that needs more than 2 940 N: measure the top end on a stronger rig before accepting. **1 300 N** keeps Gabriel's x1.25 at the 600 N case (STOP-98A-CAP, CalculiX: reached at 60 on dry steel; the former line, 40.3 = 806 N, gives only x0.85: that shot would reach the end of the room). **806-1 300 N: keep the reel, do not fit the block, tell the coordinator.** **2 200 N or more** (110 MPa, what a real 98A should read, estimate): the block also squashes under 0.85 of 25 % at every shot; between 1 300 and 2 200 N it works but wears sooner: look at it every 200 shots (item 10). 200 is the lug FE's stiff end (u 0.82 ≤ 0.85). Outside: another 98A reel or print setting, re-measured |
| 7b | **Does it come back?** (STOP-98A-CAP: no maker gives a limit for a printed 98A, so this is the only evidence there will be.) Calliper the second coupon's thickness at its middle. Squeeze it in the vice to **25 %** (1.0 mm), **50 times**, letting go fully each time; calliper after 1 min and the next day. Then **once to 60 %** (2.4 mm, a hard pull on the vice; eye protection) and calliper the next day | after the 50: within **0.1 mm** of new the next day, no split between lines or layers. After the one hard squeeze: **≥ 3.6 mm** thick, no split (printed 95A came back to 93-97 % after 70 %, measured by others). Both limits `assumed`. A split: change the infill, not the reel |
| 7c | **Does it slip?** (STOP-LIP-CAD: without the lip the block stays put mostly by friction, and slides out in a hard shot when there is too little, simulated.) Clean the second coupon and the metal with alcohol, let dry. **On steel:** two offcuts of the HSS flat side by side on a board, the coupon across both. **On aluminium:** a scrap of 7075 with the same finish as the lug's face. Tape about 200 g on the coupon, low and centred, tilt the board slowly and read the angle when it starts to slide. 5 times each, keep the lowest | **17° or more on both** (friction 0.30 = tan 17°). Under 17° on either: **do not fit a block without the lip**; clean again, then tell the coordinator. Rubber usually grips less under a hard push than under 200 g, so a pass here is needed but is no proof for the shot (`assumed`) |
| 8 | **Spring cocking check (kitchen scale)**, the stock spring (P02, accepted on the jig) on pin D, S1 on the sear, nut, trigger and safety bolt out, trigger pivot pin in. How to: below the table | the scale loses **375–400 g** (mean of the two readings) = 40.5–43.1 N·mm of closing torque about the sear pivot, which keeps the cocking balance ≥ 1.5 in every tolerance corner (nominal 1.63; at 39.2 N·mm the worst corner is 1.48; `assumed` spring data) |
| 9 | **Block and backer fit:** the HSS flat 2 x 4 (P42, cut to 14.8 ± 0.1, edges broken; HW-LIST6: replaces the 7075 bar from P41, Gabriel 12-20) slides into both MidPlateV2 slots (4.05 x 2.05) by hand (0.05 mm fit), no rock; the printed block seats on the bar, **both faces clean and dry: no grease or oil on the block, the bar or the lug's face** (the bar is tilted 35° to the lug's face and mostly friction keeps the block from sliding out; greased it pushes back less than half as hard, simulated); marking blue on the lug's face, sear opened by hand onto the block. **Hook (12-23, drawn with no play on the bar and 0.07 mm from the printed spring spacer A):** with spacer A on pin D, look that the block still sits flat on the bar, then push it by hand towards the sear spring | bar in by hand, no rock; block flat on the bar with spacer A fitted (it binds: shave the hook's outer corner, never the landing face); pushed by hand it does not reach the spring's coil (drawn 0.33 mm away); **lip (STOP-LIP-CAD, 2027-01-02: the small ridge over the bar's edge on the sear's side, drawn with 0.01 mm of play):** a 0.1 mm feeler or a strip of paper does not go in between lip and bar, else print again (0.2 mm of play gives back about a tenth of the shot energy held, simulated); block too tight to push on by hand: shave the lip's inner face, never the landing face; sear opened and closed by hand does not touch the lip (drawn 0.36 mm away); **≥ 80 % blue contact over r 6.0-9.75**. The bar is 14.8 ± 0.1 long (15.0 mm room between the two MidPlateV2 faces) |
| 9b | **Accept the block on three readings together**, not on each alone. Write side by side: the coupon force F at 0.8 mm (item 7), the lowest slide angle (7c) and the play between lip and bar (item 9, feelers) | The force that keeps x1.25 in the 600 N shot (simulated, STOP-LIP-CAD): **lip snug (under 0.1 mm), slides at 11° or more: 1 300 N. Play 0.1 to 0.2 mm, 11° or more: 1 350 N. Play 0.1 to 0.2 mm, 8.5 to 11°: 1 450 N; snug at that angle: 1 320 N.** Over 0.2 mm of play, or it slides under 8.5°: do not fit it; clean, or print again with a tighter lip. Friction under a hard push can be lower than at 200 g, so aim well above these |
| 10 | **First 20 shots at 100-300 N** (under §4's rig rule), then look at the stop. **The block is a wear part:** look again every 500 shots, change it at 0.1 mm lost (the sear then opens about 0.7° further) or at the first split | block still seated, not crept outward; block thickness within **0.1 mm** of new after 1 min, no cut where the face meets it; the lug's foot (R1.5) and the nose-arm corner free of marks |

**Item 8, how to press, where, and what passes.**
1. **Where:** on the sear roller, pulled by a thread. Its centre is **11.0 mm** from the sear pivot's centre (check with calipers:
   16.0 over the outside of the Ø3 pivot pin and the Ø7 roller). Pass a thin thread (0.2 mm or less; the gap behind the
   roller is 0.28) round the middle of the roller. The roller turns, so the pull always goes through its centre.
2. **Set the latch position with a strip.** Mill a strip of scrap **9.50 ± 0.05 wide**, at most 6 thick, and stand it between the trigger pivot pin and the roller. The spring
   closes the sear onto it and holds it: the sear is now where it latches.
3. Clamp the module above the kitchen scale, muzzle end down, turned until the sear pivot pin and the roller axle are level with each other.
   The thread then hangs at a right angle to the lever (10° off costs 1.5 %).
4. Stand a full 1 L bottle on the scale, tie the thread to it, set the scale to zero with the thread slack. Raise the module slowly.
   The scale goes negative: that is the pull.
5. Read twice: when the strip **just comes loose**, and, lowering again, when it is **just gripped**. Friction adds to one and takes from the other
   (up to about 40 g each, estimate at μ 0.15): **the mean is the result.** More than 100 g between the two: something rubs, find it first.
6. **Pass: 375–400 g.** Arithmetic: 40.5 / 11.0 / 9.81 = 0.375 kg; 43.1 / 11.0 / 9.81 = 0.399 kg. Under: open S2 a little; over: close it.
   Go gently: **1° of bend is about 73 g**, so the whole band is a third of a degree. Under 375 g with S2 already right: the next stock spring up.

Machining note (SEAR-CAD): the lug foot R1.5 (Ø3 end mill) and the six R1.0 lug fillets (Ø2) as drawn; at the
centre/cheek layer steps a bull-nose cutter ≥ R0.25.

## 6. Handling (from SEAR-CAD Part D item 7, Gabriel 12-18, and NUT-CATCH-REAL)
- **After the click keep your hand on the lever until it stops pushing (about 6 cm at the grip, hand calculation), then swing it home gently.** Letting go right after the click can bend the body (simulated, not tried; `docs/handoffs/LEVER-LAND.md`).
- **Letting the string down:** only on the cocking lever: no bolt, hold the lever, Fire, pull the trigger, ease the lever forward. Never by knocking the nut or pushing it dry.
- **Cocked with a bolt on, and you don't want to shoot** (coordinator 12-24, the safest order we know; **not tried yet**): shoot it into the backstop anyway. Don't take the
  bolt off by hand, and don't pull the lever: the carriage would hit the bolt (it meets it from about 10.4° of lever, `docs/bolt/carriage/HANG.md`).
- **The bow hangs** (trigger pulled, string still back): treat it as loaded. Keep it pointed at the backstop, hands and face out of the string's path. Don't touch
  the nut, and don't knock anything whenever hands are near the string. Then one of the two orders below. After either: clean, grease, and pass test 11 again
  before the next shot.
- **It hangs with no bolt on:** take the string back on the cocking lever until the carriage holds it, then let down on the lever.
- **It hangs with a bolt on** (Gabriel 12-24; **not tried yet**): leave the bolt on and stay off the lever, because the carriage would hit the bolt. It is to go as a normal shot.
  1. Keep it pointed at the backstop and wait 30 s. Pull the trigger again, fully.
  2. Still stuck: rest the bow on a padded support, still pointed at the backstop, nobody beside or in front. Stand behind it. Look, never reach in: is the
     bolt still against the string?
  3. **If the bolt has slid forward, don't tap.** A release would be a dry fire, which can break the bow (`docs/bolt/carriage/HANG.md`). Leave it pointed at the backstop, stay behind it, and stop there.
  4. Bolt against the string: hold the trigger back with a cord, head and hands behind the body, and tap the rear of the body with a soft mallet.
- **Every session:** grease on the sear's nose dowel and pivot.

## 7. Card: is it really latched? (to keep with the bow)
1. **Before:** bolt off, nut rolled fully open, finger off the trigger. Cock.
2. **Lever still held back:** push the safety to Safe. It must go in all the way. If it refuses, the trigger is not home: let down on the lever.
3. **Ease the lever forward a little:** the string must stay on the nut and the lever go slack. If the string follows the lever, take it back and let down.
4. **Lever all the way home, only then a bolt.** It only fits with the lever home (10.4° or less; home is 7.0°, CAD geometry). With a bolt on, leave the lever alone.

[1: NUT-CATCH-REAL. 2: SAFE-NEW F8, Safe cannot go in with the trigger pulled 0.5° or more past the frame zero (about 1.5° from rest). 3: hand reasoning, SAFE-REAL: line 2 checks
the trigger only, line 3 checks that the nut carries the string. The review's third line, pulling the trigger on Safe, stays on the bench (7b).]

## 8. Building the bow half: where a wrong part looks right (FRONT-SAFE, 12-27)
Loads are `simulated`, screw sums are by hand; nothing has been tried yet. Bow at rest, never cocked. String and cables on and off: `docs/strings/BUILD_STRINGS.md` section 8. The string comes off only together with both limb tips.

**Never shoot without a bolt:** the string whips over and around the front and middle of the bow, up to 10 cm above it, the bolt guide can be thrown upward, and the string or a cable may break; keep face and fingers away
from above the bow, from the stowed lever and from the cams. If it happens, replace string and cables, and check the guide, the hold-down arm's screw and the plate edges before the next shot. **A broken cord's ends are not covered by any
simulation:** where they fly is not known, so eye protection at every shot. [DRYFIRE-HITS]

1. **Cams: dot up on both sides, string level with the nut's groove.** A cam put on the other side turned over fits perfectly, but the string then runs about 4 mm too low. No dot in sight = wrong side.
2. **Limb tips: no caps, no screws. Two solid clamps, the cam and the axle go together on the table, before the limbs.**
   - **Axle length.** Measure the depth of both clamps' closed holes. Length = the two depths + 9.2 + 0 to 0.2; aim for the upper half. **With holes of exactly 8.5 that is 26.3 to 26.4. Never under 26.2.** The axle's ends keep the clamps off the cam: there is 0.40 mm, a shot without a bolt uses 0.25 of it at 26.3 and all of it at 26.0 (simulated). Ends rounded R1.
   - **Axle fit:** slides into both holes by hand, 0.025 all round (0.05 on the diameter), never 0.04 (0.08 on the diameter).
   - **Order:** lower clamp, axle into it, cam with its bearing (dot up), string eye down on its post, upper clamp. No washers: the gap on each side of the cam stays empty. Turn the cam: it runs free and touches neither clamp.
   - The axle is held only once both clamps are on the limbs. Until then it can fall out.
   - Slide the tip onto both limbs, to the bottom of the pockets, limbs strapped (string sheet, section 8). Then **two cross pins, 3 x 10, tapped in lightly from the side the axle is on, flush. Four on the bow: count them.** Paint mark across each pin end.
   - A pin that slides in by itself: clean and dry, one drop of retaining compound of medium strength.
   - **After the first shots, take both tips off (string sheet, section 8) and look at the four limb ends in good light:** whitening or a dent about 15 mm from the end, on the face towards the axle; a fine line along the limb 2.5 mm in from either edge; marks on the edges over the last 2 mm. Take a photo and compare next time. **A line along the fibres: stop using that limb.** In a shot the pocket presses the limb to 0.63 of its strength (simulated, strength assumed for ordinary glass strip); poor glass has nothing left over.
   - Paint marks on the four cross pins: look at them at every session. A broken mark means the pin moved: strap the limbs, push it back flush, one drop of retaining compound.
   - **After a shot without a bolt:** both tips off, axles out by hand. A small dent where the axle presses is expected and accepted. A crack, or an axle that sticks: new clamp.
3. **Limb cushions: no screw.** Pull the printed stud through the holder's hole from the inside until its head snaps out, then cut the nose level with the metal (0.85 to 0.9 of head stays in the countersink). If you still have a cushion with a hole: M3 x 8 only, an M3 x 10 presses its steel tip into the limb.
4. **Front limb holders: M3 x 10 countersunk, 10.9 or better,** two per side, 1.5 N·m, threadlocker. Countersinks Ø6.4 at the face. If a head still stands out, file the head; don't cut deeper. **Don't cut these holders before one printed cushion has been pressed and its push read:** the shape is good to about 765 N per cushion (simulated; the cushion's stiffness was never measured).
   **Rear limb holder: M4 x 10 low head (DIN 7984), 10.9 or better, never 8.8,** two per side, 2.4 N·m twice, threadlocker wet the second time. It goes 7.3 into the riser. The rear screw's hole is blind, 8.5 deep: **never an M4 x 12,** it reaches the floor (2.7 mm of holder under the head) and feels tight with the holder loose. Pin flush with the holder's face. Check that no paper goes under the holder.
5. **Cable knob: foot (the smaller disc) down in its pocket, lip up, the same size on both sides.** Upside down it stands 1 mm out of its pocket and still tightens. Measure the lip with calipers before fitting: Ø18.0 is the smallest
   size, Ø20.4 the largest, in steps of 0.4. Write the size on it with a marker.
6. **Knob screw: 10 N·m on the nut, thread dry or with a drop of blue threadlocker, no grease.** Grease lets the same torque clamp about half as hard again (11.4 kN against 7.8, friction assumed). Never undo it with the cable tight: the knob tips out of its pocket and the cam spins.
7. **Limb posts, on pins** (POST-ONE-KIND)
   - **Trial first:** mill one 5.03 hole, 4.6 deep, in 6061 scrap with the real tool and path, and gauge it.
   - **Gauge, right size 5.02 to 5.035.** Pin gauges: 5.02 goes in, 5.04 doesn't. At home: a 5 mm dowel from the pack and thin foil, both measured with a micrometer. Dowel plus foil of 5.02 in all goes in; 5.04 doesn't. Two layers of kitchen foil are about 0.03 (assumed: measure).
     Too big can't be felt and nothing else catches it: from 5.05 the hidden mark at the pin's end gets larger than the one accepted.
   - **Post:** both pin holes and the M5 hole in one set-up. **Riser:** both pin holes in one set-up, milled under size, then reamed 5H7. Lay both parts with their two holes along the same machine axis.
   - **Pins, 4:** cut 13.5 (+0.1 / 0), both ends rounded until the untouched straight side is 12.6 to 12.9 (marker on the last 2 mm shows it). Pushed in so that **4.2 to 4.3 stands out on each side**. **A pin must not slide in the riser by hand;** if it does, stop and report.
   - **Lay each post down by hand before its M5 goes in: flat, no gap all round.** Too tight: open both holes to 5.035. A hair's gap: a pin is too long or off centre. A 4 mm gap: wrong post. **Never pull a post down with the screw.**
   - Try every post on both limbs. Left and right are the same part; upper and lower are not.
   - M5 x 50 12.9: **4.5 N·m, dry or with threadlocker, never oiled.**

## 9. The whole body, start to finish (BODY-PINS 12-28, from the bench walk of 12-27; not tried yet)
**Never cock the bow while it is clamped in a vise or to a bench. Hold it in your hands.** If the lever slips while the bow can't move, the lever's middle arm bends for good (560 to 590 MPa at 2708 N, over the metal's limit). In the hand it doesn't (u 0.75 to 0.79 at 1670 N). Simulated.

The steps follow today's CAD: the lever, magnet, small part and pin changes they count on are in it since 28 December (SMALL-EDITS-CAD, BOW-EDITS-CAD). Parts cut from an older drawing don't fit steps 2, 8, 13 and 14. "Step 2.x" = §2.

| # | Do | With | True at the end |
|---|---|---|---|
| 1 | Clamp all six plates, drill and ream the pin holes together (step 2.1), with two hand clamps at the front. **Upper front hole: 2.5 through all six, front lock and spacers too.** Then M3 in the **right** outer plate, 3.2 in all the others. Countersink the **left** outer plate with the stack screwed together, only until the head is level, **never wider than 6.2** (0.60 mm of metal is left at the plate's edge). If the head still stands out, file the head. The lower front hole is drilled and reamed 3H7 with the other pin holes. Separate, deburr, mark left and right | M3 x 25 countersunk, 2 hand clamps, 2 mm key, 2.5 and 3.2 drills, M3 tap, 90° countersink, reamers | every pin slides through all six by hand |
| 2 | Lever: tap the crank pin (3 x 24) into the **left** arm; screw the two mid arms together, 1 x M3 x 8 (the rear one). Break the edge at the neck 0.2 to 0.3 on both halves. Mid arms, right arm and hand bar stay off | 2.5 key | pin stands square |
| 3 | Trigger unit: release block, its 1 mm pin, halves closed, **no plunger or spring yet** (step 2.2) | M3 x 6, M3 x 4, 2.5 key | block home on its floor |
| 4 | Sear: nut check first (§1 item 4), then roller, needles, axle, nose dowel (step 2.4) | press, grease | roller turns, axle flush both sides |
| 5 | Safety bolt: S0, S1, S2 on the rod with threadlocker, rod **1.0 below** the outer ends of S0 and S3; a 0.8 x 0.8 slot across the outer end of S0 and of S3 | cut-off wheel, calipers | S1, S2 3.98-4.00 outside |
| 6 | Loose module for tests 0b, 0, 0c, 1 and 2: six plates on dry pins, nut, sear, trigger, both stops. Put the steel flat in **before** the second middle plate; the block can go on later, from above | pins by hand | §4's passes |
| 7 | Take apart; plunger and trigger spring into the halves (step 2.8) | 2.5 key | the trigger pushes back |
| 8 | **Now what can never go in later.** From inside, into the inner plates' slots: the thin rear sliders (4.3 x 0), the front 2 x 1 pair, the closer's trimmed pair, held by a spare 3 mm rod or tape until the pins come. **Rear ones: long end (5.53 from the pin) to the front.** Then between the plates: bolt guide, front lock, **the small block magnet across the gap (10 x 3 x 2)** with the round 6 x 2 magnet glued under it (it can't go in or come out later). **Right way round:** let all three magnets snap together, a pen dot on each upper face, then fit every one with its dot up; the third goes in the hand bar | none | guide does not rock (0.05-0.1 play, feeler) |
| 8b | **Tape and spacer width, before step 9** (below the table: "Carriage tape and spacer"). The spacer is cut last, to your own body | calipers, acetone, blade | spacer = measured width - both taped plates - both carriage plates - 0.20 |
| 9 | Each carriage plate on the outside of its inner plate, head through the pocket, closer dowel and bush through the slot; the fitted spacer between the heads. No sheet on the inner plates: they stay bare | M2.5 x 16 12.9, oiled, 0.57 N·m, 2 mm key: **only reachable now** | carriage runs the whole slot by hand |
| 10 | **Steel flat across the two inner slots** | none | does not rock, 0.1 end play |
| 11 | Middle plates, front spacers, outer plates **with their tape inside**. Lower front: a 3 x 24 pin, held like the other body pins (glue and three punch dents per end); out again with a 2.5 punch, new dents after | M3 x 25 countersunk above, from the left, 1.0 N·m, threadlocker, tip filed level; 3 x 24 pin below | carriage still runs free; pushed to one side, a **0.15 feeler goes in** on the other side from the top (front, middle, rear), a 0.30 does not |
| 11b | **Blue test and ink test of the carriage**, once the strings are on (below the table) | marking blue | light marks on the outer faces only |
| 12 | **Sear first, up from below, with its pin** (from above the flat stops it, and once the trigger is in there is no way up); then the trigger up from below with its pin; nut, nut stop with its sleeve; block hooked on the flat from above; pin D through spacer A (right), coil, spacer B (left); hook S2 down and push pin C in. Bushes, stop bolt, rest by §3. Safety in from the left, S3 on from the right to 32.0 overall | screwdriver in the two slots, 1 mm blade | test 0 upright and upside down; Safe 10/10 |
| 13 | Glue under 50 N, paint marks, stake (steps 2.9, 2.10, 2.10b) | Loctite 641, punch | 24 h |
| 14 | Carriage pins from the **left**, head outside, through the outer pads, the carriage plates and, for the rear pin, the mid arm's eye. The outer edge of the left pads' bore broken 0.4 by hand (the head has a 0.3 round under it). The long end of the outer rear pads to the front. E-clip on the right | clips 2.3 and 4 | clip snaps in and turns; pin has 0.1-0.4 end play; latch catches before the rear stop |
| 15 | Check the inner edge of both arms' hinge holes is rounded 0.3 (else countersink lightly and stone). Lever pivot (3 x 31.4) into the body, 3.2 out each side. Hold the lever **20 to 45° open**. Left arm onto the pivot with its crank pin through the mid arm's eye; right arm onto both pins from the right; hand bar last | 2 x M3 x 25, 2.5 key | lever folds and opens; neither pin can be seen |
| 15b | **Can the lever touch the trigger? Check it before any string is on**, and again after any work on the lever, the pads or the trigger. Both rear pads of the carriage in place. Pull the lever **hard** to its stop and hold it there | none | the trigger still moves loosely, with a gap you can see between lever and trigger. **No gap, or a trigger that feels held: stop, no string.** |
| 16 | Hold arm first: screw in dry until the head is 0.2 off the arm, **the arm must swing by its own weight**; screw out, spring in, **threadlocker in the ear's thread, required**, screw back to 0.2. Then bracket, bolt hold arm, Tensioner, strings together with the limb tips (bow half: §8 and the string sheet, section 8). **Not before 15b has passed** | 2 x M4 x 12 csk (2.5), M4 x 30 (3), M3 x 8 csk at the rear and M3 x 6 csk at the front (2), M3 x 10 (2.5) | wings in front of the ends of pins C and D; foot 0.15 above the tang |

**Carriage tape and spacer (CARRIAGE-TAPE-CAD 12-29, sizes from the CAD, not tried yet).** Tape: PTFE-coated glass cloth, 0.25, about 0.295 with its glue, on the inside of the two outer plates only.
1. Degrease the two outer plates, warm them by hand, stick the tape (189 x 34 a side). Cut the two slots out with a blade, about 0.5 back from the slot's wall, so that no pin meets an edge of the tape. Stop 0.5 short of the top and front edges, where the carriage folds over them (advice, not tested).
2. Measure each outer plate **over its tape** (drawn 2.30) and each carriage plate at its full width (drawn 6.10).
3. Bolt the body together without the carriage. Measure across the outer plates near the front spacer and near the rear spacer plate, not in the middle. Keep the smaller reading (drawn 25.00).
4. **Spacer = that width - both taped plates - both carriage plates - 0.20.** Drawn: 25.00 - 4.60 - 12.20 - 0.20 = 8.00. Start a little wide and take it down; both faces flat and parallel.
5. Too tight at step 11: take the difference off the spacer. Too loose (0.30 goes in): new spacer.
6. **Blue test:** blue both faces of both carriage plates, cock 20 times, look. Right: light marks on the outer faces only. Blue gone at the inner top edge: the spacer's screw is loose or the spacer is wrong.
7. **Ink test of the tooth, bow not cocked:** ink the tooth's outer face, and on the right plate the round between its thin and its thick part. Fold and unfold the carriage 10 times, pushed to the left, then 10 times pushed to the right. As drawn (tooth 0.10 thinner since CARRIAGE-TOOTH-CAD 12-29) the tooth keeps 0.25 to the floor of the folding pocket, and 0.12 at its foot round with the carriage pushed hard to that side; the right plate's round keeps 0.16 to the rim of the inner plate at the very end of the fold (notch edge 0.2 further out since POCKET-RIM-CAD 12-29). Ink should stay on. Ink rubbed off: a part is off its drawing. Measure the carriage plate and the pocket's depth (drawn 2.65) before touching anything, and never cut the pocket deeper (the plate is thin there).
8. After 50 cockings look at the tape's top and front edges.

Why 15b: a lever that pushes the trigger can let the full draw go. With a hard pull and everything on the bad side 0.16 mm is left at 120 N and 0.02 at 150 N (simulated, tolerances assumed); with the rear pads missing the lever could still fire the bow. **Never cock with arms or trigger halves cut to the old shapes.**

**Taking apart.**
- **Lever off** (bow uncocked, lever 20 to 45° open): hand bar's two screws out, right arm straight off sideways 5.5 mm (it touches nothing on the way, `simulated`; at 90° open it hits the handle's body, fully home it passes the middle plate with 0.4), a 1.4 punch in
  the arm's small hole pushes the crank pin back. The pivot stays in the body.
- **Carriage pin:** string off the nut and off the carriage; move the carriage about 65 mm back from home for the front pin, 150 for the rear one. Clip off, pin out to the left. Never with the bow cocked.
- **Trigger out for cleaning:** lever off (its hubs cover the stop bolt), stop bolt (2 mm punch, its glue drop gives),  safety (S3 off, rod out to the left), trigger pin (step 2.12), trigger down.
- **Sear stop block:** strings off, Tensioner and bolt hold off, pin D out with the sear spring and its two spacers. Then slide the block **7.3 mm back along the flat** and lift it out up and to the rear
  (`simulated`, rigid). The flat, the sear and every glued pin stay. New block in the same way back, spacers and D, Tensioner; then test 0 upright and upside down and §5 items 9 and 10.

**Mistakes that show late, and what catches them.**

| Mistake | Shows | Guard |
|---|---|---|
| Trigger spring left out (hidden in the halves) | a half-pulled trigger that stays put | uncocked, the trigger pushes back about 0.5 kg mid-groove (hand calculation) |
| Sear spring missing, or its leg off the cheek (spacers A and B swapped) | latches upright, not tilted | test 0 upside down; print spacer A in another colour |
| Rear pads end for end | latch never catches: the carriage stops 2 mm early | long end (5.53 from the pin) to the front; step 14's last check |
| Bushes turned opposite ways, or one creeping inward | uneven rest, dragging trigger | both slots parallel; look at both at each session |
| E-clip not fully in its groove | pin walks | it must turn in the groove with a fingernail; look at both at each session |
| A dent gone or a pin moved | paint mark broken | look at the paint marks, and at pins C and D behind the Tensioner's wings, at each session |
| Uncut M3 x 8 in the trigger halves | rubs the wall | side play 0.25 stays after closing |

## 10. The handle's soft strip (HANDLE-REAR-CAD, 2027-01-01; not tried yet)
One printed piece (P70, `HandleSeal`) that fills the gap between the folding handle and the body. Sizes from the CAD, forces by hand calculation.

1. **Print one strip and try it first:** before the two holes of step 3, and before the grip halves are cut if possible. File: `SDSliderTest/STL/HandleSeal.stl`, in mm. TPU 98A (P40), its flat underside down, supports on, they touch hidden faces only. The walls are 0.33 to 0.5 thick and the thinnest spot is 0.30: look at the slicer's preview for missing walls. Bend every tongue by hand. A wall that tears: stop, the strip needs thicker walls, don't drill.
2. Side woods glued on. Handle open. Lay the strip on from above and press its six snap pegs into the milled pockets, three a side. **The foremost pocket of each side (x -286.0) stays empty:** the strip has no peg there.
3. **Two holes, by hand, from above, drill 2.0, 2.8 deep** (tape on the drill), in the flat metal top of the grip halves just under the strip's front lip: 24.5 in front of the edge where the raised rear part ends (x -283.0), 6.6 from the middle on the left, 7.4 on the right. Use the strip's own pegs to mark them. 1.0 of metal stays round and below each.
4. Press the two pegs under the front lip in (2.1 in 2.0). A small dab of **flexible** glue on each side's wood, none on the metal.
5. Close the handle slowly. Expected push at the hand: about 9 N more than without the strip (hand calculation, could be half or double). The key must still drop fully home, by itself. If it doesn't: a softer or thinner strip, never a lighter lock.
