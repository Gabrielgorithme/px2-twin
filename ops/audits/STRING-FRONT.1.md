# Audit STRING-FRONT #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T09:11:24+01:00, branch `run2/STRING-FRONT`.

I found no blockers. The string touches the guide in all 53 runs, and the guide's own spots stay at or under u 0.64. The four recorded facts match `runs.json` and `strength.json`.

I recomputed the tables from those two files and checked three raw runs. My independent checks:
- **Fatigue curve:** 264 MPa from 0 to max and 171 MPa fully reversed both come back as about 25 000 cycles.
- **Stresses:** 223 / 338 MPa gives 0.66 for a single cycle per shot at the plates' rear pocket, in line with the 0.69 reported with all cycles counted.
- **Geometry:** the mesh used has the same SHA-256 as main's 12-27 set, and its outline puts the guide's flat top at z 23.5 to 23.6.
- **Model:** the no-contact check runs repeat LIMBCLAMP-ONE's furthest x and bolt speed, and energy error stays under 0.01 J.

The main gap is that the outer plates' top strips also take hits every shot, and nobody has read their fatigue.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Read the fatigue of OutPlateV2's top strip and slot end (and the front lock) in ordinary shots at 25 000 cycles. In STRING-FRONT's runs the string also hits the deck at |y| 11.5 mm, around x -35 to -50 in the runs looked at, 168 N typical and 946 N at most (draw 01). strength.py replays only the guide and the MidPlateV2 strips, so these repeated hits have no u. The handoff says so under Limits, but nothing is queued. GUIDE-HOLD already had OutPlateV2's slot end at u 0.70 (9 in 10) and 1.06 (worst) in a dry fire, so it is not obviously a strong spot."},
    {"severity": "follow_up", "text": "Add a check of the string's centre serving to the first-shots procedure: look at it where it crosses the guide's two walls (about 3 mm each side of the middle) after the first few tens of shots. The model has 12 to 54 touches per shot in 80 ms, about 150 MPa on a 0.66 mm wall by hand estimate, and no simulation gives wear."},
    {"severity": "info", "text": "The plates' rear pocket (u 0.69) and the rear lug (0.64, by hand) are over u 0.6 but labelled one density. PLATE-CAD's handoff has the pocket's bending converged within +1.9 % and the rear lug's force on one density. The pocket would need about 23 % more stress to reach 0.85, and both figures assume every shot is as bad as the worst run, so the verdict does not change."},
    {"severity": "info", "text": "'On the slope 30 N typical' is the median over all 32 shots, counting the 12 that never touch the slope as zero (32.6 N). Among the 20 shots that do touch it the median is 63 N, the highest 242 N. The sentence proposed for guide_real.py should say which one it means."},
    {"severity": "info", "text": "The first swing stays at x -31 to -34 for 190 gr at E 37 only. With 154 and 250 gr it already comes to about x -25 to -31, so onto the R20 round in several runs."},
    {"severity": "info", "text": "The peak force depends on the assumed wall stiffness (111 N at 1e5 N/m, 721 N at 1e7), but the guide's u hardly does (0.27 to 0.39). The u values are the robust result, the newtons are not."}
  ],
  "summary": "Recomputed the touch, force, furthest-x and u figures from runs.json and strength.json, checked three raw runs, the 6061 curve (264 and 171 MPa give 25 000 cycles), the pocket stress by hand, the guide outline, and the mesh hash against main; the no-contact runs repeat LIMBCLAMP-ONE.\nAll acceptance items are answered, the recorded facts match their files and no test or limit was changed: pass, with OutPlateV2's fatigue under these repeated hits left to read."
}
```
