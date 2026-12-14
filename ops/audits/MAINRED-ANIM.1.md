# Audit MAINRED-ANIM #1 — PASS
Run 2, 2026-12-14T20:24:23+01:00, branch `run2/MAINRED-ANIM`.

I found no defect. The fix is correct and the test was not loosened.

**What I checked**
- **Diff scope:** the branch changes only `viewer.js` (`selftestAnim`) and the handoff. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed. `test_animate.py` is unchanged, and so are its 0.5 mm limit at line 222, its thickness and root checks, and its timeouts. There is no skip.
- **The check follows the rig:** in `animate.js`, `poseLimbPoints` pushes each limb point sideways by `crownSign * limbCrownOffset(sd)` along the left normal `(-ty, tx)`. Here `sd` is arc length along the sim polyline `C`, starting at `C[0]`. The self-test now does the same thing. It walks arc length `sArc` from `sim[0]` on the same `points_B` points. It uses the same left normal `(-ty/tl, tx/tl)` and the same `crownSign`, which the rig stores at `lb.posed.crownSign` in `deformLimb`. So the target line is exactly where the rig means to draw the limb, and the 0.5 mm test still catches a misplaced mesh. With the sign flipped, the error would be about 2 × 0.96 − 0.5 mm, roughly 1.4–1.9 mm.
- **Raw-distance number:** `full_draw_midsurface_vs_sim_max_mm` measures from the target point, which is the sim point shifted by offK along +Nk. To get the distance from the bare sim point it adds offK on one side (dp + offK) and subtracts it on the other (dm − offK). That is correct for the c>0 = +Nk side convention.
- **My own check:** I computed `limbCrownOffset` by hand. It is 0.96 mm between s = 15 and 28 mm and 0 below s = 2.5 mm and above s = 60 mm. So the old check's reading of 0.908 mm is explained by the crown offset alone (amp 0.96 mm, max over the sim points ≤ 0.96). It is consistent with a mesh that sits on the offset line and is about 0.9 mm off the bare sim line. That supports the named cause: CAD-TOUCH's drawing-only offset, not FE-MOVE3.
- **Main has moved on:** since the merge base 36da32ff, main has added the TRIG-HOLD commits. They touch `px2_twin/sims/latch_contact/sim.py` and `run2/` files, but nothing in `web/3d` or the limb sims. The fix should therefore still hold when merged with main. I did not test the merge itself.
- **Decisions:** the choice keeps Gabriel's requested crown clearance and the 0.5 mm limit, and it is the least disruptive option. Neither alternative fits: removing the offset would undo his fix, and raising the limit would loosen the check. No safety margin changes. The recorded facts match the code and the handoff, and the 0.908 mm figure is correctly labelled as simulated.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    "Main has moved past the merge base (TRIG-HOLD commits); they touch only px2_twin/sims/latch_contact/sim.py and run2/ files, none in web/3d or the limb sims, so the merge should not affect test_animate.py. The merge-time suite confirms it."
  ],
  "summary": "Checked the viewer.js self-test change against animate.js poseLimbPoints: same arc-length origin, same left normal, same crownSign and same limbCrownOffset. The test file, its 0.5 mm limit and its timeouts are unchanged with no skip, and a hand evaluation of limbCrownOffset (0.96 mm plateau) accounts for the old 0.908 mm reading, which supports the named cause. PASS."
}
```
