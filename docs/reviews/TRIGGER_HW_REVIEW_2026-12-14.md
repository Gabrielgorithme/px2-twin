# PX2 trigger and latch hardware: a builder's review (2026-12-14)

Read-only review. Nothing was changed in the repo, the queue, the CAD, the twin or the shopping list. Nothing was bought.

## Summary

1. The latch design itself is sound and I would not touch its geometry. The trouble is in the small parts around it and in the order of the assembly steps.
2. **The pivot pins on the list are the wrong fit.** The design assumed Ø3 h6 pins (the parts turn on them). The list buys ISO 8734 m6 dowels, which are 0.002 to 0.008 mm *over* 3.000. In a reamed H7 bore the sear and the trigger can end up tight on their own pivots. Stock Ø3 x 23.8 needle rollers are the h-fit, harder, already the right length, and come from the shop the roller needles come from.
3. **The nut and sear open stops are still unsized.** TRIG-HW's own estimate says a Ø2 hardened stop pin "would not survive" the release impact (about 1.6 kN, 4.2 GPa). Nothing has closed that since 12-03. A snapped hardened pin inside the latch is the one failure here I would call a safety matter.
4. **The bench sheet bonds every pin before the first test with the trigger spring fitted.** After that, the trigger spring, the release block, the sear spring and the roller are all behind bonded pins. Test everything dry first, and bond with something you can undo.
5. **The two hand-made springs were each checked alone, not together.** With the stock sear spring and a trigger spring at the stiff end of its accepted band, the sear closes against the trigger's push with a ratio of about 1.08 (the design rule was 1.5). The risk is a bow that sometimes doesn't latch on cocking, not a discharge.
6. In the bow the pull will be lighter than on the bench: about 12 to 22 N at the real 331 to 408 N latched load, against 15.6 to 29 N at the 517/600 N design loads. Set the rest stop on the heavy side.
7. Cheap wins: bush OD 6.5 to 6.0 drops a 25.64 € single-use reamer; a 1 mm wider BoltHold gap takes a stock spring instead of a hand-wound one; accept the trigger spring by weighing it, not by counting coils.
8. The queued tasks (SEAR-BUSH, SEAR-7075, TRIG-STOCK, PINS-SIMPLE, SAFE-SOURCE) are the right ones. Comments on each are at the end.

Labels used below: **[docs]** a number read from the project's own documents; **[hand]** my own hand estimate from those numbers; **[guess]** judgement, not calculated; **[web]** seen in a web search result on 12-14, product page not opened, price not read.

## Ranked ideas (value for his effort, best first)

