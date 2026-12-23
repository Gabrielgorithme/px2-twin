# Audit CAM-DRYPROOF-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T21:22:46+01:00, branch `run2/CAM-DRYPROOF-CAD`.

I found no blockers, so CAM-DRYPROOF-CAD passes with notes. I checked the CAD, the FE results and the changed test independently.

- **CAD, reopened in SolidWorks:**
  - Both cams have 0 rebuild errors and one body each, and every LeftCam sketch is fully defined.
  - Volumes are 6957.08 and 6957.07 mm³, mass is 19.549 g, and the hashes match the snapshot.
  - `A. Cam` and `MirrorA. Cam` open with no errors. The cam has no interferences and sits 0.4 mm from the clamps on both sides.
  - The backup zip hash matches. I saved nothing.
- **FE, re-read from the cached solves:**
  - The dry fire peaks at 450 / 463 MPa on the post neck and 414 / 414 MPa on the rib round.
  - The 190 gr shot peaks at 170 / 175 MPa, which gives a margin of 1.93.
  - The shot scaled by cable load (175 × 3434 / 1416 = 425 MPa) roughly matches the dry-fire peak. The string load rises a little more than the cable load, which explains the rest.
- **Test guard flag:** the pin moved from 0.760 to 0.519, which the approved shape change explains. The tolerance and the factor ≥ 1.0 fail line are unchanged, and the test passes when I run it.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "tools/fe cache key: a case whose geometry is a STEP file is keyed by the STEP's path, not its content, so a changed export under the same name returns the old shape's stresses (it happened in this task). Only docs/cam_dryproof/run_fe.py has a guard, on node count. Add the STEP's content hash to case_key in tools/fe, keeping old keys readable, so no other study can silently report a stale result."},
    {"severity": "info", "text": "Window by the string's dead end, the one place that differs from d12 by up to 0.42 mm: it reads 299 MPa in the dry fire (u 0.65) at (5.5, -21.4, 1.6), with node spacing about 0.66 mm on every mesh, so it is effectively one coarse density although u is over 0.6. It would have to read 50 % low to matter, so it does not change the verdict."},
    {"severity": "info", "text": "The post neck in a dry fire is u 1.007 on the finer linear mesh, at the top of the cord stiffness band (EA 313). This is the 'right at the bending limit' result Gabriel said yes to. The zero permanent strain comes from one density."},
    {"severity": "info", "text": "test_build.py flag: the pin 0.760 -> 0.519 is explained by the approved shape. The tolerance 1e-3 and the fail line factor >= 1.0 are unchanged, and the peak is taken over the whole-cam maxima of both densities."}
  ],
  "summary": "Reopened both cams and both cam assemblies in SolidWorks (0 errors, no interferences, 0.4 mm to clamps, mass, volume and hashes as recorded, backup hash matches) and re-read the cached FE fields: dry fire 450/463 MPa, shot 170/175 MPa, margin 1.93.\nCutter, sweep and cord checks and the changed test pin are consistent with the approved shape; no blockers, pass with notes."
}
```
