# Audit FIX-TWIN11 #1 — PASS
Run 2, 2026-12-12T05:40:03+01:00, branch `run2/FIX-TWIN11`.

I checked the change and found no blockers. The verdict is PASS.

- **Cause:** commit 6ce335e9 (BOLT-NOCK), `px2_twin/web/3d/shot.js` `updateBolt`. It put the drawn-bolt offset (1.5 mm ahead of the string centre, on the CAD rest line, pitched 0.1743°) into the bolt group's own matrix. `viewer.js:2825-2830` (`selftestShot`), and the smooth self-test the same way, read that matrix and need its position to equal the payload's `origin_B` within 1e-9. That made `bolt_ok` false, so `test_shot_selftest_at_390` failed.
- **Fix:** the group's matrix is the payload pose again (rotation, then `origin_B`). The meshes now sit in an inner group `bolt_drawn`, whose matrix is the inverse of the group matrix times the drawn pose. Group times inner equals the drawn pose, so the bolt is drawn exactly where 6ce335e9 drew it. With no display pose the inner matrix is the identity. `boltPoint` in `viewer.js` (follow the bolt) now aims at the drawn bolt.
- **My own check:** I rebuilt the old and new matrices in numpy for 500 random poses. They agree to about 2e-11 (round-off), and the group's position equals `origin_B`. This matches the builder's 1.1e-13 mm claim, which the handoff correctly labels as simulated.
- **Other code that reads the bolt group:** disposal walks the whole tree, so it still frees the inner group's meshes. The self-tests read the group matrix, which is what they expect. Visibility is set on the outer group, so it still hides and shows the meshes. `.invert()` is already used in `animate.js`.
- **Rules:** no test was edited, and nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed. The handoff has the plain verdict first and a `## Decisions` section.
- **Decisions:** D1 (move the offset into a child transform) is the least disruptive option. It keeps BOLT-NOCK's display pose and its D3 rule. D2 (follow aims at the drawn bolt) is harmless.
- **Recorded fact:** it is accurate and matches the code.

I did not re-run the targeted tests, because the orchestrator already ran them green on HEAD.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [],
  "summary": "Read the full diff and handoff; cause (6ce335e9 shot.js updateBolt writing display_pose into group.matrix that selftestShot/selftestSmooth compare to origin_B) confirmed in code; independent numpy check of group x (group^-1 x drawn) = old drawn pose to ~2e-11, group translation = origin_B; other users of bolt.group unaffected; no tests or read-only paths touched. PASS."
}
```
