# Audit HANDLE-CAD-PARTS #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T14:12:01+01:00, branch `run2/HANDLE-CAD-PARTS`.

The branch passes with notes. All 23 new handle files open and rebuild with 0 errors, and nothing that existed before was changed. The one real gap is a missing material in one configuration of the long link.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Components/HandleLinkLong.SLDPRT: configuration 'Right' has no material. SolidWorks reads ('','') and density 1000, so it weighs 3.37 g; 'Left' is 7075-T6 at 9.48 g. two_configs() adds the second configuration and finish() then sets the material on the active one only. Set 7075-T6 (SN) on 'Right' in the next handle CAD task, before the part goes into the assembly or any mass is read. Update the file's SHA-256 in the change record, and make common.py's finish() loop over all configurations."},
    {"severity": "info", "text": "The two carrying-area misses the handoff declares are harmless. The solved bow-piece face is at 23.20 degrees and the bow's own direction is 23.00, so the CAD's flat face is the right one (0.061 mm is the tilt). The long link's 0.089 mm is only at |y| 1.0 to 1.6, on the tip rounds of the notches where the R2 hand edge starts, not on the wedge flanks."},
    {"severity": "info", "text": "fit.py checks each bone against its neighbours with the handle down only. The auditor ran the rest on the same meshes. The handle was folded from 0 to 112.75 degrees in 21 poses with the key pulled 5.4 mm: no overlap among links, bow piece, bones, woods and key. Folded with the key home, the wedge meets the long link's flank at 0.000 mm and the short link meets the bow piece's seat at 0.001 mm. The crank pin clears the bones by 0.39 mm or more through the lever's swing."},
    {"severity": "info", "text": "The side woods read 'agent standard NO' only because the two knurl floor surfaces have no volume. Every sketch in them passes, and the change log explains it."},
    {"severity": "info", "text": "The key touches the end of its slot in both bones by 5.8 mm of pull (0.02 mm3 overlap); the 5.4 mm stroke is free at 0.045 mm. The margin at the end of the stroke is under 0.4 mm."}
  ],
  "summary": "Opened all 23 new parts in SolidWorks: 0 rebuild errors, hashes match the change record, masses 99.83 / 80.56 g confirmed; all 177 older files still match the builder's before-hashes. Recomputed the key fit (0.045 mm free at 0, 2.7 and 5.4), the long link's deviations and the bow-face angle, and ran the whole fold on the CAD meshes: no overlap, and the folded lock closes on its faces. PASS-WITH-NOTES: one configuration of the long link lacks its material."
}
```
