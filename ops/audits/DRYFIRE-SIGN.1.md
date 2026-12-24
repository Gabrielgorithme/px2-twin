# Audit DRYFIRE-SIGN #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T06:05:39+01:00, branch `run2/DRYFIRE-SIGN`.

I found no blockers, so DRYFIRE-SIGN passes with notes. The sign fix is right, the recorded loads match the run files, and no test was weakened.

- **Sign fix:** by hand, the old half length minus twice the 0.3407 mm arc is 237.324 mm, against 237.325 mm for the drawn string. The other places that compute this arc use the drawn Load pose, behind the straight line, where the sign doesn't change.
- **Loads:** every recorded value matches `sign.json`, `shot_load.json` and `rows.json`. Halving the time step moves the peak by less than 0.01 %. The part table scales correctly from the old loads.
- **Flagged test edits:** the new pins follow from the lower shot load and higher dry-fire load, with the same tolerances. The removed assert in `test_build.py` is replaced by taking the higher of the two recorded loads, which is stricter than using the new one alone.
- **Tests I ran:** the selected past-brace, effort and effort-timeline tests passed. So did all 9 in `test_ringdown.py`, the cam fatigue test and the edited knob-note test. I did not run `test_page_readouts` or the rest of `test_build.py`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Settle the dry-fire cable load, 3585 N (tip and cam tied) against about 4900 N (tip and cam free), before the new cam is cut. At 4900 N both cams (u 1.29-1.34), the knob lip (1.04-1.29) and the Tensioner slot edge (1.25) yield, the knob screw bends through (1.07) and the cable passes its assumed eye strength (1.03), so 'nothing breaks' is not shown. Use an independent model with the limb's own mass and bending, or a measured shot."},
    {"severity": "follow_up", "text": "Limb clamp: tell Gabriel the marks accepted on 12-23 grow at the corrected axle load. Slot face strain is 0.12 % at 4676 N and 0.25 % at 4901 N. A new spot in tension, 0.15 mm under the dent's rim, reads 0.50 % and 0.78 % (0.02 % before). clamp_ep.json, simulated at one density, so check that spot on a second mesh if it decides anything. Rule 28 in run2/lock/0_rules_and_sources.md still quotes 3481 N; only the coordinator can update it."},
    {"severity": "info", "text": "sign.json's 'hand' record is stale: L_new still equals L_old (238.005 mm) and on_cam_mm is 93.188. The handoff says so. By hand the new length is 237.324 mm against 237.325 drawn. No recorded fact uses it; regenerate with 'python -m docs.dryfire.sign.sign_study hand'."},
    {"severity": "info", "text": "The second method agrees on string and cable only (1768 / 3585 N). Its axle and limb tip peaks are 4521 and 3663 N against 4676 and 3871 N recorded, 3 and 5 % lower, so the recorded values are on the safe side."},
    {"severity": "info", "text": "Not run in this audit: test_page_readouts in test_twin_honest.py (its pin 'cams u 0.99' matches the computed 0.9946) and test_build.py beyond the cam fatigue test. The merge suite must cover them."}
  ],
  "summary": "Verified the arc sign by hand (238.005 - 2 x 0.3407 = 237.324 mm, drawn 237.325), the 3585/1768/4676/3871 N and 1376 N loads against the run records, the part scaling, and each flagged test edit (none weakened); selected past_brace, effort and timeline tests, all of test_ringdown, the cam fatigue test and the knob note test pass.\nPASS-WITH-NOTES: the correction and its records hold; the open 4900 N free-tip result and the larger clamp marks need follow-up. No commit made."
}
```
