# PX2 Prototype 2: hardware shopping list (HW-BUY 2026-12-14, second pass HW-BUY2 2026-12-14, AliExpress check HW-BUY3 2026-12-14, trigger review check TRIG-REVIEW-CHK 2026-12-14, safety bolt SAFE-SOURCE 2026-12-14, build-readiness paper items BOW-PAPER 2026-12-14, cam bearings HW-LIST4 2026-12-15, elastomer stops STOPS-CAD 2026-12-15, pins and pivots PINS-SIMPLE 2026-12-15, sear roller SEAR-BUSH 2026-12-16, trigger stop bolt TRIG-STOCK 2026-12-16, sear stop and sear spring HW-LIST5 2026-12-20, HSS backer flat and Koyo cam bearing HW-LIST6 2026-12-20)

Research only. Nothing was bought, put in a cart or signed into. Same rows as `shopping_list.csv`, which also has the
full spec, the requirement from the sims, the search term and, for every line, `in_totals` and `second_pass_change`.
The screws are in `screws_from_kits.csv`. The Excel copy is built from these CSVs by `make_xlsx.py`, which checks every
price in the workbook against the CSVs.

Prices are VAT-inclusive (TTC) and were read again on 2026-12-14 on the product pages of amazon.fr and
schraubenluchs.de, rendered in a headless Chrome. No account was used. Every Amazon.fr line in the totals has free
delivery. Two prices are the listing's default variant, not the one to pick (marked "variant"): check them in the
basket.

Not on this list (machined by Gabriel or in the quote pack): the D2 nut (already ordered), sear (two 7075-T6
halves, milled), release block (7075, milled), eccentric bushes, every aluminium part, the iglidur W300 sliders, limbs,
strings, TPU cushions, the limb-clamp spacers (now black POM from your scrap, P31). Parts you already have are listed
under "Already on hand" (no cost).

## What changed with the small edits (SMALL-EDITS-CAD, 12-28)

