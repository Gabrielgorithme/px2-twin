# FIX-TWIN11: main red on test_twin11.py, handoff

**Verdict: fixed in code. The test is unchanged.** The failing test was `test_shot_selftest_at_390`, where the in-page shot
self-test's `bolt_ok` was false. The cause is commit **6ce335e9** (BOLT-NOCK), `px2_twin/web/3d/shot.js`, in `updateBolt`
(old lines 268-277). That change added the BOLT-NOCK display pose, which moves the drawn bolt 1.5 mm ahead of the
payload's string centre and onto the CAD rest line, pitched 0.1743°. It put that offset straight into the bolt group's
own matrix. The self-tests read that matrix as the payload pose: `viewer.js` `selftestShot`, at line 2830, needs
`group.matrix` position == `poses.bolt.origin_B` within 1e-9, and `selftestSmooth` makes the same check. They no longer
matched. On a quiet PC the other 11 tests in the file passed.

## How it was found
- Ran on the branch at 65bda916, which is main plus docs, with warm build caches. The file ran 337 s: 11 passed,
  1 failed (`test_shot_selftest_at_390`, `res["pass"] is False`). Only `bolt_ok` in the self-test's `pass` depends on
  the bolt group's matrix.
- Of the 81 commits fb4833c6..46897143, seven touch `shot.js` or `viewer.js`, and only 6ce335e9 changes how the bolt is placed: `shot.js` +26 lines, with
  `display_pose` in `updateBolt`. BOLT-NOCK's handoff says `test_shot.py` was stopped at the 10 min warm limit and never
  finished, so the browser self-test never ran on that branch. No bisect was needed. The cause follows directly from
  the code: the check compares `m[12..14]` with `origin_B`, and 6ce335e9 sets `m[12..14]` to
  `(origin_B.x + 1.5, origin_B.y, z_rest(x))`.

## Fix
- `shot.js` `buildBolt`: the bolt meshes now sit in an inner group, `bolt_drawn`, inside the `bolt` group.
- `shot.js` `updateBolt`: the `bolt` group's matrix is again the payload pose (rotation, then `origin_B`), as it was
  before 6ce335e9. The inner group's matrix is `inverse(payload pose) × drawn pose`, where the drawn pose is exactly
  6ce335e9's: rotation × RotY(-pitch), at `(x + rear_face_dx, y, axis_z0 + slope·x)`. With no `display_pose`, the inner
  matrix is the identity.
- `viewer.js` `boltPoint` (follow the bolt): uses the drawn bolt, i.e. group × inner.
- Drawn pose unchanged, checked by numbers: over 1000 random poses with the bolt sim's display-pose values, the largest
  deviation of a drawn bolt point between 6ce335e9's matrix and group × inner is **1.1e-13 mm**, which is round-off
  (simulated, numpy). `docs/cad/BOLT-VANES/vane_tips.py` and its CAD Load-pose match still hold, because the drawn pose
  is the same.

## Tests
- `tests/test_line_endings.py px2_twin/web/3d/test_twin11.py px2_twin/web/3d/test_shot.py
  px2_twin/web/3d/test_motion.py::test_smooth_selftest_in_headless_browser`: **22 passed** in 890 s after the fix
  (warm build caches, other agents running on the PC). Before the fix, test_twin11.py was 11 passed and 1 failed.
  test_shot.py's own browser self-test checks the same `bolt_ok`. It also passes now. It had not run to the end since
  6ce335e9 (BOLT-NOCK's warm timeout). Both polish self-tests (follow the bolt) pass with D2.

## Decisions
- **D1: move the display offset into a child transform instead of the bolt group's matrix.**
  - Alternatives:
    - (a) Revert BOLT-NOCK's display pose. That undoes a delivered, audited coordinator change: the bolt drawn on the
      CAD Load pose.
    - (b) Edit the self-test's `bolt_ok` check, or test_shot/test_twin11. Rules 6 and 3 forbid this without Gabriel's
      word.
    - (c) Move the payload's `origin_B`. BOLT-NOCK D3 already rejected this, because `test_motion` pins it to the
      string centre.
  - Why: BOLT-NOCK D3 defines the display pose as a drawing transform on top of the payload pose. A child transform is
    exactly that. The group follows the payload pose, which is what the shot and smooth self-tests check, and the meshes
    are drawn where BOLT-NOCK put them (to 1e-13 mm). Nothing in the look or the numbers changes.
- **D2: follow-the-bolt aims at the drawn bolt's middle (group × inner), not the payload pose.** The camera follows
  what is seen. The difference is about 1.5 mm in x and 2.5 mm in z, inside the follow check's tolerance either way.