| # | Idea | Parts touched | Saves | Costs or risk | Confidence | Effort |
|---|---|---|---|---|---|---|
| 1 | Pivot pins = stock needle rollers Ø3 x 23.8 (diameter 0/−0.010); nose dowel = needle roller Ø3 x 9.8 | P10 (3 pivots), the sear's P12 | 4 cuts of hardened pins. Sear and trigger turn freely with no fitting. Restores the h6 fit the tilt numbers assumed. Nose reaches the 58 HRC that the 3000 MPa contact limit assumed | About 1 to 2 € each [guess], in the 123roulement order that the roller needles need anyway. Nut play on its pin up by at most 0.012 mm. Pins 0.1 mm shorter per side | Fit arithmetic [docs]; stock [web]; price not read | List edit; pin length in CAD 24 to 23.8 |
| 2 | Size the nut and sear open stops before any full-draw shot (one small study, then a TPU or POM buffer or a moved, bigger stop) | Nut stop pin, sear stop pin, maybe one plate hole | Removes the one known "would not survive" part. Avoids a broken hardened pin loose in the latch | A study task; possibly one hole moved in plates not yet cut | Problem [docs]; that a bigger pin alone doesn't fix it [hand] | One task, small CAD |
| 3 | Reorder the bench sheet: all tests dry (spring-in click test and marker test included), then bond. Bond with a medium-strength, removable compound (Loctite 641) or the blue threadlocker already on the list | C01, bench sheet steps 6-7, tests 0 and 3 | A trigger you can open again. Possibly the 24 h loaded cure. C01 (13.08 €) if the blue one is used | Weaker bond holds the pins axially: must be checked. If the dry marker test shows an uneven line, the loaded cure stays | Sequence [docs]; bond strength needed [hand]; 641 price [web] | Paper only |
| 4 | Accept the trigger spring by force on a scale (1.84 to 3.16 kg at 24.66 mm), tune with a shim under it; and tighten its band when the stock sear spring is used (n ≥ 20, or rest force ≤ 23 N). Bend the sear spring for more preload, never less | P01, P02, S1, S2 | No coil counting, no closing of the cut end, no stretching. Keeps the cocking balance at 1.23 or better | A slightly narrower S1 band. Pull changes by under 1 N | Ratios [hand] from [docs] numbers | Paper only |
| 5 | Eccentric bush OD 6.5 to 6.0 (bore and 0.2 offset unchanged) | 2 bushes, 6 plate holes, T02 | 25.64 € (the Ø6.5 H7 reamer, used for nothing else). Plate walls 2.26 to 2.51 mm | Bush thin wall 1.05 to 0.80 mm (in compression only) | [hand] | Small CAD, rides with TRIG-STOCK |
| 6 | BoltHold: ear moved out 1 mm (gap 3.5 to 4.5) so a stock 3-coil Ø1.0 torsion spring drops in | BoltHoldBracket ear, P03 | No hand-wound 2-coil spring at 0.60 Rm. Force less sensitive to the leg angle (±47 % to ±32 % for a ±5° error). Stress at full lift 0.60 to about 0.52 Rm | Needs a stock spring with OD ≤ 5.5 found on his sources (not read). Small CAD on a bent sheet part | Sensitivity [hand]; stock [guess] | Small CAD, rides with PINS-SIMPLE |
| 7 | Move pin C about 1.9 mm on its arc round pin D, so the stock 180° sear spring goes in with its legs only cut, not re-bent | Pin C hole in 6 plates, S2 | One hand-bend of 1.2 mm spring wire whose error (±3° = ±24 N·mm on 34.6) decides whether the bow latches | Pin C's wall in OutPlateV2 is already 1.98 mm, and the trigger tower passes 2.20 from it: may not fit | Angle [hand]; fit not checked [guess] | Small CAD if it fits |
| 8 | Fallback for the roller: the DIN 179 bush running plain on a stock dowel, no needles | Roller, needles, axle, sear fork | 9 needles, the Ø2 axle, the needle-length problem, the fiddliest assembly step | Heavier trigger: about 24 to 31 N in the bow, 35 to 46 N and 3.9 to 5.0° creep at the 600 N judged case. Breaks the 2-4° creep rule above journal friction 0.07. His call | Pull vs friction [docs]; journal friction [guess] | Only if SEAR-BUSH's needle layout disappoints |
| 9 | Safety bolt as an M3 x 35 partly threaded 12.9 screw carrying two Ø4 sleeves with a gap (the gap is the neck); the Ø0.8 wire detent stays | Safety bolt, P25 | The turned, hardened, grooved bolt. Everything is stock or cut tube | Soft sleeves bed in at a 150 N yank; neck stress about 560 MPa on a Ø2.9 shank | [hand], for SAFE-SOURCE to check | Inside SAFE-SOURCE |
| 10 | Noted only (he decided otherwise on 12-11): an off-centre trigger split lets the roller run on one half, with no block, pocket or Ø1 dowel | Trigger halves, block, dowel | 2 parts, 1 pocket with R0.6 corners, 2 blind Ø1 holes | Loses the swappable block | [guess] | Medium CAD |

## 1. What will be fiddly or easy to get wrong at the bench

