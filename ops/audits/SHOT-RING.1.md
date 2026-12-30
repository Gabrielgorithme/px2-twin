# Audit SHOT-RING #1 — PASS-WITH-NOTES
Run 2, 2026-12-30T10:09:48+01:00, branch `run2/SHOT-RING`.

The three fatigue results and the pin-hole solve hold up, so this passes with notes. None of the points below blocks the merge.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Tensioner's new low edge (TENSIONER-EDGE-CAD): its spec judges only the dry fire. Run docs/ballistics/shot_ring/arm.py on the saved new shape before the part is cut. In ordinary shots today's shape counts u 0.88 at 1327 N and 1.01 at 1520 N (2 % damping, simulated, one density), against the 0.85 target. CAD-RESYNC-RISER's new low-edge row should carry a 25 000-cycle fatigue figure too, not only yield."},
    {"severity": "follow_up", "text": "Cam string post: rows.json `cam_post_neck_fatigue` still says margin 1.47 with no word on ringing. This task's results.json gives u 0.85 / 0.80 at 2 / 5 % damping, a margin of 1.18 / 1.25 against Gabriel's real limit of 1.3 (rule 26), and calls it not settled. Add that sentence to the row's note and list it as a known open point in CUT-GATE, because the cam is the hardest part to remake."},
    {"severity": "info", "text": "The pin-hole solve also has the riser's rear thread at 447 MPa, u 0.97, no yielding (hole.json, `riser thread rear`). README and handoff quote only the hole's riser side (307 MPa, 0.67). The same glued-thread spot read 405 to 416 MPa in HOLDER-PINHOLE's dry fires, and is already 332 MPa from the screw's pull alone. holder_ends.py says a real thread lets go most of that side force, so it is not a finding, but it should have been mentioned."},
    {"severity": "info", "text": "Pin hole u 0.80 is one density at u over 0.6, and is labelled so. The original spec asked for two; the frozen acceptance line does not, and the scope cut on main (51aab4fd0) dropped the solve. HOLDER-PINHOLE's finer mesh raised the same spot by 4 % (256 to 267 MPa), which would give about 0.83, still under 0.85."},
    {"severity": "info", "text": "The riser row scales all four pushes up to the design shot, including the post's, which does not grow and relieves the window. Scaling only the push along the limb gave 1.5 to 2.5 % more on four runs I checked, so u about 0.49 instead of 0.48. Not material."}
  ],
  "summary": "Verified from the saved histories and FE cache: root push 800 against 726 N, row arithmetic (riser 0.479, holder 0.732), the counting on a known case, the ringing start condition, the 471 Hz arm response, the pin-hole load (2 x 2689 N) and 367/460 = 0.80; the diff touches no forbidden file and weakens no check.\nThe frozen acceptance is met and the recorded facts match their files: PASS-WITH-NOTES, with two follow-ups (Tensioner's new edge in ordinary shots, cam string post's row note)."
}
```
