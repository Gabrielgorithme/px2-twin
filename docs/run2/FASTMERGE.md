# FASTMERGE: faster merges in Run 2 (branch `coord/fastmerge`, 2026-12-04)

## In plain words

- A merge takes about 26 minutes because every merge runs all 914+ tests, and one merge runs at a time. The tests
  are not slow because of one bad test: the time is spread over 83 files, the biggest is 6 % of the total.
- **Main change: the merge train.** Tasks that are waiting to merge are now merged together and tested once.
  Three waiting tasks cost one test run instead of three. If the run fails, the orchestrator finds which task
  broke it and sends only that one back; the others are tested again without it.
- **Second change: the number of test processes follows the PC.** More than today's 3 when memory and cores are
  free (up to 5); fewer than 3 only when the commit memory is nearly used up (SolidWorks, an FE run), instead of
  crashing with a memory error. Never fewer than 3 just because free RAM is low.
- **Third change: the twin's results are shared inside one test run, and never reused from older code.** This one
  does not make the merge faster overall (see the numbers); it closes a hole found while profiling: the merge
  tests were often reading `run_build` results computed hours earlier by older code.
- Nothing a broken task could slip through has been opened: every commit that reaches `main` has still passed the
  whole suite, on exactly the tree that lands.

## Where the 26 minutes go

Source: `run2_state/suite_durations.json` after the 22:15 suite (83 files, 3516 s of test time), and the JUnit
reports of two of that suite's three shards (914 tests, 2331 s). Wall time is the longest shard: 1178 s on that
run, 1467 to 1565 s on the earlier, busier one. Collection and start-up are a few seconds. So the merge time is
simply (test seconds / 3 shards), stretched by whatever else the PC is doing.

By folder: `tests/` 35 %, `sims/latch_contact` 21 %, `web/3d` 14 %, `string_opt` 6 %, `shot_dynamics` 6 %,
`bolt` 5 %, the rest 13 %.

### Top 15 files

| s | file | why it costs |
|---|---|---|
| 208 | `px2_twin/sims/latch_contact/test_trig01.py` | 14 tests, each a full trigger-pull statics solve with other steps or friction: proofs that the answer does not depend on the steps. The repetition is the test. |
| 152 | `tests/test_px2ops_identity.py` | Builds throw-away git repositories and runs the ops helper as subprocesses, dozens of git calls per test (process start is slow on Windows). |
| 146 | `px2_twin/web/3d/test_twin11.py` | Headless Edge self-tests of the viewer against the app server. |
| 145 | `tests/test_golden.py` | 4 tests, each a new engine running the same presets from scratch (50 to 80 s per run). **Repeated work: shared now.** |
| 136 | `tests/test_twin_api.py` | Service answers: a build plus shot families for several bolts and string stiffnesses. |
| 136 | `tests/test_calibration.py` | One test (100 s) reruns the whole chain with a changed E, on purpose; a second (28 s) runs the CLI. |
| 131 | `px2_twin/sims/latch_contact/test_trig11.py` | Latch statics with finer increments and facets (convergence proofs). |
| 131 | `px2_twin/web/3d/test_viewer3d.py` | Headless browser self-test (87 s) and the full viewer payload (39 s). |
| 128 | `px2_twin/sims/bolt/test_rail.py` | 12 limit cases of the rail model, each its own time integration. |
| 124 | `tests/test_cycle_contract.py` | Three tests build the whole cycle for a preset (30 s each). **Repeated work: shared now.** |
| 122 | `tests/test_validation.py` | Tiny git repositories per test, and two tests (41 s each) that read every audited file out of the real git history. |
| 117 | `px2_twin/sims/shot_dynamics/test_losses.py` | One shot family solve, then loss simulations in loops (2 bolts x 4 options). |
| 113 | `tests/test_drift.py` | 40 tests on a module fixture. Was in the shard whose report I did not capture: no per-test split. |
| 106 | `px2_twin/sims/latch_contact/test_sim.py` | 3 tests, each a full latch simulation on another geometry (56, 31, 19 s). |
| 102 | `px2_twin/web/3d/test_animate.py` | Headless browser. Same shard as above: no per-test split. |