- **Nine loose Ø1 needles in a Ø4 bore.** Stick them in with grease round a 5 mm long Ø2 slave pin (an offcut of the P11 stock), slide the roller into the fork, then push the real axle through so it drives the slave pin out. Do it over a tray.
- **The sear spring.** It goes on pin D before pin D goes in, with one leg under pin C and one under the sear lobe, while the nut, sear and trigger hang between the plates. Use slave pins (Ø2.9 and Ø1.9 drill shanks) to hold the stack, then chase them out with the real pins one at a time.
- **Drilling and reaming through both plate stacks in one pass.** That is 25 mm with an air gap in the middle. A 2.9 drill wanders over 8.6 diameters, a 1.9 drill more. A Ø3 machine reamer is about 61 mm long: with a 25 mm stack under it, check the Z daylight of the Genmitsu 3030 before planning on it [guess]. Fallback: drill each stack, clamp, and hand-ream with the tap wrench (T05), using the first stack as the guide.
- **The trigger spring (S1).** Cut from a 300 mm spring, close and grind the ends, count coils, compute, maybe stretch. Closing a hard-drawn end coil needs heat, which softens it. Don't close it: grind the cut end flat on the diamond plate and weigh the spring (idea 4). The channel guides it.
- **The two trigger halves** are lined up only by the pivot bore and M3 screws in clearance holes. At the block, 19 mm from the pivot, that leaves them free to sit 0.1 mm apart [hand]. Tighten the screws with the release block pushed home on its floor and end wall in both halves, and the stop pin through both slots: the block is the key.
- **Locking the eccentric bushes after setting.** The sheet says "then lock with threadlocker". With the blue grade that means pulling the bushes out and losing the setting. Use a wicking grade (Loctite 290) or a drop of thin CA on the rim, applied in place.
- **The block's Ø1 dowel** is drawn 9.30 −0.05/0 in a 9.39 to 9.50 cavity. That is tighter than garage work on a hardened pin. With music wire (PINS-SIMPLE I2), ask for 9.2 ±0.1: it carries no load [docs].
- **The sear lock pin is Ø1.5** and the reamer set (T01) starts at 2. If he makes the sear himself (SEAR-7075), drill 1.5 and bond the pin, or add a 1.5 reamer to the tools list.
- **Retaining compound near parts that must turn.** A drop on the pin ends wicks along the pin. If it reaches a sear or trigger bore with a few microns of clearance, it cures there [guess]. Grease those bores first and apply the compound from outside, at the plate faces.

## 2. Details of the ideas

### Idea 1: needle rollers as pivot pins

- TRIG-HW and CAD-D4 draw "Ø3 h6 x 24" pins in H7 plate bores, with the parts turning on them, 0 to 0.016 mm clearance [docs].
- The list buys DIN 6325 / ISO 8734 **m6**: 3.002 to 3.008. A reamed H7 bore is 3.000 to 3.010. So the sear and trigger bores sit between 0.008 tight and 0.008 loose on their pivots [docs, arithmetic]. HW-BUY noticed this for the sliding safety bolt ("m6 in an H7 hole is a transition fit") but not for the rotating parts.
- The frozen nut is fine either way: its bore is 3.02 ±0.01.
- A needle roller (ISO 3096) is 3.000 +0/−0.010 [web], 58 HRC or more, ground, and sold in 23.8 and 9.8 lengths. 123bearing lists a loose "NRA-3X23.80" and 123roulement an "NRB-3X23.80-INA" [web]. The Ø1 needles from that shop were 1.09 € each [docs]; I didn't read the Ø3 price.
- The pins sit at |y| ≤ 12.0 in a ±12.5 stack, so 23.8 fits with no cut.
- The sear nose dowel (P12) is ISO 8734, 550 to 650 HV, which is about 52 to 58 HRC. The 3000 MPa limit it is checked against (2883 MPa at 600 N) was derived for 58 HRC or more [docs]. A Ø3 x 9.8 needle roller closes that gap. At the real 375 N load the contact is far lower anyway (about 1580 MPa aligned [hand]).
- If he keeps the m6 dowels: before anything else, check that the sear and the trigger each spin freely on their own pin. If not, open those two bores to about 3.02, like the nut's.

### Idea 2: the open stops

