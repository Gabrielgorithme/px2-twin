# Audit BOW-JUMP #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T18:02:07+01:00, branch `run2/BOW-JUMP`.

I found no blocker, and I committed nothing to the branch. My checks used the cached cocking packs and two short scripts of my own; I ran no pytest and no browser.

**Numbers I recomputed on `p2_sized`:**
- **Force match:** the hooks table and the hand-over table differ by 0.173 % at the rear stop and 0.171 % at the nut's touch.
- **Nut touch:** the new pose table starts within 0.078 deg of cam and 0.035 mm of axle from the hooks table. That fits the claimed 0.077 mm cam step, under the 0.1 mm limit.
- **Teeth letting go:** the cam's motion fades smoothly to almost nothing at the end of the table (0.003 deg over the last 0.29 mm), as it should where the teeth leave the cord. The string tension is 199.8 N at the start and 199.9 N at the end, so no force jump hides there. I did not recompute the 0.028 mm step itself; the targeted browser test covers that crossing.
- **Interpolation error:** at most 0.013 mm and 0.009 deg, as claimed.

**`p2_pick`:** the two tables differ by 8.08 % at the rear stop, so parking it follows the spec's 1 % stop rule.

**Code:** Play and the timeline both take only poses and shapes from the new table. Force and strain values still come from the old rows. No existing test or threshold was changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "p2_pick in Play still jumps at the hand-over (cam 6.5 mm at the nut's touch, 1.9 mm when the teeth let go, builder's figures). Its hooks table is solved on the old kink |y| 10 seat and its hand-over table on the teeth as built, 8.1 % apart in force. If p2_pick stays selectable in Play, re-solve its hooks table on the as-built teeth seat, or mark the build as superseded there; Play's cocking forces for it are on the old seat too."},
    {"severity": "info", "text": "test_toy_loads, listed in the spec's test budget, is not in the targeted tests and the handoff does not report it as run. The diff leaves force and strain values alone, so the risk is low; the whole suite at merge should cover it."},
    {"severity": "info", "text": "handover_bow gates on the force difference at the rear stop and the nut's touch only; the difference over the whole shared stretch is folded into off_by after the gate. On p2_sized it is 0.17 % overall, and the timeline test asserts off_by <= 1 % when joined, so nothing is wrong today."},
    {"severity": "info", "text": "The 0.028 mm step where the teeth let go was not recomputed in this audit; it rests on the builder's table and the targeted browser test, which passed."}
  ],
  "summary": "Read the diff and recomputed from the cached packs: force match 0.17 % (p2_sized) and 8.1 % (p2_pick), pose join at the nut's touch (0.078 deg cam, 0.035 mm axle), tension at both ends of the shared stretch, interpolation errors, and the cam's smooth stop at teeth release.\nForce and strain values still come from the old rows, no check was weakened, and p2_pick is parked under the spec's own 1 % rule: pass with notes."
}
```
