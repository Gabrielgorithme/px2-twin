# Audit BUILD-DOCS-FIX #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T08:53:42+01:00, branch `run2/BUILD-DOCS-FIX`.

The bench sheet and both shopping lists match the CAD export and the lock. I found no blockers, so this passes with notes.

- **Pins and spacers:** I read them back from the px2_2026-12-21 export. The nut stop and pin D are Ø3 × 24, pin C is Ø2 × 25, and the spacers are 4.975 / 0.425 mm. The builder was right to keep pin C at Ø2, against the spec's Ø3.
- **P29:** it is 8.8 only in both list files.
- **Item 8:** the roller lever is 11.005 mm, the latch strip 9.517 mm and the thread gap 0.278 mm. That gives 375-399 g for 40.5-43.1 N·mm. The pull direction and signs also hold.
- **Rest setting:** the strip widths reproduce at 6.430 / 6.362 / 6.328 mm for -0.80 / -1.00 / -1.10°. The bush table and the figures in section 3 match `tol_real.json`.
- **Nut gauge:** the gap formula and its limits are correct.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "docs/trigger_hw/bench_sheet.md tests 2b (spring in) and 9: change the ease distance from half of test 5's 517 N break (about 0.9 mm) to about 1.0-1.1 mm mid-groove. At 331 N the nominal break at rest -1.00 is 3.81-4.25 deg (tol_real.json), so half travel is 0.97-1.08 mm. At 0.9 mm the test stops at about 42-46 % of the travel, just short of the half-travel point where ledger #3 judges the self-hold; the old sheet said 0.9-1.1 mm."},
    {"severity": "follow_up", "text": "Rebuild Gabriel's Excel shopping list in OneDrive (docs/procurement/make_xlsx.py) after merge. The builder left it out of scope and the file there dates from 12-20, before this change, so it should still offer P29 as 'A2 or 8.8' with the A2 rod link and the 5.675 / 0.525 spacers. He could buy or print the wrong part from it."},
    {"severity": "follow_up", "text": "P29 (M2.5 core of the safety bolt, 8.8 only) has no shop. Find a source for an 8.8 rod, or a fully threaded M2.5 screw of grade 8.8 or higher with at least 32 mm of thread, before the safety bolt is built."},
    {"severity": "info", "text": "The rest strip sets the gap between sear pivot pin and release block, not the angle itself. With pivots or block off nominal, the true angle at 6.36 mm can differ from -1.00 by a few tenths of a degree. The error compensates: by TRIG-TOL-REAL's sensitivities, a low block or trigger pivot, or a high sear pivot, loses hold and also widens the gap, so the strip adds rest."},
    {"severity": "info", "text": "The spec asked for pin C at O3; the 12-21 export (StopPin2x24, O2 x 25 at B(-216, 13.2)) and the STOPS-CAD log both show O2. Keeping O2 is correct and is recorded in the handoff."}
  ],
  "summary": "Checked pins, spacers, item 8 lever, strips and thread gap, and the rest-strip widths independently on the px2_2026-12-21 export and saved release block; hand-checked the bush table, nut gauge and gram arithmetic, and section 3 against tol_real.json.\nAll acceptance lines are met and the recorded facts match their files; pass with three follow-ups (half-travel distance in tests 2b and 9, stale Excel copy, P29 source)."
}
```
