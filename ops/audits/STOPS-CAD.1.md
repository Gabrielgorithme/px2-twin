# Audit STOPS-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T05:01:40+01:00, branch `run2/STOPS-CAD`.

The latest round passes with notes. This round's change is only the merge of `main`, and nothing in it produces a wrong part, a wrong number or an unsafe mechanism.

- **Dowel table in `docs/procurement/SHOPPING_LIST.md`:** the new totals add up. Cuts are 1 + 1 + 2 + 12 + 1 = 17, and the cost is 7.40 × 3 + 35.82 + 10.94 = 68.96 EUR. The table now agrees with the P14 row (12 of 500 pieces) and the P12 row (4 × 10), and with `shopping_list.csv`.
- **The merge kept `main`'s cam bearing changes:** the Ø6 row is still "none, needle rollers", and the CSV differs from `main` only in the P02, P11, P14, P33 and P34 lines.
- **No protected file changed:** comparing the branch to `main`, nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` differs. The changes to those files in this round's diff all came in from `main`.

**SolidWorks not re-checked:** the SolidWorks connection timed out, so I did not open the CAD again. The previous round's read-only check (zero rebuild errors, mates intact, backup verified) is what covers it.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The recorded superseded fact gives the wrong reason for the 18 -> 17 cut change. Main's Ø3 row already listed 24 (3), from HW-BUY2, so the cut drops because the Ø3 x 10 count fell from 5 to 4. Main's 79.45 EUR total was also stale: HW-LIST4 set the Ø6 row to 0 but never re-added the column, which already summed to 68.96. Both new numbers are right; only the wording 'three Ø3 x 24 added by STOPS-CAD' is loose, and it changes nothing that gets built or bought.",
    "Several PX2 CAD files (PX2.SLDASM, A. Handles, the slider plates, PlateArm, StopPin2x24, BoltHold parts) were saved after this branch's last CAD save at 17:05 on 12-15. This fits the later PLATE-FIX and SAFE-GLUE edits. The SolidWorks connection timed out this round, so the stop bosses and sleeves were not re-checked in the live CAD. Worth one quick check in SEAR-CHK or the next CAD task.",
    "Previous-round notes still apply: the stop angles in the latch rows are TRIG-STOPS design values, the SearSpring vs trigger pose after the +2.575 mm y move was not swept, and spacer B is trimmed at assembly."
  ],
  "summary": "Round 2: this round's delta is only the main merge. Checked the shopping-list merge (17 cuts and 68.96 EUR add up, HW-LIST4 lines kept, CSV agrees) and that no protected file changed. The SolidWorks connection timed out, so the previous round's CAD check stands. PASS-WITH-NOTES."
}
```