- TRIG-HW §7 [docs]: the nut reaches its stop with 0.09 to 0.21 J at 600 N. A hard Ø2 stop pin would see about 1.6 kN and 4.2 GPa. "It would not survive." Absorbing 0.1 J needs about 116 mm³ of elastomer and no such volume is free at the stop positions. The audit left it open. The bench plan is to start at 100 N and look at the pins.
- A bigger pin alone doesn't solve it: the same energy into a Ø3 pin gives about 2.8 GPa, a Ø4 pin about 2.1 GPa (stress falls only as 1/d) [hand]. At the real 375 N load the Ø2 pin still sees about 2.6 GPa [hand].
- The nut-stop hole also has the thinnest wall in the area (1.80 mm, flagged).
- What I'd ask for: one small task that picks a stop with some give. He already prints TPU cushions and cuts POM spacers. The nut-stop angle has room: the sear rides the nut's rim unchanged from 25 to 60° [docs], so the stop can move.
- Until then: no full-draw release, and never a hardened pin as the fuse. A tough pin that bends is better than one that snaps.

### Idea 3: test dry, then bond, and bond removably

- Bench sheet §2: step 6 fits the trigger spring, step 7 bonds every pin with a 24 h cure under a 50 N strap. Test 0 "with the spring in" and the marker test (test 3) come after the bond [docs].
- So the first time he learns whether the sear clicks in against the trigger spring, or whether the contact line is even, the pins are already set in Loctite 648. That grade needs heat to release, and heat is bad for 7075-T6.
- Gabriel kept the release block separate "so I can swap it out if needed" (12-11). The swap needs the trigger out, so it needs the trigger pivot pin out.
- The compound doesn't carry the latch load. Metal does [docs]. It only stops the pin turning and walking. The largest friction torque on a pin is about 0.3 N·m (sear pin, 1311 N, friction 0.15); even 3 MPa of bond gives about 0.5 N·m [hand].
- Loctite 641 is the medium-strength grade made for fits that must come apart: 10 ml at about 10.60 to 14.20 € at EU resellers, and 123bearing sells it too [web]. The blue threadlocker already on the list (C02, 6.95 €) may be enough [guess].
- The loaded cure exists to hold pin tilt under 1.3 mrad for the 600 N nose contact. With pins that fit their holes closely it may not be needed. The marker test, done dry before bonding, tells him. If the line is uneven, do the loaded cure as written.

### Idea 4: the two springs together

