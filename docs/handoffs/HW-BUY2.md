# HW-BUY2: shopping list, second pass (2026-12-14)

## Plain summary

- **Total: 393.70 € → 202.27 €, and two orders instead of four.** Amazon.fr basket 125.02 € (free delivery on every
  line), Schraubenluchs.de 77.25 € (57.25 € of dowels + 20.00 € shipping, assumed because the shop doesn't publish
  its France rate). Details and the old-vs-new table are at the top of `docs/procurement/SHOPPING_LIST.md`.
- **No Amazon.de.** The one Amazon.de line, P16 (5 x 36 dowel), moves to Schraubenluchs. That order is paid anyway,
  so P16 drops from 15.78 € to 10.94 €.
- **Dowels: one stock length per diameter, cut to size.** All Ø2 dowels come from one 2 x 25 pack, and all Ø3 from
  one 3 x 40 pack of 500 (the only pack size sold). Ø1, Ø1.5, Ø5 and Ø6 already had one length each. Altogether 18
  cuts. Dowels cost 112.71 → 79.45 €. Every load-bearing pin stays hardened and ground (DIN 6325 / ISO 8734 m6, or
  1.4034 ISO 8734 for Ø1-Ø2). The list gives the cut plan and how to cut a hardened dowel at home (thin abrasive
  wheel, then a diamond plate).
- **Screws are listed, not bought.** The "Screws from your kits" table (19 lines, also `screws_from_kits.csv` and its
  own Excel sheet) gives size, head, grade, quantity and where each goes. Grade matters for three of them: M2.5 x 16
  12.9, the two M4 x 12 countersunk 12.9, and the two M6 x 20 countersunk knob screws in 10.9 or better (never A2:
  see Decisions). Five special ones are on a priced "maybe" list (61.57 €, check your kits
  first), outside the totals.