### Top 15 tests (two of three shards)

| s | test | why |
|---|---|---|
| 100 | `test_calibration::test_measured_E_reruns_draw_force_and_everything_downstream` | Whole chain twice (before and after the calibration), by design. |
| 87 | `web/3d/test_viewer3d::test_viewer_selftest_in_headless_browser` | First browser test of its process: starts the app server and waits for the build to warm. |
| 56 | `tests/test_trajectory_continuity::test_cycle_trajectory_continuity` | One full engine run of the frozen preset. **Shared now (33 s to 0.3 s).** |
| 56 | `latch_contact/test_sim::test_latch_geometry_frame_b_alignment_and_phase_continuity` | Full latch sim, called directly. |
| 55 | `test_golden::test_end_to_end_golden_presets` | Two full engine runs. **Shared now.** |
| 54 | `twin/test_build::test_returns_twinresult_for_the_definition` | An uncached `run_build` (asked for by the test). |
| 54 | `web/3d/test_effort::test_effort_selftest_p2_pick_strbal` | Browser, second build warmed by the server. |
| 46 | `test_golden::test_finer_steps_and_string_continuity` | The same frozen preset again in a new engine. **Shared now.** |
| 44 | `draw_force/test_root::test_root_option_energy_and_numbers` | Draw solve with the root option on. |
| 44 | `latch_contact/test_trig01::test_break_and_latch_are_step_independent[0.3]` | Step-independence proof (several solves). |
| 42 | `test_validation::test_seed_credits_only_the_branch_own_changes_newest_first` | Walks the real git history. |
| 41 | `test_validation::test_real_registry_hashes_are_the_audited_bytes` | `git show` of every audited file. |
| 41 | `latch_contact/test_trig01::test_break_and_latch_are_step_independent[0.05]` | As above. |
| 41 | `latch_contact/test_trig01::test_more_friction_never_breaks_earlier` | Several pull solves at other frictions. |
| 41 | `test_twin_api::test_reference_answers_equal_run_build_and_cycle_model[timeline]` | Build plus shot family in the service. |

What this says: there is no single thing to fix. About a third of the test time (1190 s) is in files that run the
engine on a handful of presets, again in each file; the rest is solves that differ on purpose (convergence
proofs), browsers, and git. I found no sweep that is denser than its assertion needs, and no test that belongs in a
nightly-only suite: the long ones are the ones that caught tonight's cross-effects.

## What changed

### 1. Merge train (`merge_train_max`, default 4; QUEUE.json sets 4; 1 = one at a time, as before)

`run2/run2.py`: `merge_task`, `merge_train`, `train_join`, `train_culprit`.

- The tasks waiting for the merge worktree (audited, status `merge_queue` or `merge_retry`, oldest first) are merged
  onto `main` one after the other in `wt2\merge`. Each keeps its own `run2(<ID>): title` merge commit, runs its own
  targeted tests right after its merge, and gets its audit and facts files. Then the full suite runs once.
- **Green:** `main` fast-forwards past all of them (same guard as before: if `main` moved or Gabriel has
  uncommitted edits in the way, nothing moves and the tasks go to `merge_retry`).
- **Red:** the test files that failed are run again on main + first task, then + second, and so on. The first step
  where they fail names the task. It alone goes to rework, with the same note as before (same first line, the same
  suite output) plus one line saying it was found in a train and which tasks were ahead of it. The others stay
  audited and are tested again without it, in the next train.
- **No clear answer** (the failing files pass at every step: a flaky or order-dependent test; or a timeout): the
  first task is tested alone, exactly the old way, then the next.
- A task that conflicts with a task ahead of it in the train, or whose targeted tests fail on top of it, is **not
  judged**: it waits and is judged against `main` in the next train (when the task ahead has landed or been sent
  back). A task alone on `main` gets exactly the old verdicts.
