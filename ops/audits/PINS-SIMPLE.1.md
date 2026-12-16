# Audit PINS-SIMPLE #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T14:30:03+01:00, branch `run2/PINS-SIMPLE`.

I've finished checking the merge. **Verdict: PASS-WITH-NOTES.** The last audit passed with notes, and the only change since then is one merge of `main` (STOPS-CAD and TOY-PERF).

**Checked in the merge:**
- **Conflicts resolved correctly.** The shopping list keeps STOPS-CAD's work (stop sleeves P33/P34, the 17 dowel cuts, pin D at Ø3) and PINS-SIMPLE's removals (P19, P20, F03).
- **Order B total is right.** I re-added the nine lines: 9.08 + 17.66 + 21.99 + 7.55 + 8.00 + 7.40 + 7.40 + 6.29 + 6.95 = 92.32 €. All orders together come to 92.32 + 66.76 = 159.08 €.
- **Dowel table is right.** 68.96 − 7.40 = 61.56 €, since the Ø1 pin now comes from the P06 music wire.
- **CSVs are clean.** No duplicate IDs in `shopping_list.csv` (38 rows) or `screws_from_kits.csv` (20 rows). P35 is the sear-plate line, P33/P34 stay STOPS-CAD's printed parts, and K20 (the M2 x 10 pivot screw) is present.
- **The fact the builder wants recorded (sear-plate line P33 → P35) holds.** The CSV, the Markdown list and the handoff all say the same.
- **CAD reference is consistent.** `reference.json` loads, holds both STOPS-CAD's parts and the M2x10, and no longer has the old pivot dowel (only `2x10 Dowel-2`, the stop pin, remains).
- **No conflict markers, and no branch changes** under `run2/`, `ops/` or `.gitattributes`, and none to `CLAUDE.md`. The changes to those folders in the delta came from `main`.
- **CAD files are as they were.** The merge didn't touch them, so last round's CAD checks still stand: backup zip, saved arm part, the re-read after the save.

**Notes (nothing blocking):**
- The last round's wording note is still open. The K20 assembly note (`docs/procurement/SHOPPING_LIST.md:310-311`) still says the arm rocks about ±2.6°, the foot moves up to ±1.9 mm and the nearest part is 4.3 mm away. With the Ø2.0 H7 hole it is ±0.041 rad (±2.4°), ±1.8 mm and 0.64 mm (the stop pin).
- The dowel table's "112.71 → 79.45" doesn't add up from the figures around it (68.96 + 10.40 = 79.36). The headline figures 68.96 and 61.56 are right, so this is rounding or wording only.
- `reference.json` still has an entry for the e-clip, although the CAD log says it was deleted from `A. Handles` and the 12-16 CAD read doesn't contain it. This was already there before the merge. It weighs 0.04 g and has no sizing row, so it isn't material, but a later cleanup of the reference should drop it.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "docs/procurement/SHOPPING_LIST.md:310-311 K20 assembly note still says the arm rocks '±2.6° ... foot up to ±1.9 mm ... nearest part 4.3 mm away' (carried over from the last round); with the Ø2.0 H7 hole it is ±0.041 rad (±2.4°), foot ±1.8 mm, nearest part the stop pin at 0.64 mm. Wording only.",
    "Dowel cut-plan total '112.71 → 79.45' does not follow from the table (68.96 + 10.40 = 79.36); the headline values 68.96 and 61.56 (= 68.96 − 7.40) are correct. Wording or rounding.",
    "data/cad_sync/reference.json still holds DIN6799_EClip_2mm (source 'CAD-SYNC2-cosmetic') although docs/cad/PINS-SIMPLE.md says it was deleted from A. Handles and the 2026-12-16 pinssimple2 record no longer has it. Already there before the merge, 0.04 g, no sizing row; drop it at the next reference cleanup."
  ],
  "summary": "Checked only the change since the last round, a merge of main (STOPS-CAD, TOY-PERF): shopping list, CSV and reference.json conflicts resolved keeping both sides, order B re-added to 92.32 € (all orders 159.08 €), no duplicate IDs, P33→P35 fact consistent in CSV, list and handoff, Dowel-1 pivot gone from the reference, no branch changes under run2/ops/.gitattributes and none to CLAUDE.md. CAD untouched by the merge, so the last round's CAD checks stand; three wording or stale-entry notes, nothing that changes a part or a number."
}
```
