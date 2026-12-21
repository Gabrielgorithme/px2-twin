# Audit PLAY-CUSHIONS #1 — PASS-WITH-NOTES
Run 2, 2026-12-21T18:29:45+01:00, branch `run2/PLAY-CUSHIONS`.

I'm passing PLAY-CUSHIONS with notes. In Play the three cushions now follow the carriage using the timeline's own rule, so the E5 exception is gone. Two parts of how the builder got the agreement test to pass need the coordinator's eye: it widened three existing exception rows and added a new one.

**What I checked**
- **The ported rule:** `px2_twin/web/3d/toy/cushions.js` matches `cushion_poses` in `cycle_smooth.py`, including the "first on a tie" rule and skipping zero-length segments.
- **Its inputs:** the new `cushion_law` in `server.py` passes the same inputs as `_sm_cushions`. That covers the pin offsets, the front arc (stored as x, z) and the closer-rod path sorted by progress.
- **What Play writes:** it only writes the three cushion poses, including when the lever bounces off the stow stop. No other state reads them.
- **The new E10 row:** I ran stow_kinematics on the `asbuilt_2026_12_01` preset. The largest turn between neighbouring path segments came out at 0.249 deg, the size E10 claims. The "tie" explanation is sound: when the closer rod sits exactly on a path vertex, its distance to both neighbouring segments is zero, and rounding decides which one's angle is used.
- **Weakened checks:** `test_toy_accuracy.py` is unchanged, and no threshold moved.

**What needs the coordinator**
- **Spec conflict:** the spec says no other exception row may change, yet E2, E6 and E8 were widened (E2 0.0937 → 0.126 deg, E6 0.32 → 0.339 N, E8 0.364 → 0.398 deg / 0.165 → 0.180 mm). The builder traces this to TRIG-INSERT, which is already merged and an ancestor of this branch, re-running the trigger and latch tables. Play's cushion code never writes the poses those rows cover. Under the lock, updating values after an approved change, shown old vs new, is the coordinator's call. The handoff shows old vs new and asks the coordinator to reject it if those sizes weren't the builder's to move.
- **Acceptance met through E10:** at samples 24 and 168 the closer cushion's angle is 0.081 deg off against a 0.06 deg tolerance. E10 covers it at 0.249 deg, so the result depends on accepting E10. A real fix would need a change to `cycle_smooth.py`, which the spec forbids.

I committed nothing to the branch.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Coordinator: confirm the E2/E6/E8 size changes in docs/handoffs/TOY-ACC.md (E2 0.0937->0.126 deg, E6 0.32->0.339 N, E8 0.364/0.165->0.398 deg/0.180 mm). They go against the spec's 'must not change any other exception row'. The cause is TRIG-INSERT (ancestor of this branch) re-running the trigger and latch tables, not this task. Old vs new is shown in the handoff, so this is lock scope 'values updated after an approved change'. Also check why the merge suite after TRIG-INSERT did not catch test_play_accuracy failing."},
    {"severity": "follow_up", "text": "E10 (closer cushion angle, catch/unstow and stow/tilt) is a tie inside cycle_smooth.cushion_poses' own rule: on a path vertex, rounding picks which segment's angle is used. Give the rule a continuous tangent at vertices (for example average the two neighbouring segments) in cycle_smooth.py, then remove E10. Until then the acceptance's 'within existing pose tolerance' holds only through E10 (0.081 deg seen against a 0.06 deg bound at samples 24 and 168)."},
    {"severity": "info", "text": "E10 is sized at the path's largest vertex turn (0.249 deg, which I confirmed from a stow_kinematics run on asbuilt_2026_12_01), not the 0.081 deg seen. That is looser than needed but bounded by the rule itself, and display only."},
    {"severity": "info", "text": "The handoff's rework paragraph quotes E2 0.125 deg / E6 0.338 N; the table carries 0.126 / 0.339 (rounded up). Not material."}
  ],
  "summary": "Checked cushions.js line by line against cycle_smooth.cushion_poses and cushion_law against _sm_cushions' inputs; the Play-only write paths; test_toy_accuracy.py unchanged with no threshold moved; E10's 0.249 deg max vertex turn and the tie mechanism reproduced from a stow_kinematics run. PASS-WITH-NOTES: the E2/E6/E8 resizes (caused by TRIG-INSERT, contrary to the spec's no-other-row line) and the new E10 row need the coordinator's confirmation."
}
```
