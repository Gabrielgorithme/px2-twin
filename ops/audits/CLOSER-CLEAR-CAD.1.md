# Audit CLOSER-CLEAR-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T16:36:31+01:00, branch `run2/CLOSER-CLEAR-CAD`.

I found no blockers, so this passes with notes. The pinch is real on the old bushing and gone on the new one, the latch still catches 0.45 mm before the stop, and the nut and midarm are unchanged.

- **Pinch:** I re-ran the SolidWorks check on Gabriel's saved files. The old bushing and the nut share 0.782 mm³ and the new one shares 0, in both orientations, with 0.40° to spare.
- **Latch margin:** I re-solved the nominal case and got a catch at 0.450 mm and a miss at 0.475 mm. An exact Ø5.1 circle gives the same. I read the 1000-build figures from `margin_new.json` and did not re-run them.
- **Part:** my hand-calculated volume is 52.655 mm³, which matches the CAD. The sketch is editable and meets the agent standard, and `patch_audit` finds no patch features.
- **CAD state:** `PX2` opened read-only shows no rebuild or mate errors in either configuration. Of the 231 files in the backup, only the two bushing files differ from his current CAD.
- **Branch:** nothing changed under `run2/`, `ops/`, `tests/` or `CLAUDE.md`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Put a flange check on the build/inspection list: the closer bushing flange must measure 5.1 +/-0.1 mm, and on the assembled bow the latch must be seen to catch before the rear stop. With every assumed tolerance at its worst the margin is -0.031 mm (simulated), so that bow would not latch; the bushing band is the largest contributor (about 35 % of the variance)."},
    {"severity": "follow_up", "text": "CAD-RESYNC-LAST must take both bushing files into the latch export and mesh set, re-run docs/latch_margin/study.py (expect catch 0.45 mm, no pinch) and update the pinch expectation in tests/test_latch_margin.py. Until then the twin judges the old bushing (0.925 mm margin, 0.30 mm pinch)."},
    {"severity": "info", "text": "The pinch is gone at nominal only: 335 of 1000 simulated builds still pinch, median 0.047 mm, worst 0.176 mm (old: all 1000, worst 0.504 mm). The handoff says so; the recorded facts give the nominal result."},
    {"severity": "info", "text": "The margin study cuts the bushing from a coarse STEP mesh (reach 2.531 instead of 2.55 mm on one axis). My re-solve with an exact 5.1 mm circle gives the same 0.450 / 0.475 mm."}
  ],
  "summary": "Re-ran the pinch in SolidWorks on his saved files (old 0.782 mm3, new 0, 0.40 deg spare, both ways round), re-solved the nominal latch margin (0.450/0.475 mm), and hand-checked the volume (52.655 mm3); the 1000-build figures were read from margin_new.json, not re-run.\nPX2 has 0 rebuild and 0 mate errors, only the two bushing files differ from the backup, nut and midarm are untouched, and the sketch is editable: PASS with notes."
}
```
