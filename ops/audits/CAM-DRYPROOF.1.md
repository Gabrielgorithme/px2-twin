# Audit CAM-DRYPROOF #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T18:13:40+01:00, branch `run2/CAM-DRYPROOF`.

I re-checked the round 1 blocker on the d12 solid with a separate method, and it is fixed.

- **Cutter clearance:** I sliced the solid at 61 heights and compared each slice with the groove cutter's head. The deepest overlap on d12 is 0.006 mm, against the 0.05 mm allowed. The same method gives 0.32 mm on d11, matching round 1.
- **Solve inputs:** the solved mesh matches d12 at the new rib round, to within its faceting. d12 was solved at its own load: string 1706 N, cable 3434 N.
- **Peak stress:** the cached fields give 454 and 463.6 MPa at the string post neck, so u 0.99 / 1.01.
- **New rib round:** it reads u 0.91 on both densities, with refinement on it.
- **Elastic-plastic run:** it gives zero plastic strain.
- **Records:** the handoff, curve, card and the three recorded facts now describe d12 and match the files. No test, `run2/`, `ops/` or CAD file changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Only if Gabriel picks d12: before cutting, measure the T-cutter's real head thickness and edge radius (3 mm thick with full R1.5 edges is assumed in docs/cam_dryproof/cutter.py), then re-run the 3D head check and the dry-fire solve on the SolidWorks version. The rib round clears the head by design with about zero room (0.006 mm overlap), and the post neck is at u 1.01, so a different cutter or a small redraw could change both."},
    {"severity": "info", "text": "The peak list leaves out the flat strip at |z| 2.1 mm in the string groove (sliver mesh, a method inherited from cam_stronger). In d12_own_fine2, where the post is not refined, that strip reads 501 MPa at (14.14, 10.51, 2.1). On the mesh refined at the post it reads 453 MPa, below the reported 463, so it is a mesh artefact and the governing number stands. The handoff does not mention the exclusion."},
    {"severity": "info", "text": "d12 uses d9's price and own load. Mass differs by 0.05 g and inertia by 1.4 g mm2 (shapes.json), so the effect on the 0.06 J cost and on u is negligible."}
  ],
  "summary": "Round 1 blocker fixed: my own slice-by-slice check of the d12 solid gives 0.006 mm maximum cutter-head overlap (0.32 mm on d11 by the same method), and the value is stored in cutter.json.\nCached fields confirm 454 / 463.6 MPa at the post neck (u 0.99 / 1.01), the new rib round at u 0.91 on two densities and zero plastic strain; handoff, curve, card and the three facts match: pass with notes."
}
```
