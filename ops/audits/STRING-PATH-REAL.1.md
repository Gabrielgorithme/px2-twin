# Audit STRING-PATH-REAL #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T19:16:12+01:00, branch `run2/STRING-PATH-REAL`.

The three "drawn line only" verdicts hold, and nothing blocks the merge. I found one recorded figure stated too broadly and fixed the wording myself in a four-line text commit. The builder's second fact, the 0.48° cable direction, should be read as "with the default 250 gr bolt".

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The recorded fact 'at most 0.48 deg off, at most 0.8 % of the cable's pull' holds only for the twin's default 250 gr bolt. My own run on p2_sized (viewer's answer, simulated) gives 0.58 deg at 190 gr, the design case, so about 1.0 % sideways. No verdict, margin or choice changes. Record the fact with '250 gr bolt'."},
    {"severity": "info", "text": "The handoff said the ring-down uses solved cable directions. With a bolt it does not: 27 of 133 ring-down samples at 250 gr carry a load direction more than 0.05 deg off, up to 0.42 deg, the same as the drawn line. results.json shows 0.215 deg because measure.py samples every tenth pose there. Corrected in the handoff text."},
    {"severity": "info", "text": "In a dry fire the drawn cable is further off in the ring-down: 1.20 deg, with the line passing 7.48 mm from the cam axle instead of 10.62 mm, so about 3 mm too deep. It is still only the drawn line: apart from the first ring-down sample (0.49 deg), the load directions there match the true tangent. The 1.20 mm depth in the first fact is the default bolt's figure."},
    {"severity": "info", "text": "The raw answer also draws the string too close to the slider plate while the nut closes: centreline 0.45 mm from the plate, under its 0.948 mm drawn radius. The handoff does not list it. The viewer's answer reads 1.336 mm there, so the verdict is unchanged."}
  ],
  "summary": "Checked the three verdicts against results.json, measure.py, the viewer code and CAR-W / STR-HAND. By my own runs and hand checks: eye to screw head 0.77 mm, tooth climb 0.56 mm at 15.6 deg with 204 N (56 N per tooth), cable tangent error at 250 gr, 190 gr and dry fire. No code, test, limit, CAD or protected file changed.\nPASS-WITH-NOTES. One 'audit fix:' commit (4 handoff lines, text only) limits the 0.48 deg figure to the 250 gr bolt and corrects the ring-down claim; the recorded fact should carry the same '250 gr bolt' wording."
}
```
