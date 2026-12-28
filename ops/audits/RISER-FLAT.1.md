# Audit RISER-FLAT #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T22:27:39+01:00, branch `run2/RISER-FLAT`.

I found no blockers. The outcome leaves the CAD as it is.

- **Clamp and flat top (no):** I re-ran the hand model and got the same figures, 7.12 against 8.24 mrad and 3.06 against 5.32 kN per ridge. My own friction sum gives 51 of 247 N·m, about a fifth, which agrees with the earlier review. The 0.156 load figure for the clamp is the dry-fire one, from FE-RISER2.
- **Front holder (no):** the lever and thread sums check out. The cushion loads are full-draw values, and the handoff didn't say so. I fixed that one line (commit `34b3bb00`).
- **Rear holder (stays as it is):** the reported stresses match `rear.json`. The cache holds no finished shoulder solve, so "decided, not a result" is accurate.
- **CAD match:** the current hashes of both risers and the rear holder match the ones HOLDER-PINHOLE recorded.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "RISER-FRONT-HOLE: work out the front limb holder's two M4 in the shot and in a dry fire before fixing hole depth and thread engagement. RISER-FLAT's 203/399/777 N per screw, the 3.5 margin with both clamping and the thread u 0.43 rest on the full-draw cushion loads of FE-RISER only; no dry-fire cushion load was found there."},
    {"severity": "info", "text": "Rear holder: the acceptance's old-against-new numbers do not exist for the shoulder. The cache has no completed shoulder or slot solve, only the pin case. The coordinator closed it as a decision and the handoff says so plainly; today's audited part stays, so nothing built changes."},
    {"severity": "info", "text": "The clamp's 'no' rests on a rigid-plate hand model with three assumed stiffnesses, no contact solve. The direction holds in every variant run (one ridge always turns more and carries about 1.6 to 1.9 times the load). The table lists only the front limb seat's movement; the rear seat moves more in absolute terms but changes less, 0.222 to 0.239 mm."}
  ],
  "summary": "Re-ran the joint's twist model (7.12 vs 8.24 mrad, 3.06 vs 5.32 kN), hand-checked friction (51 of 247 N·m) and the front screw lever and thread sums, matched the rear numbers to rear.json and the riser and holder CAD hashes to HOLDER-PINHOLE, and found no completed shoulder solve in the cache.\nPass: CAD untouched, limits and tests unchanged; one 'audit fix:' commit (34b3bb00) states that the front screw loads are the full-draw case."
}
```
