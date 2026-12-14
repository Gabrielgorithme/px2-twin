# HW-BUY3: the German dowel order (order C) against AliExpress (2026-12-14)

## Plain summary

- **Old vs new total: 202.27 € → 202.27 €. Order C (Schraubenluchs.de, 77.25 €) stays.** AliExpress comes first in
  your source order, so every order-C line was priced there. The cheapest AliExpress basket that states both
  hardness and m6 costs **91.05 €** delivered, 13.80 € more than order C. The basket with the fewest cuts costs
  **110.64 €**.
- **Only one listing states both HRC58-62 and m6:** Boutique Moule Starflash,
  https://fr.aliexpress.com/item/1005012898129491.html ("GCr15 HRC58-62 ... précision m6").
  - It sells packs of 100 (20 for 50 mm and longer), so the small German packs win: 3 x 40 23.59, 5 x 50 (20 pcs)
    28.19, 6 x 50 (20 pcs) 27.39, + 11.88 shipping.
  - It does sell the exact lengths 3 x 10 (9.39) and 6 x 25 (37.59). They would cut the work from 16 cuts to 9 for
    about 33 € more than order C. Not worth it.
- **Mixed answer checked:** Ø3 alone from Starflash costs 35.47 € delivered, against 35.82 € in order C. Order C is
  still needed for the Ø5 and Ø6 pins, so this saves 0.35 € and adds a third order and three weeks. Not taken.
- **Rejected listings:**
  - The cheap bearing-steel pins (3 x 40 10.99, 5 x 35 12.69, 6 x 25 12.69, shipping 2.87) state HRC58-62 but no
    tolerance.
  - One "ISO 8734, m6" listing states HRC 38-46 (5 x 35 5.19, 6 x 25 5.47). That is softer than ISO 8734
    (550-650 HV), and the listing contradicts the standard it claims.
- **Amazon.fr Ø2 dowels (P11, 7.40 € delivered) stay.** The m6 listing costs 6.59 + 11.88. The cheapest Ø2 x 24
  costs 7.01 delivered but states no tolerance. Ø1 and Ø1.5 were not searched.
- **Files changed:**
  - `docs/procurement/aliexpress_check.csv` is new: 18 lines with link, what the listing states, variant, pack,
    price, shipping to France, delivery, verdict and date.
  - `SHOPPING_LIST.md` gains a section, "AliExpress checked first", under order C.
  - `shopping_list.csv`: P14, P16 and P17 each get a one-line note.
  - `make_xlsx.py` adds an "AliExpress check" sheet and reads its prices back. The Excel file was rebuilt:
    `C:/Users/gabri/OneDrive/PX2/SHOPPING_LIST_2026-12-14.xlsx`. Read-back check passed.

Labels:
- `measured`: the AliExpress prices and shipping (2026-12-14, fr.aliexpress.com, EUR with VAT, "Le prix inclut la
  TVA"), read from the page's own price data for every variant in headless Chrome, no account.
- `measured, one case only`: shipping and delivery were read for one piece of each listing's default variant.
- `assumed`: one shipping charge per store when several variants are bought. If each line is charged its own
  shipping, the AliExpress baskets cost more, which leaves the decision unchanged.
- `assumed, as before`: the order-C shipping (20.00 €).
- `seller's claim`: "m6" and the hardness are what the listing says. Nothing was measured.

No spring, load, CAD or twin number changed.

## Decisions

1. **Order C is kept.** Alternatives, all priced in `aliexpress_check.csv`:
   - (a) all-Starflash basket: 91.05 €, 16 cuts.
   - (b) Starflash with exact 3 x 10 and 6 x 25: 110.64 €, 9 cuts.
   - (c) Ø3 from Starflash, Ø5 and Ø6 from order C: 76.90 €, three orders.

   The spec keeps a switch only if it is clearly cheaper. (a) and (b) cost more. (c) saves 0.35 €, which is not
   clear, and it adds an order and a 6-21 day delivery. Gabriel wants fewer orders.
2. **Every order-C pin counts as load-bearing, so a listing must state the tolerance.**
   - P10, P12, P13, P14 and P15 are covered by the lock's "every Ø3 dowel is hardened ISO 8734 m6" rule (section 4,
     12-04).
   - P16 carries the string load. TRIG-22 asks for a bending yield above 500 MPa.
   - P17 is a press-fit dowel in the cams.

   The bearing-steel listings that state only HRC58-62 are rejected, as HW-BUY2 did with QUARKZMAN.
3. **The HRC 38-46 "ISO 8734 m6" listing (Guobang) is rejected.** On strength alone it would likely carry P16:
   C45 at HRC 38 has a yield of about 1000 MPa (assumed), against the 500 MPa limit. With order C for Ø3 it would
   bring the basket to about 52 € (one shipping per store assumed). But:
   - its hardness is below the spec's 58-62 HRC bar and below ISO 8734 type A;
   - its text claims a standard it contradicts, so its m6 claim is not credible either;
   - it has 10 in stock per size.

   Keeping the drawn hardened dowel disturbs nothing.
4. **The "AliExpress check" is a new sheet in the same Excel file.** The order rows and totals are unchanged, so
   the existing sheets and the price read-back check stay as they were.

## How the prices were read

- Search pages render in plain headless Chrome (`--dump-dom`).
- Item pages load their variant prices on click. When variants were clicked in an automated Chrome, a CAPTCHA
  overlay appeared on the recommendations widget. It was not solved or bypassed, and clicking stopped there.
- Instead, the page's own first data response (`mtop.aliexpress.pdp.pc.query`) was captured on load, with no clicks.
  It carries `skuIdStrPriceInfoMap` (the price of every variant), `SKU.skuPaths` (diameter, length, pack and stock of
  every variant) and `SHIPPING` (fee, delivery days, ship from China).
- Descriptions were read from the listing's own description URL.
- The scripts are in the session scratchpad and are not committed. Playwright was installed in the venv
  (`python -m pip install playwright`) and drives the installed Chrome (`channel="chrome"`), so no browser was
  downloaded.

Tolerance in a picture: Starflash's description is all images. Its "m6" comes from the title only and was not
checked against the images.
