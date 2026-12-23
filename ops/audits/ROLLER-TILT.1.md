# Audit ROLLER-TILT #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T14:53:07+01:00, branch `run2/ROLLER-TILT`.

ROLLER-TILT passes with notes. I found no C1 defect.

- **Pressures:** I re-derived the line model separately and got the same values at 600, 408 and 331 N for all four tilts, to the MPa. At 600 N these are 890 / 1094 / 1246 / 1388 MPa.
- **Old case:** the stored TRIG-NOBLOCK comparison matches its nine values, and the aligned 890 MPa agrees with TRIGGER-FIELD's contact solve (888 MPa).
- **Geometry:** the saved block and sear in his CAD folder have the hashes the handoff names. The 8.75 mm cheek span reads back from the sear STEP.
- **Latch:** all 24 stored runs latch and release. The recorded shifts match the table, and their direction matches TRIG-NOBLOCK's.
- **Verdict:** it follows D4, as the spec requires, and the handoff states what D4 assumes. The branch changes only the task's three files, with no test, limit or CAD edits.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "docs/trigger_hw/bench_sheet.md tests 3 and 8: add an explicit check that the roller's contact line on the R4 block is even across the 5.4 mm width after the 50 endurance cycles, and say what to do if it is still heavier at one end (re-seat or re-face the block). Why: u 0.838 at 600 N holds only if the line beds in evenly; if flow stops once the end is down to the limit, it stays at about 1063 MPa (u 1.00) from 0.58 mrad of tilt, and the typical assumed tilt is 1.0 mrad."},
    {"severity": "follow_up", "text": "Sear roller bush (drill bush cut to 6.0, bench sheet section 2 step 4): state a minimum length and a maximum edge break, for example at least 5.9 long with breaks of 0.3 or less. Why: the 0.85 target on the block has only 0.012 of room even with a perfectly even line; 5.9 long with 0.4 breaks gives 916 MPa, u 0.862 at 600 N."},
    {"severity": "info", "text": "The tilt sum (1.0 typical, 1.94 mrad worst) rests on assumed 0.005 mm wanders and an estimated block taper. Play in the needles and axle holes, which would let the roller align itself, is not credited, so the before run-in pressures lean to the safe side."},
    {"severity": "info", "text": "The 24 latch runs were checked from the stored json and the raw row count, not re-run. The shifts have the same sign and size as TRIG-NOBLOCK's on the R6 block."}
  ],
  "summary": "Re-derived the Hertz/tilt table independently (all 12 before run-in pressures match to the MPa), checked block and sear CAD hashes, the 8.75 mm span, the old-case reproduction, the dent geometry and the stored latch shifts.\nThe verdict follows D4 as the spec requires, with its even-line assumption stated; no limit, test or CAD changed. Pass with two bench follow-ups."
}
```
