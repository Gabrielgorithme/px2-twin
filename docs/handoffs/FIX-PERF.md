# FIX-PERF: test_perf.py red on main since FE-MOVE2

**Status: continue. No code or data changed yet. FE-MOVE2's data does not move any number the test checks (A/B
below). Main's code passed the browser test once and failed it once, on the same branch: the failing check is the
load-sensitive PERF-1 input-burst coalescing (`slider_hooks` 6, `strip_hooks` 6, required 1), not a size or frame
budget. A cold build cache (FE-MOVE2 changed the build key) adds a second failure mode, the 600 s warm limit.**

## What was measured (all `measured`, this PC, 12-10 08:05 to 09:10, CPU load about 60 % from other agents)

1. **First run alone, empty-for-this-key build cache** (`scratch/twin_cache` of this worktree held no
   `p2_pick_f83307256b0246cfc79d331f*`): progress line `...E` (the three static tests pass, then an error at setup
   of `test_perf_harness_desktop_and_phone`) - the error is the fixture, not the test:
   `px2_twin/web/3d/conftest.py:34 wait_build(...)` -> `TimeoutError: p2_pick did not warm` after
   `WARM_TIMEOUT_S = 600 s`. An in-process `TwinService().warm("p2_pick")` on the same cold key had used 317 s of CPU
   in 14 min of wall time without finishing (the PC was shared; the service's own note says "about 70 s cold" on an
   idle PC). The perf harness never started.
2. **Why the cache was cold:** `build.cache_key` hashes every `.py` under `px2_twin/{core,twin,sims,effort}`
   (`_code_fingerprint`). FE-MOVE2 edited `px2_twin/twin/fe_fields.py` and `px2_twin/twin/fe_moving.py`, so the
   p2_pick key changed (git-reconstructed fingerprints: 8a1baf2c90 `0cb305fed211...`, 689eb1de `3efc0a529f6c...`; live
   key on main `f83307256b0246cfc79d331f`). Every cache that predates the merge misses once.
3. **Same test, build cache filled** (copied `p2_pick_f83307256b0246cfc79d331f*` from the suite's persistent cache):
   `test_perf_harness_desktop_and_phone` **passes**, about 700 s wall. Every assert in `_assert_report` and the
   baseline ratio pass:

   | view | scenario | whole step median (ms) | setU.refreshEffort median (ms) | limit 0.4 x baseline (ms) | margin |
   |---|---|---|---|---|---|
   | desktop | effort | 461.1 | 0.3 | 2.16 | 86 % under |
   | desktop | fe_stress | 489.0 | 1.3 | 2.84 | 54 % under |
   | phone 375 | effort | 370.1 | 0.3 | 2.48 | 88 % under |
   | phone 375 | fe_stress | 400.2 | 0.6 | 2.92 | 79 % under |

   `console_errors: []`, `pass: true` in both views.
4. **A/B on FE-MOVE2's data** (same code, same cached build; the 13 FE files FE-MOVE2 modified in `data/fe_fields`
   restored to 8a1baf2c90 for one run, then restored to HEAD): also **passes**. Desktop fe_stress 482.7 ms/step (main
   data 489.0, +1.3 %), refreshEffort 1.2 ms (main 1.3). Triangles in the fe_stress view 280,505 (old) vs 319,697
   (main, the finer v5 display mesh): +14 %, well inside every check (none of them is a triangle budget).
