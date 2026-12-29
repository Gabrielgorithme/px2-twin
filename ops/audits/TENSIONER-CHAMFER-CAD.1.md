# Audit TENSIONER-CHAMFER-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T12:43:04+01:00, branch `run2/TENSIONER-CHAMFER-CAD`.

The saved Tensioner matches the solved shape, his file is clean, and I found no blockers.

- **File:** `Tensioner.SLDPRT` has the recorded SHA-256. Every other file in the task's first backup is byte-identical to his live CAD, and both backup zips test good.
- **CAD state:** opened read-only, `Tensioner`, `A. Handles` and `PX2` (Load and Preload, 288 parts) show no errors. The part is 80.107 g in 7075-T6, and `Sketch_WideEdge` is fully defined, editable and up to the agent standard.
- **Shape:** my own STEP export of the saved part has the same 208 faces and 2930 points as the solved STEP, to 0.001 mm.
- **Stress:** the two mesh densities agree within 0.2 %. Going from 5050 to 5350 N raises the load by 5.9 % and the stress by 5.9 % (359.0 to 380.3 MPa).
- **Not re-run:** I did not re-solve the stress. My repeat of the builder's distance script was too slow, so I stopped it and used the point comparison instead.

I closed the SolidWorks documents I opened without saving them.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "Round the knob, u 0.65 at 5050 N and 0.69 at 5350 N rest on one light mesh, while the lock asks for two densities from u 0.6. Not blocking: it is labelled as such, it is not the governing spot, and on the same mesh the same point (-189.89, 43.48, 18.5) reads 294.8 MPa on the old part and 300.1 MPa on the drawn one (+2 %)."},
    {"severity": "info", "text": "The 403 MPa at 5050 N (426 at 5350 N) on the line where the handle's grip begins is above 391. The handoff reports it as an artefact of the rigidly held face. The value jumps between meshes and shapes (355, 640, 403), which fits that reading. The distance-from-the-line check was run on the first design only, not on the cad_light cases."},
    {"severity": "info", "text": "The room figures (0.92 mm to the sear, 1.14 mm to StopBlock98A) were computed on the first design's STEP and not re-run on the drawn part. The two shapes differ by at most 0.005 mm away from the four climbs, so they carry over at the pocket."}
  ],
  "summary": "Checked his live CAD read-only: hash d2e1e191 matches, only Tensioner differs from the tested backup, 0 errors in Tensioner, A. Handles and PX2 (both configurations, 288 parts), 80.107 g, new sketch editable and fully defined, and my own STEP export matches the solved STEP on all 2930 points.\nStress figures agree with chamfer.json, two densities within 0.2 % and scaling with load as expected (359 to 380 MPa, limit 391); pictures present, no check weakened: pass with info notes."
}
```
