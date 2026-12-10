# FIX-PERF: test_perf.py red on main since FE-MOVE2

**Status: fixed in code (`px2_twin/web/3d/viewer.js`, `onFeReady`). No budget, wait, check, data or test changed.
The red is the PERF-1 input-burst check (`slider_hooks`/`strip_hooks` must be 1), which fails only on a loaded PC:
FE loads started in the FE-stress scenario land after the check has switched FE colours off, and each arrival ran
the frame hooks and a full repaint inside the burst window. FE-MOVE2's data is neutral on every number the test
checks (A/B below); a cold build cache after FE-MOVE2 (the build key changed) is a second, separate failure mode
of the 600 s warm limit.**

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
1. **The failing check, by number (`measured`, this worktree, desktop perf-check page with Chrome
   `Emulation.setCPUThrottlingRate` 4x to stand in for the loaded PC, `scratch/fixperf_throttle.py`):**

   | viewer.js | slider_hooks | strip_hooks | required | report `pass` | fe_stress step median (ms) | wall (s) |
   |---|---|---|---|---|---|---|
   | main (689eb1de, = 8a1baf2c90 for this file) | 3 | 2 | 1 | false | 611.9 | 511 |
   | this branch (aac0a535) | 1 | 1 | 1 | true | 643.2 | 576 |

   Every other desktop check passed in both runs; the burst is the only failing key, as in the loaded run 5b below
   (6 and 6 there, PC at about 60 % load from other agents).
2. **Mechanism (read in code, confirmed by the A/B above):** `perf_check.js` scenario C turns FE colours on and
   waits only until the mid-plate field and the scales are in, then measures and switches back to effort colours.
   FE loads still in flight (priority field loads, `loadScales`, the moving lines) land later and call
   `FEStressView.onReady`, which on main was `() => { _feReadyGen++; refreshEffort(); }`: `refreshEffort` runs
   `runHooks("frame")` and `draw()` unconditionally. On an idle PC they have all landed before the burst
   (unthrottled probe `scratch/fixperf_probe.py`: 0 arrivals and 1 hook in 32 bursts, old and new code alike); on a
   loaded PC each arrival inside the two-frame burst window adds one `hook:frame`.
3. **Why it showed up at FE-MOVE2:** the race is older than FE-MOVE2 (main's `viewer.js` path is unchanged from
   8a1baf2c90). FE-MOVE2 moved nothing the test measures on a quiet PC (A/B in item 4 below: fe_stress 482.7 vs
   489.0 ms/step, +1.3 %; refreshEffort 1.2 vs 1.3 ms) but it changed the build key, so the first runs after the
   merge rebuilt p2_pick and ran this file under the heaviest load of the run (744.7 s in `suite_durations.json`);
   the v5 display mesh adds 14 % triangles in the FE view (319,697 vs 280,505), which lengthens the FE scenario a
   little. The spec's suspect, the 2 x 31.88 MB split texture, is not fetched at all (item 5).

## Result on the branch (`measured`, 12-10 09:41 to 09:52, run alone, build cache warm)
`C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest -q -s tests/test_line_endings.py
px2_twin/web/3d/test_perf.py tests/test_fe_move.py` -> exit 0, progress `.......` (report print) `........`: **15 passed,
0 failed** (line endings, the four `test_perf.py` tests, all of `tests/test_fe_move.py`; 1 unrelated starlette
deprecation warning). Quoted from the harness report:

| view | `input_burst_coalescing` slider / strip hooks | effort step median (ms) | fe_stress step median (ms) | setU.refreshEffort effort / fe_stress (ms) | console errors | `pass` |
|---|---|---|---|---|---|---|
| desktop | 1 / 1 | 451.5 | 483.2 | 0.3 / 1.3 | [] | true |
| phone 375 | 1 / 1 | 389.6 | 417.0 | 0.3 / 0.7 | [] | true |

The step medians match the pre-fix passing run (desktop 461.1 / 489.0, phone 370.1 / 400.2): the fix costs nothing
measurable. Log: `scratch/fixperf_targeted.log` (ignored by git).

## Decisions
1. **Fix: with FE colours off, an FE data arrival is only noted (`S._feReadyMissed`), with no frame hooks and no
   repaint; turning FE colours on bumps `_feReadyGen` once and repaints with everything that landed.** With FE
   colours on, `onReady` behaves exactly as before (gen++, `refreshEffort()`). Checked first that nothing on screen
   reads FE data with FE colours off: `applyAppearance` paints FE only under `S.feStressOn`, `renderEffortLegend`
   and `effortPanel` build FE html only under it, and the workstation contour (`ws/workstation.js` `renderContour`)
   draws FE only when `feStressOn`. So the twin's look is unchanged in both modes. Two `perf.count` keys
   (`fe.ready`, `fe.ready.off`) are added; they only count when `perf.on` (the perf-off check still sees an empty
   report). Alternatives: (a) coalesce `onReady` to one call per animation frame also with FE on (previous note) -
   rejected: not needed for this failure, and it would delay FE repaints that `fe_check.js` / `test_fe_tex.py` time
   against; (b) wait in `perf_check.js` until all FE loads land - forbidden (changes a wait/check); (c) cancel the
   in-flight FE fetches when FE colours go off - more code, loses data the user will want on the next toggle.
2. **No data, budget, wait or check change.** Alternatives: (a) lazy-load or float16-shrink the fine moving
   texture (spec routes) - rejected: the split files are not fetched by the twin, and the live fine file is already
   one 10.66 MB file read by a Range prefix in lite; (b) raise `WARM_TIMEOUT_S` - forbidden (DESIGN_LOCK section
   1/5, task rule 6); (c) drop the display-only modules `fe_fields.py`/`fe_moving.py` from the build fingerprint so
   an FE-display edit no longer forces a cold build - a real improvement but it narrows a correctness guard and is
   outside this task: listed as an idea.
3. **Load stood in by CPU throttling** (`Emulation.setCPUThrottlingRate` 4x) rather than waiting for the PC to be
   busy: it makes the race reproducible on demand and the A/B fair (same rate, same cached build, only `viewer.js`
   differs).
4. **A/B of FE-MOVE2's data by data swap, not a second worktree at 8a1baf2c90** (previous session): the only
   browser-relevant code diffs between the two commits are the `fine2` branches in `fe_stress.js` /
   `fe_fields.py`, inert for an unsplit field.

## Earlier runs (previous session, before the fix)
5b. **Third run, full targeted set alone** (`pytest -q -s tests/test_line_endings.py px2_twin/web/3d/test_perf.py
   tests/test_fe_move.py`, cache warm, main's data): **FAILED** `test_perf_harness_desktop_and_phone`
   (`assert res["pass"] is True`, desktop). Everything in the desktop report passes except
   `perf1_checks.input_burst_coalescing`: `slider_hooks 6`, `strip_hooks 6` (required 1; `slider_u_ok` true). The
   PC was busier than in run 3: desktop fe_stress 901.2 ms/step (run 3: 489.0), effort 539.4 (461.1). The other
   progress lines `.......` then `F.......`: 14 passed (line endings, the three static perf tests, all of
   `tests/test_fe_move.py`), 1 failed. Other desktop checks: refreshEffort paired reduction 92.3 % (>= 60), tree mismatches 0, console errors none, shadow checks pass.

