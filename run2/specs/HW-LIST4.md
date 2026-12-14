# HW-LIST4: cam bearings on the shopping list (Gabriel 12-14)

Gabriel 12-14: "There's no 'ones already fitted', they're fitted in the old prototypes, no new parts from this run are
machined. Add those Koyo ones to the excel for purchasing." The cam bearing research (docs/reviews/CAM_BEARING_2026-12-14.md)
picked Koyo (JTEKT) HK0608 (C0 1.95 kN, +18 % over INA, a true drop-in) and found it not in stock in the EU (123roulement
quote only).

- Add 2 x Koyo HK0608 for the cams (and 2 spares if the pack or price makes it sensible), with purpose and mechanism,
  sourced in his order (Amazon.fr → AliExpress → French → European, no Amazon.de). Beware counterfeit "Koyo" on
  marketplaces: prefer a seller that is a bearing dealer, and say how sure the source is.
- If no Koyo can be bought reasonably, the fallback is SKF HK 0608 (C0 1.73 kN; RS / Klium about 5-6 €) or INA HK0608
  (123roulement 6.40 €); list it with the reason.
- Fix any line that says the bearings are already fitted or "you have them": nothing from this run is machined yet.
- Regenerate the Excel via make_xlsx.py (read-back check). No CAD change.
Browser rules as HW-BUY: read-only, no sign-in, no cart, no account. Hand in docs/handoffs/HW-LIST4.md, plain summary first.

## Also (coordinator 12-14 15:35)
BOW-PAPER merged before two corrections reached it. Fix them in the list and add a short "Correction (12-14)" note at the
top of docs/handoffs/BOW-PAPER.md section 1 (don't rewrite the rest):
- the cam axles are NRB 6 x 25 needle rollers (Gabriel), not ISO 8734 dowels, so the 0.48-0.68 "on the dowel" figures
  don't apply; at the E37 design case with today's FE-1212 load (about 1.9 kN) the INA HK0608 is about 0.87, the Koyo
  about 1.03 (docs/reviews/CAM_BEARING_2026-12-14.md);
- P30 "HK0608 INA, 2 (you have them), no cost" becomes the Koyo purchase line (or the fallback);
- the inspection rule's "turn the 6 mm dowel" becomes "turn the 6 mm needle-roller axle".

## Added 12-14 17:30 from the queue review (docs/reviews/QUEUE_REVIEW_2026-12-14.md, model output, checked by the coordinator)
- P17 "6 m6 x 26, ground to 25" is stale: the cam axles are NRB 6 x 25 needle rollers. Fix the line (or remove it if
  the needle rollers are already listed).