All in the CAD since 12-28. Nothing ordered.
- **New P53: two magnets 6 x 2 mm, N52, nickel.** They hold the cocking lever folded: one in the hand bar, one on a strip between the inner plates.
  [Known grade N45](https://www.supermagnete.fr/eng/disc-magnets-neodymium/disc-magnet-6mm-2mm_S-06-02-N) does it too, 15 % weaker. Price not read, so not in the totals. Two-part epoxy if none at home.
- **The strip (P54) is from your scrap:** plain steel 2 mm, 9 x 4.8, not stainless.
- **P13, the lever's crank pin, is 24 long instead of 27**, cut from the same P14 stock.
- **Out:** the hold arm's M2 x 4 set screw (F02, K02) and its 2 x 10 pin (P18), the sear roller's two M2 washers (K21; the sear itself now guides the roller), the old steel sear plates (P35; the sear is two milled 7075 halves).
- **M3 x 8 socket heads: 3 instead of 6.** One new, the hold arm's stop, in the bracket's tongue. Four fewer: the limb cushions now have a printed stud and no screw.

## What the new folding handle needs (HANDLE-GRIP and HANDLE-CAD-ASM, 12-27)

Nothing ordered. The handle is in the CAD since 12-27, but its grip halves are being redrawn for easier milling: **hold the plate, the walnut and the M5 screws until then.**
- **New P44: HandleMiddle must be 7075-T6, not 6061-T6.** Its new tongue is the hook the handle locks on: 362 MPa in a knock (simulated, u 0.79 in 7075), 6061 yields at 276.
  20 mm plate, a piece about 75 x 45. Price not read, so not in the totals.
- **New P46 and P47: 7075-T6 plate 20 mm for the other handle parts, and solid walnut.** No French price found in a search; not sourced.
- **New P48, P49, P50: hardened dowels** 8 x 18 (2), 8 x 28 (2), 4 x 16 (1) at [visseriefixations.fr](https://www.visseriefixations.fr/goupilles/goupille-cylindrique-rectifiee-m6/acier-din-6325.html):
  0.59, 0.52 and 0.15 € each, VAT included (seen 12-27; check stock and shipping, the page contradicts itself on the 8 x 18).
- **New P51: dowel 6 x 20 with an M4 thread inside** (DIN 7979 D). **New P52: two small springs.** No offer found for the pin; the springs are not chosen yet.
- **M4 x 30: 3 instead of 6** (F05, K13). The three M6 x 16 of the old handle now hold the bow piece (F07, K18). Small screws: F08, K24 to K29.
- **Changed 12-28 (HANDLE-MILL-PLAN): the pin screws of the links.** All with a flat end, in black 45H steel, not stainless. M2.5 x 3 (4) and M2.5 x 5 (2) for the long links, M3 x 3 (2) and M3 x 4 (1) for the short one.
  The M2.5 ones are rarely in kits: buy 10 of each for spares, price to look up. The two long pins (P49) become 8 x 30 with an M5 thread in one end (ISO 8735), price to look up.

## What changed for the cable knobs (MOUNT-TAKEUP, 12-26)

The stronger cable mount in the CAD takes a thicker screw, and since Gabriel's "Yes, round hole" (12-26) the knob sits in a plain hole. Nothing ordered.
- **K17 is now a stock shoulder screw, Ø10 x 12 with M8 thread, 12.9**, 2 needed, instead of the M6 x 20 countersunk. Seen at
  [RS France](https://fr.rs-online.com/web/p/vis-epaulees/1247267), 38.11 € for 10 (search result read 12-26, page not opened, shipping not read), so not in the totals.
- **New K23: M8 nut and large washer Ø24 x 2, ISO 7093-1, 200 HV**, 2 of each. The ordinary 200 HV holds in a dry fire, so the 300 HV first asked for is not needed
  (at most 0.2 % strain at one edge, no dent; simulated, HOLDER-PINHOLE 12-27). [TDI](https://www.tdi.fr/product/rondelle-plate-serie-large-l-iso-7093-8mm-acier-200-hv-zingue-ecotri-1): 0.334 € each by 10, VAT included, in stock (read 12-27, repacking and shipping not read).
- The M6 x 20 countersunk screws and their two nuts and washers are no longer needed.

## What changed for the rear limb holders (HOLDER-CAD, 12-26)

Gabriel 12-26: "Yes, the pin". Nothing ordered.
- **P43: hardened dowel Ø10 m6 x 16, cut to 12, 2 needed** (HOLDER-PINHOLE), one per rear limb holder instead of its middle M4 x 8. The 10 x 12 is only sold by 100;
  the 10 x 16 is 0.62 € each at [visseriefixations.fr](https://www.visseriefixations.fr/goupilles/goupille-cylindrique-rectifiee-m6.html) (seen 12-27, shipping not read). Buy 4. Cut wet, square the cut end, break its edge 0.3 mm:
  **maker's end in the riser, cut end outside, 0.5 mm out of the holder.** Length ±0.1 is enough.
- **P45: 7075-T6 plate, 12 mm, 100 x 100, one piece for both rear limb holders** (Gabriel 12-27: "Yes, 7075 for the two holders"; they were 6061). Price not read: a
  [B&T Metall listing](https://www.amazon.fr/dp/B00S9NP0PA) shows a 12 mm option in search results, its page refused to open. Skip if you have 7075-T6 of 12 mm or more.
- **M4 x 8: 8 instead of 10.** The 4 of the rear holders (K22) must be **12.9, with threadlocker**.
- Holes: Ø9.8 milled through holder and riser together, then the Ø10 H7 reamer of the T01 set.

## What changed for the cam axle (AXLE-BEND, 12-23)

Gabriel 12-23: "Ok if it can reasonably be bought". It can. Nothing ordered.
- **P17 is now one hard punch, Ø6.00 h6 x 100 in ASP23, No. 63814, 22.55 €** at [Scholz Mechanik](https://shop.scholz-mechanik.de/en/Cutting-punch-DIN-9861-D-SM-1009/10285) (Germany, sells to
  private buyers, 5 days; price with VAT read 12-23, shipping not shown). One punch gives both axles and a spare.
- **Why:** a dry fire bends the axle at 1700 MPa (simulated). The needle roller may stay bent (u 0.84 to 1.21); this steel uses 0.54.
- **Length 26.1 ± 0.1, not 25.** The axle's ends are what keep the limb clamps off the cam, and the clamps' bores went from 8.0 to 8.5 deep on 12-23. With a 25 axle
  the clamps rest on the cam at full draw and press on it at every shot (simulated). With 26.1 they stay 0.25 mm clear at the shot, 0.10 in a dry fire.
- **How to cut it:** cut from the plain (tip) end: three pieces of about 26.7 with a 0.8-1 mm cut-off wheel, wet and in short touches so the steel doesn't heat, then square each to 26.1 +-0.1 on a diamond plate (aim long: a long one can be ground again) and round both ends R1, which leaves a flat about Ø4. About 83 of the 100 mm is used; the last 17 mm with the head is scrap (the head is only 45-55 HRC and flares over its last 2.2 mm). Don't touch the ground Ø6: the needles roll on it.
- **Fallback, P17F:** a needle roller **6 x 25.8** (order D), no cutting. Not the 6 x 25: too short. Check it for a bend after a dry fire.
- New order G, 22.55 € + shipping. Counted total 187.24 → **209.79 €**. The bearing P30 doesn't change.

## What changed for the sear backer bar and the cam bearing (HW-LIST6, 12-20)

Gabriel 12-20 ~09:05: "Steel bar + new slot (Recommended)" (`run2/lock/7_order_and_later.md`) and "Re-shape + Koyo
(Recommended)" (`run2/lock/2_build.md`). Pages read on 2026-12-20 in a headless Chrome, no account, nothing in a cart,
no quote sent.
- **New P42: HSS flat 2 x 4 x 200 mm, 1 strip, Amazon.fr [B0H2GGGVBK](https://www.amazon.fr/dp/B0H2GGGVBK) (variant
  2x4x200mm), 19.26 €**, free delivery shown. The price is from the Amazon.fr search card: the product page showed
  Amazon's robot check, so check the 2x4x200mm variant in the basket. Fallback with its page read:
  [B0H29HLHPZ](https://www.amazon.fr/dp/B0H29HLHPZ) (VARNOK, 2x4x200mm 1pc, 29.61 €). It makes the sear backer bar
  (SEAR-BACKER): cut 14.8 ± 0.1 mm with an abrasive disc, edges broken on a stone. One strip gives about 12 bars.
  **Grade and hardness are not stated** on the Amazon.fr 2 x 4 listings ("acier rapide HSS", "haute dureté"). The
  AliExpress listing of the same family claims HRC 66-69, and one of its buyers reports 60 measured. SEAR-MARGIN assumed
  about 62 HRC.
- **P41 (7075-T6 plate) not needed:** it was only the stock for the BackerBar7075, now the HSS flat. No other part on the
  list uses it. The row is kept and marked; it is out of the totals (−18.00 €).
- **P30 cam bearing: the Koyo (JTEKT) HK0608 is the bearing to buy, 2**, C0 1.95 kN: **u 0.93** at the 190 gr shot
  (axle 1814 N at limb E 37, DRYFIRE-REJUDGE, simulated load / catalogue rating; 0.886 was the softer limb's 1728.6 N). Only source on his list: 123roulement (France), ref
  HK0608-JTEKT, **quote only**. The page was read on 12-20: C0 1.95 kN, Cr 2.34 kN, no price, no stock shown. Ask for
  the quote with order D. Amazon.fr and AliExpress have no Koyo HK0608, only unbranded HK lots, which are not taken.
- **The 4 SKF HK 0608 already bought are no longer spares (DRYFIRE-GAINS, 12-23):** u 1.05 at the 190 gr shot, over their static
  rating (C0 1.73 kN). Don't fit them. For spares, ask for 4 Koyo in the same quote instead of 2.
- Order B: 92.96 → **94.22 €** (−18.00 P41, +19.26 P42). Counted total 185.98 → **187.24 €**. Order D stays "needed,
  not counted": the Koyo price is a quote, and the SKF 40.96 € is already spent.

## What changed for the sear stop and the sear spring (HW-LIST5, 12-20)

Gabriel 12-19 ~20:55, "Yes, apply all (Recommended)" to SEAR-CAD's edits (`docs/handoffs/SEAR-CAD.md`, session 21;
`run2/lock/7_order_and_later.md`). The CAD already has them; this list follows. Prices read on the product pages on
2026-12-20 in a headless Chrome, no account.
- **P02 sear spring: now the stock 1.4 mm wire / OD 7 / 3 turns / 180° spring**, Amazon.fr listing B0CZYLVJ4M, variant
  "1.4x7mm 3 Laps (180 Degrees)" (child page B0CZY5CYMH), 10 per bag, **28.58 €** (was B0CM937H4G, the 1.2 mm spring
  bent to 45-55 N·mm, 17.66 €). Legs as drawn: S1 cut to 9.4, S2 to 7.0 from the coil axis, S2 opened about 7° to a
  free included angle near 187°. New kitchen-scale acceptance below ("P02 acceptance"): **0.72-0.76 kg at 9.4 mm on a
  192.4° jig**; the old S2 acceptance and substitution S2 are marked replaced.
- **P07 (Ø1.2 music wire) not needed:** it was the fallback to wind the 1.2 mm spring; the spring is 1.4 mm now.
- **P33: the SearStopSleeve (TPU 95A) is replaced by the printed StopBlock98A** in Flexfill TPU 98A, on a 7075 backer
  bar. The **NutStopSleeve stays as it is** (TPU 95A, its 54.3-143.5 MPa window).
- **New P40: Flexfill TPU 98A filament**, 1.75 mm, 500 g, at filament2print.com (Spain): **26.26 €** + shipping not
  read (new order F). Not on Amazon.fr or AliExpress (searched 12-20); 3DJake.fr sold out.
- **New P41: 7075-T6 plate 3 x 100 x 100, 2 pieces**, Amazon.fr B0D5CCXY71, **18.00 €**, for the 2.5 mm BackerBar7075
  (no 2.5 mm plate on Amazon.fr: face the 3 mm plate to 2.5).
- **P14: one 3 x 24 dowel fewer** (the sear stop's StopDowel3x24 left the stop). Pack and price unchanged.
- **P34 spacers:** the 1.4 mm coil is 5.6 long (was 4.8), so the two spacers together are 0.8 shorter: **A 4.975,
  B 0.425** (Gabriel 12-20, SEAR-BACKER).
- Order B: 64.04 → **92.96 €** (+28.58 − 17.66 + 18.00). New order F: 26.26 € + shipping. Counted total 130.80 →
  **185.98 €**.
- Bench sheet (`docs/trigger_hw/bench_sheet.md`): Part D items 7-10 added; the sear-sleeve items and its 54.3-65 MPa
  window marked replaced.

## What changed for the trigger stop bolt (TRIG-STOCK, 12-16)

The trigger's rest and overtravel stop bolt was a turned, hardened Ø4 pin with a Ø2.6 neck that no one sells. It is now a
plain Ø4 stock pin, and both trigger halves stop on it (`docs/handoffs/TRIG-STOCK.md`). Applied in the CAD.
- **New P37: dowel Ø4 x 24 ISO 8734** (hardened, m6), used as bought, in order C (price not read, not in the totals).
  **Free fallback:** the shank of a Ø4 HSS drill cut to 24 ± 0.1 (one cut, garage work).
- **P04 (Ø0.5 music wire, 21.99 €) removed:** the trigger detent wire is gone. The bolt is held by one drop of
  Loctite 641 (C01) at its +y bush, with the lever plates over both ends as a backup.
- **P24 (Ø2.8 HSS drills, 6.29 €) removed:** the plunger is a Ø3 x 6.5 piece cut from the P14 3 x 40 stock (P14 now
  gives 13 of its 500 pieces). The trigger halves' channel is widened to 3.1 for it, and to 4.3 for the S1 spring.
- **Eccentric bushes Ø6.0 instead of Ø6.5:** the plate holes are reamed with the Ø6 reamer of the T01 set, so the
  Ø6.5 reamer (T02, 25.64 €) leaves the tools list. The bushes are locked in place after setting with a drop of thin
  household superglue (not the blue threadlocker, which would mean pulling them out).
- Order B: 92.32 → **64.04 €** (−21.99 − 6.29). Tools: 158.19 → **132.55 €** (−25.64).

## What changed for the sear roller (SEAR-BUSH, 12-16)

The sear roller is no longer a part you make: it is a stock hardened drill bush (`docs/handoffs/SEAR-BUSH.md`). Applied
in the CAD (SEAR-BUSH session 2, 12-16).
- **New P36: DIN 179 A 4 x 7 x 8 drill bush** (case-hardened, ground), 2 (1 spare), from norelem.fr (order E, price
  not read). **One garage cut** (S9): cut to 6.0 ± 0.1 with a cut-off wheel, square the face on a diamond plate, break
  the edges. Its end faces are not rolling surfaces.
- **P23 needles: Ø1 x 5.8 as bought** (NRA-1X5.80, order D), no more grinding to 4.8. The old S9 grinding step is gone.
- **P22 axle: 2 x 10.3** cut from the P11 Ø2 stock (was 2 x 7). The two sear cheeks now carry it, 7.0 apart.
- **Two M2 flat washers** (K21, from your kits) on the axle, one each side of the bush.
- The old roller (Ø6 x 5.0 on 9 x Ø1 x 4.8 needles) is gone from the design.

## What changed for the pins and pivots (PINS-SIMPLE, 12-15)

Checked in the CAD and applied to it (`docs/handoffs/PINS-SIMPLE.md`):
- **P20 (Ø1 dowel pack) removed.** The release-block pin is a 9.2 ±0.1 piece of the Ø1.0 music wire you already buy
  (P06). It carries no load. Pick a straight piece: calipers across it, jaws flat on it, must read ≤ 1.05.
- **P19 (Ø2 rod) and F03 (e-clip kit) removed.** The BoltHold arm turns on an **M2 x 10 socket screw** from your kit
  (K20), threaded into the bracket ear (tapped M2) with threadlocker. The arm hole stays Ø2.0 H7 reamed (T01), so the arm rocks at most ±0.041 rad on the crests.
- **Pin C (P11) is used at its bought length, 25:** flush with both outer plates, no 1 mm grind.
- **Eccentric bushes:** made to fit on assembly (note under "Assembly notes"); nothing to buy.
- **Sear plates:** from your own steel plate (P35, no cost).
- Order B: 119.49 → **92.32 €** (−7.99 − 7.40 − 11.78).

## What changed for the elastomer stops (STOPS-CAD, 12-15)

TRIG-STOPS' nut stop (design F) and sear stop (design S as reworked in TRIG-STOPS2) are now in the CAD
(`docs/handoffs/STOPS-CAD.md`). No new purchase, no price change:
- **Three more Ø3 x 24 hardened dowels cut from the P14 3 x 40 stock** (nut stop, sear stop, sear-spring pin D):
  P14 uses 12 of its 500 pieces instead of 9.
- **P11 Ø2 stock now only gives one 2 x 24** (trigger stop pin C) instead of four; the pack stays (P18, P22).
- **P02 sear spring: new acceptance jig.** Pin D is Ø3 now, so the coil is checked on a Ø3 rod at 198.6° included and
  must read 0.71-0.80 kg (was 197.2° on a Ø2 rod, 0.66-0.80 kg). See "S2 acceptance".
- **New printed parts P33 (TPU 95A stop sleeves) and P34 (PETG spring spacers)**, from your own filament: see
  "Printed parts" below. Not in the totals.

## What changed for the cams (HW-LIST4, 12-15)

Nothing from this run is machined yet: the HK0608s in your old prototypes stay there, so the new cams need new ones.
- **P30 cam bearing HK0608 is now a purchase, in order D:** you asked for Koyo (JTEKT) HK0608 (C0 1.95 kN, +18 % over
  INA, same 6 x 10 x 8). **No Koyo can be bought from your sources** (12-15): Amazon.fr could not be read and no Koyo
  HK0608 shows in search results; AliExpress has no Koyo HK0608, only unbranded HK-series lots (fakes likely, not
  taken); 123roulement lists the JTEKT part on quote only; no European shop with stock found. **Fallback bought: SKF
  HK 0608, 4 (2 + 2 spares), 10.24 € each = 40.96 €** at 123roulement (seen 12-14, 15 in stock). SKF rates it C0 1.73
  kN (+5 % over INA). **Ask 123roulement for a quote on HK0608-JTEKT in the same order**: if it comes at a fair price,
  take the Koyo instead (a bearing dealer, so genuine: high confidence).
- (Replaced 12-23 by the ASP23 punch, AXLE-BEND; now the fallback P17F.) **P17 cam axle is now the NRB 6 x 25 needle roller** (your 12-14 correction), in order D with P10 and P27, 4 (2 + 2
  spares), price not read. It must not be longer than about 25.1 (the axle end sits 0.1 mm from the clamp's blind-bore
  floor): don't take a 6 x 25.8. (Out of date: the bores are 0.5 deeper since 12-23, see AXLE-BEND above.) The 6 x 26 dowel pack is out of order C: **77.25 → 66.76 €**.
- Without the Ø6 pack, the AliExpress Starflash basket for order C (3 x 40 + 5 x 50) would be 63.66 €, 3.10 € under
  order C, if the store charges one shipping. Order C is kept: its
  20.00 € shipping is itself assumed, so the gap is inside the uncertainty.

## What changed for the safety bolt (SAFE-SOURCE, 12-14)

The safety bolt is now made from stock parts (`docs/handoffs/SAFE-SOURCE.md`): an M2.5 threaded rod carrying four
sleeves cut from Ø4 x 1 cold-drawn steel tube, tapped M2.5. Same outer shape as before, same Ø0.8 wire detent.
- **P25 (silver steel Ø4) removed.**
- **P05 (Ø0.8 wire) back in order B** (7.55 €): order B 111.94 → **119.49 €**.
- **New P28 (tube Ø4 x 1 E235+C) and P29 (M2.5 rod DIN 976-1):** prices not read, so they are not in the totals (see
  "Safety bolt stock" below). Measure the tube: S1 and S2 must be 3.98-4.00 outside.

## What changed after the trigger hardware review (TRIG-REVIEW-CHK, 12-14)

Checked against the documents and the latch twin (`docs/handoffs/TRIG-REVIEW-CHK.md`):
- **Pivot pins (P10) and sear nose dowel (P27) are now stock needle rollers** Ø3 x 23.8 and Ø3 x 9.8 from 123roulement
  (order D). The m6 dowels are 0.002-0.008 over 3.000, so the sear and the trigger could bind on their own pivots in
  reamed H7 bores; the needle rollers are the h-fit and the 58 HRC the design assumed. The nose needle needs an R7 nose
  hole on the sear drawing (follow-up); until then the nose stays an m6 dowel.
- **Retaining compound C01: Loctite 641 (removable) instead of 648**, moved to order D. The pins come out with a pin
  punch, so the release block can be swapped.
- **Springs accepted on a kitchen scale** (S1, S2). The old S1 band (n 17.5-25.9) with the stock sear spring let the
  cocking balance fall to 1.07 against TRIG-HW's 1.5 rule (a bow that may not latch on cocking).
- Order B: 125.02 → **111.94 €** (648 out). **Order D is now needed** (needle rollers and 641 for the trigger), but its
  prices are not in the totals: 123roulement refuses automated reads, so nothing there was read.

## What changed (second pass, Gabriel 12-14)

"No Amazon.de; one dowel length if it's cheaper; screws only listed; sear roller and safety bolt fixed in design;
make my life easier and save me money."

| Order | First pass (HW-BUY) | Second pass |
|---|---|---|
| B Amazon.fr | 279.42 € | **125.02 €** (free delivery on every line) |
| B2 Amazon.de | 15.78 € | **gone**: P16 moved to order C |
| C Schraubenluchs.de | 79.93 € | **77.25 €** (57.25 € items + 20.00 € shipping, assumed) |
| D 123roulement.com | 18.57 € | **out of the totals**: sear needles, being redesigned (SEAR-BEARING) |
| **All orders** | **393.70 €** | **202.27 €** (−191.43 €, −49 %); 2 orders instead of 4 |

Where the 191.43 € went:

| Change | Saving € |
|---|---|
| Screws come from your kits: the M3-M6 kit and the M2.5, M3, M4, M5 and M6 packs are out (F01, F04-F07: 9.09 + 34.46 + 36.30 + 11.98 + 6.42) | 98.25 |
| The M2 cone-point set screw (F02) moves to the "maybe" list | 8.92 |
| Sear roller needles (order D) and the safety's Ø0.8 detent wire (P05) are out of the totals until SEAR-BEARING / SAFE-SOURCE finish | 18.57 + 7.55 |
| Ø3 dowels: one 3 x 40 stock (35.82) instead of 3x24, 3x28, 3x40 and the Amazon 3x10 (the 3x40 costs 0.30 more at the French 20 % VAT) | 21.11 |
| Ø2 dowels: one 2 x 25 pack instead of 2x25 + 2x11 | 7.40 |
| No Amazon.de: P16 5 x 36 from Schraubenluchs (order C pays its shipping anyway), 15.78 → 10.94 | 4.84 |
| E-clips: BGS 8039 DIN 6799 kit 1.5-22, delivered free (11.78), instead of the SIO kit at 11.50 + 13.30 shipping | 13.02 |
| Loctite 648 5 ml (13.08) instead of 638 10 ml (21.90): same job for m6 pins in reamed H7 holes (S10) | 8.82 |
| Generic medium threadlocker 20 g (6.95) instead of Loctite 243 5 ml (9.99) (S11) | 3.04 |
| Price re-read: P17 6 x 26 10.40 → 10.49 | −0.09 |
| **Total** | **191.43** |

Looked at and kept as they are (second pass; P04 and P24 were removed later by TRIG-STOCK): P04 Ø0.5 wire (the cheaper coils cost more delivered: 5.20 + 15.00, or stainless 302
at 6.37 + 10.93 with about 6 % less force); P02 sear spring; P19 Ø2 rod; P24 drill (skip it if your drill set already
has a spare 2.8). Rejected: QUARKZMAN bearing-steel 3 x 40 pins at 10.59 / 50 (58-62 HRC but ±0.02 on the diameter,
not m6 / ISO 8734, so not for the press-fit pivots). Order C stays: no ISO 8734 Ø3 longer than 10, Ø5 or Ø6 is
sold on Amazon.fr (the 1.4034 family offers Ø3 only in 6, 7 and 10). AliExpress was priced line by line (HW-BUY3): the
cheapest basket that states hardness and m6 is 91.05 €, against 77.25 € (see "AliExpress checked first" under order C).

## Totals

| Order | Shop | What | Total TTC incl. shipping |
|---|---|---|---|
| B | Amazon.fr, one basket (several sellers) | springs, wire, Ø1.5 and Ø2 dowels, threadlocker, HSS flat for the backer bar | **94.22 €** (free delivery on every line; HW-LIST6: P41 out, P42 HSS flat in; PINS-SIMPLE: P19, P20, F03 out; TRIG-STOCK: P04, P24 out; HW-LIST5: P02 the 1.4 mm spring, P41 added); + 8.99 € optional (H01; P07 not needed since HW-LIST5) |
| C | Schraubenluchs.de (Germany) | hardened DIN 6325 / ISO 8734 dowel stock: 3 x 40 (every Ø3 dowel and the trigger plunger), 5 x 36; the Ø4 x 24 stop bolt (P37, price not read, not counted) | **66.76 €** (46.76 € items + 20.00 € shipping, assumed: the France rate is not published) |
| D | 123roulement.com (France) | cam bearings Koyo (JTEKT) HK0608 (P30, 2, or 4 with spares, quote ref HK0608-JTEKT; the 4 SKF HK 0608 already bought are not to be fitted, P30S), needle rollers Ø3 x 23.8 (P10, 6), Ø3 x 9.8 (P27, 4) and Ø1 x 5.8 (P23, 12), Loctite 641 10 ml (C01) | **needed, not counted**: Koyo cam bearings on quote (no price shown, 12-20; the SKF 40.96 € is already spent), the other prices not read (the shop refuses automated reads); 641 about 14.20 € elsewhere, Ø1 needles there were 1.09 € each (P23 13.08 €); shipping 5.49 € assumed |
| F | filament2print.com (Spain) | Flexfill TPU 98A filament for the sear stop block (P40) | **26.26 €** + shipping not read (free from 99 €) |
| G | Scholz Mechanik (Germany) | cam axles: one ASP23 punch Ø6.00 x 100, No. 63814 (P17, AXLE-BEND) | **22.55 €** + shipping not shown |
| E | norelem.fr (France) | sear roller: DIN 179 A 4 x 7 x 8 drill bush (P36, 2) | **needed, not counted**: price not read (the DIN 179 page shows from 3.49 €) |
| not read | safety bolt stock | tube Ø4 x 1 E235+C (P28, shop to pick) and M2.5 threaded rod, 8.8 only (P29, eBay lead) | prices not read, not counted |
| out | your screw kits | every screw, nut and washer (table "Screws from your kits") | not counted; "maybe" screws 87.23 € if your kits lack them |

All orders: 94.22 + 66.76 + 26.26 + 22.55 = **209.79 €** (shipping on C assumed, on F and G not read; was 187.24 € before AXLE-BEND, 185.98 € before HW-LIST6, 130.80 € before HW-LIST5), plus order D (the Koyo cam bearings on quote), order E (the sear roller bush P36, not read) and the safety bolt stock P28, P29 (not read).

Tools (separate list, `TOOLS_LIST.md`): 132.55 € for all seven, 54.09 € for the two that can't be skipped (T02, the Ø6.5 reamer, out: TRIG-STOCK).

## Substitutions (flagged: Gabriel sees them before anything changes; nothing is applied to the CAD, the twin or a test)

| # | Part | Change | Function check (numbers) | CAD change it needs |
|---|---|---|---|---|
| S1 | P01 trigger return spring | De 4.0 long spring (spring steel) cut to a free length of about 31.5 (cut end ground flat), instead of a De 3.8 spring that isn't sold (Amazon.fr and AliExpress searched again 2026-12-14). **Accepted by force on a kitchen scale** (TRIG-REVIEW-CHK; replaces HW-BUY's count of n 17.5-25.9): 1.90-2.00 kg at L 24.66 and ≤ 2.68 kg at L 22.76 (procedure below the substitution table) | 18.6-19.6 N at L 24.66 (134-142 N·mm at rest): pull floor 15.04 N at 517 N μ 0.05 (twin, with the sear spring at 55 N·mm); the heavy end 19.6 N keeps the held trigger self-closing at the real 331 N latched load, μ 0.30 (twin −0.05° to −0.27° at 143.7 N·mm; the old 20.5 N end gave +0.01°, self-opening, audit round 1); ≤ 26.3 N at L 22.76: cocking balance ≥ 1.50 with the sear spring at 45 N·mm (TRIG-HW §4.2 rule); accepted pieces have n about 23.7-25.0, τ ≤ 0.39 Rm at L 21.87; solid ≤ 18.9 < 21.87 | Trigger halves: spring section of the channel 3.9 → 4.3 wide, 1.95 → 2.15 deep per half; walls 1.0 |
| S2 | P02 sear spring | **Replaced (HW-LIST5 12-20): P02 is the stock 1.4 x OD 7 x 3-turn spring, no substitution; see "P02 acceptance".** Was: ~~Stock 1.2 mm, 3-coil, 180° spring, OD 6 (Di 3.6 instead of 3.0), legs cut and re-bent **for 45-55 N·mm at latch** (TRIG-REVIEW-CHK; was 34.6), checked on a kitchen scale (S2 acceptance below) | rate −12.5 % (8.09 N·mm/°); with S1 accepted by force the cocking balance is ≥ 1.50 (TRIG-HW rule; at 34.6 N·mm it fell to 1.07 with a stiff S1, HW-BUY had judged 1.38 against "> 1"); wire ≤ 1066 MPa = 0.49 Rm; latch rows move ≤ 0.06 N (twin); safety tooth clearance 1.06 → 0.76~~ | SearSpring model only |
| S3 | P03 bolt-hold spring | 2 coils hand-wound from Ø1.0 music wire instead of 3 coils | 3 coils are 4.0 long, the gap is 3.5; 2 coils: 66 N·mm on the stop, 108.8 at full lift, σ 1328 MPa = 0.60 Rm, lift push 3.1 → 3.7 N | BoltHoldSpring model only |
| S4 | every dowel | one stock length per diameter, each dowel cut to size from its own stock piece (second pass): Ø2 from 2 x 25, Ø3 from 3 x 40 (P14 33 is 7 mm off), Ø5 from 5 x 36, Ø1.5 from 1.5 x 16 (Ø1 from the P06 wire, PINS-SIMPLE). Abrasive cut-off wheel, face squared on a diamond plate, edge broken | strength unchanged: same diameter and the same hardened ground surface; only the end is cut | none |
| S5 | ~~P19 BoltHold pivot~~ | ~~soft Ø2 rod with a filed e-clip groove instead of a hardened dowel~~ **superseded by PINS-SIMPLE (12-15): an M2 x 10 socket screw (K20) tapped into the ear** | carries under 4 N; M2 thread in 2.5 mm 5052 strips at about 1070 N (assumed) | BoltHoldBracket ear hole Ø1.6 tapped M2, BoltHoldArm hole Ø2.0 H7 reamed, as before (done) |
| S6 | ~~F02 / K02 BoltHold stop screw~~ **gone since SMALL-EDITS-CAD (12-28): a plain M3 x 8 (K05) in the bracket's tongue is the stop** | stainless cone-point M2x4 instead of 45H steel | it only sets the foot height against a dowel, under 4 N, locked with 243 | none |
| S7 | F04 / K03-K08 M3 screws (from your kits) | M3x4 and M3x6 (one each) cut from kit M3x8; M3x25 cut from M3x30; M3x8 countersunk: 12.9 since 12-27, was 10.9 or any | the axle caps now have a load (FRONT-SAFE): in a dry fire an M3x8 bends even in 12.9 (1.14 times its yield; 10.9: 1.34; simulated joint) and its real 2.05 mm of thread is at its limit. **Replacement worked out: 8 x M4 x 10 socket head 12.9 (K28), 0.79**; waits for Gabriel's yes, their heads stand 4 mm out | none |
| S9 | P36 sear roller (SEAR-BUSH; replaces the old S9, the needle grinding) | A stock DIN 179 A 4 x 7 x 8 drill bush cut to 6.0 ± 0.1: hold it in a vice with a wet rag, cut it with a thin (0.8-1 mm) cut-off wheel about 6.1 from one end, square the cut face on a diamond plate until the calipers read 5.9-6.1 over the whole face, break both outer edges (about 0.3). The OD and the bore are not touched. The P23 needles (Ø1 x 5.8) are used as bought | Garage work as DESIGN_LOCK's hobby-hardware rule allows (cut-off wheel, diamond plate, ±0.1, one part). Uncut, the 8.0 bush is wider than the 7.0 release block: its contact would end on the block's edges and the trigger halves would need a relief (SEAR-BUSH layout L1). Cut to 6.0 it sits between the sear cheeks (7.0 apart) with an M2 washer each side, end play 0.15-0.65, and loads the block like today's roller | the sear's cheeks carry the axle, the centre plate's fork goes, lobe trim extended (SEAR-BUSH) |
| S8 | P11, P18, P20, P21, P22 dowels | 1.4034 stainless, hardened and ground, ISO 8734 (type C, 460-560 HV) instead of steel type A | ISO 8734 type C is about Rm 1500-1800 MPa, above the 1300 MPa the lock and TWIN-12 use (3x27 crank pin 581 MPa = 0.45 of 1300). Second pass: P12 and P15 are now hardened steel DIN 6325, cut from the P14 stock | none |
| S10 | C01 retaining compound | **Loctite 641** (10 ml, medium strength, removable) instead of 648 / 638 (TRIG-REVIEW-CHK) | the bond carries no load (metal does, DESIGN_LOCK 3); it stops pins turning and walking: 641 derated to 2.4 MPa gives about 0.27 N·m and 180 N per pin against 0.30 N·m of friction at 600 N (a pin that turns only wears its hole) and grams of axial load. 648/638 need about 250 °C to release, bad for 7075-T6, and would lock the release block in | none |
| S11 | C02 threadlocker | generic medium (blue) threadlocker, INBUS 20 g, instead of Loctite 243 | same class as 243; it locks the hold arm's stop screw, the eccentric bushes and the CableKnob M6 screws, now M8 at 10 N·m, thread dry or with a drop of it (MOUNT-TAKEUP; was M6) | none |

**S1 acceptance (P01, do this before fitting the spring): by force, on a kitchen scale (TRIG-REVIEW-CHK).**
Counting coils does not fix the force: the 68.1/n rate assumes wire of exactly 0.70 and OD 4.00, and 0.02 mm of wire
moves it by 11 %. Weigh it instead:

1. Cut a piece a little long and grind the cut end flat on the diamond plate (don't close it: closing a hard-drawn coil
   needs heat, which softens it). Grind to a free length of about 31.5.
2. Stand it in a Ø4.3 hole in a scrap block on the kitchen scale (tare the block) and press it down with the drill-press
   or mill spindle nose. Read the scale at **L 24.66** (trigger at rest) and at **L 22.76** (trigger at 15.1°).
3. Accept if it reads **1.90-2.00 kg at 24.66** (18.6-19.6 N) **and at most 2.68 kg at 22.76** (26.3 N).
   - The band is only 1 N wide, about 0.3 mm of spring length: work in 0.1-0.2 mm steps.
   - Too light: a 0.2 mm shim under the spring (a washer of shim stock) adds about 0.6 N.
   - Too heavy: grind the free length 0.1-0.2 mm shorter and weigh again.
   - Never squeeze it solid.

Why these numbers (`docs/trig_review_chk/`): the light end keeps the pull floor ≥ 15 N at 517 N, μ 0.05 (twin
15.04 N at 134 N·mm with the sear spring at 55 N·mm; 14.98 N at 132). The heavy end keeps the cocking balance ≥ 1.5 with
the sear spring at its 45 N·mm low end (the trigger spring pushes the sear open while cocking, TRIG-HW §4.2), and keeps
the held trigger from self-opening at the bow's real 331 N latched load, μ 0.30 (rule R6; twin worst −0.05° at 143.7
N·mm, +0.01° at the old 151 N·mm end; margin within the twin's ±0.15° resolution, so bench test 2b checks it). Accepted
pieces have n about 23.7-25.0, wire stress ≤ 0.39 Rm at full overtravel.

**P02 acceptance (the stock 1.4 mm sear spring; HW-LIST5 12-20, replaces the S2 acceptance below).** Numbers from
SEAR-CAD session 18 (`docs/sear_cad/spring_s18.json`: assumed spring data, rate 12.85 N·mm/°, simulated geometry);
the kg band is a hand conversion of its latch band.
1. Cut leg S1 to **9.4 ± 0.1 mm** from the coil axis (calipers: tip to the far side of the coil 12.9 ± 0.1) and leg S2
   to **7.0** (tip to the far side 10.5), as SEAR-CAD drew them.
2. Open S2 about 7° with pliers at the coil exit, against a printed **187° free-angle** template (the stock legs are at
   180°; the spring needs about 5° of preload at its installed 192.4°).
3. Slide the coil on a **Ø3 rod** in a block with a stop for S2 at an included angle of **192.4°** (print it 1:1 with
   long reference lines: one degree is 0.14 kg on the scale), and press S1 down to it with the kitchen scale at
   **9.4 mm** from the axis. It must read **0.72-0.76 kg** (65.9-70.1 N·mm = latch closing 40.5-43.1 N·mm: the cocking
   balance is then ≥ 1.5 in every tolerance corner, SEAR-CAD). Low: open S2 a little more; high: close it. Never bend
   for less than 0.72.
4. In the crossbow, bench sheet Part D item 8 checks it again on pin D at the latch.

**Replaced (HW-LIST5 12-20), kept for the record:** ~~**S2 acceptance (P02, the sear spring; updated for the Ø3 pin D, TRIG-STOPS session 6 / STOPS-CAD 12-15).** Bend leg
S1 radial at the coil exit and cut its tip to 7.0 ± 0.1 mm from the coil axis (calipers: tip to the far side of the
coil 10.0 ± 0.1). Bend S2 against a printed 192.5° free-angle template. Then slide the coil on a **Ø3 rod** in a block
with a stop for leg S2 at an included angle of **198.6°** (print the angle on paper), and press leg S1 down to it with the
kitchen scale at 7.0 mm from the axis. It must read **0.71-0.80 kg** (48.7-54.9 N·mm). More is better than less up to
0.80; never bend for less. Don't use the old 197.2° jig on a Ø2 rod: fitted to the new sear, a spring accepted there
carries 56.6-66.2 N·mm.~~

## Order B: Amazon.fr (one basket, several sellers)

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price TTC |
|---|---|---|---|---|---|---|---|
| P01 | Trigger return spring | Compression spring down the trigger blade; it pushes the plunger onto the bolt so the trigger springs back forward after the shot. | d 0.7 x OD 4.0 x 300 mm spring steel, cut to about L0 31.5, end ground flat, accepted on a kitchen scale: 1.90-2.00 kg at L 24.66 and ≤ 2.68 kg at L 22.76 (S1) | 1 / 2 long springs | [B0DGQBSWB2](https://www.amazon.fr/dp/B0DGQBSWB2) | 2 x 300 mm | 9.08 |
| P02 | Sear spring (stock 1.4 x OD 7 x 3 turns, HW-LIST5) | Torsion spring on pin D; it pushes the sear back under the nut when cocking and holds it at latch. | 1.4 mm wire, OD 7, 3 turns, 180° legs; S1 cut to 9.4, S2 to 7.0, S2 opened to about 187° free; 0.72-0.76 kg at 9.4 mm on the 192.4° Ø3 jig (P02 acceptance) | 1 / 10 | [B0CZY5CYMH](https://www.amazon.fr/dp/B0CZY5CYMH) (listing B0CZYLVJ4M, variant 1.4x7mm 3 Laps 180°) | 10 | 28.58 |
| P03 | Bolt-hold spring | Turns the bolt-hold arm down so its foot holds the bolt seated before the shot. | wound from P06, 2 coils on a Ø3 rod (S3) | 1 / from P06 | see P06 | - | - |
| P06 | Music wire Ø1.0 | Wire for the bolt-hold spring, and the release-block pin (replaces P20, PINS-SIMPLE). | Chapuis FIP10, 1.0 mm; pin: cut 9.2 ±0.1, ends squared on the diamond plate, straight (calipers across ≤ 1.05) | 1 / 1 | [B00AKA9I44](https://www.amazon.fr/dp/B00AKA9I44) | 12.3 m | 8.00 |
| P05 | Music wire Ø0.8 | Safety detent wire: its straight leg clicks into the V-grooves where the safety bolt's sleeves meet (Safe / Fire). | Chapuis FIP8 corde à piano 0.8; 12.0 free leg, about 9 N push | 1 (0.05 m) / 1 coil | [B077X9Q8KH](https://www.amazon.fr/dp/B077X9Q8KH) | 19 m | 7.55 |
| P07 | ~~Music wire Ø1.2 (optional)~~ **not needed (HW-LIST5)** | Was: wind the 1.2 mm sear spring if P02 didn't suit. The spring is 1.4 mm now; its fallback is the next stock spring. | Chapuis FIP12, 1.2 mm | 0 | [B00AKA9ITO](https://www.amazon.fr/dp/B00AKA9ITO) | 8.5 m | 7.68 (not in the total) |
| P11 | **Ø2 dowel stock 2 x 25** | Covers every Ø2 dowel: trigger stop pin C (used at its bought 25, flush, no grinding: PINS-SIMPLE), and the sear roller axle (P22, 2 x 10.3, SEAR-BUSH). The sear stop, nut stop and pin D are Ø3 since STOPS-CAD. | 2 x 25 ISO 8734 1.4034 hardened and ground (S8); cut plan below | 2 / 10 | [B08194YYGF](https://www.amazon.fr/dp/B08194YYGF) | 10 | 7.40 |
| P21 | Dowel 1.5 x 10 | Sear lock pin: ties the centre plate and both cheeks together. | 1.5 x 16 ISO 8734 1.4034, cut to the stack length (10-10.5) | 1 / 10 | [B08194C5DD](https://www.amazon.fr/dp/B08194C5DD) | 10 | 7.40 |
| C02 | Medium threadlocker (blue) | Locks the hold arm's stop screw and the eccentric bushes after setting. Skip if you have any blue threadlocker. | INBUS Freinfilet normal (S11) | 1 / 1 | [B0BN6B1Y84](https://www.amazon.fr/dp/B0BN6B1Y84) | 20 g | 6.95 |
| P41 | ~~7075-T6 plate 3 x 100 x 100, 2 pcs (HW-LIST5)~~ **not needed (HW-LIST6)** | Was the stock for the BackerBar7075; the backer bar is the HSS flat P42 since Gabriel 12-20. No other part uses this plate. | 7075 T6 (seller's claim) 3 x 100 x 100 | 0 | [B0D5CCXY71](https://www.amazon.fr/dp/B0D5CCXY71) | 2 pcs | 18.00 (not in the total) |
| P42 | **HSS flat 2 x 4 x 200 mm, 1 strip** (HW-LIST6) | The sear backer bar (SEAR-BACKER): cut to 14.8 mm, it sits in the 4.05 x 2.05 slots of the two MidPlateV2 behind the 98A stop block and carries the block's push into the plates when the sear lands. | High-speed steel lathe-tool blank 2.0 x 4.0 x 200, hardened as sold; grade and hardness not stated (see "What changed", HW-LIST6). Calipers on arrival: 1.95-2.03 thick, 3.95-4.03 wide. Cut 14.8 ± 0.1 with an abrasive cut-off disc, dipping it in water between passes; square the ends and break every edge on the diamond plate or a stone. Fallback [B0H29HLHPZ](https://www.amazon.fr/dp/B0H29HLHPZ) (29.61, page read) | 1 bar per build (2) / 1 strip (about 12 bars) | [B0H2GGGVBK](https://www.amazon.fr/dp/B0H2GGGVBK) (variant 2x4x200mm) | 1 strip | 19.26 (search card) |
| H01 | Wood-handle sleeves (optional) | Only if the handles are wood: steel sleeves round the cross bolts. M4 nyloc nuts and the M6 insert are not priced. | tube 6 x 4, 304 | optional | [B09ZV6ZJSF](https://www.amazon.fr/dp/B09ZV6ZJSF) | 2 x 250 mm | 8.99 (not in the total) |

Total in the basket (without the optional H01): 9.08 + 28.58 + 7.55 + 8.00 + 7.40 + 7.40 + 6.95 + 19.26
= **94.22 €** (HW-LIST6: P41 18.00 out, P42 HSS flat +19.26; before: 92.96 €; HW-LIST5: P02 17.66 → 28.58, P41 +18.00, P07 not needed; before: 64.04 €; C01 moved to order D as Loctite 641, TRIG-REVIEW-CHK; P05 back in, SAFE-SOURCE; P19, P20, F03 out,
PINS-SIMPLE; P04 and P24 out, TRIG-STOCK).

Not sourced: the M3 x 4 and M5 x 4 POM spacers (cut from scrap POM).

## Order C: Schraubenluchs.de (Germany, ships to France in 4-6 working days)

All three are Reyher DIN 6325 m6 hardened steel (DIN 6325 is replaced by ISO 8734, same pin): the load-bearing pivots
stay hardened and ground. Prices read on each variant page on 2026-12-14. The shop charges the VAT of the delivery
country: the 3 x 40 page showed 35.52 "inkl. 19 % USt" (German default), which is 35.82 at the French 20 %; the other
two showed 20 %. The shop does not publish a shipping rate for France (its table lists only Austria, 20.00 €):
20.00 € is assumed, to be confirmed at checkout. Smaller packs (10-50) are listed but "not available" for all three.

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price TTC |
|---|---|---|---|---|---|---|---|
| P14 | **Ø3 dowel stock 3 x 40** | Covers every Ø3 dowel: lever pivot and front carriage pin (P14, 2 x 33), nut stop and sear-spring pin D (2 x 24, STOPS-CAD; the sear stop's 3 x 24 left with SEAR-CAD 12-19), crank pin (P13, 1 x 24), limb-tip cross pins and other 3x10s (P12, 4 x 10), short Ø3 dowels (P15, 2 x 7.5), the trigger plunger (3 x 6.5, TRIG-STOCK). The trigger pivots and the sear nose are needle rollers (order D). | DIN 6325 / ISO 8734 3 m6 x 40 hardened; cut plan below | 12 / 500 | [art. 60800340055-500](https://www.schraubenluchs.de/index.php?a=442904) | 500 (smallest offered) | 35.82 |
| P13 | Dowel 3 x 24 | Crank pin of the cocking lever. | cut from the P14 stock | 1 / in P14 | with P14 | - | 0 |
| P12 | Dowel 3 x 10 | Limb-tip cross pins, other 3x10s (the sear nose is now P27). | cut from the P14 stock (now hardened steel, 550-650 HV, instead of 1.4034 at 460-560 HV) | 4 / in P14 | with P14 | - | 0 |
| P15 | Dowel 3 x 7.5 | Short Ø3 dowels. | cut from the P14 stock | 2 / in P14 | with P14 | - | 0 |
| P37 | **Dowel Ø4 x 24** (stop bolt) | The trigger's rest and overtravel stop: both trigger halves' 4.4 slots end on it (TRIG-STOCK). Replaces the turned necked bolt nobody sells. | DIN 6325 / ISO 8734 4 m6 x 24 hardened, as bought; fallback: a Ø4 HSS drill shank cut to 24 ± 0.1 | 1 / smallest pack | search DIN 6325 4 x 24 on the shop | not read | not read (not in the total) |
| P16 | Dowel 5 x 33 | Rear carriage pin: carries the string load into the slider plates. | DIN 6325 / ISO 8734 5 m6 x 36, cut to 33 (S4) | 1 / 100 | [art. 60800340090-100](https://www.schraubenluchs.de/index.php?a=442939) | 100 | 10.94 |

Items 35.82 + 10.94 = 46.76 €, + 20.00 € shipping (assumed) = **66.76 €**. (The cam axle P17 moved to order D,
HW-LIST4: it is an NRB 6 x 25 needle roller, not a dowel. The HW-BUY3 comparison below was made with the Ø6 pack in.)

### AliExpress checked first (HW-BUY3, 2026-12-14): order C stays

AliExpress comes before a European shop in your source order, so every order-C line was priced there first
(`aliexpress_check.csv`, 18 lines with links, and the "AliExpress check" sheet of the Excel file). Prices are the
listing's own price for each variant, read on fr.aliexpress.com in a headless Chrome with no account. Shipping is what
the page showed for France for one piece of the default variant. Delivery was 6-21 days.

- **One listing states both hardness and m6:** [Boutique Moule Starflash](https://fr.aliexpress.com/item/1005012898129491.html),
  "GCr15 HRC58-62 ... précision m6". It sells packs of 100 (20 for 50 mm and longer), shipping 11.88 €.
  - Cheapest basket from it: 3 x 40 (23.59), 5 x 50 pack of 20 cut to 33 (28.19), 6 x 50 pack of 20 cut to 25
    (27.39), + 11.88 shipping = **91.05 €, which is 13.80 € more than order C**.
  - Basket with the fewest cuts: 3 x 40 + exact 3 x 10 (9.39) + 5 x 50 + exact 6 x 25 (37.59) + 11.88 =
    **110.64 €**, with 9 cuts instead of 16.
  - These totals assume one shipping charge for the whole store. If each line is charged its own shipping, both
    baskets cost more.
- **Ø3 alone from Starflash:** 23.59 + 11.88 = 35.47 €, against 35.82 € in order C. Order C is still needed for the
  Ø5 and Ø6 pins, so this saves 0.35 € and adds a third order. Not taken.
- **Rejected: listings that state hardness but no tolerance.** Example: 3 x 40 10.99, 5 x 35 12.69, 6 x 25 12.69,
  shipping 2.87 (39.24 € in all). Every pin in order C is load-bearing or covered by the lock's ISO 8734 m6 rule,
  so a pin with no stated tolerance is out.
- **Rejected: a "GB/T 119.2 / ISO 8734, m6" listing that states HRC 38-46** (5 x 35 5.19, 6 x 25 5.47, shipping
  5.84). That hardness is below ISO 8734 (550-650 HV, about 52-58 HRC). The listing contradicts the standard it
  claims, and it says "à confirmer si critique".
- **Amazon.fr Ø2 line (P11) checked too:** the m6 listing costs 6.59 + 11.88. The cheapest Ø2 x 24 costs 4.79 + 2.22,
  but it states no tolerance. P11 stays on Amazon.fr at 7.40 € delivered. Ø1 and Ø1.5 were not searched.

## Dowels: one stock length per diameter, cut to size

Every length is cut from one stock length per diameter. Each cut costs about 1 mm (kerf of a thin wheel plus grinding
the face square). Each dowel is cut from its own stock piece, so it keeps the factory chamfer on one end and only the
cut end needs its edge broken. There is plenty of stock: 12 of the 500 Ø3 pieces and 3 of the 10 Ø2 pieces. No length
is too short to cut from its stock (the longest Ø3, 33, leaves 6 mm after the 1 mm cut).

| Ø | Stock bought | Lengths needed (qty) | Stock pieces used | Cuts | Cost before → now (€) |
|---|---|---|---|---|---|
| 1 | ~~1 x 16, 10 pcs (Amazon)~~ Ø1.0 music wire P06 (PINS-SIMPLE) | 9.2 (1) | from the P06 reel | 1 | 7.40 → **0** |
| 1.5 | 1.5 x 16, 10 pcs (Amazon) | 10-10.5 (1) | 1 of 10 | 1 | 7.40 → 7.40 |
| 2 | 2 x 25, 10 pcs (Amazon) | 25 as bought (1, pin C, PINS-SIMPLE), 10 (1), 10.3 (1, P22 sear roller axle, SEAR-BUSH) | 3 of 10 | 2 (no grinding) | 14.80 → **7.40** |
| 3 | 3 x 40, 500 pcs (Schraubenluchs) | 33 (2), 27 (1), 24 (2: nut stop, pin D; the sear stop's left, HW-LIST5), 10 (4), 7.5 (2), 6.5 (1, plunger, TRIG-STOCK) | 12 of 500 | 12 | 56.93 (today 57.35) → **35.82** |
| 5 | 5 x 36, 100 pcs (Schraubenluchs) | 33 (1) | 1 of 100 | 1 (or grind 3 mm) | 15.78 (Amazon.de) → **10.94** |
| 6 | ASP23 punch 6.00 x 100 (P17, order G, AXLE-BEND) | 26.1 (2, + 1 spare) | 1 of 1 | 3 | 10.40 → 0 → **22.55** |
| | | | | **20 cuts** | **112.71 → 79.45** (before AXLE-BEND's 22.55; 68.96 since HW-LIST4: no Ø6 pack; 61.56 since PINS-SIMPLE: the Ø1 pin comes from P06) |

Cheaper than the first pass for Ø2 and Ø3; Ø1, Ø1.5, Ø5 and Ø6 already had one length each. The Ø3 one-length option
wins because the 3 x 40 pack of 500 (the only one sold) was already needed for the two 3 x 33 pins. Today's re-read
of the old mix: 6.04 (3 x 24) + 8.09 (3 x 28) + 35.82 (3 x 40) + 7.40 (3 x 10) = 57.35 €.

**How to cut a hardened dowel at home:** hold it in a vice with a wet rag round it, cut it with a thin (0.8-1 mm)
abrasive cut-off wheel on an angle grinder or rotary tool, then square the face and break the edge on a diamond plate.
A hacksaw won't cut it.

## Order D: 123roulement.com (France): needed, prices not read (TRIG-REVIEW-CHK)

The shop's listing and product pages refuse automated reads (403 on 12-14), so no price here was read: read them in the
basket. The Ø1 needles of P23 were 1.09 € each there; shipping 5.49 € (Colissimo 250 g) assumed.
HW-LIST6 (12-20): the HK0608-JTEKT page did open in a headless Chrome. It shows the specs and "Demander un devis", with no
price: the Koyo is a quote, asked with this order.

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price TTC |
|---|---|---|---|---|---|---|---|
| P30 | **Cam bearing Koyo (JTEKT) HK0608** (HW-LIST6, Gabriel 12-20 "Re-shape + Koyo") | One pressed in each cam's Ø10 bore; the cam turns on its needles round the Ø6 needle-roller axle (P17). | Koyo (JTEKT) HK0608, 6 x 10 x 8, C0 1.95 kN, Cr 2.34 kN (read on the page 12-20): ask the quote, ref HK0608-JTEKT (genuine only; no unbranded HK lot). At the 190 gr design-case shot the axle peak is 1814 N (DRYFIRE-REJUDGE, simulated load / catalogue rating): **u 0.93**; dry fire C0/F 0.43 (axle 4534 N). Kept under the inspection rule below. Spares: ask for 2 more Koyo in the quote; the SKF HK 0608 already bought are over their rating (P30S) | 2 / 2 | [HK0608-JTEKT](https://www.123roulement.com/roulement-palier/roulement-aiguilles/douille/hk0608-jtekt) (quote only) | per piece | not read (quote only) |
| P17 | **Cam axle 6 x 26.1, cut from one ASP23 punch** (order G, AXLE-BEND) | Held in the two LimbClamp blind bores; the cam bearing rolls on it (its inner raceway). | DIN 9861 form D, SM 1009, Ø6.00 h6 x 100, **ASP23** (not HSS), No. 63814, shank 64 ± 2 HRC. Cut to 26.1 ± 0.1 from the tip end, wet; keep the last 17 mm by the head out; ends rounded R1; never under 26.0 (the clamps would touch the cam) | 2 / 1 punch (3 axles) | [Scholz SM 1009](https://shop.scholz-mechanik.de/en/Cutting-punch-DIN-9861-D-SM-1009/10285) | 1 | **22.55** + shipping |
| P17F | Fallback for P17: needle roller 6 x 25.8 | Same place, no cutting. Clamps clear the cam by 0.08 at a shot; a dry fire makes them touch and may leave the axle slightly bent (u 0.84 to 1.21, simulated). | ISO 3096 6 x 25.8, Ø6 0/−0.010, ≥ 58 HRC, used as bought; not the 6 x 25 (too short), at most 26.2 | 0 / 0 (4 if P17 can't be had) | same page as P10 (stock not confirmed) | per piece | not read |
| P10 | Needle roller 3 x 23.8 | Pivot pins of the nut, sear and trigger, bonded into the plates; the parts turn on them. | ISO 3096 / DIN 5402-3 NRB-3X23.80, Ø3 0/−0.010, ≥ 58 HRC, used as bought | 3 / 6 | [aiguilles](https://www.123roulement.com/accessoire/bille-aiguille/aiguille) (listed as AIGUILLE NRB-3X23.80-INA) | per piece | not read |
| P27 | Needle roller 3 x 9.8 | Sear nose dowel: the latch contact the nut's catch pushes on. Pressed into an R7 nose hole (sear drawing, follow-up); until that drawing note exists, use an m6 dowel from P14 | ISO 3096 NRB-3X9.80, Ø3 0/−0.010, ≥ 58 HRC | 1 / 4 | same page | per piece | not read |
| P32 | Plain bush CuSn8 6/10 x 8 (optional) | Fallback for the HK0608 (P30) if the cam pivots get notchy: pressed into each cam's Ø10 bore instead of the needle bearing; the cam turns on the Ø6 needle-roller axle. | solid CuSn8 (not sintered, not wrapped), d 6 x D 10 x L 8; bearing margin 3.29 at a 154 gr shot E40 (3.45 at L 8.4, AS-SIZE-FE) | 2 / 2 | [bagues bronze](https://www.123roulement.com/accessoire/bague/bronze) | per piece | not read, not in the total (no 6 x 10 x 8 price found 12-14) |
| C01 | Loctite 641 10 ml | Retains the pins in the plates; removable with a pin punch (S10) | medium-strength retaining compound | 1 / 1 | 123roulement / 123bearing list it; not found on Amazon.fr | 10 ml | not read (about 14.20 € at Klium.be, search result) |
| P23 | Needle roller 1 x 5.8 (9, sear roller) | Full complement between the Ø2 axle (P22) and the bush's Ø4 bore (P36), so the sear roller rolls on the release block. | ISO 3096 NRA-1X5.80 (INA or generic, G2), used as bought: no grinding (SEAR-BUSH) | 9 / 12 (3 spare) | [nra-1x5.80](https://www.123roulement.com/accessoires/billes-aiguilles/aiguilles/nra-1x5.80) | per piece | 13.08 (1.09 each, seen 12-14) |

## Order E: norelem.fr (France): needed, price not read (SEAR-BUSH)

No DIN 179 4 x 7 x 8 on Amazon.fr or AliExpress (searched 12-16). norelem's DIN 179 page shows prices from 3.49 €; the
4 x 7 x 8 price was not read. Fallback: Ganter DIN 179 A 4.0 x 7 x 8 (1.0718 carbonitrided, HRC 62) at ehorst.de
(Germany, pack of 10, price not read).

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price TTC |
|---|---|---|---|---|---|---|---|
| P36 | **Drill bush DIN 179 A 4 x 7 x 8 (sear roller)** | Its ground Ø7 OD rolls on the 7075 release block; it turns on the nine needles (P23) round the Ø2 axle (P22), between the sear's two cheeks. | DIN 179 form A (or B), bore 4 F7, OD 7 n6, length 8, case-hardened and ground; cut to 6.0 ± 0.1 (S9) | 1 / 2 (1 spare for the cut) | [norelem DIN 179](https://www.norelem.fr/en/Product-overview/Flexible-standard-component-system/08000/Drill-bushes/Drill-bushes-cylindrical-DIN-179/Drill-bushes-cylindrical-DIN-179-Form-B/p/agid.4368) | per piece | not read |

## Order F: filament2print.com (Spain): the 98A filament (HW-LIST5)

Fillamentum Flexfill TPU 98A is not sold on Amazon.fr (searches "flexfill 98a" and "fillamentum tpu" on 2026-12-20:
no Fillamentum spool) or AliExpress (searched 12-20). 3DJake.fr shows it "stock épuisé" (Traffic Black). Price read on
the product page 2026-12-20: 21.88 € HT, shown 26.26 € with VAT (20 %, assumed for France). Shipping is free from 99 €
to the EU; under that the France rate was not read (check at checkout).

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price TTC |
|---|---|---|---|---|---|---|---|
| P40 | **Flexfill TPU 98A filament** | The soft StopBlock98A (P33) the sear's flat stop lug lands on after the shot, and its test coupon (Part D item 7). | Fillamentum Flexfill TPU 98A, 1.75 mm, 500 g; colour free (Signal Red in stock 12-20); print 220-240 °C, bed 50-60 °C, 15-30 mm/s (maker's figures). Another 98A brand only through the same coupon test | 1 spool (a few g) / 1 | [filament2print](https://filament2print.com/fr/flexibles-tpe-tpu/1140-flexfill-98a-tpu.html) | 500 g | 26.26 |

Total: **26.26 €** + shipping (not read).

## Printed parts (your printer, STOPS-CAD 12-15, out of the totals)

| ID | Part | Purpose | Spec | Qty need / make |
|---|---|---|---|---|
| P33 | Printed stops: NutStopSleeve (TPU 95A, unchanged) and **StopBlock98A** (Flexfill 98A, HW-LIST5; replaces the SearStopSleeve) | **StopBlock98A** (SEAR-CAD 12-19): the sear's flat stop lug lands on it; it sits on the HSS backer flat (P42, HW-LIST6; was the 7075 bar from P41), held by its own hook round the flat (STOP-BLOCK-KEEP 12-23, no glue), between the two MidPlateV2; print it standing on its −y end. NutStopSleeve: the nut's tail lands on it at 42.85°, unchanged. | StopBlock98A: from the P40 reel only if the Part D item 7 coupon reads E_c 40.3-200 MPa; 100 % infill, printed in the same job and settings as the coupon; front r 6.00-9.75, 2.8-4.85 thick, 8.1 wide (StopBlock98A.SLDPRT). NutStopSleeve: as below, unchanged. **The SearStopSleeve below is replaced** (not made any more) | 1 + 1 / 3 + 3 (2 spare each) |
| P33 (record) | ~~TPU 95A stop sleeves: NutStopSleeve, SearStopSleeve~~ the NutStopSleeve part of this row stands | The nut's tail lands on the nut sleeve at 42.85°, the sear's head on the sear sleeve at −33.9°: they take the release impact the old hard Ø2 pins broke under. | From the reel bench test 0b accepts (54.3-143.5 MPa), printed standing, 100 % infill. Nut: OD 6.5 ± 0.1, ID 3.0, 10.6 long. Sear: OD 6.5 ± 0.1, bore 2.9 (press fit) **0.40 off the OD centre** (walls 2.15 / 1.35), 8.35 long, 0.3 x 45° chamfer and a mark notch on the +y end at the thick side; fit it with the mark toward the sear's head, up and forward at 52° from +x (±15°) | 2 / 4 (2 spare) |
| P34 | PETG sear-spring spacers A and B | Place the sear spring's coil on pin D so leg S1 runs on the sear's +y rib. | ID 3.1, OD 5.0; **A 4.975 long** (−y side), **B 0.425 long** (+y side) (Gabriel 12-20, SEAR-BACKER; were 5.675 / 0.525): the 5.6 mm coil fills the room between them; trim B at assembly if it binds | 2 / 4 (2 spare) |

## Already on hand (no cost, out of the totals)

| ID | Part | Where | Status |
|---|---|---|---|
| P30S | **Cam bearings SKF HK 0608, 4** (bought 12-15 at 123roulement, 40.96 €, HW-LIST4) | None in this build: u 1.05 at the 190 gr shot (axle 1814 N on C0 1.73 kN, simulated load / catalogue rating), over the static rating | Bought; were the spares (Gabriel 12-20), dropped 12-23 when the shot load went up |
| P31 | **Black POM plate**, ≥ 6 mm (your scrap) | The 4 LimbClampSpacers, milled to the CAD outline and faced to the measured slot width (5.10 nominal) | Replaces PLA (BOW-PAPER): PLA crushes at a normal hand torque and softens at 55-60 °C; POM passes at 1.0 N·m on the clamp screws |

## Assembly notes (BOW-PAPER, 12-14; PINS-SIMPLE, 12-15)

- **String and cables:** make, twist, bed and measure them with the one-page sheet `docs/strings/BUILD_STRINGS.md` before they go on the bow.
- **Release-block pin (P06 wire, PINS-SIMPLE):** cut 9.2 ±0.1 from the Ø1.0 wire with a cut-off wheel, square both ends
  on the diamond plate, break the edges. Lay it on the calipers' jaws flat: across the piece it must read ≤ 1.05 (a
  bowed piece would push the block sideways in its Ø1.10 hole). Push the block onto its pocket end wall, then drop the
  pin through; the trigger halves close over it (it floats 0.1-0.3 mm, no glue). If the halves' Ø1.0 holes are tight on
  the wire, open them with a Ø1.05 or Ø1.1 drill: the pin carries no load.
- **BoltHold pivot (K20, PINS-SIMPLE):** tap the bracket ear M2 (Ø1.6 drill, 2.5 deep, through). Arm hole Ø2.0 H7 reamed (T01), never opened past it: a Ø2.1 hole lets the foot slide off the bolt's crown. The arm must turn by its own weight on the screw before the spring goes in; if it does not, try another M2 x 10 from the kit.
  Fit the spring and the arm, screw the M2 x 10 in until its head is about 0.2 mm off the arm (the arm swings freely
  under its own weight against the spring), then wick threadlocker (C02) into the ear thread. The arm rocks up to about
  ±2.6° on the thread crests (its foot up to ±1.9 mm sideways): checked clear in the CAD, nearest part 4.3 mm away.
- **Eccentric bushes (PINS-SIMPLE):** make both in one set-up, bore Ø4 H7 offset 0.20 ±0.03, OD milled to turn by hand
  in the reamed plate hole without shake (no micrometer band). Measure each bush's offset with calipers: (thickest
  wall − thinnest wall) / 2. The bench rule is the **trigger rest angle**, not the mark: set point rest −0.80°, never
  past −1.0° (SEAR-BUSH's Ø7 bush roller; TRIG-HOLD's −0.33° / −0.67° were for the old Ø6 tire), and never past 45° of
  bush turn (the end of the +y bush's 40° notch under the detent wire). The mark angles that give them are in
  `docs/trigger_hw/bench_sheet.md` section 3 (30.3° and 39.1° down at offset 0.20; 26.0° and 33.3° at 0.23; 36.4° and
  45° at 0.17, where 45° stops the rest at −0.95°).

- **CableKnob shoulder screw Ø10 x 12, M8, 12.9 (K17), both knobs:** **10 N·m on the nut** (13 mm spanner), the screw's head held with its hex key; about 6.8 kg
  pulled 150 mm out on the spanner. Thread dry or with a drop of blue threadlocker (C02), no grease. The large washer (K23) goes under the nut. It gives 5.2 to
  7.8 kN of clamp (K 0.16-0.24 assumed). The hole holds the knob, the clamp only keeps the joint quiet (MOUNT-TAKEUP).
- **After any dry fire:** fit two new knob screws (Gabriel 12-22, said of the old M6 that bent; this one is simulated at u 0.71 in a dry fire). **Check the knob:**
  a raised burr, a crack or an oval bore means a new knob. Check the cams too.
  **Check the four limb clamps:** the slot face over the axle bore and the wall of the bore where the axle's end presses. The axle must
  still slide in and out; a crack or an axle that sticks means a new clamp (DRYFIRE-GAINS: 0.98 of yield at the slot face, a local mark in the bore, simulated).
- **Limb-clamp M4 x 14 (8, two per clamp, through the black POM spacers):** 1.0 N·m, then re-tighten to 1.0 N·m once
  after the first shooting session (POM settles). Not more: at a full M4 hand torque the spacer sees up to 76 MPa.
  Without a torque driver, 1.0 N·m is about 1.5 kg pulled at the end of the long arm (70 mm) of the 3 mm hex key.
- **Bolt guide between the two inner plates (PLATE-CAD, GUIDE-LUG 12-26; no screws, no glue):** 1. Lay the guide's lugs in the pockets of one inner plate.
  2. Push the guide down on the pocket floors and check the gap between lug top and pocket roof, front and rear: **a 0.05 mm feeler goes in, a 0.10 mm
  one does not.** Do the same in the other plate. 3. Close the second inner plate over the pins. The guide must then still move a hair up and down and
  not rattle along the bow. To take it out, one inner plate has to come off. **After any dry fire** look at the round ends of the guide's front lugs: a bend or a crack means a new guide.
- **Axle-cap screws (8, two per cap): M4 x 10 (K28) at 2.8 N·m** if Gabriel says yes to them, else M3 x 8 countersunk 12.9 (K08) at 1.2 N·m; blue threadlocker (C02), paint mark. Steps and checks: `docs/trigger_hw/bench_sheet.md` section 8.
- **Rear limb-holder M4 x 8 12.9 (K22, 4 screws, two per holder): 2.4 N·m**, with the 3 mm hex key. Without a torque driver: about 3.5 kg pulled at the end of
  the long arm (70 mm). **Tighten twice:** the first time dry, before you mill and ream the pin hole, to settle the faces; at final assembly with medium
  threadlocker (C02) wet on the thread, 2.4, loosen and tighten again to 2.4 one screw at a time before it sets. It gives about 3.3 kN per screw, 2.7 to 4.1 kN
  (friction K 0.16-0.20 and a wrench within 10 % assumed). HOLDER-THREAD.
- **Cam axle length (P17), before the final grind of each axle:** measure the bore depth of its two clamps and the cam-to-clamp room, and grind
  the axle to the measured floor-to-floor distance less 0.1 (26.2 nominal, so 26.1). Never under 26.0: the clamps would touch the cam. The 17 mm
  by the punch's head are not used.
- **Cam bearings Koyo HK0608 (P30; don't fit the SKF HK 0608, P30S):** press one into each new cam's Ø10 bore, stamped end against a stepped press pin,
  flush with or just under the hub face (the cam has only 0.4 mm to the clamp each side). Then slide the
  axle (P17, cut from the ASP23 punch, 26.0-26.2 long) through by hand: it should turn freely with no play you can feel; if it binds, try another
  axle. **After each shooting session and after any dry fire**, unload the bow and turn each cam by hand: it must turn
  smoothly. A notchy feel means dented needles and axle (every shot loads the bearing close to its static
  rating: the Koyo HK0608 is the build bearing, u 0.93 at the 190 gr shot (axle 1814 N, simulated
  load / catalogue rating); a dry fire goes past it (C0/F 0.43); Schaeffler asks C0/F 3; kept
  under this inspection rule, BOW-PAPER): turn the 6 mm axle a quarter turn (fresh raceway) or replace
  it, and replace the cup with a spare Koyo. If it comes back notchy quickly, swap to the CuSn8 bush (P32, optional).

## Being redesigned for stock hardware (out of the totals)

Nothing left here: SEAR-BUSH (12-16) settled the sear roller. P22 (axle 2 x 10.3) is cut from P11, P23 (needles
1 x 5.8 as bought) is in order D, and the bush P36 is in order E.

## Safety bolt stock (SAFE-SOURCE, prices not read)

The safety bolt is an M2.5 rod with four Ø4 sleeves (`docs/handoffs/SAFE-SOURCE.md`). No price below was read on a
product page (amazon.fr refused automated reads on 12-14), so neither line is in the totals.

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price TTC |
|---|---|---|---|---|---|---|---|
| P28 | Precision steel tube Ø4 x 1 | Sleeves S0-S3 of the safety bolt: S2 enters the trigger in Safe and stops it; chamfered sleeve ends form the detent grooves. | EN 10305-1 **E235+C** (cold drawn, "BK") or E355+C, Ø4 x 1. **Not E235+N** (normalised hydraulic tube, too soft at the 150 N yank). **Outside Ø of S1 and S2 3.98-4.00, measured** | 0.03 m / 0.5 m | lead: [eBay.de E235+C 500 mm](https://www.ebay.de/itm/375093699069) (4x1 in the size list) | 500 mm | not read |
| P29 | Threaded rod M2.5 | Core of the safety bolt; its bare thread is the neck the trigger slot passes over in Fire. | DIN 976-1 M2.5, **steel 8.8 only, not A2** (snapping the bolt over pulses the neck: 8.8 passes, A2 is marginal at 0.9-1.8, SAFE-GLUE), cut to 31.0. Same job: a fully threaded M2.5 screw of grade 8.8 or higher, thread at least 32 long, head cut off | 31 mm / 1 rod or 1 screw | **lead:** [eBay.de, M2.5 x 35 full-thread socket screw sold as 12.9, 30 pcs](https://www.ebay.de/itm/196152462812) (unbranded, from China, the grade is the seller's word; delivery January; read 12-22). No rod in 8.8 found (12-22: Schraubenluchs' M2.5 rod is A2 only, its 8.8 rods start at M5) | - | not read |

Also used, already listed: the M2.5 tap (TOOLS T04, tap drill = the tube's Ø2.0 bore), blue threadlocker C02, the
Ø0.8 wire P05. Substitute for P28: 11SMnPb30+C bright rod Ø4 h9, drilled Ø2.05 through (same section; same OD check).

## Screws from your kits (not to buy)

Not in any order or total. The same rows are in `screws_from_kits.csv` and the "Screws from kits" sheet. Grade "as
drawn" means the CAD's alloy steel (12.9 was bought in the first pass); only two lines need a specific grade.

| Id | Size | Head | Grade | Qty | Where it goes |
|---|---|---|---|---|---|
| K01 | M2.5 x 16 | socket head ISO 4762 | **12.9** | 1 | Clamps the carriage head, spacer and plate (oiled, 0.57 N·m) |
| K20 | M2 x 10 | socket head ISO 4762 (low head ISO 7984 also fits) | as drawn | 1 | BoltHold arm pivot (PINS-SIMPLE): through the arm's Ø2.0 H7 hole and the spring into the tapped ear; head 0.2 off the arm (the arm must swing freely), threadlocker on the ear thread |
| K03-K07 | M3 x 4 (1), x 6 (1), x 8 (3), x 16 (6), x 25 (4) | socket head ISO 4762 | as drawn | 15 | General M3 fixing: trigger halves, clamps, the lever. One M3 x 8 is the hold arm's stop, in the bracket's tongue. Cut M3 x 4 and x 6 from an M3 x 8, and x 25 from a x 30, if the kit lacks them (S7) |
| K08 | M3 x 8 | countersunk ISO 10642 | 12.9 only at the axle caps, and even these bend in a dry fire (never 10.9, 8.8 or stainless there: FRONT-SAFE). 8 of the 13 are for the caps and drop out if the caps go to M4 x 10 (K28) | 13 | Countersunk M3 joints in the BOM |
| K28 | M4 x 10 | socket head ISO 4762 | **12.9 only** | 8 | Axle caps, two each (FRONT-SAFE; replaces 8 of K08; only if Gabriel says yes to the heads standing 4 mm out) |
| K09 | M3 nuts / washers | ISO 4032 / ISO 7089 | 8 or better | 5 + 3 | With the M3 screws |
| K10-K13 | M4 x 8 (4), x 14 (8), x 18 (8), x 30 (6) | socket head ISO 4762 | as drawn | 26 | Front limb holders, riser, handle and plate bolts (cut x 18 from a x 20 if needed). The 8 limb-clamp M4 x 14 (through the POM spacer): **1.0 N·m**, re-tighten once after the first session (BOW-PAPER) |
| K22 | M4 x 8 | socket head ISO 4762 | **12.9 only** (dry fire: u 0.43 in 12.9, 0.74 in 8.8, simulated) | 4 | Rear limb holders, 2 per side, with medium threadlocker (C02): **2.4 N·m**, tighten twice ("Assembly notes", HOLDER-THREAD) |
| K14 | M4 x 12 | countersunk ISO 10642 | **12.9** (HANDLES: margin 2.16 in 12.9, 1.26 in 8.8) | 2 | Hold the tensioner on the riser lip |
| K15 | M4 nuts / washers | ISO 4032 / ISO 7089 | 8 or better | 9 + 8 | With the M4 screws |
| K16 | M5 x 50 | socket head ISO 4762 | as drawn | 2 | Bottom limb retainer bolts |
| K17 | Ø10 x 12 shoulder, M8 x 13 thread | shoulder screw ISO 7379, head Ø16 x 7 | **12.9 only** (dry fire: u 0.71 of 1080 MPa in the thread's core, simulated) | 2, plus 2 for each dry fire | Cable knobs on the Tensioner (DRYFIRE-PARTS-CAD, MOUNT-TAKEUP; replaces the M6 x 20 countersunk). **10 N·m on the nut**, see "Assembly notes" |
| K23 | M8 nut / large washer 8.4 x 24 x 2 | ISO 4032 / ISO 7093-1 | nut 8 or better / washer 200 HV (holds in a dry fire, simulated, HOLDER-PINHOLE) | 2 + 2 | With the K17 screws |
| K18 | M6 x 16 | socket head ISO 4762 | as drawn | 3 | Other M6 fixings in the BOM |

### Maybe: special screws your kits may not have (check your kits first)

Priced, not in the totals. Buy only what your kits lack.

| Id | What | Why it may be missing | Link | Pack | Price TTC |
|---|---|---|---|---|---|
| K14 | M4 x 12 countersunk 12.9 (black) | countersunk screws in kits are usually 8.8, 10.9 or A2 | [B0GYPYBN1K](https://www.amazon.fr/dp/B0GYPYBN1K), pick M4x12 | 50 | 15.79 (variant) |
| K01 | M2.5 x 16 12.9 | M2.5 is often missing from M3-M8 kits | [B0GSXC241N](https://www.amazon.fr/dp/B0GSXC241N) (kit, 20 x M2.5x16) | 300 | 9.09 |
| K16 | M5 x 50 socket head | kits often stop at 30-40 mm | [B0G58MJRLF](https://www.amazon.fr/dp/B0G58MJRLF) (grade not stated: check the head marking) | 50 | 11.98 |
| K17 | Shoulder screw ISO 7379 Ø10 x 12, M8, 12.9 | shoulder screws are in no usual kit | [RS France 1247267](https://fr.rs-online.com/web/p/vis-epaulees/1247267) | 10 | 38.11 (search result read 12-26, shipping not read) |
| K23 | M8 large washer 24 x 2, ISO 7093-1, 200 HV | kit washers are often smaller | [TDI](https://www.tdi.fr/product/rondelle-plate-serie-large-l-iso-7093-8mm-acier-200-hv-zingue-ecotri-1) | 10 | 3.34 (read 12-27, repacking and shipping not read) |

The priced ones: 87.23 € (K17 at RS France and K23 at TDI, shipping not read; the others Amazon.fr, free delivery, they join basket B).
