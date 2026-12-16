# Audit HW-LIST4 #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T01:29:52+01:00, branch `run2/HW-LIST4`.

I'm passing HW-LIST4 with notes (PASS-WITH-NOTES). Every number and claim checks out, and none of the notes would change a part, a pass/fail result or a margin.

**Bearing ratings and safety factors.** The C0 ratings in the list (INA 1.65 kN, SKF 1.73 kN, Koyo 1.95 kN) match `docs/reviews/CAM_BEARING_2026-12-14.md`. So does the shop line: SKF 10.24 € with 15 in stock at 123roulement, Koyo HK0608-JTEKT on quote only. My own hand check divides each C0 by the load of about 1.9 kN per cam, from the FE-1212 study (1798.5 N at E35, 2011.5 N at E40). That gives Koyo 1.03, SKF 0.91 and INA 0.87, the same as the list. Each one still fails Schaeffler's 3, as the earlier work had already accepted under the inspection rule.

**Prices and totals.**
- Bearings: 4 × 10.24 = 40.96 €.
- Order C without the Ø6 dowel pack: 35.82 + 10.94 + 20.00 shipping = 66.76 €, which is 10.49 € less, exactly the pack's price.
- All counted orders: 119.49 + 66.76 = 186.25 €.

**Acceptance lines.**
- Koyo is listed with where it was looked for, the "quote only" status and a confidence level. The SKF fallback is bought for a stated reason: no Koyo can be bought from Gabriel's sources.
- I searched the procurement `.md` and `.csv` files for "you have them", "already fitted", "already pressed" and "already in the real": nothing left.
- I opened the Excel file (`OneDrive\PX2\SHOPPING_LIST_2026-12-14.xlsx`, saved 12-15 17:34). Its P30 and P17 rows match the CSV and none of those phrases appear.
- The cam axle P17 is now the NRB 6 × 25 needle roller. Capping its length at about 25.1 mm agrees with the BOW-CAD handoff (the axle end sits 0.1 mm off the blind-bore floor).
- No file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched. The four decisions in the handoff work with the set margins and change little.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "P17: BOW-CAD's 0.015 mm end clearance to the LimbClamp R0.5 blind-bore fillet was computed with the old 6X25 pin's R0.5 end round. A bought ISO 3096 needle roller has its own end profile. Worth a 30 s look at the rollers when they arrive: a flat or barely chamfered end could sit a few hundredths off the floor. That is well below shop tolerance and does not affect function.",
    "The 25.1 mm max length is the conservative reading (0.1 mm clearance at the one end BOW-CAD quotes). Fine as written.",
    "The 'AliExpress check' sheet in the Excel file still lists HW-BUY3's P17 6x25 dowel offers (historical record). A one-line 'superseded by HW-LIST4: P17 is now an NRB needle roller' header there would stop a reader buying a dowel from it.",
    "The 123roulement price and stock (10.24 EUR, 15) are from 12-14 and were not re-read on 12-15. The handoff says so and tells Gabriel to check them in the basket. Good."
  ],
  "summary": "Checked the diff, each P30/P17 number against CAM_BEARING_2026-12-14 and BOW-CAD, the totals by hand (66.76, 186.25, 40.96), my own C0/P0 check (1.03/0.91/0.87 at 1.9 kN), and the regenerated Excel read back with openpyxl (rows match, no 'already' wording). Acceptance met, no C1 defect: PASS-WITH-NOTES."
}
```
