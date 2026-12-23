# Audit DRYFIRE-GAINS-DRAFT #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T08:54:55+01:00, branch `run2/DRYFIRE-GAINS-DRAFT`.

I found no blockers. The numbers, geometry and scripts hold up, and nothing was saved in Gabriel's CAD.

- **CAD:** The four live parts still hash to the source SHA-256s the scripts were rehearsed on. The committed STEP volumes, old and new, match the rehearsal read-backs within 0.2 mm³. All four rehearsals show `ok` and no rebuild errors.
- **Clamp, from the saved FE fields:** The slot face reads 472 MPa before and 468 after, and 381 at 0.3 mm depth. Freeing the pin's blind end at the normal shot gives 208 / 204. All match the handoff.
- **Holder, from the saved FE fields:** The slot corner reads 240 before and 218 after. The higher readings left out sit along one edge near y -0.2, which the handoff attributes to the glued riser joint.
- **Limits of my check:** I did not re-solve any case or replay a script in SolidWorks. I did not independently re-read the Tensioner corner's raw field file.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Limb clamp, limb slot's face over the axle bore: still 468 MPa, u 1.02 (tension 495 MPa) at 3481 N with the new shape. 'One dry fire with no yield' is a real limit only Gabriel can lower, and his 12-13 acceptance of a small permanent mark was about the cams. Before DRYFIRE-GAINS closes, either ask him to accept a small surface mark there (381 MPa, u 0.83 at 0.3 mm depth) or run one elastic-plastic solve of the new shape to show the permanent strain is negligible."},
    {"severity": "follow_up", "text": "Cable knob, bottom edge of the countersink under the screw head: the smaller mouth raises it from 578/654 to 731/855 MPa at the high clamp (5.83 kN), not converged, contact edge with a rigid head. DRYFIRE-GAINS step 6 should set the torque window with this edge in view (bedding-in and loss of clamp), not from the lip alone, and add 'check the knob seat' to the after-a-dry-fire inspection."},
    {"severity": "follow_up", "text": "Knob clearances (cable 1.00 mm, Tensioner 4.05 mm) and 'M6x20 still passes the nut by 1.0 mm' are in the handoff, but clearance.json has no CableKnob entry and clearance.py cannot place that part. DRYFIRE-GAINS should measure them in CAD after the edit, including the screw head, which now sits 0.4 mm higher."},
    {"severity": "info", "text": "Clamp 'wall by the slot, z -9..-7' (459 -> 437 MPa) peaks on the edge of its own read window, in the pin's compressive contact field (s3 about -440 MPa). Read over the full width at the same z it is 475 -> 447, u 1.03 -> 0.97, and it keeps rising towards the pin's contact mark. The value depends on the window; the old/new comparison holds."},
    {"severity": "info", "text": "Clamp: a reading of 538 MPa old / 521 new at (4.33, -7.5, -13.93), at the tied M3 hole on the split face, is not mentioned in the handoff although the axial-stop reading is. It looks like an artefact of the tie and does not get worse with the new shape."},
    {"severity": "info", "text": "Tensioner corner: 398 -> 366 MPa compares the old converged value with one pass of the new shape. On the same one-mesh recipe the gain is 376 -> 363 (3.6 %), which would put the new corner near 384 MPa, u 0.83: still under 0.85, with less margin than the quoted 0.79."},
    {"severity": "info", "text": "Knob lip, cos law, u 0.95 is not converged (388 -> 436 MPa, +12 %). The surface reading off flat elements is 317 MPa (0.69), so staying under 1 is credible, but the recorded fact does not carry the 'not converged' label."}
  ],
  "summary": "Checked live CAD hashes against the scripts' sources, STEP volumes against the rehearsals (all ok, zero rebuild errors), and re-read the clamp and holder peaks from the saved FE fields; they match the handoff. No re-solve or SolidWorks replay was done.\nEach of the four parts has old and new u at 3481 N (the unchanged Tensioner slot edge by argument) and a rehearsed script with source hash, nothing saved in his CAD: pass with notes, the main one being the clamp's slot face still at u 1.02."
}
```