- Timeout or stop during the suite: every task of the train goes to `merge_retry` / `merge_queue`, as one task did.
- One real difference in order: a task's audit and facts files are now committed before the full suite instead of
  after it. The tree that is tested is the tree that lands, byte for byte (before, those two commits were added
  after the test).

Statuses are unchanged. `live.json` gains `"merge": {"train": [...], "waiting": [...], "phase": "...", "since": "..."}`
(empty when nothing merges). The dashboard needs nothing; if wanted, it can show "merging together: A, B" from it.

### 2. Shards by free memory and idle cores (`suite_shards_max`, default 0 = fixed; QUEUE.json sets 5)

`run2/run2.py`: `pick_shards`, `free_memory_gb`, `idle_cores`.

Before each full suite the run reads free commit, free RAM (Windows `GlobalMemoryStatusEx`, the same quantity
`mem_guard.py` watches) and idle cores (1 s sample).

- **Free commit is the hard limit**, because a MemoryError in the middle of a suite comes from commit: one shard per
  2 GB above the 6 GB kept for SolidWorks, FE and agents. It is the only thing that takes the number **below**
  today's `suite_shards` (3).
- **Free RAM and idle cores are soft** (short of them the suite is slower, it does not fail): one shard per GB of
  free RAM above 1 GB, one per idle core. They only limit going **above** `suite_shards`, up to `suite_shards_max`.
- So n = max(min(suite_shards, commit cap), min(suite_shards_max, commit cap, RAM cap, core cap)), at least 1.
  (Coordinator's rule, 12-04: three shards have run fine for two days at about 3.4 GB of free RAM; my first version
  would have dropped to 2 there, slower than now.)

With fewer shards than `suite_shards`, the suite timeout is stretched in proportion, so a slow suite on a full PC is
not taken for a hang. The suite's summary line gives the numbers and which limit decided
(`... free commit 15.5 GB, free RAM 3.4 GB, 8.4 idle cores: 3 of at most 5, decided by suite_shards kept (free RAM
is low, which only slows)`). Settings: `suite_shard_commit_gb`, `suite_commit_reserve_gb`, `suite_shard_ram_gb`,
`suite_ram_reserve_gb`.

Note: this PC has 15.8 GB of RAM. While SolidWorks is open, free RAM will usually keep the suite at 3 shards; the
gain to 4 or 5 comes when it is closed or restarted.

### 3. Twin results: shared inside one suite run, never reused from older code

- `px2_twin/core/node_cache.py` (new), `px2_twin/core/engine.py`, `conftest.py` (new, repository root),
  `tests/test_node_cache.py` (new). Setting `suite_twin_cache` (default true).
  When run2 starts a full suite it makes an empty temp folder and names it in `PX2_TWIN_NODE_CACHE`. The engine
  then stores each node it computes there, and reads a node another test file or shard already computed, under the
  engine's own key (sim, version, design slice, CAD, upstream hashes, calibration). The folder is removed when
  the suite ends, so nothing can outlive the code that computed it. The product never sets the variable.
  Guards: only the registered sims are shared (a stand-in sim in a test always runs); every test file that patches
  anything (`monkeypatch`, `mock`, `setattr(`, `importlib.reload`, `sys.modules` in its text: 14 files today) gets
  no shared node at all, so a convergence test that changes a step size still computes with that step size;
  `cache_hits` keeps its meaning.
- `px2_twin/twin/build.py`: `PX2_TWIN_CACHE_DIR`. Setting `suite_fresh_builds` (default true).
  **The hole:** `run_build` keeps its results in `scratch/twin_cache/`, keyed by the sims' version strings, not
  their code. In the merge worktree that folder is never emptied. Its `p2_pick` file was written four times on
  12-04 (03:58, 10:02, 18:14, 21:48) while more merges than that went through: the tests that read
  `run_build("p2_pick")` (`test_twin1b`, `test_twin_api`, `test_twin_consistency`, the viewer tests) were judging
  results computed by older code whenever a change came without a version bump. Now each full suite computes its
  builds itself, once (a second process waits for the first instead of computing the same build).

## Measured

Only the files I changed or that the change touches, 2 processes, 1 BLAS thread, on the busy PC.

