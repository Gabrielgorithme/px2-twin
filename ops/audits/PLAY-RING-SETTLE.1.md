# Audit PLAY-RING-SETTLE #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T22:21:31+01:00, branch `run2/PLAY-RING-SETTLE`.

The work passes. The wobble now runs at the shot's own slow motion to the end of the ring-down, and I found no blocker.

- **The flagged tolerance is right.** `test_toy_shot.py` changed the ring-down factor from 1/20 to 1/400. That is the change Gabriel asked for on 12-21. The new check is tighter (1e-15 against 1e-12) and also refuses an empty list.
- **Hand check of the time on screen.** Taking the ring-down end minus the BAL-03 end from the packs, times 400:
  - 190 gr: (127.707 - 8.227) ms gives 47.8 s.
  - 250 gr: (137.914 - 8.574) ms gives 51.7 s.
- **Dry fire.** The run leaves the tables at 6.841 ms and the string crosses brace at 6.675 ms, so the 0.17 ms figure holds.
- **No jump at rest.** For the dry fire, a 13.76 mm smoothstep over 48 frames gives a peak of 0.430 mm per frame, which matches the report.
- **Grab-again rule.** It keeps the same threshold; only the variable was renamed.
- **Files touched.** No sim, pack or timeline file is in the diff.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "px2_twin/web/3d/test_toy_loads.py was edited (shot at 1/100, ten frames per call; assertions unchanged), but neither the builder nor this audit has a full pass of the file. It is not in the targeted tests, so the merge suite is its first full run. By hand, 137.9 ms at 0.5 ms per frame is 276 frames, inside the 400-frame loop."},
    {"severity": "info", "text": "docs/twin/TOY_DECISIONS.md rows D2 and B1, and the D2 row of docs/twin/TOY_PLAN.md (line 534), still say the shot eases to 1/20 through the ring-down. The superseded fact covers it; only TOY_PLAN section text was updated."},
    {"severity": "info", "text": "Play's ring-down alone is one 60 Hz frame shorter than the timeline's (47.78 against 47.80 s at 190 gr, 51.73 against 51.75 s at 250 gr) because of where the first frame falls. With the 0.8 s blend to rest it lasts longer, so the acceptance line is met."}
  ],
  "summary": "Read the whole diff; checked the wobble's end and screen time by hand from the pack events (47.8 s and 51.7 s at 1/400), the dry-fire end 0.17 ms after brace, the blend step, and the grab rule's unchanged threshold; compared them with the test's own report.\nThe flagged 1/20 to 1/400 test change is the requested behaviour with a tighter tolerance; no sim number changed and the recorded facts hold. PASS with info notes only."
}
```
