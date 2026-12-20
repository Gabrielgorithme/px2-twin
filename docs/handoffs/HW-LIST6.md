# HW-LIST6: shopping list for the HSS backer flat and the Koyo cam bearing (2026-12-20)

**In plain words.** The shopping list now follows Gabriel's two answers of 12-20 ~09:05.

The sear backer bar is a bought hardened-steel strip:
- **HSS flat 2 x 4 x 200 mm**, one strip from Amazon.fr, **19.26 €**, free delivery shown.
- It is cut to 14.8 mm with an abrasive disc and its edges are broken on a stone. One strip gives about 12 bars.
- No Amazon.fr 2 x 4 listing states the steel grade or the hardness.

The 7075 plate bought for the old aluminium bar (P41) is no longer needed. Its row stays, marked, and it is out of the
totals.

The cam bearing to buy is the **Koyo (JTEKT) HK0608**, two of them:
- It carries the 190 gr shot at 0.886 of its rating (simulated load / catalogue rating).
- Its only source on his list is 123roulement, as a quote with no price shown.
- The four SKF HK 0608 already bought are kept as the spares (0.999 of their rating).

The counted total goes from 185.98 € to **187.24 €**: order B goes from 92.96 to 94.22 €, and C and F are unchanged.
Nothing was bought, put in a cart or signed into, and no quote request was sent.

Files:
- `docs/procurement/SHOPPING_LIST.md` and `shopping_list.csv`: P42 added, P41 marked, P30 changed to the Koyo, P30S added
  for the SKF spares, P33's text now names the HSS flat.
- The Excel copy `OneDrive/PX2/SHOPPING_LIST_2026-12-14.xlsx`: rebuilt with `make_xlsx.py`, every price read back
  against the CSV, order B 94.22 and grand total 187.24.
- `docs/trigger_hw/bench_sheet.md` item 9: the bar is now the HSS flat P42, 14.8 ± 0.1.

## What changed
| Line | Before | Now | Source / label |
|---|---|---|---|
| P42 (new) | — | HSS flat 2 x 4 x 200, 1 strip, Amazon.fr B0H2GGGVBK (variant 2x4x200mm), **19.26 €**, in order B and the totals | price measured on the Amazon.fr search card 2026-12-20; the product page showed Amazon's robot check |
| P42 fallback | — | B0H29HLHPZ (VARNOK, seller HKliu-emarket, "2x4x200mm 1pc"), 29.61 €, page read: "acier rapide HSS", "haute dureté", origin China, no HRC | measured 2026-12-20 |
| P41 7075 plate | 18.00 € in order B | **not needed**, row kept, out of the totals; no other part uses it (git grep: only the backer bar, P33's text and bench item 9 named it) | — |
| P30 cam bearing | SKF HK 0608 ×4 "fallback", safety 0.96 / Koyo 1.08 | **Koyo (JTEKT) HK0608 ×2 to buy**, quote ref HK0608-JTEKT; C0 1.95 kN, Cr 2.34 kN read on the page; **u 0.886** | page measured 2026-12-20; u = 1728.6 N (MARGIN-SWEEP, simulated) / 1950 N (catalogue) |
| P30S (new) | inside P30 | the 4 SKF HK 0608 already bought (40.96 €, 12-14), **spares**, u 0.999 | 1728.6 / 1730 |
| Order D text, assembly note | SKF named as the build bearing, 0.91 / 1.03 | Koyo is the build bearing, u 0.886 Koyo / 0.999 SKF spare; dry fire C0/F 0.43-0.54 unchanged | — |
| Totals | B 92.96, all 185.98 | **B 94.22, all 187.24** (+19.26 − 18.00) | arithmetic; md, CSV and xlsx agree |

## For HSS-FATIGUE: what the listings say about grade and hardness
- Amazon.fr 2 x 4 listings: **no grade and no hardness stated.**
  - B0H29HLHPZ, page read: "acier rapide HSS", "haute dureté", "forgé à haute température".
  - B0H2GGGVBK: title only, "acier blanc HSS ... acier rapide".
- AliExpress, HenGreen Tools Store, item 1005009395738776: the title claims **"dureté HRC 66-69"**, and it has a
  2mmx4mmx200mm SKU. One buyer review says: "La dureté HRC n'est pas respectée. Mesurée à 60 pour 66-69."
- Other listings of the same family on eBay claim HRC 60-62 or 64-66. That comes from search results only, not opened.
- No listing names the grade (M2 / W6Mo5Cr4V2 is the usual one for these blanks: assumed).
- Take **HRC 60** as the floor that is backed by a measurement, and treat 62 (SEAR-MARGIN) as an assumption.

## Decisions
1. **P42 from Amazon.fr B0H2GGGVBK at 19.26 €, counted in the totals.** Its price comes from the search card, because the
   product page showed Amazon's robot check. I did not try to get around that check.
   - Alternatives: the VARNOK listing B0H29HLHPZ (29.61 €, page read), the 4-strip B0BQR1B1SL (24.99 €, search card), or
     AliExpress.
   - Why this one: Amazon.fr is first on his source list and sells the exact size. This is the cheapest single strip. The
     line says to check the 2x4x200mm variant in the basket, and it names the read fallback.
   - AliExpress, his rank 2, is cheaper: its default 2 x 3 SKU is 2.38 € + 3.72 € shipping. Its 2 x 4 SKU price was not
     read, because a captcha frame covered the selector and I stopped there, as the HW-BUY rule says. That listing's
     hardness claim is also contradicted by a buyer.
2. **One 200 mm strip.** One bar is needed per build, and the spec asks for two bars plus spares for the cut. About 12
   bars come out of one strip at about 1.2 mm kerf. The alternative was the 4-strip pack, but one strip is already plenty.
3. **Two Koyo to buy, not four.** The lock keeps the four SKF already bought as the spares. Two Koyo fit both cams, and
   a notchy cam takes an SKF spare (u 0.999, still within its rating) until another Koyo is at hand. The alternative was
   four Koyo, which would duplicate spares he already has.
4. **P30S is a new row for the bought SKF**, under "Already on hand", and the SKF is not deleted. That keeps P30 as the
   single "to buy" line, and the 40.96 € already spent stays visible. The alternative was to keep both makes in one row,
   which is what made the old row unclear.
5. **P41 is out of the totals, kept as a marked row.** The git grep shows nothing else uses it. It stays listed as
   spare 7075 stock if he buys it anyway.
6. **Bench sheet item 9 is updated in place** so that it does not tell him to fit the 7075 bar from P41. It is a
   one-line change: the bar, its length 14.8 ± 0.1 and the 4.05 x 2.05 slot. The rest of the item is unchanged, and
   SEAR-BACKER owns the fit check itself.

## Not done / open
- The Koyo price: quote only (123roulement "Demander un devis", and the same at 123bearing.eu). There is no genuine Koyo
  HK0608 with a price on Amazon.fr, AliExpress or a European shop found. Outside his list: Rodavictoria USA lists a
  "Koyo (JTEKT) Germany HK0608" with no price shown, and MRO Supply (USA) shows 4.79 USD in a search snippet.
- The P42 price is from the search card: confirm the 2x4x200mm variant in the basket.
- Whether delivery is free on P42 beyond a first order was not read: the card says "Livraison GRATUITE ... pour votre
  première commande".
