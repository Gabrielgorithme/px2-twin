# Audit LEVER-LAND #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T03:29:45+01:00, branch `run2/LEVER-LAND`.

The previous round's blocker is fixed, and I found no new one. The established facts match `swing.json`.

- **Method:** `swing.py` now uses the tensile maximum with real signs. It covers every node and ten-degree planes on two meshes. The flipped-sign value stays only as a labelled upper bound.
- **Recomputed from the saved per-node extremes:** all seven cases reproduce exactly, and the hand checks agree (√(161·448) = 268, √(207·420) = 295, √(648·1241) = 897 MPa).
- **Against last round's re-solve:** at 0.25 J that gave u 0.80 for the middle plate and 0.87 for the outer. The file now says 0.79 and 0.87.
- **Excluded areas:** at 0.25 J, neither the strip left out around the touch nor the clamped rear holes hides a governing spot away from the touch itself. The largest there is 189 MPa.
- **Handoff:** the "0.25 J holds is withdrawn" line is gone, and the table matches the file.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Correct the line 'The hand-over kick (1.0-1.5 J) is covered' in run2/lock/7_order_and_later.md (12-16, TOY-STOP). It covers the lever's arms only. A lever let go at the click takes the body plates to yield u 1.3-1.4 and fatigue u 2.0-2.7, simulated without damping. Workers can't edit run2/, so a later task would still read the old line as true."},
    {"severity": "follow_up", "text": "On the bench, measure how far the lever still pushes after the click and how hard, before relying on 'let go after 3 cm holds'. That rests on slot friction 0.2 (assumed). At friction 0.1 the kick left at 30 mm is 0.30 J instead of 0.25 J, which scales the outer plate's fatigue from u 0.87 to about 0.95 (auditor's hand scaling by the square root of energy), above the 0.85 target. Keep the bench-sheet rule (hand on the lever until it stops pushing, about 6 cm) as the only safe instruction until then."},
    {"severity": "info", "text": "The spot reported under 'touch dent' at 0.25 J in the outer plate is at x -3.4, z -1.2, on the bowl edge beside the contact. It barely moves with the mesh (285 and 297 MPa, u 0.84 and 0.88), so it is probably a real spot, not an unresolved dent. It is within about 1 % of the recorded 0.87, so nothing changes."},
    {"severity": "info", "text": "The first established fact (580-660 MPa) also leaves out the touch dent, as the second one says and it doesn't. On the 0.25 mm mesh that dent reaches 1148 MPa at 1.25 J and is not converged. The verdict there is already past yield."},
    {"severity": "info", "text": "The 3D/flat ratio of 0.99 was checked at the outer plate's upper slot, not at the straight slot's bottom corner (x -16.2, z 2.9), which governs fatigue at 0.25 J on the 0.35 mm mesh. The fatigue u values are given flat, without a 3D reduction, and the handoff says so."}
  ],
  "summary": "Round 2: checked the fatigue rework (swing.py, swing.json, handoff, facts) by recomputing Smith-Watson-Topper from the saved per-node extremes of all 7 cases, plus hand checks and the excluded zones; 0.25 J gives u 0.78-0.87, matching the previous auditor's re-solve.\nThe round 1 blocker is fixed, the upper bound is labelled, and no check was weakened: PASS-WITH-NOTES."
}
```
