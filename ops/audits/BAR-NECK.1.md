# Audit BAR-NECK #1 — PASS-WITH-NOTES
Run 2, 2027-01-02T12:35:30+01:00, branch `run2/BAR-NECK`.

BAR-NECK passes with notes: I found no blockers. I did not rerun the strength solves; I checked those numbers against the stored results in `judge.json` and `plate.json`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Mount corner at the top of the load band: in docs/tens_topo/judge.json (ring neck / neck_fine, 'corner, low', 0.5 deg down, frequencies x1.03) it reads u 0.914 / 0.909 at 5050 N. Scaled by hand to the 5350 N band end (x1.059) that is about 0.97 of yield, and the same row's 'worst' stress (432 MPa) scales to about 0.99. BAR-TOP-LOAD solved 5350 N only at the knob hole. Action: read the redrawn corner with ringing at 5350 N before the bar is cut, and record it as the combined worst case. It stays under yield by scaling, but with almost no margin."},
    {"severity": "follow_up", "text": "BAR-FLARE-CAD, replacing Skin_Arms: the swap in SolidWorks was never tried (the handoff says so), and ramp and R12 are not sizes he can type. After the join, run tools.seam_check on the STEP exported from his part and cut across part x 21.8. Edit the bar and Sketch13 (Bar_Ramp_A 138, Bar_Crown_R 12) together: gaps.json shows the new bar overlapping the old plate edge by 0.17 mm."},
    {"severity": "info", "text": "arms.json's last row ('off Tensioner_neck.step, holes left out, most': 0.01) is written by no script in the repository. My own comparison supports it: every place where the arms body is more than 0.02 mm off the finished bar is a filled cross screw, M3 or knob hole."},
    {"severity": "info", "text": "check.py's lengthwise cuts leave out y -3.5 to 3.4. I cut there too (y -3 to 3): the underside is within 0.007 mm of the drawn line, with no ledge."},
    {"severity": "info", "text": "Middle of the bar reads 0.794 coarse / 0.707 fine, 11 % apart, so it is not converged by the 5 % rule. The handoff shows both values; the finer one is lower and the spot does not govern."}
  ],
  "summary": "Meshed the STEP files myself: underside within 0.014 mm of flat, R3.5, 42 deg, R12, flat on 11 lengthwise cuts; 0.012 mm at most moved outside the neck; least plate gap 0.300 mm. Ring, shot and plate-edge numbers match judge.json and plate.json (read, not re-solved); Gabriel's yes is recorded in the handoff; no test, limit or protected file changed.\nVerdict: pass with notes; the one engineering point is the corner at 5350 N with frequencies 3 % off, about 0.97 by hand scaling."
}
```