- TRIG-HW §4.2 [docs]: while cocking, the trigger spring pushes the sear open with 0.35 x the trigger torque. The rule was "sear closing ≥ 1.5 x that push". As designed: 101.7 against 67.0 N·mm, ratio 1.52.
- S2 (stock sear spring, 12.5 % softer) gives about 92 N·mm, ratio 1.38 [docs]. HW-BUY judged it against "> 1", not against 1.5.
- S1 accepts a trigger spring from n 17.5 to 25.9 active coils. The push at 15.1° of trigger is 0.3475 x 4306/n N·mm [hand, from the list's 68.1/n rate]:

| S1 coils n | Trigger torque at 15.1° (N·mm) | Push on the sear (N·mm) | Ratio with S2 (92) | Ratio with the designed spring (101.7) |
|---|---|---|---|---|
| 25.9 | 166 | 58 | 1.59 | 1.76 |
| 22.4 (assumed pitch) | 192 | 67 | 1.38 | 1.52 |
| 20 | 215 | 75 | 1.23 | 1.36 |
| 17.5 | 246 | 86 | **1.08** | 1.19 |

- Friction isn't in these numbers. A hand-bent leg that is 3° short takes another 24 N·mm off the sear spring.
- So: when the stock sear spring is used, accept S1 only from n 20 up (rest force ≤ 23.3 N). Bend the sear spring's leg for 40 to 45 N·mm at latch instead of 34.6: the latch rows were the same to 0.02 mm with 15, 21.1 and 28.1 N·mm [docs], so more is harmless [guess on wire stress, to check].
- Weighing beats counting. The 68.1/n rate assumes wire of exactly 0.70 and OD 4.00. A wire at 0.68 or 0.72 moves it by 11 %, and the OD by another 9 % [hand]. Stand the spring in a Ø4.3 hole in a scrap block on a kitchen scale, press it to 24.66 mm with the spindle nose, and read it: accept 1.84 to 3.16 kg (18 to 31 N), and no more than 3.82 kg at 21.87 mm.
- A 1 mm shim under the spring (a dowel offcut) adds about 3 N of spring force, which is under 1 N of pull [hand].

### Idea 5: bush OD 6.0

- T02 is a Ø6.5 H7 reamer at 25.64 €, "can't be skipped", used only for the eccentric-bush holes. The H7 set (T01, nine reamers from 2 to 10) already has 6 and 7.
- OD 6.0: the bush's thin side goes from 1.05 to 0.80 mm. It only sits squeezed between the pin and the plate, at about 12 MPa in a 150 N yank [hand]. The plate walls to the trigger-pivot and lever-dowel holes grow from 2.26 to 2.51 mm.
- OD 7.0 would also drop the reamer, but the plate walls fall to 2.01 mm.
- The adjustment range (±1.585°) depends only on the 0.20 offset, which stays.

### Idea 6: BoltHold spring

- S3 is two coils hand-wound from Ø1.0 music wire, at 0.60 Rm at full lift, with the free angle "set for 66 N·mm" by hand [docs].
- At 6.24 N·mm per degree, a 5° error in the leg angle is ±31 N·mm on 66. The foot force (1.5 N nominal) then runs from about 0.8 to 2.2 N [hand]. At the low end a heavy bolt slides out muzzle-down.
- Stock torsion springs come with 3 coils, which are 4.0 mm long in a 3.5 mm gap. HW-BUY dropped the wider gap as "more CAD, no benefit". The benefit is a bought spring. The bracket is a bent sheet part he makes anyway, and PINS-SIMPLE is already editing that pivot.
- Weigh the foot whatever spring is used: 150 g on a kitchen scale.

### Idea 8: the plain roller, honestly

- SEAR-BEARING rejected a plain bush "on feel" against a 30 N window. The lock's window is 15 to 45 N, and Gabriel said on 12-03 that a pull that ends up too high is not a problem.
- Against 45 N it still fails, but on creep and only above a journal friction of about 0.07: at roller friction 0.033 the 600 N case gives 35.1 N and 3.88° (passes); at 0.05 it gives 39.6 N and 4.32°; at 0.075, 46.2 N and 4.99° [docs].
- Greased hardened steel on hardened steel is 0.08 to 0.15 [guess], so it lands in the failing part of that range at the judged loads. In the bow (375 N) the same rows scale to about 24 to 31 N [hand].
- It trades a rule he hasn't relaxed (creep 2-4°) for the removal of the fiddliest sub-assembly. Friction also varies from shot to shot, so the break would be less repeatable. Not my first choice. Worth knowing it exists if the needle layout gets ugly.

## 3. Reliability, safety and tolerances

- **Stops:** idea 2. The top item.
- **Pull in the bow.** The rest stop is set on the bench at 517 N (test 5). The spring's share of the pull is about 4.7 to 6.1 N and the rest scales with string force [hand, from TRIG-HW's 32 N·mm row]. At 331 to 408 N that gives about 12 to 22 N. The light end is under the 15 N floor the rules protect. He said heavy is fine, so set it for 20 N or more at the bench load and repeat the knock test (test 6) in the bow.
- **Drop safety without the safety on** rests on the knock test alone. No calculation covers it. That is acceptable for a prototype with a manual safety, and it is another reason to set the pull heavy.
- **Every wearing part sits behind bonded pins** (idea 3).
- **Axial retention of every pin is the bond only.** The pins end 0.5 mm below the plate faces and nothing covers them except the lever plates in places. A pin that walks 5 mm drops a pivot. If the bond is weakened (idea 3), look at the pin ends after the first 20 shots. A dab of paint across pin and plate shows any movement.
- **Tolerances he can hold.** The model's "D12" band wants pivot holes within ±0.02 mm and the block face within ±0.01 as drawn. On a Genmitsu, ±0.03 to ±0.05 is more realistic [guess]. The eccentric rest stop is what absorbs that (1° of rest moves the break 1.00° and the pull 5.7 to 8 N [docs]). Keep it. It is the most valuable adjustment in the design.
- **The roller on a 7075 block** is fine by the docs (716 MPa at the real load, under the 840 MPa no-dent limit). I have nothing to add.
- **Failure directions are mostly the safe ones.** A broken sear spring means no latch on cocking. A broken trigger spring leaves a trigger that still returns under load (test 2), but about 5 N lighter. The safety blocks the trigger, not the sear, which is right.

