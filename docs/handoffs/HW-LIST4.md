# HW-LIST4: cam bearings and axles on the shopping list (2026-12-15)

## Plain summary (for Gabriel)

- **No Koyo HK0608 can be bought from your sources, so the list has SKF HK 0608 as the fallback:** 4 (2 for the cams
  + 2 spares), 10.24 € each = **40.96 €**, at 123roulement.com (order D, already needed for the trigger needles). Price
  and stock (15) were seen on 12-14 by the cam-bearing research; the shop refused automated reads on 12-15, so check
  them in the basket. SKF rates it at C0 1.73 kN, 5 % above INA's 1.65 and 11 % under Koyo's 1.95.
- **Where Koyo was looked for (12-15, in your order):** Amazon.fr could not be read (503) and no Koyo HK0608 shows in
  search results. AliExpress shows no Koyo HK0608 at all, only unbranded "HK series" lots at 1.51-3.19 €. I did not
  take those: nobody can say what they are, and a marketplace "Koyo" would likely be a fake. 123roulement (a French
  bearing dealer) lists HK0608-JTEKT on quote only. No European shop with stock was found. The only stocked Koyo
  seen was MROSupply in the US (4.79 USD), which is not on your list.
- **To get the Koyo anyway:** ask 123roulement for a quote on HK0608-JTEKT when you place order D. Confidence: high
  that it is genuine (a bearing dealer, the maker's ref). If the quote is fair, take 4 Koyo instead of the SKF.
- **Cam axle (P17) is now the NRB 6 x 25 needle roller you named,** in order D, 4 (2 + 2 spares), price not read. It
  must not be longer than about 25.1 mm (the axle end sits 0.1 mm from the clamp's blind-bore floor), so don't take
  a 6 x 25.8. The 6 x 26 dowel pack is out of order C: **77.25 → 66.76 €**. Grand total of the counted orders
  196.74 → **186.25 €**, plus order D (now including the 40.96 € of bearings).
- **"Already fitted" wording is gone:** the "Already on hand" P30 row, the CSV's "on hand (you have them)" and the
  assembly note "already pressed in the cams" are replaced. The assembly note now says how to press the cups into the
  new cams, and the inspection rule says "turn the 6 mm needle-roller axle".
- What the bearing does at a shot (E37, 154 gr, about 1.9 kN per cam, `simulated` FE-1212): static safety SKF 0.91,
  Koyo 1.03, INA 0.87, against 3 asked by Schaeffler. In a dry fire it is 0.43-0.54. Below 1 the needles dent the axle
  and cup slightly. Nothing breaks, but the pivot can get notchy, which the inspection rule and spares cover.
- Excel regenerated (`OneDrive\PX2\SHOPPING_LIST_2026-12-14.xlsx`) and read back: every price matches the CSVs, no
  "you have them" / "already fitted" / "already pressed" left. BOW-PAPER handoff §1 has a short "Correction (12-14)" note.

## What changed

- `docs/procurement/shopping_list.csv`: P30 (purchase, order D, SKF fallback for Koyo, 40.96), P17 (NRB 6 x 25,
  order D, not read), P32 wording (needle-roller axle).
- `docs/procurement/SHOPPING_LIST.md`: "What changed for the cams (HW-LIST4)" section, totals, order C (P17 out),
  order D table (P30, P17 in), dowel-stock table (Ø6 row), S4, Already on hand (P30 out), assembly note.
- `docs/procurement/TOOLS_LIST.md`, `tools_list.csv`: T01 Ø6 reamer is for the cam axle bores; T10 no longer faces P17.
- `docs/handoffs/BOW-PAPER.md`: correction note at the top of section 1.
- No CAD change. No browser tool was available in this session; the sources are web search results and plain page
  reads (AliExpress search page read, 123roulement / RS / Amazon refused).

## Decisions

1. **SKF HK 0608 as the bought fallback, not INA.** Alternatives: INA HK0608 at 123roulement (6.40 €, C0 1.65), or SKF
   at RS (about 6.30 €, search snippet only). SKF at 123roulement: +5 % C0 for 3.84 € more each, and the order D shipping
   is already paid. RS would add a separate order and its price was not read on a page. Both brands are under 1 at the
   shot, so this is a small gain. INA would save 15.36 € on the 4.
2. **2 spares of each (bearing and axle).** The inspection rule replaces a notchy cup or axle, and a dry fire is
   expected to mark them. At about 10 € each, with shipping already paid, spares avoid a second order.
3. **P17 bought, not assumed on hand.** Your note says the cam axles are NRB-6X25 needles. Nothing says you have spare
   ones beyond the old prototypes, so they are listed (cheap). Strike them if you have 2 already.
4. **Order C kept at Schraubenluchs** although, without the Ø6 pack, the HW-BUY3 AliExpress (Starflash) basket for
   Ø3 + Ø5 would be 63.66 € against 66.76 € if the store charges one shipping. The 3.10 € gap is inside the uncertainty
   (order C's 20.00 € shipping is assumed), and the M2.5 rod P29 is planned for order C. Noted in the list.
