# Audit CAM-STRONGER-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T11:38:59+01:00, branch `run2/CAM-STRONGER-CAD`.

The cam change holds up on my checks, and nothing blocks the merge. Two follow-ups remain: the groove corner radius, and a temporary allowance in the fatigue test.

**CAD**
- I opened both saved cams read-only. Each has 0 rebuild errors, one body and all the new features.
- Volumes and masses match the snapshot: 6311.71 and 6311.70 mm³, 17.74 g each. The file hashes match too.
- The backup zip's hash matches, and the `LeftCam` inside it is the 12-20 original (`ff360b5a…`).
- I did not re-check the assemblies. Mates, the 0 interferences and the 0.4 mm clamp gap rest on the builder's record.

**Stress**
- **Loads:** they balance the same way in every solve.
- **Fatigue in the shot:** 254.6 MPa × 1.0084 / 338 gives u 0.760, margin 1.32. The second mesh gives 253.1 MPa.
- **Stiffest cord:** scaled to 1471 N, the margin is 1.27.
- **Dry fire:** 563.6 / 460 × 1.158 gives u 1.42.

**The two spots left out of the pinned peak**
- **Groove end corner:** this is a sharp floor-to-wall edge 0.4 mm long, and it was already in the 12-20 cam. A real cutter radius removes it.
- **260-270 MPa node on the study copy:** it sits on a 0.01 mm wide flat strip that is also in the saved cam. Its stress there is mesh noise.

**Flagged test changes**
- **Load bound:** it now requires more than BOLT-190's load (1404.3 N) instead of 1348.7 N, so it is stricter.
- **u pin:** it moves from 0.994 to 0.760 because the shape changed. The fail line (factor ≥ 1.0) is untouched.
- **Old-cam allowance:** the test accepts the twin still being on the old cam. This is disclosed, limited to that one hash, and tied to a queued task.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Cable groove end corner of LeftCam / MirrorLeftCam, floor-to-wall edge from (1.58, 10.88, -0.6) to (1.64, 11.28, -0.6): it is sharp in the CAD and reads 185 then 265 MPa at h 0.025 / 0.016, still rising. The 1.32 margin relies on a cutter radius of at least 0.1 mm there (152 MPa with R0.1). Put that radius in the CAD or in the cam's machining notes, and do not finish that corner with a sharp-cornered tool."},
    {"severity": "follow_up", "text": "test_bolt190_cad_cam_fatigue_factor temporarily accepts the twin's rows on the 12-20 cam as well as the new one ({before}). The CAD-RESYNC-LAST spec does not mention it: add a step there to remove {before} once the twin reads cam 94c8d939, otherwise the test would keep accepting a twin on the old cam."},
    {"severity": "info", "text": "At his stiffest cord (EA 313 kN, Ts 1471 N) the cam margin is 1.27, below 1.3. It is reported beside the judged design case, as the spec asks, and is not a breach of rule #26 as judged there."},
    {"severity": "info", "text": "The study copy reads 261 / 270 MPa at (-9.70, 5.17, -0.6), and the test's peak leaves it out. I checked the STEPs: it lies on a 0.01 mm wide flat strip between the R11.0 cylinder and the torus edge at R10.99, also present in the saved cam. Mesh noise is a fair reading."},
    {"severity": "info", "text": "Window edge and floor round are quoted at two densities from the export without the R0.2 round (221 and 225 MPa). The final shape's coarser mesh there reads 215 and 210 MPa. Neither governs."},
    {"severity": "info", "text": "Assemblies were not reopened in this audit: mates, 0 interferences and the 0.4 mm clamp gap rest on the builder's snapshot record. The full PX2.SLDASM was not opened by the builder either, as disclosed."}
  ],
  "summary": "Opened both saved cams read-only (0 rebuild errors, one body, volume, mass and hashes match), checked the backup holds the 12-20 cam, recomputed u 0.760 / margin 1.32, 1.27 at the stiff cord and dry fire 1.42 from the FE file, and examined the two excluded spots in the STEPs.\nThe flagged test edits are justified (higher load bound, pin moved by the shape change, fail line unchanged) and the test passes: PASS-WITH-NOTES, two follow-ups."
}
```
