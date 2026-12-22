# Audit TENSIONER-SLOT-NOSE #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T13:26:41+01:00, branch `run2/TENSIONER-SLOT-NOSE`.

The task passes. The CAD edit is in his file as recorded, the stress numbers hold up, and the notes below are for information only.

**CAD.**
- `Tensioner.SLDPRT` hashes to 02bd291f.... A byte copy rebuilt with 0 errors: one body, 21310.371 mm3, 59.88 g, Sketch10 D2 at 10.0 mm, rear corner still R3 + R1.5.
- PX2 has 0 rebuild errors and 0 mate errors in Load and Preload, and was closed without saving.
- The backup zip holds the old file (b286aa92...).
- The builder's before and after hash lists cover 303 files, and only this one differs.

**Stress.**
- I re-read the 3245 N case from the cached solve and got the same 384.8 MPa, with forces in balance.
- The wall goes from 4.4 to 6.95 mm. Pure tension would then cut the stress by about 37 %. The solve gives 28 %, which is plausible with some bending and stress concentration.
- The finer mesh reads 3 % lower, so the result is converged. The verdict uses the higher value.

**Not finished.** I started one extra solve, the new nose at the high clamp (5.83 kN) and 3245 N. It was still queued on Winder when my time ran out, so I withdrew my own request and it gave no result.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The contact model itself reads 392 MPa (u 0.85) at the rear corner at 3245 N (387 in the run refined at the slot; results.json, 'root and leg start'). The handoff quotes only 372 MPa (u 0.81), from the converged linear corner model times a same-mesh ratio. The mesh at that corner is coarse in the contact model, so the converged value is the right one to use, but the handoff should have mentioned the difference. Both are below yield."},
    {"severity": "info", "text": "The new nose was solved only at the low clamp, 4.17 kN. On the old nose the high clamp (5.83 kN) was milder (506 against 538 MPa at 3245 N), but the h 0.4 peak has moved to the other flank, B(-188.1, 40.77, 17), so 'low clamp is the worst' is carried over, not re-solved. The auditor's own high_3245 solve stayed queued on Winder and was withdrawn; it gave no result."},
    {"severity": "info", "text": "The 'at least 5.6 mm to any other moving part' in the recorded fact leaves out the knob's own clamped parts (knob, screw, washer, nut), as the handoff says. The cable is covered separately, at 0.52 mm."}
  ],
  "summary": "Verified in SolidWorks: hash 02bd291f, D2 10.0 mm, 21310.371 mm3, 0 rebuild errors on a copy, PX2 0 rebuild and 0 mate errors in Load and Preload, backup zip holds b286aa92, and the builder's hash lists show 1 of 303 files changed.\nRe-read the cached 3245 N solve (384.8 MPa, balanced, finer mesh -3 %) and checked the 28 % drop by hand against the wall going 4.4 to 6.95 mm; dry fire u 0.79 / 0.84 and shot 0.50 meet the acceptance. Pass with notes."
}
```