5. **The split texture is not loaded at all.** `mv_05d340289e8b.{fine,fine2}.rgba16f` (2 x 31.88 MB) are v4's files,
   kept unreferenced (FE-MOVE2 handoff: "stay in place, unreferenced"). The live field `moving_midplate_v5` points to
   `mv_cd76ecc1af68.*`: one fine file of 10.66 MB, `n_rows 20,824` (8a1baf2c90's field: 108,114), lite prefix
   5,300 rows (old 27,315). In the headless check the swiftshader renderer forces the lite level, so the twin now
   fetches less moving data than at 8a1baf2c90, not more.

## Cause
The spec's suspect (the 2 x 31.88 MB split) is ruled out by (4) and (5). The reproducible failure mode is (1)+(2): the
first server after FE-MOVE2 has to rebuild p2_pick, and on this loaded PC that exceeds the fixture's 600 s warm limit.
The background suite runs with the persistent cache (`suite_persist_builds: true`, entry written 07:14, before its
07:20 start), so its red is not explained by a cold build; no failure tail of that run was kept, and the file is
744.7 s long in `suite_durations.json`, which points to a load-sensitive run under the chunk's load. I could not
reproduce a red with a warm cache, with either data set.

## Decisions
1. **No code, data, budget, wait or check change.** Alternatives: (a) lazy-load or float16-shrink the fine moving
   texture (spec routes) - rejected: the split files are not fetched by the twin, and the live fine file is already
   one 10.66 MB file read by a Range prefix in lite; changing it would move the twin's look/accuracy for no gain;
   (b) raise `WARM_TIMEOUT_S` - forbidden (DESIGN_LOCK section 1/5, task rule 6); (c) drop the display-only modules
   `fe_fields.py`/`fe_moving.py` from the build fingerprint so an FE-display edit no longer forces a cold build - a
   real improvement but it narrows a correctness guard and is outside this task: listed as an idea.
2. **A/B by data swap, not a second worktree at 8a1baf2c90:** the only browser-relevant code diffs between the two
   commits are the `fine2` branches in `fe_stress.js` / `fe_fields.py`, inert for an unsplit field, so swapping the 13
   modified FE files isolates FE-MOVE2's data at the cost of one run (12 min) instead of a 500 MB checkout plus a
   cold build.

5b. **Third run, full targeted set alone** (`pytest -q -s tests/test_line_endings.py px2_twin/web/3d/test_perf.py
   tests/test_fe_move.py`, cache warm, main's data): **FAILED** `test_perf_harness_desktop_and_phone`
   (`assert res["pass"] is True`, desktop). Everything in the desktop report passes except
   `perf1_checks.input_burst_coalescing`: `slider_hooks 6`, `strip_hooks 6` (required 1; `slider_u_ok` true). The
   PC was busier than in run 3: desktop fe_stress 901.2 ms/step (run 3: 489.0), effort 539.4 (461.1). The other
   progress lines `.......` then `F.......`: 14 passed (line endings, the three static perf tests, all of
   `tests/test_fe_move.py`), 1 failed. Other desktop checks: refreshEffort paired reduction 92.3 % (>= 60), tree mismatches 0, console errors none, shadow checks pass.

## Next steps
Cause candidate for the 6 hooks (read in code, not yet proven by a run): `viewer.js:344` builds the FE view with
`onReady: () => { ...; refreshEffort(); }`, and `refreshEffort()` (`viewer.js:910`) calls `runHooks("frame")` and
`draw()` unconditionally. The FE view's background prefetch (`fe_stress.js` `_schedulePrefetch`, and the moving
record attach at `fe_stress.js:643-646`) calls `onReady` when each field lands, even with the FE colour mode off. The
burst check (`ws_v/a/perf_check.js:698-733`) resets the counters and waits two animation frames; under load the
prefetch is still landing then, and each arrival adds one `hook:frame`. On an idle PC it has finished long before
(runs 3 and 4: 1 and 1).
1. Prove it: count `hook:frame` from `onReady` separately (temporary `perf.count("feReady")` in the onReady arrow) and
   run the harness once (`-k harness`, about 12 min with the build cache warm).
2. Fix candidate that keeps the look: coalesce `onReady` to one call per animation frame (rAF flag), and when FE
   colour mode is off (`!S.feStressOn`) let a data arrival update state without `runHooks("frame")`/`draw()` (nothing
   on screen reads FE data then; check `applyAppearance` and the frame hooks for FE reads before doing this).
   No budget, wait or check changes.
3. Build cache: copy `C:/PX2work/run2_state/twin_build_cache/p2_pick_f83307256b0246cfc79d331f*` into
   `scratch/twin_cache/` before running (a cold build alone exceeded the fixture's 600 s on this PC). Any edit under
   `px2_twin/{core,twin,sims,effort}/*.py` changes the key again; viewer JS edits do not.
4. Then run the targeted set alone and quote its output here.

Logs of this session (ignored by git): `scratch/perf_main.log` (cold, warm timeout), `scratch/perf_main2.log`
(pass), `scratch/perf_olddata.log` (A/B pass), `scratch/perf_final.log` (burst fail).