| files | before | after |
|---|---|---|
| `test_golden`, `test_cycle_contract`, `test_targets`, `test_calibration`, `test_trajectory_continuity`, `test_gabriel_limits` (sum of test seconds) | 767 s | 351 s |
| the same six plus `twin/test_twinchk`, wall time in 2 processes | 513 s | 206 s |

All 111 tests gave the same outcome before and after. (`test_twinchk` is left out of the first line: its gain in
that run came from the build cache being warm the second time, not from sharing.)

`run2/selftest.py`: see "Tests" below.

## Expected merge time

Estimates from the stored timings (3516 s of tests). "Busy" is tonight (4 agents, SolidWorks): 26 min. "Quiet" is
the 22:15 run: 20 min.

| | before | after, same 3 shards | after, 5 shards (PC has the memory and cores) |
|---|---|---|---|
| 1 task | 20 to 26 min | 20 to 26 min | about 12 to 15 min |
| 3 tasks waiting together | 60 to 78 min for the last | 20 to 26 min for all three (one run) | about 12 to 15 min |
| 3 tasks, the first already testing when the others arrive | 60 to 78 min | 40 to 52 min (two runs) | about 25 to 30 min |
| 3 tasks, one breaks the suite | 60 to 78 min (three runs) | 40 to 52 min (two runs) + a few min to find it | about 30 min |

Where the numbers come from:

- Train: one suite for the train instead of one per task. Selftest T42 counts the suite runs: 2 for three tasks
  when the first is already testing as the others arrive (3 before). A train that fails costs one more run for the
  tasks that were not at fault (T43), so it is never slower than one task at a time.
- Sharing: the six measured files drop by 54 %; they are 512 s of the stored 3516 s, so about -280 s of test time,
  plus something in the other engine files (`test_api`, `test_trig12`, `test_trig20`, the app servers of the viewer
  tests) that I did not measure. Fresh builds add back roughly the cost of the cold builds: one `p2_pick` (88 s
  measured on the busy PC), one `p2_pick_strbal` and the service answers of the viewer tests. **Net: about zero.** I am not
  claiming a speed-up from change 3; it pays for the fresh builds.
- 5 shards: 3516 / 5 = 703 s if the split is even and five cores are really free; the largest file is 208 s, so the
  split stays good. With 4 agents working, idle cores or free RAM will often give 3 or 4, not 5.

## How a broken cross-effect is still caught

- Every commit that reaches `main` has passed the **whole** suite, merged with `main` and with everything that
  lands with it. No test is skipped, selected or moved to a nightly run.
- A train that passes proves more than before about the tasks together (they are tested as they will sit on
  `main`). What it does not prove separately is each intermediate commit: if A+B+C pass together, `main` gets all
  three at once, so no untested state is ever the tip of `main`.
- A train that fails never lands in part. The task named by the rerun goes back; the others get a full suite again
  before they land. If the rerun cannot name one, the old one-at-a-time path decides.
- The shared engine nodes live for one suite run on one tree, and patching files are excluded. What could still go
  wrong: a test that changes sim internals without any of the marker words (plain attribute assignment on an
  imported module, for example). I found none today; `conftest.py` and `node_cache.PATCH_WORDS` say the rule, and
  setting `suite_twin_cache` to false in QUEUE.json switches sharing off at once (it is read live).
- Fresh builds remove a blind spot rather than add one.

## Not done: change-based test selection (candidate c)

I left it out because I cannot make the mapping trustworthy here. The cross-effects in this repository travel
through things an import map does not see: JSON and CSV files under `docs/` and `data/` that sims read by path,
sims discovered at run time (`pkgutil`), the CAD snapshot, and tests that read the git history itself
(`test_validation`). A coverage map from a nightly run would miss the data files too and slows that run by a
quarter or more. With a train, the full suite already costs once per group of tasks, so the gain left for selection
is small next to the risk. If it is wanted later: build the map from coverage plus a file-open trace in the nightly
full run, select by it at merge with a fixed smoke set, run the full suite on `main` every N merges, and stop
merging with the range of commits when it fails. A missed cross-effect would then be found at most N merges late,
on `main`, not before it.

