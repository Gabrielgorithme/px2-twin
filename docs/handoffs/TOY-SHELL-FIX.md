# TOY-SHELL-FIX: Play's two TOY-PERF hooks move under PX2V.toy

## What changed
- `px2_twin/web/3d/viewer.js` `enterPlay()`: `renderNow` (= `drawNow`) and `animFullUpdate` are now assigned on the
  `toy` object (`PX2V.toy.renderNow`, `PX2V.toy.animFullUpdate`); `PX2V` itself gains only `toy` and `applyLive`
  in Play, as TOY-SHELL's contract (`test_toy_shell.py`, "Play only adds PX2V.toy and applyLive") requires.
- `px2_twin/web/3d/test_toy_perf.py`: the six call sites renamed `V.renderNow()` -> `V.toy.renderNow()`,
  `V.animFullUpdate()` -> `V.toy.animFullUpdate()`. No threshold, budget, wait or assertion changed (diff below).
- `test_toy_shell.py` and `test_toy_lever.py` not edited (`test_toy_lever.py` never called either hook; no JS
  caller of either hook exists outside the two files above: `git grep renderNow animFullUpdate`).
- The 120 s Play wait in `test_toy_shell.py` is untouched.

## Round 2 (12-17): the merge's red was the cold lever-pack bake, now warmed before the Play waits
The orchestrator's targeted run after merging main failed all three Play waits (toy_shell 120 s, toy_perf and
toy_lever READY 300 s), alone too. Cause, measured on the branch merged with main (`scratch/tsf/bake_time.py`):
- Play (`toy/mode.js` enterPlay) fetches the cocking and lever packs. Cold, in a fresh cache folder:
  build from its file 8.9 s, **cocking pack 21.6 s, lever pack 394.7 s** (measured). The lever packs found in the
  worktrees' caches record `bake_s` 337 to 2419 s (measured, loaded PC). Any Play wait under that fails on a cold cache.
- The merge suite gives every run an empty `PX2_TWIN_CACHE_DIR`. In the full suite
  `sims/toy_dynamics/test_lever_model.py` bakes the lever pack into that folder before the web tests run; a targeted
  run of the three toy browser files has nothing before it, so Play meets the bake. Not a code break of this task.
- Profiled (cProfile, ~2x overhead, 708 s total): held_check 302 s, invariance 215 s, elastic_check 135 s, tables
  120 s, hold_at 77 s, tstep_sweep 70 s; the hot spot is draw_force's `_tangent_from_point_cam` (1.23 M calls). No
  single cheap fix: the time is TOY-LEVER-REF's audited analyses, spread over many independent sims.

Fix (code and fixture, no test file edited, no wait changed):
- `px2_twin/web/3d/conftest.py`: autouse fixture `_toy_packs_warm`, active only for `test_toy_*` tests that use
  `twin_server`: once per session it asks the server for both packs (in parallel) before the first such test, as
  `wait_build` already does for the builds and `warm_run` for a solve (TWIN-11 precedent). Prints `toy packs warm:`
  with the seconds each took. Its 3600 s socket timeout is a warm-up limit, not a test budget.
- (Removed in round 4, see below.) `px2_twin/twin/toy_pack.py` `get_pack`: one bake per pack file at a time (per-path lock); a request during an
  in-flight bake waits and reads the file instead of baking a second copy (checked: 4 concurrent requests, 1 bake).

