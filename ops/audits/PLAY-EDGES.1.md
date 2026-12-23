# Audit PLAY-EDGES #1 — PASS
Run 2, 2026-12-23T00:48:42+01:00, branch `run2/PLAY-EDGES`.

PLAY-EDGES passes: the six open findings are fixed at their cause, and each has a test. Finding 3 was already fixed by TOY-FE-SHOT.

- **Unproven assertions:** the handoff said two assertions had never been seen failing. I undid each fix temporarily, and both tests failed at exactly those assertions. I then restored the file, and the worktree is clean.
- **Flagged skip:** `pytest.skip("no Edge/Chrome...")` is the same no-browser guard the file's other browser tests already use. It sits in the fixture for new tests only, so no check is weakened.
- **Existing assertions:** no line was removed from either test file.
- **Scope:** no simulator, data, `run2/`, `ops/` or `CLAUDE.md` file is touched.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [
    {"severity": "info", "text": "The two assertions the handoff lists as never seen failing are now shown to catch their faults. With the setLiteRender(false) line of leave() removed, test_edges_leaving_play_ends_light_drawing fails on detailOverride 'lite'. With the old boltShown condition back, test_edges_late_answer_leaves_play_its_parts fails on 'no bolt on the rail at rest in Play'. The file was restored afterwards."},
    {"severity": "info", "text": "The flagged pytest.skip is the same no-browser guard as the file's existing skipif marks, placed in the fixture of the new tests only. No existing assertion or threshold was removed or changed."}
  ],
  "summary": "Read the whole diff against review findings 1, 2, 4, 5, 6 and 7 (3 was fixed by TOY-FE-SHOT): payload swap under Play, retries and messages, bolt request queue, playback pause, reset letting go of the lever; no simulator, data or protected file touched.\nUndid the two fixes the builder had not proven and saw both tests fail at the right assertions, then restored the file; the flagged skip is legitimate. PASS."
}
```
