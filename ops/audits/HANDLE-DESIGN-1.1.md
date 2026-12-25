# Audit HANDLE-DESIGN-1 #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T18:08:19+01:00, branch `run2/HANDLE-DESIGN-1`.

Both round 1 blockers are fixed, so the verdict is PASS-WITH-NOTES. I re-ran no finite-element solve; I checked the builder's cached fields and scanned the solid.

- **Same shape everywhere:** all nine bracket cache keys recompute from the current geometry and match `fe.json`. The solved bracket has the same volume and extents as the one in the committed STEP.
- **Rib round on the base plate:** my edge scan of the solid finds no sharp inside corner left at the rib's foot or upper end. The only square inside corners are the three screw-head seats and the steps beside the riser, as the handoff says.
- **Stress there:** 154.0 then 154.8 MPa on two meshes, and 246 MPa with contact. The peak no longer climbs with a finer mesh.
- **Governing peaks:** I re-read them from the raw fields, and they match the tables:

| Case | Peak (MPa) |
|---|---|
| Rearward | 281 |
| Forward | 300 |
| Folded | 263 |
| Folded further | 316 |
| Dowel pad | 149 |

- **Load check:** the tooth force of 3654 N at 15 mm gives about 55 N m, which matches the assumed knock.
- **Text:** the old 214, 183 and 279 MPa values are gone from the tables, and 214 remains only as history.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "If Gabriel chooses option 1, the CAD task should solve the bracket's forward knock and folded-further cases with real contact on the bow, not only the rearward knock. In the one contact case the rib's R3 round on the base plate rose from 155 to 246 MPa against the rigid hold, so the rigid-hold values there (129 to 155 MPa) are likely low for the other load directions. The margin looks sufficient (target 391 MPa), but it has not been solved."},
    {"severity": "info", "text": "The folded-further peak (288, 302, 316 MPa at 0.20, 0.15, 0.08 mm) is still creeping up at a kink of the flats that stand in for the R0.6 round. It is disclosed, and the real R0.6 fillet is already an open point for the CAD task. 316 is a reading on the finest mesh, not a converged value."},
    {"severity": "info", "text": "The rigid-hold clamp line (up to 268 MPa) is left out of the governing values. The contact case supports this for the rearward knock (121 MPa there), and even if counted it would be u 0.58."}
  ],
  "summary": "Checked both round 1 blockers: all bracket FE keys recompute from the current geometry, the solved solid matches the committed STEP, an edge scan finds no sharp corner left at the rib's foot on the base plate, and peaks re-read from the raw fields match fe.json and the tables (R3 round 154.0/154.8 MPa on two meshes, 246 with contact; worst 316, u 0.69).\nThe statements that rested on the coarse mesh are corrected and no file outside docs/ changed. PASS-WITH-NOTES; no new FE solve was run by the auditor."
}
```