Round 2 test results (branch merged with main f99c0128, one pytest at a time, 12-17, measured):
- `px2_twin/web/3d/test_toy_shell.py` alone in an **empty** `PX2_TWIN_CACHE_DIR` (the merge's condition): 4 passed,
  exit 0. Fixture setup 1514 s (both builds cold, then `toy packs warm: cocking 49 s, lever 486 s`); the Play test
  278.9 s, its 120 s Play wait met with the packs cached. File unedited.
- `tests/test_line_endings.py`: 4 passed.
- `px2_twin/web/3d/test_toy_lever.py` (same, now warm, folder): 3 passed; Play test 413.7 s.
- `px2_twin/web/3d/test_toy_perf.py` (same folder): 2 passed; frame-counter test 790.7 s.
- `px2_twin/twin/test_toy_pack.py -m "not slow"` was started and stopped after 20 min (it bakes packs itself);
  the lock was checked instead with a fake baker (`scratch/tsf/lock_check.py`: 4 threads, 1 bake; `use_cache=False`
  still bakes).
- Cold targeted run estimate: about 1514 + 279 + 414 + 791 s = 3000 s, over `targeted_timeout_s` 2700 but inside its
  progress-aware extension (x2, CPU busy throughout). Most of it is the two builds' cold warm, not this task.

## Round 4 (12-18): the targeted gate's red was a cold build caused by this branch's own build key
The gate failed all four browser tests in the shared server's build warm-up (`p2_pick did not warm`, 600 s), twice,
before any toy code ran. Cause: round 2's bake lock edited `px2_twin/twin/toy_pack.py`, and `build.py`
`_code_fingerprint()` hashes every `.py` under `px2_twin/{core,twin,sims,effort}` into every build's cache key. So on
this branch no build or pack cached under main's key could be reused, and every run had to build `p2_pick` cold.
- Fix: `toy_pack.py` restored to main's version (lock dropped) and main merged again (e9de24a2). The branch now
  differs from main only in `viewer.js`, `test_toy_perf.py` (call sites), `px2_twin/web/3d/conftest.py` (pack
  warm-up) and this handoff. None of these is in the fingerprint, so the branch keeps main's keys (p2_sized
  `62fa0bd835dc60b5012901c9`, p2_pick `41379d7df337cd07046cbd9c`).
- Checked: under these keys, `wt2/merge/scratch/twin_cache` (the gate's cache) and `run2_state/twin_build_cache` (the
  pre-warm) already hold both builds and the cocking, lever and latch packs.
- The lock is no longer needed. The fixture asks for each pack once, the three in parallel, and they are separate
  files. Play's fetches come after that and read the cache. So the tests never bake the same pack twice at once.

