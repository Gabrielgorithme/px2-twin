# Audit TWIN-HONEST #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T13:19:51+01:00, branch `run2/TWIN-HONEST`.

TWIN-HONEST passes with notes. The only change since the last audit is the merge of main and a handoff update, and the numbers hold on the merged tree.

- **Merge:** the one conflict, in `hud.js`, keeps both sides: the true dry-fire peaks and main's over-travel strain. No protected file is touched.
- **Numbers re-read on the merged tree, using the page's smooth timeline:** every handoff number I re-read matches. The cam is u 0.975 on the page and 1.02 in the design case. The design dry fire gives cam 1.89, knob screw 1.40 and knob lip 1.01.
- **Test guard flags:** neither is a weakened check.
  - The skip only applies when no browser is installed.
  - The hand-force pin became stricter: 114.04 N PASS is now 127.07 N WARN, with the 120 N limit unchanged.

I ran no pytest this round, and I left the branch as it was.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The handoff says its numbers were not re-read after main was merged. I re-read the main ones on the merged tree with the smooth timeline, p2_sized. 190 gr: best estimate 43.78 m/s, 11.80 J (10.82 to 12.70), upper 45.33 m/s. Dry-fire peaks: 1418 / 2906 / 3802 / 3175 N, against highest timeline samples of 1416 / 2897 / 3792 / 3165 N. Hand force: 88.4 N of 120. All match the handoff."},
    {"severity": "info", "text": "Test guard flags: the pytest.skip only applies where no Edge or Chrome is installed. The test_gabriel_limits pin went from 114.04 N PASS to 127.07 N WARN because the 12-01 preset is now judged with the string on the hooks. That is stricter, and the 120 N limit is unchanged."},
    {"severity": "info", "text": "The builder has no finished pytest result on the merged tree for test_twin_honest, test_timeline_gaps or test_shot, and I ran no pytest this round. The targeted tests cover only line endings and px2_twin/effort, so the merge suite must run these. A cold build took about 550 s to warm on the busy PC, so a timeout there is not by itself a defect."},
    {"severity": "info", "text": "The axle pin reads u 1.12 in the design dry fire on the page (CAD steel, 620 MPa) and 0.53 in the design table (hardened dowel, 1300 MPa). The page is the stricter of the two, and the handoff states the reason."}
  ],
  "summary": "Checked the diff since the last audit (merge of main, hud.js conflict, handoff text) and both guard flags: both sides of the conflict kept, no weakened check, no limit changed, no protected file touched.\nRe-read the merged tree's own answers for the 190 gr shot and the dry fire: effort rows, design case, dry-fire peaks, best estimate and hand force match the handoff and the rejudge table; hand check 0.764 x 15.446 J = 11.80 J = 43.8 m/s. Verdict: pass with notes, nothing committed."
}
```
