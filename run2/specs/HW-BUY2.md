# HW-BUY2: shopping list, second pass (Gabriel 12-14)

His words: "I need a second pass on the shopping list.
- no Amazon.de
- sear roller : I thought it was a bearing, wouldn't it be easier ?
- If I'm going to cut dowels, might as well buy only one length if it's cheaper
- screws : only list them, since I have a lot of screws set already
- safety bolt, found no source : that's to be fixed in design and CAD by replacing with something that can be sourced.
  I'm not ordering a dowel as a custom made part.
Overall since this is a hobby project, try to make my life easier and save me money."

Start from main's `docs/procurement/` (HW-BUY) and keep its format, its rules (research only, no carts or accounts,
"France" only in files, prices VAT-included with shipping) and its source order (Amazon.fr → AliExpress → French site →
European site).

## Changes
1. **No Amazon.de.** Move P16 (and anything else on .de) to Amazon.fr, AliExpress, Schraubenluchs (already in order C) or
   a French site, whichever is cheapest in total, counting the shipping saved by dropping an order.
2. **Dowels: one length per diameter, cut to size.** For each diameter, find the cheapest way to cover every length on the
   list: usually one pack of the longest needed length (or a longer stock length), cut and ground. Check the totals:
   pieces per stock length, saw kerf plus grind allowance (about 1 mm per cut), and the pack quantity. Compare the total
   cost against today's mix, and pick the cheaper. Keep hardened ground dowels (ISO 8734 / DIN 6325, m6) wherever the
   part is a pivot or carries load. Note any dowel too short to cut from the long one.
   Cutting a hardened dowel: say how (abrasive cut-off wheel, then a diamond plate for the face) in one line, so he
   knows it's doable at home.
3. **Screws: list only.** He has big screw kits. Make a separate "Screws (from your kits, not to buy)" table: size,
   length, head, grade where it matters (the two M4x12 countersunk 12.9 for the tensioner, the M2.5x16 12.9 clamp),
   quantity, and where each goes. Remove the screw kits and screw packs from the orders and the totals. Keep the
   special ones he likely doesn't have (a cone-point M2 set screw, for example) as a short "maybe" list, priced but
   marked "check your kits first".
4. **Sear roller and safety bolt** are being redesigned in their own tasks (SEAR-BEARING, SAFE-SOURCE). Keep their lines
   with "being redesigned for stock hardware; see SEAR-BEARING / SAFE-SOURCE" and leave them out of the totals. Those
   tasks update the list when they finish.
5. **Save money and effort everywhere else.** Look again at every line: a cheaper pack, a smaller quantity, merging two
   lines into one stock item, dropping an order by moving its lines elsewhere. Note each saving.

## Added 12-14 08:40: no precision work on hardened parts
Gabriel: "especially me having to make or modify precision hardened stuff: that's not really in my abilities" (now
in DESIGN_LOCK, hobby hardware). For dowels: a rough cut is fine where the length isn't critical (a pin in a through
hole). Where today's list says "ground to" a precise length, buy the stock length that fits as is, or say which CAD
hole depth or part would have to change so that a stock length fits, and list it for HW-SIMPLIFY. Don't tell him to
grind a hardened part to a tolerance. The needle grinding (S9) and the roller now belong to SEAR-BUSH: leave them out
of the totals.

Refined 12-14: garage cutting and sanding of hardened steel is fine (about ±0.1 mm, a few parts, see DESIGN_LOCK).
So cutting and sanding a dowel to a length with ±0.1 is OK; tighter than about 0.05 mm, or a batch of tiny parts to size, is not.

## Hand in
- The updated SHOPPING_LIST.md / shopping_list.csv / TOOLS_LIST.md / tools_list.csv, with a short "What changed (second
  pass)" section at the top, showing old vs new totals.
- Regenerate the Excel version: C:/Users/gabri/OneDrive/PX2/SHOPPING_LIST_2026-12-14.xlsx. Same sheets, plus a "Screws
  from kits" sheet. Check every price against the CSV after writing.
- Browser: the same rules as HW-BUY (the built-in pane first, or Claude in Chrome if it's connected; read only). Where a
  price can't be read, write "price not read" with the link.
- docs/handoffs/HW-BUY2.md: a plain summary first, then ## Decisions.