Round 4 test results (this worktree after merging main, cache holding main's keys, one pytest at a time, measured):
- `tests/test_line_endings.py`: 4 passed.
- `px2_twin/web/3d/test_toy_shell.py`: 4 passed, unedited (3.5 min; `toy packs warm: cocking 0 s, lever 0 s, latch 0 s`).
- `px2_twin/web/3d/test_toy_perf.py`: 2 passed (8.8 min).
- `px2_twin/web/3d/test_toy_lever.py`: 2 passed, 1 failed in the full-file run. `test_play_lever` failed its timing
  assert, `msPerFrame` 0.244 against `PHYS_MS_TARGET` 0.2, with the PC at 62 % CPU. Rerun alone it passed (3 min).
  It calls neither hook, and this branch changes no lever code.

## Decisions
- Hooks assigned onto the `toy` object in `viewer.js` (where `drawNow`/`applyLive` are in scope), not added inside
  `toy/mode.js`: `mode.js` has no `drawNow`; passing it in would widen `enter()`'s argument list for a test-only hook.
  Alternative rejected: a separate `PX2V.toyPerf` key (would break the same contract).
- Round 2: warm the toy packs in the browser fixture before the Play waits, rather than (a) raise the waits (Gabriel's
  threshold, and the waits would then time a bake, not Play), (b) speed up the lever bake below ~60 s (rewrites
  TOY-LEVER-REF's audited analyses; 395 s spread over six analyses), (c) bake packs in the server's background
  warm-up only (a 1 to 2 min head start on a 395 s bake still misses the 120 s wait), or (d) make the build's warm
  include the packs (all browser tests would wait for it, and build + lever cold overruns the 600 s warm limit). The
  warm-up runs only for test_toy_* files, so other browser tests pay nothing.
- Round 3: the merge train's red (`tests/test_twin_ui.py::test_audits_parse_the_established_first_lines`,
  "TOY-SHELL-FIX: round 0") did not come from this branch's code. `run2/run2.py` writes `docs/established/<ID>.md` at
  merge whenever the result block lists `established`/`superseded` facts, using the task's audit count as the round.
  This is a Tier 1 task with no audit, so the file came out with round 0, which the test rejects. Fix: this session's result block
  leaves `established` and `superseded` empty, so no facts file is written. The rejected alternatives were editing the
  test or the orchestrator: both are forbidden, and the test is right that an unaudited task has no established
  facts. Also merged main (SEAR-7075C, TOY-LATCH, at ba6cd1c0): no conflict, and the merged toy code adds no PX2V key.
- Round 3: TOY-LATCH made Play fetch a third pack (`part=latch`, toy/mode.js:82-83), so the fixture's warm-up now
  covers it too (`TOY_PACK_PARTS` in px2_twin/web/3d/conftest.py). Measured on the merged branch with the PC at 100 % CPU:
  the default build cold 2579 s (over the 600 s build-warm limit, so every per-test server gave up on it), and the
  latch bake cold 791 s (over the 120 s Play wait). With the latch pack cold, the key-contract part of
  test_toy_shell passed and only the Play wait timed out. No wait, budget or assertion changed.
- Round 4: I dropped the round-2 bake lock rather than keep it and raise the 600 s build warm-up limit, or wait for the
  coordinator to turn on `targeted_shared_builds`. Any edit under `px2_twin/{core,twin,sims,effort}` changes every
  build's cache key, so it costs a cold build of both twins in every gate and merge run (2579 s seen on a loaded PC).
  The lock only guarded a race the fixture already avoids.

## Test call-site diff (test_toy_perf.py)
```diff
-  for (let k = 0; t < PERIOD_S - 1e-9; k++) { scriptFrame(toy, t, DT); t += DT; V.renderNow(); look(); }
+  for (let k = 0; t < PERIOD_S - 1e-9; k++) { scriptFrame(toy, t, DT); t += DT; V.toy.renderNow(); look(); }
-  V.renderNow();
+  V.toy.renderNow();
-    V.renderNow();
+    V.toy.renderNow();
-    V.renderNow();
+    V.toy.renderNow();
-    V.animFullUpdate();      // the Animator's own full update (the timeline's code path) on the same live sample
+    V.toy.animFullUpdate();      // the Animator's own full update (the timeline's code path) on the same live sample
-            toy.pose(95); V.renderNow();
+            toy.pose(95); V.toy.renderNow();
```

## Test results
Run one file at a time on the task branch (PC at 83-100 % CPU from other sessions), measured 12-16:
- `tests/test_line_endings.py`: 4 passed.
- `px2_twin/web/3d/test_toy_shell.py`: 4 passed (Play test 150 s), unedited.
- `px2_twin/web/3d/test_toy_perf.py`: 2 passed (frame-counter test 698 s).
- `px2_twin/web/3d/test_toy_lever.py`: 3 passed (Play test 219 s).

## The red runs: cold caches under load, not a second code break
- Before the passing run, `test_toy_shell.py` failed three times on this branch, with no code change between runs:
  twice in the session server's warm-up (`wait_build`, 600 s, "did not warm") and once at the 120 s Play wait
  (`PX2V.toy.on`). Cause, measured: a fresh worktree has an empty `scratch/twin_cache`.
  - Warming `p2_sized` from cold took about 8 min on this loaded PC (18:44 to 18:52); `p2_pick` took 1 min more.
  - The first Play of a build bakes its toy packs (`toy_pack.get_pack`, cached beside the build). A probe
    (clicking Play, polling every 5 s) saw `PX2V.toy.on` only after **531 s**, with no page error and no rejection.
    It also confirmed that Play adds only `['applyLive', 'toy']` to PX2V and that `toy.renderNow` and
    `toy.animFullUpdate` are functions.
  - With the caches warm, the same unedited test passed (Play wait well under 120 s).
- `test_toy_perf.py` and `test_toy_lever.py` (red on main at 14:15): both pass here with warm caches. The lever test
  calls neither hook. The perf test's only link to this task is the rename. No second code break was found; their red
  on main fits the same cold-cache and load pattern. They were not run on main itself (each run costs 4 to 12 min on
  this PC).
- No wait, budget or threshold was changed. Merge runs start with an empty `PX2_TWIN_CACHE_DIR`, so the 120 s Play wait
  can meet a cold pack bake there too. That is for Gabriel or the coordinator to look at (see ideas), not edited here.

## Round 3 test results (merged branch, after the build and the three packs were warmed)
- `pytest -q -rA px2_twin/web/3d/test_toy_shell.py`: 4 passed in 21 min, busy PC (17:27-17:49); the fixture's pack
  warm-up read the cache (cocking 0 s, lever 1 s, latch 1 s).
- `pytest tests/test_line_endings.py`: 4 passed.
- `pytest tests/test_twin_ui.py::test_audits_parse_the_established_first_lines`: passed.
- test_toy_perf.py and test_toy_lever.py: before the build was warm, each failed only on the build's 600 s warm-up
  ("p2_sized did not warm") and never reached its own checks. They were not rerun to the end after the warm-up because
  the session ceiling cut them off. Their code and call sites are unchanged since round 2, when both passed.
