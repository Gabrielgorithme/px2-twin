# Audit CAM-FLOW-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T19:54:11+01:00, branch `run2/CAM-FLOW-CAD`.

No blocker found: the saved cams, their strength numbers and the repaired PX2 mates hold up on independent checks.

- **Files:** all six CAD files and the backup zip match the recorded hashes. I opened his files read-only only.
- **Cams:** both open with 0 rebuild errors, at 6899.47 and 6899.55 mm3. All 16 sketches read as editable.
- **Shape:** the saved export is identical to the solved one (177 of 177 faces). It is 0.097 mm off t5 at one spot, so the re-solve was required, and it was done. My run of the corner script on the LeftCam export found 0 sharp inside corners.
- **Strength:** two meshes agree within 1 %. Scaling the 5050 N cable case down to the 1415.75 N shot gives 168 MPa, against 171 MPa solved.
- **Flagged test:** `px2_twin/twin/test_build.py` is not weakened. The pin moved from 0.515 to 0.504 because the cam changed, and 171.8 × 1404.3 / 1415.75 / 338 = 0.504. The tolerance and the factor ≥ 1.0 check are unchanged.
- **PX2 assembly:** I opened the backup assembly beside the current one. In Load both cams stand in the same pose, with no mate errors.

I made one text fix in the handoff (commit `e6b2bc89`).

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "In one of three read-only openings of PX2.SLDASM, switching straight from Preload to Load showed 'Mates' code 47 (ill-defined) in the what's-wrong list. No single mate was in error and the cam poses were correct. It did not come back in two more openings, one with the same sequence; the backup showed nothing in its one opening."},
    {"severity": "info", "text": "docs/cad/CAM-FLOW-CAD/boolean.json compares an uncommitted intermediate export (s6.step) with t5, not LeftCam_saved.step. I re-ran it on LeftCam_saved.step: same result, 0.097 mm at the cable post's hole edge. The places reading 0.035 to 0.040 mm are on that same edge; elsewhere it is at most 0.021 mm."},
    {"severity": "info", "text": "The '0 sharp inside corners' claim had no output file on the branch. I ran tools/inside_corners.py on LeftCam_saved.step: sharp, leaning, small and named are all empty. tests/test_inside_corners.py still reads t5.step, not the saved export."},
    {"severity": "info", "text": "The right cam's tilt in its free play in Preload went from 0.001 to 0.0024 in the rotation matrix (about 0.08 deg more), as the handoff says. The Load pose is the same as in the backup."}
  ],
  "summary": "Checked his files read-only in SolidWorks (hashes, 0 rebuild errors, 16 editable sketches, Load cam poses equal to the backup's), re-ran export against solved shape, distance to t5 and the corner script, and hand-checked the shot stress and the 0.504 pin; the flagged test is not weakened.\nPASS with info notes; one 'audit fix:' commit (e6b2bc89) changes two handoff text lines: the reason Fillet_Windows_R1 stays, and '2 fixed relations' instead of '2 bare points'."
}
```
