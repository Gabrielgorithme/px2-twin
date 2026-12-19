# HW-LIST5: the shopping list and bench sheet for the approved sear stop (coordinator 12-19)

Added 2026-12-19 by the coordinator. Tier 2, `needs_sw: false`, after SEAR-CAD. No CAD change.

## Why
Gabriel 12-19 ~20:55, "Yes, apply all (Recommended)" (`run2/lock/7_order_and_later.md`): the sear spring is now a stock
1.4 mm wire / OD 7 / 3 turns spring (Amazon.fr B0CZYLVJ4M), and the sear stop is a printed Flexfill 98A block
(StopBlock98A) on a 2.5 mm 7075-T6 bar (BackerBar7075) instead of the TPU 95A SearStopSleeve.

## Job (docs/procurement/SHOPPING_LIST.md, shopping_list.csv, the Excel via make_xlsx.py, docs/trigger_hw/bench_sheet.md)
- **P02** (1.2 mm spring, B0CM937H4G, legs re-bent, the 198.6° Ø3 jig, S2 acceptance): becomes the stock 1.4 mm
  spring B0CZYLVJ4M, legs as SEAR-CAD drew them (S1 9.4, S2 7.0, installed 192.0°). Re-check the price and pack on the
  listing (read-only browsing). Update or retire S2's acceptance text to the new spring; P07 (Ø1.2 music wire) is
  marked not needed or kept optional, with why.
- **P33**: the SearStopSleeve half becomes Flexfill 98A filament plus the printed StopBlock98A (print settings as
  Part D item 7); the **NutStopSleeve stays** as it is (95A, its 54.3-143.5 MPa window). Flexfill 98A filament gets its
  own line with a real listing (Amazon.fr first).
- **Add** 2.5 mm 7075-T6 bar or plate stock for the BackerBar7075 (enough for the bar, 18.9 mm assumed, and spares).
- **Bench sheet / Part D** (SEAR-CAD handoff, session 21 "Part D additions", items 7-10): test 0b for the 98A reel
  (10 x 10 x 4 coupon, E_c 40.3-200 MPa at 20 % squeeze), the kitchen-scale spring cocking check (torque >= 1.5 x the
  latch closing, 40.5-43.1 N·mm), the block/backer fit check (bar slides by hand, no rock, >= 80 % blue contact), the
  first 20 shots check; the sear-sleeve items 1 and 3 and the 54.3-65 MPa sear-sleeve window marked replaced, not deleted.
- Totals updated so the markdown, CSV and xlsx agree (read-back check of the xlsx).

## Rules
Stock parts only, no custom spring, no Amazon.de. Sourcing order Amazon.fr -> AliExpress -> French -> European.
Browser rules as HW-BUY: read-only, no sign-in, no cart, no account. Hand in `docs/handoffs/HW-LIST5.md`, plain summary
first and `## Decisions`.
