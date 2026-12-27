# Audit GUIDE-LUG #1 — PASS-WITH-NOTES
Run 2, 2026-12-27T03:01:32+01:00, branch `run2/GUIDE-LUG`.

Round 1 left no blockers. The only change since then is a merge of main, and I checked that nothing was lost in it.

- **Merge:** the builder's added lines are the same before and after it; one line only moved within `classification.json`. The only main line changed is a trailing comma in that file. The JSON parses, there are no conflict markers, and no protected file is touched. Main's new commits don't change the guide, the plates or the carriage.
- **CAD:** `BoltGuide.SLDPRT` on disk still has the hash of the last recorded save (b03a073b...).
- **R20 geometry, by hand:** a 20 mm round on a 20° corner at x 147.6 should run from 144.07 to 150.92. The change log says 144.06 to 150.92, clear of the top round at 151.8.
- **Stress at the foot, by hand:** scaling the old u 0.90 by the peak factors 1.04/1.38 gives 0.68, which matches the reported value.
- **Acceptance:** the front lug is at 0.65 at 9 in 10. The older sum of peaks (0.87 to 0.90) is also reported, with the reason. The play of 0.05 mm, 0.1 mm at most, is in the machining and assembly notes; these parts have no drawing sheet.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The front pads' overlap with the guide's underside (up to 0.115 mm at x -171) is still in the CAD. It is already queued as GUIDE-PAD, which depends on this task and asks for at least 0.30 mm of room and a room check that covers the pads. No new queue entry is needed."},
    {"severity": "info", "text": "The sketch_quality, edit_test and patch_audit evidence is in docs/cad/GUIDE-LUG/CHANGE_LOG.md. The handoff names that file but does not say the tables are there."},
    {"severity": "info", "text": "SolidWorks was not reopened in this round. Zero rebuild errors and intact mates rest on the builder's replay and read-back; the file on disk still has the recorded saved hash."}
  ],
  "summary": "Only a merge of main since round 1, which had no blockers: the builder's lines are intact, main lost nothing, no protected file is touched, and BoltGuide on disk matches the recorded hash.\nHand checks agree: the R20 round spans x 144.07 to 150.92, and u 0.90 x 1.04/1.38 = 0.68. Front lug 0.65 at 9 in 10, play in the notes. Verdict: pass with notes."
}
```
