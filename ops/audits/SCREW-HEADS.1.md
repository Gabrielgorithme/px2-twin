# Audit SCREW-HEADS #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T17:18:45+01:00, branch `run2/SCREW-HEADS`.

The proposal passes. I made one doc fix on the branch: the front limb holder's row in `docs/mfg/CUT_GATE.md` didn't say it waits for the new CAD. Gabriel could have cut today's 6 mm, M4 holder to go with M3 holes in the riser.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "SCREW-HEADS-CAD: RiserStock, both limb holders, both outer body plates and the screw lists must change together. Until then the real parts are protected only by lines in docs/mfg/CUT_GATE.md. docs/mfg/MACHINING_NOTES.md line 156 still tells him to screw the rear holder on with M4 x 8 before reaming; change it to the M4 x 10 low head in the same task."},
    {"severity": "follow_up", "text": "SCREW-HEADS-CAD: the bow body's M3 x 25 countersunk screw leaves only 0.58 mm of plate at the edge. Its u 0.61 is a hand sum with an assumed factor of 3 and a Ø6.2 countersink. Measure the edge distance (3.68 mm) on his CAD before adding the countersink, and keep Ø6.2 as a maximum on the bench sheet: a deeper cut quickly thins that edge."},
    {"severity": "info", "text": "Front holder fatigue, recomputed with the builder's Goodman rule: 0.72 for 250 to 334 MPa, the cycle between rest and the worst instant. From zero to 334 MPa it would be 0.99, but the limb presses the pad at rest, so that is not a shot cycle."},
    {"severity": "info", "text": "The superseding figure for today's rear pin hole (348 MPa, u 0.76) is from one mesh, 0.20 mm. The proposed shape, same load and mesh size there, moved only from 332 to 327 MPa when refined to 0.14 mm."},
    {"severity": "info", "text": "The rear screws go from 12.9 to 10.9. In the shot solve their shank stress with bending stays between 254 and 285 MPa, so the swing is small, and the hand check gives u 0.63."}
  ],
  "summary": "Checked: the four recorded facts against their JSON rows, live CAD hashes of eight parts, the front holder model against his STEP (same volume, full overlap), the new volume 3580.2 mm3, ring and shot loads against SHOT-RING, mesh convergence, the screw, thread, cone and Goodman hand sums, the picture, and that no test, CAD or protected file is in the diff. Not re-solved: the FE runs.\nPass. One audit fix committed, one line in docs/mfg/CUT_GATE.md: the front limb holder also waits for its flush-head CAD."
}
```