## Also worth doing later (not in this branch)

- Keep the twin caches between suites, keyed by a hash of the code and data files (`px2_twin/`, `data/`, the JSON
  and CSV under `docs/`). A merge that touches none of them (CAD-only, text-only) would then skip nearly all the
  engine work, about a third of the suite. It needs a pruning rule for the cache folder; say if you want it.
- The same hash in `run_build`'s own key, always: Gabriel's viewer and the agents' own test runs would then never
  read a stale build either. It makes the first load after each code change about a minute slower.
- `web/3d` (14 %): the browser tests wait for the app server to warm the same builds in each shard they land in.
  Keeping those five files in one shard (a `plan_shards` hint) would warm once.

## Tests

- `run2/selftest.py`: T42 (train passes: one merge commit and audit file each, 2 suite runs for 3 tasks), T43 (train
  fails: the culprit alone goes to rework with the same note plus the train line, the good task lands, 3 suite
  runs), T44 (a task that conflicts with one ahead of it waits, then is judged against `main`), T45 (shard count
  against free memory and idle cores, and end to end in a run). T01 to T41 unchanged. All 45 pass on the branch
  (with the train on by default, so the 41 older tests ran through the new merge code).
- `tests/test_node_cache.py`: off without the variable; a second engine reads the stored nodes and gets the same
  result; a patching file gets none; a stand-in sim is never shared; two processes asking for one node compute it
  once; patching files are recognised.
- Twin tests run under the suite's cache settings (fresh folders for nodes and builds), all passing:
  `test_golden`, `test_cycle_contract`, `test_targets`, `test_calibration`, `test_trajectory_continuity`,
  `test_gabriel_limits`, `twin/test_twinchk`, `twin/test_build`, `twin/test_twin1b`, `latch_contact/test_twin_fixes`,
  `test_validation`, `test_drift_classification`, both line-ending tests, `test_twin_api`, and the browser test
  `web/3d/test_shot` (from PowerShell).
- **Not run: the full suite** (the PC was busy, as agreed). Its first full run with these settings is the preflight
  of the deploy (step 5), on `main`, so that no task is blamed for a surprise.

## Deploy (coordinator)

1. Wait until nothing is merging (`STATUS.md`, or `live.json` `merge.train` empty once this is live).
2. Soft stop: `python run2\run2.py stop` (from `C:\PX2work\main`, with the px2-twin Python), wait for
   "Run 2 stopped cleanly".
3. `git -C C:\PX2work\main merge coord/fastmerge`
   If `run2/QUEUE.json` conflicts (I added two lines at the end of `settings`), keep main's file and add by hand,
   after `"suite_shards": 3`: `"suite_shards_max": 5,` and `"merge_train_max": 4`.
4. Optional check before restarting: `python run2\selftest.py T01 T41 T42 T43 T44 T45` (about 5 min).
5. Restart **without** `--skip-preflight` this one time: `python run2\run2.py run --cad --workers 4 --stay`.
   The preflight runs the full suite on `main` with the new settings before any task is judged (20 to 26 min,
   less with 5 shards). This is the first full run of the suite with the shared nodes and fresh builds; doing it
   on `main` means no task is blamed if something only shows up there.
   If it says the suite is red on `main`: read the printed tail; set `"suite_twin_cache": false` and
   `"suite_fresh_builds": false` in `run2/QUEUE.json` `settings`, start again, and tell me (or the next agent) what
   failed. If it is red with both off as well, the cause is on `main`, not in this branch.
6. First merges: look at the suite line in the run log. It now names the shard count and why. A train prints
   `merge train: A, B merged together, one test run for all`.

Switches, all read live from `run2/QUEUE.json` `settings`: `merge_train_max` (1 = off), `suite_shards_max` (0 = fixed
`suite_shards`), `suite_twin_cache`, `suite_fresh_builds` (false = as before).

Nothing in `C:\PX2work\main`, `run2_state` or the dashboard was touched. The branch deletes nothing.
