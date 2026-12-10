# BROWSER-LOCK: one headless browser at a time, machine-wide

Gabriel 12-10 ~21:20 (DESIGN_LOCK 5): "Use your best judgment, make things efficient". Spec: `run2/specs/BROWSER-LOCK.md`.

## What changed
- New `px2_twin/web/3d/checks/browser_lock.py`: `with browser_lock(label): ...` (or `.acquire()` / `.release()`).
  - An OS file lock (`msvcrt.locking` LK_NBLCK, polled every 0.25 s; `fcntl.flock` off Windows) on
    `$PX2_BROWSER_LOCK`, else `<tempfile.gettempdir()>/px2_browser.lock` (shared by every worktree of the same user).
  - The OS drops it when the holder dies; re-entrant within one process (depth count); `release()` is idempotent;
    `PX2_BROWSER_LOCK=off` disables it.
  - Logs `browser lock: waited N s (<label> <pytest node id>)` on acquire and `browser lock: released after N s held`
    on release, to stdout and to `<lock file>.log` (appended, rotated at 1 MB). Under pytest stdout is captured, so
    the `.log` is where the coordinator sees waits across all runs.
- New `px2_twin/web/3d/checks/test_browser_lock.py` (no browser, 5 tests, ~10 s): a second process waits until the
  first releases (log order checked); a killed holder frees the lock; re-entry in one process; `off`; default path.
- The four launch sites take the lock just before the browser starts and release it after its processes are gone.

## Launch sites wrapped
Every `--headless` launch in the repo (`git grep -- --headless`, `ops/` aside) goes through one of four `Popen`s:

| Site | Who uses it |
|---|---|
| `checks/headless_dump.py` `dump_dom` (l.~88) | test_animate, test_effort, test_motion (2), test_shot, test_twin11, test_viewer3d, ws_v/a/test_va_black, test_va_edge, test_va_look, test_va_theme, test_ws_v_a; `tools/cad_sync.py` viewer check; `docs/carriage/SLIDE-CHK/bench_js_run.py` |
| `checks/browser_life.py` `Headless.__init__` (l.~58), released at the end of `close()` | test_fe_tex, test_perf, test_ws2d; checks/break_trials, ws_record, ws_stills, ui4a_shots, ui4c_shots; ws_v/a/ui4b_shots, va_shots; ws_v/b/stills_b |
| `checks/render_checks.py` `main` (l.~250) | render checks CLI (also records `browser_lock_waited_s` in its JSON) |
| `checks/perf_real.py` `main` (l.~157) | the real-PC perf CLI (headed or `--headless-gpu`; locked either way) |

No test file needed an edit: all their launches go through `dump_dom` or `Headless`.

## Decisions
1. **The app server (uvicorn) and its warm-up stay outside the lock.** Alternatives: start it inside. Outside keeps
   the lock held only while a browser renders (a cold `wait_build` took up to 396 s on a loaded PC, TWIN-11), so
   nobody queues behind a server warm-up. The spec allows either.
2. **The lock is per browser launch, not per test or per test file.** A file with several self-tests (test_effort,
   test_twin11) releases between them, so another run's browser can go in between. Longest single hold is one launch
   (test_perf's desktop + phone harness, ~509 s on the loaded suite record).
3. **No wait limit on the lock itself.** A limit would be a new timeout that can fail a test; the holder's own waits
   (dump timeouts, `CDP.wait`) already bound a hold, and a killed holder frees it at once. The orchestrator's
   targeted/suite timeouts are the outer bound (see below).
4. **Polling, not a fair queue.** `msvcrt.locking` has no blocking-with-fairness mode that survives the holder's death
   cleanly; a 0.25 s poll is simple. Cost: no FIFO order, so with 4+ waiters one can lose several turns in a row.
5. **Re-entry is per process, not per thread.** The harness is single-threaded; per process is what the spec asks.
6. **`release()` logs before it unlocks**, so the `.log`'s order is the lock's order (the unit test checks it).
7. **No `established` lines in the result (rework 12-10).** This task is Tier 1, so it is never audited. When the result
   listed facts, the merge wrote `docs/established/BROWSER-LOCK.md` with "audit round 0 passed", and
   `tests/test_twin_ui.py::test_audits_parse_the_established_first_lines` rejected it (correctly: no audit passed).
   The fix is to report no facts. The test is left unchanged. This handoff keeps the facts.

## No threshold, wait, budget or check changed
`git diff main -- px2_twin` touches only `checks/{browser_lock,test_browser_lock,headless_dump,browser_life,
render_checks,perf_real}.py`; the only changes outside the two new files are the lock calls and their comments
(`dump_dom`'s body is re-indented under the `with`, its `timeout` unchanged). No test file is changed.

## Measured
- `test_browser_lock.py`: 5 passed, three runs in a row (measured). The first draft's "second waits" test raced on a
  100 % CPU PC (the second interpreter started after the first's 3 s hold ended); it now holds until told to release.
- Browser test under the lock (measured, 22:20, PC at 100 % CPU, 14 msedge processes of other worktrees running
  without the lock): `ws_v/a/test_va_black.py` 4 passed, exit 0. Wait lines:
  `browser lock: waited 0 s (dump_dom ...test_black_everything)`, released after 44 s held;
  `browser lock: waited 0 s (dump_dom ...test_accuracy_tag)`, released after 38 s held. The waits are 0 s because no
  other run takes the lock until this branch merges.
- FE self-test alone under the lock: **not measured**. During this session the PC sat at 100 % CPU with 14 msedge
  processes from other worktrees whose branches do not have the lock yet, so "alone" was not reachable. Measure it
  after merge, when every run takes the lock.

## Recommended run2 timeouts (for the coordinator; `run2/` is read-only here)
Current: `run2/run2.py:78` defaults 900 / 2400, but `run2/QUEUE.json` already sets `targeted_timeout_s` 1800 and
`suite_timeout_s` 3600.

- Browser time in the full suite, from `tests/slow_tests.txt` (loaded, serial suite record, assumed representative):
  ~1760 s over 17 browser tests (test_perf 509, test_effort 342, test_fe_tex 241, test_animate 193, test_twin11@390 93,
  test_ws2d 67, the rest 22–45 s each). Under the lock that time is serial machine-wide, whatever the shard count.
- Concurrent contenders: 2 workers (`max_workers`), the merge check, the background full suite (4 shards), and an
  audit: up to ~5 runs wanting a browser at once (spec: 3–5 seen on 12-10).
- Longest plausible wait for one launch: the other contenders each holding their longest single launch, e.g.
  test_perf 509 + test_fe_tex 241 + an effort self-test ~170 + test_animate 193 ≈ **1100 s** (assumed, worst
  realistic; no fairness, so a rare tail beyond it).
- A suite shard: its own ~1870 s (7471 s / 4) plus the other shards' browser time it queues behind (up to ~1760 s,
  less its own) plus the workers' launches (~700 s): ≈ 3800–4300 s worst case.
- **Recommend `targeted_timeout_s` 2700 (1800 + ~900) and `suite_timeout_s` 4800 (3600 + ~1200).** Watch
  `%TEMP%\px2_browser.lock.log` for the real waits after merge and lower them again if the waits stay short; with every
  browser test on the CPU alone, each test should also run faster than its 100 %-CPU record.
