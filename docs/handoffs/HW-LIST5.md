# HW-LIST5: shopping list and bench sheet for the approved sear stop (2026-12-20)

**In plain words.** The shopping list now buys what the approved sear stop needs (Gabriel 12-19 ~20:55, "Yes, apply
all"). The sear spring is the stock 1.4 mm / OD 7 / 3-turn spring from the Amazon.fr listing B0CZYLVJ4M. That exact
variant is on the page at 28.58 € for a bag of 10, delivered free. The round 95A sear sleeve is replaced by a printed
Flexfill TPU 98A block. Its filament is not sold on Amazon.fr or AliExpress, so it comes from filament2print (Spain) at
26.26 €, shipping not read. A 3 mm 7075-T6 plate (2 × 100 × 100, Amazon.fr, 18.00 €) is the stock for the 2.5 mm
backer bar. The nut's 95A sleeve does not change. The bench sheet has a new §5 with SEAR-CAD's Part D items 7-10. The
sear-sleeve items and its 54.3-65 MPa window are marked replaced and kept in the file. The counted total goes from
130.80 € to **185.98 €**: order B 92.96, C 66.76 (shipping assumed, as before), new order F 26.26 (+ shipping, not read).

Files: `docs/procurement/SHOPPING_LIST.md`, `shopping_list.csv`, `make_xlsx.py` (order F added), the Excel copy
`OneDrive/PX2/SHOPPING_LIST_2026-12-14.xlsx` (rebuilt, every price read back against the CSV), and
`docs/trigger_hw/bench_sheet.md`.

## What changed
| Line | Before | Now | Source / label |
|---|---|---|---|
| P02 sear spring | 1.2 mm stock spring B0CM937H4G, bent, 198.6° jig, 0.71-0.80 kg at 7.0 mm, 17.66 € | stock 1.4 × OD 7 × 3 turns × 180°, variant page B0CZY5CYMH of listing B0CZYLVJ4M, bag of 10, **28.58 €** free delivery; S1 cut to 9.4 and S2 to 7.0, S2 opened to about 187° free; **0.72-0.76 kg at 9.4 mm on a 192.4° Ø3 jig** | price measured on the page 2026-12-20; band: my hand conversion of SEAR-CAD's 40.5-43.1 N·mm latch band (assumed spring data) |
| P07 Ø1.2 wire | optional fallback | **not needed** (kept as a marked row) | — |
| P33 printed stops | NutStopSleeve + SearStopSleeve (95A) | NutStopSleeve unchanged (54.3-143.5 MPa); **StopBlock98A** replaces the SearStopSleeve (struck through, kept) | SEAR-CAD 12-19 |
| P40 (new) | — | Flexfill TPU 98A 1.75 mm 500 g, filament2print, **26.26 €** (21.88 HT × 1.20) + shipping not read | measured 2026-12-20; the 20 % VAT is assumed |
| P41 (new) | — | 7075 T6 plate 3 × 100 × 100, 2 pcs, Amazon.fr B0D5CCXY71, **18.00 €**; faced to 2.5 for the BackerBar7075 | measured 2026-12-20; T6 is the seller's claim |
| P14 Ø3 stock | 3 × 24 for nut stop, sear stop, pin D | 2 × 24 (the sear stop dowel left the stop); pack and price unchanged | SEAR-CAD |
| P34 spacers | A 5.675 + B 0.525 | the coil is 5.6 mm long (was 4.8), so the two spacers are 0.8 mm shorter together; SEAR-ASM sets the split | arithmetic on SEAR-CAD's coil |

Bench sheet: an intro note, §2 step 3 (old 198.6° spring jig) and step 5 (sear sleeve and its dowel) marked replaced.
Row 0b's 54.3-65 MPa sear-sleeve window and row 0c's sleeve and jig checks are also marked replaced. Test 8 now names
the 98A block. New §5 holds items 7 (98A coupon, E_c 40.3-200 MPa = 806-4 000 N at 0.8 mm on 100 mm²), 8 (spring
cocking check, latch closing 40.5-43.1 N·mm), 9 (bar and block fit, ≥ 80 % blue) and 10 (first 20 shots).

## Decisions
1. **Variant read on the page, not assumed.** The listing B0CZYLVJ4M opens on its 1.4 × 10 variant. Its variant table
   has "1.4x7mm 3 Laps (180 Degrees)" as B0CZY5CYMH, and that page shows 28.58 €. The link points at the variant so
   Gabriel can't pick the wrong one. Alternative: link the parent page as SEAR-CAD did, but it opens on the wrong size.
2. **The new P02 acceptance keeps the old kitchen-scale method.** The spring sits on a Ø3 rod jig and is weighed on the
   kitchen scale, as before. The new numbers: S1 9.4, a 192.4° jig, 0.72-0.76 kg. A Part D item 8 check in the
   crossbow follows. The alternatives were the in-crossbow check alone, or "next stock spring up" only. Why the jig:
   - The stock 180° legs need S2 opened about 7° to give the 5° of preload, the same hand step as the old spring.
   - The jig catches a wrong spring before the crossbow is opened.
   - The installed angle at S1 9.4 is 192.4° (`spring_s18.json` nominal). The 192.0° the spec quotes is the S1 9.3
     corner of the same file.
   - The jig is sensitive: 1° is 0.14 kg against a 0.04 kg band, and the sheet says so.
3. **Flexfill 98A at filament2print (European, rank 4).** Rank 1 to 3 were checked first: Amazon.fr has no Fillamentum
   spool, AliExpress has none, and 3DJake.fr is sold out. I kept the brand because SEAR-CAD's 98A moduli are for
   Flexfill. Another 98A brand would only be safe after the same coupon test.
4. **7075 stock: a 3 mm plate faced to 2.5.** No 2.5 mm 7075 is sold on Amazon.fr: the listings checked offer 1.5, 2
   and 3 mm. The 3 × 100 × 100 pair stating T6 is the smallest, cheapest buy. A 2 mm plate is too thin. The line says
   to skip it if Gabriel has a 7075-T6 offcut.
5. **P40 counts in the totals with shipping marked "not read".** The item price was read on its page. The France
   shipping rate under 99 € was not shown, so the order total says it may be low, and so does the Excel note.
6. **Replaced text is struck through, not deleted**, so the history stays readable (acceptance).

## Not done / open
- The 98A coupon needs up to 4 kN at 20 % squeeze. The §4 crane scale reads about 2.9 kN, which covers the low end
  (806 N). A reel stiffer than about 147 MPa needs a stronger rig to confirm the 200 MPa top. The sheet says so.
- Shipping for order F is to be read at checkout.
