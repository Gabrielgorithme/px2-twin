# Audit HW-BUY3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T09:25:17+01:00, branch `run2/HW-BUY3`.

I checked HW-BUY3 and it passes with two notes. Nothing blocks.

**What I verified**
- **Arithmetic:** every total recomputes from the line prices in `docs/procurement/aliexpress_check.csv`:
  - cheapest basket that states hardness and m6: 23.59 + 28.19 + 27.39 + 11.88 = 91.05 €
  - basket with the fewest cuts: 23.59 + 9.39 + 28.19 + 37.59 + 11.88 = 110.64 €
  - cheaper listings that state no tolerance: 10.99 + 12.69 + 12.69 + 2.87 = 39.24 €
  - mixed basket (Ø3 from AliExpress, the rest from order C): 35.47 + 10.94 + 10.49 + 20 = 76.90 €, which saves 0.35 €
  - order C stays at 57.25 + 20 = 77.25 €, and the total for all orders stays at 202.27 €.
- **Acceptance line 1:** each order-C line (P10, P12–P17), plus the Amazon P11 line, has a link, the listing's text, the variant, pack, price, shipping to France, delivery time and date seen.
- **Acceptance line 2:** the switch is rejected because it isn't clearly cheaper. The load-bearing pins stay hardened ISO 8734 m6. A listing that claims ISO 8734 m6 but states HRC 38-46 is rightly rejected: ISO 8734 means 550-650 HV, about 52-58 HRC. Listings that state hardness but no tolerance are rejected the same way HW-BUY2 rejected QUARKZMAN.
- **Decisions:** none lowers a margin or changes a part. Keeping order C disturbs nothing.
- **Labels:** the m6 and hardness claims are labelled as the seller's, and the handoff says Starflash's m6 comes from the title only. The three facts the builder wants recorded match the files they name.
- **Excel:** I regenerated it into the scratchpad. The read-back check passed: 18 AliExpress lines, every price matches the CSVs, and the total is unchanged.
- **Read-only paths:** nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`.
- **Not checked:** I didn't re-read the AliExpress pages, so the prices themselves rest on the builder's reading.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The '16 cuts to 9' count in the handoff (13 Ø3 + 1 Ø5 + 2 Ø6 grinds) is not the same total as the 18-cut dowel table in SHOPPING_LIST.md, which also counts the Ø1/Ø1.5/Ø2 cuts. A one-line note on what the 16 covers would avoid confusion. It does not affect the decision.",
    "AliExpress prices could not be re-read by the auditor (no browser session). The decision stands on any plausible error: order C is 13.80 EUR cheaper than the only basket that states hardness and m6."
  ],
  "summary": "Recomputed every basket total (91.05, 110.64, 39.24, 76.90) and order C (77.25) from the CSV, checked the rejections against the hardness and m6 rule, regenerated the Excel (read-back passed) and confirmed no read-only paths changed. Order C kept correctly, nothing to build changes: PASS-WITH-NOTES."
}
```