- **Sear roller and safety bolt** (P22, P23 and order D; P25 and the safety's detent wire P05) are marked "being
  redesigned for stock hardware; see SEAR-BEARING / SAFE-SOURCE" and left out of the totals.
- **Cheaper elsewhere.** E-clip kit 24.80 → 11.78 € (BGS DIN 6799 with free delivery). Loctite 648 5 ml instead of
  638 10 ml (−8.82 €). Generic blue threadlocker instead of Loctite 243 (−3.04 €).
- **Prices.** Every remaining line was read again on 2026-12-14 on the product pages, in headless Chrome with a
  throwaway profile and no sign-in. All were unchanged except P17 (+0.09 €) and the optional P07 (+0.03 €). The Excel file
  `C:/Users/gabri/OneDrive/PX2/SHOPPING_LIST_2026-12-14.xlsx` is rebuilt from the CSVs by
  `docs/procurement/make_xlsx.py`, which reads every price back and checks it against the CSV. That check passed.

Labels: prices are `measured` (read on the pages, 2026-12-14). Order C shipping (20.00 €) and the 3 x 40 price at the
French 20 % VAT (35.82, shown 35.52 at 19 %) are `assumed`. The dowel hardness figures (DIN 6325 steel 550-650 HV,
1.4034 460-560 HV) are `assumed` from the standards. No spring, load or CAD number changed. Nothing was applied to
the CAD, the twin or a test.

## Decisions

1. **P16 goes to Schraubenluchs.de (order C), not Amazon.fr or AliExpress.** No ISO 8734 5 x 33-36 on Amazon.fr
   (HW-BUY searched it; the 1.4034 family has no Ø5). Order C is needed anyway for the Ø3 and Ø6 stock, so adding P16
   costs no extra shipping: 10.94 € against 15.78 € on Amazon.de. Alternative: an AliExpress GB119 pin (not ISO 8734,
   long delivery).
2. **Ø3: one 3 x 40 stock (pack of 500, 35.82 €) for all 13 Ø3 dowels.** The 3 x 40 was already needed for the two
   3 x 33 pins, and Schraubenluchs sells it only in 500s (packs of 10-200 "not available", read 12-14). Dropping the
   3x24, 3x28 and Amazon 3x10 packs saves 21.11 €. Rejected: the QUARKZMAN bearing-steel 3 x 40 (10.59 € / 50,
   58-62 HRC). It is ±0.02 on the diameter, not m6 / ISO 8734, and these are press-fit, load-bearing pins (pivots,
   crank pin, carriage pin, sear nose). Side effect: P12 and P15 become hardened steel (550-650 HV) instead of
   1.4034 stainless (460-560 HV). That is harder at the latch contact and the same diameter, so no margin changes.
3. **Ø2: one 2 x 25 pack for P11, P18 and P22** (−7.40 €). The 2 x 11 pack is dropped.
4. **One dowel per stock piece, not nested cuts.** It is the same number of cuts (13 for Ø3), each dowel keeps one
   factory chamfer, and the stock is plentiful (13 of 500 pieces).
5. **Screws:** every kit and pack (F01, F04-F07, 98.25 €) is out of the orders and totals. The cone-point M2 x 4 and
   four sizes kits often lack (M2.5 x 16 12.9, M4 x 12 countersunk 12.9, M5 x 50, M6 x 20 countersunk) form the priced
   "maybe" list. Other grades are "as drawn" (CAD alloy steel) except where HW-BUY's S7 or the lock allow any grade.
   I did not check whether 8.8 would pass the joints that have no stated load case.
6. **P05 (Ø0.8 detent wire) is counted with the safety bolt and left out of the totals.** It is the safety's detent
   spring, and SAFE-SOURCE may replace it with a stock plunger. Its link and price stay on the line in case the wire
   is kept.
7. **Loctite 648 instead of 638 (S10).** The pins are m6 in reamed H7 holes (Ø3: at most 0.008 mm clearance; the
   Ø1 block dowel 0.10). That is well inside 648's close-fit range, and no analysis in the repo uses a 638 strength
   (git grep). **Generic medium threadlocker instead of 243 (S11).** It only locks a set screw and the eccentric
   bushes after setting.
8. **Kept as they are:** the P04 Ø0.5 wire (cheaper coils cost more once delivered: 5.20 + 15.00, or stainless
   6.37 + 10.93 at about −6 % force), P02, P19 and P24 (skip P24 if a spare 2.8 drill is at hand).
9. **The CSV gains two columns, `in_totals` and `second_pass_change`, and a third file, `screws_from_kits.csv`.**
   `make_xlsx.py` is committed so SEAR-BEARING and SAFE-SOURCE can rebuild the Excel file after they update the CSV.
   No test reads these files (git grep).

- **K17 knob screws: 10.9 or better, not "A2-70 or better" (audit round 1).** HW-BUY and this branch's first pass
  carried F07's "A2-70 acceptable, no strength case quoted". That was wrong: `docs/established/AS-SIZE-FE.md` sizes
  this CableKnob M6 countersunk screw in 10.9 at margin 1.31 / 1.07 with 5 kN preload (1.09 / 0.92 at 8 kN, hand,
  assumed); A2-70 (yield about 450 against 940 MPa) scales that to about 0.5-0.6. K17 is now "10.9 or better
  (AS-SIZE-FE)" in SHOPPING_LIST.md, `screws_from_kits.csv`, the F07 line of `shopping_list.csv` and the xlsx. The
  maybe-list link moves from the A2 pack B0DFYNH9BL (6.42) to the 12.9 black countersunk listing B0GYPYBN1K already
  used for K14, M6x20 variant; price 15.79 is the listing's default-variant price (assumed: Amazon.fr and RS refused
  automated reads on 12-14, so the M6x20 variant price is not re-read). Maybe-list total 52.20 → 61.57 €, still out
  of the totals. Alternative (keep the A2 pack, margin below 1) rejected: it lowers a sized margin. The old F07 pack
  stays in the CSV as the first-pass record, labelled wrong grade / do not buy, so the 98.25 € removed figure holds.
