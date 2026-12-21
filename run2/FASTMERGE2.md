# Merge flow and background suite (run2.py)

Rewritten 2026-12-21 (Run 3 audit, package P-B; evidence `scratch/audit_next_run/a02_merge_tests`, `a08_twin`,
`a09_compute`). Target: audit end to main in a median of 10 min and a p90 under 30 min without holds (Run 3: 38 / 171);
main red under 10 % of the time (Run 3: 54 %). The history of FASTMERGE 2 (affected tests, light merges, sharding,
build cache) is in git; its switches still work. The pure parts (closure rule, pre-warm need, smoke list, queue
errors) live in `run2/mergegate.py`, unit-tested by selftest B01-B10.

## Before the audit
A targeted run whose pytest exits 4 naming a path not found, or 5 (nothing collected), is a queue error: no second
run, no rework, a card naming the path (`pytest_queue_error`). An auditor's own minor fix: `auditor_fix_check` (P-C).
The merge train's test runs set `PX2_BROWSER_PRIORITY=1` (first at the browser lock).

## A merge, step by step

1. `git merge --no-ff` of the branch in `wt2/merge`; protected paths and conflicts as before.
2. **CAD sources** (`cad_stale_problems`): `px2_twin.cad_stale.merge_problems(paths)` in the merged tree; lines back
   = rework (park the third time). Skipped while the tree has no such function or the check fails to answer; a lone
   "CAD folder not found" line is logged only.
3. **Targeted tests again, or not** (`same_base_targeted`). Skipped when the builder's last pass was on this tip, the
   CAD fingerprint is unchanged, the task is alone, and either main has not moved, or (`merge_skip_closure_targeted`)
   `main_delta_reaches` finds nothing main changed since that pass that can reach those tests. Otherwise they run,
   with `-m "not <nightly_marker>"`.
4. **Quick run**: affected files with `-m "(not slow) and not nightly"` (`merge_quick_expr`).
5. **Browser smoke** (`merge_smoke`, when `merge_smoke_marker` is set and a path matches `browser_trigger_paths` or
   `smoke_trigger_paths`, the toy included): the affected entries of `tests/smoke_browser_tests.txt`, in its order,
   up to `merge_smoke_cap_s` (600 s) of expected time, serially. A failure only of `tests/load_sensitive_tests.txt`
   tests that passes alone is logged, not counted; a test that also fails on main marks main red and is not blamed.
6. Fast-forward main. Then, in the background: the twin pre-warm of main (and its toy packs, `toy_bake --all`), and
   a **post-merge job**: the tests the quick run left out (`-m "not (not slow) and not nightly"`) of the same
   affected files, on that very commit. A file red there (and red again alone) marks main red with the merge named
   in `MAIN_RED.md` (`main_red_by`): no bisect.

## When each skip is safe (and what is tested on its unsafe side)

| Skip | Safe because | Never fires when (selftest) |
|---|---|---|
| Targeted re-run, main moved (B01, B02) | The merged tree differs from the tree that passed only in main's changes since, and none of them can be run or read by those tests | A changed .py in the import closure (imports; bare names via `sys.path`, by stem; `.py` paths and module names in string constants; the sim registry's `sims/*/sim.py`); any px2_twin/tools .py when the closure imports a computed name (registry, latch generators: so twin-engine tests rarely skip); a conftest; a path outside px2_twin, tools, tests, docs, data; core files or presets; a file `affected_merge_tests` selects; a deleted module the code names; a changed file whose name, stem or folder name is in a string constant of the closure, or under a top folder it walks recursively; a missing targeted file; a file that does not parse |
| Pre-warm (B03) | Advisory only: a browser test builds the twin itself if needed | A selected test requests `twin_server` (arguments, fixtures that need it, `usefixtures`, `getfixturevalue`, autouse, `pytestmark`); a test not found by name; a file that does not parse; no node ids |
| Pre-warm, already warm (B08) | `build.is_warm` and `toy_bake.packs_ready` (else build JSON + ring table) for the present key; memo per git tree of a clean checkout, files re-checked on disk | Uncommitted changes; a pruned file |
| Background chunk killed (B06) | Its files stay on the queue; a killed shard's new claim files are removed | Nobody waits for TEST_LOCK or the merge (a TARGETED_LOCK waiter does not count) |

Not covered by the closure rule: a read through a path built with no literal of the file's name or folders, code
reached only through a data-named module's own reads, and the Python environment. The quick run and the post-merge
job still run every affected test, so such a miss is caught within the hour, on the merge that caused it.

## Background suite (`bg_full_step`, thread `bg_full_loop`)

Nothing runs while a `mem_class` heavy task has a session (`heavy_running`). Order of work while the tests are free: red files re-checked when main moved, then post-merge jobs (oldest first,
at most `post_merge_max_jobs`), then the full cycle. With `full_bg_nightly_at` ("HH:MM") a new cycle starts once a day
after that time (B05); without it, it loops as before. Every chunk runs at BELOW_NORMAL (`full_bg_low_priority`) and
gives way at once to a merge or a TEST_LOCK waiter (`bg_yield_to_tests`). With `nightly_marker` the chunks leave the
nightly tests out; when every chunk has run, the cycle ends with them in one process at normal priority with `PX2_RUN_NIGHTLY=1`, only
while no session, merge or test run is active (stopped and retried when that changes; B09). Gabriel 12-21: test_perf
and test_toy_perf only on an idle PC or at night; the 1.15 limit is unchanged. No other run of run2 sets
`PX2_RUN_NIGHTLY` or passes `PX2_TEST_TERSE` to pytest (`compute_env`).

## Settings (QUEUE.json; unset, each of these behaves as before)

`merge_skip_closure_targeted` (false; set true), `merge_smoke_marker` ("" off; set "smoke_browser"), `merge_smoke_list`,
`merge_smoke_cap_s` (600), `smoke_trigger_paths` (["px2_twin/toy/**"], counted only with the smoke step on), `nightly_marker` ("" off; set "nightly"),
`post_merge_slow` (false; set true), `post_merge_max_jobs` (8), `full_bg_nightly_at` ("" loop; set e.g. "01:07"),
`full_bg_low_priority` (true), `bg_yield_to_tests` (true), `prewarm_fixture` ("twin_server"), `prewarm_toy_builds`
(["p2_sized"]). On by default (no verdict depends on them): low priority and
yield, the pre-warm need and memo, the heavy-task pause, queue errors. `suite_build_cache_max` now counts build keys (P-D; 8 suggested).
