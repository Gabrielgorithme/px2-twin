# Audit HOLDER-SLIP #1 — PASS-WITH-NOTES
Run 2, 2026-12-26T00:30:17+01:00, branch `run2/HOLDER-SLIP`.

The merge-fix commit is sound and the recorded facts still match the solves, so this passes. The follow-ups from the last round (one screw carrying alone, clearances over the whole draw, 12.9 screws) are already queued on main as HOLDER-SHARE and HOLDER-CAD.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The one-screw-alone case (proposed holder still yields, M4 u 0.91, threads sideways 1.04-1.08 on an assumed limit) is openly reported and already queued on main as HOLDER-SHARE. The clearance check over the draw and the 12.9 screw note are in HOLDER-CAD's acceptance line. No new action is needed."},
    {"severity": "info", "text": "The M4 fact's 'proposed' figures (0.65 / 1.11) are for t1r2e, middle screw, 713 MPa. The rejected t1r2 gives 0.66 / 1.13. The fact is correct as worded."}
  ],
  "summary": "Checked the diff since the last pass: only the cam note text changed in two field files and one manifest line, identical to main's wording and to STRING-SWING's established 3100 N / u 1.65. No stress value, test or limit changed; test_fe_cock's idempotent-export test passes and a trial merge with main is clean.\nRe-read results.json and scan.json: the facts match (front wall 185, rear edge 212, slot corner 172 MPa; M4 0.60/1.02 and 0.65/1.11), and on t1r2e screw shear plus friction sums to 3920 N (843+1229+917+931). Pass."
}
```
