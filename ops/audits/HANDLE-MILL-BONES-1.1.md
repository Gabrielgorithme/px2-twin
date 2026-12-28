# Audit HANDLE-MILL-BONES-1 #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T19:32:38+01:00, branch `run2/HANDLE-MILL-BONES-1`.

Both halves pass: I found nothing that would give a wrong part, a wrong number or an unsafe mechanism. The notes are one check to do at the CAD redraw, one caution on the plan, and two minor remarks.

- **Covered room:** at my own finer grid, 84 mm³ (right) and 54 mm³ (left) are covered as drawn, against the builder's 82 and 50. With the opened room only thin slivers from the grid remain.
- **Strength:** the solved right half really has the final opening cut into it. The saved results match `fe.json`: 262 MPa in the knock and 252 MPa on the right half alone. The 44 % equilibrium warning was already in the HANDLE-GRIP solve (43.6 %).
- **Fit and mass:** the lever keeps 0.30 mm through its swing. The left half keeps 0.045 mm to the key, unchanged. The mass goes up by 24 g, as claimed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "When the two halves are redrawn in the CAD, solve the 150 N sideways cases and the left half alone again on the saved parts. On the final shape only the knock (tongue_down) and the right half alone were solved; the sideways 236 MPa (u 0.51) is scaled by hand, and the left half was only solved on the first shape. The opened room raised the same pocket round from 245 to 262 MPa."},
    {"severity": "follow_up", "text": "Before cutting the real plate, repeat the reach check with his real nut diameter and the real plain-shank 4 mm cutters. The plan assumes a 19 mm nut, and the second checker's job file (scratch/mb1/job.py) used cutters with a 3.8 mm neck, while DESIGN.md plans plain 4 mm shanks with a 0.1 step-off per flute length on the lever pocket walls and outer edges."},
    {"severity": "info", "text": "Left clamp screw heads: with the seat at 10.2 and a 3.5 head the top is at |y| 13.7. The skin at the edge of the seat goes down to about 13.76 at screw (18, -90), so the head is locally only about 0.1 under the skin, not the 0.2 stated. It is still not proud."},
    {"severity": "info", "text": "The hours (3.4 h of hands against 8.2 h) rest on assumed minutes, and cutting time is taken as equal in both plans. Against the old plan with both halves side by side the comparison is 5.6 h; DESIGN.md says so, the handoff's Result does not."}
  ],
  "summary": "Recomputed the covered room at 0.1 mm (84 and 54 mm3 as drawn, only grid slivers in the new shape), mass (+24 g), screw depths, lever gap (0.30) and left-half key gap (0.045); confirmed that the solved right half carries the final opening and that the logs match fe.json (262 and 252 MPa), with the 44 % equilibrium warning already in the HANDLE-GRIP solve.\nThe plan is reachable in two clampings, hours old against new are given and labelled, and the governing shape change is solved at u 0.57: pass with notes."
}
```
