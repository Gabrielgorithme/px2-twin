# Audit TENSIONER-SLOT-CONTACT #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T10:35:45+01:00, branch `run2/TENSIONER-SLOT-CONTACT`.

Both round 1 blockers are fixed, and I found no new blocking defect.

- **Preload:** the solved screw tension with no cable load is 4214 N at the low end and 5827 N at the high end. That matches BOW-PAPER's 5.0-5.6 N·m (4.17-5.83 kN).
- **Slot-edge stress:** the new 493 MPa at 3005 N matches my own round 1 solve at about 4.3 kN.
- **Derived numbers:** I recomputed the yield onsets, the stress cuts needed for u 0.85, the MPa/kN slopes and the 0.5 mm plastic depth. All agree with the handoff.
- **Scope:** the branch changes no protected file and no test.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Tensioner knob slot, outer forward edge B(-187.7, 36.4, 17): at the specified knob clamp, the dry fire at 3005 / 3245 N gives u 1.07 / 1.17 on 460 MPa at the low end and 1.00 / 1.10 at the high end. Add metal round the slot's nose (geometry first) and re-solve low_3005 and low_3245 in this contact model. The edge stress must drop about 21 % / 27 % to reach u 0.85. DRYFIRE-REJUDGE should use this spot as the Tensioner's governing one."},
    {"severity": "info", "text": "With a loose, frictionless screw at the shot, results.json loose_h40 also shows 303 MPa von Mises (0.90 of 338) at the wall's top contact edge (-188.41, 40.99, 17). The handoff leaves contact edges unjudged as mesh-dependent, but does not quote this value beside the loose-screw u 0.75. It is outside the specified assembly."},
    {"severity": "info", "text": "The yield onset at the high clamp (3011 N) is interpolated between 3005 and 3245 N, and the low one (2835 N) between 2700 and 3005 N. Neither is extrapolated, so the 'inter/extrapolated' label is only cautious."},
    {"severity": "info", "text": "The 0.5 mm plastic depth is not a field in results.json, only the yielded box is. I recomputed it from the cached field 5eb8a11f9248514b: 0.49 mm past the R3.05 wall."}
  ],
  "summary": "Both round 1 blockers are fixed: shot, 3005, 3245 and 3481 N are re-solved at BOW-PAPER's clamp (4214 / 5827 N read with no cable), judged at the low end, two densities at 3245 N (-0.1 %), and the facts, table and next steps are restated.\nChecked against results.json, my round 1 solve (493 MPa at 4.32 kN), recomputed onsets, slopes and stress cuts, and the plastic depth from the cached field; no protected file or test changed. Pass with notes."
}
```
