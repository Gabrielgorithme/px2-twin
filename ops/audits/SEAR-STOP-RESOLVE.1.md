# Audit SEAR-STOP-RESOLVE #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T16:26:44+01:00, branch `run2/SEAR-STOP-RESOLVE`.

The numbers hold, so this passes with notes. The one open action is the over-target corner and axle bore, which need the geometry task.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Queue the sear geometry task: Components/Sear.SLDPRT misses the 0.85 design target at the stop at 408 N (secant 200 MPa block): nose-arm corner u 0.90, roller-axle bore u 0.86. Proposed: -Y cheek corner R0.75 -> R1.5 and axle lugs R2.0 -> R2.2 (u 0.74 / 0.82, one density). Before cutting, check the axle-lug room against both triggers and the TriggerBlockDowel in the coupled swing: room.json reads 0.0 mm there with the other parts held at the latch. Then re-solve the final CAD at two densities at both spots."},
    {"severity": "info", "text": "The latch-pose clearances in the handoff (1.46 mm to the triggers, 1.87 mm to the trigger-block dowel) are not in room.json, which only holds swept distances. The handoff does say the axle-lug addition is not cleared."},
    {"severity": "info", "text": "docs/allowable_7075/table.md still lists sear_stop_lug_408 at 292.4 MPa, u 0.865. It is a dated table, now superseded by 305.0 MPa, u 0.90."},
    {"severity": "info", "text": "The targeted test list held only the line-endings test although two effort rows changed. I ran px2_twin/effort/test_effort.py: 211 passed."}
  ],
  "summary": "Verified: live Sear.SLDPRT hash is adea466f; the CAD hole centres are concentric with the outline lugs (R3.3 / R2.0) while s20's were not; my hand torque balance about the pivot closes to 0; the cached fine field gives 305.0 MPa over a smooth cluster of nodes; force scaling gives 401.8 / 227.2 / 299.3 MPa; the effort tests pass.\nBoth cases are given old -> new, the governing corner is converged (+2.1 %), there is no CAD edit and no weakened check. PASS-WITH-NOTES: the over-target spots need the proposed geometry task."
}
```
