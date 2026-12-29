# Audit HANDLE-KEY-SEAT #1 — PASS-WITH-NOTES
Run 2, 2026-12-29T11:49:44+01:00, branch `run2/HANDLE-KEY-SEAT`.

HANDLE-KEY-SEAT passes with notes: nothing I found would lead to a wrong part or number. The one gap that matters is that the lip at its drawn place has only one mesh, which the handoff says openly.

- **Recorded facts:** all three match their rows in `seat.json`. They are labelled simulated, with the 400 N knock given as assumed.
- **Forces:** the reactions of the governing handle-down case add up to about 399 N against the 400 N applied.
- **Lip stress by hand:** a Hertz contact estimate with R20 x R200 and 1710 N gives about 564 MPa on a 0.58 x 2.5 mm half-patch. The handoff has 582 MPa on 0.56 x 2.5 mm, so the lip's 352 MPa makes sense.
- **Setting-up error:** I recomputed 0.26 and 0.56 degrees, which puts the touching point 0.10 and 0.25 mm off. That is well inside the 0.5 mm that was solved.
- **Lip and key shape:** the modelled lip matches the `HandleMiddle` export within 0.1 mm. The key's hook has the same rounds as his saved key.
- **Protected files:** no test, CAD file, `run2/` or `ops/` file was changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "HANDLE-LIP-CAD: after the round lip (R20 along, R200 across, highest 1.2 mm behind the front end) is saved in HandleMiddle, re-solve handle down at 0.05 mm slot error on the new exports of HandleMiddle, the key and both halves, with the finer mesh. Why: the lip at its drawn place (u 0.76) has one mesh only, although it decides the shape, and the down cases use the plan's key and the halves from before HANDLE-LOOK-CAD's bevels. The key reads up to u 0.83 with the high point 0.5 mm off, so only about 0.02 is left to the 0.85 target."},
    {"severity": "info", "text": "The missing second mesh at 1.2 does not block: the finer mesh reads 367 MPa at 0.7 and 339 MPa at 1.5, either side of the 352 MPa at 1.2, and the two places solved on both meshes moved by 3 % or less."},
    {"severity": "info", "text": "The handoff says the key's 0.76 to 0.83 is read 'at its hook's root'. The coordinates (-303.6, +/-5.5 to 5.9, -26) are on the hook's crowned top, where it presses in the halves' slots; the halves' own peak is 1 mm away. The numbers are not affected."},
    {"severity": "info", "text": "Folded at 0.05 mm, 'the loose side takes about a tenth' is the slot flank's share (188 N against 1583 N). At the long links' pins the loose side still carries about a quarter (273 N against 815 N)."},
    {"severity": "info", "text": "The lip's flat in the model is about 0.1 mm longer than in the HandleMiddle export (area 26.27 against 25.46 mm2), mostly at the back end by my estimate. This is well inside the 0.5 mm placing error that was solved."}
  ],
  "summary": "Checked the three facts and the main table rows against seat.json, force balance (399 N of 400 N), a Hertz estimate of the lip (564 MPa against 582), the setting-up error sum, and the lip and key hook shapes against the CAD exports; no test, CAD file or protected file was touched.\nThe folded fitting step and the round lip handle down both stay under u 0.85 with 0.05 mm slot error; the single mesh at the drawn place is stated openly and bracketed by finer solves. Pass with notes."
}
```
