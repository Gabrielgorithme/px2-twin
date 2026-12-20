# HW-LIST6: shopping list for the HSS backer flat and the Koyo cam bearing (Gabriel 12-20 ~09:05)

Added 2026-12-20 by the coordinator. Tier 2, `needs_sw: false`. No CAD change. **Buy nothing.**

## Why
Two answers of Gabriel's, 12-20 ~09:05:
- "Steel bar + new slot (Recommended)" (`run2/lock/7_order_and_later.md`): the sear's backer bar becomes a bought
  hardened HSS flat 2.0 x 4.0 mm, cut to 14.8 mm (SEAR-MARGIN handoff "The change", item 1; CAD by SEAR-BACKER).
- "Re-shape + Koyo (Recommended)" (`run2/lock/2_build.md`): the cam needle bearing is the Koyo (JTEKT) HK0608
  (C0 1950 N, u 0.886 at the 190 gr shot, simulated load / catalogue rating) instead of the SKF HK 0608 (C0 1730 N,
  u 0.999). The SKF ones are already bought.

## Job (docs/procurement/SHOPPING_LIST.md, shopping_list.csv, the Excel via make_xlsx.py)
- **Add the HSS flat**: "HSS flat bar / lame HSS" 2 x 4 mm, the stock length on offer (e.g. 200 mm), enough for the two
  14.8 mm bars plus spares (one per build; a few spares for the abrasive cut). Real listings with price, pack, grade and
  hardness if stated, sourcing order Amazon.fr -> AliExpress -> French -> European (SEAR-MARGIN saw a 2 x 4 listing on a
  search page only: open and read it). Its line says how it is cut (abrasive disc, 14.8 +-0.1 mm, edges stoned) and
  which part it makes (the backer flat, SEAR-BACKER). Pass the grade / hardness you read to HSS-FATIGUE through the
  handoff.
- **P41 (7075-T6 plate 3 x 100 x 100 for the BackerBar7075, HW-LIST5)**: marked not needed for the backer (replaced by
  the HSS flat, Gabriel 12-20), not deleted; out of the totals unless another part uses it (check, and say).
- **P30 cam bearing**: the Koyo (JTEKT) HK0608 becomes the line to buy (C0 1950 N, u 0.886), with its sources (the
  123roulement quote ref HK0608-JTEKT already noted, and any other real listing of a genuine Koyo / JTEKT HK0608;
  unbranded AliExpress HK lots are not Koyo). The **SKF HK 0608 stays listed as bought, kept as the spare** (u 0.999),
  not deleted. Update the u numbers, the order D text and the assembly note where they name the build bearing.
- Totals updated so the markdown, CSV and xlsx agree (read-back check of the xlsx); a line whose price cannot be read
  is listed as "needed, not counted" with why, as order D does today.

## Rules
Read-only browsing (HW-BUY rules): no sign-in, no cart, no account, no quote request sent. Stock parts only, no
Amazon.de. Handoff `docs/handoffs/HW-LIST6.md`, plain summary first and `## Decisions`.
