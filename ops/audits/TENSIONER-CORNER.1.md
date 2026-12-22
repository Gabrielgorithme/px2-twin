# Audit TENSIONER-CORNER #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T04:44:41+01:00, branch `run2/TENSIONER-CORNER`.

The work passes. The saved CAD matches the solved shape, the FE numbers check out, and no blocker was found. The one target miss (u 0.865 at 3481 N against 0.85) is reported honestly and stays below yield.

SolidWorks crashed once during my own read-only interference check. The watchdog restarted it, all 307 CAD files are unchanged, and nothing was left open or locked. I did not repeat that check, so the "nothing touches" result rests on the builder's before/after tables and my hand check of the handle break.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Re-export OneDrive/PX2/STEP/Tensioner.step (dated 12-04), HandleLeft.step and HandleRight.step (12-11) from the saved CAD before anyone machines from them. They predate the R3 corner, the R1.5 edge round and the handle nose break. An old handle with the new Tensioner overlaps by about 0.08 mm at the nose, and an old Tensioner lacks the strength gain. The handoff's next step names only the twin mesh and the cad_sync reference."},
    {"severity": "info", "text": "u 0.865 at 3481 N misses ledger #23 (u <= 0.85, design target) by 2 % but meets #24 (460 MPa yield, real limit) with margin 1.16. The spec asks for 3481 N only 'if there is room', and 3245 N is met at 0.806. A scratch STEP with R3.25 / R1.5 exists that was neither solved nor mentioned. R2.5 to R3 gained only about 1 %, so it would not be expected to reach 0.85."},
    {"severity": "info", "text": "Source files of the facts: the peak position and the -0.7 % convergence are in docs/tens_resolve/corner/final.json, not results.json. 3420 N and 4020 N are arithmetic from 114.3 MPa/kN (checked: 3421 and 4024 N) and are written in the handoff. The values are right."},
    {"severity": "info", "text": "The converged value is for the +y corner. The -y corner reads 109.4 MPa/kN on a coarser mesh. In the screening the two sides agree within 1 %, so a refined -y side would change u by about 0.01 at most."},
    {"severity": "info", "text": "The picture says 'hardest dry fire expected'. That means 3481 N (EA 313), while the dry-fire load case still waits for Gabriel (ledger #28, G3)."},
    {"severity": "info", "text": "HandleLeft and HandleRight show 'cut does not intersect' errors, and different volumes, when force-rebuilt on their own, because their in-context cuts need the assembly. Inside PX2 they have no errors and the recorded volumes. Do not rebuild and save them alone."},
    {"severity": "info", "text": "SolidWorks crashed once during my read-only interference() call on PX2 (a crash risk the helper documents). The watchdog restarted it. All 307 CAD files still match the builder's after-hashes, all documents are closed and no lock files remain. I did not repeat the interference run."}
  ],
  "summary": "Read the saved CAD in SolidWorks: R3 / R1.5 / Fillet25 R3.5, volumes match, PX2 Load and Preload have 0 What's Wrong and 0 mate errors, only the three intended files changed, and the backup holds the 'before' hashes. The solved STEP equals the saved one (210 faces, same volume and centroid); the cached solve gives 114.3 MPa/kN, converged -0.7 %, in equilibrium, with no higher spot outside the knob load patches, and the u values recompute.\nInterference was checked from the builder's before/after tables plus a hand check of the nose break (0.084 mm overlap against a 1 mm break), not by a new run. Pass with notes."
}
```
