# Audit HW-LIST6 #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T10:45:58+01:00, branch `run2/HW-LIST6`.

I recommend **PASS-WITH-NOTES** for HW-LIST6. All the numbers check out, Markdown, CSV and xlsx agree, and no protected file was touched.

- **Totals:** I re-added order B from the CSV rows counted in the totals: 94.22 €, with P41's 18.00 € out and P42's 19.26 € in. With C (46.76 € + 20.00 € shipping assumed) and F (26.26 €), the counted total is 187.24 €.
- **xlsx:** I opened the workbook in OneDrive (rebuilt 12-20 10:43). Its Orders sheet has B at 94.22, and its grand-total formula gives 187.24. Rows P30, P30S, P41 and P42 are there and match the CSV.
- **Bearing loads:** 1728.6 N on the cam axle (simulated, from MARGIN-SWEEP) / 1950 N gives 0.886 for the Koyo. The same load / 1730 N gives 0.999 for the SKF. Both are labelled as simulated load over catalogue rating.
- **HSS flat:** 2.0 x 4.0 mm in the 4.05 x 2.05 slot, cut to 14.8 ± 0.1 mm against the 15.0 mm room. That matches SEAR-MARGIN and the 12-20 lock entries. One 200 mm strip at about 1.2 mm per cut gives about 12 bars.
- **Rows kept, not deleted:** P41 is marked not needed and left out of the totals. The bought SKF bearings are kept as spares (row P30S). The order D text, the assembly note, P33's text and bench sheet item 9 all name the new parts.
- **Recorded facts:** each one matches the file it names and is labelled correctly.
- **Decisions:** none of them lowers a margin. Buying 2 Koyo with the 4 SKF as spares follows the lock's "SKF kept as the spare".

Nothing blocks. Three things are worth keeping in view:
- The P42 price comes from the Amazon.fr search card, because the product page showed a robot check. The 2x4x200 variant still has to be confirmed in the basket. It is clearly flagged, and a fallback listing (29.61 €, page read) is named.
- No listing states the steel grade or hardness. The handoff takes HRC 60 as the floor backed by a buyer's measurement and calls 62 an assumption. HSS-FATIGUE has to use that floor in its check at 408 N, where the bar is already near 0.94 of the fatigue line (estimate).
- The Koyo price is a quote with no price shown, so order D stays out of the totals.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "P42 price 19.26 is from the Amazon.fr search card (the product page showed a robot check); the 2x4x200mm variant must be confirmed in the basket. Flagged in the line, and the fallback B0H29HLHPZ (29.61, page read) is named.",
    "No listing states the HSS grade or hardness; HSS-FATIGUE should take the HRC 60 floor the handoff gives (backed by a buyer's measurement), not SEAR-MARGIN's assumed 62, since the 408 N fatigue check is already ~0.94 (estimate).",
    "Koyo HK0608 is quote-only (no price), so order D stays 'needed, not counted'; the grand total leaves out the build cam bearing's cost."
  ],
  "summary": "Checked the diff against the acceptance lines: re-added order B from the CSV (94.22, total 187.24), read the OneDrive xlsx back (B 94.22, grand-total formula 187.24, rows P30/P30S/P41/P42 present), checked u 1728.6/1950=0.886 and 1728.6/1730=0.999 against MARGIN-SWEEP and the 2_build lock, the 2x4 / 14.8 mm / 4.05x2.05 geometry against SEAR-MARGIN, and that nothing under run2/, ops/, CLAUDE.md or .gitattributes changed. All consistent and correctly labelled: PASS-WITH-NOTES."
}
```
