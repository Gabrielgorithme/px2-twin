# Audit CAD-RESYNC-LAST #1 — PASS-WITH-NOTES
Run 2, 2026-12-25T13:26:12+01:00, branch `run2/CAD-RESYNC-LAST`.

The branch passes: I found nothing that would give a wrong part, a wrong number or an unsafe mechanism. The earlier audit had already passed the resync itself, so I concentrated on the commits made since then (the merge-suite fixes) and re-checked the main acceptance points.

- **CAD state:** `cad_stale` exits 0 with "No live derived file is behind its CAD", and `merge_problems()` is empty. The newest file in his `STEP` folder is dated 12-22, so nothing was written there. No protected path is touched.
- **Test edits since the last audit:**
  - The guide wall test moves from 1.78 to 1.98 mm. That matches the export read in `margins.json` (1.979 mm), and the test now also checks the 0.2 mm raise against his CAD.
  - The cable knob exemption is capped at 0.35 mm (0.311 mm actual) and fails once its "older shape" mark is removed.
  - The older-shape test now runs on two mesh sets instead of one.
  - `shot_energy` is identical to `main`.
- **Tests run:** 30 tests in the six affected files pass. This took about 7 minutes, over the 5-minute allowance, because `test_view_mesh.py` alone took 395 s.
- **Energy check by hand:** 15.51 J × 0.812 gives 12.60 J. The energy not reaching the bolt rises from 2.80 to 2.91 J with the heavier cams. The loss shrinks as the bolt gets heavier and turns into a 0.02 J gain at 400 gr, which is what added cam mass should do.

I did not re-run any FE solve or open SolidWorks.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Queue one task that re-solves the stress pictures of RearLimbHolder (2), Sear (latched) and TriggerLeft on the 12-25 shapes, then drops their 'older shape' marks. tests/test_field_shape.py OLDER only names 'next holder solve', 'next latched sear solve' and 'next trigger solve', and the handoff says no queued task covers them. The lock wants a queued task behind each temporary exemption (12-16). The page marks these pictures honestly meanwhile."},
    {"severity": "info", "text": "The cable knob exemption in test_view_mesh.py is sound: 0.311 mm at most against a 0.35 mm cap, median 0.009 mm so no pose error, and it fails once the 'older shape' mark goes. CAD-RESYNC-MOUNT is queued to end it."},
    {"severity": "info", "text": "px2_twin/sims/shot_energy/sim.py is back to main's bytes, so its comment gives the crown_tpu axle offset as 7.76 mm while the build now uses 7.86 mm. Comment only, no number is affected."}
  ],
  "summary": "Verified: cad_stale exits 0 with no live row behind, merge_problems is empty, nothing newer than 12-22 is in STEP, no protected path is touched, shot_energy is identical to main; the 1.98 mm guide wall matches the export read (1.979), and the energy change 12.64 -> 12.60 J fits the added cam mass by hand (15.51 J x 0.812).\nI read the test edits made since the earlier audit and none weakens a check without a cap and a stated reason; 30 tests in six affected files pass (about 7 min, over the 5 min allowance). No FE re-solve and SolidWorks not opened. Verdict: pass with notes."
}
```
