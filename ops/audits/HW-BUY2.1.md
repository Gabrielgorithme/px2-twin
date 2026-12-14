# Audit HW-BUY2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T08:38:43+01:00, branch `run2/HW-BUY2`.

I checked last round's single blocker, K17, plus the changes since then (`f8dd445c..HEAD`). It is fixed in every place it appeared.

- **Markdown and CSV files:** K17 now reads "10.9 or better (AS-SIZE-FE)" in the `SHOPPING_LIST.md` table, `screws_from_kits.csv` and the F07 line of `shopping_list.csv`. The F07 note now carries the AS-SIZE-FE margins in place of "no strength case quoted". The old A2 pack B0DFYNH9BL is kept only as the first-pass record, labelled "wrong grade, do not buy".
- **Excel file:** it isn't in git. I opened `C:/Users/gabri/OneDrive/PX2/SHOPPING_LIST_2026-12-14.xlsx`, saved 08:24, the same time as HEAD. The "Screws from kits" sheet has K17 at 10.9 or better with the 12.9 link B0GYPYBN1K. The Parts sheet F07 text matches the CSV. The Orders sheet shows the maybe total at 61.57.
- **Margins traced:** 1.31 / 1.07 at 5 kN and 0.92 at 8 kN appear in `docs/established/AS-SIZE-FE.md` line 5, labelled hand / assumed. The recorded fact uses the same label.
- **My own checks:**
  - Maybe total: 52.20 − 6.42 + 15.79 = 61.57 €, which is correct.
  - A2-70 against 10.9: the yield ratio is 450/940 ≈ 0.48, so the margins become about 0.51–0.63. That supports the "about 0.5–0.6" written in the files.
- **Protected files:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "AS-SIZE-FE sized this joint at 0.92 in 10.9 at 8 kN preload, so 10.9 is still below 1 at the high preload. The 12.9 link the maybe list now points to is the better buy, and a later pass could say 'prefer 12.9' for K17.",
    "AS-SIZE-FE's hand check names the screw M6x16. K17 is M6x20 after DRY-FIX. Same thread and grade, so the margins carry over, but the source line says x16.",
    "The K17 price of 15.79 € is the listing's default-variant price, not the M6x20 one. It is correctly labelled assumed and sits outside the totals."
  ],
  "summary": "Checked the previous blocker (K17 grade) in SHOPPING_LIST.md, both CSVs and the regenerated OneDrive xlsx (opened with openpyxl): all say 10.9 or better with the 12.9 link. The margins match AS-SIZE-FE.md line 5 and the maybe total 52.20-6.42+15.79=61.57 adds up; no protected files touched. PASS-WITH-NOTES."
}
```
