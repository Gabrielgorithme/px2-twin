# Audit AXLE-CAP-FLUSH #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T14:26:06+01:00, branch `run2/AXLE-CAP-FLUSH`.

I checked only the round 1 blockers and the changes since then. Both blockers are cleared, so this passes with notes.

- **Flank blocker:** I re-read the stored CalculiX fields for shape A myself, and the flank, rim and bore wall numbers match the handoff. The handoff now says plainly that A misses the 0.85 target and yields where the axle presses.
- **String eye blocker:** the cam-angle sweep is now in `fit.py` and `fit.json`. The old claim that both eyes pass is withdrawn, and A has a stated way to come apart.
- **Hand checks:** the load balance, weights, energy loss and room to the cam and cords agree with the files. No protected file was touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "If Gabriel picks A: before the CAD edit, get his explicit OK on the local yield at the bore's edge in a dry fire (rim of the pressed patch u 0.91 / 1.07, flank 0.93 / 1.10, not converged). The lock's rule 28 says no yield, and the 12-23 acceptance covers the slot-face mark and the axle-end dent, not this spot by name. The coordinator's sentence says 'small dent' but does not say it is an exception to the rule."},
    {"severity": "follow_up", "text": "If Gabriel picks B: solve keyed:dry in CalculiX with real thread contact before any CAD. Its bore wall (0.65, two meshes 23 % apart) and screw joints (0.51) come only from the builder's own solver with bonded threads, and that solver read up to 30 % low round A's bore."},
    {"severity": "follow_up", "text": "If Gabriel picks A: rewrite BUILD_STRINGS.md section 8 (strap to 247 or less axle to axle instead of 240-250, cables off first, tips off with the string on) and try it once before the CAD is final. At 250 the string goes tight before the tips are off (-2.5 mm), and the removable-cap fallback in step 5 no longer exists."},
    {"severity": "info", "text": "The shot row names the bore wall as governing (A 0.46, B 0.32), but first principal tension on the slot face over the bore is higher: A 172 MPa in results.json, about 0.51 of 338; B 193 MPa in quick.json, about 0.57. Both are well under 0.85, so no choice changes."},
    {"severity": "info", "text": "The strain volumes quoted for A (6.2 / 4.6 mm3 over 0.1 %, 0 / 0.5 over 1 %) cover the bore's edge only; my re-read gives 6.6 / 5.7 and 0 / 0.4. The blind end, where the axle-end dent was accepted on 12-23, adds about 13.8 / 13.2 mm3 over 0.1 % and 0.4 / 1.5 over 1 %, which the handoff does not state."},
    {"severity": "info", "text": "The flank values 426 / 507 MPa are not in results.json. The handoff correctly points to the FE cache keys, and I reproduced both from there with model.spots."}
  ],
  "summary": "Round 2, blockers and diff only. I re-read A's cached CalculiX fields (dry fire at h 2.0 and 1.4, shot at 2.0, narrower nose): wall 305 / 341, rim 417 / 494 and flank 426 / 507 MPa reproduce, and the handoff now states that A misses 0.85 and yields locally. The eye sweep is committed in fit.py and fit.json and matches the recorded fact, the old claim is withdrawn, and load balance, grams, J and room check by hand. PASS-WITH-NOTES."
}
```
