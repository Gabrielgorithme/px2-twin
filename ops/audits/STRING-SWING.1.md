# Audit STRING-SWING #1 — PASS-WITH-NOTES
Run 2, 2026-12-25T22:45:29+01:00, branch `run2/STRING-SWING`.

The verdict is PASS-WITH-NOTES. The string load, the guide check and the changed test pins all hold up, and nothing found would produce a wrong part.

**String load**
- I recomputed the 30 draws from `runs.json`. The peaks match the saved histories to 0.05 N, the value nine in ten stay under is 3080 N, and the range is 2296 to 3462 N.
- Dropping the draws that ended early or flew far back gives 3086 N, so the 3100 N is robust.
- The energy error is at most 0.17 J of 17.3 J. With the additions switched off, the recorded check gives the earlier model's numbers exactly.

**Cam neck and axle**
- The cam neck scales to 642 × 3100 / 2630 = 757 MPa, u 1.65. DRYFIRE-COUNT's own solve at 3130 N also gives 757 MPa.
- By hand, the free-leaning clamp gives about 2250 MPa, and scaling the earlier 1696 MPa to 4750 N gives 1776 MPa. Both match the builder's axle figures.

**Bolt guide**
- I cut sections through his current guide mesh. The bending section is 8.8 to 10 mm³, against 7.7 mm³ in the builder's beam, so the beam is on the safe side.

**Test pins**
- The flagged change (cams u 1.40 to 1.65) follows the higher load and no limit moved. No protected file was touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Rule 28: put the proposed row to Gabriel before it is written. At 3100 N the string is at u 1.00 on the lower assumed strength (3091 N), 1.12 at the highest draw (3462 N), and the bolt guide may yield in 4 draws of 30. 'String and cable may break, guide may bend' is a newly accepted consequence against 'no yield, no fracture', so it is his to accept. A break test of one finished cord would settle the string and cable."},
    {"severity": "follow_up", "text": "Plates and stowed carriage (MidPlateV2, IgliCoating, FrontLock, PlateSliderV3): the string's legs hit them in every draw, median about 480 N and up to 1830 N (runs.json deck_push_N), more than the guide's 1510 N. Only the README says so and no strength check was made. Do a one-line hand check of the part that takes the hit, or add these parts to the 'inspect after a dry fire' list."},
    {"severity": "follow_up", "text": "String thrown rearward: in draws 02 and 05 the slack string's centre goes back to x -246 and -233 mm at 53 to 59 ms, well behind the BoltHoldArm (about x -158), which the model does not contain. The README gives only the likely run's 3 mm gap. The 3100 N is unaffected (peaks are at 20 ms; 3086 N without these draws), but the arm and its spring can be struck and the string may reach the shooter's side. Check the arm and mention it in the dry-fire safety text."},
    {"severity": "follow_up", "text": "Cord replacement interval (500 shots or one year, and after any dry fire; assumed) exists only in docs/dryfire/swing/README.md and the handoff. Carry it to the string sheet Gabriel will use, because 5000 shots on one set of cords is not shown."},
    {"severity": "info", "text": "data/fe_fields/LeftCam and MirrorLeftCam dry_fire_5050N_cf1.json still carry the old caption 'string 2630 N, u 1.40' (two lines each) while the manifest says 3100 N, u 1.65. The handoff's 'every place' table misses them. Regenerate the captions at the next field export."},
    {"severity": "info", "text": "Neck permanent strain 0.40 -> 0.50 % compares two material curves. On DRYFIRE-COUNT's own curve it goes from 0.27 % after the first swing to 0.50 % after the second. 0.50 % is on one mesh density at 3130 N; the handoff says so."},
    {"severity": "info", "text": "The band's low end, 2296 N, is draw 07, which was cut at 30.6 ms. The lowest near-complete draw is 2490 N. This does not affect the design load."},
    {"severity": "info", "text": "The guide beam uses 12.3 mm4 / 1.6 mm (7.7 mm3). Sections cut from the current CAD mesh give 8.8 to 10 mm3 between the lugs, so the guide stresses are about 13 % or more on the safe side."},
    {"severity": "info", "text": "The changed browser pin in test_twin_honest.py::test_page_readouts ('cams u 1.65') was not run to completion by the builder or by me. The merge suite must confirm it."}
  ],
  "summary": "Recomputed the 30-draw statistics from runs.json and the saved histories (p90 3080 N, 3086 N on clean draws), the neck (757 MPa, u 1.65), the axle by hand (2250 and 1776 MPa) and the guide's sections from the current CAD mesh; the test pin changes follow the higher load and no limit moved.\nPASS-WITH-NOTES: the 3100 N load and its consequences hold; the string's hits on the plates and carriage, its rearward throw and rule 28's acceptance need follow-up."
}
```