## 4. Over- and under-engineered

Over, for a hobby build:
- The 15 to 30 N pull window, held with 0.2 % margins over 436 runs, when the lock's window is 15 to 45 N and "too high is not a problem".
- Hardened m6 dowels in reamed H7 holes for spring pins C and D, which carry about 5 to 15 N. A drilled Ø2.0 hole and the Ø2 stock at its bought length would do.
- The 24 h loaded cure as a fixed step instead of a remedy for a failed marker test.
- Accepting a spring by a coil-count table instead of weighing it.

Under:
- The nut and sear open stops (unsized since 12-03).
- The pivot pin fit (m6 bought, h6 designed).
- The two springs never checked as a pair after the substitutions.
- No way back into the trigger once the pins are bonded.
- The sear plates in 4140 are still a made-to-order part, against the 12-14 rule. SEAR-7075 is the right question.

## 5. Comments on the queued tasks

- **SEAR-BUSH:** agree. Two thoughts.
  - The centre plate's fork has 0.9 mm walls and a 5.2 slot that no stock needle length suits. Letting the two 1.75 cheeks be the fork (7.0 between them) takes a bush cut roughly to about 6 mm, 1 x 5.8 needles as bought, and M2 washers on the axle as side keepers. Contact on the block gets longer, so the pressure drops to about 780 MPa at 600 N [hand].
  - The cost is axle bending: about 695 MPa at 600 N on a Ø2 axle spanning the cheeks, against 435 today [hand, simply supported, conservative]. That needs a proper check.
- **SEAR-7075:** I expect a yes. The sear's own rows are 94 to 170 MPa [docs] against 250 bearing and 503 yield. Ask it to look also at the spring leg rubbing on the lobe and the stop pin peening the lobe (both affect non-critical angles), and at the Ø1.5 hole (no reamer in the set).
- **TRIG-STOCK:** agree. Add the bush OD change (idea 5) and the in-place locking of the bushes.
- **PINS-SIMPLE:** agree. Add the 9.2 ±0.1 wire length and, if wanted, the BoltHold gap (idea 6).
- **SAFE-SOURCE:** agree. Idea 9 is one more candidate. Keep the wire detent: bending one leg of Ø0.8 wire is easy garage work, and a ball plunger would need a hole drilled in the edge of a plate.

## Sources for the [web] items (search results, 2026-12-14)

- Needle rollers 3 x 23.8: https://www.123bearing.co.uk/accessories/balls-needles/needles and https://www.123roulement.com/accessoire/bille-aiguille/aiguille?page=2 (product pages returned 403 to an automated read)
- Loctite 641 10 ml: https://www.klium.be/en/loctite-641-glue-for-cylindrical-mounting-10-ml-bottle-267442-156174 , https://www.silmid.com/fr/adhesives/Retaining-Compounds/loctite-641-10ml-bottle/ , https://www.123bearing.com/accessory-adhesive-641-10ML-LOCTITE

## Files read

`run2/DESIGN_LOCK.md`; `run2/QUEUE.json` and `run2/specs/` (SEAR-BUSH, SAFE-SOURCE, TRIG-STOCK, PINS-SIMPLE, SEAR-7075); `docs/procurement/` (SHOPPING_LIST.md, shopping_list.csv, TOOLS_LIST.md); `docs/handoffs/` (SEAR-BEARING, HW-SIMPLIFY, HW-BUY, TRIG-HW, TRIG-CHK1, TRIG-CHK2, TRIG-NOBLOCK, TRIG-MFG, SAFE-NEW, CAD-SAFE, CAD-D2, CAD-D4, CAD-D5, CAD-E); `docs/established/` for the same tasks; `docs/trigger_hw/bench_sheet.md`; `docs/sear_bearing/feel_table.json`.
