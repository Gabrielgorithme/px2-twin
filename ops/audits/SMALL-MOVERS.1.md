# Audit SMALL-MOVERS #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T05:49:48+01:00, branch `run2/SMALL-MOVERS`.

Nothing blocks the merge. The parts stay within the 0.1 mm overlap limit in both modes, on the committed records and on my own finer sweeps of the 12-22 mesh.

- **Arm against carriage:** worst overlap 0.0046 mm, over 7 heights and 0.07 mm steps of carriage travel.
- **Plunger against stop bolt:** 0 mm overlap, with a gap of at most 0.019 mm over the trigger's travel.
- **Sear spring against sear:** the committed table does exceed 0.1 mm, but only beyond about -4.3 deg of sear turn. I read the turn the page actually draws, and its lowest value on this mesh is -2.52 deg, where the overlap is about 0.02 mm or less.
- **Test changes:** the `skipif` only applies when no Edge or Chrome is installed. The Play counters test now lets only the two twisted springs' own position and normal buffers change. That edit is identical to the coordinator's commit, and the nightly test passes on this branch.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "Test guard flag checked: the skipif in test_small_movers.py applies only when no Edge/Chrome is installed, so no check is weakened. The test_toy_perf.py edit is identical to the coordinator's 7ac2bd21: only the position and normal buffers of the two twisted springs may change, and only when drawn by that spring and its outline. The handoff says it was not run; this audit ran test_play_frame_counters with PX2_RUN_NIGHTLY=1: 1 passed in 48 s."},
    {"severity": "info", "text": "On px2_2026-12-22 the sear-spring table overlaps the sear by more than 0.1 mm beyond about -4.3 deg of sear turn (0.114 mm at -4.5, 0.158 mm at -5.4), although the comment on SEAR_TURN in small_movers.py says the cycle uses -5.4 to 34.2. The poses dumped from the page for p2_sized run from -2.52 to 38.4 deg, where the overlap is about 0.02 mm or less, so acceptance holds. The comment's range does not match this mesh."},
    {"severity": "info", "text": "The recorded 0.005 mm covers p2_sized in the timeline and Play, and p2_pick in the timeline only. It leaves out assembled pairs (the ASSEMBLED list), the string and the limbs."},
    {"severity": "info", "text": "BOLT_LINE in small_movers.py is a typed copy of the bolt's rest line and the overlap check uses the same copy, so a later change of that line would not be caught there."},
    {"severity": "info", "text": "Not re-checked here: the handoff's statement that the test_fe_tex.py merge failure is main's own, and the test_animate, test_motion and test_outline_merge passes it quotes from the coordinator's report."}
  ],
  "summary": "Verified the diff, rule code, both test edits and the recorded fact against overlaps.json; an independent finer sweep on the 12-22 mesh gives arm to carriage 0.0046 mm and plunger to stop bolt 0 mm, and the sear spring stays at about 0.02 mm or less over the sear turns the page draws, against the 0.1 mm limit.\nPASS-WITH-NOTES: acceptance is met in both modes with one shared rule marked as a display rule, and the nightly Play counters test passes on this branch."
}
```
